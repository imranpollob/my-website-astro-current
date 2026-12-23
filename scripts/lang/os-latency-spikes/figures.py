"""Generate the os-latency-spikes short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-latency-spikes/figures.py src/components/shorts/figures/os-latency-spikes
Numbers come from the sims' .out files (compared by check.py). Animation timings come from the
narration's word timings in public/shorts/os-latency-spikes/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "os-latency-spikes"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def hit(pattern, src):
    return re.search(pattern, src, re.M).groups()


TAIL, DEAD, LINE, REMOVE, HEDGE = (out(n) for n in ("tail", "deadline", "lineup", "remove", "hedge"))
N_BLOCKS, P50, P99, MAXMS = (int(v) for v in hit(r"^blocks (\d+) p50_ms (\d+) p99_ms (\d+) max_ms (\d+)", TAIL))
BINS = [(int(a), int(b)) for a, b in re.findall(r"^bin (\d+) (\d+)", TAIL, re.M)]
SERIES = [int(v) for v in hit(r"^series (.+)$", TAIL)[0].split()]
DUE, NEXT, ARRIVE = (int(v) for v in hit(r"^due_ms (\d+) next_due_ms (\d+) arrive_ms (\d+)", DEAD))
TYP, TYP_DONE = (int(v) for v in hit(r"^typical_ms (\d+) typical_done_ms (\d+)", DEAD))
SLOW, SLOW_DONE = (int(v) for v in hit(r"^slow_ms (\d+) slow_done_ms (\d+)", DEAD))
DAY, MEDIAN, NSLOW = (int(v) for v in hit(r"^day_blocks (\d+) median_ms (\d+) slow_blocks (\d+)", LINE))
CAUSE = {m[0]: int(m[1]) for m in re.findall(r"^cause (\w+) (\d+)", LINE, re.M)}
SAMPLES = [(int(a), b) for a, b in re.findall(r"^sample (\d+) (\S+)", LINE, re.M)]
ALL99 = int(hit(r"^all_causes p99_ms (\d+)", REMOVE)[0])
WITHOUT = {m[0]: int(m[1]) for m in re.findall(r"^without (\w+) p99_ms (\d+)", REMOVE, re.M)}
H = {m[0]: tuple(int(float(v)) if i != 3 else float(v) for i, v in enumerate(m[1:])) for m in
     re.findall(r"^(\w+) p99_ms (\d+) hedge_after_ms (\d+) hedged_p99_ms (\d+) extra_percent ([\d.]+)", HEDGE, re.M)}
SLOT = int(hit(r"^slot_ms (\d+)", DEAD)[0])
assert (P50, P99, NSLOW, CAUSE["disk"], DUE, NEXT) == (301, 2492, 182, 129, 4000, 3000)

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


def txt(x, y, s, size=13, fill=LW, anchor="middle", weight=None, cls=None):
    c = f' class="{cls}"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{w} fill="{fill}">{esc(s)}</text>'


def rect(x, y, w, h, fill, rx=6, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{extra}/>'


def line(x1, y1, x2, y2, stroke=LW, w=2, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}"{extra}/>'


def arrow(x1, y1, x2, y2, stroke=LW, w=2.5):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2, y2)] + [(x2 - 9 * math.cos(a + s), y2 - 9 * math.sin(a + s)) for s in (0.45, -0.45)]
    head = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return line(x1, y1, x2 - 5 * math.cos(a), y2 - 5 * math.sin(a), stroke, w) + f'<polygon points="{head}" fill="{stroke}"/>'


def caption(d, s, fill=LIME, y=284, size=14):
    return fade(d, txt(180, y, s, size, fill, weight=600))


def box(x, y, w, h, title, sub=None, fill=P, ink=LW, size=14):
    s = rect(x, y, w, h, fill, 10)
    s += txt(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), title, size, ink, weight=600)
    if sub:
        s += txt(x + w / 2, y + h / 2 + 15, sub, 12, ink)
    return s


def secs(ms):
    return f"{ms / 1000:.1f} s"


# ---------- histogram ----------
def hist(x0, x1, base, hmax, bunch_d=None, tail_d=None):
    """Bars of the toy's block times. Heights are squeezed (power 0.3) so rare blocks show."""
    top = max(n for _, n in BINS)
    span = 4000
    bw = (x1 - x0) * 100 / span
    bunch, tail = "", ""
    for lo, n in BINS:
        if not n:
            continue
        h = hmax * (n / top) ** 0.3
        r = rect(x0 + (x1 - x0) * lo / span + 0.5, base - h, bw - 1, h, LIME if lo < 600 else CORAL, 2)
        if lo < 600:
            bunch += r
        else:
            tail += r
    axis = line(x0, base + 1, x1, base + 1, MUT, 1.5)
    for s in range(5):
        x = x0 + (x1 - x0) * s / 4
        axis += line(x, base + 1, x, base + 6, MUT, 1.5) + txt(x, base + 20, f"{s} s", 12, MUT)
    if bunch_d is not None:
        bunch = g("up", bunch_d, bunch)
    if tail_d is not None:
        tail = g("up", tail_d, tail)
    return axis + bunch + tail


