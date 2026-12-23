"""Generate the ds-consistency-models short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-consistency-models/figures.py \
           src/components/shorts/figures/ds-consistency-models
Histories, node heights and counts come from the sims in sims/. Animation timings come from the narration's
word timings in public/shorts/ds-consistency-models/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import chat  # noqa: E402
import converge  # noqa: E402
import histories  # noqa: E402
import pool  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-consistency-models"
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
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def packet(t, x0, y0, x1, y1, inner):
    """inner is drawn at (x1, y1); it flies there from (x0, y0) and vanishes on arrival."""
    return during(t, t + 0.75, move(t + 0.15, x0 - x1, y0 - y1, inner))


def swap(t, old, new):
    return g("out", t, old) + fade(t + 0.25, new)


def steps(times, values):
    """Show values[0] at once, then values[i] from times[i - 1] on, each replacing the last."""
    out = [g("out", times[0], values[0])]
    for i in range(1, len(values)):
        shown = fade(times[i - 1] + 0.25, values[i])
        out.append(g("out", times[i], shown) if i < len(times) else shown)
    return "".join(out)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 8 * math.cos(a + s), y2 - 8 * math.sin(a + s)) for s in (0.5, -0.5)]
    head = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}"
    return (line(x1, y1, x2, y2, color, w)
            + f'<path d="{head}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return (line(x - r, y - r, x + r, y + r, color, w) + line(x + r, y - r, x - r, y + r, color, w))


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def caption(s, d, color=LIME, y=289, fs=15):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def join(*parts):
    return "\n".join(parts)


def num(n):
    return f"{n:,}"


# ---------- the pool: the app, the load balancer, three nodes ----------
NX = dict(zip(pool.NODES, (58, 180, 302)))   # node centres
NY = 166                                      # node top


def node_box(name, state="ok", head=True, value=None, y=NY):
    x = NX[name] - 48
    stroke = {"ok": LIME, "bad": CORAL, "off": MID}[state]
    o = rect(x, y, 96, 62, P, 10, stroke, 2.5)
    if not head:
        return o + bold(NX[name], y + 37, name, 17, LW)
    o += bold(NX[name], y + 24, name, 14, MUT)
    value = value or "block " + num(pool.HEADS[name])
    return o + bold(NX[name], y + 47, value, 14, CORAL if state == "bad" else LW)


def wires(names=pool.NODES, y=NY, top=76):
    o = line(180, top, 180, 108, MID, 3)
    for n in names:
        o += line(180, 128, NX[n], y - 2, MID, 3)
    return o + rect(64, 108, 232, 22, P, 11, MID) + txt(180, 123.5, "load balancer", 12, MUT)


def app_box(inner="", y=8, label="the app"):
    return rect(96, y, 168, 66, LW, 12) + txt(180, y + 19, label, 12, G) + inner


def call(t, name, y=NY):
    """A request dot from the app to a node."""
    return packet(t, 180, 78, NX[name], y - 6, circle(NX[name], y - 6, 8, LIME, G))


def reply(t, name, s, color=LIME, ink=G, y=NY, w=74):
    """An answer chip flying from a node back to the app."""
    return packet(t, NX[name], y - 14, 180, 90, pill(180 - w / 2, 78, w, 24, s, color, color, ink, 13))


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, app_box(bold(180, 56, "block ?", 22, G))),
    wires(),
    fade(0.3, node_box("N1") + node_box("N2") + node_box("N3", "bad")),
    g("up", 0.9, pill(8, 30, 82, 34, num(pool.HEADS["N1"]), P, LIME, LW, 16) + txt(49, 80, "call one", 12, MUT)),
    g("up", 1.5, pill(270, 30, 82, 34, num(pool.HEADS["N3"]), CORAL, CORAL, INK, 16) + txt(311, 80, "call two", 12, MUT)),
    caption("backwards in time?", 2.0, LIME, 270, 19),
)

# ---------- 2 the puzzle ----------
t_reads, t_ask, t_one, t_again, t_two, t_crash, t_lie = (
    T(2, "An app", 0.2), T(2, "asks for", 2.0), T(2, "hears one", 3.2), T(2, "asks again", 4.6),
    T(2, "nine hundred", 5.6), T(2, "No node crashed", 7.4), T(2, "no node lied", 8.8))
figs["WentBackwards"] = join(
    app_box(steps([t_one + 0.6, t_two + 0.6], [bold(180, 57, "...", 24, G), bold(180, 58, num(pool.HEADS["N1"]), 28, G),
                  rect(132, 34, 96, 33, CORAL, 7) + bold(180, 58, num(pool.HEADS["N3"]), 28, INK)])),
    fade(0.2, wires()),
    "".join(fade(0.3, node_box(n, "off", head=False)) for n in pool.NODES),
    call(t_ask, "N1"),
    reply(t_one, "N1", num(pool.HEADS["N1"])),
    call(t_again, "N3"),
    reply(t_two, "N3", num(pool.HEADS["N3"]), CORAL, INK),
    "".join(pop(t_crash + 0.15 * i, node_box(n, "ok", head=False) + tick(NX[n] + 32, NY + 14)) for i, n in enumerate(pool.NODES)),
    fade(t_lie, txt(180, 252, "all running, all honest", 13, MUT)),
    caption("so why did it go back?", t_lie + 0.7),
)

# ---------- 4 which answers may a read give ----------
t_hold, t_write, t_moments, t_model, t_alone, t_ask4 = (
    T(4, "each hold", 1.0), T(4, "A new write", 3.0), T(4, "different moments", 4.4), T(4, "consistency model", 6.0),
    T(4, "So the word", 9.0), T(4, "Ask which", 10.6))
OLD, NEW = histories.OLD, histories.NEW
SX = (58, 180, 302)
server = []
for i, x in enumerate(SX):
    at = t_moments + 0.7 * i
    server.append(g("up", 0.2 + 0.15 * i, rect(x - 44, 96, 88, 66, P, 10, MID) + bold(x, 119, f"S{i + 1}", 14, MUT)))
    server.append(swap(at + 0.5, fade(0.5, bold(x, 150, str(OLD), 26, LW)), bold(x, 150, str(NEW), 26, LIME)))
    server.append(packet(at - 0.2, 180, 56, x, 112, circle(x, 112, 9, LIME, G)))
reads = []
for i, x in enumerate((SX[0], SX[2])):
    t = t_model + 0.5 * i
    reads.append(g("up", t, arrow(x, 208, x, 168, MUT, 2) + pill(x - 44, 210, 88, 30, "read: ?", P, LW, LW, 14)))
figs["WhichPromise"] = join(
    g("up", 0.2, txt(180, 20, "Alice's points", 13, MUT)),
    g("up", t_write, pill(130, 28, 100, 30, f"write {NEW}", LIME, LIME, G, 15)),
    *server,
    *reads,
    fade(t_model + 1.2, txt(180, 231, "old or new?", 13, MUT)),
    fade(t_alone, bold(180, 268, "\u201cconsistent\u201d is not enough", 15, CORAL)),
    caption("which promise?", t_ask4),
)


# ---------- timelines for cards 5 and 6 ----------
def op_bar(x0, x1, y, s, fill=P, stroke=LW, ink=LW):
    return rect(x0, y, x1 - x0, 30, fill, 8, stroke) + bold((x0 + x1) / 2, y + 20, s, 13, ink)


def axis(y):
    return arrow(56, y, 346, y, MUT, 2) + txt(336, y + 16, "time", 12, MUT)


# card 5: one copy, one instant
w, r_old, r_new = histories.ONE_COPY
X = lambda t: 26 + t * 50                                                                    # noqa: E731
INSTANT = X(3.25)
t_each, t_inst, t_hw, t_once, t_every, t_over = (
    T(5, "each operation", 1.0), T(5, "one instant", 2.6), T(5, "Herlihy", 5.2), T(5, "once a write", 7.0),
    T(5, "every read", 8.4), T(5, "A read that overlaps", 10.8))
figs["OneInstant"] = join(
    txt(30, 45, "Alice", 13, LW),
    txt(30, 105, "Bob", 13, LW),
    g("up", t_each, op_bar(X(w[3]), X(w[4]), 25, f"write {w[2]}")),
    pop(t_inst, circle(INSTANT, 40 + 15, 8, LIME, G)),
    fade(t_inst + 0.3, line(INSTANT, 63, INSTANT, 196, LIME, 2, True)),
    fade(t_hw, txt(350, 18, "Herlihy and Wing, 1990", 12, MUT, "end")),
    g("up", t_over, op_bar(X(r_old[3]), X(r_old[4]), 85, f"read {r_old[2]}")),
    g("up", t_every, op_bar(X(r_new[3]), X(r_new[4]), 85, f"read {r_new[2]}", LIME, LIME, G)),
    pop(t_every + 0.6, tick(X(r_new[4]) + 14, 100)),
    fade(0.3, txt(30, 182, "the copy", 12, MUT) + rect(X(1), 164, X(6.2) - X(1), 28, "none", 6, MID, 2, True)),
    g("grow", t_once, rect(X(1), 164, INSTANT - X(1) - 2, 28, MID, 6) + bold((X(1) + INSTANT) / 2, 183, str(OLD), 16, LW)),
    g("grow", t_once + 0.7, rect(INSTANT + 2, 164, X(6.2) - INSTANT, 28, LIME, 6) + bold((INSTANT + X(6.2)) / 2, 183, str(NEW), 16, G)),
    fade(0.3, axis(214)),
    fade(t_inst + 0.6, txt(INSTANT, 250, "it takes effect here", 13, LIME)),
    caption("before it: old. after it: new.", t_every + 1.0),
)

# card 6: sequential order need not follow the clock
w, r_old, r_new = histories.LATE_READ
X = lambda t: t * 50 + 16                                                                    # noqa: E731
t_one6, t_steps, t_clock, t_fin, t_five, t_eight, t_behind = (
    T(6, "keeps one order", 1.0), T(6, "own steps", 3.6), T(6, "need not follow", 6.0), T(6, "Alice's write can", 8.0),
    T(6, "reads five", 9.6), T(6, "reads eight", 11.0), T(6, "He is behind", 12.4))
order = histories.sequential(histories.LATE_READ, OLD)
slot_x = (74, 180, 286)
tiles = []
for slot, op in zip(slot_x, order):
    cx = X((op[3] + op[4]) / 2)
    cy = 38 if op[0] == "Alice" else 92
    s = f"{'write' if op[1] == 'w' else 'read'} {op[2]}"
    fill = LIME if op[1] == "w" else P
    tiles.append(move(t_clock + 0.2 * len(tiles), cx - slot, cy - 189,
                      rect(slot - 42, 174, 84, 30, fill, 8, LIME if op[1] == "w" else LW)
                      + bold(slot, 194, s, 13, G if op[1] == "w" else LW)))
figs["LateOrder"] = join(
    txt(30, 42, "Alice", 13, LW),
    txt(30, 96, "Bob", 13, LW),
    g("up", t_one6, op_bar(X(w[3]), X(w[4]), 23, f"write {w[2]}")),
    g("up", t_steps, op_bar(X(r_old[3]), X(r_old[4]), 77, f"read {r_old[2]}")),
    g("up", t_steps + 0.3, op_bar(X(r_new[3]), X(r_new[4]), 77, f"read {r_new[2]}")),
    fade(t_five, rect(X(r_old[3]), 77, X(r_old[4]) - X(r_old[3]), 30, "none", 8, CORAL, 3.5)),
    fade(t_eight, rect(X(r_new[3]), 77, X(r_new[4]) - X(r_new[3]), 30, "none", 8, LIME, 3.5)),
    fade(0.3, axis(126)),
    fade(t_fin, line(X(w[4]) + 1, 16, X(w[4]) + 1, 112, MUT, 1.5, True) + txt(X(w[4]) + 8, 32, "done", 12, MUT, "start")),
    fade(t_clock, txt(180, 164, "one order everyone agrees on", 13, MUT)),
    fade(t_clock, "".join(tiles)),
    fade(t_clock + 1.0, arrow(118, 189, 136, 189, MUT, 2) + arrow(224, 189, 242, 189, MUT, 2)),
    pop(t_behind, cross(56, 232) + txt(72, 237, "linearizable", 13, LW, "start")),
    pop(t_behind + 0.4, tick(220, 232) + txt(236, 237, "sequential", 13, LW, "start")),
    caption("behind, but in order", t_behind + 0.9, y=280),
)

# ---------- 7 lunch chat ----------
t_part6, t_keeps, t_alice, t_bob, t_friend, t_never, t_two7 = (
    T(7, "Part six", 0.3), T(7, "keeps that order", 3.0), T(7, "Alice asks", 5.0), T(7, "Bob says", 6.4),
    T(7, "friend says", 7.4), T(7, "Nobody sees", 8.8), T(7, "two replies", 11.0))


def bubble(x, y, s, fill=LW, ink=G):
    return rect(x, y, 130, 30, fill, 14) + bold(x + 65, y + 20, s, 14, ink)


TIMES = {chat.QUESTION: t_alice, chat.YES: t_bob, chat.NO: t_friend}
WHO = {chat.QUESTION: "Alice: lunch?", chat.YES: "Bob: yes", chat.NO: "friend: no"}
phones = []
for i, (reader, view) in enumerate(zip(("one reader", "another reader"), chat.VIEWS.values())):
    x = 16 + 180 * i
    phones.append(fade(0.2 + 0.2 * i, rect(x, 8, 148, 164, P, 14, MID) + txt(x + 74, 28, reader, 12, MUT)))
    for k, m in enumerate(view):
        t = TIMES[m] if k == 0 else (t_bob if k == 1 else t_friend)
        if k == 0:
            t = t_alice
        fill, ink = (LW, G) if m == chat.QUESTION else ((LIME, G) if m == chat.YES else (MUT, G))
        phones.append(g("up", t + 0.2 * i, bubble(x + 9, 38 + 43 * k, WHO[m], fill, ink)))
figs["LunchChat"] = join(
    *phones,
    pop(t_never, rect(62, 190, 114, 30, LIME, 14) + bold(119, 210, "Bob: yes", 14, G)
        + rect(186, 190, 114, 30, LW, 14) + bold(243, 210, "lunch?", 14, G)),
    pop(t_never + 0.7, cross(330, 205, 9, CORAL, 4)),
    fade(t_never + 0.7, txt(180, 242, "a reply before its question: never", 13, CORAL)),
    pop(t_two7, rect(12, 79, 156, 82, "none", 10, LIME, 2.5, True) + rect(192, 79, 156, 82, "none", 10, LIME, 2.5, True)),
    caption("replies: either order", t_two7 + 0.3),
)

# ---------- 8 eventual ----------
t_old, t_older, t_prom, t_stop, t_same, t_dns, t_cache = (
    T(8, "lets a read", 1.0), T(8, "even older", 3.0), T(8, "Its promise", 5.0), T(8, "If writes stop", 6.4),
    T(8, "end up the same", 7.8), T(8, "name system", 9.4), T(8, "caching shows", 13.4))
v1, v2, v3 = [v for _, v in converge.WRITES]
rows = {  # server: [(when, value)]. S3 still holds the first value while both reads happen.
    "S1": [(0.8, v2), (1.6, v3)],
    "S2": [(1.2, v2), (t_same, v3)],
    "S3": [(t_same, v3)],
}
assert t_older + 0.6 < t_stop < t_same
eventual = []
for i, (name, changes) in enumerate(rows.items()):
    x = SX[i]
    assert all(b[0] - a[0] > 0.55 for a, b in zip(changes, changes[1:]))
    eventual.append(rect(x - 44, 62, 88, 62, P, 10, MID) + bold(x, 83, name, 14, MUT))
    values = [bold(x, 113, str(v1), 24, LW)] + [bold(x, 113, str(v), 24, LIME if v == v3 else LW) for _, v in changes]
    eventual.append(steps([t for t, _ in changes], values))
figs["AgreeLater"] = join(
    fade(0.4, txt(180, 24, f"writes: {v2}, then {v3}", 14, LW)),
    pop(t_stop, pill(122, 32, 116, 24, "writes stop", P, MUT, MUT, 12)),
    *eventual,
    fade(t_same + 0.8, "".join(rect(x - 44, 62, 88, 62, "none", 10, LIME, 3) for x in SX)),
    g("out", t_stop, fade(t_old + 0.2, arrow(SX[0], 176, SX[0], 130, LIME, 2))),
    g("up", t_old, pill(14, 178, 90, 30, f"read {v3}", LIME, LIME, G, 14)),
    fade(t_old + 0.3, txt(SX[0], 226, "first, from S1", 12, MUT)),
    g("out", t_stop, fade(t_older + 0.2, arrow(SX[2], 176, SX[2], 130, CORAL, 2))),
    g("up", t_older, pill(258, 178, 90, 30, f"read {v1}", CORAL, CORAL, INK, 14)),
    fade(t_older + 0.3, txt(SX[2], 226, "then, from S3", 12, MUT)),
    pop(t_older + 0.5, bold(180, 199, "went back", 14, CORAL)),
    g("up", t_dns, rect(30, 244, 140, 30, P, 8, MID) + bold(100, 264, "DNS", 14, LW)),
    g("up", t_cache, rect(190, 244, 140, 30, P, 8, MID) + bold(260, 264, "a cache", 14, LW)),
)

# ---------- 9 monotonic reads in the pool ----------
t_back9, t_n12, t_n3, t_part7, t_c1, t_c2, t_true, t_forbid, t_never9 = (
    T(9, "Back to", 0.3), T(9, "N1 and N2", 1.4), T(9, "N3 is still", 3.2), T(9, "lagging copy", 5.0),
    T(9, "Call one", 7.0), T(9, "Call two", 8.4), T(9, "Each answer", 10.0), T(9, "monotonic reads", 11.8),
    T(9, "never go back", 13.6))
h1, h3 = pool.HEADS["N1"], pool.HEADS["N3"]
figs["MonotonicPool"] = join(
    app_box(steps([t_c1 + 0.9, t_c2 + 0.9], [bold(180, 58, "...", 24, G), bold(180, 58, num(h1), 28, G),
                  rect(132, 34, 96, 33, CORAL, 7) + bold(180, 58, num(h3), 28, INK)])),
    wires(),
    "".join(fade(0.3, node_box(n, "off", head=False)) for n in pool.NODES),
    fade(t_n12, node_box("N1") + node_box("N2")),
    fade(t_n3, node_box("N3", "bad")),
    fade(t_part7, txt(NX["N3"], 244, "still catching up", 12, CORAL)),
    call(t_c1, "N1"),
    reply(t_c1 + 0.6, "N1", num(h1)),
    call(t_c2, "N3"),
    reply(t_c2 + 0.6, "N3", num(h3), CORAL, INK),
    pop(t_true, tick(NX["N1"] + 34, NY - 6) + tick(NX["N3"] + 34, NY - 6)),
    fade(t_forbid, txt(180, 266, "promise: monotonic reads", 13, MUT)),
    caption("later reads never go back", t_never9),
)

# ---------- 10 sent, then missing ----------
t_send, t_wait, t_look, t_n3b, t_heard, t_ryw, t_next, t_there, t_again, t_gone = (
    T(10, "Alice sends", 0.3), T(10, "where it waits", 2.2), T(10, "looks it up", 3.6), T(10, "lands on N3", 4.8),
    T(10, "has not heard", 5.8), T(10, "read your writes", 7.6), T(10, "next lookup", 10.4), T(10, "it is there", 12.0),
    T(10, "Then N3 again", 13.2), T(10, "it is gone", 14.4))


def chip(i, s, ok):
    x = 14 + 114 * i
    return (rect(x, 242, 104, 26, LIME if ok else CORAL, 8) + bold(x + 52, 260, s, 13, G if ok else INK))


tx = rect(NX["N1"] - 26, 232, 52, 22, LW, 5) + bold(NX["N1"], 248, "tx", 13, G)
figs["MissingSend"] = join(
    app_box(steps([t_look], [bold(180, 55, "send a tx", 15, G), bold(180, 55, "where is my tx?", 15, G)]), label="Alice's app"),
    wires(),
    "".join(node_box(n, "ok", head=False) for n in pool.NODES),
    packet(t_send, 180, 78, NX["N1"], NY + 6, rect(NX["N1"] - 20, NY - 4, 40, 20, LIME, 5) + bold(NX["N1"], NY + 11, "tx", 13, G)),
    pop(t_send + 0.9, rect(NX["N1"] - 22, NY + 43, 44, 16, LW, 5) + bold(NX["N1"], NY + 56, "tx", 12, G))
    + fade(t_wait, txt(NX["N1"], NY - 12, "pending", 12, LIME)),
    call(t_look, "N3"),
    reply(t_n3b + 0.9, "N3", "nothing", CORAL, INK),
    pop(t_heard + 1.3, chip(0, "N3: none", False)),
    g("out", t_gone, fade(t_ryw, txt(180, 290, "read your writes: broken", 14, CORAL))),
    call(t_next, "N1"),
    reply(t_next + 0.6, "N1", "pending"),
    pop(t_there + 0.4, chip(1, "N1: there", True)),
    call(t_again, "N3"),
    reply(t_again + 0.6, "N3", "nothing", CORAL, INK),
    pop(t_gone + 0.3, chip(2, "N3: gone", False)),
    caption("seen, then gone", t_gone + 0.5, CORAL, 290, 14),
)


# ---------- 11 count it ----------
def plot(answers, y0, color, t, lo, hi):
    pts = []
    for i, v in enumerate(answers):
        x = 24 + i * 312 / (len(answers) - 1)
        y = y0 + 60 - (v - lo) * 60 / (hi - lo)
        pts.append((x, y))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x0, y_0), (x1, y1) in zip(pts, pts[1:]):
        d += f" H{x1:.1f} V{y1:.1f}"
    back = [(pts[i][0], pts[i][1]) for i in range(1, len(answers)) if answers[i] < answers[i - 1]]
    return drawn(d, t, color, 2.5), back


RUN_R = pool.run("random")[0]
RUN_S = pool.run("sticky")[0]
FIRST, N_SHOWN = 100, 36
win_r, win_s = RUN_R[FIRST:FIRST + N_SHOWN], RUN_S[FIRST:FIRST + N_SHOWN]
lo, hi = min(win_r + win_s), max(win_r + win_s)
assert pool.backwards(win_r) > 2 and pool.backwards(win_s) == 0
t_toy, t_calls, t_late, t_rand, t_220, t_stay, t_nev = (
    T(11, "toy model", 0.3), T(11, "a thousand times", 2.4), T(11, "N3 runs", 4.6), T(11, "Picking a node", 6.4),
    T(11, "two hundred and twenty", 8.4), T(11, "Staying on", 10.6), T(11, "never did", 11.8))
path_r, back_r = plot(win_r, 46, CORAL, t_rand, lo, hi)
path_s, _ = plot(win_s, 174, LIME, t_late, lo, hi)
figs["CountBack"] = join(
    fade(0.2, rect(12, 8, 336, 116, P, 10, MID) + txt(24, 30, "random node each call", 13, LW, "start")),
    fade(t_calls, txt(336, 30, f"{num(pool.CALLS)} calls", 12, MUT, "end")),
    path_r,
    "".join(pop(t_rand + 0.6 + 0.04 * i, circle(x, y, 3.5, CORAL)) for i, (x, y) in enumerate(back_r)),
    pop(t_220, bold(180, 148, f"went back {pool.RANDOM} times", 17, CORAL)),
    fade(0.4, rect(12, 160, 336, 98, P, 10, MID) + txt(24, 180, "one node, the late one", 13, LW, "start")),
    path_s,
    pop(t_nev, bold(180, 282, f"went back {pool.STICKY} times", 17, LIME)),
    fade(t_late, txt(336, 180, "N3 lags", 12, MUT, "end")),
    fade(t_stay, rect(12, 160, 336, 98, "none", 10, LIME, 2.5)),
)

# ---------- 12 sticky routing ----------
t_first, t_same12, t_may, t_never12, t_holds, t_weak, t_dies, t_moves, t_falls = (
    T(12, "sticky routing", 1.0), T(12, "Send all", 2.4), T(12, "may be late", 4.6), T(12, "never goes back", 6.6),
    T(12, "it holds", 8.0), T(12, "weak spot", 10.0), T(12, "If N1 dies", 11.2), T(12, "moves to N3", 12.4),
    T(12, "falls back", 13.6))
figs["StickyNode"] = join(
    app_box(steps([t_falls + 0.3], [bold(180, 58, num(h1), 28, G),
                  rect(132, 34, 96, 33, CORAL, 7) + bold(180, 58, num(h3), 28, INK)]), label="Alice's app"),
    wires(),
    node_box("N2", "off"),
    node_box("N3", "off"),
    node_box("N1"),
    fade(t_first, line(180, 128, NX["N1"], NY - 2, LIME, 4)),
    "".join(call(t_same12 + 0.7 * i, "N1") for i in range(3)),
    g("out", t_dies, pop(t_holds, rect(NX["N1"] - 24, 236, 48, 22, LW, 5) + bold(NX["N1"], 252, "tx", 13, G))
      + pop(t_never12, pill(136, 236, 150, 24, "never goes back", P, LIME, LIME, 13))),
    g("out", t_dies, fade(t_weak, txt(180, 281, "but what if N1 fails?", 14, MUT))),
    fade(t_dies, node_box("N1", "off", value="down") + cross(NX["N1"] + 32, NY + 14, 8)
         + line(180, 128, NX["N1"], NY - 2, MID, 4)),
    fade(t_moves, line(180, 128, NX["N3"], NY - 2, CORAL, 4) + node_box("N3", "bad")),
    call(t_moves + 0.2, "N3"),
    reply(t_moves + 0.9, "N3", num(h3), CORAL, INK),
    caption(f"{num(h1)} then {num(h3)}", t_falls + 0.6, CORAL),
)

# ---------- 13 remember the highest block ----------
t_app, t_keep, t_askb, t_not, t_lacks, t_try, t_run, t_gw = (
    T(13, "in the app", 1.0), T(13, "Keep the highest", 2.4), T(13, "Ask for the balance", 4.4), T(13, "not at latest", 5.8),
    T(13, "A node without", 7.0), T(13, "try another", 9.0), T(13, "toy run", 10.4), T(13, "System Design", 12.4))
q = f"balance at {num(h1)}"
figs["AtBlock"] = join(
    app_box(steps([t_keep], [bold(180, 57, "latest?", 18, G),
                  bold(180, 48, "highest seen", 12, G) + bold(180, 68, num(h1), 20, G)])),
    wires(),
    node_box("N1", "ok"),
    node_box("N2", "ok"),
    node_box("N3", "bad"),
    g("up", t_askb, pill(8, 80, 134, 24, q, LIME, LIME, G, 12)),
    g("out", t_lacks, fade(t_not, txt(352, 96, "not \u201clatest\u201d", 13, MUT, "end"))),
    call(t_askb + 0.6, "N3"),
    reply(t_lacks + 0.3, "N3", "error", CORAL, INK),
    pop(t_lacks, cross(NX["N3"] + 34, NY - 4, 8)),
    call(t_try, "N2"),
    reply(t_try + 0.7, "N2", "answer"),
    pop(t_try + 0.8, tick(NX["N2"] + 34, NY - 4)),
    fade(t_run, bold(180, 250, f"toy run: went back {pool.FLOOR} times", 14, LIME)
         + txt(180, 268, f"{pool.FLOOR_ERRORS} of {num(pool.CALLS)} calls tried again", 13, MUT)),
    fade(t_gw, txt(180, 287, "a gateway can choose the node", 12, MUT)),
)

# ---------- 14 block tags ----------
t_tags, t_undo, t_latest, t_safe, t_fin, t_hand, t_short, t_choose = (
    T(14, "latest, safe", 1.4), T(14, "how hard", 3.6), T(14, "A reorg can drop", 5.0), T(14, "Safe holds", 6.8),
    T(14, "Finalized stays", 10.4), T(14, "by hand", 12.0), T(14, "Blockchain short", 13.0), T(14, "does not choose", 15.6))


def rung(y, name, note, note2, stroke):
    return (rect(48, y, 300, 56, P, 10, stroke, 2.5) + bold(64, y + 34, name, 16, LW, "start")
            + txt(336, y + 25, note, 12, MUT, "end") + txt(336, y + 43, note2, 12, MUT, "end"))


figs["TagLadder"] = join(
    g("up", 0.6, rung(8, "finalized", "stays, unless people", "step in by hand", LIME)),
    g("up", 0.4, rung(72, "safe", "holds if honest majority,", "messages on time", LW)),
    g("up", 0.2, rung(136, "latest", "a reorg", "can drop it", CORAL)),
    drawn("M24 188 V20 m-8 10 l8 -10 l8 10", t_undo, LIME, 3),
    fade(t_undo + 0.3, txt(8, 210, "harder to undo", 13, LIME, "start")),
    pop(t_latest, cross(150, 164, 7)),
    fade(t_safe, rect(48, 72, 300, 56, "none", 10, LW, 4)),
    fade(t_fin, rect(48, 8, 300, 56, "none", 10, LIME, 4)),
    pop(t_hand, tick(170, 36)),
    fade(t_short, txt(348, 210, "see: finality", 12, MUT, "end")),
    g("up", t_choose, pill(20, 224, 150, 30, "which answer: tag", P, LW, LW, 13) + pill(190, 224, 150, 30, "which node: ?", P, CORAL, CORAL, 13)),
    caption("a tag does not pick a node", t_choose + 0.6),
)

# ---------- 15 the ladder of models ----------
t_high, t_cost, t_cut, t_keepa, t_hurt, t_price, t_pay, t_spend = (
    T(15, "Higher rungs", 0.3), T(15, "cost more", 1.8), T(15, "network is cut", 3.0), T(15, "keep every node", 4.6),
    T(15, "what would hurt", 6.4), T(15, "A price ticker", 7.8), T(15, "Your own payment", 9.6), T(15, "A check before", 12.0))


def step_row(y, name, anomaly, stroke=MID):
    return rect(12, y, 336, 42, P, 9, stroke) + bold(24, y + 26, name, 14, LW, "start") + txt(336, y + 26, anomaly, 12, CORAL, "end")


def half(x, y, name, anomaly):
    return rect(x, y, 165, 46, P, 9, MID) + bold(x + 82.5, y + 19, name, 13, LW) + txt(x + 82.5, y + 37, anomaly, 12, CORAL)


def glow(x, y, w, h):
    return rect(x, y, w, h, "none", 9, LIME, 4)


figs["ModelLadder"] = join(
    g("up", t_high + 1.0, step_row(8, "linearizable", "no old answers")),
    g("up", t_high + 0.75, step_row(56, "sequential", "reads can be late")),
    g("up", t_high + 0.5, step_row(104, "causal", "replies in either order")),
    g("up", t_high + 0.25, half(12, 152, "read your writes", "others may miss it") + half(183, 152, "monotonic reads", "may lag behind")),
    g("up", t_high, step_row(204, "eventual", "can go back in time")),
    g("out", t_hurt, fade(t_cut, line(8, 101, 352, 101, CORAL, 3, True))),
    g("out", t_hurt, fade(t_keepa, txt(180, 266, "cut network: top two must hold back", 13, CORAL))),
    g("out", t_pay, fade(t_price, glow(12, 204, 336, 42) + bold(180, 270, "price ticker: eventual", 15, LIME))),
    g("out", t_spend, fade(t_pay, glow(12, 152, 165, 46) + glow(183, 152, 165, 46) + bold(180, 270, "your payments: sessions", 15, LIME))),
    fade(t_spend, glow(12, 8, 336, 42) + bold(180, 270, "spending money: linearizable", 15, LIME)),
)

# ---------- 16 Bob ----------
t_covers, t_stays, t_sees, t_bobapp, t_finds, t_both, t_shop, t_chain, t_final = (
    T(16, "covers only", 1.0), T(16, "Alice stays", 2.8), T(16, "sees her payment", 4.0), T(16, "Bob's app", 5.6),
    T(16, "finds nothing", 6.8), T(16, "Both got", 8.0), T(16, "should not trust", 9.6), T(16, "checks the chain", 11.2),
    T(16, "waits for", 12.0))


def phone(x, who):
    return rect(x, 8, 140, 82, LW, 12) + txt(x + 70, 28, who, 12, G)


AX, BX = NX["N1"], NX["N3"]
figs["BobView"] = join(
    phone(8, "Alice's app"),
    phone(212, "Bob's app"),
    rect(AX - 48, NY, 96, 62, P, 10, LIME, 2.5) + bold(AX, NY + 37, "N1", 17, LW),
    rect(BX - 48, NY, 96, 62, P, 10, LIME, 2.5) + bold(BX, NY + 37, "N3", 17, LW),
    fade(t_covers, txt(180, 116, "her own session only", 12, MUT)),
    fade(t_stays, line(AX, 92, AX, NY - 2, LIME, 4)),
    packet(t_stays + 0.3, AX, 96, AX, NY - 8, circle(AX, NY - 8, 8, LIME, G)),
    fade(t_bobapp, line(BX, 92, BX, NY - 2, MUT, 4)),
    packet(t_bobapp + 0.3, BX, 96, BX, NY - 8, circle(BX, NY - 8, 8, LW, G)),
    pop(t_sees, bold(78, 60, "paid Bob", 17, G) + tick(78, 76, "#00463c")),
    pop(t_finds, rect(224, 42, 116, 36, CORAL, 8) + bold(282, 65, "nothing yet", 14, INK)),
    pop(t_both, tick(AX + 34, NY + 14) + tick(BX + 34, NY + 14)),
    fade(t_shop, txt(180, 62, "\u2260", 30, CORAL)),
    g("up", t_chain, pill(10, 240, 140, 28, "check the chain", P, LIME, LW, 13)),
    g("up", t_final, pill(210, 240, 140, 28, "wait for final", LIME, LIME, G, 13)),
    fade(t_final, arrow(156, 254, 204, 254, LW, 2.5)),
    caption("his view is his own", t_shop, y=290),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
