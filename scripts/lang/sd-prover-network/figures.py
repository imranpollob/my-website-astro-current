"""Generate the sd-prover-network short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-prover-network/figures.py src/components/shorts/figures/sd-prover-network
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-prover-network/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-prover-network"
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


def one(lines, pattern):
    return int(find(lines, pattern)[0][0])


EST, SIMPLE, SPLIT, SLOW, ORDER, WAIT, SPIKE, POOLS = (read(n + ".out") for n in (
    "estimates", "simple", "split", "stragglers", "order", "timeout", "spike", "pools"))
EVERY = one(EST, r"batch every (\d+)")
PIECES, PIECE = map(int, find(EST, r"pieces (\d+) of (\d+) seconds")[0])
COMB, WRAPS, DEADLINE = map(int, find(EST, r"combine (\d+) wrap (\d+) deadline (\d+)")[0])
LEVELS = [int(x) for x in find(EST, r"levels (.+)")[0][0].split()]
COMBINES = one(EST, r"combines (\d+) rounds \d+")
JOBS = one(EST, r"jobs per batch (\d+)")
WORK = one(EST, r"gpu seconds per batch (\d+)")
NEED = one(EST, r"gpus busy on average (\d+)")
SEALED, PROVEN, WAITING = map(int, find(SIMPLE, r"after an hour sealed (\d+) proven (\d+) waiting (\d+)")[0])
SOLO = one(SIMPLE, r"one gpu minutes per proof (\d+)")
POOL = one(SPLIT, r"pool (\d+) pieces \d+")
WAVE = one(SPLIT, r"small proofs done at 30 seconds (\d+)")
ALL_SMALL = one(SPLIT, r"all small proofs done at (\d+)")
ONE_LEFT = one(SPLIT, r"one proof left at (\d+)")
READY = one(SPLIT, r"wrapped and ready at (\d+)")
N = one(SLOW, r"batches (\d+) pool .*")
SLOW_FACTOR = one(SLOW, r"batches .* factor (\d+)")
SLOW_BATCHES = one(SLOW, r"batches with a slow job (\d+)")
LATE_PLAIN = one(SLOW, r"late without retry (\d+) .*")
RETRY = one(SLOW, r"late with retry at (\d+) .*")
LATE_RETRY = one(SLOW, r"late with retry at \d+ (\d+) .*")
EXTRA = float(find(SLOW, r"extra job starts percent ([\d.]+)")[0][0])
ROWS = {int(b): (int(r), int(p)) for b, r, p in find(ORDER, r"batch (\d+) ready after (\d+) posted after (\d+) .*")}
WAITS = {int(w): (int(x), int(l)) for w, x, l in find(WAIT, r"wait (\d+) extra starts percent (\d+) late (\d+) .*")}
LATE_FIXED, WORST_FIXED = map(int, find(SPIKE, r"fixed pool \d+ late (\d+) worst (\d+)")[0])
PEAK_GPUS, LATE_GROWN, WORST_GROWN, BOOT = map(int, find(SPIKE, r"growing pool peak (\d+) late (\d+) worst (\d+) boot (\d+) .*")[0])
FIXED = [int(x) for x in find(SPIKE, r"fixed ([\d ]+)")[0][0].split()]
GROWN = [int(x) for x in find(SPIKE, r"growing ([\d ]+)")[0][0].split()]
SIZES = {int(p): (int(t), int(l), float(w)) for p, t, l, w in find(POOLS, r"pool (\d+) typical (\d+) late (\d+) gpus of work ([\d.]+)")}
assert RETRY == _facts.ZKSYNC_FRI_JOB_TIMEOUT and LATE_RETRY == 0 and EXTRA < 1.5
assert LEVELS[0] == PIECES and LEVELS[-1] == 1 and READY < DEADLINE


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def bar(x, y, w, h, fill, d, rx=3):
    """A bar that grows from the left, hidden until d."""
    return g("fade", d, f'<rect class="grow" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"/>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def box(x, y, w, h, label, fill=P, stroke=MID, ink=LW, fs=13, sub=None, subink=MUT, dash=False):
    out = rect(x, y, w, h, fill, 9, stroke, 2, dash)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, label, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, subink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    if y1 == y2:
        s = 1 if x2 > x1 else -1
        return line(f"M{x1} {y1} H{x2} m{-7 * s} -6 l{7 * s} 6 l{-7 * s} 6", color, w)
    s = 1 if y2 > y1 else -1
    return line(f"M{x1} {y1} V{y2} m-6 {-7 * s} l6 {7 * s} l6 {-7 * s}", color, w)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def grid(x, y, cols, n, cw, ch, gx, gy):
    """Top left corners of n cells in rows of cols."""
    return [(x + (i % cols) * (cw + gx), y + (i // cols) * (ch + gy)) for i in range(n)]


def mmss(s):
    return f"{s // 60}:{s % 60:02d}"


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- the shared picture: sequencer, job queue, GPU pool, main chain ----------
SEQ = (8, 14, 100, 40)


def pipeline(t_base=0.1, chain_sub="checks proofs", pool_label="GPU"):
    return join(
        g("fade", t_base, box(*SEQ, "sequencer", P, LW)),
        g("fade", t_base, arrow(58, 56, 58, 90, MID) + rect(8, 92, 100, 112, P, 10, MID) + txt(58, 224, "job queue", 13, MUT)),
        g("fade", t_base, rect(130, 92, 100, 112, P, 10, MID) + (txt(180, 224, pool_label, 13, MUT) if pool_label else "") + arrow(111, 148, 127, 148, MID)),
        g("fade", t_base, box(252, 92, 100, 112, "main chain", P, LW, LW, 14, sub=chain_sub) + arrow(233, 148, 249, 148, MID)),
    )


QT = grid(17, 101, 5, PIECES, 14, 9, 3, 3)      # forty jobs waiting in the queue panel
PW = grid(138, 101, 4, POOL, 18, 9, 4, 3)        # thirty two workers in the pool panel


def ticket(x, y, label, fill=LW, ink=G, w=72, h=24):
    return rect(x, y, w, h, fill, 6) + txt(x + w / 2, y + h / 2 + 4.5, label, 13, ink, weight=600)


# ---------- 1 cover ----------
parts = []
for i in range(3):
    parts.append(g("up", 0.1 + 0.12 * i, box(8, 74 + 46 * i, 70, 36, "batch", LW, None, G, 13)))
parts.append(g("fade", 0.6, arrow(84, 138, 104, 138, LW)))
for i, (x, y) in enumerate(grid(110, 80, 5, 25, 20, 20, 4, 4)):
    parts.append(g("pop", 0.7 + 0.03 * i, rect(x, y, 20, 20, LIME, 4)))
parts += [
    g("fade", 1.6, arrow(234, 138, 254, 138, LW)),
    g("pop", 1.8, rect(262, 104, 90, 68, P, 12, LIME, 3) + txt(307, 132, "one", 14, LW, weight=600) + txt(307, 152, "proof", 14, LW, weight=600)),
    g("pop", 2.2, circle(344, 104, 13, LIME) + tick(344, 104, G)),
    g("fade", 0.3, txt(43, 62, "rollup", 13, MUT) + txt(168, 62, "GPU workers", 13, MUT) + txt(307, 62, "main chain", 13, MUT)),
    cap("split, prove, fold", 2.4, y=250, fs=18),
]
figs["Cover"] = join(*parts)

# ---------- 2 the problem ----------
t_one, t_blog, t_accept, t_proof, t_wait, t_every = (
    T(2, "one batch", 0.6), T(2, "Blockchain short", 3.0), T(2, "accepts a new state", 6.0), T(2, "proof checks out", 7.5),
    T(2, "withdrawal waits", 9.0), T(2, "Someone must", 11.0))
parts = [g("fade", 0.1, txt(10, 22, "rollup batches", 13, MUT, "start"))]
XS = [10, 128, 246]
for i, (x, n) in enumerate(zip(XS, (7, 8, 9))):
    parts.append(g("up", t_one + 0.45 * i, rect(x, 32, 104, 60, LW, 9) + txt(x + 52, 55, f"batch {n}", 14, G, weight=600)))
    label = g("fade", t_one + 0.45 * i + 0.2, txt(x + 52, 79, "no proof", 13, "#9c2f1f", weight=600))
    if i == 0:
        label = g("out", t_proof, label) + g("pop", t_proof + 0.3, rect(x + 14, 66, 76, 20, G, 5) + txt(x + 52, 81, "proof ✓", 13, LIME, weight=600))
    parts.append(label)
parts += [
    g("up", t_accept, rect(8, 144, 344, 52, P, 10, LW) + txt(24, 175, "main chain", 14, LW, "start", weight=600)
      + txt(336, 175, "state root", 13, MUT, "end")),
    drawn("M62 96 V140 m-7 -8 l7 8 l7 -8", t_proof + 0.4, LIME, 3),
    g("pop", t_proof + 0.8, rect(146, 156, 62, 28, LIME, 7) + txt(177, 175, "new ✓", 13, G, weight=600)),
    g("up", t_wait, rect(8, 210, 344, 46, P, 10, CORAL) + txt(24, 238, "Alice's withdrawal, batch 8", 14, LW, "start", weight=600)
      + txt(336, 238, "waiting", 14, CORAL, "end", weight=600)),
    drawn("M180 96 V140", t_wait + 0.4, CORAL, 3),
    g("pop", t_wait + 0.8, cross(180, 122, 9)),
    cap("no proof, no new state", t_every, y=284),
]
figs["Problem"] = join(*parts)

# ---------- 3 requirements ----------
t_keep, t_dead, t_bill, t_wrong = (T(3, "Keep up", 1.4), T(3, "Meet a deadline", 4.0), T(3, "keep the bill", 7.5), T(3, "A wrong proof", 11.0))


def need_row(y, n, head, sub, color=LIME):
    return (rect(8, y, 344, 56, P, 11, color) + circle(38, y + 28, 15, color) + txt(38, y + 33, n, 15, G, weight=600)
            + txt(66, y + 25, head, 16, LW, "start", weight=600) + txt(66, y + 45, sub, 13, MUT, "start"))


figs["Needs"] = join(
    g("up", t_keep, need_row(12, 1, "keep up", "unproven batches never pile up")),
    g("up", t_dead, need_row(78, 2, "on time", f"proof due {DEADLINE // 60} minutes after sealing")),
    g("up", t_bill, need_row(144, 3, "low bill", "idle GPUs still cost money")),
    g("fade", t_wrong, rect(8, 218, 344, 40, "none", 10, MID, 2, True) + txt(24, 243, "a wrong proof?", 13, MUT, "start")
      + txt(336, 243, "the chain rejects it", 13, LW, "end")),
)

# ---------- 4 estimates ----------
t_made, t_every, t_work, t_gpus, t_level = (T(4, "made up", 0.5), T(4, "sealed every minute", 2.5), T(4, "twenty seven minutes", 5.0),
                                            T(4, "twenty seven GPUs", 8.5), T(4, "stay level", 11.0))
parts = [
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_every, rect(8, 34, 164, 66, P, 10, LW) + txt(90, 56, "a new batch", 13, MUT) + txt(90, 86, f"every {EVERY} s", 19, LW, weight=600)),
    g("up", t_work, rect(188, 34, 164, 66, P, 10, LW) + txt(270, 56, "work for one GPU", 13, MUT) + txt(270, 86, f"{WORK // 60} min", 22, LIME, weight=600)),
    g("fade", t_gpus, txt(180, 128, f"{WORK} s of work ÷ {EVERY} s between batches", 14, LW)),
]
for i, (x, y) in enumerate(grid(41, 142, 9, NEED, 24, 24, 8, 8)):
    parts.append(g("pop", t_gpus + 0.3 + 0.05 * i, rect(x, y, 24, 24, LIME, 5)))
parts.append(cap(f"{NEED} GPUs busy, all the time", t_gpus + 1.8, y=266, fs=17))
parts.append(g("fade", t_level, txt(180, 289, "that is only break-even", 13, CORAL)))
figs["Sizes"] = join(*parts)

# ---------- 5 first design ----------
t_batch, t_queue, t_take, t_prove, t_send, t_order = (
    T(5, "Each sealed batch", 0.6), T(5, "into a queue", 2.0), T(5, "takes the oldest", 4.5), T(5, "proves it", 6.0),
    T(5, "sends the proof", 8.0), T(5, "in order", 11.0))
parts = [pipeline()]
parts.append(g("fade", 0.1, rect(150, 118, 60, 60, MID, 10)))
parts.append(g("fade", t_take + 0.4, rect(150, 118, 60, 60, LIME, 10)))
parts.append(g("fade", 0.1, txt(180, 153, "1", 20, LW, weight=600)))
parts.append(g("fade", t_take + 0.4, txt(180, 153, "1", 20, G, weight=600)))
# batch 1 goes sequencer -> queue -> GPU
parts.append(g("out", t_send, g("fade", t_batch, move(t_queue, 0, 24 - 170, move(t_take, 58 - 180, 170 - 190, ticket(150, 178, "batch 1", w=60, h=22))))))
for i, n in enumerate((2, 3)):
    parts.append(g("fade", t_queue + 0.6 + 0.4 * i, ticket(22, 132 - 30 * i, f"batch {n}", MID, LW)))
parts += [
    g("fade", t_send, move(t_send + 0.1, 180 - 302, 0, ticket(266, 176, "proof 1", LIME, G, w=72, h=22))),
    g("pop", t_send + 0.9, circle(340, 92, 13, LIME) + tick(340, 92, G)),
    cap("one at a time, in order", t_order, y=262),
]
figs["FirstDesign"] = join(*parts)

# ---------- 6 the line grows ----------
t_but, t_one, t_hour, t_two, t_wait, t_alice = (T(6, "a batch arrives", 0.4), T(6, "one proof takes", 2.2), T(6, "After an hour", 4.4),
                                                T(6, "two batches are proven", 6.0), T(6, "fifty eight", 7.6), T(6, "withdrawal sits", 9.4))
parts = [
    pipeline(),
    g("up", t_but, rect(124, 12, 110, 52, P, 10, LW) + txt(179, 33, "a batch in", 13, MUT) + txt(179, 55, f"every {EVERY // 60} min", 15, LW, weight=600)),
    g("up", t_one, rect(242, 12, 110, 52, P, 10, CORAL) + txt(297, 33, "a proof out", 13, MUT) + txt(297, 55, f"every {SOLO} min", 15, CORAL, weight=600)),
    g("fade", 0.3, rect(150, 118, 60, 60, LIME, 10) + txt(180, 153, "1", 20, G, weight=600)),
]
CELLS = grid(13, 103, 8, WAITING, 9, 9, 2.5, 2.5)
ALICE = 48
for i, (x, y) in enumerate(CELLS):
    parts.append(g("fade", t_but + (t_wait - t_but) * i / WAITING, rect(x, y, 9, 9, CORAL, 2)))
ax, ay = CELLS[ALICE]
for i in range(PROVEN):
    parts.append(g("pop", t_two + 0.35 * i, circle(282 + 40 * i, 184, 12, LIME) + tick(282 + 40 * i, 184, G, 3)))
parts += [
    g("fade", t_hour, txt(180, 82, "after one hour", 13, LW)),
    g("fade", t_two, txt(302, 224, f"{PROVEN} proven", 14, LIME, weight=600)),
    g("pop", t_wait, txt(58, 246, f"{WAITING} waiting", 15, CORAL, weight=600)),
    g("pop", t_alice, rect(ax - 2, ay - 2, 13, 13, LW, 3)),
    cap("white: Alice's batch, far back in line", t_alice + 0.6, y=282, color=CORAL),
]
figs["FallsBehind"] = join(*parts)

# ---------- 8 cut the batch ----------
t_keepup, t_share, t_zk, t_each, t_forty, t_thirty, t_pull = (
    T(8, "would keep up", 0.6), T(8, "share one batch", 4.0), T(8, "Airbender", 6.0), T(8, "into chunks", 9.0),
    T(8, "forty small jobs", 11.0), T(8, "Thirty two GPU", 14.0), T(8, "pull them", 15.5))
parts = [
    pipeline(pool_label=None),
    g("out", t_share, g("fade", 0.2, txt(236, 30, f"{NEED} GPUs, a whole batch each", 14, LW)
                        + txt(236, 50, f"still {SOLO} minutes a proof", 13, CORAL))),
    g("out", t_zk, rect(150, 118, 60, 60, MID, 10) + txt(180, 153, "1", 20, LW, weight=600)),
    g("out", t_each, g("fade", t_share, move(t_share + 0.2, 0, 34 - 138, ticket(22, 126, "one batch", w=72)))),
    g("fade", t_zk, txt(236, 30, "Airbender splits a long run", 13, MUT) + txt(236, 50, "into chunks of about 4 million steps", 12, MUT)),
    g("out", t_forty, g("fade", t_each + 0.1, "".join(rect(22 + 12.4 * i, 126, 10, 24, LW, 2) for i in range(6)))),
]
for i, (x, y) in enumerate(QT):
    tile = g("pop", t_forty + 0.02 * i, rect(x, y, 14, 9, LW, 2))
    if i < POOL:
        tile = g("out", t_pull + 0.04 * i, tile)
    parts.append(tile)
for i, (x, y) in enumerate(PW):
    parts.append(g("fade", t_thirty + 0.02 * i, rect(x, y, 18, 9, MID, 2)))
    parts.append(g("pop", t_pull + 0.04 * i + 0.25, rect(x, y, 18, 9, LIME, 2)))
parts += [
    during(0.2, t_thirty, txt(180, 224, "GPU", 13, MUT)),
    g("fade", t_thirty + 0.3, txt(180, 224, f"{POOL} GPUs", 13, LW)),
    g("fade", t_forty, txt(58, 244, f"{PIECES} jobs", 13, LW)),
    g("fade", t_pull + 1.8, txt(180, 244, f"{POOL} run, {PIECES - POOL} wait", 13, LIME, weight=600)),
    cap(f"{PIECE} s each, many at once", t_pull + 1.9, y=282),
]
figs["CutBatch"] = join(*parts)

# ---------- 9 fold the proofs ----------
t_want, t_check, t_two, t_forty, t_tw, t_ten, t_five, t_three, t_pair, t_one, t_jobs, t_name = (
    T(9, "one proof", 0.6), T(9, "check other proofs", 2.6), T(9, "folds two", 4.2), T(9, "Forty become", 5.6), T(9, "twenty", 6.4),
    T(9, "ten", 7.2), T(9, "five", 7.8), T(9, "three", 8.4), T(9, "two and one", 9.0), T(9, "and one", 9.6), T(9, "thirty nine", 10.6),
    T(9, "recursive", 14.6))
ROW_T = [t_check, t_tw, t_ten, t_five, t_three, t_pair, t_one + 0.2]
xs = [[14 + i * 7.3 for i in range(PIECES)]]
for n in LEVELS[1:]:
    prev = xs[-1]
    xs.append([sum(prev[2 * j:2 * j + 2]) / len(prev[2 * j:2 * j + 2]) for j in range(n)])
YS = [26, 68, 104, 140, 176, 212, 248]
parts = []
for lv, n in enumerate(LEVELS):
    r = 3 if lv == 0 else (4.5 if lv == 1 else (6 if lv < 6 else 11))
    if lv:
        links = "".join(f"M{xs[lv - 1][k]:.1f} {YS[lv - 1] + 5} L{xs[lv][k // 2]:.1f} {YS[lv] - 5}" for k in range(LEVELS[lv - 1]))
        parts.append(g("fade", ROW_T[lv] - 0.2, line(links, MID, 1.5)))
    for i, x in enumerate(xs[lv]):
        dot_ = circle(x, YS[lv], r, LIME if lv == 6 else LW)
        parts.append(g("pop", (0.3 if lv == 0 else ROW_T[lv]) + (0.012 * i if lv == 0 else 0.03 * i), dot_))
    parts.append(g("fade", 0.3 if lv == 0 else ROW_T[lv], txt(340, YS[lv] + 5, n, 15, LIME if lv == 6 else LW, weight=600)))
demo = (box(60, 92, 96, 44, "proof", LW, None, G, 14) + box(204, 92, 96, 44, "proof", LW, None, G, 14))
parts.append(during(t_check, t_forty - 0.2, demo + txt(180, 76, "one proof can check two others", 14, LW)))
parts.append(during(t_two, t_forty - 0.2, line("M108 140 L170 182 M252 140 L190 182", LIME, 3) + box(132, 186, 96, 44, "one proof", LIME, None, G, 14)))
parts += [
    g("pop", t_one + 0.6, tick(xs[6][0], YS[6], G, 3)),
    g("fade", t_jobs, txt(12, 252, f"{COMBINES} folding jobs", 13, LW, "start", weight=600)),
    cap("recursive aggregation", t_name, y=286),
]
figs["FoldProofs"] = join(*parts)

# ---------- 10 the walk ----------
t_thirty, t_min, t_hund, t_wrap, t_ready, t_accept, t_alice = (
    T(10, "thirty seconds", 1.6), T(10, "At one minute", 3.6), T(10, "one hundred seconds", 5.4), T(10, "Wrapping it", 7.6),
    T(10, "It is ready", 10.6), T(10, "chain accepts", 13.0), T(10, "Alice can", 14.4))
X0, XW = 16, 328


def tx(s):
    return X0 + XW * s / DEADLINE


parts = [pipeline(pool_label=None),
         g("fade", 0.1, rect(X0, 250, XW, 12, MID, 4) + txt(X0, 277, "0:00", 12, MUT, "start")
           + line(f"M{tx(DEADLINE):g} 244 V268", CORAL, 3) + txt(tx(DEADLINE), 240, f"due {mmss(DEADLINE)}", 13, CORAL, "end"))]
prev = 0
for s, d in ((30, t_thirty), (ALL_SMALL, t_min), (ONE_LEFT, t_hund), (READY, t_wrap + 0.8)):
    parts.append(bar(tx(prev), 250, tx(s) - tx(prev), 12, LIME, d, 2))
    prev = s
    parts.append(g("fade", d, line(f"M{tx(s):g} 250 V262", G, 2)))
t_run = max(0.6, t_thirty - 1.2)
for i, (x, y) in enumerate(QT):
    gone = t_run + 0.02 * i if i < WAVE else t_min
    parts.append(g("out", gone, g("fade", 0.3, rect(x, y, 14, 9, LW, 2))))
pool_cells = "".join(rect(x, y, 18, 9, MID, 2) for x, y in PW)
running = "".join(g("fade", t_run + 0.02 * i + 0.2, rect(x, y, 18, 9, LIME, 2)) for i, (x, y) in enumerate(PW))
parts.append(g("out", t_hund, g("fade", 0.2, pool_cells) + running))
parts += [
    during(0.3, t_hund, txt(180, 224, f"{POOL} GPUs", 13, LW)),
    during(t_hund + 0.3, t_accept, txt(180, 224, "folded", 13, LW)),
    g("fade", t_accept + 0.3, txt(180, 224, f"{POOL} GPUs", 13, LW)),
    during(t_thirty, t_min, txt(236, 56, f"{WAVE} small proofs done", 14, LW)),
    during(t_min + 0.3, t_hund, txt(236, 56, f"all {PIECES} small proofs done", 14, LW)),
    during(t_hund + 0.3, t_wrap, txt(236, 56, "one proof left", 14, LW)),
    during(t_wrap + 0.2, t_alice, txt(236, 56, "wrapped, cheap to check", 14, LW)),
    g("out", t_accept, g("pop", t_hund + 0.4, circle(180, 148, 22, LIME) + txt(180, 154, "1", 17, G, weight=600))
      + g("pop", t_wrap + 0.8, circle(180, 148, 31, "none", LIME, 4))),
    g("fade", t_accept, move(t_accept + 0.1, 180 - 302, 148 - 182, circle(302, 182, 13, LIME) + tick(302, 182, G, 3))),
    g("pop", t_alice, rect(167, 42, 138, 30, LIME, 8) + txt(236, 62, "Alice withdraws", 13, G, weight=600)),
    during(0.4, t_thirty, txt(236, 30, "time 0:00", 16, LW, weight=600)),
    during(t_thirty, t_min, txt(236, 30, "time 0:30", 16, LW, weight=600)),
    during(t_min + 0.3, t_hund, txt(236, 30, f"time {mmss(ALL_SMALL)}", 16, LW, weight=600)),
    during(t_hund + 0.3, t_wrap + 0.8, txt(236, 30, f"time {mmss(ONE_LEFT)}", 16, LW, weight=600)),
    g("fade", t_wrap + 1.1, txt(236, 30, f"ready at {mmss(READY)}", 16, LIME, weight=600)),
    cap(f"{mmss(DEADLINE - READY)} to spare, in our toy run", t_ready + 0.8, y=295, fs=14),
]
figs["WalkBatch"] = join(*parts)

# ---------- 11 one slow job ----------
t_real, t_busy, t_hund, t_eighty, t_half, t_help = (
    T(11, "Real machines", 0.4), T(11, "busy with something", 2.0), T(11, "one job in a hundred", 6.0), T(11, "eighty jobs", 9.0),
    T(11, "one batch in two", 11.0), T(11, "more than half the proofs", 13.0))
SL = grid(16, 16, 10, PIECES, 28, 18, 6, 6)
SLOW_AT = 26
parts = []
for i, (x, y) in enumerate(SL):
    parts.append(g("pop", 0.2 + 0.015 * i, rect(x, y, 28, 18, MID, 4)))
    if i != SLOW_AT:
        parts.append(g("fade", t_busy + 0.02 * i, rect(x, y, 28, 18, LIME, 4)))
sx, sy = SL[SLOW_AT]
parts += [
    g("fade", t_busy, rect(sx - 2, sy - 2, 32, 22, CORAL, 5) + txt(sx + 14, sy + 14, "slow", 12, INK, weight=600)),
    g("up", t_hund, txt(16, 149, "healthy job", 13, MUT, "start") + txt(16, 173, "slow job", 13, MUT, "start")),
    bar(104, 137, 232 / SLOW_FACTOR, 15, LIME, t_hund + 0.3),
    bar(104, 161, 232, 15, CORAL, t_hund + 0.6),
    g("fade", t_hund + 0.5, txt(104 + 232 / SLOW_FACTOR + 8, 149, f"{PIECE} s", 13, LIME, "start", weight=600)),
    g("fade", t_hund + 1.6, txt(336, 192, f"{PIECE * SLOW_FACTOR} s", 13, CORAL, "end", weight=600)),
    g("pop", t_half, rect(8, 200, 168, 62, P, 10, LW) + txt(92, 222, "had a slow job", 13, MUT) + txt(92, 250, f"{SLOW_BATCHES} of {N}", 19, LW, weight=600)),
    g("pop", t_help, rect(184, 200, 168, 62, P, 10, CORAL) + txt(268, 222, "proofs late", 13, MUT) + txt(268, 250, f"{LATE_PLAIN} of {N}", 19, CORAL, weight=600)),
    g("fade", t_eighty, txt(180, 127, f"{PIECES} small + {COMBINES} folds + 1 wrap = {JOBS} jobs", 13, LW)),
    cap("a batch waits for its slowest job", t_help + 0.8, y=287),
]
figs["SlowJob"] = join(*parts)

# ---------- 12 held back ----------
t_order, t_crawl, t_four, t_wait, t_done, t_old = (
    T(12, "takes proofs in order", 0.6), T(12, "one job in batch three", 4.6), T(12, "Batches four", 7.0), T(12, "must wait", 9.4),
    T(12, "Batch four was done", 11.0), T(12, "always takes", 14.0))
parts = [g("fade", 0.1, txt(52, 20, "batch", 13, MUT) + txt(150, 20, "proof ready", 13, MUT) + txt(284, 20, "chain takes it", 13, MUT)
           + txt(180, 252, f"toy run: seconds after each batch was sealed, due at {DEADLINE}", 12, MUT))]
RY = {3: 34, 4: 88, 5: 134, 6: 180}
for n, y in RY.items():
    ready, posted = ROWS[n]
    crawl = n == 3
    parts.append(g("fade", t_order + 0.15 * (n - 3), box(8, y, 88, 38, f"batch {n}", P, CORAL if crawl else MID, LW, 14)))
    d_ready = t_wait - 0.3 if crawl else t_four + 0.4 * (n - 4)
    if crawl:
        parts.append(g("fade", t_crawl, rect(104, y, 92, 38, CORAL, 9) + txt(150, y + 24, "crawling", 13, INK, weight=600)))
        parts.append(g("pop", t_done + 1.4, rect(104, y, 92, 38, P, 9, CORAL) + txt(150, y + 24, f"{ready} s", 15, CORAL, weight=600)))
        parts.append(g("pop", t_done + 1.7, rect(232, y, 104, 38, CORAL, 9) + txt(284, y + 24, f"{posted} s", 15, INK, weight=600)))
    else:
        parts.append(g("pop", d_ready, rect(104, y, 92, 38, P, 9, LIME) + txt(150, y + 24, f"{ready} s ✓", 15, LIME, weight=600)))
        bad = posted > DEADLINE
        parts.append(during(t_wait + 0.2 * (n - 4), t_done + 1.7, rect(232, y, 104, 38, "none", 9, MUT, 2, True) + txt(284, y + 24, "waiting", 13, MUT)))
        parts.append(g("pop", t_done + 2.0 + 0.2 * (n - 4), rect(232, y, 104, 38, CORAL if bad else P, 9, CORAL if bad else LIME)
                       + txt(284, y + 24, f"{posted} s" + (" late" if bad else ""), 15, INK if bad else LIME, weight=600)))
parts += [
    g("fade", t_wait, line("M214 76 V222", CORAL, 3, True)),
    g("fade", t_done, rect(3, 83, 354, 48, "none", 11, LW, 2.5)),
    cap("free workers take the oldest first", t_old, y=282),
]
figs["HeldBack"] = join(*parts)

# ---------- 13 second copy ----------
t_wait, t_copy, t_first, t_stop, t_late, t_extra, t_name, t_zk = (
    T(13, "after sixty seconds", 1.6), T(13, "give a copy", 3.4), T(13, "first answer wins", 4.6), T(13, "is stopped", 6.0),
    T(13, "late proofs fell", 7.6), T(13, "one percent", 10.0), T(13, "hedged request", 12.6), T(13, "also moves", 15.0))


def cx(s):
    return 88 + 2.4 * s


parts = [
    g("fade", 0.1, txt(10, 49, "worker one", 13, LW, "start") + txt(10, 99, "worker two", 13, LW, "start")
      + line(f"M88 120 H{cx(100):g}", MID, 2) + txt(cx(0), 137, "0 s", 12, MUT) + txt(cx(RETRY), 137, f"{RETRY} s", 12, MUT)),
    *[bar(cx(s0), 34, cx(s1) - cx(s0) + 1, 24, CORAL, d, 0) for s0, s1, d in
      ((0, 20, 0.4), (20, 40, 1.0), (40, RETRY, t_wait), (RETRY, 75, t_copy), (75, RETRY + PIECE, t_first - 0.2))],
    g("fade", 0.9, txt(cx(6), 51, "slow", 13, INK, "start", weight=600)),
    g("fade", t_wait, line(f"M{cx(RETRY):g} 16 V116", LW, 2, True) + txt(cx(RETRY), 14, "not back", 13, LW)),
    bar(cx(RETRY), 84, cx(RETRY + PIECE) - cx(RETRY), 24, LIME, t_copy),
    g("pop", t_first, circle(cx(RETRY + PIECE) + 17, 96, 12, LIME) + tick(cx(RETRY + PIECE) + 17, 96, G)),
    g("pop", max(t_stop, t_first + 1.2), cross(cx(RETRY + PIECE) + 17, 46, 8)),
    g("up", t_late, rect(8, 150, 168, 68, P, 10, LIME) + txt(92, 172, f"late proofs of {N}", 13, MUT)),
    g("fade", t_late + 0.3, txt(52, 204, LATE_PLAIN, 21, CORAL, weight=600) + arrow(86, 197, 118, 197, LW) ),
    g("pop", t_late + 1.1, txt(140, 204, LATE_RETRY, 23, LIME, weight=600)),
    g("up", t_extra, rect(184, 150, 168, 68, P, 10, LW) + txt(268, 172, "extra job starts", 13, MUT) + txt(268, 204, f"{EXTRA:.0f}%", 23, LW, weight=600)),
    g("fade", t_name, txt(180, 244, "the name for it: a hedged request", 14, LW)),
    g("fade", t_zk, txt(180, 266, f"ZKsync first stage jobs: {_facts.ZKSYNC_FRI_JOB_TIMEOUT} s by default", 13, MUT)),
    cap("first answer wins", t_first + 0.5, y=290),
]
figs["SecondCopy"] = join(*parts)

# ---------- 14 how long to wait ----------
t_time, t_early, t_half, t_late, t_fortyone, t_right = (
    T(14, "waiting time", 0.4), T(14, "at twenty seconds", 2.6), T(14, "half as many", 6.0), T(14, "at two minutes", 8.4),
    T(14, "forty one proofs", 10.0), T(14, "somewhat longer", 12.6))


def wx(s):
    return 24 + 2.4 * s


parts = [
    g("fade", 0.2, line(f"M{wx(0)} 70 H{wx(130)}", MUT, 3) + txt(wx(0), 94, "0 s", 12, MUT) + txt(wx(130), 94, "130 s", 12, MUT)),
    g("up", t_time, rect(wx(0), 30, wx(PIECE) - wx(0), 28, LIME, 6) + txt((wx(0) + wx(PIECE)) / 2, 49, f"{PIECE} s", 13, G, weight=600)
      + txt(wx(PIECE) + 8, 49, "a healthy job", 13, LW, "start")),
    g("drop", t_early, g("fade", t_early, line(f"M{wx(20):g} 62 V106", CORAL, 3) + txt(wx(20), 122, "20 s", 14, CORAL, weight=600))),
    g("up", t_half, rect(8, 136, 344, 36, P, 9, CORAL) + txt(22, 159, "20 s: copies healthy jobs", 14, LW, "start") + txt(338, 159, f"+{WAITS[20][0]}% starts", 15, CORAL, "end", weight=600)),
    g("drop", t_late, g("fade", t_late, line(f"M{wx(120):g} 62 V106", CORAL, 3) + txt(wx(120), 122, "120 s", 14, CORAL, weight=600))),
    g("up", t_fortyone, rect(8, 180, 344, 36, P, 9, CORAL) + txt(22, 203, "120 s: rescue comes late", 14, LW, "start") + txt(338, 203, f"{WAITS[120][1]} of {N} late", 15, CORAL, "end", weight=600)),
    g("drop", t_right, g("fade", t_right, line(f"M{wx(RETRY):g} 62 V106", LIME, 3) + txt(wx(RETRY), 122, f"{RETRY} s", 14, LIME, weight=600))),
    g("up", t_right + 0.4, rect(8, 224, 344, 36, P, 9, LIME) + txt(22, 247, f"{RETRY} s: in our toy run", 14, LW, "start") + txt(338, 247, f"+{WAITS[RETRY][0]}%, {WAITS[RETRY][1]} late", 15, LIME, "end", weight=600)),
    cap("wait past a healthy job, not far past", t_right + 1.0, y=286, fs=14),
]
figs["WaitTime"] = join(*parts)

# ---------- 15 grow the pool ----------
t_dbl, t_nine, t_watch, t_add, t_grow, t_fewer, t_boot = (
    T(15, "batches double", 0.6), T(15, "nine minutes", 4.0), T(15, "watch the age", 6.4), T(15, "add GPUs", 8.6),
    T(15, "grows to sixty four", 10.4), T(15, "Late proofs fall", 12.6), T(15, "Not to none", 15.0))


def px(b):
    return 40 + 306 * b / 79


def py(s):
    return 190 - 150 * s / 600


def path(vals):
    return "M" + " L".join(f"{px(i):.1f} {py(v):.1f}" for i, v in enumerate(vals))


parts = [
    g("fade", 0.1, line("M40 36 V190 H348", MID, 2) + txt(10, 22, "minutes from sealed to proven", 13, MUT, "start")
      + "".join(txt(32, py(60 * m) + 4, m, 12, MUT, "end") for m in (0, 3, 9))
      + line(f"M40 {py(DEADLINE):g} H348", LW, 1.5, True) + txt(348, py(DEADLINE) - 6, f"due: {DEADLINE // 60} min", 12, LW, "end")
      + txt(194, 208, "batches, one a minute (toy run, no slow jobs)", 12, MUT)),
    g("fade", t_dbl, rect(px(20), 36, px(29) - px(20), 153, MID, 0) + txt((px(20) + px(29)) / 2, 48, "2x", 13, CORAL, weight=600)),
    drawn(path(FIXED), t_nine - 1.0, CORAL, 3),
    g("fade", t_nine + 0.3, txt(px(34), py(WORST_FIXED) - 8, f"{POOL} GPUs", 13, CORAL, "start", weight=600)),
    drawn(path(GROWN), t_add, LIME, 3),
    g("fade", t_grow, txt(px(1), 66, f"{POOL} → {PEAK_GPUS} GPUs", 13, LIME, "start", weight=600)),
    g("up", t_fewer, rect(8, 218, 344, 40, P, 10, LW) + txt(22, 243, "late proofs", 14, MUT, "start") + txt(188, 244, f"{LATE_FIXED}", 19, CORAL, weight=600)
      + arrow(214, 238, 248, 238, LW) + txt(274, 244, f"{LATE_GROWN}", 19, LIME, weight=600)),
    g("fade", t_watch, txt(180, 278, "trigger: age of the oldest unproven batch", 13, LW)),
    g("fade", t_boot, txt(180, 296, f"a new GPU machine takes {BOOT // 60} minutes to start", 13, CORAL)),
]
figs["GrowPool"] = join(*parts)

# ---------- 16 open network ----------
t_buy, t_auction, t_low, t_stake, t_lose, t_check, t_late = (
    T(16, "outside operators", 0.6), T(16, "auctions each request", 3.2), T(16, "lowest bid wins", 5.0), T(16, "locked up a stake", 6.8),
    T(16, "lose some of it", 8.6), T(16, "checks every proof", 10.6), T(16, "only be late", 13.6))
parts = [
    pipeline(pool_label=None),
    g("fade", t_buy, txt(180, 224, "outside provers", 13, LW)),
    g("fade", t_buy, move(t_buy + 0.3, 0, 34 - 136, ticket(16, 124, "request", w=84) + ticket(16, 152, "deadline", MID, LW, w=84))),
]
for i, name in enumerate("ABC"):
    y = 98 + 34 * i
    parts.append(g("up", t_auction + 0.25 * i, rect(136, y, 88, 30, MID, 6) + txt(180, y + 20, f"prover {name}", 13, LW)))
parts += [
    during(t_low, t_stake, rect(136, 132, 88, 30, LIME, 6) + txt(180, 152, "B: low bid", 13, G, weight=600)),
    g("pop", t_stake + 0.3, rect(133, 129, 94, 36, LIME, 8, LW, 2.5) + txt(180, 152, "stake locked", 13, G, weight=600)),
    g("up", t_lose, rect(8, 236, 168, 46, P, 10, CORAL) + txt(92, 256, "misses deadline:", 13, LW) + txt(92, 274, "loses stake", 13, CORAL, weight=600)),
    g("up", t_check, rect(184, 236, 168, 46, P, 10, CORAL) + txt(268, 256, "fake proof:", 13, LW) + txt(268, 274, "chain rejects it", 13, CORAL, weight=600)),
    g("pop", t_check + 0.3, cross(241, 148, 7)),
    cap("late or rejected, never a false yes", t_late, y=297, fs=13),
]
figs["OpenBids"] = join(*parts)

# ---------- 17 pool size ----------
t_idle, t_need, t_28, t_32, t_64, t_drop, t_twice = (
    T(17, "Idle GPUs", 0.4), T(17, "about twenty eight GPUs", 5.0), T(17, "With twenty eight the pool", 7.0), T(17, "Thirty two had", 10.0),
    T(17, "Sixty four only", 12.0), T(17, "typical wait", 13.4), T(17, "twice the machines", 16.0))
W28 = SIZES[28][2]
K = 4.0
parts = [g("fade", t_idle, txt(12, 24, "GPUs in the pool (toy run)", 13, MUT, "start"))]
for y, n, d in ((52, 28, t_28), (118, 32, t_32), (184, 64, t_64)):
    t_typ, n_late, _ = SIZES[n]
    good = n_late == 0
    parts.append(g("fade", t_idle + 0.2, txt(12, y + 17, n, 18, LW, "start", weight=600)))
    parts.append(bar(46, y, n * K, 24, LIME if good else CORAL, d))
    note = f"falls behind: {n_late} of {N} late" if not good else f"none late, typical {mmss(t_typ)}"
    parts.append(g("fade", d + 0.5, txt(46, y + 44, note, 13, LIME if good else CORAL, "start", weight=600)))
parts += [
    g("fade", t_need, "".join(line(f"M{46 + W28 * K:g} {y - 6} V{y + 29}", LW, 2.5) for y in (52, 118, 184)) + txt(46 + W28 * K + 8, 40, f"work: about {round(W28)}", 13, LW, "start")),
    g("fade", t_twice, txt(302, 186 + 62, "2x the GPUs", 13, MUT, "end")),
    cap("leave room above the work", t_twice + 0.6, y=270),
    g("fade", T(17, "cannot add GPUs", 18.0), txt(180, 292, "no more GPUs? the sequencer slows down", 13, CORAL)),
]
figs["PoolSize"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