# ---------- cards ----------
def cover():
    s = hist(28, 340, 222, 170)
    x99 = 28 + 312 * P99 / 4000
    s += pop(0.9, f'<circle cx="{x99:.0f}" cy="80" r="26" fill="{CORAL}"/>' + txt(x99, 90, "?", 30, INK, cls="h"))
    s += line(x99, 108, x99, 140, CORAL, 2, ' stroke-dasharray="4 4"')
    s += txt(72, 42, "most", 13, LIME, weight=600) + txt(x99, 42, "a few", 13, CORAL, weight=600)
    s += txt(180, 280, "block processing time", 13, MUT)
    return s


def spikes():
    base, x0, step = 222, 46, 5.0
    y = lambda ms: base - 170 * ms / 3000
    s = line(x0 - 6, base, 350, base, MUT, 1.5) + line(x0 - 6, 40, x0 - 6, base, MUT, 1.5)
    for v in (1000, 2000, 3000):
        s += txt(33, y(v) + 4, f"{v // 1000} s", 12, MUT, "end")
        s += line(x0 - 9, y(v), x0 - 6, y(v), MUT, 1.5)
    s += txt(346, 248, "blocks, one after another", 12, MUT, "end")
    d_low, d_slow = T(2, "usually processes", 1.0), T(2, "Now and then", 3.0)
    lows, highs, k = "", "", 0
    for i, ms in enumerate(SERIES):
        x = x0 + i * step
        if ms < 1000:
            lows += fade(d_low + i * 0.025, rect(x, y(ms), 3.4, base - y(ms), LIME, 1))
        else:
            highs += pop(d_slow + k * 0.3, rect(x - 0.5, y(ms), 4.4, base - y(ms), CORAL, 1))
            k += 1
    s += lows + highs
    s += fade(T(2, "three tenths", 2.0), txt(190, y(TYP) - 14, "usual: " + secs(TYP), 13, LIME, weight=600))
    s += fade(T(2, "two and a half", 3.6), txt(200, 34, "sometimes: " + secs(P99), 14, CORAL, weight=600))
    s += caption(T(2, "What happened", 6.0), "same program, same machine", LW)
    return s


