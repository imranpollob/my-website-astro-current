"""Generate the os-page-cache short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-page-cache/figures.py src/components/shorts/figures/os-page-cache
Counts and sizes come from the sims' .out files (compared by check.py) and the saved measurement
in measured/read.txt. Animation timings come from the narration's word timings in
public/shorts/os-page-cache/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "os-page-cache"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims and the measurement ----------
def text(*p):
    return open(os.path.join(HERE, *p)).read()


def nums(src, label):
    return [float(x) for x in re.search(r"^" + re.escape(label) + r" ([\d. ]+)$", src, re.M).group(1).split()]


def one(src, label):
    return int(nums(src, label)[0])


TWICE, MEM, BOOT, WB, MEAS = (text("sims", "twice.out"), text("sims", "memory.out"), text("sims", "restart.out"),
                              text("sims", "writeback.out"), text("measured", "read.txt"))
N_PAGES = one(TWICE, "pages")
FIRST_N, SECOND_N, OTHER_N = one(TWICE, "disk_reads_first"), one(TWICE, "disk_reads_second"), one(TWICE, "disk_reads_another_program")
assert (N_PAGES, FIRST_N, SECOND_N, OTHER_N) == (2000, 2000, 0, 0)

FIRST_MS, SECOND_MS = nums(MEAS, "first_read_ms")[0], nums(MEAS, "second_read_ms")[0]
assert f"reads {N_PAGES} " in MEAS
rounds = list(zip(nums(MEAS, "first_ms_each_round"), nums(MEAS, "second_ms_each_round")))
assert 200 < FIRST_MS < 300 and 3.5 < SECOND_MS < 4.5 and all(a / b > 60 for a, b in rounds)  # the narration's words
RATIO = round(FIRST_MS / SECOND_MS)
AT_LEAST = int(min(a / b for a, b in rounds) // 10 * 10)      # every round was at least this much faster

TOTAL = nums(MEM, "total_gb")[0]
STATES = [tuple(float(v) for v in m) for m in re.findall(r"state programs ([\d.]+) cache ([\d.]+) free ([\d.]+)", MEM)]
PCT, AVAIL, ASK = one(MEM, "not_free_percent"), nums(MEM, "available_gb")[0], nums(MEM, "ask_gb")[0]
AFTER = tuple(float(v) for v in re.search(r"after programs ([\d.]+) cache ([\d.]+) free ([\d.]+)", MEM).groups())
PROG, CACHE, FREE = STATES[-1]
assert (TOTAL, PROG, PCT, AVAIL, ASK) == (16.0, 4.0, 95, 12.0, 3.0) and AFTER == (7.0, 8.2, 0.8)

PER_BLOCK = one(BOOT, "reads_per_block")
RE_S, BOOT_S = [int(v) for v in nums(BOOT, "series_restart")], [int(v) for v in nums(BOOT, "series_reboot")]
assert (PER_BLOCK, RE_S[0], BOOT_S[0], BOOT_S[4], BOOT_S[19]) == (200, 16, 184, 100, 29)

OLD, NEW = (int(v) for v in re.search(r"old (\d+) new (\d+)", WB).groups())
CUT, CRASH, SYNCED = (int(re.search(k + r" disk (\d+)", WB).group(1))
                      for k in ("power_cut_before_writeback", "program_crash_then_writeback", "fsync_then_power_cut"))
assert (OLD, NEW, CUT, CRASH, SYNCED) == (10, 15, 10, 15, 15)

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
def program(label="N1", sub="a node", color=LW, x=12, y=36, w=92, h=62):
    return rect(x, y, w, h, P, 12, color) + bold(x + w / 2, y + 27, label, 18) + txt(x + w / 2, y + 47, sub, 13, MUT)


DESK_X, DESK_Y, DESK_W = 70, 196, 188       # the desk's top
SLOT = [DESK_X + 14 + i * 34 for i in range(5)]


def desk(label="the desk: page cache"):
    return (rect(DESK_X, DESK_Y, DESK_W, 10, LW, 3)
            + path(f"M{DESK_X + 14} {DESK_Y + 10} v34 M{DESK_X + DESK_W - 14} {DESK_Y + 10} v34", LW, 4)
            + txt(DESK_X + DESK_W / 2, DESK_Y + 30, label, 13, MUT))


def slot_guides():
    return "".join(rect(x, DESK_Y - 34, 24, 30, "none", 4, MID, 1.5, True) for x in SLOT)


def on_desk(i, label, fill=LW):
    return paper(SLOT[i] + 2, DESK_Y - 31, 29, fill, label)


def scene():
    return program() + clerk(180, 46) + txt(180, 104, "kernel", 13, MUT) + desk() + shelf(276, 128) + slot_guides()


figs = {}

# 1 Cover: the same page read twice, the long way and the short way.
figs["Cover"] = "\n".join([
    program(),
    clerk(180, 46), txt(180, 104, "kernel", 13, MUT),
    desk(), shelf(276, 128), slot_guides(),
    on_desk(2, 7, LIME),
    arrow(108, 58, 150, 58, 0.2, LW),
    arrow(208, 70, 308, 122, 0.5, CORAL), fade(0.9, bold(300, 62, "1st read", 15, CORAL) + txt(300, 80, "the shelf", 13, CORAL)),
    pop(1.0, paper(246, 122, 26, CORAL, 7)),
    arrow(164, 108, 164, 156, 1.3, LIME), fade(1.7, bold(80, 134, "2nd read", 15, LIME) + txt(80, 152, "the desk", 13, LIME)),
    caption("the second time, it is already here", 2.0, y=278),
])

# 2 The puzzle: two measured reads of the same pages.
t_first, t_quarter, t_again, t_four, t_same = (T(2, "reads two thousand", 1.0), T(2, "quarter", 4.0), T(2, "same pages again", 6.0),
                                              T(2, "four thousandths", 7.5), T(2, "Same program", 9.5))
W = 236
w2 = max(5, W * SECOND_MS / FIRST_MS)
figs["TwoReads"] = "\n".join([
    txt(16, 24, f"N1 reads {N_PAGES:,} pages of a file", 14, LW, "start", weight=600),
    txt(344, 44, "one machine, measured", 13, MUT, "end"),
    fade(t_first, bold(16, 78, "first read", 15, LW, "start")),
    rect(16, 88, W, 30, P, 6, MID),
    fade(t_first, g("grow", t_first, rect(16, 88, W, 30, CORAL, 6))),
    pop(t_quarter, bold(306, 109, f"{FIRST_MS:.0f} ms", 17, CORAL)),
    fade(t_again, bold(16, 156, "same pages, again", 15, LW, "start")),
    rect(16, 166, W, 30, P, 6, MID),
    fade(t_again + 0.3, rect(16, 166, w2, 30, LIME, 2)),
    pop(t_four, bold(306, 187, f"{SECOND_MS:.0f} ms", 17, LIME)),
    "".join(pop(t_same + 0.55 * i, rect(16 + 112 * i, 220, 104, 34, P, 9, LW) + txt(68 + 112 * i, 242, f"same {s}", 13, LW, weight=600))
            for i, s in enumerate(("program", "file", "disk"))),
    caption("so what changed?", t_same + 1.8, y=284, fs=16),
])

# 4 The first read: fetched from the shelf, a copy left on the desk.
t_ask, t_pages, t_walk, t_copy, t_name = (T(4, "asks for one page", 3.0), T(4, "handled in pages", 6.0), T(4, "walks to the shelf", 9.0),
                                          T(4, "leaves a copy", 11.0), T(4, "page cache", 13.5))
figs["KeepCopy"] = "\n".join([
    scene(),
    arrow(108, 56, 150, 56, t_ask, LW),
    during(t_ask, t_copy + 0.9, bold(56, 122, "page 7?", 15, LW)),
    fade(t_pages, txt(311, 250, "in pages", 13, LIME)),
    arrow(208, 68, 298, 124, t_walk, CORAL),
    move(t_copy, SLOT[2] + 2 - 278, -52, on_desk(2, 7, LIME)),
    move(t_copy + 1.0, SLOT[2] - 40, 60, paper(62, 108, 29, LIME, 7)),
    fade(t_name, rect(DESK_X - 6, DESK_Y - 42, DESK_W + 12, 78, "none", 10, LIME, 3)),
    caption("copies of file pages: the page cache", t_name + 0.3, y=282),
])

# 5 The second read: the desk answers. Another program gets the same copy.
t_again, t_check, t_hand, t_never, t_backup, t_gets = (T(5, "asks for that page", 0.4), T(5, "checks the desk", 3.0), T(5, "hands it over", 5.0),
                                                       T(5, "never touched", 6.5), T(5, "backup tool", 10.5), T(5, "gets the copies", 13.0))
figs["SkipShelf"] = "\n".join([
    scene(),
    on_desk(2, 7, LIME),
    arrow(108, 50, 150, 50, t_again, LW),
    arrow(172, 108, 172, 156, t_check, LIME),
    move(t_hand, SLOT[2] - 40, 62, paper(116, 66, 29, LIME, 7)),
    fade(t_never, cross(311, 172, CORAL, 18, 6) + txt(311, 116, "not touched", 13, CORAL, weight=600)),
    up(t_backup, rect(12, 112, 92, 52, P, 12, LW) + bold(58, 134, "backup", 14) + txt(58, 153, "a second tool", 12, MUT)),
    move(t_gets, SLOT[2] - 40, -4, paper(38, 168, 29, LIME, 7)),
    fade(t_never + 0.5, txt(180, 266, f"toy model, disk reads: first {FIRST_N:,}, then {SECOND_N}", 13, LW)),
    caption("the cache is the kernel's, for everyone", t_gets + 0.6, y=288),
])

# ---------- the memory bar, the same on every card that uses it ----------
BX, BW = 16, 328


def gbx(v):
    return BX + v * BW / TOTAL


def seg(a, b, y, fill, h=40, rx=0):
    return rect(gbx(a), y, gbx(b) - gbx(a), h, fill, rx)


def bar_frame(y, h=40):
    return rect(BX - 2, y - 2, BW + 4, h + 4, P, 8, LW, 2)


def bar_labels(y, prog, cache, free, col=LW):
    return (bold(gbx(prog / 2), y + 25, f"{prog:.1f}", 15, G)
            + bold(gbx(prog + cache / 2), y + 25, f"{cache:.1f}", 15, G)
            + (bold(gbx(prog + cache + free / 2), y + 25, f"{free:.1f}", 13, col) if free > 1.5 else ""))


# 6 Idle memory becomes cache.
t_total, t_prog, t_waste, t_grow, t_more, t_shrink = (T(6, "sixteen gigabytes", 0.8), T(6, "use four", 4.0), T(6, "waste", 6.0),
                                                      T(6, "lets the cache grow", 8.0), T(6, "reads more", 10.0), T(6, "shrinks", 13.0))
BY = 70
times = [t_grow, t_grow + 0.9, t_more, t_more + 1.2, t_shrink]
assert len(times) == len(STATES)
grow = []
labels = ""
for i, ((p, c, f), t) in enumerate(zip(STATES, times)):
    grow.append(fade(t, seg(p, p + c, BY, LIME)))
    lab = txt(312, 150, f"free {f:.1f} GB", 14, LW, "end", weight=600) + txt(118, 150, f"cache {c:.1f} GB", 14, LIME, "start", weight=600)
    nxt = times[i + 1] if i + 1 < len(times) else None
    labels += during(t, nxt - 0.1, lab) if nxt else fade(t, lab)
files = "".join(rect(52 + 26 * i, 204, 20, 28, MID, 3, MUT, 1) for i in range(10))
lit = "".join(fade(times[0] + (times[-1] - times[0]) * i / 9, rect(52 + 26 * i, 204, 20, 28, LIME, 3)) for i in range(10))
figs["IdleMemory"] = "\n".join([
    txt(344, 58, "toy model", 12, MUT, "end"),
    fade(t_total, bold(180, 36, f"one machine: {TOTAL:.0f} GB of memory", 16, LW)),
    bar_frame(BY),
    "".join(grow),
    fade(t_prog, seg(0, PROG, BY, LW) + bold(gbx(PROG / 2), BY + 25, f"{PROG:.1f}", 15, G)),
    fade(t_prog, txt(16, 132, "N1 and others", 13, LW, "start")),
    out(t_grow, fade(t_waste, bold(gbx(10), BY + 25, "idle memory", 14, MUT))),
    labels,
    fade(t_more, txt(180, 192, "N1 reads more of its files", 13, MUT)),
    fade(t_more - 0.2, files), lit,
    caption("spare memory is put to work", t_shrink + 0.9, y=276),
])

# 7 The dashboard: a nearly full bar, split up.
t_dash, t_pct, t_leak, t_cache, t_avail, t_twelve = (T(7, "dashboard", 1.5), T(7, "ninety five percent", 3.0), T(7, "leak", 7.0),
                                                     T(7, "Most of it", 8.0), T(7, "available memory", 10.0), T(7, "twelve gigabytes", 14.5))
figs["FullBar"] = "\n".join([
    fade(t_dash, rect(12, 12, 336, 104, P, 12, LW) + txt(28, 34, "node dashboard", 13, MUT, "start")
         + txt(336, 34, "toy model", 12, MUT, "end") + txt(28, 66, "memory used", 14, LW, "start") + rect(28, 80, 304, 18, MID, 6)),
    fade(t_pct, g("grow", t_pct, rect(28, 80, 304 * PCT / 100, 18, CORAL, 6))),
    pop(t_pct + 0.3, bold(324, 68, f"{PCT}%", 26, CORAL, "end")),
    during(t_leak, t_cache + 0.9, bold(180, 144, "a leak?", 17, CORAL)),
    fade(t_cache, bar_frame(164) + seg(0, PROG, 164, LW) + seg(PROG, PROG + CACHE, 164, LIME)
         + bar_labels(164, PROG, CACHE, FREE)
         + txt(gbx(PROG / 2), 158, "programs", 13, LW) + txt(gbx(PROG + CACHE / 2), 158, "page cache", 13, LIME)
         + txt(344, 158, "free", 13, MUT, "end")),
    fade(t_avail, path(f"M{gbx(PROG):g} 214 v8 H{gbx(TOTAL):g} v-8", LIME, 3)
         + bold(gbx((PROG + TOTAL) / 2), 244, "available: an estimate", 14, LIME)),
    pop(t_twelve, bold(gbx((PROG + TOTAL) / 2), 272, f"about {AVAIL:.0f} GB", 18, LIME)),
])

# 8 The cache steps aside.
t_ask, t_take, t_clean, t_drop, t_changed, t_written, t_back = (T(8, "asks for three", 0.5), T(8, "takes them back", 3.5), T(8, "clean page", 5.5),
                                                                T(8, "dropped", 7.5), T(8, "changed page", 10.0), T(8, "written to disk", 11.0),
                                                                T(8, "comes back", 14.0))
AY = 60
ap, ac, af = AFTER
figs["StepsAside"] = "\n".join([
    txt(344, 30, "toy model", 12, MUT, "end"),
    fade(t_ask, bold(16, 30, f"a program asks for {ASK:.0f} GB", 15, LW, "start")),
    bar_frame(AY),
    seg(0, PROG, AY, LW), seg(PROG, PROG + CACHE, AY, LIME),
    out(t_take, bar_labels(AY, PROG, CACHE, FREE)),
    fade(t_take, g("grow", t_take, seg(PROG, ap, AY, LW))),
    fade(t_take + 0.6, seg(0, PROG, AY, LW) + bold(gbx(ap / 2), AY + 25, f"{ap:.1f}", 15, G)
         + bold(gbx(ap + ac / 2), AY + 25, f"{ac:.1f}", 15, G)),
    txt(16, 120, "programs", 13, LW, "start"), txt(gbx(11), 120, "cache", 13, LIME),
    fade(t_clean - 0.3, txt(16, 158, "cache pages", 13, MUT, "start")),
    fade(t_clean, "".join(paper(30 + 44 * i, 170, 34, LIME) for i in range(3))
         + txt(86, 224, "clean: match disk", 13, LIME)),
    fade(t_drop, rect(24, 164, 130, 46, G, 6) + "".join(rect(30 + 44 * i, 170, 28, 34, "none", 4, MID, 1.5, True) for i in range(3))
         + bold(86, 193, "dropped", 14, LIME)),
    shelf(272, 164, 70, 88, "disk"),
    fade(t_changed, paper(188, 170, 34, CORAL) + txt(202, 224, "changed", 13, CORAL, weight=600)),
    arrow(222, 188, 266, 188, t_written, CORAL),
    move(t_written + 0.5, -92, 0, paper(280, 176, 34, CORAL)),
    fade(t_written + 1.4, rect(188, 170, 28, 34, G, 4, MID, 1.5, True) + txt(202, 244, "then freed", 13, MUT)),
    caption("borrowed memory comes back", t_back, y=288),
])

# ---------- restart and reboot: one machine outline ----------
def machine():
    return rect(8, 8, 344, 254, "none", 14, MID, 2) + txt(22, 28, "one machine", 13, MUT, "start")


def kernel_box():
    return rect(20, 154, 232, 96, P, 12, LW) + txt(34, 174, "kernel: page cache", 13, MUT, "start")


def cache_pages(fill=LIME):
    return "".join(paper(34 + 30 * i, 186, 29, fill) for i in range(7))


def empty_pages():
    return "".join(rect(34 + 30 * i, 186, 24, 29, "none", 4, MID, 1.5, True) for i in range(7))


def own_memory(x=34, y=78):
    return "".join(rect(x + 30 * i, y, 24, 24, MUT, 4) for i in range(4))


def proc(y, label, color, chips=""):
    return rect(20, y, 232, 92, P, 12, color) + bold(34, y + 22, label, 15, LW, "start") + txt(238, y + 22, "its own memory", 12, MUT, "end") + chips


# 9 A restart keeps the cache.
t_up, t_end, t_new, t_gone, t_kernel, t_finds = (T(9, "upgrades", 0.6), T(9, "old process ends", 2.0), T(9, "new one starts", 3.5),
                                                 T(9, "own memory is gone", 6.5), T(9, "kernel never stopped", 10.0), T(9, "finds its database", 12.5))
figs["Restart"] = "\n".join([
    machine(),
    out(t_end + 0.4, proc(40, "N1, old", LW, own_memory())),
    fade(t_new, proc(40, "N1, new", LIME, "".join(rect(34 + 30 * i, 78, 24, 24, "none", 4, MID, 1.5, True) for i in range(4)))),
    fade(t_gone, txt(166, 95, "starts empty", 13, CORAL, "start", weight=600)),
    kernel_box(), cache_pages(),
    fade(t_kernel, clerk(306, 176, LIME) + txt(306, 236, "still running", 13, LIME, weight=600)),
    arrow(214, 182, 214, 136, t_finds, LIME, 3.5),
    fade(t_up, txt(306, 62, "upgrade", 14, LW, weight=600) + path("M296 90 a14 14 0 1 0 14 -16", LW, 3) + head(316, 74, LW)),
    caption("a restart does not empty the desk", t_finds + 0.5, y=286),
])

# 10 A reboot empties it.
t_reboot, t_wiped, t_back, t_walk, t_fill = (T(10, "reboots", 0.8), T(10, "wiped", 3.0), T(10, "comes back healthy", 5.0),
                                             T(10, "walk to the shelf", 7.5), T(10, "desk fills", 10.0))
figs["Reboot"] = "\n".join([
    machine(),
    out(t_wiped, proc(40, "N1", LW, own_memory())),
    fade(t_back, proc(40, "N1, back", LIME, "".join(rect(34 + 30 * i, 78, 24, 24, "none", 4, MID, 1.5, True) for i in range(4)))),
    kernel_box(), empty_pages(),
    out(t_wiped, cache_pages()),
    pop(t_reboot, bolt(302, 30, 1.2)),
    during(t_wiped + 0.2, t_fill, bold(136, 238, "empty", 14, CORAL)),
    shelf(272, 154, 70, 88, "disk"),
    drawn("M254 92 H306 V146", t_walk, CORAL, 3), fade(t_walk + 0.55, head(306, 152, CORAL, "d")),
    "".join(move(t_fill + 0.45 * i, 264 - 30 * i, 0, paper(34 + 30 * i, 186, 29, LIME)) for i in range(5)),
    caption("the desk has to fill again", t_fill + 1.4, y=286),
])

# 11 The walk: disk reads per block.
t_toy, t_two, t_restart, t_reboot, t_five, t_twenty = (T(11, "toy model", 0.5), T(11, "two hundred page reads", 3.0), T(11, "sixteen times", 6.5),
                                                       T(11, "one hundred and eighty four", 10.0), T(11, "block five", 12.5),
                                                       T(11, "block twenty", 15.0))
BASE, PX = 238, 0.86


def bx(i):
    return 30 + 15.8 * i


def rbar(i):
    h = BOOT_S[i] * PX
    return rect(bx(i), BASE - h, 7, h, CORAL, 2)


def sbar(i):
    h = max(3, RE_S[i] * PX)
    return rect(bx(i) + 7, BASE - h, 6, h, LIME, 2)


figs["DiskTrips"] = "\n".join([
    fade(t_toy, txt(16, 22, f"disk reads per block, out of {PER_BLOCK}", 14, LW, "start", weight=600)),
    fade(t_toy, txt(344, 40, "toy model", 13, MUT, "end")),
    path(f"M24 {BASE} h324", MID, 2.5),
    fade(t_two, path(f"M24 {BASE - PER_BLOCK * PX:g} h324", MUT, 1.5, True) + txt(344, BASE - PER_BLOCK * PX - 5, f"{PER_BLOCK}: all from disk", 12, MUT, "end")),
    "".join(txt(bx(i) + 6, BASE + 17, i + 1, 12, MUT) for i in (0, 4, 9, 14, 19)),
    txt(180, BASE + 34, "block number", 13, MUT),
    "".join(up(t_restart + 0.02 * i, sbar(i)) for i in range(20)),
    pop(t_restart + 0.4, rect(22, 278, 12, 12, LIME, 3) + txt(40, 289, f"after a restart: {RE_S[0]}", 13, LIME, "start", weight=600)),
    up(t_reboot, rbar(0)),
    pop(t_reboot + 0.4, bold(bx(0) + 22, BASE - BOOT_S[0] * PX + 10, BOOT_S[0], 15, CORAL, "start")),
    pop(t_reboot + 0.4, rect(194, 278, 12, 12, CORAL, 3) + txt(212, 289, "after a reboot", 13, CORAL, "start", weight=600)),
    "".join(up(t_five + 0.12 * (i - 1), rbar(i)) for i in range(1, 5)),
    pop(t_five + 0.6, bold(bx(4) + 16, BASE - BOOT_S[4] * PX - 6, BOOT_S[4], 15, CORAL, "start")),
    "".join(up(t_twenty + 0.05 * (i - 5), rbar(i)) for i in range(5, 20)),
    pop(t_twenty + 1.0, bold(bx(19) + 4, BASE - BOOT_S[19] * PX - 10, BOOT_S[19], 15, CORAL)),
])

# 12 A memory-mapped database: the node reads the cache itself.
t_map, t_erigon, t_docs, t_free, t_full = (T(12, "mapped into memory", 1.5), T(12, "Erigon", 4.0), T(12, "Its docs", 8.0),
                                           T(12, "leave memory free", 9.0), T(12, "full cache", 13.0))


def cell(i, y, fill=None, stroke=MID):
    return rect(36 + 40 * i, y, 32, 30, fill or P, 4, stroke, 1.5)


MAPPED = (1, 3, 4, 6)
figs["MappedNode"] = "\n".join([
    rect(20, 12, 320, 72, P, 12, LW) + txt(34, 32, "N1's address space", 13, MUT, "start"),
    fade(t_map, "".join(cell(i, 44) for i in range(7)) + txt(326, 32, "mmap", 13, LIME, "end", code=True)),
    rect(20, 114, 320, 74, P, 12, LW) + txt(34, 181, "page cache, in real memory", 13, MUT, "start"),
    "".join(fade(t_map + 0.9 + 0.35 * k, cell(i, 138, LIME, LIME)) for k, i in enumerate(MAPPED)),
    "".join(fade(t_map + 0.9 + 0.35 * k, cell(i, 44, LIME, LIME)) for k, i in enumerate(MAPPED)),
    "".join(arrow(52 + 40 * i, 76, 52 + 40 * i, 132, t_map + 1.0 + 0.35 * k, LIME, 2.5) for k, i in enumerate(MAPPED)),
    rect(20, 214, 320, 36, MID, 8) + "".join(rect(26 + 26 * i, 220, 20, 24, MUT, 3) for i in range(12)),
    bold(180, 266, "database file on disk", 13, MUT),
    pop(t_erigon, rect(160, 17, 120, 22, LIME, 6) + bold(220, 33, "Erigon maps it", 13, G)),
    fade(t_docs, txt(180, 206, "its docs: leave memory free for this", 13, LIME, weight=600)),
    fade(t_free, rect(16, 110, 328, 82, "none", 14, LIME, 4)),
    caption("here the cache is the database", t_full + 0.4, y=286),
])

# ---------- writing: desk and shelf with a balance ----------
def balance_page(x, y, val, fill, ink=G, w=92):
    return rect(x, y, w, 56, fill, 8) + txt(x + w / 2, y + 20, "Alice", 13, ink) + bold(x + w / 2, y + 45, val, 22, ink)


# 13 A write stops at the desk.
t_dep, t_write, t_page, t_dirty, t_ret, t_old, t_later, t_name = (
    T(13, "deposits", 0.5), T(13, "writes her new balance", 2.5), T(13, "changes the page", 4.5), T(13, "dirty", 6.0),
    T(13, "returns at once", 7.0), T(13, "still holds the old", 9.0), T(13, "seconds later", 11.0), T(13, "writeback", 13.5))
figs["WriteStops"] = "\n".join([
    program("N1", "writes", LW),
    fade(t_dep, txt(58, 120, f"Alice +{NEW - OLD}", 15, LW, weight=600)),
    txt(174, 44, "memory: the desk", 13, MUT), txt(302, 44, "disk", 13, MUT),
    rect(120, 56, 108, 80, P, 10, LW), rect(248, 56, 104, 80, P, 10, MID),
    swap(t_page + 0.5, balance_page(128, 68, OLD, LW), balance_page(128, 68, NEW, LIME)),
    balance_page(254, 68, OLD, LW),
    fade(t_later + 1.1, balance_page(254, 68, NEW, LIME)),
    arrow(106, 66, 126, 66, t_write, LW),
    out(t_later + 1.4, pop(t_dirty, rect(146, 142, 56, 26, CORAL, 7) + bold(174, 160, "dirty", 13, INK))),
    pop(t_ret + 0.3, bold(58, 144, "done ✓", 15, LIME)),
    during(t_old, t_later + 1.1, txt(300, 160, "still old", 13, CORAL, weight=600)),
    fade(t_later, circle(238, 222, 22, P, LW) + path("M238 208 v14 l10 6", LW, 3) + txt(238, 262, "some seconds later", 13, MUT)),
    arrow(230, 96, 250, 96, t_later + 0.6, LIME, 3.5),
    pop(t_name, bold(238, 186, "writeback", 16, LIME)),
    caption("fast now, on disk later", t_name + 0.6, y=284),
])

# 14 Written does not mean saved.
t_ret, t_cut, t_gone, t_fsync, t_wait, t_crash, t_holds, t_writes = (
    T(14, "returned", 0.6), T(14, "Cut the power", 3.0), T(14, "is gone", 5.0), T(14, "calls fsync", 7.0), T(14, "waits until", 8.0),
    T(14, "program crash", 12.0), T(14, "still holds", 14.0), T(14, "writes it out", 15.5))


def lane(y, title, color=LW):
    return (txt(16, y + 4, title, 13, color, "start", weight=600)
            + txt(132, y + 4, "desk", 12, MUT, "start") + txt(268, y + 4, "disk", 12, MUT, "start"))


def chip(x, y, v, fill=LIME):
    return rect(x, y, 56, 32, fill, 7) + bold(x + 28, y + 22, v, 17, G)


def lane_boxes(y):
    return rect(128, y + 12, 68, 40, P, 8, LW, 1.5) + rect(264, y + 12, 68, 40, P, 8, MID, 1.5)


figs["NotSaved"] = "\n".join([
    fade(t_ret, lane(22, "power cut", CORAL) + lane_boxes(22) + chip(134, 38, NEW) + chip(270, 38, OLD, LW)),
    pop(t_cut, bolt(104, 34, 0.8)),
    fade(t_gone, rect(134, 38, 56, 32, P, 7, CORAL, 2, True) + bold(162, 60, "gone", 13, CORAL) + cross(346, 54, CORAL, 6, 3.5)),
    fade(t_fsync, lane(112, "fsync first", LIME) + lane_boxes(112) + chip(134, 128, NEW)
         + rect(270, 128, 56, 32, "none", 7, MID, 1.5, True)),
    arrow(202, 144, 260, 144, t_wait, LIME),
    fade(t_wait + 0.8, chip(270, 128, SYNCED) + tick(347, 144, LIME, 3.5) + txt(231, 134, "waits", 12, LIME)),
    fade(t_crash, lane(202, "program crash", LW) + lane_boxes(202) + chip(134, 218, NEW) + chip(270, 218, OLD, LW)),
    pop(t_crash + 0.5, rect(20, 218, 72, 32, P, 7, CORAL) + bold(56, 239, "N1", 14, LW) + cross(78, 234, CORAL, 6, 3.5)),
    fade(t_holds, rect(124, 210, 76, 48, "none", 10, LIME, 3)),
    arrow(202, 234, 260, 234, t_writes, LIME),
    fade(t_writes + 0.6, chip(270, 218, CRASH) + tick(347, 234, LIME, 3.5)),
    caption("only the disk survives a power cut", t_holds + 0.8, y=288, color=LIME),
])

# 15 The speed test that timed memory.
t_twice, t_second, t_sixty, t_node, t_cold = (T(15, "reading a file twice", 0.8), T(15, "second number", 3.0), T(15, "sixty times", 6.0),
                                              T(15, "benchmarked", 8.0), T(15, "cold and warm", 11.0))


H1, H2 = max(3, 150 / RATIO), 150
figs["SpeedTest"] = "\n".join([
    txt(16, 22, "a speed test, apparent speed", 14, LW, "start", weight=600),
    path("M30 204 h200", MID, 3),
    fade(t_twice, rect(60, 204 - H1, 52, H1, CORAL, 2) + txt(86, 224, "read one", 13, LW) + bold(86, 204 - H1 - 8, "disk", 13, CORAL)),
    fade(t_second, txt(166, 224, "read two", 13, LW) + g("fade", t_second, rect(140, 204 - H2, 52, H2, LIME, 3))),
    pop(t_second + 0.6, bold(166, 204 - H2 - 8, "memory", 13, LIME)),
    pop(t_sixty, rect(236, 70, 108, 54, P, 10, CORAL) + bold(290, 96, f"over {AT_LEAST}×", 17, CORAL) + txt(290, 114, "measured", 12, MUT)),
    fade(t_node, rect(236, 138, 108, 52, P, 10, LW) + txt(290, 159, "N1, just used:", 13, LW) + txt(290, 178, "cache warm", 13, LIME)),
    up(t_cold, rect(30, 240, 144, 38, P, 9, LIME) + bold(102, 264, "cold: from disk", 13, LIME)),
    up(t_cold + 0.7, rect(186, 240, 144, 38, P, 9, LIME) + bold(258, 264, "warm: from cache", 13, LIME)),
])

# 16 Direct I/O goes around the desk.
t_pool, t_twice, t_direct, t_past, t_slow, t_own = (T(16, "buffer pool", 1.5), T(16, "twice", 3.5), T(16, "direct", 6.5),
                                                    T(16, "get past", 8.0), T(16, "generally slows", 11.0), T(16, "own caching", 14.0))
figs["SkipDesk"] = "\n".join([
    rect(12, 14, 150, 96, P, 12, LW) + txt(87, 34, "database's pool", 13, MUT),
    fade(t_pool, paper(72, 46, 46, LIME, 12)),
    rect(12, 150, 150, 70, P, 12, LW) + txt(87, 212, "kernel page cache", 13, MUT),
    fade(t_pool + 0.6, paper(72, 156, 40, LIME, 12)),
    shelf(268, 84, 70, 88, "disk"),
    out(t_past + 1.0, pop(t_twice, bold(210, 118, "page 12", 14, CORAL) + bold(210, 136, "held twice", 14, CORAL))),
    out(t_past + 1.0, fade(t_twice, rect(66, 42, 50, 54, "none", 7, CORAL, 3) + rect(66, 152, 45, 48, "none", 7, CORAL, 3))),
    fade(t_direct, txt(214, 42, "O_DIRECT", 14, LIME, code=True, weight=600)),
    drawn("M166 58 H303 V74", t_past, LIME, 3.5), fade(t_past + 0.55, head(303, 80, LIME, "d")),
    fade(t_past + 1.0, rect(70, 154, 38, 44, P, 4, MID, 1.5, True) + txt(87, 176, "none", 12, MUT)),
    pop(t_past + 1.4, bold(210, 128, "one copy", 14, LIME)),
    fade(t_slow, rect(32, 236, 296, 30, P, 8, CORAL) + txt(180, 256, "manual: generally slower", 14, CORAL, weight=600)),
    fade(t_own, rect(32, 268, 296, 28, P, 8, LIME) + txt(180, 287, "can suit self-caching programs", 14, LIME, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures; timings from", "manifest" if CARDS else "placeholders")
