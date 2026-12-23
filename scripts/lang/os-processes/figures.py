"""Generate the os-processes short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-processes/figures.py src/components/shorts/figures/os-processes
Counts, ticks and measured times come from sims/ (their .out files, compared by check.py, and the
saved measurement in measured/trips.txt). Animation timings come from the narration's word timings in
public/shorts/os-processes/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _toy  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-processes"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def lines(name):
    return [l.split() for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l]


M = _toy.measured()
FN_NS, SYS_NS = M["function_call_ns"], M["system_call_ns"]
ONE_MS, BIG_MS = M["read_1_us"] / 1000, M["read_4096_us"] / 1000
PEER = {l[0]: l for l in lines("peer.out")}
SMALL_CALLS = int(PEER["two_reads_per_message_calls"][1])
BIG_CALLS = int(PEER["buffered_calls"][1])
N_MSG, MSG_BYTES = int(PEER["messages"][1]), int(PEER["messages"][3])
BUF_KB = int(PEER["buffered_calls"][3]) // 1024
SHORT = lines("short_read.out")
ASKED, FIRST = int(SHORT[0][1]), int(SHORT[0][3])
assert int(SHORT[1][3]) == ASKED
REST = ASKED - FIRST
REQ = lines("request.out")
REQ_CALLS, BALANCE = int(REQ[0][1]), int(REQ[1][1])
TICKS = [l[2:] for l in lines("cores.out")]
N_THREADS, N_CORES = len(set(n for t in TICKS for n in t)), len(TICKS[0])
assert (SMALL_CALLS, BIG_CALLS, N_MSG, BUF_KB, ASKED, FIRST, REQ_CALLS) == (2000, 4, 1000, 64, 200, 120, 3)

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


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.5), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def move(d, dx, dy, inner):
    """inner is drawn at its end position; it appears at d, offset by (dx, dy), then slides home."""
    return fade(d, g("move", d + 0.25, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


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


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-9 -5 v10 z" fill="{color}"/>'


def head_l(x, y, color):
    return f'<path d="M{x:g} {y:g} l9 -5 v10 z" fill="{color}"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def cross(x, y, color=CORAL, r=8, w=4):
    return path(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=4):
    return path(f"M{x - 8:g} {y:g} l6 6 l11 -13", color, w)


def clerk(x, y, color=LW):
    """The kernel: a desk clerk, head at (x, y), body below."""
    return (circle(x, y, 11, color)
            + f'<path d="M{x - 20:g} {y + 45:g} v-12 a20 18 0 0 1 40 0 v12 z" fill="{color}"/>')


def worker(x, y, color=LW):
    """A CPU core: a smaller worker, head at (x, y)."""
    return (circle(x, y, 8, color)
            + f'<path d="M{x - 14:g} {y + 30:g} v-8 a14 13 0 0 1 28 0 v8 z" fill="{color}"/>')


def page(x, y, s=20, fill=LW):
    """A small sheet of paper."""
    return (f'<path d="M{x:g} {y:g} h{s * 0.55:g} l{s * 0.25:g} {s * 0.25:g} v{s * 0.75:g} h{-s * 0.8:g} z" fill="{fill}"/>'
            + path(f"M{x + 4:g} {y + s * 0.45:g} h{s * 0.45:g} M{x + 4:g} {y + s * 0.7:g} h{s * 0.45:g}", G, 1.5))


def shelf(x, y, w=64, h=86, label="disk"):
    s = rect(x, y, w, h, P, 6, MID)
    for i in range(3):
        yy = y + 8 + i * 24
        s += "".join(rect(x + 8 + j * 13, yy, 10, 17, MUT, 2) for j in range(4))
        s += path(f"M{x + 5:g} {yy + 19:g} h{w - 10:g}", LW, 2)
    return s + bold(x + w / 2, y + h + 16, label, 13, MUT)


def antenna(x, y):
    """A network port: a small box with waves."""
    return (rect(x, y + 14, 44, 26, P, 5, LW)
            + path(f"M{x + 14:g} {y + 8:g} a12 12 0 0 1 16 0 M{x + 7:g} {y:g} a22 22 0 0 1 30 0", LW, 2.5)
            + "".join(rect(x + 8 + i * 8, y + 23, 4, 8, LIME, 1) for i in range(4)))


def wallet(x, y, color=LW):
    """A phone holding a wallet app."""
    return (rect(x, y, 30, 48, P, 6, color) + rect(x + 6, y + 9, 18, 24, color, 3)
            + circle(x + 15, y + 40, 2.6, color))


# ---------- the counter scene, the same places on every card that uses it ----------
CX = 178                     # the counter


def counter():
    return (rect(CX - 6, 46, 12, 190, LW, 4)
            + txt(CX - 46, 34, "your program", 13, MUT) + txt(CX + 52, 34, "kernel", 13, MUT))


def prog(label="program", sub=None, color=LW, x=14, y=92, w=96, h=84):
    s = rect(x, y, w, h, P, 12, color) + bold(x + w / 2, y + 26, label, 15)
    if sub:
        s += txt(x + w / 2, y + 44, sub, 12, MUT)
    return s


def thread_line(x, y, color=LIME, w=60):
    """A thread: a wavy line of work with a head."""
    seg = w / 4
    d = f"M{x:g} {y:g} " + " ".join(f"q{seg / 2:g} {(-7 if i % 2 == 0 else 7):g} {seg:g} 0" for i in range(4))
    return path(d, color, 3) + head_r(x + w + 8, y, color)


figs = {}

# ---------------------------------------------------------------- 1 cover
figs["Cover"] = "\n".join([
    # the program file on a shelf
    rect(14, 40, 78, 96, P, 8, MID), page(36, 56, 40), bold(53, 120, "node", 14, LW),
    txt(53, 160, "on disk", 13, MUT),
    drawn("M100 90 H136", .3, LIME, 3.5), pop(.7, head_r(142, 90, LIME)),
    # the running process
    pop(.8, rect(148, 24, 198, 142, P, 14, LIME)),
    fade(1.0, bold(247, 48, "a running process", 14, LIME)),
    "".join(fade(1.1 + i * .2, rect(160, 60 + i * 25, 174, 21, G, 6) + thread_line(232, 71 + i * 25, LIME if i % 2 == 0 else LW, 80)
                 + txt(170, 75 + i * 25, name, 12, LW, "start"))
            for i, name in enumerate(["peers", "import", "wallets", "database"])),
    # the kernel clerk behind a counter
    fade(.5, rect(40, 214, 280, 10, LW, 4)),
    drawn("M247 172 V204", 1.9, LIME, 3), pop(2.2, head_d(247, 212, LIME)),
    fade(.5, clerk(180, 238, LIME)),
    fade(.8, txt(290, 260, "the kernel", 13, MUT) + txt(70, 260, "system calls", 13, MUT)),
])

# ---------------------------------------------------------------- 2 two stopwatches
t0 = T(2, "Two programs", 0.2)
t1 = T(2, "the first took", 4.0)
t2 = T(2, "The second took", 6.5)
t3 = T(2, "Why", 10.0)
W = 270
bw = max(3.0, W * BIG_MS / ONE_MS)
figs["TwoStopwatches"] = "\n".join([
    fade(.2, rect(96, 18, 168, 44, P, 10, LW) + page(108, 28, 26) + bold(196, 37, f"one {_toy.MIB >> 20} MiB file", 13)
         + txt(196, 54, "already in memory", 12, MUT)),
    fade(.4, bold(30, 100, "program A", 14, LW, "start")),
    fade(t1, g("grow", t1, rect(30, 112, W, 26, CORAL, 5))),
    fade(t1 + 1.0, bold(330, 100, f"{ONE_MS:.0f} ms", 16, CORAL, "end", True)),
    fade(.6, bold(30, 180, "program B", 14, LW, "start")),
    fade(t2, g("grow", t2, rect(30, 192, bw, 26, LIME, 1))),
    fade(t2 + .6, bold(330, 180, f"{BIG_MS:.2f} ms", 16, LIME, "end", True)),
    pop(t3, circle(180, 252, 17, CORAL) + bold(180, 260, "?", 22, INK)),
    caption("measured on one machine", t2 + 1.2, MUT, 291, 12),
])

# ---------------------------------------------------------------- 4 shelf to desk
a = T(4, "A program is a file", 0.2)
b = T(4, "When you run it", 3.5)
c = T(4, "gives it memory", 5.0)
d = T(4, "loads it in", 6.5)
e = T(4, "Now it is alive", 8.0)
f = T(4, "called a process", 10.0)
figs["ShelfToDesk"] = "\n".join([
    fade(.2, shelf(268, 40, 70, 90, "shelf: disk")),
    fade(a + .5, page(285, 160, 36) + txt(303, 214, "a program", 13, LW) + txt(303, 232, "just a file", 12, MUT)),
    # the desk
    fade(.1, rect(16, 214, 220, 10, LW, 4) + rect(30, 224, 8, 34, LW, 2) + rect(214, 224, 8, 34, LW, 2)
         + txt(126, 278, "desk: memory", 13, MUT)),
    fade(b, clerk(248, 62, LW)) + fade(b + .3, txt(248, 128, "kernel", 12, MUT)),
    fade(c, rect(30, 78, 192, 128, MID, 12, LIME, 2, True) + txt(126, 98, "memory for you", 12, LW)),
    move(d, 203, 66, rect(70, 108, 112, 56, P, 8, LW) + page(80, 118, 32) + bold(146, 140, "node", 14, LW)),
    drawn("M54 186 q18 -14 36 0 q18 14 36 0 q18 -14 36 0 q18 14 36 0", e, LIME, 3.5), pop(e + .5, head_r(206, 186, LIME)),
    fade(e, rect(30, 78, 192, 128, "none", 12, LIME, 3)),
    pop(f, pill(62, 40, 128, 30, "a process", LIME, LIME, G, 15)),
])

# ---------------------------------------------------------------- 5 counter trip
a = T(5, "Think of the kernel", 0.2)
b = T(5, "user mode", 3.5)
c = T(5, "cannot touch", 5.0)
d = T(5, "So it asks", 8.0)
e = T(5, "system call", 10.0)
f = T(5, "switches to kernel mode", 11.5)
h = T(5, "does the work", 13.5)
i = T(5, "switches back", 15.5)


def mode(s, col, ink):
    return pill(118, 250, 124, 26, s, col, col, ink, 13)


def slip(x, y, s, fill=LIME, ink=G):
    return rect(x, y, 66, 24, fill, 5) + bold(x + 33, y + 16, s, 12, ink)


figs["CounterTrip"] = "\n".join([
    fade(.1, counter()),
    prog(),
    fade(a, clerk(214, 100, LW)),
    fade(a + .4, shelf(272, 62, 70, 90, "disk")),
    out(f, fade(.2, mode("user mode", LW, G))),
    during(f + .3, i, mode("kernel mode", LIME, G)),
    fade(i + .35, mode("user mode", LW, G)),
    during(c, d, drawn("M62 180 C 62 232, 300 232, 306 176", c, CORAL, 3) + pop(c + .5, cross(178, 221))),
    # request crosses the counter, then on to the clerk
    fade(d, g("move", d + .15, out(h, slip(198, 186, "read")), ";--dx:-156px;--dy:0px")),
    pop(e, bold(100, 66, "system call", 15, LIME)),
    fade(h, drawn("M236 118 H264", h, LIME, 3) + head_r(268, 118, LIME)),
    # the page comes back to the program
    fade(h + .7, out(i, move(h + .7, 66, -34, page(236, 138, 24, LIME)))),
    move(i, 186, 2, page(50, 136, 28, LIME)),
    fade(i + .8, txt(62, 198, "got it", 12, LIME)),
])

# ---------------------------------------------------------------- 6 call bars
a = T(6, "A function call", 0.2)
b = T(6, "A system call", 4.5)
c = T(6, "On one machine", 8.0)
d = T(6, "a hundred times", 10.5)
W = 300
fw = max(3.0, W * FN_NS / SYS_NS)
ratio = SYS_NS / FN_NS
figs["CallBars"] = "\n".join([
    # function call: a jump inside one box
    fade(a, rect(20, 22, 150, 62, P, 10, LW) + pill(30, 38, 50, 28, "main", G, MID, LW, 12)
         + pill(110, 38, 50, 28, "add", G, MID, LW, 12)),
    drawn("M82 46 q13 -18 26 0", a + .8, LIME, 3), pop(a + 1.2, head_d(108, 46, LIME)),
    fade(a + .5, txt(182, 58, "stays in your program", 12, MUT, "start")),
    # system call: over the counter and back
    fade(b, rect(20, 108, 90, 62, P, 10, LW) + bold(65, 145, "program", 13)
         + rect(150, 100, 9, 78, LW, 3) + clerk(206, 114, LW) + txt(206, 180, "kernel", 12, MUT)),
    drawn("M112 122 H184", b + .7, LIME, 3), pop(b + 1.1, head_r(188, 122, LIME)),
    drawn("M184 158 H116", b + 1.5, LIME, 3), pop(b + 1.9, head_l(112, 158, LIME)),
    fade(b + 1.2, txt(240, 134, "in, work,", 12, MUT, "start") + txt(240, 150, "and back", 12, MUT, "start")),
    # the two times, to the same scale
    fade(c, txt(30, 205, "function call", 13, LW, "start") + txt(330, 205, f"{FN_NS:.1f} ns", 13, LIME, "end", True)
         + rect(30, 212, fw, 14, LIME, 1)),
    fade(c + .6, txt(30, 248, "system call", 13, LW, "start") + txt(330, 248, f"{SYS_NS:.0f} ns", 13, CORAL, "end", True)),
    fade(c + .9, g("grow", c + .9, rect(30, 255, W, 14, CORAL, 4))),
    pop(d, pill(146, 190, 80, 24, f"{ratio:.0f}×", P, CORAL, CORAL, 14)),
    caption("measured on one machine", c + 1.4, MUT, 291, 12),
])

# ---------------------------------------------------------------- 7 fork and exec
a = T(7, "Now start a node", 0.2)
b = T(7, "Your shell", 2.0)
c = T(7, "makes a copy", 4.0)
d = T(7, "named fork", 5.5)
e = T(7, "swaps itself", 7.5)
f = T(7, "named exec", 10.0)
h = T(7, "A real Ethereum node", 11.5)
i = T(7, "two such programs", 12.5)


def shellbox(x, color=LW):
    return (rect(x, 66, 130, 88, P, 12, color) + bold(x + 65, 100, "shell", 16)
            + txt(x + 65, 126, "$ node", 14, LIME, code=True))


figs["ForkExec"] = "\n".join([
    fade(.2, txt(180, 30, "you type one command", 14, LW)),
    fade(b, shellbox(14)),
    move(c, -202, 0, rect(216, 66, 130, 88, P, 12, LW)),
    fade(c + .6, out(e + .3, bold(281, 100, "shell", 16) + txt(281, 126, "(a copy)", 13, MUT))),
    pop(d, pill(148, 92, 64, 30, "fork", G, LIME, LIME, 14, True)),
    # the copy swaps itself for the node program
    fade(e, path("M281 214 V166", LIME, 3, True) + f'<path d="M281 160 l-5 9 h10 z" fill="{LIME}"/>'),
    move(e, 0, 140, rect(228, 76, 106, 68, G, 8, LIME) + page(240, 92, 34) + bold(302, 116, "node", 15, LIME)),
    pop(f, pill(250, 194, 62, 30, "exec", G, LIME, LIME, 14, True)),
    pop(f + .4, pill(236, 40, 90, 24, "N1", LIME, LIME, G, 14)),
    # Ethereum: two such programs
    fade(h, txt(108, 194, "a real Ethereum node:", 13, MUT)),
    pop(i, pill(14, 210, 98, 44, "execution", P, LW, LW, 13)),
    pop(i + .35, pill(120, 210, 98, 44, "consensus", P, LW, LW, 13)),
    fade(i + .7, txt(116, 276, "two programs, two processes", 13, LIME, weight=600)),
])

# ---------------------------------------------------------------- 8 node threads
a = T(8, "one process", 0.3)
s1 = T(8, "One talks to peers", 3.0)
s2 = T(8, "one imports blocks", 4.5)
s3 = T(8, "one answers wallets", 6.0)
s4 = T(8, "one runs the database", 7.5)
b = T(8, "A thread is one line", 9.0)
c = T(8, "share the same memory", 11.0)
d = T(8, "its own stack", 13.5)


def stack(x, y, color=LW):
    return "".join(rect(x, y + k * 7, 24, 5, color, 1) for k in range(3))


LANES = [(s1, "peers"), (s2, "import"), (s3, "wallets"), (s4, "database")]
figs["NodeThreads"] = "\n".join([
    fade(.1, rect(10, 18, 340, 258, P, 16, LW)),
    fade(a, bold(24, 42, "N1: one process", 15, LIME, "start")),
    "".join(fade(t, rect(20, 54 + k * 38, 204, 32, G, 8)
                 + txt(30, 75 + k * 38, name, 13, LW, "start")
                 + thread_line(108, 70 + k * 38, LIME, 68))
            for k, (t, name) in enumerate(LANES)),
    fade(b, txt(122, 222, f"{len(LANES)} threads = {len(LANES)} lines of work", 13, MUT)),
    "".join(pop(d + k * .2, stack(188, 60 + k * 38, LW)) for k in range(4)),
    fade(c, rect(236, 54, 106, 146, MID, 10, LIME) + bold(289, 82, "shared", 14, LIME)
         + txt(289, 108, "memory", 13, LW) + rect(252, 116, 74, 10, LW, 2) + rect(252, 130, 74, 10, LW, 2)
         + txt(289, 168, "open files", 13, LW) + page(268, 174, 18) + page(294, 174, 18)),
    fade(d, stack(30, 238, LW) + txt(62, 252, "each thread: its own stack", 13, LW, "start")),
])

# ---------------------------------------------------------------- 9 cores
a = T(9, "There are more threads", 0.2)
b = T(9, "take turns", 2.5)
c = T(9, "decides who runs next", 4.0)
d = T(9, "Say the peer thread", 6.0)
e = T(9, "puts it to sleep", 9.0)
f = T(9, "uses no core", 10.5)
h = T(9, "bytes arrive", 12.0)
i = T(9, "turn again", 13.5)
assert "peers" in TICKS[2] and all("peers" not in t for t in TICKS[3:5]) and "peers" in TICKS[5]
SLOTX = [96, 264]


def chip(x, y, name, color=LW, ink=G):
    return rect(x - 44, y, 88, 26, color, 7) + bold(x, y + 18, name, 13, ink)


def on_cores(k):
    return "".join(chip(SLOTX[j], 124, TICKS[k][j], LIME) for j in range(2))


core_layers = [out(b, fade(.2, on_cores(0))),
               during(b + .3, c, on_cores(1)),
               during(c + .3, d, on_cores(2)),
               during(d + .3, f, on_cores(3)),
               during(f + .3, i, on_cores(4)),
               fade(i + .3, on_cores(5))]
figs["Cores"] = "\n".join([
    fade(.1, txt(180, 22, f"{N_THREADS} threads, {N_CORES} cores", 14, LW, weight=600)),
    fade(.1, "".join(rect(x - 54, 114, 108, 46, P, 10, MID) + worker(x, 176, LW) + txt(x, 226, f"core {j + 1}", 13, MUT)
                     for j, x in enumerate(SLOTX))),
    "".join(core_layers),
    fade(.2, "".join(chip(46 + k * 89, 40, n, P, LW) + rect(2 + k * 89, 40, 88, 26, "none", 7, MID)
                    for k, n in enumerate(["peers", "import", "wallets", "database"]))),
    pop(b, path("M130 84 C 150 98, 210 98, 230 84", MUT, 2) + head_r(232, 83, MUT)
        + txt(180, 110, "swap", 12, MUT)),
    # the peer thread waits
    fade(d, path("M20 242 H340", MID, 2) + txt(300, 262, "network", 12, MUT)),
    during(d + .5, h, txt(130, 262, "peer asks to read...", 13, LW)),
    fade(e, out(h + .8, rect(2, 36, 88, 34, G, 7, CORAL, 2, True) + bold(46, 58, "asleep", 13, CORAL))),
    pop(e + .3, out(h + .8, bold(98, 34, "z z", 14, CORAL))),
    fade(f, out(h, txt(46, 90, "no core", 12, CORAL, weight=600))),
    move(h, 150, 0, rect(62, 250, 66, 26, LIME, 6) + bold(95, 268, "bytes", 13, G)),
    pop(h + 1.2, txt(46, 90, "awake", 12, LIME, weight=600)),
])

# ---------------------------------------------------------------- 10 peers, disk, wallets
a = T(10, "A peer sends a block", 0.2)
b = T(10, "reads it from the network", 2.0)
c = T(10, "reads a balance from disk", 6.0)
d = T(10, "answers a wallet", 9.0)
e = T(10, "system call one trip", 12.5)
DOOR = [(b, 52, "read", "network"), (c, 118, "read", "disk"), (d, 184, "write", "wallet")]
figs["ThreeDoors"] = "\n".join([
    fade(.1, counter()),
    prog("N1", "node", LIME, 14, 92, 76, 84),
    fade(a, antenna(296, 58) + txt(318, 112, "peer", 12, MUT)),
    fade(a + .3, rect(303, 128, 34, 42, P, 5, MID) + "".join(rect(308, 134 + k * 11, 24, 7, MUT, 1) for k in range(3)) + txt(320, 186, "disk", 12, MUT)),
    fade(a + .6, wallet(305, 196) + txt(320, 258, "wallet", 12, MUT)),
    fade(.3, clerk(222, 118, LW)),
    "".join(
        move(t, -62, 0, pill(100, y - 2, 68, 24, name, LIME, LIME, G, 13, True))
        + fade(t + .5, drawn(f"M246 {140} C 270 {140}, 268 {y + 26}, 292 {y + 26}", t + .5, LIME, 2.5) + head_r(296, y + 26, LIME))
        for t, y, name, where in DOOR),
    "".join(pop(t + .2, circle(30 + k * 32, 222, 12, P, LIME) + bold(30 + k * 32, 227, k + 1, 14, LIME))
            for k, (t, *_) in enumerate(DOOR)),
    fade(b, txt(62, 254, "system calls", 13, MUT)),
    caption("each one crosses the counter", e, LIME, 288),
])

# ---------------------------------------------------------------- 11 batching
a = T(11, "one thousand small messages", 0.5)
b = T(11, "reading each messages header", 3.5)
c = T(11, "two thousand system calls", 6.5)
d = T(11, "sixty four kilobytes", 9.0)
e = T(11, "takes just four", 11.5)
f = T(11, "ordinary function calls", 13.0)


def counter_values(x, y, values, times, color):
    s = []
    for k, (v, t) in enumerate(zip(values, times)):
        body = bold(x, y, f"{v:,}", 24, color, "end", True)
        if k < len(values) - 1:
            s.append(during(t, times[k + 1], body))
        else:
            s.append(fade(t + .05, body))
    return "".join(s)


n = 6
small_vals = [SMALL_CALLS * k // (n - 1) for k in range(n)]
span = max(c - b, 2.5) + .5
small_times = [b + k * span / (n - 1) for k in range(n)]
big_vals = list(range(BIG_CALLS + 1))
big_times = [d + .2] + [d + .6 + k * max((e - d - .6) / (BIG_CALLS - 1), .35) for k in range(BIG_CALLS)]


def wall(y):
    return rect(174, y, 8, 72, LW, 3)


figs["Batching"] = "\n".join([
    fade(a, txt(180, 20, f"{N_MSG:,} messages of {MSG_BYTES} bytes", 14, LW, weight=600)),
    # two reads per message: many little trips
    fade(b, txt(14, 46, "header, then body", 13, MUT, "start") + wall(54)),
    "".join(fade(b + k * span / 26, rect(20 + (k % 7) * 20, 60 + (k // 7) * 17, 7 if k % 2 == 0 else 14, 11, CORAL, 2))
            for k in range(28)),
    "".join(during(b + k * span / 10, b + k * span / 10 + .5,
                   move(b + k * span / 10, -34, 0, rect(186, 66 + (k % 4) * 14, 14, 8, CORAL, 2))) for k in range(10)),
    fade(b, txt(344, 62, "calls", 12, MUT, "end")),
    counter_values(344, 98, small_vals, small_times, CORAL),
    # buffered: four big trips
    fade(d, txt(14, 154, f"{BUF_KB} KB buffer", 13, MUT, "start") + wall(162)),
    "".join(fade(big_times[k + 1] - .2, move(big_times[k + 1] - .2, -30, 0, rect(20 + k * 37, 172, 32, 50, LIME, 5)
                 + "".join(rect(25 + k * 37, 179 + m * 9, 22, 5, G, 1) for m in range(4))))
            for k in range(BIG_CALLS)),
    fade(d, txt(344, 170, "calls", 12, MUT, "end")),
    counter_values(344, 206, big_vals, big_times, LIME),
    fade(f, txt(20, 250, "then split in your own code:", 13, LW, "start")),
    "".join(pop(f + .3 + k * .12, rect(20 + k * 27, 260, 22, 16, P, 3, LIME) + rect(24 + k * 27, 264, 5, 8, LIME, 1))
            for k in range(9)),
    fade(f + 1.6, txt(344, 272, "no trips", 13, LIME, "end", weight=600)),
])

# ---------------------------------------------------------------- 12 walk
a = T(12, "Alices wallet sends", 0.2)
b = T(12, "wakes and reads it", 2.5)
c = T(12, "Her balance is not in memory", 5.0)
d = T(12, "second call reads it from disk", 6.5)
e = T(12, "third writes", 9.0)
f = T(12, "three trips", 11.5)


def trips(k, t, t_next=None):
    body = bold(326, 270, k, 26, LIME, "end", True)
    return during(t, t_next, body) if t_next else fade(t, body)


figs["Walk"] = "\n".join([
    fade(.1, counter()),
    fade(.1, rect(10, 52, 152, 184, P, 12, LW) + bold(86, 72, "N1", 15, LIME)),
    fade(.2, pill(22, 82, 128, 26, "wallet thread", G, MID, LW, 13)),
    fade(.3, txt(86, 160, "memory: Alice", 12, MUT) + rect(32, 168, 108, 34, G, 8, MID)),
    fade(.3, out(c, txt(86, 190, "...", 15, MUT, code=True))),
    pop(c, during(c, d + 1.4, txt(86, 190, "not here", 13, CORAL, weight=600))),
    fade(d + 1.6, bold(86, 192, BALANCE, 20, LIME, code=True)),
    fade(a, wallet(300, 52) + txt(315, 116, "Alice", 12, MUT)),
    fade(.3, clerk(222, 122, LW)),
    fade(.3, rect(300, 150, 36, 44, P, 5, MID) + "".join(rect(305, 156 + k * 11, 26, 7, MUT, 1) for k in range(3))
         + txt(318, 210, "disk", 12, MUT)),
    # 1: the request comes in
    during(a + .4, b + .6, move(a + .4, 84, -16, rect(200, 62, 58, 22, LIME, 5) + bold(229, 78, "balance?", 12, G))),
    during(b, c, move(b, 118, -26, rect(24, 114, 58, 22, LIME, 5) + bold(53, 130, "balance?", 12, G))),
    during(b, d, drawn("M196 96 C 180 96, 172 96, 154 96", b, LIME, 3) + head_l(150, 96, LIME) + bold(206, 100, "read", 13, LIME, "start", True)),
    # 2: the disk
    during(d, e, drawn("M154 184 H290", d, LIME, 3) + head_r(294, 184, LIME) + bold(222, 204, "read", 13, LIME, code=True)),
    during(d + .9, d + 1.8, move(d + .9, 196, -20, rect(96, 176, 34, 18, LIME, 4) + bold(113, 190, BALANCE, 12, G))),
    # 3: the answer
    fade(e, drawn("M154 96 H286", e, LIME, 3) + head_r(292, 96, LIME) + bold(228, 90, "write", 13, LIME, "middle", True)),
    fade(e + .3, move(e + .3, -170, 38, rect(248, 56, 36, 20, LIME, 4) + bold(266, 70, BALANCE, 12, G))),
    fade(b, txt(230, 266, "system calls:", 13, MUT, "end")),
    trips(1, b, d), trips(2, d, e), trips(REQ_CALLS, e),
    pop(f, circle(318, 261, 20, "none", LIME, 3)),
])

# ---------------------------------------------------------------- 13 short read
a = T(13, "asks for up to two hundred", 0.3)
b = T(13, "Only one hundred and twenty", 3.0)
c = T(13, "read returns", 5.0)
d = T(13, "That is not an error", 7.5)
e = T(13, "treats it as the whole message", 9.5)
f = T(13, "Read again", 13.0)
BX, BW = 30, 300
split = BW * FIRST / ASKED
figs["ShortRead"] = "\n".join([
    fade(.1, txt(180, 24, f"one {ASKED} byte message", 14, LW, weight=600)),
    fade(.1, antenna(16, 42) + txt(38, 100, "network", 12, MUT)),
    fade(a, txt(BX, 134, "N1's buffer", 13, MUT, "start") + rect(BX, 142, BW, 40, P, 6, LW, 2, True)
         + txt(BX + BW, 134, f"asks: {ASKED}", 13, LW, "end", code=True)),
    # first piece arrives
    move(b, -20, -90, rect(BX, 144, split - 2, 36, LIME, 5) + bold(BX + split / 2, 167, f"{FIRST} bytes", 14, G)),
    # second piece still on the way
    fade(b + .6, out(f + .3, rect(230, 58, BW * REST / ASKED, 30, MID, 5, MUT, 1.5, True) + bold(230 + BW * REST / ASKED / 2, 78, f"{REST} late", 12, LW))),
    pop(c, pill(118, 196, 124, 28, f"read → {FIRST}", P, LIME, LIME, 14, True)),
    pop(d, tick(262, 210)),
    # the trap: parse it as a whole message
    fade(e, out(f, rect(BX + split + 2, 144, BW - split - 4, 36, CORAL, 5) + bold(BX + split + (BW - split) / 2, 167, "junk?", 14, INK))),
    fade(e + .5, out(f, txt(180, 252, "treated as whole: parsing goes wrong", 13, CORAL, weight=600))),
    # read again
    move(f + .2, 230 - (BX + split + 2), 58 - 144, rect(BX + split + 2, 144, BW - split - 4, 36, LIME, 5) + bold(BX + split + (BW - split) / 2, 167, f"{REST}", 14, G)),
    pop(f + .9, pill(118, 234, 124, 28, f"read → {REST}", P, LIME, LIME, 14, True)),
    caption(f"{FIRST} + {REST} = {ASKED}: now it is complete", f + 1.5, LIME, 290),
])

# ---------------------------------------------------------------- 14 crash
a = T(14, "Threads share one process", 0.2)
b = T(14, "touches memory it should not", 4.0)
c = T(14, "ends the whole process", 6.5)
d = T(14, "Block import and peers", 8.5)
e = T(14, "separate process", 12.0)


def lane(k, name, color=LIME):
    y = 56 + k * 40
    return rect(22, y, 180, 32, G, 8) + txt(32, y + 21, name, 13, LW, "start") + thread_line(108, y + 16, color, 70)


NAMES = ["peers", "import", "wallets", "database"]
figs["Crash"] = "\n".join([
    fade(.1, rect(12, 20, 200, 200, P, 14, LW) + bold(112, 44, "one process", 14, LW)),
    "".join(fade(a, lane(k, nm)) for k, nm in enumerate(NAMES)),
    # the wallet thread goes bad
    fade(b, g("shake", b + .1, rect(22, 136, 180, 32, G, 8, CORAL, 2.5) + txt(32, 157, "wallets", 13, CORAL, "start")
                                + thread_line(108, 152, CORAL, 70))),
    pop(b + .5, cross(196, 152, CORAL, 9)),
    # everything goes
    "".join(fade(c + .5 + .25 * j, lane(k, NAMES[k], CORAL)) for j, k in enumerate([1, 0, 3])),
    fade(c, rect(12, 20, 200, 200, "none", 14, CORAL, 3.5)),
    "".join(pop(d + .2 * j, cross(196, 72 + 40 * k, CORAL, 9)) for j, k in enumerate([1, 0, 3])),
    pop(c + .3, pill(28, 228, 168, 28, "kernel ends it", CORAL, CORAL, INK, 14)),
    fade(e, rect(228, 56, 120, 112, P, 14, LIME, 3) + bold(288, 80, "separate", 13, LIME) + bold(288, 98, "process", 13, LIME)
         + thread_line(250, 128, LIME, 62) + txt(288, 156, "own memory", 12, MUT)),
    pop(e + .7, tick(288, 190, LIME)),
    fade(e + .9, txt(288, 222, "keeps running", 13, LIME, weight=600)),
])

# ---------------------------------------------------------------- 15 clock
a = T(15, "Asking the time", 0.2)
b = T(15, "kernel usually puts the answer", 3.5)
c = T(15, "read it directly", 6.0)
d = T(15, "ordinary function call", 8.0)
e = T(15, "with no trip", 9.5)
f = T(15, "Measure before", 11.0)
figs["Clock"] = "\n".join([
    fade(.1, counter()),
    prog("N1", None, LIME, 14, 92, 76, 84),
    fade(.2, clerk(232, 108, LW)),
    fade(a, txt(52, 132, "what time", 12, LW) + txt(52, 150, "is it?", 12, LW)),
    fade(a + .7, out(b, drawn("M94 116 H168", a + .7, MUT, 3) + txt(132, 106, "a trip?", 12, MUT))),
    # the clerk leaves the time on a board the program can read
    fade(b, rect(96, 182, 74, 50, LIME, 8) + txt(133, 200, "time", 12, G)),
    move(b, 92, -40, bold(133, 222, "12:00", 17, G, code=True)),
    drawn("M52 180 C 52 212, 68 214, 90 210", c, LIME, 3), pop(c + .5, head_r(96, 210, LIME)),
    fade(c, txt(133, 250, "readable", 12, MUT)),
    pop(d, pill(14, 52, 138, 28, "function call", P, LIME, LIME, 13)),
    pop(e, cross(178, 116, CORAL, 14, 5)),
    fade(e + .3, txt(252, 200, "no trip", 14, LIME, weight=600)),
    caption("measure before you blame", f, LIME, 286),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        assert "{" not in body and "}" not in body, name
        fh.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}; manifest: {bool(CARDS)}")
