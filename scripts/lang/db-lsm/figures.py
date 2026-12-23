"""Generate the db-lsm short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/db-lsm/figures.py src/components/shorts/figures/db-lsm
The files, balances and counts come from the sims' .out files. Animation timings come from the
narration's word timings in public/shorts/db-lsm/audio/manifest.json; without it, placeholders
are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-lsm"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def sim(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def num(name, label):
    return int(re.search(re.escape(label) + r" (\d+)", sim(name)).group(1))


def file_of(n):
    line = re.search(rf"^file {n} (.*)$", sim("story"), re.M).group(1)
    return [(k, int(v)) for k, v in (e.split("=") for e in line.split())]


FILES = {n: file_of(n) for n in (1, 2, 3)}
assert dict(FILES[1])["Alice"] == 7 and dict(FILES[2])["Alice"] == 6 and dict(FILES[1])["Bob"] == 8
assert "read Alice value 6 files checked 2 in file 2" in sim("story")
assert "erase from memory only: Bob reads 8 from file 1" in sim("story")
assert "merge files 2 to 4 and drop the marker: Bob reads 8" in sim("story")
assert "delete with the only copy on disk: Bob reads None" in sim("story")
A_OLD, A_NEW, B_OLD = dict(FILES[1])["Alice"], dict(FILES[2])["Alice"], dict(FILES[1])["Bob"]
CHANGES = num("blocks", "changes")
PER_BLOCK = num("blocks", "changes per block")
ENTRIES = num("blocks", "entries in the file")
BUSIEST = num("blocks", "busiest account changed")
assert (CHANGES, PER_BLOCK, ENTRIES) == (4000, 1000, 2799)
AVG = {int(a): float(b) for a, b in re.findall(r"files (\d+) average checked ([\d.]+)", sim("pile"))}
assert [AVG[n] for n in (1, 2, 4, 8)] == [1.0, 1.5, 2.4, 3.9]

COVER = [e.split("=") for e in re.search(r"^cover memtable (.*)$", sim("story"), re.M).group(1).split()]
KEYS = re.search(r"^toy keys arrive (.*)$", sim("blocks"), re.M).group(1).split()
MEMTABLE_MB = num("settings", "rocksdb default memtable MB")
MISSING = {int(a): int(b) for a, b in re.findall(r"files (\d+) average checked [\d.]+ missing key checks (\d+)", sim("pile"))}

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
        if words[: len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i : i + len(ph)] == ph:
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


def out(d, inner):
    return g("out", d, inner)


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def path(d, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, color, way="r"):
    d = dict(r="l-9 -6 v12 z", l="l9 -6 v12 z", d="l-6 -9 h12 z", u="l-6 9 h12 z")[way]
    return f'<path d="M{x:g} {y:g} {d}" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def bolt(x, y, s=1.0):
    """A lightning bolt whose top is near (x, y)."""
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})"><path d="M4 0 L-16 30 L-3 30 L-10 56 L18 20 L4 20 L14 0 Z" '
            f'fill="{CORAL}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def tick(x, y, color=LIME):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -12", color, 3.5)


def cross(x, y, color=CORAL):
    return path(f"M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12", color, 3.5)


# ---------- the one system: memtable on top (desk), then disk: the log and the sorted files, newest on top ----------
SX = (94, 178, 262)  # three slots in every row
SW = 80
MY = 24  # memtable panel top
LOGY = 96
FY = {3: 138, 2: 184, 1: 230}  # file rows
FH = 38


def cell(i, y, s, fill=MID, ink=LW, stroke=None, h=32, fs=13, dash=False):
    return rect(SX[i], y, SW, h, fill, 7, stroke, 2, dash) + txt(SX[i] + SW / 2, y + h / 2 + 5, s, fs, ink, weight=600)


def veil(x, y, w, h):
    """A half-clear cover, for something that is still there but no longer seen."""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{G}" fill-opacity="0.68"/>'


def mcell(i, s, **kw):
    return cell(i, MY + 9, s, **kw)


def fcell(n, i, s, **kw):
    return cell(i, FY[n] + 3, s, **kw)


def label(y, s, color=MUT, fs=13):
    return txt(12, y, s, fs, color, "start", weight=600)


def mem_panel(stroke=LW):
    return rect(88, MY, 260, 50, P, 10, stroke) + label(MY + 24, "memtable", LW) + label(MY + 40, "in memory", MUT, 12)


def divider():
    return path("M12 85 H348", MID, 2, True)


def log_row(title=True):
    return (label(LOGY + 20, "log") if title else "") + rect(88, LOGY, 260, 32, P, 8, MID)


def chip(k, s, color=LW, fill=MID):
    """k-th entry of the log, in arrival order (slots as the files)."""
    return rect(SX[k], LOGY + 4, SW, 24, fill, 5) + txt(SX[k] + SW / 2, LOGY + 21, s, 12, color)


def file_box(n, stroke=MID):
    y = FY[n]
    return rect(88, y, 260, FH, P, 8, stroke) + label(y + 24, f"file {n}")


def entry(k, v):
    return f"{k} {v}"


def file_row(n, hide=(), stroke=MID):
    cells = "".join(fcell(n, i, entry(k, v)) for i, (k, v) in enumerate(FILES[n]) if k not in hide)
    return file_box(n, stroke) + cells


def stack(ns=(3, 2, 1)):
    return "".join(file_row(n) for n in ns)


def ring(y, h, color, sw=3, x=86, w=264):
    return rect(x, y - 2, w, h + 4, "none", 10, color, sw)


figs = {}

# 1 Cover: writes go to memory, then down into sorted files.
figs["Cover"] = "\n".join([
    mem_panel(),
    "".join(up(0.2 + 0.2 * i, mcell(i, entry(k, v), fill=LW, ink=G)) for i, (k, v) in enumerate(COVER)),
    drawn("M180 82 V118", 0.9, LIME, 3), fade(1.4, head(180, 126, LIME, "d")),
    fade(1.0, txt(196, 108, "one straight run", 13, LIME, "start")),
    up(1.4, file_row(3, stroke=LIME)),
    up(1.7, file_row(2)),
    up(2.0, file_row(1)),
    caption("never changed once written", 2.3),
])

# 2 Thousand changes: scattered pages against one straight run.
t_each, t_hop, t_run, t_q = T(2, "a thousand accounts", 1.5), T(2, "random hashes", 5.0), T(2, "one straight run", 10.0), T(2, "without visiting", 13.0)
PG = {}
for n in range(32):
    PG[n] = (24 + 40 * (n % 8), 40 + 36 * (n // 8))
hops = (5, 18, 2, 27, 12, 23, 8, 30, 15, 17)
grid = "".join(rect(x, y, 34, 30, P, 5, MID) for x, y in PG.values())
lit = "".join(pop(t_hop + 0.3 * k, rect(PG[n][0], PG[n][1], 34, 30, CORAL, 5)) for k, n in enumerate(hops))
line = "M" + " L".join(f"{PG[n][0] + 17} {PG[n][1] + 15}" for n in hops)
run = "".join(pop(t_run + 0.12 * k, rect(24 + 26 * k, 210, 23, 30, LIME, 4)) for k in range(12))
figs["ThousandChanges"] = "\n".join([
    fade(t_each, txt(180, 26, f"one block: {PER_BLOCK:,} changes, toy", 14, LW, weight=600)),
    grid,
    drawn(line, t_hop, LW, 1.5),
    lit,
    fade(t_hop + 1.2, txt(180, 196, "old pages, all over the disk", 13, CORAL)),
    run,
    fade(t_run + 1.4, txt(180, 258, "one straight run at the end", 13, LIME, weight=600)),
    pop(t_q, rect(62, 268, 236, 24, P, 8, LW) + txt(180, 285, "visit no old page?", 14, LW, weight=600)),
])

# 4 The general idea: the sorted notepad in memory.
t_note, t_bob, t_alice, t_none = T(4, "notepad on the desk", 0.5), T(4, "Bob's new balance", 3.0), T(4, "Alice's is seven", 5.5), T(4, "No disk page", 9.0)
BIG = (82, 60, 196)  # x, row height, width


def pad_row(i, s, fill=LW, ink=G):
    return rect(100, 70 + 46 * i, 160, 38, fill, 8) + txt(180, 95 + 46 * i, s, 18, ink, weight=600)


figs["SortedPad"] = "\n".join([
    rect(72, 28, 216, 176, P, 14, LW), txt(180, 52, "memory: memtable", 13, MUT),
    fade(t_bob, move(t_alice + 0.1, 0, -46, pad_row(1, "Bob 8"))),
    fade(t_alice, g("slide2", t_alice, pad_row(0, f"Alice {A_OLD}", LIME))),
    fade(t_alice + 1.0, txt(180, 186, "kept sorted by name", 13, LIME, weight=600)),
    path("M12 222 H348", MID, 2, True),
    label(246, "disk"),
    "".join(rect(70 + 48 * k, 238, 40, 34, P, 6, MID) for k in range(5)),
    caption("no disk page touched", t_none, y=290),
])

# 5 A copy in the log, for the power cut.
t_lost, t_log, t_order, t_crash, t_back = T(5, "Memory is lost", 0.5), T(5, "end of a log", 4.0), T(5, "arrival order", 7.0), T(5, "After a crash", 10.0), T(5, "comes back", 13.0)
rows = [(0, "Alice 7"), (1, "Bob 8")]
back = "".join(
    fade(t_back - 1.0 + 0.4 * k, move(t_back - 0.8 + 0.4 * k, SX[k] - SX[i], (LOGY + 4) - (MY + 9), mcell(i, s_, fill=LIME, ink=G)))
    for k, (i, s_) in enumerate(((1, "Bob 8"), (0, "Alice 7"))))
figs["LogCopy"] = "\n".join([
    mem_panel(),
    divider(),
    fade(t_lost, out(t_back, ring(MY, 50, CORAL, 3))),
    out(t_crash + 0.6, "".join(mcell(i, s_, fill=LW, ink=G) for i, s_ in rows)),
    log_row(),
    pop(t_log, chip(0, "Bob 8", LW)),
    pop(t_log + 0.5, chip(1, "Alice 7", LW)),
    fade(t_order, txt(218, LOGY + 52, "arrival order: Bob, then Alice", 13, MUT)),
    out(t_back, pop(t_crash + 0.2, bolt(314, 2, 1.0))),
    back,
    caption("replay the log, the notepad returns", t_back + 0.8, y=210),
])

# 6 A full memtable becomes a sorted file.
t_full, t_write, t_sst, t_log_go, t_fresh, t_mb = T(6, "fills up", 1.0), T(6, "writes it out", 3.0), T(6, "sorted file", 5.0), T(6, "log can go", 8.0), T(6, "fresh", 10.0), T(6, "sixty four", 12.0)
dy = MY + 9 - (FY[1] + 3)
moving = "".join(move(t_write + 0.25 * i, 0, dy, fcell(1, i, entry(k, v), fill=LW, ink=G)) for i, (k, v) in enumerate(FILES[1]))
figs["FullFile"] = "\n".join([
    mem_panel(),
    divider(),
    log_row(),
    out(t_log_go + 0.3, chip(0, "Bob 8") + chip(1, "Alice 7") + chip(2, "Carol 4")),
    fade(t_full, out(t_write, ring(MY, 50, CORAL, 3) + txt(218, 17, "full", 13, CORAL, weight=600))),
    fade(t_write, file_box(1, LIME)),
    moving,
    pop(t_sst + 0.4, txt(218, FY[1] - 10, "SSTable: sorted, never changed", 13, LIME, weight=600)),
    fade(t_log_go + 0.6, txt(218, LOGY + 21, "old log, deleted", 13, MUT)),
    fade(t_fresh, ring(MY, 50, LIME, 3) + txt(218, MY + 31, "empty, ready", 14, LIME, weight=600)),
    pop(t_mb, rect(46, 156, 268, 40, P, 10, LW) + txt(180, 181, f"RocksDB default memtable: {MEMTABLE_MB} MB", 13, LW, weight=600)),
])

# 7 A written file is never changed.
t_drop, t_open, t_new, t_seven, t_beats = T(7, "drops to six", 0.8), T(7, "does not open", 3.0), T(7, "fresh memtable", 5.0), T(7, "still says seven", 7.0), T(7, "Newer beats", 9.0)
figs["NeverChanged"] = "\n".join([
    mem_panel(),
    divider(),
    file_row(1),
    fade(t_open, ring(FY[1], FH, LW, 2) + txt(218, FY[1] - 12, "sealed: never edited", 13, LW, weight=600)),
    fade(t_drop, move(t_new, 0, 102 - (MY + 9), mcell(0, f"Alice {A_NEW}", fill=LIME, ink=G))),
    out(t_new, fade(t_drop, txt(SX[0] + SW + 10, 123, "new value", 13, LIME, "start", weight=600))),
    fade(t_seven, rect(SX[0] - 3, FY[1], SW + 6, FH, "none", 9, CORAL, 3) + txt(SX[0] + SW / 2, FY[1] + FH + 18, "old copy", 13, CORAL, weight=600)),
    drawn(f"M{SX[1] + 30} {MY + 52} V{FY[1] - 40}", t_beats, LIME, 3),
    fade(t_beats + 0.5, head(SX[1] + 30, MY + 52, LIME, "u")),
    fade(t_beats + 0.6, txt(SX[1] + 44, 148, "newer beats older", 14, LIME, "start", weight=600)),
])

# 8 A block lands in memory.
t_block, t_random, t_slide, t_logend, t_none = T(8, "A block changes", 0.5), T(8, "hashed keys", 3.0), T(8, "slide into the memtable", 7.0), T(8, "onto the end of the log", 9.0), T(8, "rewrites no old page", 11.0)
arrive = KEYS
sorted_keys = sorted(arrive)
BY = 140


def keychip(x, y, s, fill=LW, ink=G):
    return rect(x, y, SW, 30, fill, 7) + txt(x + SW / 2, y + 20, s, 13, ink, code=True, weight=600)


flying = []
for i, k in enumerate(arrive):
    j = sorted_keys.index(k)
    start = (SX[i], BY + 6)
    end = (SX[j], MY + 10)
    flying.append(fade(t_random + 0.3 * i, move(t_slide + 0.3 * i, start[0] - end[0], start[1] - end[1], keychip(end[0], end[1], f"key {k}"))))
figs["BlockLands"] = "\n".join([
    mem_panel(),
    divider(),
    log_row(),
    fade(t_block, out(t_slide + 1.4, rect(88, BY, 260, 42, "none", 10, LW, 2, True) + label(BY + 26, "block", LW))),
    "".join(flying),
    "".join(pop(t_logend + 0.3 * i, chip(i, f"key {k}")) for i, k in enumerate(arrive)),
    out(t_none, fade(t_random + 1.0, txt(218, BY + 62, "hashed: no order at all", 13, MUT))),
    "".join(rect(88, y, 260, 32, P, 8, MID) + txt(218, y + 21, "older file, not touched", 13, MUT) for y in (212, 250)),
    fade(t_none, ring(212, 70, LIME, 3) + txt(218, 200, "no old page rewritten ✓", 14, LIME, weight=600)),
])

# 9 Four blocks, one file.
t_four, t_pop, t_out, t_drop, t_only = T(9, "four blocks make", 0.8), T(9, "Popular accounts", 4.0), T(9, "written out", 7.0), T(9, "older copies are dropped", 8.5), T(9, "holds only", 10.5)
blocks = "".join(up(0.4 + 0.5 * i, rect(16 + 84 * i, 24, 76, 40, MID, 8, LW, 1.5) + txt(54 + 84 * i, 42, f"block {i + 1}", 13, LW, weight=600)
                    + txt(54 + 84 * i, 57, f"{PER_BLOCK:,}", 12, MUT)) for i in range(4))
copies = "".join(
    pop(t_pop + 0.35 * i, rect(16 + 84 * i, 110, 76, 32, LW if i == 3 else MID, 7) + txt(54 + 84 * i, 131, f"hot: v{i + 1}", 13, G if i == 3 else LW, weight=600))
    for i in range(3))
newest = pop(t_pop + 1.05, rect(268, 110, 76, 32, LW, 7) + txt(306, 131, "hot: v4", 13, G, weight=600))
old = "".join(out(t_drop + 0.2 * i, pop(t_pop + 0.35 * i, rect(16 + 84 * i, 110, 76, 32, MID, 7) + txt(54 + 84 * i, 131, f"hot: v{i + 1}", 13, LW, weight=600))) for i in range(3))
gone = "".join(fade(t_drop + 0.3 + 0.2 * i, rect(16 + 84 * i, 110, 76, 32, "none", 7, CORAL, 1.5, True) + cross(54 + 84 * i, 126)) for i in range(3))
figs["FourBlocks"] = "\n".join([
    blocks,
    fade(t_pop, label(96, "one popular account in memory", LW)),
    old, newest, gone,
    drawn("M180 150 V176", t_out, LIME, 3), fade(t_out + 0.5, head(180, 182, LIME, "d")),
    up(t_only, rect(24, 190, 312, 72, P, 10, LIME)
       + txt(180, 216, "one sorted file, one pass", 13, MUT)
       + txt(180, 245, f"{CHANGES:,} changes → {ENTRIES:,} entries", 17, LIME, weight=600)),
    caption("toy model", t_only + 0.8),
])

# 10 The walk: Alice's balance.
t_start, t_mem, t_new, t_two, t_stop, t_old = T(10, "starts with the newest", 0.3), T(10, "Check the memtable", 2.5), T(10, "newest file", 5.0), T(10, "Check file two", 8.0), T(10, "read stops", 10.0), T(10, "still says seven", 11.5)


def step(t, y, h, color):
    return fade(t, ring(y, h, color, 3))


figs["FindAlice"] = "\n".join([
    mem_panel(),
    divider(),
    fade(t_start, txt(218, 100, "read Alice's balance", 14, LW, weight=600)),
    file_row(3), file_row(2), file_row(1),
    out(t_new, step(t_mem, MY, 50, LW)),
    pop(t_mem + 0.8, txt(218, MY + 31, "no Alice", 14, CORAL, weight=600)),
    out(t_two, step(t_new, FY[3], FH, LW)),
    pop(t_two - 0.6, cross(72, FY[3] + 19)),
    step(t_two, FY[2], FH, LIME),
    fade(t_two + 0.9, rect(SX[0] - 3, FY[2], SW + 6, FH, "none", 9, LIME, 4)),
    pop(t_stop, tick(78, FY[2] + 30)),
    fade(t_old, rect(88, FY[1], 260, FH, G, 8, MID, 2, True)),
    fade(t_old + 0.4, txt(218, FY[1] + 25, "never read: old 7", 14, MUT, weight=600)),
    caption("Alice 6, and stop", t_stop + 0.5),
])

# 11 More files, more looking.
t_one, t_two, t_four, t_eight, t_pile = T(11, "one file means", 2.5), T(11, "Two files", 5.0), T(11, "Four files", 7.0), T(11, "Eight files", 9.0), T(11, "Files keep piling", 11.0)
BASE, UNIT = 214, 36


def bar(i, n, t):
    h = AVG[n] * UNIT
    x = 38 + 76 * i
    return (up(t, rect(x, BASE - h, 56, h, LIME if n == 1 else LW, 6)) + fade(t + 0.3, txt(x + 28, BASE - h - 8, f"{AVG[n]:g}", 16, LW, weight=600))
            + fade(0.4 + 0.2 * i, txt(x + 28, BASE + 18, f"{n} file" + ("" if n == 1 else "s"), 13, MUT)))


figs["FilesPile"] = "\n".join([
    txt(180, 28, "files checked per read, average", 14, LW, weight=600),
    txt(180, 46, "toy model, keys that exist", 12, MUT),
    path(f"M24 {BASE} h312", MID, 3),
    bar(0, 1, t_one), bar(1, 2, t_two), bar(2, 4, t_four), bar(3, 8, t_eight),
    pop(t_pile, rect(46, 250, 268, 36, P, 10, CORAL) + txt(180, 273, "files pile up, reads pay", 15, CORAL, weight=600)),
])

# 12 A delete is one more write.
t_close, t_cant, t_marker, t_meets, t_hidden = T(12, "closes his account", 0.3), T(12, "cannot reach", 2.5), T(12, "writes a marker", 5.0), T(12, "A read meets", 9.0), T(12, "still holds", 11.0)
figs["DeleteMarker"] = "\n".join([
    mem_panel(),
    divider(),
    file_row(3), file_row(2), file_row(1),
    fade(t_close, txt(250, 102, "Bob closes his account", 13, LW, weight=600)),
    fade(t_cant, rect(SX[1] - 3, FY[1], SW + 6, FH, "none", 9, CORAL, 3, True)),
    up(t_marker, mcell(0, "Bob deleted", fill=P, stroke=LW, dash=True, fs=12)),
    pop(t_marker + 0.8, txt(236, MY + 30, "← tombstone", 14, LW, weight=600)),
    drawn(f"M{SX[0] + SW / 2} 118 V{MY + 56}", t_meets, LIME, 3),
    fade(t_meets + 0.6, head(SX[0] + SW / 2, MY + 52, LIME, "u")),
    fade(t_meets + 0.6, txt(SX[0] + SW / 2 + 12, 128, "read stops here: not found", 13, LIME, "start", weight=600)),
    fade(t_hidden, veil(SX[1], FY[1] + 3, SW, 32)),
    fade(t_hidden + 0.4, txt(218, FY[1] + FH + 18, f"Bob {B_OLD} stays on disk, unseen", 13, MUT)),
])

# 13 Watch out: erasing from memory.
t_three, t_close, t_erase, t_miss, t_find, t_dead, t_only = (T(13, "changed to three", 0.8), T(13, "closes the account", 3.0), T(13, "erases that entry", 5.0),
                                                            T(13, "misses the memtable", 7.0), T(13, "finds eight", 9.0), T(13, "back from the dead", 11.0), T(13, "Only a tombstone", 13.0))
figs["EraseWrong"] = "\n".join([
    mem_panel(),
    divider(),
    file_row(3), file_row(2), file_row(1),
    fade(t_three, out(t_erase, mcell(1, "Bob 3", fill=LW, ink=G))),
    fade(t_erase + 0.3, out(t_only, mcell(1, "", fill="none", stroke=CORAL, dash=True) + cross(SX[1] + SW / 2, MY + 25))),
    fade(t_miss, out(t_only, path(f"M80 {MY + 52} V{FY[1] + 19} H86", CORAL, 3))),
    fade(t_find, out(t_only, rect(SX[1] - 3, FY[1], SW + 6, FH, "none", 9, CORAL, 4))),
    out(t_only, pop(t_dead, rect(92, 98, 252, 30, CORAL, 9) + txt(218, 118, "Bob 8: back from the dead", 14, INK, weight=600))),
    up(t_only, mcell(1, "Bob deleted", fill=P, stroke=LIME, dash=True, fs=12) + tick(SX[1] + SW + 20, MY + 27)),
    fade(t_only + 0.5, veil(SX[1], FY[1] + 3, SW, 32)),
    fade(t_only + 0.6, txt(218, FY[1] + FH + 16, "Bob 8 hidden again", 13, MUT)),
    caption("write the marker, never just erase", t_only + 1.0, y=106),
])

# 14 A delete frees no space yet.
t_marker, t_old, t_merge, t_newer, t_back, t_stay = (T(14, "marker takes space", 0.5), T(14, "old eight", 2.5), T(14, "merge takes in", 5.0),
                                                     T(14, "only the newer files", 8.0), T(14, "eight comes back", 10.0), T(14, "stays until then", 12.0))
ROWS = {4: 40, 3: 82, 2: 124, 1: 190}


def srow(n, cells, stroke=MID):
    y = ROWS[n]
    return (rect(88, y, 170, 36, P, 8, stroke) + txt(12, y + 23, f"file {n}", 13, MUT, "start", weight=600)
            + txt(173, y + 23, cells, 13, LW, weight=600))


def names(n):
    return "  ".join(f"{k} {v}" for k, v in FILES[n] if k == "Alice") or "other accounts"


figs["NoSpace"] = "\n".join([
    srow(4, "Bob deleted"), srow(3, "other accounts"), srow(2, "other accounts"), srow(1, f"Bob {B_OLD}"),
    fade(t_marker, rect(86, ROWS[4] - 2, 174, 40, "none", 10, LW, 3)),
    fade(t_old, rect(86, ROWS[1] - 2, 174, 40, "none", 10, CORAL, 3)),
    fade(t_merge, out(t_newer, path(f"M270 {ROWS[4]} h10 V{ROWS[1] + 36} h-10", LIME, 3)
                      + txt(286, 112, "all four:", 13, LIME, "start", weight=600) + txt(286, 130, "both go", 13, LIME, "start", weight=600))),
    fade(t_newer, out(t_stay, path(f"M270 {ROWS[4]} h10 V{ROWS[2] + 36} h-10", CORAL, 3)
                      + txt(286, 92, "newer only,", 12, CORAL, "start", weight=600) + txt(286, 108, "drop it:", 12, CORAL, "start", weight=600))),
    fade(t_newer + 0.8, out(t_stay, rect(88, ROWS[4], 170, 36, G, 8, CORAL, 2, True) + txt(173, ROWS[4] + 23, "marker gone", 13, CORAL, weight=600))),
    pop(t_back, out(t_stay, rect(60, 240, 240, 34, CORAL, 9) + txt(180, 262, f"Bob reads {B_OLD} again", 15, INK, weight=600))),
    fade(t_stay + 0.3, rect(86, ROWS[4] - 2, 174, 40, "none", 10, LIME, 3)),
    fade(t_stay + 0.3, txt(286, 62, "keep it", 13, LIME, "start", weight=600)),
    pop(t_stay + 0.6, rect(36, 240, 288, 34, P, 9, LIME) + txt(180, 262, "keep the marker until a full merge", 14, LIME, weight=600)),
])

# 15 A missing key is the slowest.
t_zed, t_mem, t_f3, t_f2, t_f1, t_must, t_eight = (T(15, "Zed", 0.5), T(15, "memtable says no", 2.5), T(15, "File three says", 4.0), T(15, "File two", 5.5),
                                                   T(15, "file one", 6.3), T(15, "check everything", 8.0), T(15, "eight files", 11.0))
figs["MissingKey"] = "\n".join([
    mem_panel(),
    divider(),
    file_row(3), file_row(2), file_row(1),
    fade(t_zed, txt(218, 100, "read Zed: no such account", 14, LW, weight=600)),
    step(t_mem, MY, 50, CORAL), pop(t_mem + 0.4, cross(218, MY + 25)),
    step(t_f3, FY[3], FH, CORAL), pop(t_f3 + 0.3, cross(78, FY[3] + 30)),
    step(t_f2, FY[2], FH, CORAL), pop(t_f2 + 0.3, cross(78, FY[2] + 30)),
    step(t_f1, FY[1], FH, CORAL), pop(t_f1 + 0.3, cross(78, FY[1] + 30)),
    caption("checked everything, found nothing", t_must + 0.5),
    pop(t_eight, rect(96, 108, 244, 26, CORAL, 8) + txt(218, 126, f"with 8 files: {MISSING[8]} checks, toy", 14, INK, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures; timings from", "manifest" if CARDS else "placeholders")
