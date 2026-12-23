"""Generate the os-containers short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-containers/figures.py src/components/shorts/figures/os-containers
Every number comes from the toy models in sims/ (imported) and from the saved measurement, read through
sims/measured.out. Animation timings come from the narration's word timings in
public/shorts/os-containers/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _quota as Q  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-containers"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
LIMIT, THREADS, REQUEST = Q.LIMIT, Q.THREADS, Q.REQUEST
FREE_MS, _ = Q.run(Q.WORK_MS, THREADS, None)
LIM_MS, SEGS = Q.run(Q.WORK_MS, THREADS, LIMIT)
RUN_MS = SEGS[0][1] - SEGS[0][0]
FROZEN_MS = SEGS[1][1] - SEGS[1][0]
QUOTA_MS = LIMIT * Q.PERIOD
AVG_PCT = round(100 * Q.WORK_MS / (Q.SLOT_MS * LIMIT))
THROTTLED = Q.throttled_periods(SEGS)
MEAS = open(os.path.join(HERE, "sims", "measured.out")).read().split()
MV = dict(zip(MEAS[::2], MEAS[1::2]))
M_FREE, M_LIM, M_THR = int(MV["no_limit_ms"]), int(MV["two_cpus_ms"]), int(MV["throttled_periods"])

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
        s += ' stroke-dasharray="6 4"'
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


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, color=CORAL, r=8, w=4):
    return path(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=4):
    return path(f"M{x - 8:g} {y:g} l6 6 l11 -13", color, w)


def clerk(x, y, color=LW):
    """The kernel: a desk clerk, head at (x, y), body below (45px tall in all)."""
    return (circle(x, y, 11, color)
            + f'<path d="M{x - 20:g} {y + 45:g} v-12 a20 18 0 0 1 40 0 v12 z" fill="{color}"/>')


def mini_clerk(x, y, color=LW):
    return (circle(x, y, 6, color)
            + f'<path d="M{x - 11:g} {y + 24:g} v-7 a11 10 0 0 1 22 0 v7 z" fill="{color}"/>')


def worker(x, y, color=LW):
    """A CPU core: a small worker, head at (x, y), 30px tall in all."""
    return (circle(x, y, 8, color)
            + f'<path d="M{x - 14:g} {y + 30:g} v-8 a14 13 0 0 1 28 0 v8 z" fill="{color}"/>')


def block(x, y, s=24, fill=LW, ink=G):
    """A chain block."""
    return (rect(x, y, s, s, fill, 5) + path(f"M{x + 6:g} {y + s * 0.35:g} h{s - 12:g} M{x + 6:g} {y + s * 0.62:g} h{s - 12:g}", ink, 2))


def program(x, y, w, h, name, fill=LW, ink=G, fs=14):
    """A running program: a light card with its name."""
    return rect(x, y, w, h, fill, 8) + bold(x + w / 2, y + h / 2 + fs * 0.36, name, fs, ink)


def walls(x, y, w, h, color=LW):
    """See-through walls: a namespace boundary."""
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="12" fill="#e6f5c8" fill-opacity=".07" '
            f'stroke="{color}" stroke-width="2.5" stroke-dasharray="9 5"/>')


def pause(x, y, color=CORAL, h=20):
    return rect(x - 7, y - h / 2, 5, h, color, 2) + rect(x + 2, y - h / 2, 5, h, color, 2)


# ---------- cover ----------
def cover():
    s = ""
    layers = [("base files", 240), ("libraries", 212), ("validator", 184)]
    for i, (n, y) in enumerate(layers):
        s += g("up", 0.3 + 0.25 * i, rect(70, y, 220, 24, MID if i < 2 else P, 6, LIME) + txt(180, y + 17, n, 13, LW))
    s += pop(1.2, program(118, 104, 124, 46, "V1", fs=18))
    s += fade(1.7, walls(92, 56, 176, 116))
    s += fade(1.7, txt(180, 76, "walls", 14, LW, weight=600))
    meter = rect(286, 56, 26, 116, P, 6, MUT, 1.5)
    s += fade(2.2, meter + txt(299, 46, "budget", 13, MUT))
    s += g("up", 2.5, rect(290, 100, 18, 68, LIME, 4))
    s += fade(2.5, path("M282 96 h34", CORAL, 3))
    s += fade(2.8, path("M180 172 v10", LW, 2.5) + head_d(180, 184, LW))
    s += caption("a process, walls, a budget", 3.0)
    return s


# ---------- card 2: idle cores, late votes ----------
def idle_cores():
    t_lim = T(2, "limit of two", 0.8)
    t_eight = T(2, "eight cores", 1.6)
    t_sliver = T(2, "sliver", 2.6)
    t_late = T(2, "out late", 3.6)
    t_idle = T(2, "cores sit idle", 4.4)
    s = program(16, 24, 96, 46, "V1", fs=18) + walls(8, 14, 112, 66)
    s += pop(t_lim, rect(132, 20, 214, 34, P, 8, CORAL) + bold(239, 42, f"CPU limit: {LIMIT}", 15, LW))
    s += fade(t_sliver, txt(132, 70, "used", 13, MUT, "start") + rect(170, 60, 176, 12, P, 6, MUT, 1))
    s += fade(t_sliver + 0.2, rect(171, 61, 13, 10, LIME, 4))
    xs = [52, 137, 222, 307]
    for i in range(8):
        x, y = xs[i % 4], 112 if i < 4 else 176
        s += fade(t_eight + 0.06 * i, worker(x, y, MUT))
        s += fade(t_idle + 0.06 * i, txt(x, y + 46, "idle", 12, MUT))
    s += move(t_late - 0.6, -120, 0, block(150, 242, 26))
    s += pop(t_late, rect(194, 240, 140, 30, CORAL, 8) + bold(264, 260, "vote: late", 14, INK))
    s += fade(t_late - 0.6, txt(84, 260, "new block", 13, MUT))
    return s


# ---------- card 4: walls and a budget ----------
def walls_budget():
    t_proc = T(4, "a program alive", 0.8)
    t_two = T(4, "two kernel features", 2.4)
    t_see = T(4, "walls limit", 3.4)
    t_use = T(4, "a budget limits", 4.6)
    s = pop(t_proc, program(96, 100, 126, 56, "program", fs=16))
    s += fade(t_proc + 0.3, txt(159, 176, "an ordinary process", 13, MUT))
    s += g("drop", t_see, fade(t_see, walls(62, 56, 194, 136)))
    s += fade(t_see + 0.3, bold(159, 44, "walls: what it can see", 14, LW))
    meter = rect(290, 56, 30, 136, P, 8, MUT, 1.5)
    s += fade(t_use, meter)
    s += g("up", t_use + 0.3, rect(295, 112, 20, 75, LIME, 4))
    s += fade(t_use + 0.3, path("M284 92 h42", CORAL, 3) + txt(305, 210, "budget", 13, LW))
    s += fade(t_two, clerk(159, 214, LIME) + rect(104, 254, 110, 8, MID, 3))
    s += caption("the kernel keeps both", t_use + 0.9)
    return s


# ---------- card 5: one clerk ----------
def one_clerk():
    t_vm = T(5, "virtual machine", 0.5)
    t_own = T(5, "own kernel", 2.0)
    t_not = T(5, "container does not", 3.2)
    t_same = T(5, "same kernel clerk", 4.4)
    t_many = T(5, "run many", 7.0)
    s = fade(t_vm, bold(92, 24, "virtual machines", 14, LW))
    for i, x in enumerate((14, 96)):
        s += g("up", t_vm + 0.2 * i, rect(x, 40, 74, 150, P, 10, MUT, 1.5) + program(x + 8, 50, 58, 30, "app", fs=13))
        s += pop(t_own + 0.2 * i, mini_clerk(x + 37, 122, CORAL) + txt(x + 37, 166, "own", 12, CORAL) + txt(x + 37, 181, "kernel", 12, CORAL))
    s += fade(t_not, bold(271, 24, "containers", 14, LIME))
    s += path("M180 20 V232", MID, 2, True)
    for i, (x, n) in enumerate(((193, "app"), (277, "app"))):
        s += pop(t_not + 0.2 * i, program(x + 6, 52, 58, 30, n, fs=13) + walls(x, 42, 70, 52))
        s += drawn(f"M{x + 35} 96 L{263 if i == 0 else 281} 126", t_same + 0.2 * i, LIME)
    s += pop(t_same, clerk(272, 140, LIME))
    s += fade(t_same + 0.3, txt(272, 204, "one kernel", 13, LIME, weight=600))
    s += rect(14, 238, 332, 24, MID, 6) + txt(180, 255, "hardware", 13, LW)
    s += caption("nothing to boot, room for many", t_many)
    return s


# ---------- card 6: namespaces ----------
def see_walls():
    t_walls = T(6, "walls namespaces", 0.4)
    t_list = T(6, "process list", 2.6)
    t_one = T(6, "number one", 3.6)
    t_net = T(6, "own network", 4.4)
    t_port = T(6, "port nine thousand", 5.8)
    t_files = T(6, "file tree", 6.8)
    t_out = T(6, "machine outside", 7.8)
    s = txt(14, 20, "the machine sees", 13, MUT, "start")
    s += rect(8, 28, 344, 78, P, 10)
    rows = [("1 init", 90, 52), ("900 sshd", 270, 52), ("4321 validator", 90, 84), ("4355 validator", 270, 84)]
    for name, x, y in rows:
        s += txt(x, y, name, 13, LW, "middle", True)
    s += txt(346, 20, "example numbers", 12, MUT, "end")
    for i, (x, nm, host) in enumerate(((8, "V1", "4321"), (188, "V2", "4355"))):
        cx = x + 82
        s += g("drop", t_walls + 0.2 * i, fade(t_walls + 0.2 * i, walls(x, 122, 164, 140)))
        s += fade(t_walls + 0.2 * i, bold(cx, 142, nm, 15, LIME))
        s += fade(t_list, txt(cx, 160, "inside it sees", 12, MUT))
        s += pop(t_one + 0.15 * i, rect(x + 14, 168, 136, 24, LW, 6) + bold(cx, 185, "1 validator", 13, G, code=True))
        s += fade(t_net + 0.15 * i, rect(x + 14, 198, 136, 24, MID, 6))
        s += fade(t_port + 0.15 * i, txt(cx, 215, "port 9000", 13, LW, code=True))
        s += fade(t_files + 0.15 * i, rect(x + 14, 228, 136, 24, MID, 6) + txt(cx, 245, "/ its own files", 13, LW, code=True))
        s += drawn(f"M{cx} 92 V121", t_out + 0.2 * i, CORAL, 2.5) + fade(t_out + 0.2 * i + 0.4, head_d(cx, 124, CORAL))
    s += caption("walls for the program, not the machine", t_out + 0.5, y=284, fs=13)
    return s


# ---------- card 7: control groups ----------
def use_budget():
    t_grp = T(7, "control group", 0.6)
    t_count = T(7, "counts", 1.6)
    t_mem = T(7, "memory limit", 3.0)
    t_kill = T(7, "may kill", 4.4)
    t_cpu = T(7, "processor limit", 5.4)
    t_up = T(7, "use it up", 6.6)
    t_wait = T(7, "just waits", 8.0)
    s = fade(t_grp, bold(180, 22, "control group", 15, LIME))
    s += rect(8, 34, 344, 232, P, 14, LIME, 1.5)
    for x, name in ((28, "memory"), (206, "processor")):
        s += txt(x + 62, 58, name, 14, LW, weight=600)
    # memory: fills to the line, then the process is killed
    s += fade(t_count, rect(40, 70, 36, 140, MID, 6) + rect(218, 70, 36, 140, MID, 6))
    s += g("up", t_mem, rect(44, 90, 28, 116, LIME, 4))
    s += fade(t_mem, path("M34 90 h48", CORAL, 3) + txt(58, 228, "limit", 12, MUT))
    s += g("up", t_mem, program(94, 120, 64, 34, "prog", fs=13))
    s += pop(t_kill, rect(90, 114, 72, 46, P, 8) + cross(126, 137, r=12, w=5))
    s += fade(t_kill + 0.2, bold(126, 180, "may be killed", 13, CORAL))
    s += g("up", t_up, rect(222, 90, 28, 116, LIME, 4))
    s += fade(t_cpu, path("M212 90 h48", CORAL, 3) + txt(236, 228, "allowance", 12, MUT))
    s += pop(t_cpu, program(272, 120, 66, 34, "prog", fs=13))
    s += pop(t_wait, pause(305, 100, CORAL, 22))
    s += fade(t_wait + 0.2, bold(305, 180, "waits", 14, LIME))
    s += caption("memory kills, processor time waits", t_wait + 0.4, y=290, fs=13)
    return s


# ---------- card 8: image layers ----------
def layer_stack():
    t_img = T(8, "from an image", 0.8)
    t_set = T(8, "set of file changes", 2.2)
    t_top = T(8, "writable layer", 3.8)
    t_change = T(8, "change a file", 5.0)
    t_copy = T(8, "copied up", 5.8)
    t_del = T(8, "delete one", 7.0)
    t_hide = T(8, "hides it", 8.0)
    t_below = T(8, "never change", 9.2)
    s = ""
    layers = [("base files", 232), ("libraries", 196), ("program + config", 160)]
    for i, (n, y) in enumerate(layers):
        s += g("drop", t_img + 0.35 * i, fade(t_img + 0.35 * i, rect(40, y, 280, 30, MID, 6, LIME, 1.5) + txt(52, y + 20, n, 13, LW, "start")))
    s += fade(t_set, txt(326, 154, "image", 13, LIME, "end", weight=600))
    for i, (x, nm) in enumerate(((20, "V1"), (190, "V2"))):
        s += g("drop", t_top + 0.2 * i, fade(t_top + 0.2 * i, rect(x, 70, 150, 62, P, 8, LW, 2) + bold(x + 75, 62, f"{nm} top layer", 13, LW)))
    # copy up: the config file rises from the image into V1's top layer
    s += fade(t_img + 0.8, rect(226, 164, 82, 22, LW, 5) + txt(267, 180, "config", 13, G, code=True))
    chip = rect(30, 78, 82, 22, LIME, 5) + txt(71, 94, "config*", 13, G, code=True)
    s += move(t_copy, 196, 86, chip)
    s += fade(t_change + 0.2, txt(160, 94, "edit", 13, LIME, "end"))
    s += drawn("M267 134 V160", t_change + 0.6, MUT, 2) + fade(t_change + 0.9, head_d(267, 164, MUT) + txt(267, 108, "reads the", 13, MUT) + txt(267, 124, "original", 13, MUT))
    s += pop(t_del, rect(30, 104, 130, 22, CORAL, 5) + txt(95, 120, "hide libraries", 13, INK, weight=600))
    s += fade(t_hide, txt(308, 216, "hidden from V1 only", 12, CORAL, "end"))
    s += caption("layers below are shared, unchanged", t_below, y=286, fs=13)
    return s


# ---------- card 9: Kubernetes ----------
def place_budget():
    t_many = T(9, "many machines", 0.8)
    t_req = T(9, "a request", 2.4)
    t_lim = T(9, "a limit", 3.0)
    t_pick = T(9, "pick a machine", 4.2)
    t_ceil = T(9, "ceiling", 6.0)
    t_vals = T(9, "request is one", 8.0)
    s = rect(100, 14, 160, 44, LW, 8) + bold(180, 33, "V1", 15, G)
    s += fade(t_req, txt(146, 52, f"request {REQUEST}", 13, G, weight=600))
    s += fade(t_lim, txt(214, 52, f"limit {LIMIT}", 13, INK, weight=600))
    for i, u in enumerate(Q.MACHINE_ASKED):
        x = 12 + i * 116
        s += g("up", t_many + 0.2 * i, rect(x, 130, 104, 92, P, 10, MUT, 1.5) + txt(x + 52, 150, f"machine {i + 1}", 13, LW)
               + rect(x + 10, 164, 84, 16, MID, 5) + rect(x + 10, 164, 84 * u / Q.CORES, 16, CORAL if u + REQUEST > Q.CORES else LIME, 5)
               + txt(x + 52, 198, f"{u:g} of {Q.CORES} asked", 12, MUT))
    s += fade(t_pick, path("M180 62 C 180 100, 296 90, 296 122", LIME, 2.5) + head_d(296, 128, LIME))
    s += pop(t_pick + 0.3, tick(296, 213))
    s += fade(t_ceil, rect(40, 238, 280, 34, P, 8, CORAL) + txt(180, 260, f"cpu.max  {LIMIT * 100000} 100000", 14, LW, code=True))
    s += fade(t_ceil + 0.3, path("M296 224 V232", CORAL, 2.5) + head_d(296, 238, CORAL))
    s += fade(t_vals, txt(92, 100, f"toy: {Q.CORES} cores each", 13, MUT))
    return s


# ---------- card 10: the allowance refills ----------
def period_refill():
    t_not = T(10, "allowance", 1.0)
    t_per = T(10, "period is one tenth", 3.4)
    t_lim = T(10, "limit of two", 5.0)
    t_sum = T(10, "added up", 8.0)
    t_spend = T(10, "spend it all", 9.4)
    s = fade(t_not, bold(180, 22, "allowance per period", 14, LW))
    x0, w = 14, 108
    for i in range(3):
        x = x0 + i * (w + 4)
        s += g("up", t_per + 0.25 * i, rect(x, 196, w, 8, LIME if i == 0 else MID, 3) + txt(x + w / 2, 224, f"period {i + 1}", 13, LW))
        s += fade(t_per + 0.25 * i, txt(x + w / 2, 242, f"{Q.PERIOD} ms", 13, MUT))
        s += fade(t_per + 0.25 * i, rect(x + 14, 40, w - 28, 146, P, 8, MUT, 1.5))
    # first tank: eight thread slices stack up to the whole allowance
    slice_h = 140 / THREADS
    for k in range(THREADS):
        y = 183 - (k + 1) * slice_h
        d = t_sum + 0.14 * k if CARDS else t_sum + 0.1 * k
        s += fade(d, rect(32, y + 1.5, 72, slice_h - 2, LIME, 3))
    s += fade(t_lim, bold(68, 120, f"{QUOTA_MS} ms", 16, LW))
    s += fade(t_sum + 1.2, rect(38, 106, 60, 20, G, 5) + bold(68, 121, f"{QUOTA_MS} ms", 14, LIME))
    s += pop(t_spend + 0.3, pause(68, 62, CORAL, 22))
    for i in (1, 2):
        x = x0 + i * (w + 4)
        s += g("up", t_spend + 0.5 + 0.4 * i, rect(x + 18, 43, w - 36, 140, MID, 5))
        s += fade(t_spend + 0.5 + 0.4 * i, txt(x + w / 2, 118, "refilled", 13, LIME, weight=600))
    s += caption(f"limit {LIMIT} = {LIMIT} CPUs' worth of time", t_lim + 0.6, y=276, fs=14)
    return s


# ---------- card 11: run a quarter, freeze the rest ----------
X0, PXMS = 24, 0.4


def burst_freeze():
    t_block = T(11, "a block arrives", 0.5)
    t_eight = T(11, "together they spend", 3.0)
    t_fz = T(11, "freeze for", 5.0)
    t_rep = T(11, "that repeats", 6.4)
    t_done = T(11, "finishes at", 7.4)
    t_free = T(11, "no limit", 8.8)
    t_idle = T(11, "sit idle", 10.6)
    s = fade(t_block, block(10, 8, 22) + txt(40, 25, f"block: {Q.WORK_MS} ms of CPU", 13, LW, "start", weight=600))
    for p in range(9):
        x = X0 + p * Q.PERIOD * PXMS
        s += path(f"M{x:g} 46 V188", MID, 1.5, True)
        if p % 2 == 0:
            s += txt(x, 204, f"{p * Q.PERIOD}", 12, MUT)
    s += txt(352, 222, "ms", 12, MUT, "end")
    for k in range(THREADS):
        y = 50 + k * 17
        s += txt(12, y + 11, f"{k + 1}", 12, MUT)
        s += rect(X0, y, 8 * Q.PERIOD * PXMS, 13, P, 3)
    runs = [(a, b) for a, b, n in SEGS if n]
    frozen = [(a, b) for a, b, n in SEGS if not n]
    step = max(0.1, (t_done - t_rep) / (len(runs) - 1))
    times = [t_eight] + [t_rep + step * i for i in range(len(runs) - 1)]
    for i, (a, b) in enumerate(runs):
        cells = "".join(rect(X0 + a * PXMS, 50 + k * 17, (b - a) * PXMS, 13, LIME, 2) for k in range(THREADS))
        s += fade(times[i], cells)
    for i, (a, b) in enumerate(frozen):
        x, w = X0 + a * PXMS, (b - a) * PXMS
        ice = f'<rect x="{x + 1:g}" y="48" width="{w - 2:g}" height="138" rx="3" fill="#ff6f59" fill-opacity=".45"/>'
        s += fade(t_fz if i == 0 else times[i] + step * 0.5, ice)
    s += during(t_fz, t_rep, bold(X0 + 90, 122, f"frozen {FROZEN_MS} ms", 14, LW))
    s += during(t_eight, t_rep, rect(X0 - 2, 188, 14, 3, LIME, 1) + txt(X0, 222, f"run {RUN_MS}", 12, LIME, "start"))
    xd = X0 + LIM_MS * PXMS
    s += pop(t_done + 0.2, path(f"M{xd:g} 42 V190", CORAL, 3) + bold(xd - 6, 38, f"done at {LIM_MS}", 13, CORAL, "end"))
    xf = X0 + FREE_MS * PXMS
    s += fade(t_free, txt(X0, 240, "no limit", 13, LIME, "start", weight=600))
    s += g("grow", t_free + 0.2, rect(X0, 246, FREE_MS * PXMS, 14, LIME, 3))
    s += fade(t_free + 0.6, bold(xf + 8, 258, f"done at {FREE_MS}", 13, LIME, "start"))
    s += caption("frozen: all 8 cores idle", t_idle, color=CORAL, y=286)
    return s


# ---------- card 12: late for the slot ----------
def slot_late():
    t_slot = T(12, "twelve second slot", 0.8)
    t_due = T(12, "four seconds", 3.0)
    t_arr = T(12, "arrives late", 4.6)
    t_free = T(12, "unlimited", 6.0)
    t_thr = T(12, "throttled", 7.4)
    t_miss = T(12, "without that block", 9.0)
    t_up = T(12, "planned upgrade", 10.8)

    def X(ms):
        return 20 + (ms - 2800) * 320 / 1600

    s = fade(t_slot, txt(180, 20, f"one slot: {Q.SLOT_MS // 1000} seconds", 13, MUT) + rect(20, 30, 320, 10, MID, 4))
    s += fade(t_slot + 0.3, rect(20 + 320 * 2800 / Q.SLOT_MS, 28, 320 * 1600 / Q.SLOT_MS, 14, "none", 3, LIME, 2))
    s += fade(t_slot + 0.3, path(f"M{20 + 320 * 2800 / Q.SLOT_MS:g} 44 L20 68 M{20 + 320 * 4400 / Q.SLOT_MS:g} 44 L340 68", MID, 1.5, True))
    s += path("M20 236 H340", MUT, 2)
    for ms in (Q.GLOAS_DUE_MS, Q.ARRIVE_MS, Q.DUE_MS):
        s += path(f"M{X(ms):g} 236 v6", MUT, 2) + txt(X(ms), 256, f"{ms / 1000:g} s", 13, MUT)
    s += fade(t_due, path(f"M{X(Q.DUE_MS):g} 76 V236", CORAL, 3) + bold(X(Q.DUE_MS) - 8, 84, "vote due", 13, CORAL, "end"))
    s += pop(t_arr, block(X(Q.ARRIVE_MS) - 40, 108, 26))
    s += fade(t_arr, path(f"M{X(Q.ARRIVE_MS):g} 96 V236", LW, 1.5, True) + txt(X(Q.ARRIVE_MS), 92, "block", 13, LW))
    s += fade(t_free, txt(X(Q.ARRIVE_MS) + 4, 118, "no limit", 12, LIME, "start"))
    s += g("grow", t_free + 0.2, rect(X(Q.ARRIVE_MS), 124, (X(Q.ARRIVE_MS + FREE_MS) - X(Q.ARRIVE_MS)), 20, LIME, 3))
    s += pop(t_free + 0.9, tick(X(Q.ARRIVE_MS + FREE_MS) + 14, 134))
    s += fade(t_thr, txt(X(Q.ARRIVE_MS) + 4, 168, "limit 2", 12, CORAL, "start"))
    bars = "".join(rect(X(Q.ARRIVE_MS + a), 174, X(Q.ARRIVE_MS + b) - X(Q.ARRIVE_MS + a), 20, LIME if n else MID, 0) for a, b, n in SEGS)
    s += g("grow", t_thr + 0.2, bars + rect(X(Q.ARRIVE_MS), 174, X(Q.ARRIVE_MS + LIM_MS) - X(Q.ARRIVE_MS), 20, "none", 3, CORAL, 2))
    s += pop(t_miss, cross(X(Q.ARRIVE_MS + LIM_MS) + 14, 184, r=7))
    s += fade(t_miss, bold(180, 282, "the vote misses the block, or is late", 14, CORAL))
    s += fade(t_up, path(f"M{X(Q.GLOAS_DUE_MS):g} 196 V236", CORAL, 2, True) + bold(X(Q.GLOAS_DUE_MS) + 8, 208, "planned:", 12, CORAL, "start")
              + txt(X(Q.GLOAS_DUE_MS) + 8, 224, f"due at {Q.GLOAS_DUE_MS // 1000} s", 12, CORAL, "start"))
    return s


# ---------- card 13: measured ----------
def measured_freeze():
    t_eight = T(13, "eight busy", 0.6)
    t_free = T(13, "no limit", 3.6)
    t_lim = T(13, "limit of two", 5.8)
    t_count = T(13, "kernel counted", 7.8)
    s = fade(t_eight, txt(180, 20, f"measured on one machine", 13, MUT))
    for i in range(int(MV["workers"])):
        s += pop(t_eight + 0.08 * i, rect(30 + i * 38, 34, 30, 30, LW, 6) + bold(45 + i * 38, 54, str(i + 1), 13, G))
    s += fade(t_eight + 0.8, txt(180, 84, f"each needs {MV['cpu_ms_each']} ms of CPU", 13, LW))
    k = 250 / M_LIM
    s += fade(t_free, txt(16, 116, "no limit", 13, LIME, "start", weight=600))
    s += g("grow", t_free + 0.2, rect(16, 124, M_FREE * k, 24, LIME, 5))
    s += fade(t_free + 0.7, bold(16 + M_FREE * k + 10, 142, f"{M_FREE} ms", 15, LW, "start"))
    s += fade(t_lim, txt(16, 176, f"limit of {LIMIT} CPUs", 13, CORAL, "start", weight=600))
    s += g("grow", t_lim + 0.2, rect(16, 184, M_LIM * k, 24, CORAL, 5))
    s += fade(t_lim + 0.7, bold(16 + M_LIM * k + 10, 202, f"{M_LIM} ms", 15, LW, "start"))
    s += pop(t_count, rect(58, 228, 244, 38, P, 10, CORAL) + bold(180, 253, f"throttled periods: {M_THR}", 16, LW))
    s += fade(t_count + 0.3, txt(180, 286, f"{MV['logical_cpus']} logical CPUs, Linux {MV['kernel'].rsplit('.', 1)[0]}", 12, MUT))
    return s


# ---------- card 14: the average hides it ----------
def average_hides():
    t_only = T(14, "only work", 0.8)
    t_avg = T(14, "averaged over", 3.2)
    t_calm = T(14, "looks calm", 5.8)
    t_freeze = T(14, "keeps freezing", 7.0)
    t_count = T(14, "count of throttled", 8.6)
    s = rect(8, 8, 344, 112, P, 12)
    s += txt(20, 30, "CPU used, over one 12 s slot", 13, MUT, "start")
    s += path("M24 100 H336", MUT, 1.5)
    bx = 24 + 312 * Q.ARRIVE_MS / Q.SLOT_MS
    bw = 312 * LIM_MS / Q.SLOT_MS
    s += g("up", t_only, rect(bx, 56, bw, 44, LIME, 2))
    y_avg = 100 - 44 * AVG_PCT / 100
    s += drawn(f"M24 {y_avg:g} H336", t_avg, LW, 3)
    s += fade(t_avg + 0.6, bold(336, 80, f"average: {AVG_PCT}% of limit", 14, LW, "end"))
    s += pop(t_calm, rect(228, 38, 108, 24, LIME, 8) + bold(282, 55, "looks calm", 13, G))
    # zoom into the burst
    s += fade(t_freeze, path(f"M{bx:g} 102 L20 140 M{bx + bw:g} 102 L340 140", CORAL, 1.5, True))
    s += fade(t_freeze, txt(180, 138, "the burst, zoomed in", 13, LW))
    zk = 320 / LIM_MS
    for i, (a, b, n) in enumerate(SEGS):
        s += fade(t_freeze + 0.1 * i, rect(20 + a * zk, 148, (b - a) * zk, 46, LIME if n else CORAL, 1))
    s += fade(t_freeze + 0.8, txt(20, 212, "run", 13, LIME, "start", weight=600) + txt(340, 212, "frozen", 13, CORAL, "end", weight=600))
    s += pop(t_count, rect(52, 228, 256, 42, P, 10, CORAL) + bold(180, 255, f"toy: {THROTTLED} throttled periods", 16, LW))
    return s


# ---------- card 15: give bursts room ----------
def room_burst():
    t_more = T(15, "more threads", 0.3)
    t_32 = T(15, "thirty two", 2.0)
    t_raise = T(15, "raise the limit", 4.0)
    t_200 = T(15, "takes two hundred", 6.0)
    t_req = T(15, "keep the request", 7.4)
    t_price = T(15, "the price", 10.0)
    ms32, _ = Q.run(Q.WORK_MS, 32, LIMIT)
    ms8, _ = Q.run(Q.WORK_MS, THREADS, 8)
    rows = [("8 threads, limit 2", LIM_MS, CORAL, t_more), ("32 threads, limit 2", ms32, CORAL, t_32),
            ("8 threads, limit 8", ms8, LIME, t_raise), ("8 threads, no limit", FREE_MS, LIME, t_200)]
    s = txt(180, 18, "time for one block, toy model", 13, MUT)
    for i, (n, ms, c, t) in enumerate(rows):
        y = 34 + i * 40
        s += fade(t, txt(14, y + 14, n, 13, LW, "start"))
        s += g("grow", t + 0.2, rect(14, y + 20, ms * 0.34, 13, c, 4))
        s += fade(t + 0.6, bold(14 + ms * 0.34 + 8, y + 32, f"{ms} ms", 13, c, "start"))
    s += g("up", t_req, rect(14, 202, 332, 38, P, 10, LIME) + bold(180, 226, "keep the request: your share", 14, LIME))
    s += g("up", t_price, rect(14, 248, 332, 34, P, 10, CORAL) + txt(180, 270, "no limit: a runaway can take spare cores", 13, CORAL))
    return s


# ---------- card 16: replace the container, lose the record ----------
def lost_record():
    t_top = T(16, "top layer", 2.0)
    t_fresh = T(16, "fresh container", 3.2)
    t_gone = T(16, "they are gone", 4.2)
    t_sign = T(16, "record of what", 6.0)
    t_vol = T(16, "persistent volume", 8.0)
    t_out = T(16, "outside the container", 9.0)
    s = txt(90, 18, "record inside", 14, CORAL, weight=600) + txt(270, 18, "record outside", 14, LIME, weight=600)
    s += path("M180 10 V262", MID, 2, True)
    def box(x, y, h, name):
        return walls(x, y, 148, h) + bold(x + 74, y + 20, name, 14, LW)

    def top(x, y):
        return rect(x + 14, y + 30, 120, 40, P, 8, LW, 1.5)

    # left: the record dies with the container
    old = box(16, 30, 92, "V1, old") + top(16, 30) + txt(90, 74, "top layer", 12, MUT)
    s += out(t_gone, old + fade(t_top, rect(38, 80, 104, 18, LIME, 4) + txt(90, 94, "signing record", 13, G, weight=600)))
    s += pop(t_gone, cross(90, 76, r=20, w=6))
    s += fade(t_fresh, box(16, 134, 80, "V1, new") + top(16, 134))
    s += fade(t_fresh + 0.2, txt(90, 180, "top layer", 12, MUT))
    s += pop(t_gone + 0.4, bold(90, 198, "no record", 13, CORAL))
    # right: the record lives on a volume
    old_r = box(196, 30, 92, "V1, old") + path("M270 122 V220", LIME, 2.5)
    s += out(t_out, fade(t_sign, old_r))
    s += fade(t_vol, rect(196, 224, 148, 44, LW, 10) + bold(270, 242, "persistent volume", 13, G) + txt(270, 260, "signing record", 13, G))
    s += fade(t_out + 0.4, box(196, 134, 80, "V1, new") + bold(270, 192, "reads it", 13, LIME))
    s += drawn("M270 222 V202", t_out + 0.9, LIME, 3) + fade(t_out + 1.3, head_d(270, 0, LIME).replace("M270 0 l-5 -9 h10 z", "M270 200 l-5 9 h10 z"))
    s += caption("the record outlives the container", t_out + 1.2, y=290, fs=14)
    return s


FIGS = dict(Cover=cover, IdleCores=idle_cores, WallsBudget=walls_budget, OneClerk=one_clerk, SeeWalls=see_walls,
            UseBudget=use_budget, LayerStack=layer_stack, PlaceBudget=place_budget, PeriodRefill=period_refill,
            BurstFreeze=burst_freeze, SlotLate=slot_late, MeasuredFreeze=measured_freeze,
            AverageHides=average_hides, RoomBurst=room_burst, LostRecord=lost_record)

os.makedirs(OUT, exist_ok=True)
for name, fn in FIGS.items():
    body = fn()
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body.replace("><", ">\n<") + "\n")
print("figures", len(FIGS), "timed" if CARDS else "placeholder timings")