def waiting():
    x0, k = 24, 26.0                        # pixels per minute
    d_make, d_wait, d_prog = T(4, "Making it", 1.5), T(4, "you wait ten", 3.0), T(4, "Programs are", 6.0)
    s = fade(0.6, txt(x0, 42, "a usual day", 13, MUT, "start") + rect(x0, 50, 8 * k, 30, P, 5))
    s += g("grow", d_make + 0.2, rect(x0, 50, 2 * k, 30, LIME, 5))
    s += fade(d_make + 0.6, txt(x0 + 2 * k + 10, 70, "2 minutes of making", 13, LW, "start"))
    s += fade(d_wait, txt(x0, 112, "a bad morning", 13, MUT, "start"))
    s += g("grow", d_wait + 0.2, rect(x0, 120, 8 * k, 30, CORAL, 5))
    s += g("fade", d_wait + 1.0, rect(x0 + 8 * k + 2, 120, 2 * k, 30, LIME, 5))
    s += fade(d_wait + 0.4, txt(x0 + 4 * k, 140, "8 minutes of waiting", 13, INK, weight=600))
    s += fade(T(4, "a line", 4.0), txt(x0 + 2.2 * k, 170, "a line ahead", 13, CORAL, weight=600))
    s += fade(T(4, "jammed machine", 4.6), txt(x0 + 7.3 * k, 170, "a jammed machine", 13, CORAL, weight=600))
    s += fade(d_prog, txt(x0, 206, "a program's request", 13, MUT, "start"))
    s += g("grow", d_prog + 0.2, rect(x0, 214, 7 * k, 30, CORAL, 5))
    s += fade(d_prog + 0.9, rect(x0 + 7 * k + 2, 214, 2 * k, 30, LIME, 5))
    s += fade(d_prog + 0.5, txt(x0 + 3.5 * k, 234, "waiting", 13, INK, weight=600))
    s += fade(d_prog + 1.1, txt(x0 + 8 * k + 2, 234, "work", 13, INK, weight=600))
    s += caption(T(4, "The waiting is", 8.0), "the waiting is what varies")
    return s


def tail():
    x0, x1, base = 24, 340, 214
    d_bunch, d_tail = T(5, "Nearly all", 2.0), T(5, "A few stretch", 3.5)
    d99 = T(5, "p99 here", 6.0) if CARDS else 6.0
    s = hist(x0, x1, base, 160, d_bunch, d_tail)
    X = lambda ms: x0 + (x1 - x0) * ms / 4000
    s += fade(d_bunch + 0.5, txt(X(P50) + 30, 44, "p50: " + secs(P50), 13, LIME, "start", 600) + line(X(P50) + 26, 40, X(P50) + 6, 50, LIME, 1.5))
    s += fade(d_tail + 0.4, txt(X(1100), 160, "the long tail", 13, CORAL, weight=600))
    s += pop(d99, line(X(P99), 76, X(P99), base, LW, 2, ' stroke-dasharray="5 4"') + txt(X(P99), 68, "p99: " + secs(P99), 14, LW, weight=600))
    s += txt(180, 253, f"{N_BLOCKS:,} toy blocks; bar heights squeezed", 12, MUT)
    s += caption(d99 + 0.4, "1 in 100 takes longer than p99")
    return s


def slot_deadline():
    d_slot, d_vote, d_block = T(6, "slots of twelve", 1.0), T(6, "Once every", 3.0), T(6, "it votes when", 6.0)
    d_due, d_next = T(6, "four seconds", 8.0), T(6, "A planned upgrade", 10.0)
    s = ""
    # an epoch of 32 slots, one of them V1's
    cells = ""
    for i in range(32):
        cells += rect(20 + i * 10, 40, 8, 22, MID, 2)
    s += fade(0.3, txt(20, 28, "one epoch: 32 slots, about 6 minutes", 13, MUT, "start") + cells)
    s += pop(d_vote, rect(20 + 13 * 10, 40, 8, 22, LIME, 2) + txt(20 + 13 * 10 + 4, 80, "V1's slot", 13, LIME, weight=600))
    # one slot
    X = lambda ms: 28 + 304 * ms / 12000
    bar = rect(28, 152, 304, 16, P, 4)
    for v in (0, 4000, 8000, 12000):
        bar += line(X(v), 168, X(v), 175, MUT, 1.5) + txt(X(v), 190, f"{v // 1000} s", 12, MUT)
    bar += txt(332, 120, f"one slot: {SLOT // 1000} s", 13, MUT, "end")
    s += fade(d_slot, bar)
    s += fade(d_vote + 0.4, line(20 + 13 * 10, 62, 28, 150, MID, 1.5, ' stroke-dasharray="4 4"') + line(20 + 13 * 10 + 8, 62, 332, 150, MID, 1.5, ' stroke-dasharray="4 4"'))
    s += g("drop", d_block, fade(d_block, rect(X(ARRIVE) - 22, 122, 44, 24, LW, 5) + txt(X(ARRIVE), 139, "block", 12, G, weight=600)))
    s += pop(d_due, line(X(DUE), 130, X(DUE), 174, CORAL, 3) + line(X(DUE), 196, X(DUE), 208, CORAL, 3) + txt(X(DUE) + 6, 220, f"vote by {DUE // 1000} s at the latest", 13, CORAL, "start", 600))
    s += fade(d_next, line(X(NEXT), 150, X(NEXT), 174, LW, 2, ' stroke-dasharray="4 4"') + line(X(NEXT), 176, X(NEXT), 232, LW, 2, ' stroke-dasharray="4 4"') + txt(X(NEXT) + 6, 246, f"planned upgrade: {NEXT // 1000} s", 13, LW, "start"))
    s += caption(T(6, "whichever comes first", 9.0), "block ready or deadline: whichever first")
    return s


