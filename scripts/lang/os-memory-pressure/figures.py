"""Generate the os-memory-pressure short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-memory-pressure/figures.py src/components/shorts/figures/os-memory-pressure
Numbers come from the sims' .out files (compared by check.py), the toy model they import
(sims/_mem.py) and the saved measurement in measured/oom.txt. Animation timings come from the
narration's word timings in public/shorts/os-memory-pressure/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "os-memory-pressure"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _mem  # noqa: E402  (our own toy model)


# ---------- numbers from the sims and the measurement ----------
def text(*p):
    return open(os.path.join(HERE, *p)).read()


HOST, NODE, VICTIM, OOM = text("sims", "host.out"), text("sims", "node.out"), text("sims", "victim.out"), text("measured", "oom.txt")


def hit(pattern, src):
    return re.search(pattern, src, re.M).groups()


STATES = {float(m[0]): tuple(float(v) for v in m[1:5]) for m in
          re.findall(r"^state want ([\d.]+) ram ([\d.]+) cache ([\d.]+) free ([\d.]+) swap ([\d.]+)", HOST, re.M)}
assert STATES[4.0] == (4.0, 11.2, 0.8, 0.0) and STATES[19.5] == (15.5, 0.5, 0.0, 4.0)
MS_FAST, MS_SWAP = float(hit(r"^block_ms no_swap (\d+)", HOST)[0]), float(hit(r"^block_ms swap_full (\d+)", HOST)[0])
assert (MS_FAST, MS_SWAP) == (100, 510)


def rows(name):
    """(step, live, heap, total, gc_share, killed) rows of one run in node.out."""
    out = []
    for m in re.findall(rf"^{name} step (\d+) live ([\d.]+) heap ([\d.]+) total ([\d.]+) gc ([\d.]+) killed (\d)", NODE, re.M):
        out.append((int(m[0]), float(m[1]), float(m[2]), float(m[3]), float(m[4]), m[5] == "1"))
    assert out, name
    return out


NONE4, SOFT4, NONE25, SOFT6 = rows("no_soft_cache4"), rows("soft_cache4"), rows("no_soft_cache2_5"), rows("soft_cache6")
assert NONE4[-1][1:4] == (4.0, 8.0, 8.4) and NONE4[-1][5]
assert SOFT4[-1][1:4] == (5.0, 7.2, 7.6) and not SOFT4[-1][5]
assert NONE25[-1][1:4] == (3.5, 7.0, 7.4) and not NONE25[-1][5]
assert SOFT6[-1][1] == 6.5 and SOFT6[-1][5]
OFTEN = float(hit(r"^collects_times_as_often ([\d.]+)", NODE)[0])
assert OFTEN > 2                                                   # "more than twice as often"
LIMIT, OUTSIDE, SOFT = _mem.LIMIT_GB, _mem.OUTSIDE_GB, 7.2
assert LIMIT == 8 and SOFT == round(LIMIT * 0.9, 1)

N1_GB, SHIP_GB, OTHER_GB = (float(v) for v in hit(r"^at_kill n1 ([\d.]+) shipper ([\d.]+) other ([\d.]+)", VICTIM))
assert hit(r"^victim (\w+)$", VICTIM)[0] == "n1" and hit(r"^victim_with_n1_adjusted (\w+)$", VICTIM)[0] == "shipper"

M_LIMIT = int(hit(r"^limit_mb (\d+)", OOM)[0])
M_AFTER = tuple(int(v) for v in hit(r"^after_reading_file anon_mb (\d+) cache_mb (\d+)", OOM))
M_STEPS = [tuple(int(v) for v in m) for m in re.findall(r"^allocated_mb (\d+) anon_mb (\d+) cache_mb (\d+)", OOM, re.M)]
M_EXIT, M_KILLS = int(hit(r"^exit_status (\d+)", OOM)[0]), int(hit(r"^oom_kill (\d+)", OOM)[0])
M_AVAIL = int(hit(r"^machine_available_mb (\d+)", OOM)[0])
assert (M_LIMIT, M_AFTER[1], M_STEPS[-1][0], M_STEPS[-1][2], M_EXIT, M_KILLS) == (200, 150, 190, 1, 137, 1)
assert 8500 < M_AVAIL < 9800                                       # "about nine gigabytes"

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


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.5), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def move(d, dx, dy, inner):
    """inner is drawn at its end position; it appears at d, offset by (dx, dy), then slides home."""
    return fade(d, g("move", d + 0.2, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def path(d, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, color, way="r"):
    d = dict(r="l-9 -6 v12 z", l="l9 -6 v12 z", d="l-6 -9 h12 z", u="l-6 9 h12 z")[way]
    return f'<path d="M{x:g} {y:g} {d}" fill="{color}"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=3):
    way = "r" if x2 - x1 > abs(y2 - y1) else "l" if x1 - x2 > abs(y2 - y1) else "d" if y2 > y1 else "u"
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + fade(d + 0.55, head(x2, y2, color, way))


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, color=CORAL, r=8, w=4):
    return path(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=4):
    return path(f"M{x - 8:g} {y:g} l6 6 l11 -13", color, w)


def bolt(x, y, s=1.0):
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})"><path d="M4 0 L-16 30 L-3 30 L-10 56 L18 20 L4 20 L14 0 Z" '
            f'fill="{CORAL}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def clerk(x, y, color=LW):
    """The kernel: a desk clerk, head at (x, y), body below."""
    return (circle(x, y, 11, color)
            + f'<path d="M{x - 20:g} {y + 41:g} v-10 a20 18 0 0 1 40 0 v10 z" fill="{color}"/>')


def paper(x, y, s=24, fill=LW, label=None):
    """A page of a file, with its number."""
    w, h = s * 0.82, s
    d = f'<path d="M{x:g} {y:g} h{w - 7:g} l7 7 v{h - 7:g} h{-w:g} z" fill="{fill}"/>'
    if label is None:
        d += path(f"M{x + 4:g} {y + h * 0.5:g} h{w - 8:g} M{x + 4:g} {y + h * 0.72:g} h{w - 8:g}", G, 1.5)
    else:
        d += bold(x + w / 2, y + h * 0.68, label, 12, G)
    return d


def shelf(x, y, w=70, h=88, label="disk"):
    s = rect(x, y, w, h, P, 6, MID)
    n = int((w - 16) // 13)
    for i in range(3):
        yy = y + 8 + i * 26
        s += "".join(rect(x + 8 + j * 13, yy, 10, 18, MUT, 2) for j in range(n))
        s += path(f"M{x + 5:g} {yy + 20:g} h{w - 10:g}", LW, 2)
    if label:
        s += bold(x + w / 2, y + h + 17, label, 13, MUT)
    return s


# ---------- the one system: the program, the clerk, the desk and the shelf ----------


# ---------- shared pictures: the memory bar, N1's box and the column chart ----------
def node_box(x, y, w=92, h=60, color=LW, label="N1", sub="a node"):
    return rect(x, y, w, h, P, 12, color) + bold(x + w / 2, y + 27, label, 18) + txt(x + w / 2, y + 46, sub, 13, MUT)


BX, BW, HOST_GB = 16, 328, _mem.HOST_GB


def gbx(v):
    return BX + v * BW / HOST_GB


def seg(a, b, y, fill, h=44):
    return rect(gbx(a), y, gbx(b) - gbx(a), h, fill, 3) if b - a > 0.01 else ""


def host_bar(programs, cache, free, y, words=True):
    """One state of the 16 GB toy machine: programs, cache, free."""
    s = seg(0, programs, y, LIME) + seg(programs, programs + cache, y, MUT) + seg(programs + cache, HOST_GB, y, MID)
    if words:
        s += bold(gbx(programs / 2), y + 27, f"{programs:g}", 15, G)
        if cache > 1.5:
            s += bold(gbx(programs + cache / 2), y + 27, f"{cache:g}", 15, G)
    return s


def bar_frame(y, h=44):
    return rect(BX - 2, y - 2, BW + 4, h + 4, P, 6, LW, 2)


def legend(y):
    items = [(LIME, "programs", 62), (MUT, "cache", 170), (MID, "free", 262)]
    return "".join(rect(x, y - 11, 13, 13, c, 3, LW, 1) + txt(x + 18, y, n, 13, LW, "start") for c, n, x in items)


# Columns over the sync: live data inside the heap, then the memory outside it.
CX0, CY0, GB_PX = 46, 232, 21.0


def cy(v):
    return CY0 - v * GB_PX


def axis(top=9):
    s = path(f"M{CX0 - 6} {cy(top):g} V{CY0} H348", MUT, 1.5)
    for v in (0, 4, 8):
        s += txt(CX0 - 12, cy(v) + 4, f"{v}", 12, MUT, "end")
    return s + txt(CX0 - 26, cy(top) - 6, "GB", 12, MUT, "start")


def toy(x=344, y=16, anchor="end"):
    return txt(x, y, "toy model", 12, MUT, anchor)


def wall(label=True):
    s = path(f"M{CX0 - 6} {cy(LIMIT):g} H348", CORAL, 3)
    if label:
        s += bold(346, cy(LIMIT) - 7, f"limit {LIMIT:g} GB", 13, CORAL, "end")
    return s


def column(x, row, w=28):
    _, live, heap, total, _, killed = row
    over = total > LIMIT + 1e-9
    s = rect(x, cy(heap), w, heap * GB_PX, MID, 3, CORAL if over else LW, 1.5)
    s += rect(x, cy(total), w, (total - heap) * GB_PX, CORAL if over else MUT, 2)
    s += rect(x, cy(live), w, live * GB_PX, LIME, 3)
    s += bold(x + w / 2, CY0 + 17, f"{live:g}", 13, LIME)
    return s


def col_legend(y):
    items = [(LIME, "live data", 40), (MID, "heap headroom", 138), (MUT, "outside heap", 258)]
    return "".join(rect(x, y - 11, 12, 12, c, 3, LW, 1) + txt(x + 17, y, n, 12, LW, "start") for c, n, x in items)


figs = {}

# 1 Cover: a node vanishes under a full memory bar.
figs["Cover"] = "\n".join([
    txt(16, 46, "memory", 15, MUT, "start"),
    rect(14, 58, 306, 48, P, 6, LW, 2),
    g("grow", 0.2, rect(16, 60, 302, 44, LIME, 4)),
    fade(1.0, path("M326 44 V122", CORAL, 6) + bold(326, 142, "limit", 14, CORAL)),
    g("shake", 1.5, rect(108, 160, 144, 84, P, 14, CORAL, 3) + bold(180, 196, "N1", 24, MUT) + txt(180, 222, "a node, gone", 14, MUT)),
    pop(1.9, cross(252, 160, CORAL, 14, 7)),
    caption("killed, with no error", 2.2, CORAL, y=282, fs=18),
])

# 2 The puzzle: a log that just stops, on a machine with memory to spare.
t_sync, t_gone, t_stop, t_noerr, t_free, t_what = (T(2, "from scratch", 1.0), T(2, "process is gone", 4.0), T(2, "simply stops", 5.5),
                                                   T(2, "No error", 7.0), T(2, "plenty of free", 9.0), T(2, "What happened", 11.0))
log = [rect(12, 14, 336, 150, P, 10, MID)] + [circle(28 + 16 * i, 30, 5, c) for i, c in enumerate((CORAL, MUT, LIME))]
log.append(txt(180, 35, "N1 log", 13, MUT))
for i in range(4):
    log.append(fade(t_sync + 0.5 * i, txt(28, 62 + 22 * i, "sync: block imported", 14, LW, "start", True)))
log.append(fade(t_sync + 2.0, txt(28, 150, "sync: impor", 14, LW, "start", True)))
log.append(fade(t_stop, rect(124, 138, 9, 15, CORAL, 1)))
figs["LogStops"] = "\n".join(log + [
    up(t_gone, rect(236, 76, 98, 46, G, 10, CORAL) + bold(285, 96, "N1", 16, CORAL) + txt(285, 113, "gone", 13, CORAL)),
    fade(t_noerr, txt(344, 150, "errors: none", 13, CORAL, "end", True)),
    fade(t_free, bold(16, 196, "the machine's memory", 14, LW, "start")),
    fade(t_free, rect(14, 206, 332, 34, P, 6, LW, 2) + rect(16, 208, 72, 30, LIME, 4) + txt(52, 228, "used", 13, G)
         + rect(90, 208, 254, 30, MID, 4) + bold(217, 229, "plenty free", 14, LW)),
    pop(t_what, bold(180, 280, "so who stopped N1?", 17, LIME)),
])

# 4 The cheap memory goes first.
t_desk, t_copies, t_more, t_clears, t_cheap, t_all, t_real = (
    T(4, "desk", 0.5), T(4, "copies of file pages", 3.0), T(4, "ask for more", 6.0), T(4, "clears copies", 8.0),
    T(4, "dropping them is cheap", 11.5), T(4, "clears all it can", 14.0), T(4, "Real kernels", 15.5))
y = 86
states = [STATES[4.0], STATES[8.0], STATES[15.5]]
assert states[1][:3] == (8.0, 8.0, 0.0) and states[2][1] == 0.5
bars = [during(0, t_more + 0.6, host_bar(*states[0][:3], y)), during(t_more + 0.9, t_all, host_bar(*states[1][:3], y)),
        fade(t_all + 0.3, host_bar(*states[2][:3], y))]
figs["CheapFirst"] = "\n".join([
    bold(16, 34, f"memory, {HOST_GB:g} GB toy machine", 15, LW, "start"),
    txt(16, 56, "like a desk", 13, MUT, "start"),
    bar_frame(y), bars[0], bars[1], bars[2],
    legend(154),
    fade(t_copies, during(0, t_all, txt(gbx(9.6), y - 10, "file page copies", 13, MUT))),
    up(t_more, bold(16, 184, "a program asks for more", 14, LIME, "start")),
    "".join(move(t_clears + 0.35 * i, 0, -92, g("gone", t_clears + 0.9 + 0.35 * i, paper(188 + 46 * i, 186, 34, MUT)))
            for i in range(3)),
    fade(t_clears, txt(250, 240, "clean copies, dropped", 13, MUT)),
    fade(t_cheap, txt(180, 262, "the disk still has them", 14, LW)),
    caption("cheapest first, in our toy", t_all, y=286),
    fade(t_real, txt(344, 56, "real kernels weigh both", 12, MUT, "end")),
])

# 5 Swap: pages move to disk, and coming back is slow.
t_heap, t_write, t_touch, t_waits, t_tenth, t_half, t_thrash = (
    T(5, "heap has no file", 0.5), T(5, "write such pages", 3.5), T(5, "Touch one again", 6.5), T(5, "waits for the disk", 8.0),
    T(5, "tenth of a second", 10.5), T(5, "half a second", 12.0), T(5, "thrashing", 15.0))
ms_px = 0.33
figs["SwapOut"] = "\n".join([
    bold(16, 24, "memory: full", 15, LW, "start"),
    bar_frame(34, 38), seg(0, STATES[15.5][0], 34, LIME, 38), seg(STATES[15.5][0], HOST_GB, 34, MUT, 38),
    fade(t_heap, bold(gbx(6), 59, "heap: no file behind it", 14, G)),
    fade(t_write, rect(16, 112, 200, 44, P, 8, MID) + txt(116, 172, "swap space on disk", 13, MUT)),
    "".join(move(t_write + 0.35 * i, 60 + 26 * i, -76, rect(28 + 46 * i, 118, 38, 32, LIME, 4) + txt(47 + 46 * i, 139, "page", 12, G))
            for i in range(4)),
    fade(t_touch, path("M290 82 L290 134 L232 134", CORAL, 3) + head(224, 134, CORAL, "l")),
    fade(t_waits, bold(300, 118, "wait", 16, CORAL, "start")),
    fade(t_tenth, txt(16, 204, "block, no swap", 13, LW, "start")),
    fade(t_tenth, g("grow", t_tenth, rect(132, 190, MS_FAST * ms_px, 20, LIME, 4))),
    fade(t_tenth + 0.5, bold(132 + MS_FAST * ms_px + 8, 205, f"{MS_FAST:.0f} ms", 14, LIME, "start")),
    fade(t_half, txt(16, 238, "block, swapped", 13, LW, "start")),
    fade(t_half, g("grow", t_half, rect(132, 224, MS_SWAP * ms_px, 20, CORAL, 4))),
    fade(t_half + 0.8, bold(132 + MS_SWAP * ms_px - 8, 239, f"{MS_SWAP:.0f} ms", 14, INK, "end")),
    fade(t_half + 0.8, txt(344, 262, "toy model, rough", 12, MUT, "end")),
    caption("mostly paging, little progress: thrashing", t_thrash, CORAL, y=288),
])

# 6 The out of memory killer picks by size.
t_cant, t_full, t_calls, t_picks, t_how, t_big, t_n1 = (
    T(6, "cannot free enough", 0.5), T(6, "swap is full", 2.5), T(6, "calls the out", 4.5), T(6, "picks one process", 6.5),
    T(6, "mostly by how much", 8.0), T(6, "biggest one", 11.0), T(6, "that is N1", 13.0))
procs = [("N1", N1_GB * 20), ("log shipper", SHIP_GB * 20), ("other", OTHER_GB * 20)]
rowsvg = []
for i, (n, w) in enumerate(procs):
    yy = 112 + 46 * i
    rowsvg.append(txt(92, yy + 20, n, 14, LW, "end", weight=600) + rect(102, yy, w, 30, MUT, 5))
figs["PickOne"] = "\n".join([
    fade(t_cant, rect(16, 14, 158, 34, P, 8, CORAL) + bold(95, 36, "reclaim: not enough", 13, CORAL)),
    fade(t_full, rect(186, 14, 158, 34, P, 8, CORAL) + bold(265, 36, "swap: full", 13, CORAL)),
    pop(t_calls, clerk(34, 66, CORAL)),
    fade(t_calls, bold(70, 76, "out of memory killer", 15, CORAL, "start")),
    "".join(rowsvg),
    fade(t_how, txt(322, 103, "score: memory used", 13, LIME, "end")),
    fade(t_picks, "".join(rect(102, 112 + 46 * i, w, 30, "none", 5, LIME, 2) for i, (_, w) in enumerate(procs))),
    fade(t_big, rect(102, 112, procs[0][1], 30, CORAL, 5)),
    pop(t_big + 0.4, bold(212, 133, "biggest", 14, INK)),
    pop(t_n1, cross(337, 127, CORAL, 9, 5)),
    caption("usually the biggest goes", t_n1, y=278, fs=16),
])

# 7 A kill signal gives no chance to say goodbye.
t_sends, t_catch, t_flush, t_save, t_print, t_klog, t_stops = (
    T(7, "kill signal", 1.0), T(7, "no program can catch", 2.5), T(7, "cannot flush", 4.5), T(7, "cannot save", 6.0),
    T(7, "cannot print", 7.0), T(7, "kernel's own log", 9.0), T(7, "log just stops", 11.0))
items = [(t_flush, "flush to disk"), (t_save, "save state"), (t_print, "print an error")]
figs["NoGoodbye"] = "\n".join([
    clerk(40, 30), txt(40, 90, "kernel", 13, MUT),
    node_box(250, 24, 94, 62),
    arrow(72, 52, 240, 52, t_sends, CORAL, 4),
    fade(t_sends + 0.3, bold(156, 40, "SIGKILL", 16, CORAL, code=True)),
    fade(t_catch, txt(156, 72, "cannot be caught", 13, CORAL)),
    "".join(fade(t, rect(250, 98 + 30 * i, 94, 24, P, 6, MID) + txt(297, 115 + 30 * i, n, 12, MUT))
            + pop(t + 0.3, cross(236, 110 + 30 * i, CORAL, 7, 3.5)) for i, (t, n) in enumerate(items)),
    fade(t_klog, rect(12, 196, 336, 34, P, 8, MID) + txt(24, 218, "kernel: Killed process (n1)", 13, LIME, "start", True)),
    fade(t_stops, rect(12, 240, 336, 34, P, 8, MID) + txt(24, 262, "N1: sync: impor", 13, LW, "start", True) + rect(146, 250, 8, 15, CORAL, 1)),
])

# 8 A control group limit: a smaller machine inside the big one.
t_group, t_later, t_eight, t_sixty, t_cache, t_fail, t_inside, t_spare = (
    T(8, "control group", 1.0), T(8, "later part", 5.0), T(8, "eight gigabytes", 7.5), T(8, "sixty four", 9.0),
    T(8, "cached file pages", 11.0), T(8, "reclaim inside", 13.5), T(8, "strikes inside", 15.5), T(8, "room to spare", 16.5))
ix, iy, iw, ih = 30, 92, 150, 150
figs["SmallBox"] = "\n".join([
    toy(344, 18),
    fade(t_sixty, rect(12, 30, 336, 236, "none", 14, LW, 2) + bold(26, 56, f"the machine: {_mem.NODE_HOST_GB:g} GB", 15, LW, "start")),
    fade(t_group, rect(ix, iy, iw, ih, P, 8, CORAL, 3)),
    fade(t_eight, bold(ix + iw / 2, iy - 10, "N1's group: 8 GB", 14, CORAL)),
    fade(t_group + 0.3, rect(ix + 8, iy + 66, iw - 16, ih - 74, LIME, 5) + bold(ix + iw / 2, iy + 115, "N1's memory", 14, G)),
    fade(t_cache, during(0, t_fail + 0.6, rect(ix + 8, iy + 24, iw - 16, 38, MUT, 5) + bold(ix + iw / 2, iy + 48, "its file cache", 14, G))),
    fade(t_fail + 0.8, rect(ix + 8, iy + 8, iw - 16, 54, LIME, 5) + bold(ix + iw / 2, iy + 40, "more memory", 14, G)),
    pop(t_inside, cross(ix + iw, iy, CORAL, 13, 7)),
    fade(t_inside, bold(ix + iw / 2, iy + ih + 20, "killed in here", 15, CORAL)),
    fade(t_spare, rect(196, 92, 140, 150, MID, 8) + bold(266, 160, "free", 20, LIME) + txt(266, 184, "room to spare", 14, LW)),
    caption("the limit kills, not the machine", t_spare + 0.6, y=288),
])

# 9 Measured: a 200 MB limit.
t_give, t_read, t_grew, t_took, t_shrank, t_one, t_twenty, t_exit, t_avail = (
    T(9, "two hundred megabyte", 1.0), T(9, "wrote a file", 4.0), T(9, "cache grew", 5.0), T(9, "private memory", 8.0),
    T(9, "cache shrank", 11.0), T(9, "one megabyte", 13.0), T(9, "twentieth piece", 14.5), T(9, "Exit code", 17.0),
    T(9, "machine had", 19.0))
PX = 328 / M_LIMIT


def mbar(anon, cache, note):
    w_a, w_c = anon * PX, cache * PX
    s = rect(16, 70, w_a, 54, LIME, 3) if anon else ""
    s += rect(16 + w_a, 70, max(w_c, 2), 54, MUT, 3)
    s += txt(16, 158, f"private: {anon} MB", 15, LIME, "start", weight=600)
    s += txt(344, 158, f"cache: {cache} MB", 15, MUT, "end", weight=600)
    return s + (txt(180, 188, note, 14, LW) if note else "")


by_mb = {mb: (a, c) for mb, a, c in M_STEPS}
t_ten = T(9, "ten megabytes at a time", 9.5)
picked = [(t_grew, *M_AFTER, "the file is in the cache"),
          (t_took + 0.3, *by_mb[40], "taking 10 MB at a time"),
          (t_ten + 0.3, *by_mb[90], "the cache makes room"),
          (t_shrank - 0.6, *by_mb[140], "the cache makes room"),
          (t_one, *by_mb[M_STEPS[-1][0]], f"{len(M_STEPS)} pieces taken")]
assert all(b[0] - a[0] >= 1.0 for a, b in zip(picked, picked[1:]))     # states never crowd each other
seq = []
for i, (t, a, c, note) in enumerate(picked):
    body = mbar(a, c, note)
    t_in = t + 0.3 if i else t
    seq.append(during(t_in, picked[i + 1][0], body) if i + 1 < len(picked) else fade(t_in, body))
figs["MeasuredKill"] = "\n".join([
    bold(16, 30, f"a test program, limit {M_LIMIT} MB, no swap", 14, LW, "start"),
    txt(16, 50, "measured on one machine", 13, MUT, "start"),
    rect(14, 68, 332, 58, P, 6, CORAL, 3),
    *seq,
    pop(t_twenty + 0.8, cross(322, 97, CORAL, 18, 8)),
    fade(t_twenty + 0.8, bold(180, 214, f"{len(M_STEPS) + 1}th piece: killed", 16, CORAL)),
    fade(t_exit, rect(92, 224, 176, 30, P, 8, CORAL) + bold(180, 244, f"exit status {M_EXIT}", 15, CORAL, code=True)),
    fade(t_avail, txt(180, 280, f"machine still had {M_AVAIL:,} MB available", 13, LIME)),
])

# 10 The garbage collector's default lets the heap reach twice the live data.
t_go, t_default, t_fills, t_grows, t_four, t_eightg, t_over, t_dies, t_nolimit = (
    T(10, "written in Go", 0.5), T(10, "By default the heap", 3.5), T(10, "fills N1's caches", 8.0), T(10, "live data grows", 10.0),
    T(10, "four gigabytes", 11.5), T(10, "wants eight", 13.0), T(10, "over the limit", 16.0), T(10, "N1 dies", 17.0),
    T(10, "sets no memory limit", 20.0))
cols = [NONE4[i] for i in (0, 2, 4, 6)]
times = [t_default, t_fills, t_grows + 0.3, t_four]
colsvg = []
for i, (row, t) in enumerate(zip(cols, times)):
    x = 70 + 66 * i
    colsvg.append(fade(t, g("up", t, column(x, row, 34))))
figs["HeapDoubles"] = "\n".join([
    toy(346, 24),
    axis(), wall(False), bold(CX0 + 4, cy(LIMIT) - 8, f"limit {LIMIT:g} GB", 13, CORAL, "start"),
    fade(t_go, txt(52, 24, "N1, written in Go", 14, LW, "start", weight=600)),
    *colsvg,
    fade(t_eightg, bold(313, cy(cols[-1][3]) + 5, f"{cols[-1][3]:g}", 15, CORAL, "start")),
    pop(t_dies, cross(70 + 66 * 3 + 17, cy(5.5), CORAL, 14, 7)),
    col_legend(272),
    fade(t_nolimit, txt(180, 292, "Go's default memory limit: none", 13, CORAL, weight=600)),
])

# 11 The restart loop.
t_sees, t_back, t_resume, t_fill, t_same, t_wall, t_report, t_137 = (
    T(11, "sees the container die", 0.5), T(11, "comes back", 3.5), T(11, "resumes the sync", 6.0), T(11, "caches fill again", 7.5),
    T(11, "Same wall", 10.5), T(11, "same kill", 11.3), T(11, "pod reports", 13.0), T(11, "exit code", 15.5))
death = NONE4[-1]
climbs = [(t_sees - 0.2 if t_sees > 0.3 else 0.1), t_resume, t_same]
saw = []
for i, t in enumerate(climbs):
    x0 = CX0 + 4 + 100 * i
    pts = " ".join(f"L{x0 + 13 * k} {cy(row[3]):g}" for k, row in enumerate(NONE4))
    saw.append(drawn(f"M{x0} {cy(0):g} {pts}", t, LIME, 3.5))
    saw.append(pop(t + 0.7, cross(x0 + 13 * 6, cy(death[3]), CORAL, 9, 5)))
    if i:
        saw.append(fade(t - 0.4, path(f"M{x0 - 22} {cy(death[3]):g} V{cy(0):g}", MUT, 1.5, True)))
figs["CrashLoop"] = "\n".join([
    toy(346, 24),
    axis(), wall(False), bold(CX0 + 4, cy(LIMIT) - 8, f"limit {LIMIT:g} GB", 13, CORAL, "start"),
    fade(0.1, txt(52, 24, "N1's memory over time", 14, LW, "start", weight=600)),
    *saw,
    fade(t_back, txt(CX0 + 104, CY0 + 17, "restart", 13, MUT)),
    fade(t_fill, txt(CX0 + 204, CY0 + 17, "restart", 13, MUT)),
    fade(t_report, rect(56, 258, 248, 32, P, 8, CORAL) + bold(180, 279, "OOMKilled, exit 137", 15, CORAL, code=True)),
])

# 12 A soft limit under the wall.
t_give2, t_go2, t_pick, t_spare2, t_near, t_often, t_under = (
    T(12, "soft memory limit", 1.0), T(12, "covers this dial", 5.0), T(12, "seven point two", 7.5), T(12, "ten percent spare", 9.0),
    T(12, "collector runs more often", 12.0), T(12, "more than twice", 14.0), T(12, "stays under", 16.0))
cols = [SOFT4[i] for i in (0, 2, 4, 6, 8)]
colsvg = []
for i, row in enumerate(cols):
    colsvg.append(fade([0.2, 0.55, t_go2, t_pick, t_spare2][i], column(50 + 50 * i, row, 32)))
softline = path(f"M{CX0 - 6} {cy(SOFT):g} H348", LIME, 2.5, True)
ticks = []
# one mark per collection, for the same amount of new memory: more marks where the headroom is smaller
for i, row in enumerate(cols):
    n = max(1, round(row[1] / (row[2] - row[1])))
    ticks.append(fade(t_near + 0.25 * i, "".join(rect(50 + 50 * i + 16 - 4 * n + 8 * k, 254, 5, 12, CORAL if n > 1 else MUT, 1)
                                                 for k in range(n))))
figs["SoftWall"] = "\n".join([
    toy(346, 42),
    axis(), wall(False), bold(346, cy(LIMIT) - 7, "hard 8 GB", 13, CORAL, "end"),
    *colsvg,
    fade(t_give2, softline),
    fade(t_pick, bold(52, cy(SOFT) + 17, f"soft {SOFT:g} GB", 13, LIME, "start")),
    fade(t_spare2, txt(346, cy(SOFT) + 17, "10% spare", 13, LIME, "end")),
    *ticks,
    fade(t_near, txt(180, 284, "collections for the same new memory", 12, MUT)),
    fade(t_often, bold(346, 24, f"{OFTEN:.1f}x as often at 5 GB", 13, CORAL, "end")),
    fade(t_under, bold(52, 24, "N1 survives", 14, LIME, "start")),
])

# 13 A smaller cache: even a doubled heap fits.
t_other, t_hold, t_smaller, t_stops3, t_fits, t_price, t_geth, t_third = (
    T(13, "other fix", 0.5), T(13, "hold less data", 2.0), T(13, "smaller cache", 4.0), T(13, "three and a half", 6.0),
    T(13, "doubled heap fits", 8.0), T(13, "more reads", 10.0), T(13, "Geth", 13.0), T(13, "one third", 14.0))
big_live = _mem.live_at(16, 4.0)
small_live = NONE25[-1][1]
assert (big_live, small_live) == (5.0, 3.5)


def pair(x, live, cache):
    heap = 2 * live
    total = heap + OUTSIDE
    over = total > LIMIT
    s = rect(x, cy(heap), 56, heap * GB_PX, MID, 4, CORAL if over else LW, 2)
    s += rect(x, cy(total), 56, OUTSIDE * GB_PX, CORAL if over else MUT, 2)
    s += rect(x, cy(live), 56, live * GB_PX, LIME, 4)
    s += bold(x + 28, cy(live / 2) + 5, f"{live:g}", 16, G)
    s += bold(x + 28, cy((live + heap) / 2) + 5, f"{heap:g}", 16, LW)
    return s + txt(x + 28, CY0 + 18, f"cache {cache:g} GB", 13, LW, weight=600)


figs["SmallerCache"] = "\n".join([
    toy(346, 24),
    axis(), wall(),
    fade(0.3, pair(78, big_live, 4.0)),
    pop(0.9, cross(62, 30, CORAL, 7, 4)),
    fade(t_smaller, g("up", t_smaller, pair(196, small_live, 2.5))),
    pop(t_fits, tick(224, cy(9.0), LIME, 5)),
    fade(t_price, txt(308, cy(5.2), "more", 13, CORAL) + txt(308, cy(5.2) + 17, "disk", 13, CORAL) + txt(308, cy(5.2) + 34, "reads", 13, CORAL)),
    fade(t_geth, rect(24, 258, 312, 32, P, 9, LIME) + bold(180, 279, "Geth: cache at most limit ÷ 3", 14, LIME)),
])

# 14 The trap: live data itself too close to the limit.
t_now, t_heads, t_harder, t_little, t_half2, t_lets, t_slow, t_killed, t_room = (
    T(14, "six gigabytes", 1.0), T(14, "heads for seven", 4.5), T(14, "harder and harder", 6.5), T(14, "frees little", 8.5),
    T(14, "about half", 10.0), T(14, "lets memory pass", 12.0), T(14, "slows down", 14.0), T(14, "killed anyway", 15.5),
    T(14, "real room", 17.0))
cols = [SOFT6[i] for i in (7, 8, 9, 10, 11)]
assert [c[1] for c in cols] == [4.5, 5.0, 5.5, 6.0, 6.5] and cols[-1][5] and cols[-2][4] == 0.5
times = [0.3, t_heads, t_harder, t_half2, t_lets]
colsvg = [fade(t, column(50 + 50 * i, r, 32)) for i, (r, t) in enumerate(zip(cols, times))]
meter = []
for i, (r, t) in enumerate(zip(cols, times)):
    share = r[4]
    body = bold(344, 282, f"{share * 100:.0f}%", 15, CORAL if share >= 0.3 else LW, "end")
    body += rect(170, 271, 120 * share / 0.5, 13, CORAL if share >= 0.3 else MUT, 3)
    t_in = t + 0.3 if i else t
    meter.append(during(t_in, times[i + 1], body) if i + 1 < len(cols) else fade(t_in, body))
figs["TrapLive"] = "\n".join([
    toy(346, 20),
    axis(), wall(False), bold(346, cy(LIMIT) - 30, "hard 8 GB", 13, CORAL, "end"),
    path(f"M{CX0 - 6} {cy(SOFT):g} H348", LIME, 2.5, True), bold(346, cy(SOFT) + 17, "soft 7.2", 13, LIME, "end"),
    fade(t_now, bold(52, 20, "cache 6 GB", 14, LW, "start")),
    *colsvg,
    txt(16, 282, "collector CPU, cap 50%", 13, LW, "start"),
    rect(170, 271, 120, 13, "none", 3, MID, 1.5),
    *meter,
    fade(t_half2, path("M291 265 V290", CORAL, 3)),
    pop(t_killed, cross(50 + 50 * 4 + 16, cy(4.5), CORAL, 14, 7)),
])

# 15 The one that grew is not the one that dies.
t_shared, t_leaks, t_size, t_far, t_dies2, t_adj, t_check2 = (
    T(15, "shared machine", 0.5), T(15, "log shipper leaks", 2.5), T(15, "mostly at size", 7.0), T(15, "far bigger", 9.0),
    T(15, "N1 dies", 10.0), T(15, "score adjustment", 12.0), T(15, "what was growing", 15.0))
GPX = 328 / 16.0


def part(a, size, fill, y=66):
    return rect(16 + a * GPX, y, size * GPX - 2, 52, fill, 4)


figs["WrongVictim"] = "\n".join([
    toy(344, 30),
    bold(16, 30, "a shared 16 GB machine", 15, LW, "start"),
    rect(14, 64, 332, 56, P, 6, LW, 2),
    part(0, N1_GB, LIME), bold(16 + N1_GB * GPX / 2, 98, f"N1  {N1_GB:g}", 16, G),
    part(N1_GB, OTHER_GB, MUT),
    part(N1_GB + OTHER_GB, 1.0, CORAL),
    fade(t_leaks, g("grow", t_leaks + 0.2, part(N1_GB + OTHER_GB, SHIP_GB, CORAL))),
    fade(t_leaks, bold(300, 144, "log shipper", 13, CORAL) + txt(300, 160, f"grows 1 to {SHIP_GB:g}", 13, CORAL)),
    fade(t_size, clerk(52, 172, CORAL) + txt(52, 230, "the killer", 13, CORAL)),
    fade(t_size + 0.3, txt(96, 192, f"N1's score: {N1_GB:g}", 14, LW, "start", True) + txt(96, 214, f"shipper's: {SHIP_GB:g}", 14, LW, "start", True)),
    pop(t_dies2, cross(16 + N1_GB * GPX - 24, 92, CORAL, 18, 8)),
    fade(t_adj, rect(14, 240, 332, 26, P, 8, MID) + txt(180, 258, "score adjustment can tilt the choice", 13, MUT)),
    fade(t_check2, path("M300 176 V212", LIME, 3) + head(300, 168, LIME, "u") + bold(300, 228, "it grew", 13, LIME)),
    fade(t_check2, txt(180, 289, "look at what grew, not only what died", 14, LIME, weight=600)),
])

# ---------- write ----------
assert all("{" not in v and "}" not in v for v in figs.values())
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written")
