"""Generate the os-profiling short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-profiling/figures.py src/components/shorts/figures/os-profiling
Every number comes from the toy model in sims/_toy.py (the sims assert the card claims about it).
Animation timings come from the narration's word timings in public/shorts/os-profiling/audio/
manifest.json; without it, placeholders are used.
"""
import json
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _toy  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-profiling"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


def lines(name):
    return [l.split() for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l]


# ---------- numbers from the toy model and the sims ----------
SAMPLES = _toy.sample_cpu(3000)
INC = {_toy.name(k): v for k, v in _toy.inclusive(SAMPLES).items()}
PCT = {k: v * 100 for k, v in INC.items()}
MISS_B, MISS_A = _toy.misses_per_block(_toy.CACHE_BEFORE), _toy.misses_per_block(_toy.CACHE_AFTER)
CPU_MS = _toy.cpu_ms()
WAIT_B, WAIT_A = MISS_B * _toy.MISS_MS, MISS_A * _toy.MISS_MS
WALL_B, WALL_A = CPU_MS + WAIT_B, CPU_MS + WAIT_A
OFF_B, OFF_A = WAIT_B * _toy.BLOCKS / 1000, WAIT_A * _toy.BLOCKS / 1000
assert (round(WALL_B), round(WALL_A), round(CPU_MS), round(WALL_A - CPU_MS)) == (111, 236, 100, 136)
assert (round(OFF_B), round(OFF_A)) == (3, 41) and 100 <= MISS_B < 115 and MISS_A > 1300
SMP = {int(l[1]): float(l[3]) for l in lines("sampling.out") if l[0] == "samples"}
assert SMP[20] == 60.0 and round(SMP[3000]) == 46
TRUTH = {float(l[5]) for l in lines("sampling.out") if l[0] == "samples"}
assert len(TRUTH) == 1
TRUTH = TRUTH.pop()
SL_OUT = lines("sampling.out")
TICK = next(l for l in SL_OUT if l[:2] == ["tick_job", "period_ms"])
PERIOD_MS, JOB_MS = int(TICK[2]), int(TICK[4])
CALLS = {l[1]: (int(l[3]), float(l[5]), float(l[7])) for l in SL_OUT if l[0] == "calls"}
TOY_MS = {}
for stack, ms in _toy.CPU:
    TOY_MS[stack[1]] = TOY_MS.get(stack[1], 0) + ms
assert round(PCT["importBlock;checkSigs"]) == 46
IDLE = dict((l[0], l[1:]) for l in lines("idle.out"))
IDLE_SHARE = int(IDLE["idle_share_raw"][0])
assert IDLE_SHARE == 93
PEERS = int(IDLE["peer_threads"][0])
BATCH = {l[0]: l for l in lines("batch.out")}
SIGS = int(BATCH["signatures"][1])
LOOP1, FIN1 = int(BATCH["one_by_one"][2]), int(BATCH["one_by_one"][4])
LOOP2, FIN2 = int(BATCH["together"][2]), int(BATCH["together"][4])
assert (SIGS, FIN1, FIN2, LOOP1, LOOP2) == (128, 128, 1, 256, 129)
SIG_MS, SIG_MS2 = int(BATCH["check_sigs_ms"][2]), int(BATCH["check_sigs_ms"][4])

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