def slow_miss():
    d_arr, d_usual = T(7, "the block arrives", 1.0), T(7, "At its usual", 2.5)
    d_slow, d_late, d_old, d_rew = T(7, "The slow one", 5.0), T(7, "not ready at", 6.0), T(7, "V1 votes for the block before", 7.5), T(7, "that vote earns", 10.0)
    X = lambda ms: 24 + 300 * ms / 5000
    s = ""
    axis = line(24, 232, 324, 232, MUT, 1.5)
    for v in range(6):
        axis += line(X(v * 1000), 232, X(v * 1000), 238, MUT, 1.5) + txt(X(v * 1000), 252, f"{v} s", 12, MUT)
    s += axis + txt(348, 270, "into the slot", 12, MUT, "end")
    s += line(X(DUE), 26, X(DUE), 232, CORAL, 2.5, ' stroke-dasharray="6 4"') + txt(X(DUE), 20, "deadline", 13, CORAL, weight=600)
    s += fade(d_arr, line(X(ARRIVE), 26, X(ARRIVE), 232, MUT, 1.5, ' stroke-dasharray="3 4"') + txt(X(ARRIVE), 20, "block arrives", 13, MUT))
    # usual block
    s += fade(d_usual, txt(24, 58, "usual", 14, LIME, "start", 600))
    s += g("grow", d_usual + 0.2, rect(X(ARRIVE), 44, X(TYP_DONE) - X(ARRIVE), 24, LIME, 3))
    s += pop(d_usual + 1.0, txt(X(TYP_DONE) + 8, 61, "votes for it ✓", 13, LIME, "start", 600))
    # slow block: the bar runs past the deadline
    s += fade(d_slow, txt(24, 132, "slow", 14, CORAL, "start", 600))
    s += g("grow", d_slow + 0.2, rect(X(ARRIVE), 118, X(DUE) - X(ARRIVE), 24, MUT, 3))
    s += fade(d_slow + 0.4, txt((X(ARRIVE) + X(DUE)) / 2, 135, "processing", 12, G, weight=600))
    s += fade(d_late, rect(X(DUE), 118, X(SLOW_DONE) - X(DUE), 24, CORAL, 3) + txt(X(SLOW_DONE) + 6, 135, secs(SLOW_DONE), 13, CORAL, "start", 600))
    s += pop(d_old, arrow(X(DUE), 164, X(DUE), 186, CORAL) + rect(X(DUE) - 150, 188, 156, 26, CORAL, 6) + txt(X(DUE) - 72, 206, "votes for the old one", 13, INK, weight=600))
    s += caption(d_rew, "wrong head: no head reward", CORAL, 290)
    return s


