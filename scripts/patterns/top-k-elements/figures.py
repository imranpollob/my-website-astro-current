"""Generate the top-k-elements short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/patterns/top-k-elements/figures.py src/components/shorts/figures/top-k-elements
Walk times come from public/shorts/top-k-elements/audio/manifest.json (word timings), when it exists.
The heap walks are driven by the tested trace() in top_k.py, and the code cards are read from top_k.py.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from top_k import trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS, K = [4, 9, 2, 7, 3, 5, 8, 1], 3
POINTS, KP = [(3, 1), (-1, 2), (2, -2), (0, 1), (-3, -3)], 2

# ---------- narration word timings ----------
try:
    MAN = json.load(open(os.path.join(ROOT, "public/shorts/top-k-elements/audio/manifest.json")))["cards"]
except FileNotFoundError:
    MAN = []


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def W(title, phrase, nth=0, default=1.0):
    """Start time (s) of the nth occurrence of phrase in the card whose text starts with title."""
    # the manifest text is the card title, then the body; `title` is the start of the body,
    # and occurrences are counted from there
    tk = [norm(w) for w in title.split()]
    for c in MAN:
        words = [norm(w) for w in c["text"].split()]
        starts = [i for i in range(len(words)) if words[i:i + len(tk)] == tk]
        if starts:
            b = starts[0]
            ph = [norm(w) for w in phrase.split()]
            hits = [i for i in range(b, len(words)) if words[i:i + len(ph)] == ph]
            if len(hits) > nth and len(c["words"]) == len(words):
                return c["words"][hits[nth]][0]
            print("WARN: no timing for", repr(phrase), "in", repr(title), file=sys.stderr)
            return default
    if MAN:
        print("WARN: no card titled", repr(title), file=sys.stderr)
    return default


# ---------- helpers (from two-pointers) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        t_el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            t_el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{t_el}</g>'
        parts.append(t_el)
    return "\n".join(parts)


KW = {"def", "if", "elif", "else", "for", "in", "return", "while", "import", "not", "and", "or"}


def code_lines(src_lines):
    """Turn source lines into (indent, [(text, colour)]) with keywords in lime."""
    out = []
    for line in src_lines:
        ind = (len(line) - len(line.lstrip(" "))) // 4
        parts = []
        for tok in re.findall(r"[A-Za-z_]+|[^A-Za-z_]+", line.strip()):
            col = LIME if tok in KW else LW
            if parts and parts[-1][1] == col:
                parts[-1] = (parts[-1][0] + tok, col)
            else:
                parts.append((tok, col))
        out.append((ind, parts))
    return out


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def arrow(x1, y1, x2, y2, d, color=MUT, w=2):
    ang = math.atan2(y2 - y1, x2 - x1)
    a1, a2 = ang + math.radians(150), ang - math.radians(150)
    hx1, hy1 = x2 + 8 * math.cos(a1), y2 + 8 * math.sin(a1)
    hx2, hy2 = x2 + 8 * math.cos(a2), y2 + 8 * math.sin(a2)
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g} M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- moving chips ----------
CW, CH, CFS = 36, 34, 17


class Chip:
    """A value chip that appears, hops between positions (nested move groups) and changes colour (overlays)."""

    def __init__(self, v, pos, appear=None, w=CW, h=CH, fs=CFS, base="on"):
        self.v, self.path, self.appear, self.ov = v, [(None, pos)], appear, []
        self.w, self.h, self.fs, self.base = w, h, fs, base

    def go(self, pos, t):
        if self.path[-1][1] != pos:
            self.path.append((t, pos))

    def mark(self, state, t, off=None):
        self.ov.append((state, t, off))

    def at(self):
        return self.path[-1][1]

    def render(self):
        x, y = self.path[-1][1]
        c = lambda st: cell(x - self.w / 2, y - self.h / 2, self.w, self.h, self.v, st, self.fs)
        body = c(self.base)
        for st, t, off in self.ov:
            el = g("fade", t, c(st))
            body += g("out", off, el) if off is not None else el
        for j in range(len(self.path) - 1, 0, -1):
            t, pos = self.path[j]
            prev = self.path[j - 1][1]
            body = f'<g class="move" style="--d:{t:.2f}s;--dx:{prev[0] - pos[0]:g}px;--dy:{prev[1] - pos[1]:g}px">{body}</g>'
        if self.appear is not None:
            body = g("fade", self.appear, body)
        return body


# ---------- the k = 3 heap scene ----------
NODE = [(180, 100), (124, 166), (236, 166)]          # heap list index -> centre
CMP = (96, 100)                                      # where a new number waits to be compared
BIN_Y = 226


def bin_pos(i):
    return (70 + i * 44, BIN_Y)


def stream_pos(i):
    return (15 + CW / 2 + i * (CW + 6), 27)


def heap_frame(n=3, d=0.0, top_label=True, cls="fade", label="weakest"):
    """Edges, empty slots and the lime frame that marks the top."""
    out = []
    (rx, ry) = NODE[0]
    for i in range(1, n):
        cx_, cy_ = NODE[i]
        out.append(f'<line x1="{rx}" y1="{ry + CH / 2}" x2="{cx_}" y2="{cy_ - CH / 2}" stroke="{MID}" stroke-width="3"/>')
    for i in range(n):
        cx_, cy_ = NODE[i]
        out.append(f'<rect x="{cx_ - CW / 2 - 1}" y="{cy_ - CH / 2 - 1}" width="{CW + 2}" height="{CH + 2}" rx="7" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    out.append(f'<rect x="{rx - 25}" y="{ry - 23}" width="50" height="46" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
    if top_label:
        out.append(txt(rx + 32, ry - 2, "top", 13, LIME, anchor="start", extra=' font-weight="600"'))
        out.append(txt(rx + 32, ry + 14, label, 13, MUT, anchor="start"))
    return g(cls, d, "".join(out))


def bin_label(d=0.0, label="out"):
    return txt(16, BIN_Y + 5, label, 13, MUT, anchor="start", cls="fade", d=d)


def status_panel(d=0.0, y=250, h=40):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="30" y="{y}" width="300" height="{h}" rx="10" fill="{P}"/>'


class HeapScene:
    """Replays trace() events on chips. times[k] = dict of event times for event k."""

    def __init__(self, node, cmp_, binpos, start_pos, key_of=lambda v: v, label_of=str):
        self.node, self.cmp, self.binpos, self.start_pos = node, cmp_, binpos, start_pos
        self.chips, self.slots, self.nbin = [], [], 0
        self.label_of = label_of

    def preset(self, heap_items, bin_items, d=0.0):
        """Chips already in the heap and in the bin when the card opens."""
        for i, it in enumerate(heap_items):
            c = Chip(self.label_of(it), self.node[i], appear=d)
            self.chips.append(c)
            self.slots.append(c)
        for it, st in bin_items:
            c = Chip(self.label_of(it), self.binpos(self.nbin), appear=d, base=st)
            self.nbin += 1
            self.chips.append(c)

    def swaps(self, sw, t, step=0.55):
        for (i, j) in sw:
            a, b = self.slots[i], self.slots[j]
            a.go(self.node[j], t)
            b.go(self.node[i], t)
            self.slots[i], self.slots[j] = b, a
            t += step
        return t

    def event(self, ev, k, tm):
        """tm: arrive, verdict, (out, enter, sift) or (gone) times."""
        c = Chip(self.label_of(ev[1]), self.start_pos(k), appear=tm.get("appear"))
        self.chips.append(c)
        if ev[0] == "push":
            self.slots.append(c)
            c.go(self.node[len(self.slots) - 1], tm["arrive"])
            self.swaps(ev[2], tm.get("sift", tm["arrive"] + 0.6))
        elif ev[0] == "replace":
            c.go(self.cmp, tm["arrive"])
            top = self.slots[0]
            top.mark("bad", tm["verdict"])
            top.go(self.binpos(self.nbin), tm["out"])
            self.nbin += 1
            self.slots[0] = c
            c.go(self.node[0], tm["enter"])
            self.swaps(ev[3], tm.get("sift", tm["enter"] + 0.6))
        else:
            c.go(self.cmp, tm["arrive"])
            c.mark("off", tm["verdict"])
            c.go(self.binpos(self.nbin), tm["gone"])
            self.nbin += 1
        return c

    def render(self):
        return "\n".join(c.render() for c in self.chips)


figs = {}
EVENTS, SNAPS = trace(NUMS, K, key=lambda v: v)

# ---------- Cover: the guarded heap ----------
cv = [heap_frame(3, 0.1, label="weakest")]
for i, v in enumerate([7, 9, 8]):
    cv.append(Chip(v, NODE[i], appear=0.3 + 0.15 * i).render())
cv.append(g("fade", 0.9, cell(CMP[0] - CW / 2 - 40, CMP[1] - CH / 2, CW, CH, 5, "bad", CFS)))
cv.append(arrow(CMP[0] - 22, CMP[1] + 20, CMP[0] - 58, CMP[1] + 70, 1.1, CORAL))
cv.append(txt(16, CMP[1] + 90, "pushed out", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=1.2))
cv.append(caption("Best 3 kept. The weakest guards the door.", 1.5, y=262))
figs["Cover"] = "\n".join(cv)

# ---------- The question: numbers arrive one at a time ----------
TQ = "Eight numbers arrive"
names = ["four", "nine", "two", "seven", "three", "five", "eight", "one"]
tq = [txt(180, 40, "arriving one at a time", 13, MUT, cls="fade", d=0.2)]
for i, v in enumerate(NUMS):
    t = W(TQ, names[i], 1 if names[i] in ("eight", "one") else 0, 1.4 + 0.45 * i)   # "Eight numbers arrive one at a time" comes first
    x = 15 + i * (CW + 6)
    tq.append(f'<rect x="{x}" y="56" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    tq.append(g("move", t, g("fade", t, cell(x, 56, CW, CH, v, "on", CFS))).replace('style="--d', f'style="--dx:40px;--d', 1))
tq_t = W(TQ, "Which three", 0, 5.4)
tq.append(arrow(180, 106, 180, 140, tq_t))
for i in range(3):
    tq.append(g("pop", tq_t + 0.3 + 0.15 * i, f'<rect x="{117 + i * 46}" y="150" width="{CW}" height="{CH}" rx="6" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                f'<text x="{117 + i * 46 + CW / 2}" y="173" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{LIME}">?</text>'))
tq.append(txt(180, 208, "the three largest", 13, MUT, cls="fade", d=tq_t + 0.6))
tq.append(caption("Which three are the largest?", tq_t + 0.9, y=262))
figs["TheQuestion"] = "\n".join(tq)

# ---------- Sort everything ----------
SA = "Sort all eight"
srt = sorted(NUMS)
t_sort = W(SA, "Sort", 0, 0.4) + 0.4
t_take = W(SA, "take", 0, 1.8)
t_even = W(SA, "even", 0, 4.0)
t_cost = W(SA, "costs", 0, 6.0)
sa = [txt(16, 30, "as they came", 13, MUT, anchor="start", cls="fade", d=0.1),
      txt(16, 128, "sorted", 13, MUT, anchor="start", cls="fade", d=t_sort)]
for i, v in enumerate(NUMS):
    j = srt.index(v)
    x_from, x_to = 15 + i * (CW + 6), 15 + j * (CW + 6)
    sa.append(cell(x_from, 40, CW, CH, v, "off", CFS))
    ch = Chip(v, (x_from + CW / 2, 57), appear=0.0)
    ch.go((x_to + CW / 2, 155), t_sort + 0.05 * i)
    if j >= 5:
        ch.mark("hit", t_take)
    else:
        ch.mark("off", t_even)
    sa.append(ch.render())
sa.append(g("fade", t_even, f'<path d="M15 182 v8 h206 v-8" fill="none" stroke="{CORAL}" stroke-width="2"/>'
            + txt(118, 208, "put in order, then thrown away", 13, CORAL, extra=' font-weight="600"')))
sa.append(g("fade", t_take, f'<path d="M225 182 v8 h120 v-8" fill="none" stroke="{LIME}" stroke-width="2"/>'
            + txt(285, 208, "kept", 13, LIME, extra=' font-weight="600"')))
sa.append(caption("n log n steps, and all n numbers at once.", t_cost, y=262, color=MUT))
figs["SortAll"] = "\n".join(sa)

# ---------- In danger: which keeper must a newcomer beat? ----------
ID = "Say you hold"
t_new = W(ID, "arrives", 0, 3.0)
t_beat = W(ID, "beat", 0, 4.5)
t_push = W(ID, "push", 0, 6.5)
idg = [f'<rect class="fade" style="--d:.2s" x="96" y="62" width="168" height="66" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
       txt(180, 50, "your best three", 13, MUT, cls="fade", d=0.2)]
for i, v in enumerate([9, 7, 4]):
    idg.append(cell(110 + i * 50, 78, CW, CH, v, "on", CFS, cls="pop", d=0.4 + 0.2 * i))
idg.append(g("fade", t_new, cell(162, 179, CW, CH, "?", "panel", CFS)).replace(f'fill="{P}"', f'fill="{P}" stroke="{LIME}" stroke-width="2"', 1))
idg.append(arrow(180, 174, 180, 140, t_new + 0.3, LIME))
idg.append(txt(206, 201, "new", 13, MUT, anchor="start", cls="fade", d=t_new))
idg.append(txt(180, 238, "must beat which one?", 15, LW, extra=' font-weight="600"', cls="fade", d=t_beat))
idg.append(txt(180, 262, "pushes out which one?", 15, LW, extra=' font-weight="600"', cls="fade", d=t_push))
figs["InDanger"] = "\n".join(idg)

# ---------- A min heap keeps the smallest on top ----------
MH = "A heap is a small tree"
t_tree = W(MH, "tree", 0, 1.0)
t_par = W(MH, "parent", 0, 2.6)
t_top = W(MH, "smallest", 0, 4.6)
t_read = W(MH, "Reading", 0, 6.0)
t_add = W(MH, "Adding", 0, 7.6)
mh = [g("fade", t_tree, "".join(f'<line x1="180" y1="{NODE[0][1] - 52 + CH / 2}" x2="{x}" y2="{y - 52 - CH / 2}" stroke="{MID}" stroke-width="3"/>' for x, y in NODE[1:]))]
for i, v in enumerate([4, 9, 7]):
    x, y = NODE[i]
    mh.append(cell(x - CW / 2, y - 52 - CH / 2, CW, CH, v, "on", CFS, cls="pop", d=t_tree + 0.2 * i))
mh.append(txt(146, 92, "≤", 16, LIME, extra=' font-weight="600"', cls="fade", d=t_par))
mh.append(txt(214, 92, "≤", 16, LIME, extra=' font-weight="600"', cls="fade", d=t_par))
mh.append(txt(180, 150, "parent no bigger than its children", 13, MUT, cls="fade", d=t_par))
mh.append(g("fade", t_top, f'<rect x="155" y="25" width="50" height="46" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(212, 44, "top", 13, LIME, anchor="start", extra=' font-weight="600"') + txt(212, 60, "smallest", 13, MUT, anchor="start")))
mh.append(g("up", t_read, f'<rect x="16" y="166" width="328" height="34" rx="8" fill="{P}"/>'
            + txt(30, 188, "read the top", 14, LW, anchor="start") + txt(330, 188, "1 step", 14, LIME, anchor="end", extra=' font-weight="600"')))
mh.append(g("up", t_add, f'<rect x="16" y="206" width="328" height="34" rx="8" fill="{P}"/>'
            + txt(30, 228, "add, or remove the top", 14, LW, anchor="start") + txt(330, 228, "about log K", 14, LIME, anchor="end", extra=' font-weight="600"')))
mh.append(caption("Not sorted. Only the top is sure.", t_add + 1.2, y=274, color=MUT))
figs["MinHeap"] = "\n".join(mh)

# ---------- Guard: the top is the weakest keeper ----------
GD = "It sounds backwards"
t_min = W(GD, "min", 0, 2.0)
t_weak = W(GD, "weakest", 0, 4.5)
t_only = W(GD, "only", 0, 6.0)
gd = [heap_frame(3, 0.1, label="weakest"), bin_label(0.1, "")]
for i, v in enumerate([4, 9, 7]):
    gd.append(Chip(v, NODE[i], appear=0.2 + 0.15 * i).render())
gd.append(g("fade", t_weak, f'<rect x="158" y="80" width="44" height="40" rx="8" fill="none" stroke="{LIME}" stroke-width="4"/>'))
gd.append(txt(180, 220, "the best 3 so far", 13, MUT, cls="fade", d=t_min))
gd.append(g("fade", t_only, cell(CMP[0] - CW / 2 - 50, CMP[1] - CH / 2, CW, CH, "?", "panel", CFS)))
gd.append(arrow(CMP[0] - 30, CMP[1], 152, CMP[1], t_only + 0.2, LIME, 2.5))
gd.append(txt(CMP[0] - 50, CMP[1] + 36, "new", 13, MUT, cls="fade", d=t_only))
gd.append(caption("Beat the top, or stay out.", t_only + 0.8, y=266))
figs["Guard"] = "\n".join(gd)

# ---------- Beat the top: 8 arrives at [5, 9, 7] ----------
BT = "The heap holds five"
t_arr = W(BT, "arrives", 0, 2.2)
t_bt = W(BT, "beats", 0, 2.8)
t_nev = W(BT, "never", 0, 5.5)
t_out = W(BT, "Push", 0, 7.5)
t_in = W(BT, "let", 0, 8.4)
t_sink = W(BT, "sinks", 0, 9.6)
t_rise = W(BT, "rises", 0, 11.5)
sc = HeapScene(NODE, CMP, bin_pos, lambda k: (CMP[0] - 60, CMP[1]))
sc.preset(SNAPS[5], [(2, "bad"), (3, "off"), (4, "bad")], d=0.1)
ev = EVENTS[6]
assert ev == ("replace", 8, 5, [(0, 2)])
c8 = sc.event(ev, 6, dict(appear=t_arr - 0.4, arrive=t_arr, verdict=t_nev, out=t_out, enter=t_in, sift=t_sink))
sc.slots[0].mark("hit", t_rise)
bt = [heap_frame(3, 0.0), bin_label(0.0), status_panel(0.0), sc.render(),
      swap_text(180, 275, ["8 arrives", "8 > 5", "5 is out", "8 sinks below 7", "7 is the new top"], [t_arr, t_bt, t_out, t_sink, t_rise],
                fills=[LW, LW, CORAL, LW, LIME])]
figs["BeatTop"] = "\n".join(bt)

# ---------- Skip: 1 arrives at [7, 9, 8] ----------
SK = "Now the heap holds seven"
t_arr = W(SK, "arrives", 0, 2.3)
t_sm = W(SK, "smaller", 0, 3.4)
t_nev = W(SK, "never", 0, 6.5)
t_skip = W(SK, "Skip", 0, 7.6)
sc = HeapScene(NODE, CMP, bin_pos, lambda k: (CMP[0] - 60, CMP[1]))
sc.preset(SNAPS[6], [(2, "bad"), (3, "off"), (4, "bad"), (5, "bad")], d=0.1)
ev = EVENTS[7]
assert ev == ("skip", 1)
sc.event(ev, 7, dict(appear=t_arr - 0.4, arrive=t_arr, verdict=t_nev, gone=t_skip))
sk = [heap_frame(3, 0.0), bin_label(0.0), status_panel(0.0), sc.render(),
      swap_text(180, 275, ["1 arrives", "1 < 7", "1 can never get in", "skipped: no heap work"], [t_arr, t_sm, t_nev, t_skip],
                fills=[LW, LW, MUT, LIME])]
figs["Skip"] = "\n".join(sk)

# ---------- The walk ----------
WK = "Four, nine and two fill"
spoken = {4: "four", 9: "nine", 2: "two", 7: "seven", 3: "three", 5: "five", 8: "eight", 1: "one"}
beats = iter(range(3))
outs = iter(range(3))
loses = iter(range(2))
sc = HeapScene(NODE, CMP, bin_pos, stream_pos)
status, st_t, st_f = [], [], []
dflt = 2.0
for k, ev in enumerate(EVENTS):
    v = ev[1]
    ta = W(WK, spoken[v], 0, dflt)
    if ev[0] == "push":
        tm = dict(arrive=ta)
        if ev[2]:
            tm["sift"] = W(WK, "rises", 0, ta + 1.0)
        status.append(f"heap not full: add {v}"); st_t.append(ta); st_f.append(LW)
        if ev[2]:
            status.append(f"{v} rises to the top"); st_t.append(tm["sift"]); st_f.append(LIME)
        dflt = ta + 0.9
    elif ev[0] == "replace":
        n = next(beats)
        tv = W(WK, "beats", n, ta + 0.4)
        to = W(WK, "out", next(outs), tv + 1.0)
        tm = dict(arrive=ta, verdict=tv, out=to, enter=to + 0.25, sift=to + 0.8)
        status.append(f"{v} > {ev[2]}: {ev[2]} is out"); st_t.append(tv); st_f.append(LW)
        dflt = to + 1.0
    else:
        tv = W(WK, "loses", next(loses), ta + 0.4)
        tm = dict(arrive=ta, verdict=tv, gone=tv + 0.7)
        status.append(f"{v} < {SNAPS[k][0]}: skip {v}"); st_t.append(tv); st_f.append(MUT)
        dflt = tv + 1.4
    sc.event(ev, k, tm)
t_left = W(WK, "left", 0, dflt + 0.6)
for c in sc.slots:
    c.mark("hit", t_left)
status.append("best three: 9, 8, 7"); st_t.append(t_left); st_f.append(LIME)
wk = [g("fade", 0.0, "".join(f'<rect x="{stream_pos(i)[0] - CW / 2}" y="10" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>' for i in range(8))),
      heap_frame(3, 0.0), bin_label(0.0), status_panel(0.0), sc.render(),
      swap_text(180, 275, status, st_t, fills=st_f)]
assert [c.v for c in sc.slots] == [str(x) for x in SNAPS[-1]]
figs["Walk"] = "\n".join(wk)

# ---------- Cost: bars to scale ----------
N, KK = 100_000, 10
sort_steps, heap_steps = N * math.log2(N), N * math.log2(KK)
CO = "Every number gets"
t_nk = W(CO, "walk", 0, 3.0)
t_mem = W(CO, "holds", 0, 7.0)
t_k = W(CO, "When", 0, 11.0)
wsort, wheap = 328, 328 * heap_steps / sort_steps
co = [txt(180, 24, "n = 100,000 numbers, K = 10", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 52, "steps: sort everything, n log n", 13, MUT, anchor="start", cls="fade", d=0.3),
      f'<rect class="grow" style="--d:.4s" x="16" y="60" width="{wsort}" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 100, f"about {round(sort_steps, -5):,.0f}", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.0),
      txt(16, 120, "steps: heap of K, n log K", 13, MUT, anchor="start", cls="fade", d=t_nk),
      f'<rect class="grow" style="--d:{t_nk + 0.1:.2f}s" x="16" y="128" width="{wheap:.1f}" height="22" rx="5" fill="{LIME}"/>',
      txt(28 + wheap, 145, f"about {round(heap_steps, -4):,.0f}", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_nk + 0.5),
      txt(16, 182, "numbers kept in memory", 13, MUT, anchor="start", cls="fade", d=t_mem),
      g("fade", t_mem + 0.2, txt(16, 206, "sort: 100,000", 14, CORAL, anchor="start", extra=' font-weight="600"')
        + txt(344, 206, "heap: 10", 14, LIME, anchor="end", extra=' font-weight="600"')),
      caption("K close to n? Just sort.", t_k, y=246, color=MUT),
      caption("Bars drawn to scale.", t_k + 0.4, y=280, color=MUT)]
figs["Cost"] = "\n".join(co)

# ---------- Code cards, read from the tested file ----------
SRC = open(os.path.join(HERE, "top_k.py")).read().split("\n")


def func_src(name):
    i = next(j for j, l in enumerate(SRC) if l.startswith(f"def {name}("))
    out = [SRC[i]]
    for l in SRC[i + 1:]:
        if l and not l.startswith(" "):
            break
        if l.strip():
            out.append(l)
    return out


LARGEST = ["import heapq"] + func_src("top_k_largest")
CLOSEST = ["import heapq"] + func_src("k_closest")
CL = "Python's heap functions keep"
figs["CodeLargest"] = code_window(code_lines(LARGEST), y0=8, lh=21, hl=(7, 9), hl_d=W(CL, "Push", 0, 4.0))
CC = "Python's heap is a min heap"
figs["CodeClosest"] = code_window(code_lines(CLOSEST), y0=6, lh=20, hl=(8, 10), hl_d=W(CC, "flipped", 0, 3.5))

# ---------- Closest points: grid scene ----------
U, OX, OY = 22, 88, 110


def gp(p):
    return (OX + p[0] * U, OY - p[1] * U)


def dist(p):
    return p[0] * p[0] + p[1] * p[1]


def grid(d=0.0):
    out = []
    for i in range(-3, 4):
        out.append(f'<line x1="{OX + i * U}" y1="{OY - 3 * U}" x2="{OX + i * U}" y2="{OY + 3 * U}" stroke="{MID}" stroke-width="1"/>')
        out.append(f'<line x1="{OX - 3 * U}" y1="{OY + i * U}" x2="{OX + 3 * U}" y2="{OY + i * U}" stroke="{MID}" stroke-width="1"/>')
    out.append(f'<line x1="{OX}" y1="{OY - 3 * U - 6}" x2="{OX}" y2="{OY + 3 * U + 6}" stroke="{MUT}" stroke-width="1.5"/>')
    out.append(f'<line x1="{OX - 3 * U - 6}" y1="{OY}" x2="{OX + 3 * U + 6}" y2="{OY}" stroke="{MUT}" stroke-width="1.5"/>')
    out.append(f'<circle cx="{OX}" cy="{OY}" r="5" fill="{LIME}"/>')
    return g("fade", d, "".join(out))


PNODE = [(282, 90), (282, 156)]
PCMP = (214, 90)
PBIN_Y = 214


def pbin(i):
    return (230 + i * 44, PBIN_Y)


def pframe(d=0.0):
    (rx, ry) = PNODE[0]
    out = [f'<line x1="{rx}" y1="{ry + CH / 2}" x2="{rx}" y2="{PNODE[1][1] - CH / 2}" stroke="{MID}" stroke-width="3"/>']
    for (x, y) in PNODE:
        out.append(f'<rect x="{x - CW / 2 - 1}" y="{y - CH / 2 - 1}" width="{CW + 2}" height="{CH + 2}" rx="7" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    out.append(f'<rect x="{rx - 25}" y="{ry - 23}" width="50" height="46" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    out.append(txt(rx, ry - 32, "top: farthest", 13, CORAL, extra=' font-weight="600"'))
    out.append(txt(rx + 30, 160, "max", 13, MUT, anchor="start"))
    out.append(txt(rx + 30, 176, "heap", 13, MUT, anchor="start"))
    return g("fade", d, "".join(out))


# Setup card
CS = "Find the two points closest"
t_pts = W(CS, "points", 0, 0.8)
t_far = W(CS, "farthest", 0, 3.5)
t_sq = W(CS, "squared", 0, 8.0)
cs = [grid(0.1), txt(OX, 28, "center", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.3)]
for i, p in enumerate(POINTS):
    x, y = gp(p)
    tp = t_pts + 0.3 * i
    cs.append(f'<circle class="pop" style="--d:{tp:.2f}s" cx="{x}" cy="{y}" r="6" fill="{LW}"/>')
    lx, ly, an = (x + 10, y - 9, "start") if p[0] < 3 else (x, y + 22, "middle")   # the label of the point at x = 3 goes below it
    cs.append(txt(lx, ly, str(dist(p)), 13, LW, anchor=an, extra=' font-weight="600"', cls="fade", d=t_sq + 0.6 + 0.15 * i))
cs.append(pframe(t_far))
cs.append(g("fade", t_sq, f'<rect x="30" y="238" width="300" height="44" rx="10" fill="{P}"/>'
            f'<text x="180" y="266" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LW}">d = x·x + y·y</text>'))
cs.append(txt(352, 226, "keep K = 2", 13, MUT, anchor="end", cls="fade", d=t_far))
figs["ClosestSetup"] = "\n".join(cs)

# Closest walk
CW_T = "Points at ten and five"
PEV, PSNAP = trace(POINTS, KP, key=lambda p: -dist(p))
sp_word = {10: "ten", 5: "five", 8: "Eight", 1: "One", 18: "Eighteen"}
sc = HeapScene(PNODE, PCMP, pbin, lambda k: gp(POINTS[k]), label_of=lambda p: str(dist(p)))
closer = iter(range(2))
outs = iter(range(2))
status, st_t, st_f = [], [], []
pt_marks = []
dflt = 1.0
for k, ev in enumerate(PEV):
    p = ev[1]
    ta = W(CW_T, sp_word[dist(p)], 0, dflt)
    if ev[0] == "push":
        tm = dict(appear=ta - 0.3, arrive=ta + 0.25)
        status.append(f"heap not full: add {dist(p)}"); st_t.append(ta); st_f.append(LW)
        dflt = ta + 0.9
    elif ev[0] == "replace":
        tv = W(CW_T, "closer", next(closer), ta + 0.4)
        to = W(CW_T, "out", next(outs), tv + 1.0)
        tm = dict(appear=ta - 0.3, arrive=ta + 0.1, verdict=tv, out=to, enter=to + 0.25, sift=to + 0.8)
        status.append(f"{dist(p)} < {dist(ev[2])}: {dist(ev[2])} is out"); st_t.append(tv); st_f.append(LW)
        pt_marks.append((ev[2], CORAL, to))
        dflt = to + 1.0
    else:
        tv = W(CW_T, "farther", 0, ta + 0.4)
        tm = dict(appear=ta - 0.3, arrive=ta + 0.1, verdict=tv, gone=W(CW_T, "skip", 0, tv + 0.8))
        status.append(f"{dist(p)} > {dist(PSNAP[k][0])}: skip it"); st_t.append(tv); st_f.append(MUT)
        pt_marks.append((p, MID, tm["gone"]))
        dflt = tv + 1.4
    sc.event(ev, k, tm)
t_end = W(CW_T, "closest", 0, dflt + 0.6)
for c in sc.slots:
    c.mark("hit", t_end)
for p in PSNAP[-1]:
    pt_marks.append((p, LIME, t_end))
status.append("closest two: 5 and 1"); st_t.append(t_end); st_f.append(LIME)
assert sorted(dist(p) for p in PSNAP[-1]) == [1, 5]
cw = [grid(0.0), pframe(0.0), txt(204, PBIN_Y + 5, "out", 13, MUT, anchor="end", cls="fade", d=0.0),
      "".join(f'<circle cx="{gp(p)[0]}" cy="{gp(p)[1]}" r="6" fill="{LW}"/>' for p in POINTS),
      "".join(f'<circle class="fade" style="--d:{t:.2f}s" cx="{gp(p)[0]}" cy="{gp(p)[1]}" r="7" fill="{col}"/>' for p, col, t in pt_marks),
      status_panel(0.0, y=244, h=40), sc.render(), swap_text(180, 269, status, st_t, fills=st_f)]
figs["ClosestWalk"] = "\n".join(cw)

# ---------- Where it shows up ----------
VA = "For the K smallest"
t_v1, t_v2, t_v3 = W(VA, "smallest", 0, 0.3), W(VA, "frequent", 0, 4.5), W(VA, "third", 0, 9.5)


def panel(y, title, d, body):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="86" rx="10" fill="{P}"/>'
             f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}')


def mini(x, y, v, st="on"):
    return cell(x, y, 30, 28, v, st, 14)


va = [
    panel(4, "K smallest: a max heap", t_v1,
          mini(22, 44, 6, "bad") + mini(58, 44, 2) + mini(94, 44, 3)
          + txt(140, 63, "top: the largest keeper", 13, MUT, anchor="start")),
    panel(98, "K most frequent: count, then heap", t_v2,
          f'<text x="22" y="{98 + 56}" class="code" font-size="14" fill="{LW}">a×3  b×1  c×2</text>'
          + f'<text x="150" y="{98 + 56}" font-size="14" fill="{MUT}">→ min heap of counts</text>'),
    panel(192, "Kth smallest: read the top", t_v3,
          mini(22, 232, 6, "hit") + mini(58, 232, 2) + mini(94, 232, 3)
          + txt(140, 251, "K = 3: the 3rd smallest is 6", 13, MUT, anchor="start")),
]
figs["Variants"] = "\n".join(va)

# ---------- Spot it ----------
SI = "Look for words like"
items = ["Top K, K largest or K smallest", "K closest or K most frequent", "A long list or a stream", "Only the best few matter"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(g("up", 0.2 + 0.35 * k, f'<rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
                f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
                f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text>'))
t_ask = W(SI, "Which", 0, 6.0)
sp.append(g("pop", t_ask, f'<rect x="8" y="222" width="344" height="62" rx="12" fill="{LIME}"/>'
            f'<text x="180" y="248" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which keeper goes first?</text>'
            f'<text x="180" y="270" text-anchor="middle" font-size="13" fill="{G}">Put it on top of the heap.</text>'))
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert ' id="' not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
