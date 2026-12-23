"""Generate the sd-queues short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-queues/figures.py src/components/shorts/figures/sd-queues
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-queues/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-queues"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


REPLY, PULL, BURST, AGAIN, SLOWJ, ORDER, POISON, AGE, CATCH = (read(f + ".out") for f in (
    "reply", "pull", "burst", "redeliver", "slow", "order", "poison", "age", "catchup"))
DIRECT_MS = int(find(REPLY, r"direct call: reply after (\d+) ms")[0][0])
SAVE_MS = int(find(REPLY, r"save a job: reply after (\d+) ms")[0][0])
TAKES = [(int(t), w, int(j)) for t, w, j in find(PULL, r"t=(\d+) (\w+) takes job (\d+)")]
FINISH = [(int(t), w, int(j)) for t, w, j in find(PULL, r"t=(\d+) (\w+) finished job (\d+)")]
PULL_DONE = dict(zip(("fast", "middle", "slow"), map(int, find(PULL, r"done after \d+ s: fast (\d+) middle (\d+) slow (\d+)")[0])))
PEAK, EMPTY_AFTER, LONGEST = map(int, find(BURST, r"workers 4: peak queue (\d+), empty (\d+) s after the rush, longest wait (\d+) s")[0])
PEAK8, EMPTY8, LONGEST8 = map(int, find(BURST, r"workers 8: peak queue (\d+), empty (\d+) s after the rush, longest wait (\d+) s")[0])
SERIES = [tuple(map(int, p.split(":"))) for p in find(BURST, r"series (.+)")[0][0].split()]
BOB_TWICE, BOB_ONCE = [int(x[0]) for x in find(AGAIN, r"  Bob has (\d+)")]
JOB_S, HIDE_S = map(int, find(SLOWJ, r"job takes (\d+) s, hidden for (\d+) s")[0])
BEAT_S = int(find(SLOWJ, r"heartbeat every (\d+) s: workers start at \[0\]")[0][0])
L_FIRST, L_SECOND = map(int, find(ORDER, r"sent: (\d+) then (\d+)")[0])
TRIES, P_DONE, P_WAIT = map(int, find(POISON, r"keeps order, no limit: after (\d+) tries, done (\d+), still waiting (\d+)")[0])
LIM_DONE, LIM_BAD = map(int, find(POISON, r"keeps order, limit 3: done (\d+), set aside \[(\d+)\], waiting 0, tries \d+")[0])
N_JOBS = int(find(POISON, r"jobs (\d+)")[0][0])
LIMIT = int(find(POISON, r"keeps order, limit (\d+): .*")[0][0])
W_FEW, W_MORE = [int(x[0]) for x in find(BURST, r"workers (\d+): peak queue .*")]
BUSY_N, BUSY_R, BUSY_OLD = find(AGE, r"busy queue: (\d+) waiting, (\d+) done a second, oldest ([\d.]+) s")[0]
STUCK_N, STUCK_MIN = map(int, find(AGE, r"stuck queue: (\d+) waiting, workers stopped, oldest (\d+) min")[0])
ARRIVE, DOWN, BACKLOG = map(int, find(CATCH, r"arrivals (\d+) a second, stopped (\d+) s, backlog (\d+)")[0])
CLEAR = {int(c): int(h) for c, h in find(CATCH, r"capacity (\d+) a second: clear after (\d+) h")}
BASE, RUSH, RUSH_FROM, RUSH_TO, PER_WORKER = map(int, find(BURST, r"rates base (\d+) rush (\d+) from (\d+) to (\d+) per worker (\d+)")[0])
SPEEDS = dict(zip(("fast", "middle", "slow"), find(PULL, r"seconds a job fast (\d+) middle (\d+) slow (\d+)")[0]))
TIGHT, SPARE = sorted(CLEAR)
assert HIDE_S == _facts.SQS_HIDE_SECONDS == 30 and (BOB_TWICE, BOB_ONCE) == (10, 5) and LIM_BAD == 3


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.3, new)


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


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    """A straight horizontal or vertical arrow."""
    if y1 == y2:
        s = 8 if x2 > x1 else -8
        return line(f"M{x1:g} {y1:g} H{x2:g} m{-s:g} -7 l{s:g} 7 l{-s:g} 7", color, w)
    s = 8 if y2 > y1 else -8
    return line(f"M{x1:g} {y1:g} V{y2:g} m-7 {-s:g} l7 {s:g} l7 {-s:g}", color, w)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def box(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=14, sub=None, subink=MUT):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 4, s, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, subink)


def job(x, y, label, w=30, h=26, fill=LW, ink=G, fs=13):
    """A job ticket, top left at (x, y)."""
    return rect(x, y, w, h, fill, 6) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
parts = [
    box(8, 112, 76, 60, "API", LW, None, G, 17),
    rect(108, 106, 144, 72, P, 12, LIME, 2.5),
    txt(180, 96, "queue", 14, LIME, weight=600),
    arrow(86, 142, 104, 142), arrow(256, 124, 272, 124), arrow(256, 164, 272, 164),
    box(276, 98, 76, 46, "worker", P, LW, LW, 14),
    box(276, 150, 76, 46, "worker", P, LW, LW, 14),
]
for i in range(4):
    x = 116 + 33 * i
    parts.append(move(0.5 + 0.35 * i, 46 - x - 15, 0, job(x, 129, 4 - i)))
parts += [
    cap("accept now, work later", 2.2, y=246, fs=17),
    g("fade", 0.3, txt(46, 196, "answers fast", 13, MUT) + txt(314, 224, "own pace", 13, MUT)),
]
figs["Cover"] = join(*parts)

# ---------- 2 Alice waits ----------
t_pays, t_asks, t_waits, t_slow, t_restart, t_err, t_did = (
    T(2, "Alice pays", 0.4), T(2, "asks the payout", 3.0), T(2, "waits for", 4.6), T(2, "is slow", 6.4),
    T(2, "restarts", 7.8), T(2, "shows an error", 9.4), T(2, "Did Bob", 11.0))
parts = [
    g("up", 0.1, rect(10, 22, 96, 182, "#fff", 16) + rect(40, 30, 36, 5, MUT, 2) + txt(58, 62, "Alice", 14, G, weight=600)),
    g("pop", t_pays, rect(18, 80, 80, 34, LIME, 9) + txt(58, 102, "Pay Bob 5", 13, G, weight=600)),
    during(t_pays + 0.5, t_err - 0.1, circle(58, 152, 17, "none", MUT, 5) + g("fade", t_pays + 0.5,
           '<path class="spin" d="M58 135 A17 17 0 0 1 75 152" fill="none" stroke="#00463c" stroke-width="5" stroke-linecap="round"/>')),
    g("pop", t_err, rect(18, 134, 80, 40, CORAL, 9) + txt(58, 159, "error", 15, INK, weight=600)),
    g("up", 0.2, box(132, 90, 82, 58, "API", P, LW, LW, 16)),
    g("up", 0.3, box(264, 90, 90, 58, "payout", P, LW, LW, 14, "service")),
    drawn("M108 104 H128 m-8 -6 l8 6 l-8 6", t_pays + 0.4, LIME, 3),
    drawn("M218 108 H258 m-8 -6 l8 6 l-8 6", t_asks, LIME, 3),
    g("fade", t_waits, txt(173, 172, "waiting...", 14, MUT)),
    g("fade", t_slow, box(264, 90, 90, 58, "payout", CORAL, CORAL, INK, 14, "slow", INK)),
    g("fade", t_restart, box(264, 90, 90, 58, "payout", P, CORAL, CORAL, 14, "restarting", CORAL)
      + line("M258 74 H330", "none", 1)),
    g("pop", t_restart + 0.2, cross(238, 108, 8)),
    g("pop", t_did, rect(132, 204, 212, 46, P, 10, CORAL, 2) + txt(238, 233, "did Bob get paid?", 15, LW, weight=600)),
    cap("waiting ties two services together", t_did + 1.0, y=284, color=CORAL),
]
figs["PayWaits"] = join(*parts)

# ---------- 4 the ticket rail ----------
t_rail, t_clip, t_walk, t_saves, t_reply, t_save_ms, t_wait_ms = (
    T(4, "ticket rail", 1.0), T(4, "clips up", 3.0), T(4, "walks away", 4.2), T(4, "saves a job", 6.0),
    T(4, "replies at once", 8.0), T(4, "twenty milliseconds", 12.0), T(4, "three seconds", 14.0))
parts = [
    g("up", 0.1, rect(8, 24, 74, 108, "#fff", 12) + txt(45, 46, "Alice", 14, G, weight=600)),
    g("up", 0.2, box(122, 46, 68, 56, "API", P, LW, LW, 16)),
    g("fade", t_rail, line("M204 36 H352", LW, 4) + txt(278, 24, "queue", 14, LIME, weight=600)),
    drawn("M84 62 H118 m-8 -6 l8 6 l-8 6", t_saves - 0.6, LIME, 3),
    g("fade", t_saves, move(t_saves + 0.2, -90, 20,
                              line("M262 36 V52", MUT, 2) + rect(214, 50, 96, 48, LW, 8)
                              + txt(262, 70, "pay Bob 5", 13, G, weight=600) + txt(262, 88, "job pay-7", 12, G, code=True))),
    g("fade", t_reply, line("M120 92 H88 m8 -6 l-8 6 l8 6", LIME, 3)),
    g("out", t_reply + 0.2, g("pop", 0.5, rect(13, 74, 64, 30, LIME, 8) + txt(45, 94, "Pay Bob", 13, G, weight=600))),
    g("pop", t_reply + 0.3, rect(13, 66, 64, 46, LIME, 8) + txt(45, 86, "got it", 13, G, weight=600) + tick(45, 100, G, 3)),
    g("up", t_reply + 1.1, box(232, 116, 90, 38, "worker", P, MUT, MUT, 14)),
    drawn("M277 112 V102 m-6 8 l6 -8 l6 8", t_reply + 1.6, MUT, 2.5),
    g("fade", t_save_ms - 0.8, txt(12, 190, "Alice waits for:", 13, MUT, "start")),
    g("fade", t_save_ms - 0.3, txt(12, 216, "saving a job", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_save_ms:.2f}s" x="112" y="204" width="4" height="16" fill="{LIME}"/>',
    g("fade", t_save_ms + 0.2, txt(124, 217, f"{SAVE_MS} ms", 14, LIME, "start", weight=600)),
    g("fade", t_wait_ms - 0.4, txt(12, 244, "the direct call", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_wait_ms:.2f}s" x="112" y="232" width="158" height="16" rx="1" fill="{CORAL}"/>',
    g("fade", t_wait_ms + 0.7, txt(278, 245, f"{DIRECT_MS:,} ms", 14, CORAL, "start", weight=600)),
    g("fade", t_wait_ms + 1.1, txt(180, 274, "toy times, made up", 12, MUT)),
]
figs["WriteDown"] = join(*parts)

# ---------- 5 workers pull ----------
t_work, t_bal, t_pull, t_after, t_fast, t_mid, t_slowest, t_guess = (
    T(5, "called workers", 1.0), T(5, "load balancer", 3.0), T(5, "Here each worker", 6.0), T(5, "after eight seconds", 8.0),
    T(5, "fast worker", 10.0), T(5, "middle one", 11.5), T(5, "slow one", 12.8), T(5, "Nobody had", 14.0))
COLS = [(n, x, f"{SPEEDS[n]} s a job") for n, x in (("fast", 16), ("middle", 133), ("slow", 250))]
t0, t1 = t_pull, max(t_slowest + 0.4, t_pull + 3.5)


def simt(s):
    return t0 + (t1 - t0) * s / 8


def qpos(j):
    i = j - 1
    return 30 + 30 * (i % 10), 34 + 32 * (i // 10)


parts = [g("fade", 0.1, rect(20, 26, 320, 76, P, 10, MID) + txt(180, 20, "queue of jobs", 13, MUT))]
for name, x, speed in COLS:
    parts.append(g("up", t_work, box(x, 156, 94, 62, name, P, LW, LW, 15, speed)))
taken = {j: (t, w) for t, w, j in TAKES}
for j in range(1, 21):
    x, y = qpos(j)
    square = job(x, y, j, 26, 26, LW, G, 12)
    if j not in taken:
        parts.append(g("pop", 0.15 + 0.02 * j, square))
        continue
    t, w = taken[j]
    wx = dict((n, x_) for n, x_, _ in COLS)[w] + 34
    fin = next((ft for ft, fw, fj in FINISH if fj == j), None)
    parts.append(g("pop", 0.15 + 0.02 * j, g("out", simt(t) - 0.05, square)))
    ride = move(simt(t) + 0.02, x - wx, y - 124, job(wx, 124, j, 26, 26, LIME, G, 12))
    if fin is None:
        parts.append(g("fade", simt(t), ride))
    else:
        gap = simt(fin) - simt(t)
        parts.append(g("out", simt(fin) - 0.1, g("fade", simt(t), ride)) if gap > 0.45 else during(simt(t), simt(t) + gap, ride))
for name, x, _ in COLS:
    ends = [ft for ft, fw, _ in FINISH if fw == name]
    assert len(ends) == PULL_DONE[name]
    stamps = [0.2] + [simt(e) for e in ends]
    for k, start in enumerate(stamps):
        label = txt(x + 47, 250, f"done {k}", 15, LIME, weight=600)
        if k + 1 < len(stamps):
            parts.append(during(start, stamps[k + 1] - 0.15, label))
        else:
            parts.append(g("fade", start, label))
for (name, x, _), t in zip(COLS, (t_fast, t_mid, t_slowest)):
    parts.append(g("pop", t + 0.3, rect(x, 232, 94, 26, "none", 8, LIME, 2)))
parts.append(cap("toy model: each pulls when free", t_guess, y=284))
figs["PullWorkers"] = join(*parts)

# ---------- 6 the burst ----------
t_rush, t_ten, t_fifty, t_four, t_fill, t_end, t_drain, t_empty, t_nobody, t_longer = (
    T(6, "Now a rush", 0.4), T(6, "ten a second", 2.0), T(6, "then fifty", 3.4), T(6, "Four workers", 5.6),
    T(6, "The queue fills", 7.6), T(6, "When the rush ends", 10.0), T(6, "drains", 11.2), T(6, "ninety seconds", 12.8),
    T(6, "Nobody was", 14.6), T(6, "waited longer", 16.0))


def bx(sec):
    return 46 + 296 * sec / 160


def qy(n):
    return 152 - 112 * n / PEAK


ser = dict(SERIES)
CAPACITY = 4 * PER_WORKER
DRAINED = RUSH_TO + EMPTY_AFTER
assert ser[RUSH_FROM] == 0 and ser[RUSH_TO] == PEAK and ser[DRAINED] == 0
parts = [
    g("fade", 0.1, line("M46 30 V152 H344", MID, 2) + txt(46, 20, "jobs waiting", 13, MUT, "start")
      + txt(40, 156, "0", 12, MUT, "end") + txt(40, 254, "0", 12, MUT, "end")
      + line("M46 250 H344", MID, 2) + txt(46, 186, "jobs arriving each second", 13, MUT, "start")),
    g("fade", t_fifty, rect(bx(RUSH_FROM), 30, bx(RUSH_TO) - bx(RUSH_FROM), 122, MID, 0) + txt((bx(RUSH_FROM) + bx(RUSH_TO)) / 2, 168, "rush", 13, CORAL)),
    g("fade", t_ten, rect(bx(0), 238, bx(RUSH_FROM) - bx(0), 12, LW, 1) + txt(bx(10), 221, BASE, 13, LW)),
    g("up", t_fifty, rect(bx(RUSH_FROM), 194, bx(RUSH_TO) - bx(RUSH_FROM), 56, CORAL, 1) + txt((bx(RUSH_FROM) + bx(RUSH_TO)) / 2, 213, RUSH, 14, INK, weight=600)),
    g("fade", t_fifty + 0.5, rect(bx(RUSH_TO), 238, bx(160) - bx(RUSH_TO), 12, LW, 1) + txt(bx(75), 221, BASE, 13, LW)),
    g("fade", t_four, line(f"M46 {250 - 56 * CAPACITY / RUSH:g} H344", LIME, 2, True) + txt(344, 222, f"4 workers finish {CAPACITY}", 13, LIME, "end")),
    drawn(f"M{bx(0):g} {qy(0):g} H{bx(RUSH_FROM):g}", t_ten + 0.4, LIME, 3.5),
    drawn(f"M{bx(RUSH_FROM):g} {qy(0):g} L{bx(RUSH_TO):g} {qy(PEAK):g}", t_fill, CORAL, 3.5),
    g("pop", t_fill + 0.7, circle(bx(RUSH_TO), qy(PEAK), 5, CORAL) + txt(bx(RUSH_TO) + 10, qy(PEAK) + 4, f"{PEAK} jobs", 15, CORAL, "start", weight=600)),
    drawn(f"M{bx(RUSH_TO):g} {qy(PEAK):g} L{bx(DRAINED):g} {qy(0):g}", t_drain, LIME, 3.5),
    drawn(f"M{bx(DRAINED):g} {qy(0):g} H344", t_drain + 0.6, LIME, 3.5),
    g("pop", t_empty, circle(bx(DRAINED), qy(0), 5, LIME) + txt(bx(DRAINED) + 6, qy(0) - 34, f"empty {EMPTY_AFTER} s", 13, LIME, weight=600)
      + txt(bx(DRAINED) + 6, qy(0) - 18, "after rush", 13, LIME, weight=600)),
    g("fade", t_longer - 0.4, txt(240, 62, f"longest wait {LONGEST} s", 14, LW)),
    cap("toy model: nobody turned away", t_nobody, y=282),
]
figs["BurstDrain"] = join(*parts)

# ---------- 7 each side alone ----------
t_disk, t_each, t_restart, t_keeps, t_wait, t_rush, t_add, t_leave, t_toy, t_ten = (
    T(7, "keeps each job", 1.0), T(7, "neither side", 2.8), T(7, "Restart every worker", 4.6), T(7, "keeps accepting", 6.0),
    T(7, "jobs wait", 7.2), T(7, "rush is too big", 8.8), T(7, "add workers", 10.0), T(7, "leave the API", 11.0),
    T(7, "eight workers", 13.0), T(7, "ten seconds", 15.0))
parts = [
    g("up", 0.1, box(8, 56, 68, 56, "API", P, LW, LW, 16)),
    g("up", 0.2, rect(106, 46, 134, 76, P, 12, LIME, 2.5) + txt(173, 34, "durable queue", 13, LIME, weight=600)),
    drawn("M80 84 H102 m-8 -6 l8 6 l-8 6", t_disk - 0.4, LIME, 3),
    drawn("M244 84 H266 m-8 -6 l8 6 l-8 6", t_each - 0.3, LIME, 3),
]
for i in range(4):
    parts.append(g("pop", t_disk + 0.15 * i, job(112 + 31 * i, 58, "", 28, 24)))
for i in range(4):
    parts.append(g("pop", t_keeps + 0.25 * i, job(112 + 31 * i, 88, "", 28, 24, LIME)))
WK = [(262 + 46 * (i // 4), 24 + 32 * (i % 4)) for i in range(8)]
parts.append(g("fade", 0.3, txt(284, 14, "workers", 13, MUT)))
for i, (x, y) in enumerate(WK[:4]):
    up = box(x, y, 44, 28, f"w{i + 1}", P, LW, LW, 13)
    parts.append(g("up", 0.25 + 0.05 * i, up))
    parts.append(during(t_restart + 0.1 * i, t_rush - 0.2, rect(x, y, 44, 28, P, 10, CORAL) + cross(x + 22, y + 14, 6)))
    parts.append(g("fade", t_rush, up))
parts.append(during(t_restart, t_rush - 0.2, txt(284, 168, "restarting", 13, CORAL, weight=600)))
for i, (x, y) in enumerate(WK[4:]):
    parts.append(g("pop", t_add + 0.18 * i, box(x, y, 44, 28, f"w{i + 5}", LIME, LIME, G, 13)))
parts += [
    g("pop", t_keeps, rect(8, 122, 84, 26, LIME, 8) + txt(50, 140, "accepting", 13, G, weight=600)),
    g("fade", t_leave, txt(50, 172, "API unchanged", 13, MUT)),
    g("fade", t_toy - 0.3, txt(12, 204, "after the rush, queue empties in", 13, MUT, "start")),
    g("fade", t_toy, txt(12, 232, f"{W_FEW} workers", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_toy + 0.2:.2f}s" x="86" y="220" width="190" height="16" rx="3" fill="{LW}"/>',
    g("fade", t_toy + 0.8, txt(284, 233, f"{EMPTY_AFTER} s", 14, LW, "start", weight=600)),
    g("fade", t_ten - 0.5, txt(12, 258, f"{W_MORE} workers", 13, LIME, "start")),
    f'<rect class="grow" style="--d:{t_ten - 0.2:.2f}s" x="86" y="246" width="{190 * EMPTY8 / EMPTY_AFTER:.1f}" height="16" rx="3" fill="{LIME}"/>',
    g("fade", t_ten + 0.4, txt(116, 259, f"{EMPTY8} s", 14, LIME, "start", weight=600)),
    cap("toy model, made up rates", t_ten + 1.0, y=288, color=MUT, fs=13),
]
figs["ScaleApart"] = join(*parts)

# ---------- 8 hidden, not deleted ----------
t_take, t_nodel, t_hides, t_finish, t_gone, t_die, t_back, t_amazon, t_thirty = (
    T(8, "takes a job", 0.6), T(8, "not delete", 2.6), T(8, "hides it", 3.6), T(8, "says done", 6.0), T(8, "job is gone", 7.0),
    T(8, "Die first", 8.4), T(8, "shows up again", 9.6), T(8, "Amazon's", 11.8), T(8, "thirty seconds", 13.4))
parts = [
    g("fade", 0.1, rect(8, 22, 154, 196, P, 12, LIME) + txt(85, 44, "queue", 14, LIME, weight=600)),
    g("fade", 0.1, txt(266, 44, "workers", 14, MUT, weight=600)),
]


def slot(y, name):
    return g("pop", 0.3, job(22, y, name, 126, 34, LW, G, 14))


def hidden(y, name):
    return rect(22, y, 126, 34, P, 6, MUT, 2, True) + txt(85, y + 22, name + " hidden", 13, MUT)


A, B = 62, 122
# job A: taken, finished, deleted
parts += [
    g("out", t_hides, slot(A, "job A")),
    during(t_hides + 0.1, t_gone - 0.2, hidden(A, "job A")),
    g("out", t_back + 0.4, g("pop", 0.35, job(22, B, "job B", 126, 34, LW, G, 14))) if False else "",
    g("up", 0.3, box(200, 62, 132, 44, "worker one", P, LW, LW, 14)),
    g("out", t_gone - 0.2, g("fade", t_take, move(t_take + 0.1, -124, 0, rect(166, 72, 30, 24, LIME, 5) + txt(181, 89, "A", 13, G, weight=600)))),
    g("pop", t_finish, rect(236, 112, 60, 26, LIME, 8) + txt(266, 130, "done", 13, G, weight=600)),
    g("pop", t_gone, txt(85, A + 22, "job A deleted", 13, LIME, weight=600)),
]
# job B: taken, worker dies, returns, second worker
parts += [
    g("out", t_die - 0.4, slot(B, "job B")),
    during(t_die - 0.3, t_back - 0.1, hidden(B, "job B")),
    g("up", 0.4, box(200, 150, 132, 44, "worker two", P, LW, LW, 14)),
    during(t_die - 0.3, t_die + 0.3, rect(166, 160, 30, 24, LIME, 5) + txt(181, 177, "B", 13, G, weight=600)),
    g("fade", t_die, box(200, 150, 132, 44, "worker two", CORAL, CORAL, INK, 14) ),
    g("pop", t_die + 0.2, cross(343, 172, 7)),
    g("fade", t_back, job(22, B, "job B is back", 126, 34, LIME, G, 14)),
    g("pop", t_back + 0.7, box(200, 204, 132, 40, "worker three", P, LIME, LIME, 14)),
    drawn(f"M150 {B + 24} L196 222", t_back + 1.1, LIME, 3),
    g("fade", t_thirty - 0.5, txt(16, 262, "hidden by default:", 13, MUT, "start")),
    g("pop", t_thirty, rect(132, 246, 58, 24, LW, 7) + txt(161, 263, f"{HIDE_S} s", 14, G, weight=600)),
    g("fade", t_thirty + 0.2, txt(196, 263, "Amazon SQS", 13, MUT, "start")),
    cap("done deletes it, silence brings it back", t_thirty + 0.9, y=292, fs=14),
]
figs["HiddenJob"] = join(*parts)

# ---------- 9 twice ----------
t_pays, t_crash, t_back, t_second, t_ten, t_name, t_promise = (
    T(9, "pays Bob", 0.8), T(9, "crashes before", 2.6), T(9, "job comes back", 5.0), T(9, "Worker two", 6.6),
    T(9, "Bob has ten", 8.4), T(9, "at least once", 10.6), T(9, "not that it runs", 14.0))
parts = [
    g("up", 0.1, job(12, 24, "pay Bob 5", 110, 34, LW, G, 14)),
    g("up", 0.2, box(204, 16, 148, 46, "worker one", P, LW, LW, 14)),
    drawn("M126 41 H198 m-8 -6 l8 6 l-8 6", t_pays - 0.4, LIME, 3),
    g("fade", t_crash, box(204, 16, 148, 46, "worker one", CORAL, CORAL, INK, 14, "crashed", INK)),
    g("up", t_second, box(204, 82, 148, 46, "worker two", P, LW, LW, 14)),
    g("fade", t_back, move(t_back + 0.1, 0, -54, job(12, 88, "job is back", 110, 34, LIME, G, 13))),
    drawn("M126 105 H198 m-8 -6 l8 6 l-8 6", t_second + 0.4, LIME, 3),
    g("up", 0.3, rect(12, 148, 340, 78, P, 12, LW) + txt(28, 174, "ledger", 13, MUT, "start")
      + txt(28, 208, "Bob", 17, LW, "start", weight=600)),
    during(0.4, t_pays + 0.4, txt(110, 209, "0", 26, LW, weight=600)),
    during(t_pays + 0.7, t_second + 0.8, txt(110, 209, BOB_ONCE, 26, LIME, weight=600)),
    g("fade", t_second + 1.1, txt(110, 209, BOB_TWICE, 26, CORAL, weight=600)),
    g("fade", t_pays + 0.5, txt(340, 175, f"+{BOB_ONCE} worker one", 14, LIME, "end")),
    g("fade", t_second + 1.0, txt(340, 209, f"+{BOB_ONCE} worker two", 14, CORAL, "end")),
    g("pop", t_ten + 0.4, rect(86, 185, 48, 32, "none", 8, CORAL, 3)),
    g("pop", t_name, rect(80, 236, 200, 30, CORAL, 8) + txt(180, 256, "at least once", 16, INK, weight=600)),
    cap("never lost, maybe run twice", t_promise, y=290),
]
figs["RunsTwice"] = join(*parts)

# ---------- 10 job id ----------
t_id, t_save, t_again, t_there, t_done, t_once, t_name = (
    T(10, "gives the job", 0.6), T(10, "saves that id", 3.0), T(10, "Run it again", 6.6), T(10, "already there", 8.0),
    T(10, "says done", 10.0), T(10, "same as doing", 11.8), T(10, "idempotent", 14.0))
parts = [
    g("up", 0.1, rect(12, 16, 150, 56, LW, 10) + txt(87, 38, "pay Bob 5", 14, G, weight=600)),
    g("pop", t_id, rect(48, 46, 78, 20, LIME, 6) + txt(87, 61, "ID pay-7", 12, G, code=True, weight=600)),
    g("up", 0.2, box(204, 20, 148, 48, "worker", P, LW, LW, 14)),
    drawn("M166 44 H198 m-8 -6 l8 6 l-8 6", t_save - 0.5, LIME, 3),
    g("up", 0.3, rect(12, 104, 340, 122, P, 12, LW) + txt(26, 126, "one database transaction", 13, MUT, "start")),
    g("fade", t_save - 0.2, rect(22, 138, 154, 76, MID, 9) + txt(99, 158, "seen job IDs", 13, MUT)),
    g("pop", t_save + 0.4, rect(40, 168, 118, 30, LIME, 7) + txt(99, 189, "pay-7", 15, G, code=True, weight=600)),
    g("fade", t_save - 0.2, rect(188, 138, 154, 76, MID, 9) + txt(265, 158, "Bob", 13, MUT)),
    during(0.4, t_save + 0.3, txt(265, 196, "0", 26, LW, weight=600)),
    g("fade", t_save + 0.6, txt(265, 196, BOB_ONCE, 26, LIME, weight=600)),
    drawn("M278 72 V100 m-6 -8 l6 8 l6 -8", t_save - 0.1, LIME, 3),
    g("fade", t_again, rect(12, 236, 150, 32, P, 8, LIME, 2) + txt(87, 257, "pay-7 again", 14, LIME, weight=600)),
    g("pop", t_there, rect(36, 164, 126, 38, "none", 9, CORAL, 3)),
    g("pop", t_there + 0.4, rect(176, 236, 176, 32, LW, 8) + txt(264, 257, "seen: skip, say done", 13, G, weight=600)),
    g("fade", t_once, rect(188, 138, 154, 76, "none", 9, LIME, 3)),
    cap(f"twice equals once: Bob has {BOB_ONCE}", t_once + 0.6, y=290),
]
figs["JobId"] = join(*parts)

# ---------- 11 heartbeat ----------
t_say, t_hid, t_thirty, t_second, t_busy, t_fix, t_tell, t_stays, t_check = (
    T(11, "Say a job", 0.4), T(11, "hidden for thirty", 2.6), T(11, "At thirty seconds", 4.4), T(11, "second worker", 6.2),
    T(11, "still busy", 7.6), T(11, "fix is a heartbeat", 9.4), T(11, "keeps telling", 11.0), T(11, "stays hidden", 13.4),
    T(11, "id check", 15.0))


def tx(sec):
    return 70 + 270 * sec / JOB_S


parts = [
    g("fade", 0.1, line(f"M70 40 V236 M70 236 H340", MID, 2) + txt(70, 254, "0 s", 12, MUT) + txt(tx(HIDE_S), 254, f"{HIDE_S} s", 12, MUT)
      + txt(340, 254, f"{JOB_S} s", 12, MUT, "end")),
    g("up", t_say, txt(62, 72, "one", 13, LW, "end") + f'<rect class="grow" style="--d:{t_say + 0.3:.2f}s" x="70" y="56" width="270" height="24" rx="5" fill="{LW}"/>'
      + g("fade", t_say + 1.0, txt(150, 73, f"job takes {JOB_S} s", 13, G, weight=600))),
    g("fade", t_hid, txt(62, 116, "queue", 13, MUT, "end") + rect(70, 100, tx(HIDE_S) - 70, 24, P, 5, MUT, 2, True)
      + txt((70 + tx(HIDE_S)) / 2, 117, "hidden", 13, MUT)),
    g("out", t_fix, g("fade", t_thirty, line(f"M{tx(HIDE_S):g} 40 V236", CORAL, 2, True) + txt(tx(HIDE_S), 34, "visible again", 13, CORAL))),
    g("out", t_fix, g("fade", t_second, txt(62, 160, "two", 13, CORAL, "end")
      + rect(tx(HIDE_S), 144, 340 - tx(HIDE_S), 24, CORAL, 5) + txt((tx(HIDE_S) + 340) / 2, 161, "starts", 13, INK, weight=600))),
    g("out", t_fix, g("pop", t_busy, rect(96, 186, 180, 30, P, 8, CORAL, 2) + txt(186, 206, "two copies running", 14, CORAL, weight=600))),
    g("fade", t_fix + 0.3, txt(62, 160, "beats", 13, LIME, "end")),
]
for i, b in enumerate(range(BEAT_S, JOB_S, BEAT_S)):
    parts.append(g("pop", t_tell + 0.35 * i, circle(tx(b), 156, 11, LIME) + txt(tx(b), 160.5, "♥", 13, G, weight=600)
                   + txt(tx(b), 182, f"{b} s", 12, MUT)))
parts += [
    g("fade", t_stays, rect(70, 100, 270, 24, P, 5, LIME, 2) + txt(205, 117, "stays hidden", 13, LIME, weight=600)),
    g("pop", t_check, rect(70, 196, 270, 30, P, 8, LW, 1.5) + txt(205, 216, "the job ID still catches copies", 13, LW)),
    cap("still working? say so", t_stays + 0.8, y=284),
]
figs["Heartbeat"] = join(*parts)

# ---------- 12 order ----------
t_hund, t_fifty, t_two, t_slow, t_saved, t_top, t_wrong, t_fix, t_skip, t_lane = (
    T(12, "to one hundred", 1.0), T(12, "then to fifty", 2.4), T(12, "Two workers", 3.8), T(12, "first one is slow", 5.4),
    T(12, "fifty is saved", 7.0), T(12, "lands on top", 9.0), T(12, "Wrong", 10.2), T(12, "version number", 11.6),
    T(12, "skip older", 12.8), T(12, "single ordered line", 15.0))
parts = [
    g("fade", 0.1, txt(12, 24, "Alice's changes, in order", 13, MUT, "start")),
    g("pop", t_hund, rect(12, 34, 126, 34, LW, 6) + txt(60, 56, f"limit {L_FIRST}", 14, G, weight=600)),
    g("pop", t_fifty, rect(150, 34, 126, 34, LIME, 6) + txt(198, 56, f"limit {L_SECOND}", 14, G, weight=600)),
    g("up", t_two, box(12, 92, 150, 42, "worker one", P, LW, LW, 14)),
    g("up", t_two + 0.2, box(190, 92, 150, 42, "worker two", P, LW, LW, 14)),
    drawn("M75 70 V88", t_two + 0.4, LW, 2.5),
    drawn("M213 70 V80 H265 V88", t_two + 0.6, LIME, 2.5),
    g("fade", t_slow, txt(87, 150, "slow", 13, CORAL, weight=600)),
    g("up", 0.3, rect(70, 184, 220, 56, P, 12, LW) + txt(88, 217, "daily limit", 14, MUT, "start")),
    drawn("M265 136 V160 H236 V180", t_saved - 0.4, LIME, 2.5),
    drawn("M87 156 V160 H150 V180", t_top - 0.3, CORAL, 2.5),
    during(t_saved, t_top + 0.2, txt(250, 221, L_SECOND, 26, LIME, weight=600)),
    g("fade", t_top + 0.5, txt(250, 221, L_FIRST, 26, CORAL, weight=600)),
    g("out", t_fix, g("pop", t_wrong, cross(316, 212, 10))),
    g("pop", t_fix, rect(104, 42, 28, 18, P, 4) + txt(118, 56, "v1", 12, LW, code=True, weight=600)
      + rect(242, 42, 28, 18, P, 4) + txt(256, 56, "v2", 12, LIME, code=True, weight=600)),
    g("pop", t_skip, rect(296, 190, 56, 44, LIME, 8) + txt(324, 209, "skip", 13, G, weight=600) + txt(324, 227, "v1", 12, G, code=True)),
    g("fade", t_skip + 0.4, rect(226, 196, 48, 34, P, 4) + txt(250, 221, L_SECOND, 26, LIME, weight=600)),
    g("fade", t_lane, txt(12, 266, "or one line per customer:", 13, MUT, "start") + job(190, 250, "1", 28, 24) + job(224, 250, "2", 28, 24, LIME)
      + arrow(258, 262, 296, 262, LIME, 3) + txt(324, 267, "one", 13, LIME)),
    cap("order is not promised", t_lane + 1.0, y=292, fs=14),
]
figs["OrderSlips"] = join(*parts)

# ---------- 13 poison ----------
t_bad, t_crash, t_front, t_tries, t_two, t_eight, t_name = (
    T(13, "has bad data", 0.6), T(13, "crashes every", 2.0), T(13, "returns to the front", 5.0), T(13, "After one thousand", 7.2),
    T(13, "only two jobs", 9.0), T(13, "eight are still", 10.6), T(13, "poison message", 12.6))


def row_x(i):
    return 16 + 33 * i


parts = [
    g("fade", 0.1, txt(16, 26, "queue, front on the left", 13, MUT, "start") + txt(16, 112, "one worker", 13, MUT, "start")),
    g("up", 0.3, box(132, 118, 100, 46, "worker", P, LW, LW, 15)),
]
# jobs 1 and 2 leave for the worker, then the done shelf
for j in (1, 2):
    t = 0.7 + 0.45 * j
    x = row_x(j - 1)
    parts.append(g("out", t, g("pop", 0.1 * j, job(x, 38, j, 28, 34))))
    parts.append(g("fade", t + 0.9, move(t + 1.0, 0, 0, job(16 + 34 * (j - 1), 196, j, 28, 30, LIME, G))))
    parts.append(during(t, t + 0.9, move(t + 0.05, x - 168, 38 - 124, job(168, 124, j, 28, 34))))
for j in range(3, 11):
    x = row_x(j - 1)
    parts.append(g("pop", 0.1 * j, job(x, 38, j, 28, 34, CORAL if j == 3 else LW, INK if j == 3 else G)) if j != 3 else "")
# job 3 loops between the front and the worker: one ticket, one move per leg, parked left of the box
x3 = row_x(2)
trips = [t_crash - 0.1, t_front - 0.2, t_tries - 0.1, t_two - 0.1]
assert all(q - p >= 1.6 for p, q in zip(trips, trips[1:])), trips
dx, dy = 98 - x3, 124 - 38
ticket = job(x3, 38, 3, 28, 34, CORAL, INK)
for t in trips:
    ticket = move(t, -dx, -dy, ticket)
    ticket = move(t + 1.0, dx, dy, ticket)
    parts.append(g("out", t + 0.9, g("pop", t + 0.4, cross(80, 141, 8))))
parts.append(g("pop", 0.3, ticket))
parts += [
    g("fade", t_bad, txt(x3 + 14, 92, "bad data", 13, CORAL)),
    g("fade", t_tries, rect(248, 118, 104, 46, P, 10, CORAL, 2) + txt(300, 138, f"{TRIES:,}", 18, CORAL, weight=600) + txt(300, 156, "tries", 12, MUT)),
    g("fade", 0.4, txt(16, 188, "done", 13, LIME, "start", weight=600) + line("M16 232 H352", MID, 2)),
    g("pop", t_two, rect(12, 192, 70, 38, "none", 8, LIME, 2) + txt(92, 216, f"only {P_DONE}", 14, LIME, "start", weight=600)),
    g("pop", t_eight, rect(row_x(2) - 4, 34, 33 * 8 + 3, 42, "none", 8, CORAL, 2.5)
      + txt(346, 92, f"{P_WAIT} stuck", 14, CORAL, "end", weight=600)),
    cap("a poison message", t_name, y=262, color=CORAL, fs=17),
    g("fade", t_name + 0.4, txt(180, 288, "toy queue that keeps order", 13, MUT)),
]
figs["PoisonJob"] = join(*parts)

# ---------- 14 dead letter ----------
t_limit, t_three, t_shelf, t_name, t_nine, t_alarm, t_fix, t_send, t_order, t_breaks = (
    T(14, "a limit", 0.6), T(14, "three tries", 2.0), T(14, "side shelf", 3.8), T(14, "dead letter queue", 5.0),
    T(14, "nine jobs finish", 7.0), T(14, "Raise an alarm", 8.6), T(14, "fix the bug", 9.8), T(14, "send the job back", 10.8),
    T(14, "keep order", 13.0), T(14, "breaks that order", 14.8))
parts = [
    g("fade", 0.1, txt(16, 22, "main queue", 13, MUT, "start")),
    g("up", 0.3, box(16, 84, 100, 44, "worker", P, LW, LW, 15)),
    g("fade", t_shelf - 0.3, rect(196, 76, 156, 66, P, 10, CORAL, 2) + txt(274, 98, "dead letter queue", 13, CORAL, weight=600)),
]
for j in range(1, 11):
    x = row_x(j - 1)
    if j == LIM_BAD:
        continue
    order = [1, 2, 4, 5, 6, 7, 8, 9, 10].index(j)
    t = max(0.5, t_shelf - 0.4 + 0) if j < 3 else t_nine - 0.6 + 0.12 * order
    t = 0.9 + 0.25 * order if j < 3 else t
    parts.append(g("out", t, g("pop", 0.05 * j, job(x, 30, j, 28, 30))))
    parts.append(g("fade", t + 0.4, job(16 + 33 * order, 178, j, 28, 28, LIME, G)))
x3 = row_x(2)
parts.append(g("out", t_three, g("pop", 0.15, job(x3, 30, 3, 28, 30, CORAL, INK))))
parts.append(during(t_three, t_shelf - 0.05, job(128, 92, 3, 28, 30, CORAL, INK)))
for k in range(3):
    parts.append(g("pop", t_three + 0.1 + 0.3 * k, cross(30 + 22 * k, 146, 6)))
parts.append(g("fade", t_three + 0.1, txt(100, 151, f"{LIMIT} tries", 13, CORAL, "start", weight=600)))
parts.append(g("out", t_send, g("fade", t_shelf, move(t_shelf + 0.05, 128 - 260, 92 - 106, job(260, 106, 3, 28, 30, CORAL, INK)))))
parts += [
    g("fade", t_nine - 0.4, txt(16, 170, "done", 13, LIME, "start", weight=600)),
    g("pop", t_nine + 0.8, txt(352, 170, f"{LIM_DONE} of {N_JOBS} finished", 13, LIME, "end", weight=600)),
    g("pop", t_alarm, circle(340, 70, 13, CORAL) + txt(340, 75.5, "!", 16, INK, weight=600)),
    g("pop", t_fix, rect(206, 108, 46, 26, LIME, 7) + txt(229, 126, "fix", 13, G, weight=600)),
    g("fade", t_send + 0.3, move(t_send + 0.4, 260 - row_x(2), 106 - 30, job(row_x(2), 30, 3, 28, 30, LIME, G))),
    g("fade", t_order - 0.3, txt(16, 238, "if order matters:", 13, MUT, "start")),
    g("pop", t_breaks - 0.3, job(150, 222, "1", 28, 26) + job(184, 222, "2", 28, 26) + job(218, 222, "4", 28, 26) + job(252, 222, "3", 28, 26, CORAL, INK)),
    g("fade", t_breaks, txt(290, 240, "broken", 14, CORAL, "start", weight=600)),
    cap("set it aside, then alarm", t_breaks + 0.8, y=282),
]
figs["DeadLetter"] = join(*parts)

# ---------- 15 age ----------
t_two, t_holds, t_clear, t_fifth, t_other, t_stopped, t_small, t_old, t_alarm = (
    T(15, "Two queues", 0.3), T(15, "two thousand", 1.4), T(15, "clear ten thousand", 3.4), T(15, "fifth of a second", 6.0),
    T(15, "other holds", 7.4), T(15, "stopped half", 9.4), T(15, "looks small", 11.0), T(15, "oldest job is thirty", 12.6),
    T(15, "alarm to set", 14.4))


def gauge(cx, frac, color, label, t):
    """A half dial: the needle starts at empty and swings to frac."""
    import math
    r = 44
    cy = 196
    end = math.pi * (1 - frac)
    ex, ey = cx + r * math.cos(end), cy - r * math.sin(end)
    return (line(f"M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r} {cy}", MID, 9)
            + drawn(f"M{cx - r} {cy} A{r} {r} 0 0 1 {ex:.1f} {ey:.1f}", t, color, 9)
            + g("fade", t + 0.3, txt(cx, cy, label, 15, color, weight=600)))


parts = [
    g("up", t_two, rect(8, 8, 166, 250, P, 12, LW) + txt(91, 32, "busy queue", 14, LW, weight=600)),
    g("up", t_two + 0.2, rect(186, 8, 166, 250, P, 12, LW) + txt(269, 32, "quiet queue", 14, LW, weight=600)),
    g("pop", t_holds, txt(91, 74, f"{int(BUSY_N):,}", 28, CORAL, weight=600) + txt(91, 92, "jobs waiting", 12, MUT)),
    g("fade", t_clear, txt(91, 116, f"{int(BUSY_R):,} done a second", 12, LIME)),
    g("pop", t_other + 0.6, txt(269, 74, STUCK_N, 28, LW, weight=600) + txt(269, 92, "jobs waiting", 12, MUT)),
    g("fade", t_stopped, txt(269, 116, "workers stopped", 12, CORAL, weight=600)),
    g("fade", t_fifth - 0.3, txt(91, 140, "oldest job", 13, MUT) + gauge(91, 0.04, LIME, f"{BUSY_OLD} s", t_fifth)),
    g("fade", t_old - 0.3, txt(269, 140, "oldest job", 13, MUT) + gauge(269, 0.96, CORAL, f"{STUCK_MIN} min", t_old)),
    g("pop", t_small, rect(228, 50, 82, 52, "none", 9, MUT, 2, True)),
    g("pop", t_alarm, circle(269, 232, 14, CORAL) + txt(269, 238, "!", 18, INK, weight=600)),
    g("pop", t_fifth + 0.6, circle(91, 232, 14, LIME) + tick(91, 232, G)),
    cap("watch the age, toy numbers", t_alarm + 0.4, y=284),
]
figs["OldestAge"] = join(*parts)

# ---------- 16 no capacity ----------
t_faster, t_grow, t_slow, t_toy, t_spare, t_ten, t_one, t_add = (
    T(16, "arrive faster", 3.2), T(16, "grows forever", 5.0), T(16, "slow motion", 6.6), T(16, "workers stop", 8.2),
    T(16, "ten percent", 10.4), T(16, "ten hours", 12.0), T(16, "With double", 13.8), T(16, "cannot add", 15.2))
parts = [
    g("up", 0.1, box(8, 30, 78, 46, "senders", P, LW, LW, 13)),
    g("up", 0.2, box(276, 30, 76, 46, "workers", P, LW, LW, 13)),
    g("up", 0.3, rect(110, 22, 144, 62, P, 10, LIME, 2) + txt(182, 16, "backlog", 13, LIME, weight=600)),
    arrow(90, 53, 106, 53), arrow(258, 53, 272, 53),
    g("fade", t_faster, txt(47, 98, "fast", 13, CORAL, weight=600) + txt(314, 98, "slower", 13, CORAL, weight=600)),
]
for i in range(8):
    parts.append(g("pop", t_faster + 0.35 * i, rect(116 + 17 * i, 30, 14, 46, CORAL if i > 4 else LW, 3)))
parts += [
    g("pop", t_slow, rect(100, 92, 164, 26, CORAL, 8) + txt(182, 110, "outage in slow motion", 13, INK, weight=600)),
    g("fade", t_toy, txt(12, 144, f"stopped {DOWN // 3600} hour: time to clear", 13, MUT, "start")),
    g("fade", t_toy + 0.4, txt(12, 164, f"arrivals {ARRIVE}/s, backlog {BACKLOG:,} jobs", 12, MUT, "start")),
    g("fade", t_spare, txt(12, 192, f"{TIGHT}/s", 14, LW, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_ten - 0.2:.2f}s" x="56" y="180" width="240" height="16" rx="3" fill="{CORAL}"/>',
    g("fade", t_ten + 0.5, txt(304, 193, f"{CLEAR[TIGHT]} h", 14, CORAL, "start", weight=600)),
    g("fade", t_one - 0.4, txt(12, 224, f"{SPARE}/s", 14, LIME, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_one - 0.2:.2f}s" x="56" y="212" width="{240 * CLEAR[SPARE] / CLEAR[TIGHT]:.0f}" height="16" rx="3" fill="{LIME}"/>',
    g("fade", t_one + 0.4, txt(90, 225, f"{CLEAR[SPARE]} h", 14, LIME, "start", weight=600)),
    g("fade", t_add, txt(180, 254, "no more workers? slow the senders", 13, LW)),
    cap("a queue buys time, not capacity", t_add + 1.0, y=284),
]
figs["NoCapacity"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