def inside_program():
    d_gc, d_lock, d_queue, d_ds = T(8, "garbage collector", 1.0), T(8, "thread can wait", 3.5), T(8, "sits in a queue", 6.0), T(8, "The Distributed", 9.0)
    s = fade(d_gc, txt(16, 34, "the collector", 13, MUT, "start") + rect(16, 44, 100, 26, LIME, 4) + txt(66, 62, "working", 12, G, weight=600))
    s += fade(d_gc + 0.6, rect(120, 44, 96, 26, CORAL, 4) + txt(168, 62, "paused", 13, INK, weight=600))
    s += fade(d_gc + 1.2, rect(220, 44, 124, 26, LIME, 4) + txt(282, 62, "working", 12, G, weight=600))
    s += fade(d_lock, txt(16, 110, "a lock", 13, MUT, "start") + rect(16, 120, 200, 24, LIME, 4) + txt(116, 137, "thread A holds it", 12, G, weight=600))
    s += fade(d_lock + 0.8, rect(56, 150, 160, 24, CORAL, 4) + txt(136, 167, "thread B waits", 12, INK, weight=600) + rect(220, 150, 80, 24, LIME, 4) + txt(260, 167, "B runs", 12, G, weight=600))
    s += fade(d_queue, txt(16, 212, "a queue", 13, MUT, "start"))
    for i in range(4):
        s += pop(d_queue + 0.2 + i * 0.25, rect(16 + i * 46, 222, 40, 32, MID, 6) + txt(36 + i * 46, 242, "req", 12, MUT))
    s += g("slide", d_queue + 1.3, fade(d_queue + 1.3, rect(204, 222, 76, 32, CORAL, 6) + txt(242, 243, "our block", 12, INK, weight=600)))
    s += fade(d_queue + 1.8, arrow(16, 264, 200, 264, MUT, 2))
    s += fade(d_ds, txt(344, 243, "waits", 13, CORAL, "end", 600))
    s += caption(d_ds, "it waits for its turn", LIME, 290)
    return s


def frozen():
    d_lim, d_spend, d_stop, d_idle, d_no = T(9, "processor limit", 0.8), T(9, "spends the whole", 3.0), T(9, "threads stop", 5.0), T(9, "Spare cores", 6.5), T(9, "Nothing in the code", 8.0)
    s = fade(0.6, txt(16, 34, "the node's threads, one period after another", 13, MUT, "start"))
    x0, w = 16, 108
    for i in range(3):
        x = x0 + i * w
        s += fade(0.8 + i * 0.2, rect(x, 48, w - 4, 62, P, 8) + txt(x + (w - 4) / 2, 128, f"period {i + 1}", 12, MUT))
    s += fade(d_lim, txt(344, 152, "CPU limit", 13, CORAL, "end", 600))
    for i in range(3):
        x = x0 + i * w
        d1, d2 = d_spend + i * 0.9, d_stop + i * 0.5
        s += g("grow", d1, rect(x + 3, 51, 32, 56, LIME, 6))
        s += fade(d2, rect(x + 38, 51, 63, 56, CORAL, 6) + txt(x + 69, 84, "frozen", 13, INK, weight=600))
    s += fade(d_spend + 0.6, txt(35, 84, "run", 13, G, weight=600) + txt(16, 152, "allowance used up", 13, LIME, "start", 600))
    cores = ""
    for i in range(4):
        x = 16 + i * 82
        cores += rect(x, 172, 74, 46, MID, 8) + txt(x + 37, 192, f"core {i + 5}", 12, MUT) + txt(x + 37, 209, "idle", 13, LW, weight=600)
    s += g("up", d_idle, fade(d_idle, cores))
    s += fade(d_idle + 0.4, txt(180, 244, "idle, yet the threads must wait", 13, LW))
    s += caption(d_no, "the code is not slower, it is stopped")
    return s


def page(x, y, fill, label=""):
    s = rect(x, y, 26, 32, fill, 3)
    if label:
        s += txt(x + 13, y + 21, label, 12, G, weight=600)
    return s


