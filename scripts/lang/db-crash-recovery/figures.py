"""Generate the db-crash-recovery short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/db-crash-recovery/figures.py src/components/shorts/figures/db-crash-recovery
Every number comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/db-crash-recovery/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-crash-recovery"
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


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


WALK, CASE, SET, REC, LAY, FAIL = (read(n) for n in ("walk", "case", "settings", "recovery", "layers", "fsyncfail"))
REPORTED, RESTART, BEHIND = map(int, one(WALK, r"node reported (\d+), restarted at (\d+), behind by (\d+)"))
RERAN = [int(x) for x in one(WALK, r"ran again: (.*)")[0].split()]
A0, B0 = one(CASE, r"disk pages before replay: alice (\d+) bob (\d+)")
L1 = one(CASE, r"log 1: alice (\d+) bob (\d+)")
L2 = one(CASE, r"log 2: alice (\d+) bob (\d+)")
L3 = one(CASE, r"never flushed: alice (\d+) bob (\d+)")
assert one(CASE, r"after replay: alice (\d+) bob (\d+)") == L2
S_ANS, S_KEPT = map(int, one(SET, r"strict: answered (\d+), kept (\d+), lost \d+"))
R_ANS, R_KEPT = map(int, one(SET, r"relaxed: answered (\d+), kept (\d+), lost \d+"))
CKPT = [tuple(map(int, one(REC, rf"every {n}: (\d+) (\d+) (\d+)"))) for n in (10, 100, 1000)]
STOPS = [l.split(":")[0] for l in LAY if ": program crash " in l]
assert STOPS == ["program buffer", "system memory", "drive cache", "disk"]
OLD, NEW = one(FAIL, r"first fsync error, second fsync ok, disk has (\d+), expected (\d+)")
AMOUNT = one(WALK, r"request: alice withdraws (\d+)")[0]
FLUSHES = [int(x) for x in one(SET, r"relaxed flushes after commits: (.*)")[0].split()]
COMMITS = int(one(REC, r"interval: .*, over (\d+) commits")[0])
KEPT = dict((m[0], (m[1] == "kept", m[2] == "kept")) for m in
            (re.fullmatch(r"(.+): program crash (kept|lost), power cut (kept|lost)", l).groups() for l in LAY if ": program crash " in l))


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=288, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def bolt(x, y, color=CORAL, s=1.0):
    pts = [(6, -16), (-8, 3), (0, 3), (-6, 16), (10, -4), (1, -4), (6, -16)]
    d = "M" + " L".join(f"{x + px * s:g} {y + py * s:g}" for px, py in pts) + " Z"
    return f'<path d="{d}" fill="{color}"/>'


def join(*parts):
    return "\n".join(parts)


# ---------- the one picture: four stops on the way to disk ----------
NAMES = ["program buffer", "system memory", "drive cache", "disk"]
NOTES = ["in the app", "the desk", "inside the drive", "the shelf"]
BY = [10, 70, 130, 190]
BH = 50


def bands(solid=(), y=BY, width=344):
    out = []
    for i, (n, note) in enumerate(zip(NAMES, NOTES)):
        disk = i == 3
        out.append(rect(8, y[i], width, BH, P if not disk else MID, 10, LIME if disk else MID, 2))
        out.append(txt(20, y[i] + 22, n, 14, LW, "start", weight=600))
        out.append(txt(20, y[i] + 40, note, 12, MUT, "start"))
    out.append("".join(line(f"M{180} {y[i] + BH + 2} V{y[i + 1] - 3}", MID, 3) for i in range(3)))
    return join(*out)


def packet(x, y, s=None, fill=LW, ink=G, w=86):
    return rect(x, y, w, 30, fill, 8) + txt(x + w / 2, y + 20, s or f"alice {NEW}", 13, ink, code=True, weight=600)


PX = 152  # packet left edge
MX = 320  # mark centre

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("fade", 0.2, bands()),
    *[g("pop", 0.6 + 0.35 * i, cross(MX, BY[i] + 25)) for i in range(3)],
    g("pop", 1.7, tick(MX, BY[3] + 25, LIME, 4.5)),
    g("up", 1.9, packet(PX, BY[3] + 10, fill=LIME)),
    g("fade", 0.4, txt(PX + 43, BY[0] + 30, "saved?", 17, LIME, weight=600)),
    g("fade", 0.9, txt(PX + 43, BY[1] + 30, "saved?", 17, LIME, weight=600)),
    g("fade", 1.3, txt(PX + 43, BY[2] + 30, "saved?", 17, LIME, weight=600)),
    cap("only the last stop survives a power cut", 2.2, 266, MUT, 14),
)

# ---------- 2 the node went back ----------
C = 2
t_say = T(C, "latest block", 1.0)
t_fail = T(C, "the power fails", 3.6)
t_again = T(C, "starts again", 5.0)
t_where = T(C, "where did", 9.0)
BX = [14 + 57 * i for i in range(6)]
NUMS = list(range(REPORTED - 5, REPORTED + 1))


def blk(i, n, fill=LW, ink=G):
    return rect(BX[i], 150, 47, 44, fill, 7) + txt(BX[i] + 23.5, 177, n, 14, ink, code=True, weight=600)


chain = [line(f"M{BX[0]} 172 H{BX[5] + 47}", MID, 3)]
for i, n in enumerate(NUMS):
    if n <= RESTART:
        chain.append(blk(i, n))
    else:
        chain.append(g("out", t_again, blk(i, n)))
        chain.append(g("fade", t_again + 0.3, rect(BX[i], 150, 47, 44, G, 7, CORAL, 2, True) + txt(BX[i] + 23.5, 179, "?", 18, CORAL, weight=600)))
figs["WentBack"] = join(
    rect(90, 16, 180, 100, P, 12, LW),
    txt(180, 42, "node N1", 14, MUT, weight=600),
    txt(180, 66, "latest block", 13, MUT),
    during(t_say, t_fail + 0.2, txt(180, 100, REPORTED, 30, LIME, code=True, weight=600)),
    during(t_fail + 0.55, t_again, rect(96, 72, 168, 40, P, 8) + txt(180, 98, "off", 18, CORAL, weight=600)),
    g("fade", t_again + 0.32, txt(180, 100, RESTART, 30, CORAL, code=True, weight=600)),
    during(t_fail, t_again, bolt(304, 66, CORAL, 1.8) + txt(304, 112, "power cut", 13, CORAL, weight=600)),
    g("fade", 0.3, join(*chain)),
    g("pop", t_where, txt(180, 236, f"where did {BEHIND} blocks go?", 18, CORAL, weight=600)),
)

# ---------- 4 a write stops along the way ----------
C = 4
t_bal = T(C, "drops to", 0.8)
t_buf = T(C, "program's own buffer", 2.6)
t_call = T(C, "a write call", 5.0)
t_drive = T(C, "goes to the drive", 7.6)
t_disk = T(C, "last comes", 11.0)
t_cut = T(C, "only what reaches", 13.0)
p = packet(PX, BY[3] + 10)
p = move(t_call + 0.3, 0, BY[0] - BY[1], move(t_drive + 0.2, 0, BY[1] - BY[2], move(t_disk + 0.2, 0, BY[2] - BY[3], p)))
figs["WriteStops"] = join(
    bands(),
    g("fade", t_bal, p),
    g("pop", t_buf + 0.3, txt(MX - 24, BY[0] + 30, "saved? no", 13, CORAL, weight=600)),
    g("pop", t_call + 1.0, txt(MX - 24, BY[1] + 30, "saved? no", 13, CORAL, weight=600)),
    g("pop", t_drive + 0.9, txt(MX - 24, BY[2] + 30, "saved? no", 13, CORAL, weight=600)),
    g("pop", t_disk + 0.9, txt(MX - 24, BY[3] + 30, "saved? yes", 13, LIME, weight=600)),
    g("fade", t_cut, "".join(rect(6, BY[i] - 2, 348, BH + 4, "none", 11, CORAL, 2.5, True) for i in range(3))),
    cap("only the disk keeps it through a power cut", t_cut + 0.4, 268, LIME, 14),
)

# ---------- 5 a flush pushes it ----------
C = 5
t_fs = T(C, "call fsync", 1.6)
t_push = T(C, "it pushes", 3.0)
t_cache = T(C, "drive's cache", 5.4)
t_ret = T(C, "does not return", 7.0)
t_done = T(C, "says it is done", 9.0)
t_slow = T(C, "that wait", 11.0)
p = packet(PX, BY[3] + 10, fill=LIME)
p = move(t_push + 0.3, 0, BY[1] - BY[2], move(t_cache + 0.2, 0, BY[2] - BY[3], p))
figs["FlushPush"] = join(
    bands(),
    g("fade", 0.4, p),
    g("pop", t_fs, pill(PX - 8, BY[0] + 10, 102, 30, "fsync()", LIME, LIME, G, 14)),
    drawn(f"M{PX + 108} {BY[0] + 44} V{BY[3] + 12} m-6 -8 l6 8 l6 -8", t_push, LIME, 3),
    during(t_ret, t_done + 0.2, txt(MX - 20, BY[0] + 30, "waiting...", 13, CORAL, weight=600)),
    g("pop", t_done + 0.55, txt(MX - 20, BY[0] + 30, "done ✓", 14, LIME, weight=600)),
    drawn(f"M{MX} {BY[3] + 8} V{BY[0] + 46} m-6 8 l6 -8 l6 8", t_done - 0.3, LW, 2.5),
    cap("the call waits for the drive", t_slow, 268, LIME, 15),
)

# ---------- 6 two crashes ----------
C = 6
t_prog = T(C, "only the program", 0.6)
t_live = T(C, "lives on", 2.6)
t_power = T(C, "the power fails", 6.4)
t_gone = T(C, "is gone", 7.6)
t_either = T(C, "either way", 13.0)
TY = [78, 124, 170, 216]
CX = [220, 306]
out = [txt(CX[0], 30, "program", 13, LW, weight=600), txt(CX[0], 46, "crash", 13, LW, weight=600),
       txt(CX[1], 30, "power", 13, LW, weight=600), txt(CX[1], 46, "cut", 13, LW, weight=600),
       txt(20, 46, "the write sits in", 12, MUT, "start")]
for i, n in enumerate(NAMES):
    out.append(rect(8, TY[i] - 20, 344, 40, MID if i == 3 else P, 8))
    out.append(txt(20, TY[i] + 5, n, 14, LW, "start", weight=600))
def mark(i, col):
    return (tick if KEPT[NAMES[i]][col] else cross)(CX[col], TY[i])


figs["TwoCrashes"] = join(
    join(*out),
    g("fade", t_prog, line("M196 54 H244", CORAL, 3)),
    *[g("pop", t_live + 0.5 * (i - 1), mark(i, 0)) for i in (1, 2, 3)],
    *[g("pop", t_gone + 0.35 * (i - 1), mark(i, 1)) for i in (1, 2, 3)],
    g("fade", t_power, line("M282 54 H330", CORAL, 3)),
    g("pop", t_either, mark(0, 0) + mark(0, 1)),
    g("fade", t_either, rect(6, TY[0] - 22, 348, 44, "none", 9, CORAL, 2.5)),
    cap("no flush: safe from a program crash only", T(C, "but not the second", 9.6), 270, LIME, 14),
)

# ---------- 7 replay ----------
C = 7
t_before = T(C, "before the pages", 2.6)
t_behind = T(C, "pages can be behind", 4.6)
t_replay = T(C, "replays the log", 6.6)
t_each = T(C, "redoes each change", 7.8)
t_rows = T(C, "rows catch up", 9.2)
t_never = T(C, "never reached", 11.0)


def rec(x, n, a, b, stroke=LIME, dash=False, fill=P):
    return rect(x, 40, 108, 62, fill, 8, stroke, 2, dash) + txt(x + 54, 60, f"record {n}", 12, MUT) + txt(x + 54, 78, f"alice {a}", 13, LW, code=True) + txt(x + 54, 94, f"bob {b}", 13, LW, code=True)


def row(y, name, vals, times):
    """vals are shown one after another: the first at once, each later one at its time."""
    out = rect(70, y, 220, 36, LW, 8) + txt(108, y + 23, name, 14, G, weight=600)
    for i, v in enumerate(vals):
        inner = txt(240, y + 25, v, 18, G, code=True, weight=600)
        if i < len(vals) - 1:
            inner = g("out", times[i], inner)
        if i:
            inner = g("fade", times[i - 1] + 0.32, inner)
        out += inner
    return out


t1, t2 = t_replay + 0.3, max(t_each + 0.3, t_replay + 1.6)
cursor = rect(5, 36, 112, 70, "none", 10, CORAL, 3.5)
figs["ReplayLog"] = join(
    txt(8, 26, "the log, on disk", 13, LIME, "start", weight=600),
    g("fade", 0.3, rec(7, 1, *L1) + rec(121, 2, *L2)),
    g("out", t_never, g("fade", 0.6, rec(245, 3, *L3, stroke=MUT, dash=True))),
    g("fade", t_never + 0.32, rect(245, 40, 108, 62, "none", 8, CORAL, 2, True) + txt(299, 68, "never", 13, CORAL, weight=600) + txt(299, 86, "flushed", 13, CORAL, weight=600)),
    during(t1, t2 - 0.1, cursor),
    g("fade", t2, move(t2, -114, 0, rect(119, 36, 112, 70, "none", 10, CORAL, 3.5))),
    txt(70, 140, "the accounts pages", 13, MUT, "start"),
    row(150, "alice", [A0, L1[0], L2[0]], [t1 + 0.3, t2 + 0.3]),
    row(194, "bob", [B0, L1[1], L2[1]], [t1 + 0.5, t2 + 0.5]),
    during(t_behind, t1 + 0.2, txt(322, 195, "behind", 13, CORAL, weight=600)),
    g("pop", t_rows + 0.3, tick(318, 190, LIME, 4)),
    cap("replay redoes what reached the log", t_each + 0.6, 266, LIME, 14),
)

# ---------- 8 checkpoint ----------
C = 8
t_long = T(C, "now and then", 0.8)
t_writes = T(C, "writes every changed page", 3.4)
t_mark = T(C, "marks the spot", 5.6)
t_start = T(C, "replay starts", 7.4)
t_more = T(C, "more checkpoints", 9.0)
t_pg = T(C, "more page writes", 11.0)
FX = [96, 214]


def flag(x):
    return line(f"M{x} 70 V28", LIME, 3) + f'<path d="M{x} 28 h22 l-6 7 l6 7 h-22 Z" fill="{LIME}"/>'


out = [rect(12, 56, 336, 16, P, 8, MID)]
out += [line(f"M{x} 59 V69", LW, 2) for x in range(24, 300, 14)]
bars = []
mx = max(c[0] for c in CKPT)
for i, (n, (writes, avg, longest)) in enumerate(zip((10, 100, 1000), CKPT)):
    y = 152 + 34 * i
    w = max(5, 130 * writes / mx)
    bars.append(g("fade", t_more, txt(74, y + 13, f"every {n}", 12, LW, "end", weight=600)))
    bars.append(g("grow", t_pg + 0.2 * i, rect(82, y, w, 18, CORAL, 5)))
    bars.append(g("fade", t_pg + 0.2 * i + 0.3, txt(88 + w, y + 13, f"{writes:,}", 12, CORAL, "start", code=True)))
    bars.append(g("fade", t_pg + 1.0 + 0.2 * i, txt(350, y + 13, f"{avg}", 13, LIME, "end", code=True, weight=600)))
figs["CheckpointMark"] = join(
    join(*out),
    g("fade", t_long, txt(12, 90, "the log", 12, MUT, "start")),
    g("drop", t_writes, g("fade", t_writes, flag(FX[0]) + txt(FX[0], 22, "checkpoint", 12, LIME, weight=600))),
    g("drop", t_mark, g("fade", t_mark, flag(FX[1]))),
    g("pop", t_mark + 0.4, bolt(318, 42, CORAL, 1.0) + txt(318, 20, "crash", 12, CORAL, weight=600)),
    drawn(f"M{FX[1]} 82 H304 m-7 -6 l7 6 l-7 6", t_start, CORAL, 4),
    g("fade", t_start + 0.3, txt(254, 101, "replay", 13, CORAL, weight=600)),
    g("fade", t_more, txt(82, 124, "pages written", 12, CORAL, "start", weight=600) + txt(350, 124, "avg replay", 12, LIME, "end", weight=600) + txt(82, 142, "every N commits", 12, MUT, "start")),
    join(*bars),
    cap(f"toy model, {COMMITS:,} commits", t_pg + 1.4, 270, MUT, 13),
)

# ---------- 9 strict or relaxed ----------
C = 9
t_wait = T(C, "wait for its log", 1.0)
t_first = T(C, "answer first", 4.4)
t_crash = T(C, "a crash can lose", 7.6)
t_clean = T(C, "cleanly", 10.0)
t_lite = T(C, "sqlite", 12.4)


def cell(x, y, n, fill=LIME, ink=G):
    return rect(x, y, 34, 34, fill, 7) + txt(x + 17, y + 22, n, 14, ink, code=True, weight=600)


out = [txt(8, 30, "strict: flush, then answer", 14, LIME, "start", weight=600)]
cx = [8 + 43 * i for i in range(8)]
for i in range(S_ANS):
    out.append(g("pop", t_wait + 0.2 * i, cell(cx[i], 42, i + 1)))
out.append(g("fade", t_crash + 1.0, txt(8, 98, f"answered {S_ANS}, kept {S_KEPT}", 13, LW, "start", code=True)))
out.append(g("fade", t_first - 0.2, txt(8, 140, "relaxed: answer, flush later", 14, LW, "start", weight=600)))
for i in range(R_ANS):
    c = cell(cx[i], 152, i + 1, LW)
    if i < R_KEPT:
        out.append(g("pop", t_first + 0.2 * i, c))
    else:
        out.append(g("out", t_crash + 0.6, g("pop", t_first + 0.2 * i, c)))
        out.append(g("fade", t_crash + 0.9, rect(cx[i], 152, 34, 34, "none", 7, CORAL, 2, True) + cross(cx[i] + 17, 169, 6)))
for i in [n - 1 for n in FLUSHES]:
    out.append(g("fade", t_first + 0.2 * i + 0.3, line(f"M{cx[i] + 38.5} 148 V192", LIME, 3) + txt(cx[i] + 38.5, 206, "flush", 12, LIME)))
figs["StrictRelaxed"] = join(
    join(*out),
    g("pop", t_crash, bolt(336, 136, CORAL, 1.1)),
    g("fade", t_crash + 1.2, txt(8, 234, f"answered {R_ANS}, kept {R_KEPT}", 13, CORAL, "start", code=True)),
    g("fade", t_clean, txt(352, 234, "rest intact", 13, LIME, "end", weight=600)),
    cap("Postgres and SQLite let you choose", t_lite, 264, LIME, 14),
    cap("toy model, eight commits", t_wait + 0.4, 288, MUT, 12),
)

# ---------- 10 geth skips the wait ----------
C = 10
t_geth = T(C, "geth", 0.4)
t_nowait = T(C, "without waiting", 3.6)
t_code = T(C, "its code says", 6.0)
t_cost = T(C, "cost a lot", 8.4)
t_lose = T(C, "may lose recent", 10.4)
t_rec = T(C, "expected to recover", 12.4)
figs["GethSkips"] = join(
    rect(8, 26, 100, 64, P, 12, LW) + txt(58, 53, "Geth", 16, LW, weight=600) + txt(58, 74, "node", 12, MUT),
    rect(200, 16, 152, 96, P, 10, MID) + txt(276, 36, "Pebble, in memory", 12, MUT),
    rect(200, 176, 152, 62, MID, 10, LIME) + txt(276, 232, "disk", 13, LW, weight=600),
    drawn("M110 46 H196 m-7 -6 l7 6 l-7 6", t_geth + 0.6, LW, 2.5),
    g("fade", t_geth + 1.1, rect(214, 46, 124, 26, LW, 6) + txt(276, 64, "block data", 12, G, weight=600)),
    drawn("M196 76 H112 m7 -6 l-7 6 l7 6", t_nowait, LIME, 2.5),
    g("pop", t_nowait + 0.3, txt(153, 100, "ok, at once", 12, LIME, weight=600)),
    g("fade", t_nowait + 0.8, line("M276 114 V174", MUT, 2.5, True) + txt(286, 148, "later", 13, MUT, "start")),
    g("fade", t_nowait + 1.6, rect(214, 186, 124, 26, LW, 6) + txt(276, 204, "older data", 12, G, weight=600)),
    g("pop", t_cost, pill(12, 150, 162, 34, "flush every time?", P, CORAL, LW, 13) + txt(93, 204, "slower", 14, CORAL, weight=600)),
    g("out", t_lose + 0.6, g("fade", t_nowait + 1.2, rect(214, 78, 124, 26, LW, 6) + txt(276, 96, "newest data", 12, G, weight=600))),
    g("pop", t_lose, bolt(182, 130, CORAL, 1.2)),
    g("fade", t_lose + 0.95, rect(214, 78, 124, 26, "none", 6, CORAL, 2, True) + txt(276, 96, "lost", 13, CORAL, weight=600)),
    cap("faster, and recovery is part of the plan", t_rec, 270, LIME, 14),
)

# ---------- 11 rewind and catch up ----------
C = 11
t_rep = T(C, "reported block", 0.9)
t_held = T(C, "disk only held", 3.8)
t_cutn = T(C, "after the cut", 7.0)
t_get = T(C, "gets the three", 8.4)
t_run = T(C, "runs them again", 10.4)
t_geth = T(C, "geth rewinds", 12.4)
BX2 = [14 + 57 * i for i in range(6)]
back = t_cutn + 0.5


def blk2(i, n, fill=LW, ink=G, y=148):
    return rect(BX2[i], y, 47, 40, fill, 7) + txt(BX2[i] + 23.5, y + 25, n, 14, ink, code=True, weight=600)


def head_mark(i):
    x = BX2[i] + 23.5
    return txt(x, 120, "latest", 12, LIME, weight=600) + f'<path d="M{x - 8} 128 h16 l-8 12 Z" fill="{LIME}"/>'


first = NUMS.index(RERAN[0])
i_re = NUMS.index(RESTART)
times = [t_get + 0.6 + 1.0 * k for k in range(len(RERAN))]
out = [line(f"M{BX2[0]} 168 H{BX2[5] + 47}", MID, 3)]
for i, n in enumerate(NUMS):
    if n <= RESTART:
        out.append(blk2(i, n))
    else:
        k = RERAN.index(n)
        out.append(g("out", back, blk2(i, n)))
        out.append(during(back + 0.2, times[k] + 0.3, rect(BX2[i], 148, 47, 40, G, 7, CORAL, 2, True)))
        out.append(g("fade", times[k], move(times[k], 0, -102, blk2(i, n, LIME, G))))
peers = [rect(BX2[first] - 8, 26, 3 * 57 + 6, 68, P, 10, MID), txt(BX2[first] + 80, 20, "peers still have them", 12, MUT)]
for k, n in enumerate(RERAN):
    peers.append(blk2(NUMS.index(n), n, LW, G, 46))
# the marker: at the reported block, back after the cut, then forward one block at a time.
# Each move layer adds its own offset until its time.
moves = [(back, 5, i_re)] + [(times[k] + 0.4, i_re + k, i_re + k + 1) for k in range(len(RERAN))]
el = head_mark(5)
for t, a, b in moves:
    el = move(t, BX2[a] - BX2[b], 0, el)
figs["NodeRewinds"] = join(
    g("fade", t_get, join(*peers)),
    join(*out),
    g("fade", t_rep, el),
    g("fade", t_held, line(f"M{BX2[i_re] + 23.5} 194 V210", LIME, 3) + pill(BX2[i_re] - 14, 210, 75, 26, "on disk", P, LIME, LW, 12)),
    during(t_cutn, t_get, bolt(40, 56, CORAL, 1.4) + txt(40, 96, "cut", 13, CORAL, weight=600)),
    g("pop", times[-1] + 0.8, tick(BX2[5] + 24, 214, LIME, 4)),
    cap(f"back {BEHIND} blocks, then forward again", max(t_run + 0.4, times[-1] + 0.6), 266, LIME, 14),
    g("fade", t_geth, txt(180, 288, "Geth rewinds when head state is missing", 12, MUT)),
)

# ---------- 12 the exchange ----------
C = 12
t_ask = T(C, "asks to withdraw", 0.5)
t_rec2 = T(C, "answers recorded", 2.8)
t_rx = T(C, "relaxed saving", 4.4)
t_erase = T(C, "can erase", 6.0)
t_nowhere = T(C, "nowhere else", 8.0)
t_doc = T(C, "postgres's docs", 11.0)
figs["ExchangeLost"] = join(
    rect(8, 24, 92, 108, "#fff", 12) + txt(54, 46, "Alice", 14, G, weight=600),
    rect(214, 16, 138, 146, P, 12, LW) + txt(283, 38, "exchange", 14, LW, weight=600) + txt(283, 58, "ledger", 12, MUT),
    drawn("M104 62 H208 m-7 -6 l7 6 l-7 6", t_ask, LW, 2.5),
    g("fade", t_ask + 0.3, txt(157, 52, f"withdraw {AMOUNT}", 13, LW, code=True)),
    during(t_ask + 0.6, t_erase + 0.4, rect(222, 70, 122, 36, LW, 7) + txt(283, 93, f"alice -{AMOUNT}", 13, G, code=True, weight=600)),
    drawn("M208 100 H104 m7 -6 l-7 6 l7 6", t_rec2, LIME, 2.5),
    g("pop", t_rec2 + 0.4, pill(16, 62, 76, 30, "recorded", LIME, LIME, G, 13)),
    during(t_rx, t_erase + 0.6, txt(283, 128, "not flushed yet", 12, CORAL, weight=600)),
    g("pop", t_erase, bolt(196, 132, CORAL, 1.3)),
    g("fade", t_erase + 0.75, rect(222, 70, 122, 36, "none", 7, CORAL, 2, True) + txt(283, 93, "gone", 14, CORAL, weight=600)),
    g("up", t_nowhere, rect(80, 178, 200, 44, "none", 10, CORAL, 2.5, True) + txt(180, 205, "no other copy", 15, CORAL, weight=600)),
    g("fade", t_doc, txt(180, 250, "Someone acts on the answer?", 14, LW, weight=600)),
    cap("then flush before you answer", t_doc + 1.0, 276, LIME, 15),
)

# ---------- 13 the rule ----------
C = 13
t_kind = T(C, "for each kind", 1.2)
t_node = T(C, "node's state", 2.8)
t_idx = T(C, "indexer's tables", 5.4)
t_led = T(C, "a ledger", 7.2)
t_wd = T(C, "withdrawal record", 8.2)
t_strict = T(C, "be strict", 10.6)
t_sd = T(C, "the system design", 11.6)


def card2(x, y, s, stroke):
    return rect(x, y, 148, 44, P, 10, stroke) + txt(x + 74, y + 27, s, 14, LW, weight=600)


figs["RebuildRule"] = join(
    g("fade", t_kind, txt(86, 34, "can rebuild", 15, LIME, weight=600) + txt(274, 34, "only copy", 15, CORAL, weight=600)),
    g("fade", t_kind, line("M180 20 V220", MID, 2, True)),
    g("up", t_node, card2(12, 48, "node state", LIME)),
    g("up", t_idx, card2(12, 102, "indexer tables", LIME)),
    g("fade", t_idx + 0.4, drawn("M86 196 V152 m-7 7 l7 -7 l7 7", t_idx + 0.4, LIME, 3) + txt(86, 214, "from the chain", 13, LIME, weight=600)),
    g("up", t_led, card2(200, 48, "ledger", CORAL)),
    g("up", t_wd, card2(200, 102, "withdrawals", CORAL)),
    g("pop", t_strict, pill(214, 166, 120, 34, "be strict", CORAL, CORAL, INK, 15)),
    g("pop", t_node + 0.8, pill(26, 224, 120, 30, "relaxed ok", LIME, LIME, G, 13)),
    cap("save the signed payment, then send", t_sd + 0.6, 280, LW, 14),
)

# ---------- 14 a failed flush ----------
C = 14
t_err = T(C, "after an error", 1.0)
t_again = T(C, "looks sensible", 2.4)
t_clean = T(C, "marked that data clean", 5.8)
t_next = T(C, "next call", 8.0)
t_nodisk = T(C, "never gets it", 9.8)
t_panic = T(C, "now panics", 12.0)
t_replay = T(C, "replays its log", 13.2)


def shelf(y, name, sub, fill):
    return rect(8, y, 344, 54, fill, 10) + txt(20, y + 24, name, 14, LW, "start", weight=600) + txt(20, y + 42, sub, 12, MUT, "start")


figs["FlushFailed"] = join(
    shelf(48, "system memory", "the desk", P),
    shelf(160, "disk", "the shelf", MID),
    packet(158, 60, "alice " + NEW),
    during(0.3, t_clean, txt(304, 80, "changed", 13, CORAL, weight=600)),
    g("fade", t_clean + 0.32, txt(304, 80, "marked clean", 12, CORAL, weight=600)),
    g("fade", t_replay + 0.95, rect(158, 172, 86, 30, P, 8, LIME)),
    g("out", t_replay + 0.6, packet(158, 172, "alice " + OLD, LW, G)),
    g("fade", t_replay + 0.95, packet(158, 172, "alice " + NEW, LIME, G)),
    drawn("M112 108 V154 m-6 -8 l6 8 l6 -8", 0.6, LW, 2.5),
    during(t_err - 0.4, t_clean, pill(130, 116, 130, 30, "fsync: error", CORAL, CORAL, INK, 13)),
    g("pop", t_next, pill(130, 116, 130, 30, "fsync: ok ?", P, CORAL, LW, 13)),
    during(t_nodisk, t_replay + 0.6, txt(304, 192, "still old", 13, CORAL, weight=600)),
    g("pop", t_panic, pill(30, 232, 120, 32, "PANIC", CORAL, CORAL, INK, 15)),
    drawn("M154 248 H204 m-7 -6 l7 6 l-7 6", t_replay, LIME, 3),
    g("pop", t_replay + 0.3, pill(210, 232, 120, 32, "replay log", P, LIME, LW, 14)),
    cap("never trust a second try", T(C, "is not one", 17.0), 288, LIME, 14),
)

# ---------- 15 a drive that lies ----------
C = 15
t_done = T(C, "answer done", 0.9)
t_vol = T(C, "volatile cache", 3.0)
t_docs = T(C, "postgres's docs warn", 4.6)
t_flush = T(C, "even a flush", 9.6)
t_know = T(C, "know what", 11.8)
figs["DriveLies"] = join(
    rect(8, 16, 104, 56, P, 12, LW) + txt(60, 42, "program", 14, LW, weight=600) + txt(60, 62, "fsync()", 13, LIME, code=True),
    rect(152, 14, 200, 224, P, 14, MID) + txt(252, 34, "the drive", 13, MUT),
    rect(168, 46, 168, 74, P, 10, LIME, 2) + txt(252, 66, "cache", 13, LW, weight=600),
    rect(168, 156, 168, 68, MID, 10) + txt(252, 176, "flash or platter", 13, LW, weight=600),
    drawn("M114 56 H164 m-7 -6 l7 6 l-7 6", 0.4, LW, 2.5),
    g("out", t_flush, g("fade", 1.0, packet(209, 76))),
    drawn("M166 98 H114 m7 -6 l-7 6 l7 6", t_done, LIME, 2.5),
    g("pop", t_done + 0.3, txt(60, 102, "done ✓", 16, LIME, weight=600)),
    g("fade", t_vol, txt(252, 138, "volatile: empties without power", 12, CORAL)),
    g("pop", t_flush - 0.4, bolt(128, 148, CORAL, 1.6) + txt(128, 188, "power cut", 13, CORAL, weight=600)),
    g("fade", t_flush + 0.32, rect(209, 76, 86, 30, "none", 8, CORAL, 2, True) + txt(252, 96, "gone", 13, CORAL, weight=600)),
    g("fade", t_flush + 0.6, txt(252, 204, "nothing here", 13, CORAL, weight=600)),
    cap("done is only as true as the drive", t_know, 270, LIME, 14),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures;", "timed" if CARDS else "placeholder times")
