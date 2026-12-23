"""Generate the os-threads short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-threads/figures.py src/components/shorts/figures/os-threads
Every number comes from the toy scheduler in sims/ (imported or read from the .out files that
check.py compares) and from the saved measurements in measured/. Animation timings come from the
narration's word timings in public/shorts/os-threads/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _sched  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-threads"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def lines(name):
    return [l.split() for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l]


def table(name, key):
    return {int(l[1]): float(l[l.index(key) + 1]) for l in lines(name) if l[0] == "threads"}


TIME = table("scaling.out", "time")
SPEED = table("scaling.out", "speedup")
WAITING = table("waiting.out", "speedup")
TINY = table("tiny.out", "one_at_a_time")
TINY_B = {int(l[1]): float(l[l.index("32") + 1]) for l in lines("tiny.out") if l[0] == "threads"}
VISITS = [l for l in lines("tiny.out") if l[0] == "lock_visits"][0]
VISITS, VISITS_B = int(VISITS[1]), int(VISITS[3])
MEAS = {int(l[2]): float(l[4]) for l in lines("measured.out") if l[0] == "signatures"}
HOT = {int(l[2]): float(l[4]) for l in lines("measured.out") if l[0] == "tiny"}
CORES = _sched.CORES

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


# ---------- the shared pictures ----------
XS = [51, 137, 223, 309]           # the four cores, the same places on every card


def envelope(x, y, w=26, h=18, fill=LW, ink=G):
    """A signature to check."""
    return (rect(x, y, w, h, fill, 3)
            + path(f"M{x + 3:g} {y + 4:g} l{w / 2 - 3:g} {h / 2 - 3:g} l{w / 2 - 3:g} {-(h / 2 - 3):g}", ink, 1.6))


def ticket(x, y, s, fill=LIME, ink=G, w=34, h=22):
    """A thread, as a numbered ticket."""
    return rect(x, y, w, h, fill, 6) + bold(x + w / 2, y + h / 2 + 5, s, 13, ink)


def desk(x, y, w=68):
    return rect(x - w / 2, y, w, 10, MID, 4) + path(f"M{x - w / 2 + 8:g} {y + 10:g} v14 M{x + w / 2 - 8:g} {y + 10:g} v14", MID, 4)


def core(x, y, label=None, color=LW):
    s = worker(x, y, color)
    if label:
        s += txt(x, y + 46, label, 12, MUT)
    return s


def padlock(x, y, color=LIME):
    """A lock, 22 by 26, top-left at (x, y)."""
    return (f'<path d="M{x + 5:g} {y + 12:g} v-4 a6 7 0 0 1 12 0 v4" fill="none" stroke="{color}" stroke-width="3"/>'
            + rect(x, y + 11, 22, 16, color, 3) + circle(x + 11, y + 19, 2.6, G))


def bar(x, y, w, h, fill, d=None):
    if d is None:
        return rect(x, y, w, h, fill, 4)
    return fade(d, g("grow", d, rect(x, y, w, h, fill, 4)))


FIGS = {}


def figure(name):
    def keep(fn):
        FIGS[name] = fn
        return fn
    return keep


# ---------- cards ----------
@figure("Cover")
def cover():
    s = ""
    # the crowd of threads waiting for the four cores
    n = 0
    for row in range(4):
        for col in range(9):
            n += 1
            x, y = 14 + col * 38 + (row % 2) * 8, 14 + row * 30
            s += pop(0.1 + n * 0.02, ticket(x, y, f"T{n + 4}", MID if row else MUT, LW if row else G, 30, 22))
    for i, x in enumerate(XS):
        s += fade(0.1, desk(x, 218) + core(x, 188) + ticket(x - 17, 160, f"T{i + 1}"))
    s += fade(1.2, "".join(path(f"M{x - 34:g} 140 H{x + 34:g}", CORAL, 3, True) for x in XS))
    assert n + len(XS) == 40
    s += caption("4 cores, 40 threads", 1.4, LIME, 272, 16)
    return s


@figure("Puzzle")
def puzzle():
    t_four = T(2, "four checking threads", 5)
    t_forty = T(2, "raises that", 5)
    t_long = T(2, "takes longer", 9)
    t_why = T(2, "Why", 11)
    s = bold(180, 24, "N1 checks a block's signatures", 15)
    for i, x in enumerate(XS):
        s += fade(0.3 + i * 0.1, core(x, 52) + envelope(x - 13, 92))
    k = 230 / TIME[40]
    s += fade(t_four + 0.6, bold(10, 152, "4 threads", 14, LW, "start"))
    s += bar(100, 138, TIME[4] * k, 20, LIME, t_four + 0.6)
    s += fade(t_forty, bold(10, 196, "40 threads", 14, LW, "start"))
    s += bar(100, 182, TIME[40] * k, 20, CORAL, t_long)
    s += fade(t_forty, txt(100, 222, "hoped: ten times faster", 12, MUT, "start"))
    s += fade(t_long, path(f"M{100 + TIME[4] * k:g} 134 V208", LW, 2, True))
    s += fade(t_long, txt(345, 222, "slower", 13, CORAL, "end", weight=600))
    s += pop(t_why, bold(180, 258, "Why?", 22, CORAL))
    s += fade(t_long, txt(180, 286, "toy model: time to finish the block", 12, MUT))
    return s


@figure("Desks")
def desks():
    t_one = T(4, "Only one", 6)
    t_more = T(4, "With more", 9)
    t_turns = T(4, "take turns", 12)
    s = ""
    for i, x in enumerate(XS):
        s += fade(0.3 + i * 0.1, core(x, 148) + desk(x, 182) + txt(x, 214, f"core {i + 1}", 12, MUT))
    for i, x in enumerate(XS[1:], 1):
        s += fade(t_one + i * 0.1, ticket(x - 17, 120, f"T{i + 1}"))
    # core 1 swaps: T1 leaves for the back of the line, T5 takes its place
    s += during(t_one, t_turns, ticket(XS[0] - 17, 120, "T1"))
    s += move(t_turns, 0, -86, ticket(XS[0] - 17, 120, "T5"))
    s += fade(t_more, txt(8, 24, "waiting line", 12, MUT, "start"))
    waiting = ["T5", "T6", "T7", "T8"]
    for i, name in enumerate(waiting):
        x = 34 + i * 44
        t_in = t_more + i * 0.15
        if i == 0:
            s += during(t_in, t_turns, ticket(x, 34, name, MUT))
        else:
            # the rest of the line steps forward
            s += fade(t_in, g("move", t_turns + 0.6, ticket(x - 44, 34, name, MUT), ";--dx:44px;--dy:0px"))
    s += move(t_turns + 0.7, -132, 86, ticket(166, 34, "T1", MUT))
    s += caption("4 cores, so 4 threads run at once", t_one + 0.4, LIME, 260)
    s += fade(t_turns + 1.0, txt(180, 282, "the other 4 wait their turn", 13, MUT))
    return s


@figure("Switch")
def switch():
    t_save = T(5, "saves the first", 1.5)
    t_load = T(5, "loads the next", 6)
    t_name = T(5, "context switch", 8)
    t_us = T(5, "under a microsecond", 11)
    t_no = T(5, "no work done", 14)
    s = fade(0.2, core(180, 62) + desk(180, 96) + bold(180, 130, "core", 13, MUT))

    def state(x, y, name, fill, ink):
        return (rect(x, y, 108, 64, fill, 8) + bold(x + 54, y + 18, name, 13, ink)
                + txt(x + 54, y + 37, "registers", 12, ink) + txt(x + 54, y + 54, "place in code", 12, ink))

    s += fade(0.3, txt(60, 160, "saved by the kernel", 12, MUT))
    s += fade(0.3, out(t_load, txt(300, 160, "waiting its turn", 12, MUT)))
    s += fade(t_load + 0.5, txt(180, 160, "now running", 12, MUT))
    # A: on the core, then saved away on the left
    s += during(0.4, t_save, state(126, 168, "thread A", LIME, G))
    s += move(t_save, 120, 0, state(6, 168, "thread A", LIME, G))
    s += fade(0.4, out(t_load, state(246, 168, "thread B", MUT, G)))
    s += move(t_load, 120, 0, state(126, 168, "thread B", LW, G))
    s += pop(t_name, pill(108, 6, 144, 30, "context switch", P, LIME, LIME, 14))
    s += pop(t_us, bold(300, 82, "under", 13, LW) + bold(300, 100, "1 µs", 18, LIME))
    s += fade(t_no, bold(180, 262, "during the switch, no work", 15, CORAL))
    s += fade(t_no + 0.3, txt(180, 284, "rough figure from the OSTEP textbook", 12, MUT))
    return s


@figure("ColdCache")
def cold_cache():
    t_near = T(6, "keeps recently", 1.5)
    t_fill = T(6, "fills them", 5)
    t_next = T(6, "next thread pushes", 8)
    t_back = T(6, "When the first returns", 10)
    t_again = T(6, "fetch it all again", 12)
    s = fade(0.2, core(180, 16) + txt(180, 62, "core", 12, MUT))
    s += fade(t_near, txt(180, 90, "its cache: small and fast", 13, LW))
    s += fade(t_near, "".join(rect(24 + i * 40, 98, 34, 34, P, 6, MID) for i in range(8)))

    def slots(fill, ink, label, d, step=0.08):
        return "".join(fade(d + i * step, rect(24 + i * 40, 98, 34, 34, fill, 6)
                            + bold(41 + i * 40, 120, label, 14, ink)) for i in range(8))

    s += out(t_next, slots(LIME, G, "A", t_fill))
    s += out(t_back + 0.6, slots(CORAL, INK, "B", t_next))
    s += slots(LIME, G, "A", t_again, 0.18)
    s += fade(t_near, rect(24, 190, 314, 40, P, 8, MID) + txt(181, 215, "main memory: big and slow", 13, MUT))
    s += fade(t_back, "".join(cross(41 + i * 40, 150, CORAL, 6, 3) for i in range(8)))
    s += fade(t_again, "".join(drawn(f"M{41 + i * 40:g} 188 V166", t_again + i * 0.18, LIME, 2.5)
                              + fade(t_again + i * 0.18 + 0.3, f'<path d="M{41 + i * 40:g} 160 l-5 9 h10 z" fill="{LIME}"/>')
                              for i in range(8)))
    s += fade(t_back, bold(180, 262, "A is back: every look misses", 14, CORAL))
    s += fade(t_again, txt(180, 284, "it waits while memory answers", 13, MUT))
    return s


@figure("Split")
def split():
    t_many = T(7, "many transactions", 1)
    t_alone = T(7, "does not depend", 4)
    t_split = T(7, "splits cleanly", 6.5)
    t_geth = T(7, "Geth", 8.5)
    t_bls = T(7, "Validator votes", 13)
    s = fade(0.2, rect(30, 8, 300, 92, P, 10, MID) + bold(180, 27, "one block: 12 signatures", 13, MUT))
    for i in range(12):
        col, row = i % 6, i // 6
        x, y = 56 + col * 44, 38 + row * 28
        cx = XS[i % 4]
        target_y = 190 + (i // 4) * 24
        tx = cx - 13
        s += during(t_many + i * 0.05, t_split + i * 0.07, envelope(x, y))
        s += move(t_split + i * 0.07, x - tx, y - target_y, envelope(tx, target_y))
        s += pop(t_split + 1.4 + (i // 4) * 0.45, tick(cx + 27, target_y + 9, LIME, 3))
    for i, x in enumerate(XS):
        s += fade(0.3, core(x, 132) + txt(x, 178, f"core {i + 1}", 12, MUT))
    s += fade(t_alone, txt(180, 115, "no check needs another", 13, LW))
    s += fade(t_split + 1.0, txt(180, 62, "shared out, 3 to each core", 13, LIME))
    s += fade(t_geth, out(t_bls, bold(180, 280, "Geth: one goroutine per CPU", 14, LIME)))
    s += fade(t_bls, bold(180, 280, "votes: many signatures, one check", 14, LIME))
    return s


@figure("Curve")
def curve():
    t_two = T(8, "two threads", 2)
    t_four = T(8, "Four threads", 4)
    t_core = T(8, "one thread per core", 6.5)
    t_more = T(8, "Add more", 8.5)
    t_bend = T(8, "bends down", 11)
    pts = [1, 2, 4, 8, 16, 40]
    x = {n: 62 + i * 54 for i, n in enumerate(pts)}

    def y(v):
        return 232 - v * 40

    s = bold(180, 20, "speed, compared with 1 thread", 14)
    s += fade(0.2, path(f"M38 34 V232 H350", MUT, 2))
    for v in (1, 2, 3, 4):
        s += fade(0.2, path(f"M38 {y(v):g} H350", MID, 1) + txt(28, y(v) + 4, f"{v}x", 12, MUT))
    for n in pts:
        s += fade(0.3, txt(x[n], 249, str(n), 13, LW))
    s += fade(0.3, txt(195, 266, "threads", 12, MUT))

    def dot(n, color, d):
        return pop(d, circle(x[n], y(SPEED[n]), 6, color))

    s += dot(1, LIME, 0.6)
    s += drawn(f"M{x[1]} {y(SPEED[1]):g} L{x[2]} {y(SPEED[2]):g}", t_two, LIME, 3.5) + dot(2, LIME, t_two + 0.6)
    s += drawn(f"M{x[2]} {y(SPEED[2]):g} L{x[4]} {y(SPEED[4]):g}", t_four, LIME, 3.5) + dot(4, LIME, t_four + 0.6)
    s += fade(t_core, path(f"M{x[4]} {y(4) + 10:g} V232", LW, 1.5, True) + pill(x[4] - 62, 34, 62, 24, "4 cores", P, LIME, LIME, 12))
    s += fade(t_more, path(f"M{x[4]} {y(SPEED[4]):g} L{x[4] + 40} {y(SPEED[4]) - 30:g}", MUT, 2, True)
              + txt(x[4] + 52, y(SPEED[4]) - 30, "hoped", 12, MUT, "start"))
    seg = " ".join(f"L{x[n]} {y(SPEED[n]):g}" for n in (8, 16, 40))
    s += drawn(f"M{x[4]} {y(SPEED[4]):g} {seg}", t_bend - 0.8, CORAL, 3.5)
    for i, n in enumerate((8, 16, 40)):
        s += dot(n, CORAL, t_bend - 0.5 + i * 0.3)
    s += fade(t_bend + 0.3, bold(x[16], y(SPEED[16]) + 28, f"{SPEED[40]:.1f}x", 15, CORAL))
    s += fade(t_four + 0.6, bold(x[4] - 14, y(SPEED[4]) + 8, f"{SPEED[4]:.1f}x", 14, LIME, "end"))
    s += fade(0.3, txt(180, 288, "toy model, 4 cores", 12, MUT))
    return s


def trace(threads, window, start=200):
    rec = []
    _sched.run(threads, record=rec)
    segs = []
    for c in range(CORES):
        cur = None
        for tick_, core_, t, kind in rec:
            if core_ != c or not start <= tick_ < start + window:
                continue
            what = ("sw" if kind == "switch" else "t", t)
            if cur and cur[0] == what and cur[2] == tick_:
                cur[2] = tick_ + 1
            else:
                cur = [what, tick_, tick_ + 1, c]
                segs.append(cur)
    return segs


@figure("Jostle")
def jostle():
    t_four = T(9, "Watch the same", 2)
    t_forty = T(9, "With forty", 6)
    t_cost = T(9, "every swap costs", 8)
    t_long = T(9, "takes about a sixth", 11)
    window = 480
    x0, w = 36, 316
    k = w / window

    def lanes(threads, y0, start, speed):
        s = ""
        for (kind, t), a, b, c in trace(threads, window):
            x, y = x0 + (a - 200) * k, y0 + c * 20
            d = start + (a - 200) / window * speed
            if kind == "sw":
                s += fade(d, rect(x, y, (b - a) * k, 16, CORAL, 2))
            else:
                box = rect(x + 0.5, y, max((b - a) * k - 1, 1), 16, LIME if (t // 4) % 2 == 0 else LW, 3)
                if (b - a) * k > 24:
                    box += bold(x + (b - a) * k / 2, y + 12.5, f"T{t + 1}", 12, G)
                s += fade(d, g("grow", d, box))
        for c in range(CORES):
            s += fade(0.2, txt(8, y0 + c * 20 + 12.5, f"c{c + 1}", 12, MUT, "start"))
        return s

    s = fade(t_four, bold(x0, 20, "4 threads: each core keeps one", 13, LW, "start")) + lanes(4, 28, t_four, 2.0)
    s += fade(t_forty, bold(x0, 132, "40 threads: swap, swap, swap", 13, LW, "start")) + lanes(40, 140, t_forty, 2.6)
    s += fade(t_cost, rect(x0, 228, 12, 12, CORAL, 2) + txt(x0 + 18, 238, "switch + cold cache", 12, CORAL, "start"))
    ratio = TIME[40] / TIME[4]
    s += fade(t_long, bold(180, 264, f"time to finish the block: {ratio:.2f}x", 15, CORAL))
    s += fade(t_long + 0.3, txt(180, 286, "toy model: one stretch of the run", 12, MUT))
    return s


@figure("Measured")
def measured():
    t_one = T(10, "One thread took", 4)
    t_four = T(10, "Four took", 7)
    t_forty = T(10, "Forty took", 10)
    t_ten = T(10, "Ten times", 13)
    s = bold(180, 24, "8,000 real signature checks", 15)
    s += fade(0.2, txt(180, 44, "one machine, 4 cores, seconds", 12, MUT))
    k = 214 / MEAS[1]
    for i, (n, d) in enumerate([(1, t_one), (4, t_four), (40, t_forty)]):
        y = 68 + i * 52
        s += fade(0.3, bold(8, y + 20, f"{n} thread" + ("s" if n > 1 else ""), 13, LW, "start"))
        s += bar(88, y + 4, MEAS[n] * k, 24, LW if n == 40 else LIME, d)
        s += fade(d + 0.5, bold(94 + MEAS[n] * k, y + 21, f"{MEAS[n] / 1000:.2f} s", 13, LW, "start"))
    s += fade(t_ten, path("M300 122 h10 v68 h-10", CORAL, 2.5) + txt(334, 153, "about", 12, CORAL) + txt(334, 169, "equal", 12, CORAL))
    s += fade(t_ten, bold(180, 256, "ten times the threads,", 15, CORAL) + bold(180, 278, "almost nothing gained", 15, CORAL))
    return s


@figure("LockDoor")
def lock_door():
    t_queue = T(11, "one shared queue", 1.5)
    t_one = T(11, "Only one thread", 5)
    t_tiny = T(11, "job is tiny", 8)
    t_slow = T(11, "four threads were slower", 11)
    s = fade(t_queue, rect(232, 34, 118, 56, P, 10, MID) + txt(291, 26, "shared queue", 12, MUT)
             + "".join(envelope(242 + i * 34, 53) for i in range(3)))
    s += fade(t_queue + 0.3, padlock(198, 48))
    for i in range(4):
        x = 12 + i * 44
        d = t_queue + 0.3 + i * 0.15
        if i == 3:
            s += fade(d, g("move", t_one, ticket(x + 14, 51, f"T{4 - i}", LIME), ";--dx:-14px;--dy:0px"))
        else:
            s += fade(d, ticket(x, 51, f"T{4 - i}", MUT))
    s += fade(t_one + 0.6, txt(177, 100, "one at a time", 12, LIME) + txt(64, 100, "the rest wait", 12, CORAL))
    s += fade(t_tiny, bold(180, 140, "tiny jobs: 2 million of them", 14, LW) + txt(180, 160, "measured on one machine, 4 cores", 12, MUT))
    k = 220 / HOT[4]
    for i, (n, d, col) in enumerate([(2, t_slow - 0.8, LIME), (4, t_slow, CORAL)]):
        y = 176 + i * 38
        s += fade(d, bold(8, y + 17, f"{n} threads", 13, LW, "start"))
        s += bar(80, y, HOT[n] * k, 24, col, d)
        s += fade(d + 0.5, bold(354, y + 17, f"{HOT[n] / 1000:.2f} s", 13, LW, "end"))
    s += fade(t_slow + 0.5, bold(180, 276, "more threads, more time", 15, CORAL))
    return s


@figure("Holder")
def holder():
    t_take = T(12, "takes the lock", 1.5)
    t_end = T(12, "turn ends", 4)
    t_not = T(12, "not running", 6)
    t_wait = T(12, "Every other thread", 8)
    t_toy = T(12, "In our toy model", 11)
    s = fade(0.2, core(60, 44) + desk(60, 78) + txt(60, 112, "core", 12, MUT))
    s += fade(0.2, rect(240, 26, 110, 56, P, 10, MID) + txt(295, 20, "shared queue", 12, MUT)
              + "".join(envelope(250 + i * 32, 45) for i in range(3)))
    held = ticket(43, 20, "T1") + padlock(82, 14, LIME)
    s += during(t_take, t_end, held)
    s += move(t_end, -86, -136, ticket(129, 156, "T1", MUT) + padlock(168, 150, CORAL))
    s += fade(t_end + 0.6, ticket(43, 20, "T9", LW))
    s += fade(t_end + 0.2, rect(8, 136, 214, 60, "none", 10, MID, 2, True) + txt(18, 130, "waiting for a turn", 12, MUT, "start"))
    s += fade(t_not, txt(115, 214, "holds the lock, not running", 12, CORAL))
    for i in range(3):
        s += fade(t_wait + i * 0.35, ticket(244 + i * 36, 100, f"T{i + 2}", CORAL, INK, 32)
                  + txt(260 + i * 36, 138, "zz", 13, CORAL, weight=600))
    s += fade(t_wait + 1.2, txt(295, 162, "all stuck", 13, CORAL, weight=600))
    s += fade(t_toy, bold(180, 250, "toy model, tiny jobs:", 14, LW))
    s += fade(t_toy + 0.8, bold(180, 274, f"8 threads did {TINY[8]:.2f}x the work of 1", 15, CORAL))
    return s


@figure("Batch")
def batch():
    t_btc = T(13, "Bitcoin Core", 0.5)
    t_grab = T(13, "grabs up to", 5)
    t_without = T(13, "without it", 8.5)
    t_toy = T(13, "In our toy model", 10)
    t_back = T(13, "eight threads back", 13)
    s = fade(0.2, rect(8, 26, 126, 82, P, 10, MID) + txt(71, 20, "queue of checks", 12, MUT) + padlock(146, 52))
    for i in range(12):
        x, y = 18 + (i % 4) * 28, 36 + (i // 4) * 22
        taken = i % 4 >= 2
        if taken:
            s += during(0.3, t_grab, envelope(x, y, 24, 16))
            tx, ty = 228 + (i % 4 - 2) * 28, 36 + (i // 4) * 22
            s += move(t_grab, x - tx, y - ty, envelope(tx, ty, 24, 16))
        else:
            s += fade(0.3, envelope(x, y, 24, 16))
    s += fade(t_grab, rect(220, 30, 66, 72, "none", 8, LIME, 2, True))
    s += fade(t_btc, core(318, 46) + txt(318, 92, "worker", 12, MUT))
    s += fade(t_grab + 0.8, bold(253, 122, "up to 128", 13, LIME))
    s += fade(t_without, txt(253, 140, "checked unlocked", 12, MUT))
    s += fade(t_toy, bold(180, 168, "toy model, 8 threads, tiny jobs", 13, LW))
    s += fade(t_toy, txt(8, 200, "one per visit", 12, MUT, "start") + txt(8, 232, "32 per visit", 12, MUT, "start"))
    k = 180 / TINY_B[8]
    s += bar(100, 188, TINY[8] * k, 18, CORAL, t_toy + 0.5)
    s += fade(t_toy + 1.0, bold(108 + TINY[8] * k, 202, f"{TINY[8]:.1f}x", 13, CORAL, "start"))
    s += bar(100, 220, TINY_B[8] * k, 18, LIME, t_back)
    s += fade(t_back + 0.5, bold(108 + TINY_B[8] * k, 234, f"{TINY_B[8]:.1f}x", 13, LIME, "start"))
    s += fade(t_back + 0.5, txt(180, 262, "work done, compared with 1 thread", 12, MUT))
    s += fade(t_back + 0.8, bold(180, 284, f"lock visits: {VISITS:,} down to {VISITS_B}", 14, LIME))
    return s


@figure("Walk")
def walk():
    t_block = T(14, "receives a block", 3)
    t_put = T(14, "puts every check", 5)
    t_grab = T(14, "locks, grabs", 7.5)
    t_check = T(14, "and checks", 10)
    t_join = T(14, "joins in", 12)
    t_fail = T(14, "one check fails", 14)
    wx = [52, 137, 222]
    s = fade(t_block, rect(8, 8, 96, 36, LIME, 8) + bold(56, 31, "block", 15, G))
    s += fade(0.2, rect(130, 8, 222, 56, P, 10, MID) + padlock(322, 22) + txt(226, 80, "queue of checks", 12, MUT))
    for i in range(6):
        x = 140 + i * 29
        col = 2 - i // 2
        t_in = t_put + i * 0.12
        s += during(t_in, t_grab + col * 0.5, fade(t_in, envelope(x, 27, 24, 17)))
        tx, ty = wx[col] - 25 + (i % 2) * 26, 152
        s += move(t_grab + col * 0.5, x - tx, 27 - ty, envelope(tx, ty, 24, 17))
        if i == 3:
            s += pop(t_fail, rect(tx, ty, 24, 17, CORAL, 3) + cross(tx + 12, ty + 8.5, INK, 5, 2.5))
        else:
            s += pop(t_check + col * 0.3 + (i % 2) * 0.3, tick(tx + 12, ty + 30, LIME, 3))
    for i, x in enumerate(wx):
        s += fade(0.3, core(x, 100) + txt(x, 205, f"worker {i + 1}", 12, MUT))
    s += fade(0.3, core(312, 100, None, LIME) + txt(312, 205, "main", 12, MUT))
    s += fade(t_put - 0.2, out(t_join, drawn("M106 26 H126", t_put - 0.2, LW, 2.5) + head_r(130, 26, LW)))
    s += move(t_join, 0, -90, envelope(300, 152, 24, 17))
    s += pop(t_join + 0.8, tick(312, 182, LIME, 3))
    s += fade(t_fail + 0.4, rect(70, 228, 220, 34, CORAL, 8) + bold(180, 250, "the whole block fails", 15, INK))
    s += fade(t_fail + 0.6, txt(180, 284, "the Bitcoin Core queue design", 12, MUT))
    return s


@figure("Waiting")
def waiting():
    t_no = T(15, "needs no core", 2.5)
    t_fifty = T(15, "fifty times", 5.5)
    t_forty = T(15, "forty threads did", 8.5)
    t_two = T(15, "Two hundred", 11)
    pts = [1, 4, 40, 200, 400]
    x = {n: 66 + i * 66 for i, n in enumerate(pts)}

    def y(v):
        return 214 - v * 1.45

    s = fade(t_no, bold(10, 20, "one job:", 13, LW, "start") + rect(76, 9, 6, 14, LIME, 1)
             + rect(84, 9, 6 * 0 + 260, 14, P, 3, MID) + txt(214, 20, "wait for disk: no core", 12, MUT))
    s += fade(t_fifty, txt(76, 39, "compute", 12, LIME, "start") + txt(344, 39, "waits about 50 times longer", 12, MUT, "end"))
    s += fade(0.2, path("M38 56 V214 H350", MUT, 2) + txt(48, 62, "speed", 12, MUT, "start"))
    for v in (50, 100):
        s += fade(0.2, path(f"M38 {y(v):g} H350", MID, 1) + txt(34, y(v) + 4, f"{v}x", 12, MUT, "end"))
    for n in pts:
        s += fade(0.3, txt(x[n], 231, str(n), 13, LW))
    s += fade(0.3, txt(198, 249, "threads, on 4 cores", 12, MUT))

    def dot(n, d):
        return pop(d, circle(x[n], y(WAITING[n]), 6, LIME))

    s += dot(1, t_no) + drawn(f"M{x[1]} {y(WAITING[1]):g} L{x[4]} {y(WAITING[4]):g}", t_no + 0.2, LIME, 3.5) + dot(4, t_no + 0.8)
    s += drawn(f"M{x[4]} {y(WAITING[4]):g} L{x[40]} {y(WAITING[40]):g}", t_forty - 0.3, LIME, 3.5) + dot(40, t_forty + 0.4)
    s += fade(t_forty + 0.5, bold(x[40] - 8, y(WAITING[40]) - 12, f"{WAITING[40]:.0f}x", 15, LIME, "end"))
    s += drawn(f"M{x[40]} {y(WAITING[40]):g} L{x[200]} {y(WAITING[200]):g}", t_two, LIME, 3.5) + dot(200, t_two + 0.6)
    s += fade(t_two + 0.6, bold(x[200], y(WAITING[200]) - 13, f"{WAITING[200]:.0f}x", 15, LIME))
    s += drawn(f"M{x[200]} {y(WAITING[200]):g} L{x[400]} {y(WAITING[400]):g}", t_two + 1.4, LW, 3) + dot(400, t_two + 2.0)
    s += fade(0.3, txt(180, 286, "toy model: work done, compared with 1 thread", 12, MUT))
    return s


@figure("WrongPool")
def wrong_pool():
    t_async = T(16, "one thread per core", 2)
    t_pool = T(16, "second pool", 6)
    t_put = T(16, "Put signature checks", 9)
    t_cap = T(16, "Cap them", 13)
    s = fade(t_async, rect(8, 26, 160, 74, P, 10, MID) + txt(88, 18, "async: 1 per core", 12, MUT)
             + "".join(ticket(18 + i * 37, 52, f"T{i + 1}", LIME, G, 30, 24) for i in range(4)))
    s += fade(t_pool, rect(186, 26, 166, 168, P, 10, MID) + txt(269, 18, "blocking pool: huge limit", 12, MUT))
    s += fade(t_pool + 0.4, "".join(rect(196 + (i % 6) * 25, 36 + (i // 6) * 25, 21, 21, MID, 4) for i in range(36)))
    for i in range(36):
        d = t_put + i * 0.055
        cell = rect(196 + (i % 6) * 25, 36 + (i // 6) * 25, 21, 21, CORAL, 4) + envelope(199 + (i % 6) * 25, 41 + (i // 6) * 25, 15, 11, LW)
        s += during(d, t_cap + 0.3, fade(d, cell)) if i >= 4 else fade(d, cell)
    s += fade(t_put + 2.0, out(t_cap, bold(92, 146, "all at once,", 14, CORAL) + bold(92, 166, "on 4 cores", 14, CORAL)))
    s += fade(t_cap + 0.5, pill(18, 134, 140, 44, "cap: 4 at once", P, LIME, LIME, 14))
    s += fade(t_cap + 0.6, txt(92, 196, "a semaphore, or Rayon", 12, MUT))
    s += fade(0.3, "".join(core(x, 226) for x in XS))
    s += caption("computing: one per core", t_cap + 0.8, LIME, 286)
    return s


@figure("CoresAllowed")
def cores_allowed():
    t_say = T(17, "has sixty four", 1)
    t_four = T(17, "only four", 4)
    t_pool = T(17, "A pool sized", 7)
    t_go = T(17, "Recent Go", 10)
    s = fade(t_say, bold(96, 20, "machine: 64 cores", 13, LW))
    grid = "".join(rect(20 + (i % 8) * 19, 32 + (i // 8) * 19, 15, 15, MID, 3) for i in range(64))
    s += fade(t_say, grid)
    s += fade(t_four, "".join(rect(20 + i * 19, 32, 15, 15, LIME, 3) for i in range(4)))
    s += fade(t_four, path("M20 27 h72", LIME, 3) + txt(96, 202, "node may use 4", 13, LIME, weight=600))
    s += fade(t_pool, bold(268, 20, "pool of 64", 13, LW))
    s += fade(t_pool, "".join(pop(t_pool + i * 0.015, circle(202 + (i % 8) * 19, 40 + (i // 8) * 19, 7, CORAL)) for i in range(64)))
    s += fade(t_pool + 1.2, txt(268, 202, "all on 4 cores", 13, CORAL, weight=600))
    s += fade(t_go, rect(16, 218, 328, 44, P, 10, LIME) + txt(180, 236, "recent Go also reads the CPU limit", 13, LW)
              + txt(180, 254, "check what your runtime counts", 13, MUT))
    return s


# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, fn in FIGS.items():
    body = fn()
    assert "{" not in body and "}" not in body
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(FIGS), "figures")