def cold_page():
    d_state, d_miss, d_wait, d_fault, d_many = T(10, "state lives", 0.6), T(10, "not in the page", 2.6), T(10, "waits for the disk", 4.0), T(10, "page fault", 6.0), T(10, "wait many times", 9.0)
    s = txt(16, 36, "memory: the page cache", 13, MUT, "start")
    s += rect(16, 46, 328, 52, P, 10)
    for i, lab in enumerate("ABCD"):
        s += page(28 + i * 36, 56, LW, lab)
    s += txt(16, 188, "disk: the state files", 13, MUT, "start")
    s += rect(16, 198, 328, 52, P, 10)
    for i, lab in enumerate("ABCDEFGH"):
        s += page(28 + i * 36, 208, MID if i != 5 else LIME, lab if i == 5 else "")
    # the thread wants page F
    s += fade(d_state + 0.5, rect(246, 120, 98, 30, LW, 8) + txt(295, 140, "needs F", 13, G, weight=600))
    s += g("out", d_wait + 1.8, pop(d_miss, rect(208, 56, 26, 32, G, 3, f' stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"') + txt(221, 78, "✗", 18, CORAL)))
    s += fade(d_wait, arrow(268, 152, 223, 204, CORAL) + txt(260, 184, "slow trip", 13, CORAL, "start", 600))
    s += g("move", d_wait + 1.4, fade(d_wait + 1.4, page(208, 56, LIME, "F")), ";--dy:152px")
    s += fade(d_fault, txt(16, 135, "page fault: the thread waits", 13, CORAL, "start", 600))
    s += fade(d_many, txt(16, 116, "again for G, H, ...", 13, LW, "start"))
    s += caption(d_many + 0.4, "cold state means disk waits", LIME, 280)
    return s


def outside():
    d_nb, d_hog, d_name, d_pkt, d_lost, d_re = T(11, "Another program", 0.8), T(11, "can hog", 2.0), T(11, "noisy neighbour", 4.5), T(11, "Or a packet", 6.0), T(11, "is lost", 7.0), T(11, "sent again", 8.0)
    s = txt(16, 26, "one machine", 13, MUT, "start") + rect(16, 34, 328, 112, P, 12)
    s += box(30, 46, 110, 40, "the node", fill=LW, ink=G)
    s += fade(d_nb, box(218, 46, 112, 40, "a neighbour", fill=CORAL, ink=INK))
    s += txt(176, 119, "disk, cache, network", 12, MUT) + rect(36, 124, 288, 12, MID, 4)
    s += g("grow", d_hog, rect(84, 124, 240, 12, CORAL, 4))
    s += fade(d_nb + 0.4, arrow(60, 88, 60, 121, LW)) + fade(d_hog, arrow(310, 88, 310, 121, CORAL))
    s += fade(d_name, txt(228, 100, "noisy neighbour", 13, CORAL, weight=600))
    # a lost packet
    s += fade(d_pkt, box(16, 188, 76, 40, "a peer", size=13) + box(268, 188, 76, 40, "the node", size=13) + line(92, 208, 268, 208, MID, 2, ' stroke-dasharray="5 5"'))
    s += g("fade", d_pkt + 0.2, g("out", d_lost + 0.2, g("move", d_pkt + 0.2, rect(160, 197, 28, 22, LW, 4), ";--dx:-60px")))
    s += pop(d_lost + 0.2, txt(174, 215, "✗", 24, CORAL) + txt(174, 182, "lost", 13, CORAL, weight=600))
    s += g("fade", d_re, g("move", d_re, rect(234, 197, 28, 22, LIME, 4), ";--dx:-135px"))
    s += fade(d_re + 0.6, txt(180, 246, "sent again, later", 13, LW))
    s += caption(T(11, "holds up everything", 10.0), "the delay comes from outside", LIME, 280)
    return s


NAMES = {"disk": "D  disk reads", "gc_or_lock": "G  collector or lock", "neighbour": "N  noisy neighbour",
         "lost_packet": "P  lost packet", "throttle": "T  throttled", "queue": "Q  queue"}


