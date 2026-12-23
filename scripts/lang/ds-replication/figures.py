"""Generate the ds-replication short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-replication/figures.py \
           src/components/shorts/figures/ds-replication
The ledger entries, the failover walk, the chain heights and the split brain come from
sims/story.py; the lag, loss and lookup numbers from sims/*.out. Animation timings come from the
narration's word timings in public/shorts/ds-replication/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import story  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-replication"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                             "#2a0a05", "#c4d8cc", "#fff")


# ---------- numbers from the sims ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return found[0]


STALE = {int(ms): float(v) for ms, v in re.findall(r"lag (\d+) ms: ([\d.]+) stale reads in 100", read("lag"))}
assert set(STALE) == {10, 100, 1000} and round(STALE[100]) == 37 and round(STALE[1000]) in (90, 91)
LOSS1 = int(one(read("failover"), r"async, lag 1 s: (\d+) confirmed"))
RATE = int(one(read("failover"), r"toy load: (\d+) writes a second"))
READ_MS = int(one(read("lag"), r"read (\d+) ms after the write"))
assert 19 <= LOSS1 <= 21
MISS = int(one(read("lookups"), r"(?m)^payment 1 blocks below the head: (\d+) lookups"))
assert 32 <= MISS <= 35
ONE_IN = round(100 / MISS)
STALL_ONE = story.stall(("S2",))
STALL_TWO = story.stall(("S2", "S3"))
NEW_LEADER, LOST, _ = story.failover()
assert NEW_LEADER == "S2"
_, _, PAID = story.split_brain()
BEFORE, AFTER = story.vanished()
HEADS, TXB = story.HEADS, story.TX_BLOCK
NODES = list(HEADS)
HEAD = max(HEADS.values())
SLOT = story.SLOT_SECONDS
BEHIND, SECONDS = story.behind()


def entry_label(e):
    kind, user, amount, other = e
    if kind == "deposit":
        return f"{user} +{amount}"
    if kind == "trade":
        return f"{user}→{other} {amount}"
    return f"{user} −{amount}"


ENTRIES = [entry_label(e) for e in story.LEDGER]
assert ENTRIES[3] == "Alice +5" and ENTRIES[4] == "Alice→Bob 2" and LOST == story.LEDGER[3:]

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
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def during(t_in, t_out, inner):
    """Shows from t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + fade(t + 0.3, new)


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls=""):
    c = f' class="{cls}"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x1, y1, x2, y2, color):
    """A solid arrow head at (x2, y2), pointing away from (x1, y1)."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    bx, by = x2 - 9 * ux, y2 - 9 * uy
    return f'<path d="M{x2:.1f} {y2:.1f} L{bx - 5 * uy:.1f} {by + 5 * ux:.1f} L{bx + 5 * uy:.1f} {by - 5 * ux:.1f} Z" fill="{color}"/>'


def arrow(x1, y1, x2, y2, delay, color=LW):
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", delay, color) + fade(delay + 0.45, head(x1, y1, x2, y2, color))


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -13", color, w)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def caption(s, d, color=LIME, y=289, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


# ---------- the three columns: the same machines in the same places ----------
CX = (62, 180, 298)
BW = 104


def box(i, name, role="", state="ok", y=12):
    """A server or node at the top of column i."""
    fill, stroke, ink = {"ok": (P, LIME, LW), "lead": (LW, LW, G), "dead": (CORAL, CORAL, INK), "off": (P, MID, MUT)}[state]
    out = rect(CX[i] - BW / 2, y, BW, 46, fill, 9, stroke)
    if role:
        return out + bold(CX[i], y + 21, name, 17, ink) + txt(CX[i], y + 38, role, 12, ink, weight=600)
    return out + bold(CX[i], y + 29, name, 17, ink)


def chip(i, y, s, kind="ok", h=26):
    """One log entry in column i."""
    fill, stroke, ink = {"ok": (P, LIME, LW), "new": (LIME, LIME, G), "lost": (CORAL, CORAL, INK),
                         "dim": (P, MID, MUT), "warn": (P, CORAL, CORAL)}[kind]
    return rect(CX[i] - BW / 2, y, BW, h, fill, 6, stroke) + bold(CX[i], y + h / 2 + 4.7, s, 13, ink)


def slot(i, y, h=26):
    return rect(CX[i] - BW / 2, y, BW, h, G, 6, MID, 2, True)


def ly(n, top=70):
    """Top of log row n (0 based)."""
    return top + n * 31


figs = {}

# ---------- 1. Cover ----------
p = [box(0, "S1", "leader", "lead"), box(1, "S2", "follower"), box(2, "S3", "follower")]
for n in range(4):
    p.append(chip(0, ly(n, 78), ENTRIES[n]))
    p.append(up(0.3 + 0.25 * n, chip(1, ly(n, 78), ENTRIES[n])) if n < 3 else slot(1, ly(n, 78)))
    p.append(up(0.6 + 0.3 * n, chip(2, ly(n, 78), ENTRIES[n])) if n < 2 else slot(2, ly(n, 78)))
p.append(pop(1.8, circle(298, 178, 21, CORAL) + bold(298, 187, "?", 25, INK)))
p.append(caption("How far behind is the copy?", 2.2, y=252, fs=18))
figs["Cover"] = p

# ---------- 2. The vanished deposit ----------
t_dep = T(2, "Alice deposits", 3.0)
t_five = T(2, "shows five", 5.0)
t_die = T(2, "Then the database", 6.5)
t_take = T(2, "A spare copy", 8.5)
t_zero = T(2, "shows zero", 11.0)
p = [rect(14, 14, 128, 236, WHITE, 18), rect(60, 22, 36, 6, MUT, 3),
     bold(78, 58, "Alice", 16, G), txt(78, 80, "balance", 13, G)]
p.append(g("out", t_five, bold(78, 148, str(AFTER), 52, MID)))
p.append(during(t_five + 0.1, t_zero, bold(78, 148, str(BEFORE), 52, G)))
p.append(pop(t_zero + 0.2, rect(36, 100, 84, 62, CORAL, 12) + bold(78, 148, str(AFTER), 52, INK)))
# the database machine
db = lambda y, name, sub, state: (rect(196, y, 150, 74, {"ok": P, "dead": CORAL, "lead": P}[state], 10,
                                       CORAL if state == "dead" else LIME)
                                  + bold(271, y + 22, name, 16, INK if state == "dead" else LW)
                                  + txt(271, y + 39, sub, 12, INK if state == "dead" else MUT, weight=600))
p.append(swap(t_die, db(20, "S1", "database", "ok"), db(20, "S1", "dead", "dead")))
p.append(db(176, "S2", "spare copy", "ok"))
p.append(swap(t_take, rect(208, 222, 126, 22, G, 5, MID, 2, True) + txt(271, 237, "nothing yet", 12),
              pill(208, 222, 126, 22, "takes over", LW, LW, G, 12)))
p.append(pop(t_dep + 0.3, rect(208, 66, 126, 22, LIME, 5) + bold(271, 82, ENTRIES[3], 13, G)))
p.append(g("out", t_dep + 0.7, move(t_dep - 0.2, t_dep, -120, 40, circle(196, 77, 10, LIME) + bold(196, 82, "5", 13, G), 0.5)))
p.append(line(271, 98, 271, 172, MID, 2, True))
p.append(g("out", t_die + 0.8, move(t_die - 0.9, t_die - 0.8, 0, -34, rect(255, 122, 32, 20, LIME, 4) + bold(271, 136, "+5", 13, G), 0.7)))
p.append(pop(t_die + 0.9, cross(271, 134, 11)))
p.append(fade(t_die + 1.1, txt(284, 160, "copy never arrived", 12, CORAL, weight=600)))
p.append(caption("Where did her five coins go?", t_zero + 0.9, CORAL, y=280, fs=15))
figs["TheVanished"] = p

# ---------- 4. Replicas ----------
t_part = T(4, "Part one", 0.3)
t_copies = T(4, "that means copies", 4.0)
t_dies = T(4, "If one machine dies", 6.5)
t_still = T(4, "another still has", 7.8)
t_read = T(4, "share the reading", 10.0)
t_hard = T(4, "The hard part", 12.0)
p = [swap(t_dies + 0.2, box(0, "S1"), box(0, "S1", "dead", "dead")), box(1, "S2"), box(2, "S3")]
p.append(swap(t_dies + 0.2, pop(t_part + 0.4, chip(0, 72, "Alice: 5")), chip(0, 72, "Alice: 5", "dim")))
p.append(during(t_copies, t_hard, move(t_copies, t_copies + 0.1, -118, 0, chip(1, 72, "Alice: 5"), 0.7)))
p.append(move(t_copies + 0.5, t_copies + 0.6, -236, 0, chip(2, 72, "Alice: 5"), 0.8))
p.append(pop(t_still, tick(180, 118)) + pop(t_still + 0.2, tick(298, 118)))
for i, d in ((1, 0.0), (2, 0.4)):
    p.append(fade(t_read + d, pill(CX[i] - 40, 204, 80, 30, "reader", stroke=LW)))
    p.append(arrow(CX[i], 200, CX[i], 134, t_read + d + 0.2))
p.append(fade(t_hard + 0.1, chip(1, 72, "Alice: 3", "new")))
p.append(pop(t_hard + 0.7, rect(298 - BW / 2 - 3, 69, BW + 6, 32, "none", 8, CORAL, 3) + bold(330, 153, "old?", 15, CORAL)))
p.append(caption("survive a dead machine, share reads", t_read + 1.0, y=264))
p.append(caption("but every change must reach every copy", t_hard + 0.9, CORAL, y=289))
figs["KeepCopies"] = p

# ---------- 5. One leader ----------
t_lead = T(5, "one replica the leader", 2.0)
t_write = T(5, "Every write", 3.5)
t_log = T(5, "ordered log", 6.5)
t_stream = T(5, "streams it", 8.0)
t_same = T(5, "same order", 11.0)
t_pg = T(5, "Postgres calls", 12.5)
p = [swap(t_lead, box(0, "S1"), box(0, "S1", "leader", "lead")), box(1, "S2", "follower"), box(2, "S3", "follower")]
for n in range(3):
    p.append(slot(0, ly(n, 84)) + slot(1, ly(n, 84)) + slot(2, ly(n, 84)))
    p.append(move(t_write + 0.5 * n, t_write + 0.1 + 0.5 * n, 0, -ly(n, 84) + 4, chip(0, ly(n, 84), f"{n + 1}. " + ENTRIES[n]), 0.45))
    p.append(move(t_stream + 0.55 * n, t_stream + 0.05 + 0.55 * n, -118, 0, chip(1, ly(n, 84), f"{n + 1}. " + ENTRIES[n]), 0.6))
    p.append(move(t_stream + 0.45 + 0.55 * n, t_stream + 0.5 + 0.55 * n, -236, 0, chip(2, ly(n, 84), f"{n + 1}. " + ENTRIES[n]), 0.8))
p.append(fade(t_log, txt(62, 74, "the log", 12, LIME, weight=600)))
p.append(fade(t_stream, arrow(62, 192, 298, 192, t_stream) + txt(180, 212, "stream to followers", 13, LW, weight=600)))
p.append(caption("every copy replays the same order", t_same, y=248))
p.append(up(t_pg, pill(16, 260, 150, 28, "leader = primary", stroke=LW, fs=12) + pill(182, 260, 164, 28, "follower = standby", stroke=LW, fs=12)))
figs["OneLeader"] = p

# ---------- 6 and 7. Lifelines: app, leader, follower ----------
LX = (46, 174, 304)


def lifelines():
    out = []
    for x, name, state in ((LX[0], "app", "app"), (LX[1], "S1 leader", "lead"), (LX[2], "S2 follower", "ok")):
        w = 76 if x == LX[0] else 94
        fill, ink = (LW, G) if state == "lead" else (P, LW)
        out.append(rect(x - w / 2, 10, w, 30, fill, 8, LW if state != "ok" else LIME) + bold(x, 30, name, 13, ink))
        out.append(line(x, 44, x, 250, MID, 2, True))
    return out


def msg(x1, y1, x2, y2, t, label, color=LW, above=True):
    lx, ly_ = (x1 + x2) / 2, min(y1, y2) - 6 if above else max(y1, y2) + 15
    return arrow(x1, y1, x2, y2, t, color) + fade(t + 0.2, bold(lx, ly_, label, 13, color))


def mark(x, y, s, t, kind="ok"):
    fill, stroke, ink = {"ok": (P, LIME, LIME), "bad": (CORAL, CORAL, INK)}[kind]
    return pop(t, pill(x - 42, y, 84, 24, s, fill, stroke, ink, 13))


t_save = T(6, "save a deposit", 1.0)
t_done = T(6, "say done", 2.5)
t_copy = T(6, "copy it to followers", 3.5)
t_fast = T(6, "it is fast", 5.5)
t_dies = T(6, "if the leader dies", 7.5)
t_gone = T(6, "a confirmed deposit is gone", 10.0)
t_pg = T(6, "At the time", 12.0)
p = lifelines()
p.append(msg(LX[0] + 2, 70, LX[1] - 2, 70, t_save - 0.3, "write"))
p.append(mark(LX[1], 80, "saved ✓", t_save + 0.4))
p.append(msg(LX[1] - 2, 130, LX[0] + 2, 130, t_done, "done ✓", LIME))
p.append(fade(t_fast, txt(48, 156, "fast!", 13, LIME, weight=600)))
p.append(drawn(f"M{LX[1] + 2} 142 L244 166", t_copy, LW))
p.append(pop(t_copy + 0.8, rect(232, 156, 30, 20, LIME, 4) + bold(247, 170, "copy", 12, G)))
p.append(pop(t_dies, pill(LX[1] - 56, 182, 112, 28, "S1 dies", CORAL, CORAL, INK, 14)))
p.append(pop(t_dies + 0.5, cross(268, 182, 9)))
p.append(mark(LX[2], 204, "nothing", t_gone, "bad"))
p.append(fade(t_gone + 0.4, txt(48, 204, "was told", 12, CORAL, weight=600) + txt(48, 220, "done", 12, CORAL, weight=600)))
p.append(caption("confirmed, then lost", t_gone + 0.6, CORAL, y=274, fs=15))
p.append(caption("Postgres default: asynchronous", t_pg, MUT, y=294, fs=12))
figs["Asynchronous"] = p

t_wait = T(7, "waits until a follower", 1.5)
t_saved = T(7, "has saved the change", 3.0)
t_done = T(7, "says done", 4.5)
t_sig = T(7, "your signature", 7.5)
t_take = T(7, "If that follower", 9.0)
t_rtt = T(7, "every write now", 12.0)
p = lifelines()
p.append(msg(LX[0] + 2, 66, LX[1] - 2, 66, 0.3, "write"))
p.append(msg(LX[1] + 2, 90, LX[2] - 2, 108, t_wait, "copy"))
p.append(mark(LX[2], 114, "saved ✓", t_saved))
p.append(msg(LX[2] - 2, 160, LX[1] + 2, 160, t_saved + 0.8, "got it", LIME))
p.append(during(t_wait + 0.3, t_done, txt(48, 118, "waiting…", 13, MUT, weight=600)))
p.append(msg(LX[1] - 2, 188, LX[0] + 2, 188, t_done, "done ✓", LIME))
p.append(pop(t_take, pill(LX[1] - 48, 204, 96, 26, "S1 dies", CORAL, CORAL, INK)))
p.append(pop(t_take + 0.9, pill(LX[2] - 46, 204, 92, 26, "has it ✓", LIME, LIME, G)))
p.append(fade(t_rtt, path("M348 88 h4 v74 h-4", CORAL, 2.5)))
p.append(caption("price: at least one round trip", t_rtt + 0.3, CORAL, y=262))
p.append(caption("safe if S2 is the one that takes over", t_take + 1.4, y=286, fs=13))
figs["Synchronous"] = p

# ---------- 8. Waiting on one follower stalls writes ----------
t_dies = T(8, "that follower dies", 3.0)
t_never = T(8, "may never complete", 5.5)
t_yet = T(8, "no deposit gets through", 8.0)
t_two = T(8, "name two followers", 10.0)
t_either = T(8, "either one", 12.0)
p = [box(0, "S1", "leader", "lead"), swap(t_dies, box(1, "S2", "follower"), box(1, "S2", "dead", "dead")),
     box(2, "S3", "follower")]
p.append(swap(t_two, pill(60, 66, 240, 28, "leader waits for: S2", stroke=LW),
              pill(60, 66, 240, 28, "leader waits for: S2 or S3", stroke=LIME)))
for n in range(3):
    y = 104 + n * 31
    p.append(swap(t_either + 0.3 * n, up(t_dies + 0.5 + 0.3 * n, chip(0, y, f"deposit {n + 1}", "warn")),
                  chip(0, y, f"deposit {n + 1} ✓", "new")))
    p.append(move(t_either - 0.5 + 0.3 * n, t_either - 0.4 + 0.3 * n, -236, 0, chip(2, y, f"deposit {n + 1}"), 0.7))
p.append(during(t_never, t_either, txt(180, 138, "waiting…", 14, CORAL, weight=600) + txt(180, 158, "for S2", 13, CORAL)))
p.append(swap(t_either + 0.8, fade(t_yet, bold(180, 222, f"confirmed: {STALL_ONE[0]} of {STALL_ONE[1]}", 17, CORAL)),
              bold(180, 222, f"confirmed: {STALL_TWO[0]} of {STALL_TWO[1]}", 17, LIME)))
p.append(caption("name two, wait for any one", t_either + 1.0, y=262))
figs["WaitStalls"] = p

# ---------- 9. Lag and stale reads ----------
t_lag = T(9, "replication lag", 2.0)
t_dep = T(9, "Alice deposits", 3.5)
t_readf = T(9, "reads a follower", 5.0)
t_small = T(9, "about thirty seven", 9.0)
t_big = T(9, "about ninety", 12.0)
p = [pill(14, 12, 116, 34, "S1 leader", LW, LW, G), pill(230, 12, 116, 34, "S2 follower")]
p.append(line(134, 29, 226, 29, MID, 2, True))
p.append(fade(t_lag, txt(180, 21, "lag", 13, CORAL, weight=600)))
p.append(move(t_dep, t_dep + 0.2, -70, 0, circle(170, 29, 7, LIME), 3.0))
p.append(swap(t_dep, rect(14, 52, 116, 28, P, 6, MID) + bold(72, 71, "Alice: 0", 14, MUT),
              rect(14, 52, 116, 28, LIME, 6) + bold(72, 71, "Alice: 5", 14, G)))
p.append(rect(230, 52, 116, 28, P, 6, MID) + bold(288, 71, "Alice: 0", 14, MUT))
p.append(fade(t_readf, pill(236, 108, 104, 28, "Alice reads", stroke=LW)))
p.append(arrow(288, 106, 288, 84, t_readf + 0.2))
p.append(pop(t_readf + 1.0, pill(150, 108, 78, 28, "sees 0", CORAL, CORAL, INK)))
p.append(fade(t_small - 1.5, txt(14, 156, f"toy model: reads {READ_MS} ms after a write", 12, MUT, "start")))
BAR_X, BAR_W = 100, 176
for k, (ms, label, t) in enumerate(((10, "lag 10 ms", t_small - 1.2), (100, "lag 100 ms", t_small), (1000, "lag 1 s", t_big))):
    y = 166 + k * 33
    v = STALE[ms]
    shown = "under 1" if v < 0.5 else f"{v:.0f}"
    p.append(fade(t, txt(14, y + 16, label, 13, LW, "start", 600) + rect(BAR_X, y, BAR_W, 22, P, 5, MID)))
    if v >= 0.5:
        p.append(g("grow", t + 0.2, rect(BAR_X, y, BAR_W * v / 100, 22, CORAL, 5)))
    p.append(fade(t + 0.6, txt(344, y + 16, shown, 15, CORAL if v >= 0.5 else LIME, "end", 600)))
p.append(caption("stale reads in every 100", t_big + 0.8, y=284))
figs["Lag"] = p

# ---------- 10. Saved is not visible ----------
t_def = T(10, "by default", 2.0)
t_disk = T(10, "the change on disk", 4.5)
t_vis = T(10, "not until queries", 6.5)
t_read = T(10, "a read there", 8.5)
t_old = T(10, "can still be old", 10.5)
t_strict = T(10, "A stricter setting", 12.0)
p = [txt(180, 22, "inside follower S2", 14, LW, weight=600)]
p.append(line(24, 134, 336, 134, MID, 4))
p.append(drawn("M24 134 H118", t_def, LIME, 4) + drawn("M118 134 H262", t_vis + 0.4, MUT, 4))
p.append(fade(t_disk, circle(118, 134, 11, LIME) + tick(118, 134, G, 2.5) + bold(118, 165, "on disk", 14, LW)))
p.append(circle(262, 134, 11, G, MID, 3) + bold(262, 165, "visible to queries", 13, MUT))
p.append(fade(t_strict + 0.4, circle(262, 134, 11, LIME) + tick(262, 134, G, 2.5) + bold(262, 165, "visible to queries", 13, LW)))
p.append(up(t_disk + 0.6, pill(60, 56, 116, 30, "done ✓ (default)", fs=12)) + arrow(118, 90, 118, 118, t_disk + 0.8, LIME))
p.append(fade(t_read, pill(150, 222, 80, 30, "read", stroke=LW)))
p.append(arrow(190, 218, 190, 142, t_read + 0.2))
p.append(pop(t_old, pill(238, 222, 104, 30, "old value", CORAL, CORAL, INK)))
p.append(up(t_strict + 0.4, pill(204, 56, 140, 30, "done ✓ (stricter)", stroke=LIME, fs=12)) + arrow(262, 90, 262, 118, t_strict + 0.6, LIME))
p.append(caption("safe on disk is not yet readable", t_strict + 1.2, y=285))
figs["SavedNotVisible"] = p

# ---------- 11. Failover walk ----------
t_hold = T(11, "Our leader holds", 0.3)
t_dies = T(11, "The leader dies", 4.0)
t_fail = T(11, "called failover", 6.0)
t_pick = T(11, "Pick the one", 8.0)
t_gone = T(11, "are gone", 10.5)
t_toy = T(11, "At twenty writes", 12.0)
p = [swap(t_dies, box(0, "S1", "leader", "lead"), box(0, "S1", "dead", "dead")),
     swap(t_pick + 0.4, box(1, "S2", "follower"), box(1, "S2", "new leader", "lead")), box(2, "S3", "follower")]
for n in range(5):
    y = ly(n, 68)
    label = f"{n + 1}. " + ENTRIES[n]
    mine = up(t_hold + 0.25 * n, chip(0, y, label))
    p.append(swap(t_gone, mine, chip(0, y, label, "lost")) if n >= 3 else mine)
    p.append(up(t_hold + 0.9 + 0.2 * n, chip(1, y, label)) if n < 3 else slot(1, y))
    if n < 2:
        p.append(up(t_hold + 1.5 + 0.2 * n, chip(2, y, label)))
    else:
        p.append(slot(2, y))
p.append(move(t_pick + 1.2, t_pick + 1.3, -118, 0, chip(2, ly(2, 68), "3. " + ENTRIES[2]), 0.7))
p.append(fade(t_fail, txt(180, 238, "failover: a follower takes over", 14, LW, weight=600)))
p.append(pop(t_gone + 0.3, txt(180, 258, "4 and 5 are lost", 14, CORAL, weight=600)))
p.append(caption(f"toy: {RATE} writes/s, 1 s lag: about {LOSS1} lost", t_toy + 0.5, CORAL, y=286, fs=13))
figs["Failover"] = p

# ---------- 12. Rebuild from the chain ----------
t_four = T(12, "Entry four", 0.3)
t_still = T(12, "The chain still has", 2.0)
t_again = T(12, "read the blocks again", 4.0)
t_once = T(12, "credit it once", 6.0)
t_key = T(12, "unique key", 8.0)
t_five = T(12, "Entry five", 10.5)
t_only = T(12, "Only the database", 13.0)
t_gone = T(12, "It is gone", 14.5)
p = [fade(max(t_four - 0.3, 0.1), rect(8, 10, 344, 164, P, 12, LIME))]
p.append(up(t_four, pill(18, 22, 130, 30, "4. " + ENTRIES[3], CORAL, CORAL, INK, 14)))
p.append(fade(t_still, txt(342, 38, "also on the chain", 13, LW, "end", 600)))
for k in range(4):
    x = 26 + k * 80
    p.append(fade(t_still + 0.2 * k, rect(x, 68, 68, 34, G, 6, MID) + bold(x + 34, 90, "block", 12, MUT)
                  + (line(x + 68, 85, x + 80, 85, MID, 2) if k < 3 else "")))
p.append(fade(t_still + 0.8, rect(186, 68, 68, 34, LIME, 6) + bold(220, 90, "Alice +5", 12, G)))
p.append(during(t_again, t_again + 2.0, move(t_again, t_again + 0.1, -160, 0, rect(182, 64, 76, 42, "none", 8, LW, 3), 1.4)))
p.append(arrow(220, 106, 220, 126, t_once - 0.2, LIME))
p.append(pop(t_once, pill(150, 130, 140, 30, "credited once ✓", LIME, LIME, G, 14)))
p.append(fade(t_key, txt(20, 143, "key: tx hash", 12, LW, "start", 600) + txt(20, 161, "+ log place", 12, LW, "start", 600)))
p.append(fade(t_five - 0.2, rect(8, 186, 344, 74, P, 12, CORAL)))
p.append(up(t_five, pill(18, 198, 154, 30, "5. " + ENTRIES[4], CORAL, CORAL, INK, 14)))
p.append(fade(t_only, txt(342, 218, "only in the database", 13, LW, "end", 600)))
p.append(pop(t_gone, cross(34, 244, 7) + txt(52, 249, "gone for good", 14, CORAL, "start", 600)))
p.append(caption("the chain can rebuild deposits, not trades", t_gone + 0.6, y=286, fs=13))
figs["Rebuild"] = p

# ---------- 13. Split brain ----------
t_two = T(13, "Part two", 0.3)
t_cut = T(13, "only cut off", 4.0)
t_prom = T(13, "A follower is promoted", 5.5)
t_carry = T(13, "carries on", 7.5)
t_split = T(13, "split brain", 8.5)
t_five = T(13, "Alice has five coins", 11.0)
t_each = T(13, "each lets her", 13.0)
t_shut = T(13, "Shut the old one out", 15.0)
p = [box(0, "S1", "leader", "lead"), swap(t_prom, box(2, "S2", "follower"), box(2, "S2", "leader", "lead"))]
p.append(g("out", t_cut, line(116, 35, 244, 35, LIME, 3)))
p.append(fade(t_cut, line(116, 35, 162, 35, CORAL, 3) + line(198, 35, 244, 35, CORAL, 3)
              + path("M164 24 l8 9 l-8 4 l8 10", CORAL, 3) + path("M188 24 l8 9 l-8 4 l8 10", CORAL, 3)))
p.append(fade(t_cut + 0.2, txt(180, 64, "cable cut", 13, CORAL, weight=600)))
p.append(chip(0, 76, "Alice: 5") + up(t_prom - 0.4, chip(2, 76, "Alice: 5")))
p.append(pop(t_split, pill(118, 100, 124, 34, "split brain", CORAL, CORAL, INK, 15)))
p.append(up(t_each, chip(0, 110, "Alice −5 ✓", "warn")))
p.append(up(t_each + 0.6, chip(2, 110, "Alice −5 ✓", "warn")))
p.append(fade(t_five, txt(180, 164, "she has 5", 14, LW, weight=600)))
p.append(pop(t_each + 1.1, bold(180, 190, f"took out {PAID}", 19, CORAL)))
p.append(fade(t_shut, rect(10, 10, 104, 130, G, 9, MID).replace('fill="#00463c"', 'fill="#00463c" fill-opacity="0.82"'))
         + pop(t_shut + 0.3, pill(22, 62, 80, 30, "shut out", stroke=LIME)))
p.append(up(t_shut + 0.6, pill(40, 222, 280, 32, "first shut the old leader out", stroke=LIME)))
p.append(caption("then promote the follower", t_shut + 1.1, y=282))
figs["SplitBrain"] = p

# ---------- 14 to 16. The chain nodes, in the same three columns ----------
HEIGHTS = [997, 998, 999, 1000]


def by(n):
    return 94 + n * 34


def num(v):
    return f"{v:,}"


def block(i, v, kind="ok", label=None):
    return chip(i, by(HEIGHTS.index(v)), label or num(v), kind, 28)


def holes(i, have):
    return "".join(slot(i, by(n), 28) for n, v in enumerate(HEIGHTS) if v > have)


t_log = T(14, "A chain is", 0.3)
t_copy = T(14, "builds its own", 3.0)
t_nofix = T(14, "no fixed leader", 7.0)
t_val = T(14, "a validator is picked", 9.0)
t_times = T(14, "at different times", 12.5)
t_behind = T(14, "some fall behind", 14.0)
t_head = T(14, "the head", 15.0)
p = [box(i, n, "node") for i, n in enumerate(NODES)]
for i, n in enumerate(NODES):
    p.append(slot(i, by(0), 28) + slot(i, by(1), 28) + slot(i, by(2), 28) + slot(i, by(3), 28))
    p.append(up(t_copy + 0.2 * i, block(i, 997)))
    for k, v in enumerate(HEIGHTS[1:]):
        if v <= HEADS[n]:
            t = t_val + 0.9 * k + 0.25 * i
            p.append(move(t, t + 0.05, 180 - CX[i], 68 - by(k + 1), block(i, v), 0.6))
p.append(during(t_nofix, t_val, pill(80, 62, 200, 26, "no fixed leader", stroke=LW)))
p.append(fade(t_val + 0.1, pill(80, 62, 200, 26, "a validator proposes", stroke=LIME)))
p.append(pop(t_behind, rect(298 - BW / 2 - 3, by(0) - 3, BW + 6, 34, "none", 8, CORAL, 3) + bold(298, 248, "behind", 14, CORAL)))
p.append(fade(t_head, txt(121, by(3) + 46, "head = newest block", 13, LIME, weight=600)))
p.append(caption("one log, a copy on every node", t_log + 1.0, y=287))
figs["ChainCopies"] = p

t_in = T(15, "block nine hundred and ninety nine", 1.0)
t_one = T(15, "Nodes one and two", 3.5)
t_show = T(15, "show its receipt", 6.0)
t_three = T(15, "Node three is", 7.5)
t_none = T(15, "no receipt yet", 10.0)
t_wait = T(15, "still waiting", 12.5)
t_toy = T(15, "In our toy pool", 14.0)
p = [box(i, n, "node") for i, n in enumerate(NODES)]
for i, n in enumerate(NODES):
    p.append("".join(block(i, v) for v in HEIGHTS if v <= HEADS[n]) + holes(i, HEADS[n]))
for i in range(2):
    p.append(fade(t_in + 0.2 * i, block(i, TXB, "new", f"{num(TXB)} · Alice")))
    p.append(pop(t_show + 0.3 * i, pill(CX[i] - 50, 232, 100, 28, "receipt ✓", LIME, LIME, G)))
p.append(fade(t_in, txt(180, 76, "Alice's payment is in 999", 13, LIME, weight=600)))
p.append(pop(t_three, rect(298 - BW / 2 - 3, by(0) - 3, BW + 6, 34, "none", 8, CORAL, 3)))
p.append(pop(t_none, pill(298 - 50, 232, 100, 28, "no receipt", CORAL, CORAL, INK)))
p.append(fade(t_wait, txt(298, by(2) + 19, "not here yet", 12, CORAL, weight=600)))
p.append(caption(f"toy pool: 1 lookup in {ONE_IN} comes back empty", t_toy + 0.8, CORAL, y=286, fs=13))
figs["PaymentMissing"] = p

t_ask = T(16, "ask each node", 0.5)
t_skip = T(16, "skip the ones", 3.0)
t_three = T(16, "Three blocks is", 4.5)
t_slot = T(16, "a slot every twelve", 7.0)
t_not = T(16, "not found only", 9.5)
t_sd = T(16, "The System Design", 12.0)
p = [box(0, NODES[0], "node"), box(1, NODES[1], "node"),
     swap(t_skip + 0.2, box(2, NODES[2], "node"), box(2, NODES[2], "skipped", "off"))]
for i, n in enumerate(NODES):
    lag = HEAD - HEADS[n]
    p.append(up(t_ask + 0.8 + 0.3 * i, chip(i, 98, num(HEADS[n]), "warn" if lag else "ok", 36)))
p.append(up(t_ask, pill(100, 190, 160, 34, "your newest block?", stroke=LW)))
for i in range(3):
    p.append(arrow(150 + 30 * i, 188, CX[i] + (26 if i == 0 else -26 if i == 2 else 0), 140, t_ask + 0.3, MUT))
p.append(fade(t_skip, txt(121, 82, f"head: {num(HEAD)}", 13, LIME, weight=600)))
p.append(pop(t_skip + 0.3, cross(298, 164, 9)))
p.append(fade(t_three, txt(180, 250, f"{BEHIND} blocks × {SLOT} s slots", 14, LW, weight=600)))
p.append(fade(t_slot + 0.6, txt(180, 268, f"at least {SECONDS} seconds behind", 13, CORAL, weight=600)))
p.append(caption("its \"not found\" proves nothing", t_not + 0.4, y=290))
figs["CheckHeight"] = p

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    svg = "\n".join(x for x in parts if x)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
