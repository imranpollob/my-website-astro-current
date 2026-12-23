"""Generate the os-event-loops short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-event-loops/figures.py src/components/shorts/figures/os-event-loops
Every count and size comes from sims/*.out (compared by check.py), which also read the saved
measurement in measured/threads.txt. Animation timings come from the narration's word timings in
public/shorts/os-event-loops/audio/manifest.json; without it, placeholders are used.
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
SLUG = "os-event-loops"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def sim(name):
    return {l.split()[0]: l.split()[1:] for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l}


COST, LOOP, STALL, KERNEL = sim("cost.out"), sim("loop.out"), sim("stall.out"), sim("kernel.out")
THREADS = int(COST["threads"][0])
VIRT_GB, REAL_MB = int(COST["virtual_gb"][0]), int(COST["real_mb"][0])
USER_MB, KERN_MB = int(COST["resident_mb"][0]), int(COST["kernel_stack_mb"][0])
WATCH_MB = float(COST["watch_list_mb"][0])
CONNS = int(LOOP["connections"][0])
MESSAGES, SECONDS = int(LOOP["messages"][0]), int(LOOP["messages"][2])
ASLEEP = float(LOOP["asleep_percent"][0])
ASKS, FOUND = int(LOOP["one_round_asks"][0]), int(LOOP["one_round_asks"][2])
SLOW_MS, STUCK = int(STALL["slow_job_ms"][0]), int(STALL["waited_over_1ms"][0])
RATE = int(STALL["messages_per_second"][0])
HALF_KB = int(KERNEL["edge_triggered"][-1]) // 1024          # bytes left unread after the first read
assert THREADS == CONNS == _toy.CONNS and FOUND == _toy.HOOK_TALKERS == 3

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


TITLE_WORDS = {2: 6, 4: 7, 5: 5, 6: 5, 7: 8, 8: 6, 9: 5, 10: 3, 11: 5, 12: 5, 13: 8, 14: 5, 15: 7, 16: 6}


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return fallback
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    for i in range(TITLE_WORDS.get(card, 0), len(words) - len(ph) + 1):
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


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-9 -5 v10 z" fill="{color}"/>'


def head_l(x, y, color):
    return f'<path d="M{x:g} {y:g} l9 -5 v10 z" fill="{color}"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def head_u(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 9 h10 z" fill="{color}"/>'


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
    """A thread: a smaller worker (waiter) with a bow tie, head at (x, y)."""
    return (circle(x, y, 8, color)
            + f'<path d="M{x - 14:g} {y + 30:g} v-8 a14 13 0 0 1 28 0 v8 z" fill="{color}"/>'
            + f'<path d="M{x - 6:g} {y + 11:g} l6 4 l6 -4 v8 l-6 -4 l-6 4 z" fill="{G}"/>')


def phone(x, y, color=MUT, s=1.0):
    """A client: a small phone, top left at (x, y)."""
    return (rect(x, y, 16 * s, 26 * s, P, 4 * s, color, 1.8) + rect(x + 4 * s, y + 5 * s, 8 * s, 12 * s, color, 1)
            + circle(x + 8 * s, y + 22 * s, 1.5 * s, color))


def waves(x, y, color=LIME):
    """Ringing arcs above a point."""
    return path(f"M{x - 6:g} {y - 4:g} a9 9 0 0 1 12 0 M{x - 11:g} {y - 9:g} a16 16 0 0 1 22 0", color, 2)


def zz(x, y, color=MUT):
    return txt(x, y, "z", 13, color, weight=600) + txt(x + 9, y - 8, "z", 15, color, weight=600)


def shelf(x, y, w=64, h=86, label="disk"):
    s = rect(x, y, w, h, P, 6, MID)
    for i in range(3):
        yy = y + 8 + i * 24
        s += "".join(rect(x + 8 + j * 13, yy, 10, 17, MUT, 2) for j in range(4))
        s += path(f"M{x + 5:g} {yy + 19:g} h{w - 10:g}", LW, 2)
    return s + bold(x + w / 2, y + h + 16, label, 13, MUT)


# ---------- the connection board, the same picture on several cards ----------
COLS, ROWS = 12, 5
READY = (14, 31, 52)          # the three with news (positions on the drawn board)


def lamp_xy(i, x0, y0, dx, dy):
    return x0 + (i % COLS) * dx, y0 + (i // COLS) * dy


def board(x0, y0, dx=17, dy=17, r=5.5, color=MID, stroke=MUT):
    s = ""
    for i in range(COLS * ROWS):
        x, y = lamp_xy(i, x0, y0, dx, dy)
        s += circle(x, y, r, color, stroke, 1)
    return s


def lit(i, x0, y0, dx=17, dy=17, r=6.5, color=LIME):
    x, y = lamp_xy(i, x0, y0, dx, dy)
    return circle(x, y, r + 3.5, "none", color, 1.5) + circle(x, y, r, color)


figs = {}

# ---------------------------------------------------------------- 1 cover
X0, Y0, DX, DY = 92.5, 58, 21, 24
figs["Cover"] = "\n".join([
    rect(78, 34, 260, 148, P, 14, MID),
    board(X0, Y0, DX, DY, 7),
    "".join(pop(.5 + k * .35, lit(i, X0, Y0, DX, DY, 7)) for k, i in enumerate(READY)),
    fade(.2, worker(38, 92, LIME)),
    fade(.3, txt(38, 144, "1 thread", 13, LIME, weight=600)),
    drawn("M56 100 H72", 1.4, LIME, 3), pop(1.8, head_r(78, 100, LIME)),
    fade(.3, txt(208, 206, f"{CONNS:,} connections", 17, LW, weight=600)),
    fade(.6, txt(208, 226, "a few have news", 13, MUT)),
    fade(.4, clerk(70, 238, LW)),
    fade(.4, txt(204, 268, "the kernel keeps the list", 14, LIME, weight=600)),
])

# ---------------------------------------------------------------- 2 quiet lines
a = T(2, "ten thousand open", 1.0)
b = T(2, "waiting to hear", 4.0)
c = T(2, "only three", 6.5)
d = T(2, "Who does the listening", 9.0)
PX, PY, PDX, PDY = 20, 46, 33, 42
spots = [(PX + col * PDX, PY + row * PDY) for row in range(4) for col in range(10)]
talk = (3, 17, 34)
figs["QuietLines"] = "\n".join([
    fade(.2, "".join(phone(x, y, MUT) for x, y in spots)),
    fade(a, txt(180, 24, f"gateway: {CONNS:,} open connections", 14, LW, weight=600)),
    fade(b, txt(180, 226, "each one is waiting for a new block", 13, MUT)),
    "".join(pop(c + k * .3, phone(*spots[i], LIME) + waves(spots[i][0] + 8, spots[i][1] - 1)) for k, i in enumerate(talk)),
    fade(c + .9, txt(180, 248, f"{FOUND} talking, the rest silent", 14, LIME, weight=600)),
    pop(d, pill(108, 260, 144, 30, "who listens?", CORAL, CORAL, INK, 15)),
])

# ---------------------------------------------------------------- 4 a blocking read
a = T(4, "Think of a waiter", 0.3)
b = T(4, "Until it rings", 3.0)
c = T(4, "A plain read", 5.5)
d = T(4, "sleeps until bytes", 8.0)
e = T(4, "uses no core", 11.0)
f = T(4, "still there", 13.0)
figs["WaitingCall"] = "\n".join([
    fade(a, worker(66, 98, LW) + txt(66, 150, "thread", 13, LW, weight=600)),
    fade(a + .3, phone(112, 100, MUT, 1.6)),
    fade(b, txt(126, 164, "silent", 12, MUT)),
    fade(c, rect(236, 56, 10, 130, LW, 4) + clerk(294, 92, LW) + txt(294, 154, "kernel", 13, MUT)
         + txt(241, 44, "counter", 12, MUT)),
    fade(c + .3, pill(128, 56, 88, 28, "read()", P, LIME, LIME, 14, True)),
    drawn("M148 116 H228", c + .7, LIME, 3), pop(c + 1.2, head_r(234, 116, LIME)),
    pop(d, zz(80, 84, LW)),
    fade(d + .4, txt(186, 142, "no bytes yet,", 12, CORAL) + txt(186, 158, "so it sleeps", 12, CORAL)),
    fade(e, rect(30, 206, 140, 44, P, 10, MID) + bold(100, 225, "CPU core", 13) + txt(100, 242, "free for others", 12, LIME)),
    fade(f, rect(190, 206, 140, 44, P, 10, CORAL) + bold(260, 225, "the thread", 13) + txt(260, 242, "still exists", 12, CORAL)),
    caption("waiting, and doing nothing", f + .8, MUT, 282, 13),
])

# ---------------------------------------------------------------- 5 one thread each
a = T(5, "gives each connection", 1.0)
b = T(5, "Read, answer, read again", 3.5)
c = T(5, "ten thousand waiters", 9.0)
d = T(5, "standing still", 10.5)
cells = [(18 + col * 55, 66 + row * 58) for row in range(3) for col in range(6)]
figs["OneEach"] = "\n".join([
    "".join(fade(a + i * .06, rect(x, y, 49, 54, P, 8, MID) + phone(x + 5, y + 21, MUT) + worker(x + 35, y + 21, LW))
            for i, (x, y) in enumerate(cells)),
    fade(b, pill(40, 18, 76, 30, "read", P, LIME, LW, 13, True)),
    fade(b + .5, head_r(140, 33, LIME) + path("M120 33 H134", LIME, 3) + pill(142, 18, 76, 30, "answer", P, LIME, LW, 13, True)),
    fade(b + 1.0, head_r(242, 33, LIME) + path("M222 33 H236", LIME, 3) + pill(244, 18, 76, 30, "again", P, LIME, LW, 13, True)),
    "".join(pop(d + (i % 5) * .12, zz(x + 8, y + 16, CORAL)) for i, (x, y) in enumerate(cells) if i not in (4, 13)),
    fade(c, txt(180, 254, f"{CONNS:,} connections", 15, LW, weight=600)),
    fade(c + .4, txt(180, 276, f"{THREADS:,} threads, nearly all asleep", 15, CORAL, weight=600)),
])

# ---------------------------------------------------------------- 6 thread cost
a = T(6, "ten thousand idle", 1.0)
b = T(6, "reserved about eighty", 3.0)
c = T(6, "reserved is not used", 6.5)
d = T(6, "The real cost", 8.5)
e = T(6, "A later part", 12.0)
figs["ThreadCost"] = "\n".join([
    fade(a, txt(180, 24, f"{THREADS:,} threads, all waiting", 14, LW, weight=600)),
    fade(b, rect(20, 40, 320, 92, "none", 12, MUT, 2, True) + txt(36, 66, "addresses reserved", 13, MUT, "start")
         + txt(324, 70, f"≈ {VIRT_GB} GB", 22, LW, "end", weight=600)),
    fade(c, txt(36, 100, "mostly never touched,", 13, MUT, "start") + txt(36, 118, "so not real memory", 13, MUT, "start")),
    fade(d, txt(180, 158, f"memory really used ≈ {REAL_MB} MB", 16, CORAL, weight=600)),
    fade(d + .4, g("grow", d + .4, rect(20, 170, 320 * USER_MB / REAL_MB, 30, CORAL, 6))),
    fade(d + 1.0, g("grow", d + 1.0, rect(20 + 320 * USER_MB / REAL_MB + 3, 170, 320 * KERN_MB / REAL_MB - 3, 30, LW, 6))),
    fade(d + 1.4, txt(20, 220, f"their stacks {USER_MB} MB", 13, CORAL, "start")
         + txt(340, 220, f"kernel's own {KERN_MB} MB", 13, LW, "end")),
    fade(e, pill(70, 236, 220, 28, "switching: a later part", P, MID, MUT, 13)),
    caption("measured on one machine", d + 1.8, MUT, 288, 12),
])

# ---------------------------------------------------------------- 7 ask around
a = T(7, "non blocking", 1.0)
b = T(7, "returns at once", 3.5)
c = T(7, "going round", 6.0)
d = T(7, "burns a core", 8.5)
e = T(7, "one round is", 10.0)
f = T(7, "three messages", 12.5)
X0, Y0, DX, DY = 86.5, 116, 17, 17
step = max(0.03, min(0.06, (e + 1.0 - c) / (COLS * ROWS)))
sweep_marks = ""
for i in range(COLS * ROWS):
    x, y = lamp_xy(i, X0, Y0, DX, DY)
    mark = circle(x, y, 6.5, LIME) if i in READY else circle(x, y, 5.5, "none", CORAL, 2)
    sweep_marks += pop(c + i * step, mark)
figs["AskAround"] = "\n".join([
    fade(.2, board(X0, Y0, DX, DY)),
    fade(.3, worker(38, 120, LW) + txt(38, 172, "thread", 13, LW)),
    fade(a, txt(180, 24, "non-blocking: a read never waits", 14, LW, weight=600)),
    fade(b, pill(40, 40, 104, 28, "read()?", P, LIME, LW, 13, True)),
    drawn("M148 54 H184", b + .4, LIME, 3), pop(b + .8, head_r(190, 54, LIME)),
    fade(b + .8, pill(194, 40, 126, 28, "nothing yet", P, CORAL, CORAL, 13)),
    fade(c, txt(180, 100, "ask every one, round and round", 13, MUT)),
    sweep_marks,
    fade(d, pill(292, 130, 60, 44, "core", CORAL, CORAL, INK, 14) + txt(322, 190, "100% busy", 12, CORAL, weight=600)),
    fade(e, txt(180, 226, f"1 round = {ASKS:,} asks", 17, LW, weight=600)),
    fade(f, txt(180, 250, f"to find {FOUND} messages", 17, LIME, weight=600)),
    caption("toy model · 60 of the connections drawn", f + .5, MUT, 286, 12),
])

# ---------------------------------------------------------------- 8 the two lists
a = T(8, "called epoll", 1.0)
b = T(8, "once which connections", 3.5)
c = T(8, "file descriptor", 7.0)
d = T(8, "keeps that list", 9.0)
e = T(8, "second short list", 10.5)
fds = list(range(4, 4 + 36))
cells = "".join(rect(104 + (i % 9) * 26.5, 68 + (i // 9) * 25, 23, 20, G, 4, MID, 1.5)
                + txt(115.5 + (i % 9) * 26.5, 82.5 + (i // 9) * 25, str(n), 12, LW, code=True)
                for i, n in enumerate(fds))
figs["TwoLists"] = "\n".join([
    fade(.2, clerk(44, 66, LW) + txt(44, 130, "kernel", 13, MUT)),
    fade(a, pill(10, 14, 88, 28, "epoll", LIME, LIME, G, 15)),
    fade(b, rect(96, 36, 254, 152, P, 12, MUT) + txt(108, 56, "watch list", 13, LW, "start", weight=600)),
    fade(b + .4, cells + txt(223, 182, f"… and so on, {CONNS:,} in all", 12, MUT)),
    pop(c, pill(226, 41, 114, 22, "file descriptors", G, LIME, LIME, 12)),
    fade(d, txt(44, 164, "told once,", 12, LIME) + txt(44, 180, "kept here", 12, LIME)),
    fade(e, rect(96, 202, 254, 58, P, 12, LIME) + txt(108, 221, "ready list", 13, LIME, "start", weight=600)
         + txt(223, 246, "only those with news", 13, MUT)),
    caption(f"≈ {_toy.EPOLL_BYTES} B each in the kernel, ≈ {WATCH_MB} MB in all", e + .8, MUT, 286, 12),
])

# ---------------------------------------------------------------- 9 who is ready
a = T(9, "epoll wait", 1.0)
b = T(9, "If it is empty", 3.5)
c = T(9, "When bytes arrive", 5.5)
d = T(9, "wakes it with only", 7.5)
e = T(9, "An older call", 10.0)
X0, Y0, DX, DY = 135.5, 42, 17, 17
ready_box = [(150 + k * 44, 154) for k in range(3)]
moves = ""
for k, i in enumerate(READY):
    x, y = lamp_xy(i, X0, Y0, DX, DY)
    bx, by = ready_box[k]
    moves += move(c + .7 + k * .15, x - bx, y - by, circle(bx, by, 9, LIME))
figs["WhoReady"] = "\n".join([
    fade(.2, rect(122, 26, 216, 100, P, 12, MID) + board(X0, Y0, DX, DY)),
    fade(.2, rect(122, 136, 216, 36, P, 10, LIME) + txt(314, 159, "ready", 13, LIME)),
    fade(.2, worker(40, 56, LW) + txt(40, 108, "thread", 13, LW)),
    fade(a, pill(8, 122, 100, 28, "epoll_wait", P, LIME, LW, 13, True)),
    drawn("M70 148 C 70 166, 100 162, 116 156", a + .4, LIME, 2.5), pop(a + .8, head_r(122, 154, LIME)),
    during(b, c + .6, zz(56, 42, LW) + txt(222, 159, "empty: sleep", 12, MUT)),
    "".join(pop(c + k * .15, lit(i, X0, Y0, DX, DY)) for k, i in enumerate(READY)),
    moves,
    fade(d, path("M122 170 C 80 196, 40 186, 40 164", LIME, 2.5) + head_u(40, 154, LIME)
         + txt(116, 192, f"awake, with just these {FOUND}", 13, LIME, "start", weight=600)),
    fade(e, rect(14, 208, 332, 56, P, 10, CORAL) + txt(26, 228, "older: select()", 13, CORAL, "start", True, 600)),
    "".join(fade(e + .5 + i * .03, circle(30 + i * 9.6, 248, 3.5, MUT)) for i in range(33)),
    fade(e + 1.5, txt(334, 228, "the whole list, every time", 12, MUT, "end")),
])

# ---------------------------------------------------------------- 10 the event loop
a = T(10, "event loop", 0.5)
b = T(10, "Wait until something", 2.0)
c = T(10, "Do a little work", 4.0)
d = T(10, "Then wait again", 6.5)
e = T(10, "In our toy run", 8.0)
f = T(10, "slept ninety nine", 12.5)
figs["EventLoop"] = "\n".join([
    fade(a, path("M236 48 C 290 62, 300 100, 290 122", MID, 4) + path("M236 150 C 200 170, 160 170, 124 150", MID, 4)
         + path("M70 122 C 60 100, 70 62, 124 48", MID, 4)),
    fade(a, head_d(290, 128, MID) + head_l(118, 147, MID) + head_r(130, 46, MID)),
    fade(a, worker(180, 76, LW) + txt(180, 128, "1 thread", 13, LW, weight=600)),
    fade(b, pill(128, 26, 104, 36, "wait", P, LIME, LW, 15)),
    fade(c, pill(246, 130, 100, 36, "handle", P, LIME, LW, 15) + txt(296, 184, "the ready ones", 12, MUT)),
    fade(d, pill(14, 130, 100, 36, "repeat", P, LIME, LW, 15)),
    during(b + .2, c, circle(128, 44, 8, LIME)),
    during(c, d, circle(346, 148, 8, LIME)),
    fade(d, g("move", d + .1, circle(128, 26, 8, LIME), ";--dx:-114px;--dy:104px")),
    fade(e, txt(20, 210, f"{SECONDS} toy seconds, {MESSAGES} messages", 13, MUT, "start") + rect(20, 220, 320, 26, P, 6, MID)),
    "".join(fade(e + .5 + i * .05, rect(26 + i * 10.3 + (i * 7 % 5), 224, 2, 18, LIME, 1)) for i in range(30)),
    fade(f, txt(180, 270, f"asleep {ASLEEP:.1f}% of the time", 17, LIME, weight=600)),
    fade(f + .5, txt(180, 290, f"{CONNS:,} connections, one loop", 12, MUT)),
])

# ---------------------------------------------------------------- 11 a new block
a = T(11, "one more connection", 2.0)
b = T(11, "A block arrives", 4.0)
c = T(11, "loop wakes", 5.5)
d = T(11, "reads the block once", 7.0)
e = T(11, "writes it to every", 9.0)
f = T(11, "Alice and Bob", 10.5)
h = T(11, "The System Design", 12.0)
subs = [(286, 24 + i * 41) for i in range(6)]
names = {1: "Alice", 4: "Bob"}


def block(x, y, s=18):
    return rect(x, y, s, s, LIME, 4) + path(f"M{x + 4:g} {y + 7:g} h{s - 8:g} M{x + 4:g} {y + s - 6:g} h{s - 8:g}", G, 1.8)


figs["NewBlock"] = "\n".join([
    fade(.2, rect(12, 108, 56, 56, P, 10, LW) + bold(40, 141, "N1", 16) + txt(40, 182, "node", 13, MUT)),
    fade(.2, rect(108, 70, 118, 136, P, 14, MID) + txt(167, 92, "gateway", 13, LW, weight=600)
         + worker(167, 118, LW) + txt(167, 168, "loop", 13, MUT)),
    fade(a, path("M70 136 H108", MUT, 2.5) + circle(108, 136, 6, G, MUT)),
    fade(a + .4, txt(60, 208, "one more", 12, MUT) + txt(60, 224, "on the list", 12, MUT)),
    out(d + .2, move(b, -78, 0, block(92, 112))),
    pop(c, circle(108, 136, 9, LIME) + waves(108, 122)),
    fade(d, g("move", d + .1, block(158, 180), ";--dx:-66px;--dy:-68px") + txt(167, 224, "read once", 13, LIME, weight=600)),
    "".join(fade(.2, phone(x, y, MUT) + (txt(x + 22, y + 18, names[i], 12, LW, "start", weight=600) if i in names else ""))
            for i, (x, y) in enumerate(subs)),
    "".join(drawn(f"M226 138 C 252 138, 252 {y + 13}, 268 {y + 13}", e + i * .15, LIME, 2)
            + fade(e + .35 + i * .15, g("move", e + .4 + i * .15, block(262, y + 5, 14), f";--dx:{-40:g}px;--dy:{138 - y - 12:g}px"))
            for i, (x, y) in enumerate(subs)),
    pop(f, rect(281, 62, 68, 32, "none", 8, LIME) + rect(281, 185, 68, 32, "none", 8, LIME)),
    fade(h, txt(180, 268, "one read in, many writes out", 14, LIME, weight=600)),
    fade(h + .3, txt(180, 290, f"6 of {CONNS:,} drawn", 12, MUT)),
])

# ---------------------------------------------------------------- 12 a full buffer
a = T(12, "Bobs phone", 0.3)
b = T(12, "send buffer for him", 3.0)
c = T(12, "takes only part", 6.0)
d = T(12, "keeps the rest", 7.5)
e = T(12, "asks to hear", 9.0)
f = T(12, "moves on", 11.0)


def buf(x, y, filled, color):
    s = rect(x, y, 124, 30, P, 6, MUT)
    for i in range(6):
        if i < filled:
            s += rect(x + 5 + i * 19.5, y + 5, 16, 20, color, 3)
    return s


def seg(x, y, color=LIME):
    return rect(x, y, 16, 20, color, 3)


figs["FullBuffer"] = "\n".join([
    fade(.2, worker(36, 116, LW) + txt(36, 168, "loop", 13, LW)),
    fade(.2, txt(206, 36, "kernel send buffers", 13, MUT)),
    fade(.2, txt(144, 68, "Alice", 13, LW, "start", weight=600) + buf(144, 76, 1, MUT) + phone(304, 74, LIME, 1.2)),
    fade(a, txt(144, 144, "Bob", 13, LW, "start", weight=600) + phone(304, 150, CORAL, 1.2) + txt(314, 196, "weak signal", 12, CORAL)),
    fade(.2, buf(144, 152, 0, MUT)),
    fade(b, "".join(seg(149 + i * 19.5, 157, MUT) for i in range(4))),
    "".join(move(c + i * .12, -154 + i * 2, -30, seg(227 + i * 19.5, 157)) for i in range(2)),
    fade(c + .8, txt(206, 200, "2 pieces fit", 12, LIME)),
    fade(d, rect(70, 214, 92, 42, P, 8, CORAL) + txt(116, 272, "kept for later", 12, CORAL)),
    "".join(move(d + .1 + i * .12, 10 + i * 2, -90, seg(80 + i * 19.5, 225, CORAL)) for i in range(4)),
    pop(e, pill(178, 218, 168, 34, "tell me when room", P, LIME, LIME, 13)),
    drawn("M36 110 C 36 56, 90 86, 134 90", f, LIME, 3), pop(f + .5, head_r(142, 91, LIME)),
    fade(f + .4, txt(66, 46, "on to the", 12, LIME) + txt(66, 62, "next one", 12, LIME)),
])

# ---------------------------------------------------------------- 13 go and tokio
a = T(13, "a goroutine reads", 1.0)
b = T(13, "socket is non blocking", 4.5)
c = T(13, "Go parks", 6.5)
d = T(13, "Epoll says", 8.0)
e = T(13, "carries on", 10.0)
f = T(13, "Tokio does", 11.5)
figs["ParkedTasks"] = "\n".join([
    fade(.2, rect(10, 14, 220, 84, P, 10, MID) + "".join(circle(24 + i * 11, 26, 3.5, MID) for i in range(3))
         + txt(22, 52, "// your goroutine", 12, MUT, "start", True)),
    fade(a, txt(22, 74, "n, err := conn.Read(buf)", 13, LW, "start", True)),
    fade(a + .6, txt(282, 46, "looks like", 13, MUT) + txt(282, 64, "it just waits", 13, MUT)),
    fade(b, pill(10, 112, 196, 30, "read: nothing yet", P, CORAL, CORAL, 13)),
    fade(.3, rect(10, 164, 340, 76, P, 12, LIME) + txt(22, 182, "the runtime's epoll list", 13, LIME, "start", weight=600)),
    "".join(fade(.4, circle(34 + i * 24, 220, 6, MID, MUT, 1)) for i in range(5)),
    fade(c, g("move", c + .2, pill(150, 204, 92, 30, "goroutine", G, MUT, LW, 13), ";--dx:-60px;--dy:-132px")),
    during(c + .9, e - .3, txt(282, 112, "parked: the", 12, MUT) + txt(282, 128, "thread is free", 12, MUT)),
    pop(d, circle(130, 220, 9, LIME) + waves(130, 207)),
    fade(e, path("M196 204 C 196 172, 262 180, 262 150", LIME, 2.5) + head_u(262, 141, LIME)),
    fade(e, pill(214, 108, 132, 30, "carries on ✓", LIME, LIME, G, 13)),
    fade(f, pill(252, 204, 90, 30, "task", G, LIME, LIME, 13)),
    fade(f + .3, txt(180, 264, "tokio: async tasks on the same idea", 14, LIME, weight=600)),
    caption("Go and Rust shorts show the code", f + 1.0, MUT, 288, 12),
])

# ---------------------------------------------------------------- 14 one slow job
a = T(14, "one pair of hands", 1.0)
b = T(14, "Say one request", 2.5)
c = T(14, "Nothing else is read", 5.5)
d = T(14, "about two hundred messages", 8.0)
e = T(14, "Hand slow work", 10.0)
queue = ""
for i in range(24):
    queue += fade(c + i * .1, rect(166 - (i % 12) * 13, 104 + (i // 12) * 20, 10, 16, LW, 2))
figs["SlowJob"] = "\n".join([
    fade(a, worker(316, 52, LW) + txt(316, 104, "the loop", 13, LW)),
    fade(.2, "".join(rect(20 + i * 13, 62, 10, 16, LIME, 2) for i in range(8)) + txt(20, 40, "handled, one by one", 12, MUT, "start")),
    out(e + .4, fade(b, rect(130, 52, 164, 36, CORAL, 8) + txt(212, 75, f"one job: {SLOW_MS} ms", 14, INK, weight=600))),
    out(e - .2, queue),
    fade(d, out(e - .2, txt(96, 162, f"{STUCK} messages waited", 14, CORAL, weight=600))),
    fade(e, rect(20, 190, 320, 68, P, 12, MID) + worker(48, 204, LIME) + txt(48, 254, "helper", 12, MUT)),
    fade(e + .4, g("move", e + .5, rect(92, 204, 164, 36, CORAL, 8) + txt(174, 227, f"one job: {SLOW_MS} ms", 14, INK, weight=600), ";--dx:38px;--dy:-152px")),
    "".join(fade(e + 1.0 + i * .06, rect(124 + i * 13, 62, 10, 16, LIME, 2)) for i in range(12)),
    fade(e + 1.6, txt(96, 140, "the loop keeps going ✓", 14, LIME, weight=600)),
    caption(f"toy model · {RATE:,} messages a second", e + 1.8, MUT, 286, 12),
])

# ---------------------------------------------------------------- 15 disk files
a = T(15, "takes sockets", 0.5)
b = T(15, "refuses ordinary files", 2.0)
c = T(15, "no ready signal", 4.5)
d = T(15, "not in the page cache", 6.5)
e = T(15, "thread just stops", 9.0)
f = T(15, "page fault", 10.5)
h = T(15, "other threads", 13.0)
figs["DiskStall"] = "\n".join([
    fade(.2, rect(12, 30, 190, 112, P, 12, LIME) + txt(24, 50, "watch list", 13, LIME, "start", weight=600)),
    "".join(fade(a + i * .15, pill(22, 60 + i * 26, 92, 21, "socket", G, MID, LW, 12) + tick(136, 71 + i * 26, LIME, 3)) for i in range(3)),
    fade(b, g("shake", b + .6, pill(224, 56, 92, 30, "a file", P, CORAL, CORAL, 13))),
    pop(b + .6, cross(336, 71)),
    fade(b + 1.0, txt(280, 108, "refused:", 13, CORAL, weight=600) + txt(280, 126, "EPERM", 13, CORAL, code=True)),
    fade(.3, shelf(276, 164, 64, 82, "disk")),
    fade(.3, worker(52, 182, LW) + txt(52, 234, "loop thread", 13, LW)),
    fade(c, pill(100, 176, 78, 28, "read file", P, LW, LW, 12)),
    drawn("M180 190 H264", d, CORAL, 3), pop(d + .5, head_r(272, 190, CORAL)),
    fade(d + .5, txt(222, 214, "not cached:", 12, MUT) + txt(222, 230, "go to disk", 12, MUT)),
    pop(e, zz(66, 168, CORAL)),
    fade(e + .3, txt(140, 252, "stuck, and so is everyone", 13, CORAL, weight=600)),
    fade(f, txt(140, 269, "a page fault does this too", 12, MUT)),
    caption("disk work goes to other threads", h, LIME, 290, 13),
])

# ---------------------------------------------------------------- 16 edge triggered
a = T(16, "By default", 0.3)
b = T(16, "edge triggered mode", 3.0)
c = T(16, "Two kilobytes land", 6.0)
d = T(16, "you read one", 7.5)
e = T(16, "may never mention", 9.0)
f = T(16, "read until", 11.5)


def half(x, color):
    return rect(x, 112, 122, 40, color, 6) + txt(x + 61, 137, f"{HALF_KB} KB", 15, G if color != CORAL else INK, weight=600)


figs["EdgeTrap"] = "\n".join([
    fade(a, rect(12, 16, 162, 54, P, 10, LIME) + bold(93, 37, "default", 14, LIME) + txt(93, 57, "keeps reminding", 13, LW)),
    fade(b, rect(186, 16, 162, 54, P, 10, CORAL) + bold(267, 37, "edge triggered", 14, CORAL) + txt(267, 57, "only on new bytes", 13, LW)),
    fade(.3, rect(48, 106, 264, 52, P, 10, MUT) + txt(180, 96, "this socket's bytes, in the kernel", 13, MUT)),
    fade(c, out(d + .6, half(54, LIME))),
    fade(c + .25, out(f + .8, half(184, LIME))),
    fade(d, txt(115, 178, "read ✓", 13, LIME, weight=600)),
    fade(e, out(f + .8, rect(184, 112, 122, 40, CORAL, 6) + txt(245, 137, f"{HALF_KB} KB", 15, INK, weight=600) + txt(245, 178, "left behind", 13, CORAL, weight=600))),
    fade(e + .4, out(f, pill(92, 194, 176, 32, "next wait: silence", P, CORAL, CORAL, 14) + zz(286, 204, CORAL))),
    fade(f, pill(72, 194, 216, 32, "read until nothing yet", LIME, LIME, G, 14)),
    fade(f + 1.1, txt(180, 137, "empty", 15, LIME, weight=600) + tick(180, 250, LIME)),
    caption("in edge mode, drain it first", f + 1.4, LIME, 288, 14),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(svg + "\n")
print(f"wrote {len(figs)} figures; timings from {'manifest' if CARDS else 'placeholders'}")