def lineup():
    d_day, d_pick, d_put, d_list, d_disk = T(12, "Take one toy day", 0.5), T(12, "Pick every block", 2.5), T(12, "Put each beside", 6.0), T(12, "Pauses throttling", 8.0), T(12, "Disk reads show", 10.0)
    s = fade(d_day, txt(16, 22, f"one toy day: {DAY:,} blocks", 13, MUT, "start"))
    base = 104
    for i, (ms, cause) in enumerate(SAMPLES):
        x = 22 + i * 27
        h = 62 * ms / 2800
        s += pop(d_pick + i * 0.12, rect(x, base - h, 16, h, CORAL, 2))
        tag = {"disk": "D", "gc_or_lock": "G", "neighbour": "N", "lost_packet": "P", "throttle": "T", "queue": "Q"}[cause]
        s += pop(d_put + i * 0.12, f'<circle cx="{x + 8}" cy="{base + 14}" r="9" fill="{LIME if tag == "D" else LW}"/>' + txt(x + 8, base + 19, tag, 12, G, weight=600))
    s += fade(d_pick + 0.6, txt(344, 22, f"{NSLOW} slow ones", 13, CORAL, "end", 600))
    order = sorted(CAUSE, key=lambda n: -CAUSE[n])
    for i, name in enumerate(order):
        y = 140 + i * 21
        d = d_list + i * 0.2
        w = 160 * CAUSE[name] / CAUSE["disk"]
        s += fade(d, txt(128, y + 12, NAMES[name], 12, LW, "end"))
        s += g("grow", d, rect(136, y + 1, w, 14, LIME if name == "disk" else MUT, 3))
        s += fade(d + 0.3, txt(140 + w + 4, y + 12, CAUSE[name], 12, LIME if name == "disk" else MUT, "start", 600))
    s += pop(d_disk, rect(16, 137, 326, 20, "none", 5, f' stroke="{LIME}" stroke-width="2"'))
    assert sum(CAUSE.values()) - NSLOW == 1
    s += fade(d_disk + 0.3, txt(180, 285, "one of them had two causes", 12, MUT))
    return s


def remove_one():
    d_one, d_gc, d_thr, d_disk, d_keep = T(13, "take away one", 1.0), T(13, "Without collector", 3.5), T(13, "Without throttling", 6.0), T(13, "Without the disk", 8.0), T(13, "So keep that", 11.0)
    s = txt(16, 30, "p99 of the same blocks", 13, MUT, "start")
    rows = [("all causes", ALL99, d_one, MUT), ("no collector or lock", WITHOUT["gc_or_lock"], d_gc, CORAL),
            ("no throttling", WITHOUT["throttle"], d_thr, CORAL), ("no disk waits", WITHOUT["disk"], d_disk, LIME)]
    for i, (name, ms, d, col) in enumerate(rows):
        y = 48 + i * 52
        w = 260 * ms / ALL99
        s += fade(d, txt(16, y + 12, name, 13, LW, "start"))
        s += g("grow", d + 0.2, rect(16, y + 19, w, 18, col, 4))
        s += fade(d + 0.8, txt(16 + w + 8, y + 33, secs(ms), 14, col if col != MUT else LW, "start", 600))
    s += caption(d_keep, "fix the cause that owns the tail")
    return s


def nodes_layout():
    return (box(16, 108, 80, 56, "Alice", "her app", fill=LW, ink=G)
            + box(248, 40, 96, 52, "N1", "node", size=16) + box(248, 190, 96, 52, "N2", "node", size=16))


def hedged_read():
    p99, after, hedged, extra = H["independent"]
    d_read, d_wait, d_ask, d_first, d_toy = T(14, "reads a balance", 1.0), T(14, "If no answer", 3.0), T(14, "it also asks", 4.0), T(14, "takes whichever", 5.5), T(14, "In our toy", 9.0)
    s = nodes_layout()
    s += fade(d_read, arrow(100, 118, 242, 62)) + fade(d_read + 0.3, txt(150, 78, "balance?", 13, LW))
    s += pop(d_wait, rect(248, 96, 96, 24, CORAL, 6) + txt(296, 113, "stalled", 13, INK, weight=600))
    s += fade(d_wait + 0.4, txt(176, 140, f"wait {after} ms", 14, MUT))
    s += fade(d_ask, arrow(100, 140, 242, 200)) + fade(d_ask + 0.3, txt(190, 164, "balance?", 13, LW))
    s += fade(d_first, arrow(242, 232, 72, 170, LIME, 3)) + pop(d_first + 0.3, txt(128, 222, "answer ✓", 14, LIME, weight=600))
    s += fade(d_toy, txt(180, 266, f"p99: {p99} ms without, {hedged} ms with hedging", 13, LIME, weight=600))
    s += fade(d_toy + 1.5, txt(180, 288, f"{extra:.0f} extra requests in 100", 13, LW))
    return s