def move(d, dx, dy, inner):
    """inner is drawn at its end position; it appears at d, offset by (dx, dy), then slides home."""
    return fade(d, g("move", d + 0.25, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def grow(d, inner):
    return fade(d, g("grow", d, inner))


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


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def worker(x, y, color=LW):
    return (circle(x, y, 9, color)
            + f'<path d="M{x - 16:g} {y + 34:g} v-9 a16 15 0 0 1 32 0 v9 z" fill="{color}"/>')


def shelf(x, y, w=56, h=62, label="disk"):
    s = rect(x, y, w, h, P, 6, MID)
    for i in range(2):
        yy = y + 8 + i * 26
        s += "".join(rect(x + 8 + j * 11, yy, 8, 17, MUT, 2) for j in range(4))
        s += path(f"M{x + 5:g} {yy + 20:g} h{w - 10:g}", LW, 2)
    return s + (bold(x + w / 2, y + h + 16, label, 13, MUT) if label else "")


def camera(x, y, color=LIME):
    return (rect(x - 14, y - 8, 28, 20, color, 5) + rect(x - 6, y - 13, 12, 7, color, 2)
            + circle(x, y + 2, 6, G) + circle(x, y + 2, 2.5, color))


# ---------- the flame graph, the same boxes on every card ----------
# Boxes are sorted by name at each level, as flame graphs do. Widths come from the toy samples.
FX, FW = 14.0, 332.0
LABEL = {"importBlock": "import block", "checkSigs": "check sigs", "decode": "decode", "runTxs": "run txs",
         "write": "write", "execute": "execute", "readState": "read state"}


def layout(x=FX, w=FW, shares=None):
    """path -> (x, width, level)"""
    shares = shares or INC
    out_ = {}

    def walk(prefix, x0, level):
        kids = sorted(k for k in shares if k.startswith(prefix + ";") and k.count(";") == level)
        cx = x0
        for k in kids:
            out_[k] = (cx, w * shares[k], level)
            walk(k, cx, level + 1)
            cx += w * shares[k]

    out_["importBlock"] = (x, w * shares["importBlock"], 0)
    walk("importBlock", x, 1)
    return out_


def box(x, y, w, h, label, fill=LW, ink=G, fs=13, rx=3):
    s = rect(x + 1, y + 1, max(w - 2, 2), h - 2, fill, rx)
    if label:
        parts = label.split(" ")
        if len(label) * fs * 0.56 <= w - 4:
            s += bold(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink)
        elif len(parts) == 2 and max(map(len, parts)) * 12 * 0.54 <= w - 1:
            s += bold(x + w / 2, y + h / 2 - 2, parts[0], 12, ink) + bold(x + w / 2, y + h / 2 + 11, parts[1], 12, ink)
    return s


def flame(y_base, h=32, x=FX, w=FW, fills=None, delays=None, decode_label=True, fs=13, shares=None):
    """The flame graph with its bottom row's lower edge at y_base. delays: level -> seconds."""
    fills = fills or {}
    s = []
    for k, (bx, bw, lv) in layout(x, w, shares).items():
        nm = k.split(";")[-1]
        y = y_base - (lv + 1) * h
        fill = fills.get(nm, LW)
        ink = INK if fill == CORAL else (LW if fill in (MID, P) else G)
        lab = None if nm == "decode" else LABEL[nm]
        body = box(bx, y, bw, h, lab, fill, ink, fs)
        if nm == "decode" and decode_label:
            body += path(f"M{bx + bw / 2:g} {y:g} v-10", MUT, 1.5) + txt(bx + bw, y - 14, "decode", 12, MUT, "end")
        s.append(fade(delays[lv], body) if delays else body)
    return "".join(s)


figs = {}

# ---------------------------------------------------------------- 1 cover
figs["Cover"] = "\n".join([
    "".join(pop(.2 + i * .15, camera(x, y)) for i, (x, y) in enumerate([(58, 44), (130, 30), (214, 46), (300, 32)])),
    "".join(fade(.5 + i * .15, path(f"M{x:g} {y + 18:g} V{100:g}", LIME, 1.5, True)) for i, (x, y) in enumerate([(58, 44), (130, 30), (214, 46), (300, 32)])),
    flame(250, 44, fills={"checkSigs": CORAL, "importBlock": MID, "runTxs": LW}, delays=[1.0, 1.4, 1.8]),
    caption("where does the time go?", 2.3, LIME, 282, 16),
])

# ---------------------------------------------------------------- 2 twice slow
a = T(2, "got an upgrade", 1.0)
b = T(2, "two hundred and thirty", 3.0)
c = T(2, "not one hundred and eleven", 5.0)
d = T(2, "Alice suspects", 7.5)
e = T(2, "Should she", 9.5)
W = 300
figs["TwiceSlow"] = "\n".join([
    fade(.1, txt(180, 24, "N1: time to import one block", 14, LW, weight=600)),
    fade(c, bold(30, 56, "before the upgrade", 14, LW, "start") + bold(330, 56, f"{WALL_B:.0f} ms", 16, LIME, "end", True)),
    grow(c, rect(30, 66, W * WALL_B / WALL_A, 28, LIME, 5)),
    fade(a, bold(30, 120, "after the upgrade", 14, LW, "start")),
    grow(b, rect(30, 130, W, 28, CORAL, 5)),
    fade(b + .6, bold(330, 120, f"{WALL_A:.0f} ms", 16, CORAL, "end", True)),
    fade(d, worker(56, 206, LW) + txt(56, 262, "Alice", 12, MUT)),
    pop(d + .3, rect(92, 190, 190, 44, P, 14, LW) + path("M94 224 l-14 8 l18 2", LW, 2)
        + txt(187, 217, "the new signature code?", 13, LW)),
    pop(e, circle(316, 212, 18, CORAL) + bold(316, 220, "?", 22, INK)),
    caption("same machine, same blocks", e + .4, MUT, 288, 13),
])

# ---------------------------------------------------------------- 4 glances
a = T(4, "Picture a worker", 0.3)
b = T(4, "Now and then", 2.0)
c = T(4, "After many glances", 5.0)
d = T(4, "A sampling profiler", 9.0)
e = T(4, "Many times a second", 11.0)
TASKS = [("report", 0.6, LIME), ("email", 0.2, LW), ("calls", 0.2, MUT)]
ORDER = [("email", 0.00, 0.20), ("report", 0.20, 0.55), ("calls", 0.55, 0.75), ("report", 0.75, 1.00)]
assert abs(sum(e1 - s1 for n, s1, e1 in ORDER if n == "report") - 0.6) < 1e-9
COL = {n: col for n, _, col in TASKS}
rng = random.Random(9)
N_GL = 10
# one glance in each tenth of the time, at a random moment inside it
GL = [(k + rng.random() * 0.3 + 0.35) / N_GL for k in range(N_GL)]
hits = {n: sum(any(m == n and s1 <= t < e1 for m, s1, e1 in ORDER) for t in GL) for n, _, _ in TASKS}
assert hits["report"] > hits["email"] and hits["report"] > hits["calls"]
TX, TW = 24, 312
gl_end = max(c - .2, b + 2.5)
step = (gl_end - b) / N_GL
glance = []
for k, t in enumerate(GL):
    x = TX + TW * t
    glance.append(pop(b + k * step, circle(x, 46, 9, LIME) + circle(x, 46, 3.5, G) + path(f"M{x:g} 60 V84", LIME, 1.5, True) + head_d(x, 90, LIME)))
rows = []
for i, (n, _, col) in enumerate(TASKS):
    y = 182 + i * 32
    rows.append(fade(a + .8, txt(92, y + 15, n, 13, LW, "end")))
    for k, t in enumerate(GL):
        seg = next(m for m, s1, e1 in ORDER if s1 <= t < e1)
        if seg == n:
            idx = sum(1 for u in GL[:k] if next(m for m, s1, e1 in ORDER if s1 <= u < e1) == n)
            rows.append(pop(b + k * step + .25, rect(104 + idx * 26, y, 22, 20, col, 4)))
    rows.append(fade(c, bold(104 + hits[n] * 26 + 14, y + 15, hits[n], 15, col, "start", True)))
figs["Glances"] = "\n".join([
    fade(a, "".join(rect(TX + TW * s1 + 1, 92, TW * (e1 - s1) - 2, 30, COL[n], 5) for n, s1, e1 in ORDER)),
    fade(a, "".join(bold(TX + TW * (s1 + e1) / 2, 112, n, 12, G) for n, s1, e1 in ORDER if e1 - s1 > .1)),
    fade(a + .4, worker(34, 134, LW) + txt(64, 156, "the desk over time", 12, MUT, "start") + txt(336, 156, "time", 12, MUT, "end")
         + path("M250 152 H300", MUT, 1.5) + head_r(302, 152, MUT)),
    "".join(glance),
    "".join(rows),
    pop(d, rect(222, 224, 126, 26, P, 8, LIME) + bold(285, 242, "sampling profiler", 13, LIME)),
    caption("most glances = most time", c + .6, LIME, 291),
])

# ---------------------------------------------------------------- 5 call stack
a = T(5, "import block calls", 0.5)
b = T(5, "run transactions", 2.0)
c = T(5, "read state", 3.0)
d = T(5, "call stack", 4.5)
e = T(5, "Each sample keeps", 6.0)
f = T(5, "ninety nine samples", 10.5)
h = T(5, "not one hundred", 12.0)
i_ = T(5, "falling in step", 13.0)


def frame(y, name, color=LW, x=20, w=128, h_=34):
    return rect(x, y, w, h_, color, 6) + bold(x + w / 2, y + 22, name, 13, G)


# where in a 10 ms cycle each look lands; the job runs in its first millisecond
CX0, CW = 112, 230


def cycle_row(y, hz, color, delay):
    bar = rect(CX0, y - 8, CW, 16, P, 3, MID) + rect(CX0, y - 8, CW * JOB_MS / PERIOD_MS, 16, CORAL, 3)
    marks = []
    for j, k in enumerate(range(0, 100, 5)):          # every fifth look
        phase = (0.5 + k * 1000 / hz) % PERIOD_MS
        marks.append(pop(delay + j * .07, circle(CX0 + CW * phase / PERIOD_MS, y, 4.5, color, G, 1.5)))
    return fade(delay, bar) + "".join(marks)


figs["CallStack"] = "\n".join([
    fade(a, frame(132, "import block")),
    move(b, 0, -40, frame(96, "run txs")),
    move(c, 0, -40, frame(60, "read state", LIME)),
    pop(d, path("M158 64 h8 v98 h-8", LW, 2) + txt(84, 34, "call stack", 13, LIME, weight=600)),
    # the sample: a copy of the whole chain
    pop(e, camera(194, 112)),
    drawn("M212 112 H230", e + .2, LIME, 3), pop(e + .5, head_r(236, 112, LIME)),
    fade(e + .6, rect(240, 50, 108, 122, P, 10, LIME) + bold(294, 70, "one sample", 12, LIME)),
    "".join(move(e + .8 + k * .15, -220, 0, rect(248, 80 + k * 30, 92, 24, LW, 5) + bold(294, 97 + k * 30, nm, 12, G))
            for k, nm in enumerate(["read state", "run txs", "import block"])),
    # the periodic job
    fade(f - .4, txt(227, 192, f"one {PERIOD_MS} ms cycle: job in the first {JOB_MS} ms", 12, MUT)),
    fade(f, txt(104, 222, "99 a second", 12, LIME, "end", weight=600)),
    cycle_row(218, 99, LIME, f),
    fade(h, txt(104, 258, "100 a second", 12, CORAL, "end", weight=600)),
    cycle_row(254, 100, LW, h),
    caption("at 100, every look lands on one spot", i_, CORAL, 290, 13),
])

# ---------------------------------------------------------------- 6 merge samples
a = T(6, "samples of N1", 0.5)
b = T(6, "merge into one box", 2.5)
c = T(6, "A wider box", 4.0)
d = T(6, "Twenty put", 7.0)
e = T(6, "Three thousand", 9.5)
f = T(6, "The truth", 11.5)
mini = _toy.sample_cpu(20)
assert round(100 * sum(s[-1] == "checkSigs" for s in mini) / len(mini)) == SMP[20]
SHORT = {"importBlock": MID, "checkSigs": CORAL, "decode": MUT, "runTxs": LW, "execute": LIME, "readState": LIME, "write": MUT}
minis = []
for k, st in enumerate(mini):
    x = 14 + k * 16.7
    col = "".join(rect(x, 60 - lv * 15, 13, 13, SHORT[nm] if lv else LW, 2) for lv, nm in enumerate(st))
    minis.append(move(a + k * .06, 0, -26, col))
figs["MergeSamples"] = "\n".join([
    fade(.1, txt(180, 18, f"{len(mini)} samples, one column each", 12, MUT)),
    "".join(minis),
    drawn("M180 80 V98", b - .1, LIME, 3), pop(b + .2, head_d(180, 104, LIME)),
    flame(220, 32, fills={"checkSigs": CORAL, "importBlock": MID}, delays=[b, b + .4, b + .8], decode_label=False),
    pop(c, path(f"M{FX:g} 228 H{FX + FW * INC['importBlock;checkSigs']:g}", CORAL, 3)
        + bold(FX + FW * INC['importBlock;checkSigs'] / 2, 244, "width = samples", 12, CORAL)),
    fade(d - .3, txt(14, 280, "check sigs:", 13, LW, "start")),
    pop(d, rect(92, 262, 74, 28, P, 8, CORAL) + bold(129, 281, f"20: {SMP[20]:.0f}%", 13, CORAL)),
    pop(e, rect(172, 262, 82, 28, P, 8, LIME) + bold(213, 281, f"3000: {SMP[3000]:.0f}%", 13, LIME)),
    pop(f, rect(260, 262, 86, 28, LIME, 8) + bold(303, 281, f"truth {TRUTH:.0f}%", 13, G)),
])

# ---------------------------------------------------------------- 7 flat top
a = T(7, "Each box sits", 0.3)
b = T(7, "calls grow upward", 2.0)
c = T(7, "The bottom box", 4.0)
d = T(7, "Ignore it", 6.0)
e = T(7, "Look for wide flat tops", 7.5)
f = T(7, "checking signatures", 10.5)
Y0, H = 240, 46
L = layout()


def top_line(k, color=LIME, w=5):
    x, bw, lv = L[k]
    y = Y0 - (lv + 1) * H
    return path(f"M{x + 2:g} {y:g} H{x + bw - 2:g}", color, w)


figs["FlatTop"] = "\n".join([
    flame(Y0, H, fills={"importBlock": LW, "checkSigs": LW}),
    drawn("M352 230 V52", b, LIME, 3), pop(b + .4, f'<path d="M352 44 l-5 9 h10 z" fill="{LIME}"/>'),
    fade(b + .2, txt(340, 34, "calls grow up", 12, LIME, "end", weight=600)),
    during(c, d + 1.0, rect(FX, Y0 - H, FW, H, "none", 3, CORAL, 4)),
    during(c + .3, d + 1.0, bold(180, 266, "widest, but it is everything", 13, CORAL)),
    fade(d, rect(FX + 1, Y0 - H + 1, FW - 2, H - 2, P, 3) + bold(180, Y0 - H / 2 + 5, "import block (everything)", 13, MUT)),
    "".join(drawn(f"M{L[k][0] + 3:g} {Y0 - (L[k][2] + 1) * H:g} H{L[k][0] + L[k][1] - 3:g}", e + j * .25, LIME, 5)
            for j, k in enumerate(["importBlock;checkSigs", "importBlock;runTxs;execute",
                                   "importBlock;runTxs;readState", "importBlock;write"])),
    pop(f, box(L["importBlock;checkSigs"][0], Y0 - 2 * H, L["importBlock;checkSigs"][1], H, "check sigs", CORAL, INK, 14)),
    fade(f + .2, top_line("importBlock;checkSigs", CORAL)),
    pop(f + .3, bold(L["importBlock;checkSigs"][0] + L["importBlock;checkSigs"][1] / 2, Y0 - 2 * H - 34,
                     f"hot spot: {PCT['importBlock;checkSigs']:.0f}%", 14, CORAL)),
])

# ---------------------------------------------------------------- 8 not time
a = T(8, "decodes a block first", 0.5)
b = T(8, "then checks signatures", 2.0)
c = T(8, "then runs transactions", 3.0)
d = T(8, "shows another order", 5.0)
e = T(8, "sorts the boxes by name", 6.5)
f = T(8, "Left to right means nothing", 9.5)
h = T(8, "Only width", 11.0)
SEQ = [(n, LABEL[n], TOY_MS[n]) for n in ("decode", "checkSigs", "runTxs", "write")]
x = FX
timeline, tpos = [], {}
for k, (nm, lab, ms) in enumerate(SEQ):
    w = FW * ms / CPU_MS
    fill = {"decode": MUT, "checkSigs": CORAL, "runTxs": LW, "write": LIME}[nm]
    body = box(x, 54, w, 36, "" if nm == "decode" else lab, fill, INK if nm == "checkSigs" else G)
    timeline.append(fade([a, b, c, c + .6][k], body))
    tpos[nm] = x
    x += w
sorted_boxes = []
for nm, lab, _ in SEQ:
    bx, bw, _lv = L["importBlock;" + nm]
    fill = {"decode": MUT, "checkSigs": CORAL, "runTxs": LW, "write": LIME}[nm]
    body = box(bx, 176, bw, 36, "" if nm == "decode" else lab, fill, INK if nm == "checkSigs" else G)
    sorted_boxes.append(g("move", e, body, f";--dx:{tpos[nm] - bx:g}px;--dy:-122px"))
figs["NotTime"] = "\n".join([
    fade(.2, txt(14, 42, "in the order N1 ran them", 13, MUT, "start") + path("M262 38 H334", MUT, 2) + head_r(340, 38, MUT)
         + txt(252, 42, "time", 12, MUT, "end")),
    "".join(timeline),
    fade(a + .2, txt(tpos["decode"] + 9, 108, "decode", 12, MUT)),
    fade(d, txt(14, 164, "in the flame graph", 13, MUT, "start")),
    fade(e - .1, "".join(sorted_boxes)),
    fade(e + 1.1, txt(L["importBlock;decode"][0] + 9, 230, "decode", 12, MUT)),
    pop(e + 1.4, bold(180, 252, "check, decode, run, write: by name", 13, LIME)),
    fade(f, path("M262 160 H336", CORAL, 2) + head_r(342, 160, CORAL) + pop(f + .2, path("M286 150 L310 170 M310 150 L286 170", CORAL, 4))),
    caption("only width means something", h, LIME, 286),
])

# ---------------------------------------------------------------- 9 often wide
a = T(9, "Writing the block and reading", 0.3)
b = T(9, "Writing runs once", 3.0)
c = T(9, "Reading runs two thousand", 6.0)
d = T(9, "Both boxes look the same", 9.5)
e = T(9, "does not count calls", 11.5)
WR, RD = INC["importBlock;write"], INC["importBlock;runTxs;readState"]
def often_wide():
    return "\n".join([
        fade(.2, txt(180, 20, "what the flame graph shows", 13, MUT)),
        fade(a, box(20, 34, 130, 46, f"write {WR * 100:.0f}%", LW, G, 14) + box(210, 34, 130, 46, f"read state {RD * 100:.0f}%", LIME, G, 14)),
        fade(.2, txt(180, 112, "what ran in one block", 13, MUT)),
        fade(b, path("M85 82 V126", MID, 2, True)),
        grow(b + .2, rect(20, 130, 130, 40, LW, 4)),
        fade(b + .7, bold(85, 155, f"{CALLS['write'][0]} call, {CALLS['write'][1]:g} ms", 13, G)),
        fade(c, path("M275 82 V126", MID, 2, True)),
        "".join(fade(c + .1 + (i % 24) * .03 + (i // 24) * .25, rect(208 + (i % 24) * 5.6, 130 + (i // 24) * 10, 4, 8, LIME, 1))
                for i in range(96)),
        fade(c + 1.2, bold(275, 190, f"{_toy.READS_PER_BLOCK:,} calls", 13, LIME) + txt(275, 208, f"{CALLS['readState'][1] * 1000:g} µs each", 13, LIME)),
        pop(d, circle(180, 57, 22, P, CORAL) + bold(180, 66, "=", 26, CORAL)),
        fade(e, rect(46, 236, 268, 36, P, 10, CORAL) + bold(180, 259, "a sample does not count calls", 14, CORAL)),
    ])


figs["OftenWide"] = often_wide()

# ---------------------------------------------------------------- 10 blind to sleep
a = T(10, "samples threads while they run", 0.3)
b = T(10, "waiting for a disk", 3.0)
c = T(10, "It gets no samples", 6.0)
d = T(10, "Go says", 9.0)
e = T(10, "leaves out time", 11.0)
SEGS = [("run", 0, 58), ("disk", 58, 134), ("run", 134, 182), ("lock", 182, 222), ("run", 222, 266), ("net", 266, 332)]
TL = 14
seg_s, dots = [], []
for kind, s0, s1 in SEGS:
    if kind == "run":
        seg_s.append(fade(.2, box(TL + s0, 84, s1 - s0, 38, "runs", LIME, G)))
    else:
        lab = {"disk": "disk", "lock": "lock", "net": "network"}[kind]
        seg_s.append(fade(b + {"disk": 0, "lock": .5, "net": 1.0}[kind],
                          rect(TL + s0 + 1, 85, s1 - s0 - 2, 36, P, 3, CORAL, 2, True) + txt(TL + (s0 + s1) / 2, 108, lab, 13, CORAL, weight=600)))
k = 0
for kind, s0, s1 in SEGS:
    if kind != "run":
        continue
    n = max(2, int((s1 - s0) / 17))
    for j in range(n):
        xx = TL + s0 + (j + .5) * (s1 - s0) / n
        dots.append(move(a + k * .18, 0, -24, circle(xx, 70, 6, LIME)))
        k += 1
figs["BlindSleep"] = "\n".join([
    fade(.1, txt(14, 30, "one thread over time", 13, MUT, "start") + txt(346, 30, "dots: samples", 13, LIME, "end")),
    "".join(seg_s), "".join(dots),
    "".join(pop(c + j * .25, bold(TL + (s0 + s1) / 2, 72, "none", 12, CORAL)) for j, (s0, s1) in
            enumerate([(58, 134), (182, 222), (266, 332)])),
    fade(c + .9, txt(14, 160, "what the graph keeps:", 13, LW, "start")),
    fade(c + 1.1, box(14, 170, 58, 32, "runs", LIME, G)),
    move(c + 1.4, 0, -40, box(72, 170, 48, 32, "runs", LIME, G)),
    move(c + 1.7, 0, -40, box(120, 170, 44, 32, "runs", LIME, G)),
    fade(c + 1.9, txt(176, 191, "the waits are gone", 13, CORAL, "start", weight=600)),
    fade(d, rect(30, 224, 300, 54, P, 10, LW) + bold(180, 246, "Go processor profile", 14, LW)),
    fade(e, txt(180, 266, "no sleeping, no waiting for I/O", 13, CORAL)),
])

# ---------------------------------------------------------------- 11 same shape
a = T(11, "compares the processor graphs", 0.3)
b = T(11, "Every box keeps", 3.5)
c = T(11, "still needs one hundred", 6.0)
d = T(11, "yet takes", 8.5)
e = T(11, "The other hundred", 10.5)
SF = {"checkSigs": CORAL, "importBlock": MID}
PW = 300
figs["SameShape"] = "\n".join([
    fade(a, txt(96, 22, "before", 13, LW, weight=600) + txt(268, 22, "after upgrade", 13, LW, weight=600)),
    fade(a + .2, flame(104, 22, 14, 164, SF, decode_label=False, fs=12)),
    fade(a + .8, flame(104, 22, 186, 164, SF, decode_label=False, fs=12)),
    pop(b, rect(120, 112, 120, 28, P, 8, LIME) + bold(180, 131, "same shape", 14, LIME)),
    fade(c - .3, txt(14, 168, "one block after the upgrade", 13, MUT, "start")),
    grow(c, rect(30, 180, PW * CPU_MS / WALL_A, 32, LIME, 5)),
    fade(c + .5, bold(30 + PW * CPU_MS / WALL_A / 2, 201, f"{CPU_MS:.0f} ms busy", 13, G)),
    fade(d, path(f"M30 220 v8 H330 v-8", LW, 2) + bold(180, 248, f"{WALL_A:.0f} ms in all", 15, LW)),
    grow(e, rect(30 + PW * CPU_MS / WALL_A, 180, PW * (WALL_A - CPU_MS) / WALL_A, 32, CORAL, 5)),
    fade(e + .5, bold(30 + PW * CPU_MS / WALL_A + PW * (WALL_A - CPU_MS) / WALL_A / 2, 201, f"{WALL_A - CPU_MS:.0f} ms ?", 13, INK)),
    caption("the rest is waiting", e + 1.0, CORAL, 286),
])

# ---------------------------------------------------------------- 12 off CPU
a = T(12, "does the opposite", 0.3)
b = T(12, "goes to sleep", 2.5)
c = T(12, "notes the stack", 3.5)
d = T(12, "how long it slept", 4.5)
e = T(12, "width means time asleep", 7.0)
f = T(12, "grew from three seconds", 9.5)
h = T(12, "to forty one", 11.0)
BW2 = 280
figs["OffCpu"] = "\n".join([
    fade(.2, worker(36, 40, LW)), pop(b, bold(64, 34, "z z", 16, CORAL)),
    pop(c, rect(96, 18, 250, 64, P, 10, LW) + bold(108, 40, "note:", 13, LIME, "start")),
    fade(c + .2, txt(108, 58, "import block > read state", 13, LW, "start")),
    fade(d, txt(108, 74, f"asleep {_toy.MISS_MS:g} ms, {MISS_A:,.0f} times a block", 12, CORAL, "start")),
    fade(e, txt(14, 108, "off-CPU graph: width = time asleep", 13, LW, "start")),
    fade(e + .2, box(14, 180, 332, 22, "import block", MID, LW, 12) + box(14, 158, 326, 22, "run txs", LW, G, 12)
         + box(14, 136, 326, 22, "read state", LW, G, 12)),
    pop(e + .7, box(14, 114, 326, 22, "disk read", CORAL, INK, 13)),
    fade(f, txt(14, 226, "before", 13, LW, "start")),
    grow(f, rect(66, 214, BW2 * OFF_B / OFF_A, 18, LIME, 3)),
    fade(f + .4, bold(66 + BW2 * OFF_B / OFF_A + 8, 228, f"{OFF_B:.0f} s", 14, LIME, "start")),
    fade(h, txt(14, 258, "after", 13, LW, "start")),
    grow(h, rect(66, 246, BW2 * .82, 18, CORAL, 3)),
    fade(h + .5, bold(66 + BW2 * .82 + 8, 260, f"{OFF_A:.0f} s", 14, CORAL, "start")),
    caption(f"asleep on disk reads, {_toy.BLOCKS} blocks", h + .9, MUT, 291, 12),
]).replace(f'width="{BW2 * OFF_B / OFF_A:g}"', f'width="{BW2 * .82 * OFF_B / OFF_A:g}"').replace(
    f'x="{66 + BW2 * OFF_B / OFF_A + 8:g}"', f'x="{66 + BW2 * .82 * OFF_B / OFF_A + 8:g}"')

# ---------------------------------------------------------------- 13 walk
a = T(13, "Follow one block", 0.3)
b = T(13, "Decoding and checking", 2.0)
c = T(13, "the processor graph grows", 4.5)
d = T(13, "Running transactions", 6.5)
e = T(13, "A read misses", 9.0)
f = T(13, "again and again", 12.0)
h = T(13, "Then it writes", 13.5)
PX = 332 / WALL_A          # pixels per millisecond
TY = 66
pos = 14.0
items = []                 # (kind, x, w, time it appears)
items.append(("run", pos, TOY_MS["decode"] * PX, b)); pos += TOY_MS["decode"] * PX
items.append(("run", pos, TOY_MS["checkSigs"] * PX, b + .8)); pos += TOY_MS["checkSigs"] * PX
NS = 6
run_ms, wait_ms_total = TOY_MS["runTxs"], WAIT_A
for k in range(NS):
    t = d + k * .15 if k == 0 else e + (k - 1) * max((f - e) / 2, .5) * .5 + .0
    items.append(("run", pos, run_ms / NS * PX, t)); pos += run_ms / NS * PX
    items.append(("wait", pos, wait_ms_total / NS * PX, max(t + .3, e))); pos += wait_ms_total / NS * PX
items.append(("run", pos, TOY_MS["write"] * PX, h)); pos += TOY_MS["write"] * PX
assert abs(pos - 346) < 0.5
tl = []
for kind, x, w, t in items:
    if kind == "run":
        tl.append(grow(t, rect(x, TY, max(w - .5, 1), 40, LIME, 2)))
    else:
        tl.append(grow(t, rect(x, TY + 8, max(w - .5, 1), 24, CORAL, 2)))
CPUW, WAITW = 250 * CPU_MS / WALL_A, 250 * WAIT_A / WALL_A


def stages(x0, y, parts, color):
    """A bar that grows in pieces: parts are (ms, time)."""
    s, x = [], x0
    for ms, t in parts:
        w = 250 * ms / WALL_A
        s.append(grow(t, rect(x, y, w - .5, 26, color, 2)))
        x += w
    return "".join(s)


cpu_parts = [(TOY_MS["decode"], b), (TOY_MS["checkSigs"], b + .8)] + [(run_ms / NS, items[2 + 2 * k][3]) for k in range(NS)] + [(TOY_MS["write"], h)]
wait_parts = [(wait_ms_total / NS, items[3 + 2 * k][3]) for k in range(NS)]
figs["Walk"] = "\n".join([
    fade(.1, txt(14, 24, "one block in N1, after the upgrade", 13, LW, "start", weight=600)),
    fade(a, rect(14, TY, 332, 40, P, 3, MID)),
    "".join(tl),
    fade(b, txt(14, TY - 8, "decode, sigs", 12, MUT, "start")),
    fade(d, txt(130, TY - 8, "run transactions", 12, MUT, "start")),
    fade(h, txt(346, TY - 8, "write", 12, MUT, "end")),
    pop(e, bold(180, TY + 62, "read misses, thread sleeps", 13, CORAL)),
    fade(a + .4, txt(14, 168, "processor graph", 13, LIME, "start", weight=600)),
    fade(a + .4, rect(96 - 82, 176, 332, 26, P, 3, MID)),
    stages(14, 176, cpu_parts, LIME),
    fade(c, txt(346, 194, "samples", 12, MUT, "end")),
    fade(a + .4, txt(14, 230, "waiting graph", 13, CORAL, "start", weight=600)),
    fade(a + .4, rect(14, 238, 332, 26, P, 3, MID)),
    stages(14, 238, wait_parts, CORAL),
    fade(e + .3, txt(346, 256, "time asleep", 12, MUT, "end")),
    caption("work fills one, sleep fills the other", h + .9, MUT, 290, 13),
])

# ---------------------------------------------------------------- 14 idle flood
a = T(14, "also has threads", 0.3)
b = T(14, "Waiting is their job", 3.0)
c = T(14, "they fill", 5.0)
d = T(14, "look tiny", 7.5)
e = T(14, "Keep only", 9.0)
f = T(14, "stands out", 11.0)
PEER_W = 332 * IDLE_SHARE / 100
DISK_W = 332 - PEER_W
figs["IdleFlood"] = "\n".join([
    fade(a, "".join(worker(38 + k * 40, 36, MUT) for k in range(PEERS))),
    fade(a + .4, txt(180, 92, "peer threads, waiting for messages", 13, MUT)),
    pop(b, "".join(bold(56 + k * 40, 30, "z", 13, LW) for k in range(PEERS))),
    fade(c - .4, txt(14, 128, "off-CPU graph", 13, LW, "start", weight=600)),
    out(e, grow(c, box(14, 140, PEER_W, 46, f"peers waiting {IDLE_SHARE}%", MID, LW, 14))),
    out(e, fade(d, box(14 + PEER_W, 140, DISK_W, 46, "", CORAL, INK) + path(f"M{14 + PEER_W + DISK_W / 2:g} 190 v14", CORAL, 2)
                + txt(346, 220, "disk reads", 13, CORAL, "end", weight=600))),
    pop(e, rect(82, 196 + 4, 196, 28, P, 8, LIME) + bold(180, 219, "keep block import only", 13, LIME)),
    move(e + .7, PEER_W, 0, box(14, 140, 332, 46, "disk read: waiting", CORAL, INK, 15)),
    fade(f, bold(180, 262, "now the problem fills it", 14, CORAL)),
])

# ---------------------------------------------------------------- 15 cache shrunk
a = T(15, "changed one setting", 0.5)
b = T(15, "far smaller", 3.0)
c = T(15, "Misses went from", 5.0)
d = T(15, "over thirteen hundred", 7.0)
e = T(15, "Alice restores", 9.5)
f = T(15, "Blocks take", 11.0)
h = T(15, "buffer pool", 13.0)


def pages(x, y, cols, rows_, fill=LW):
    return "".join(rect(x + i * 14, y + j * 17, 10, 13, fill, 2) for i in range(cols) for j in range(rows_))


figs["CacheShrunk"] = "\n".join([
    fade(.2, shelf(280, 46, 58, 66, "disk")),
    fade(.2, txt(90, 24, "database cache in memory", 13, MUT)),
    # big cache first, small after the upgrade, big again after the fix
    out(b, fade(.2, rect(20, 34, 150, 92, P, 8, LIME) + pages(27, 41, 10, 5, LIME))),
    during(b + .1, e, rect(60, 62, 62, 36, P, 6, CORAL, 2.5) + pages(67, 67, 4, 2, CORAL)),
    fade(e + .3, rect(20, 34, 150, 92, P, 8, LIME) + pages(27, 41, 10, 5, LIME)),
    during(b + .4, e, drawn("M176 80 H270", b + .4, CORAL, 3) + head_r(276, 80, CORAL)
           + bold(224, 70, "miss", 13, CORAL)),
    fade(e + .7, path("M176 80 H270", MID, 2, True) + bold(224, 70, "rare", 13, LIME)),
    fade(c, txt(14, 156, "reads that miss, per block", 13, LW, "start")),
    fade(c + .3, bold(84, 188, f"{MISS_B:.0f}", 24, LIME) + txt(84, 206, "before", 12, MUT)),
    pop(d, bold(212, 188, f"{MISS_A:,.0f}", 24, CORAL) + txt(212, 206, "after", 12, MUT)),
    fade(d - .2, path("M116 180 H160", MUT, 2) + head_r(166, 180, MUT)),
    fade(e, txt(14, 236, "time per block", 13, LW, "start")),
    fade(e + .3, rect(14, 244, 250, 18, CORAL, 4) + bold(272, 258, f"{WALL_A:.0f} ms", 14, CORAL, "start")),
    grow(f, rect(14, 268, 250 * WALL_B / WALL_A, 18, LIME, 4)),
    fade(f + .4, bold(22 + 250 * WALL_B / WALL_A, 282, f"{WALL_B:.0f} ms, restored", 14, LIME, "start")),
])

# ---------------------------------------------------------------- 16 signature plateau
a = T(16, "With the cache fixed", 0.3)
b = T(16, "widest flat top", 3.0)
c = T(16, "Part six", 6.0)
d = T(16, "finishes sooner", 8.0)
e = T(16, "does less work", 9.5)
f = T(16, "checked all together", 11.5)
SL = layout()
sx, sw_, _ = SL["importBlock;checkSigs"]
figs["SigPlateau"] = "\n".join([
    fade(a, flame(166, 40, fills={"importBlock": MID})),
    pop(b, box(sx, 86, sw_, 40, f"check sigs {PCT['importBlock;checkSigs']:.0f}%", CORAL, INK, 14)
        + path(f"M{sx + 3:g} 86 H{sx + sw_ - 3:g}", CORAL, 5)),
    fade(c, rect(14, 188, 160, 88, P, 10, LW) + bold(94, 210, "more cores", 14, LW)),
    "".join(fade(c + .3 + k * .1, worker(38 + k * 37, 232, LW)) for k in range(4)),
    fade(d, txt(94, 290, "sooner, same work", 12, MUT)),
    fade(e, rect(186, 188, 160, 88, P, 10, LIME) + bold(266, 210, "batch them", 14, LIME)),
    "".join(fade(f + k * .04, rect(204 + (k % 8) * 16, 222 + (k // 8) * 14, 11, 10, LW, 2)) for k in range(24)),
    pop(f + 1.0, path("M204 270 v4 H326 v-4", LIME, 2)),
    fade(e + .2, txt(266, 290, "less work", 12, LIME, weight=600)),
])

# ---------------------------------------------------------------- 17 batch check
a = T(17, "checks them as one", 0.3)
b = T(17, "secret random weight", 3.0)
c = T(17, "cannot cancel out", 5.0)
d = T(17, "For one hundred", 7.0)
e = T(17, "runs once", 9.0)
f = T(17, "drops to about", 12.0)
h = T(17, "If the batch fails", 14.0)
SQ = []
for k in range(SIGS):
    SQ.append(rect(14 + (k % 32) * 8.2, 36 + (k // 32) * 11, 6, 8, LW, 1))
figs["BatchCheck"] = "\n".join([
    fade(.1, txt(14, 22, f"{SIGS} signatures, one batch", 13, LW, "start", weight=600)),
    fade(a, "".join(SQ)),
    drawn("M278 56 H300", a + .8, LIME, 3), pop(a + 1.1, head_r(306, 56, LIME)),
    pop(a + 1.2, rect(308, 36, 44, 42, LIME, 6) + bold(330, 56, "1", 16, G) + txt(330, 72, "check", 12, G)),
    fade(b, txt(14, 98, "each times a secret random r", 13, LIME, "start")),
    fade(c, txt(14, 118, "so errors +d and -d cannot cancel", 13, CORAL, "start")),
    fade(d, txt(14, 154, "final steps", 13, MUT, "start")),
    fade(d + .3, bold(150, 154, f"{FIN1}", 18, CORAL)),
    drawn("M180 149 H212", e - .4, MUT, 2), pop(e - .1, head_r(216, 149, MUT)),
    pop(e, bold(244, 154, f"{FIN2}", 20, LIME)),
    fade(d + .6, txt(14, 180, "pairing loops", 13, MUT, "start") + bold(150, 180, f"{LOOP1}", 18, CORAL)
         + bold(244, 180, f"{LOOP2}", 18, LIME)),
    fade(f - .4, txt(14, 208, "signature time, toy, heavy steps only", 13, LW, "start")),
    fade(f - .3, rect(14, 216, 250, 18, CORAL, 4) + bold(272, 230, f"{SIG_MS} ms", 14, CORAL, "start")),
    grow(f + .2, rect(14, 240, 250 * SIG_MS2 / SIG_MS, 18, LIME, 4)),
    fade(f + .7, bold(24 + 250 * SIG_MS2 / SIG_MS, 254, f"about {SIG_MS2} ms", 14, LIME, "start")),
    fade(h, rect(30, 266, 300, 26, P, 8, CORAL) + bold(180, 284, "batch fails: reject the block", 13, CORAL)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        assert "{" not in body and "}" not in body, name
        fh.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}; manifest: {bool(CARDS)}")