def both_stuck():
    p99, after, hedged, extra = H["shared"]
    d_diff, d_both, d_second, d_toy = T(15, "Hedging works", 0.6), T(15, "one thing stalls both", 3.0), T(15, "Then the second", 6.0), T(15, "In our toy", 8.0)
    s = nodes_layout()
    s += fade(d_both, box(112, 16, 100, 34, "heavy block", fill=CORAL, ink=INK, size=13) + arrow(212, 40, 246, 58, CORAL) + arrow(168, 52, 245, 172, CORAL))
    s += pop(d_both + 0.6, rect(248, 96, 96, 24, CORAL, 6) + txt(296, 113, "stalled", 13, INK, weight=600))
    s += pop(d_both + 1.0, rect(248, 162, 96, 24, CORAL, 6) + txt(296, 179, "stalled", 13, INK, weight=600))
    s += fade(d_diff, arrow(100, 122, 242, 72))
    s += fade(d_second, arrow(100, 150, 242, 204)) + fade(d_second + 0.5, txt(140, 204, "no faster", 14, CORAL, weight=600))
    s += fade(d_toy, txt(180, 266, f"p99: {p99} ms without, {hedged} ms with hedging", 13, CORAL, weight=600))
    s += fade(d_toy + 1.5, txt(180, 288, f"and {extra:.0f} extra requests in 100", 13, LW))
    return s


def two_signers():
    d_read, d_sign, d_two, d_slash, d_fleet, d_hedge = T(16, "Reading a balance", 0.6), T(16, "Signing is not", 2.5), T(16, "If V1 runs", 3.5), T(16, "be slashed", 7.0), T(16, "The System Design", 8.5), T(16, "Hedge reads", 10.0)
    s = fade(d_read, rect(16, 18, 328, 36, P, 8) + txt(30, 41, "read a balance twice", 14, LW, "start") + txt(330, 42, "✓ safe", 15, LIME, "end", 600))
    s += fade(d_two, box(16, 72, 140, 46, "machine one", "V1's key", size=13) + box(204, 72, 140, 46, "machine two", "V1's key", size=13))
    s += g("drop", d_two + 0.8, fade(d_two + 0.8, rect(36, 146, 100, 36, LW, 6) + txt(86, 169, "vote: block A", 13, G, weight=600) + arrow(86, 120, 86, 142)))
    s += g("drop", d_two + 1.5, fade(d_two + 1.5, rect(224, 146, 100, 36, LW, 6) + txt(274, 169, "vote: block B", 13, G, weight=600) + arrow(274, 120, 274, 142)))
    s += fade(max(d_sign, d_two + 2.2), txt(180, 140, "signing twice", 13, CORAL, weight=600))
    s += pop(d_slash, rect(96, 200, 168, 36, CORAL, 8) + txt(180, 224, "V1 slashed ✗", 16, INK, weight=600) + arrow(86, 184, 130, 198, CORAL) + arrow(274, 184, 230, 198, CORAL))
    s += fade(d_fleet, txt(180, 260, "one signer, one record", 13, MUT))
    s += caption(d_hedge, "hedge reads, not signatures", LIME, 285)
    return s


FIGS = {"Cover": cover, "Spikes": spikes, "Waiting": waiting, "Tail": tail, "SlotDeadline": slot_deadline,
        "SlowMiss": slow_miss, "InsideProgram": inside_program, "Frozen": frozen, "ColdPage": cold_page,
        "Outside": outside, "Lineup": lineup, "RemoveOne": remove_one, "HedgedRead": hedged_read,
        "BothStuck": both_stuck, "TwoSigners": two_signers}

os.makedirs(OUT, exist_ok=True)
for name, fn in FIGS.items():
    body = fn()
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(FIGS), "figures", "timed" if CARDS else "with placeholder timings")
