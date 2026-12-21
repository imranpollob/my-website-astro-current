"""Generate the lc-merge-k-sorted-lists short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-merge-k-sorted-lists/figures.py src/components/shorts/figures/lc-merge-k-sorted-lists
Walk timings come from the narration's word timings (public/shorts/lc-merge-k-sorted-lists/audio/manifest.json).
Before narration, times are estimated from the card text in the YAML.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (heap_comparisons, one_at_a_time_comparisons, pairs_comparisons, trace_heap,  # noqa: E402
                      trace_one_at_a_time, trace_pairs)

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-merge-k-sorted-lists"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = "/tmp/claude-1000/problems-lc-merge-k-sorted-lists/draft.yaml"
YTXT = open(YAML_PATH).read()


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def card_text(title):
    m = re.search(r"title: " + re.escape(title) + r"\n\s+text: (.*)\n", YTXT)
    return title + " " + m.group(1) if m else None


def at(title, word, n=1):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title.
    Without a recording, estimated from the card's text at about 0.33 s a word."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            assert len(toks) == len(c["words"]), title
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            assert len(hits) >= n, (title, word, n)
            return hits[n - 1]
    text = card_text(title)
    assert text, ("no card", title)
    if MAN:
        print("WARNING: no recording for", title, file=sys.stderr)
    toks = text.split()
    hits = [i for i, t in enumerate(toks) if norm(t) == norm(word)]
    assert len(hits) >= n, (title, word, n)
    return 0.3 + 0.33 * hits[n - 1]


def increasing(ts, gap, what):
    for a, b in zip(ts, ts[1:]):
        assert b - a >= gap - 1e-9, (what, ts)
    return ts


# ---------- helpers (from the two-pointers and lc-merge-two-sorted-lists templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def code_txt(x, y, s, fs=15, fill=LW, anchor="start", cls="fade", d=0.0, weight="600"):
    return f'<text class="{cls} code" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def out_g(inner, d):
    return f'<g class="out" style="--d:{d:.2f}s">{inner}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    increasing(times, 0.4, ("swap", values))
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = out_g(el, times[k + 1] - 0.05)
        parts.append(el)
    return "\n".join(parts)


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    increasing(times, 0.5, "walk")
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def panel(y=232, h=40, d=0.3, x=24, w=312, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


def ring(x, y, color=LIME, r=20, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def code_window(lines, y0=8, h=None, fs=13, lh=18, top=34, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + top + 8)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + top + i * lh
        width = 14 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= w - 6, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- list pieces ----------
# One look per list, so a node shows where it came from: light, lime, light ring, lime ring.
STY = [(LW, G, LW), (LIME, G, LIME), (P, LW, LW), (P, LIME, LIME)]


def node(x, y, v, s=0, r=14, fs=15, cls="", d=None):
    fill, ink, stroke = STY[s]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def harrow(x0, x1, y, color=MUT, w=2.5, head=7):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * head
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - head * 0.7:g} L{bx:g} {y + head * 0.7:g} z" fill="{color}"/>')


def arrow_between(xa, xb, y, color=MUT, r=14, m=3, head=7):
    return harrow(xa + r + m, xb - r - m, y, color, head=head)


def none_txt(x, y, color=MUT, fs=12):
    return f'<text class="code" x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{color}">None</text>'


def chain(xs, y, vals, styles, color=MUT, none_x=None, r=14, fs=15, head=7, m=3):
    """Nodes at xs with forward arrows; None at none_x when given."""
    n = len(vals)
    out = [arrow_between(xs[k], xs[k + 1], y, color, r, m, head) for k in range(n - 1)]
    if none_x is not None:
        out.append(harrow(xs[n - 1] + r + m, none_x - 16, y, color, head=head))
        out.append(none_txt(none_x, y))
    out += [node(xs[k], y, v, styles[k], r, fs) for k, v in enumerate(vals)]
    return "\n".join(out)


def dn_ptr(x, label, y, r=13, color=LIME):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-6 10 h12 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 25}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


figs = {}

# ---------- the example ----------
LISTS = [[3, 7], [5], [1, 5, 9], [2, 8]]
NAMES = ["list1", "list2", "list3", "list4"]
ANS = sorted(v for l in LISTS for v in l)
STEPS = trace_heap(LISTS)
assert [(v, i, p) for v, i, p, _ in STEPS] == [
    (1, 2, 5), (2, 3, 8), (3, 0, 7), (5, 1, None), (5, 2, 9), (7, 0, None), (8, 3, None), (9, 2, None)]
ANS_S = [i for _, i, _, _ in STEPS]          # which list each answer node came from
assert [v for v, *_ in STEPS] == ANS == [1, 2, 3, 5, 5, 7, 8, 9]

# ---------- Cover: three lists in, one list out ----------
CL = [[2, 7], [1, 4], [3, 6]]
CANS = [1, 2, 3, 4, 6, 7]
CANS_S = [1, 0, 2, 1, 2, 0]
assert [v for v, *_ in trace_heap(CL)] == CANS and [i for _, i, _, _ in trace_heap(CL)] == CANS_S
CX = [40, 90, 140, 190, 240, 290, 336]
IX = [130, 180, 226]
cov = [txt(8, 22, "input", 13, MUT, anchor="start")]
for i, (vals, y) in enumerate(zip(CL, [46, 88, 130])):
    cov.append(cls_g(chain(IX, y, vals, [i] * len(vals), none_x=IX[2]), "up", 0.1 + 0.1 * i))
cov.append(f'<g class="fade" style="--d:.9s"><path d="M180 154 V174" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/><path d="M180 184 l-8 -12 h16 z" fill="{LIME}"/></g>')
cov.append(txt(8, 206, "answer", 13, MUT, anchor="start", cls="fade", d=1.1))
cov.append(cls_g(chain(CX, 238, CANS, CANS_S, color=LIME, none_x=CX[6]), "up", 1.2))
figs["Cover"] = "\n".join(cov)

# ---------- The problem: four chains joined by hand ----------
T = "Join four sorted chains into one."
t_four = at(T, "four", 2)
t_join = at(T, "Join", 2)
t_single = at(T, "single", 1)
t_only = at(T, "Only", 1)
PRY = [26, 62, 98, 134]
PRX = [80, 122, 164, 212]
PMX = [22 + 39 * k for k in range(8)]
PMY = 210
pb = [txt(8, PRY[i] + 5, NAMES[i], 13, MUT, anchor="start", cls="fade", d=0.2 + 0.15 * i) for i in range(4)]
pb += [cls_g(chain(PRX, PRY[i], LISTS[i], [i] * len(LISTS[i]), none_x=PRX[len(LISTS[i])]), "up", 0.3 + 0.15 * i) for i in range(4)]
pb.append(cls_g(txt(352, PRY[0] + 5, "4 lists", 13, LIME, anchor="end", extra=' font-weight="600"'), "pop", t_four))
pb.append(txt(8, 178, "one chain, smallest first", 13, MUT, anchor="start", cls="fade", d=t_join))
pt = [t_single + 0.2 + 0.35 * k for k in range(8)]
pb += [cls_g(node(PMX[k], PMY, v, ANS_S[k], r=14), "pop", pt[k]) for k, v in enumerate(ANS)]
pb += [cls_g(arrow_between(PMX[k], PMX[k + 1], PMY, LIME, r=14, m=2, head=5), "fade", pt[k + 1] - 0.1) for k in range(7)]
pb.append(cls_g(harrow(PMX[7] + 16, 321, PMY, LIME, head=5) + none_txt(337, PMY), "fade", pt[7] + 0.3))
pb.append(caption("Same nodes. New arrows.", t_only, y=270))
figs["TheProblem"] = "\n".join(pb)

# ---------- The rules ----------
RT = "Up to ten thousand lists and nodes."
r_there = at(RT, "There", 1)
r_so = at(RT, "So", 1)
r_outer = at(RT, "outer", 1)
r_values = at(RT, "Values", 1)
ru = [f'<g class="up" style="--d:{r_there - 0.3:.2f}s"><rect x="8" y="6" width="344" height="100" rx="12" fill="{P}"/></g>',
      txt(20, 26, "how many", 12, MUT, anchor="start", cls="fade", d=r_there - 0.2),
      bold(20, 50, "lists: up to 10,000", 16, LW, anchor="start", cls="fade", d=r_there),
      bold(20, 74, "nodes in all: up to 10,000", 16, LW, anchor="start", cls="fade", d=r_there + 1.2),
      bold(20, 96, "so 10,000 lists of one node is allowed", 14, LIME, anchor="start", cls="fade", d=r_so)]
for ry, label, a, b, t in [(114, "empty", "[]  or  [[], []]", "None", r_outer), (198, "repeats", "[[4], [4]]", "[4, 4]", r_values)]:
    ru.append(f'<g class="up" style="--d:{t - 0.3:.2f}s"><rect x="8" y="{ry}" width="344" height="76" rx="12" fill="{P}"/></g>')
    ru.append(txt(20, ry + 22, label, 12, MUT, anchor="start", cls="fade", d=t - 0.2))
    ru.append(code_txt(20, ry + 54, a, 17, LW, d=t))
    ru.append(f'<path class="fade" style="--d:{t + 0.9:.2f}s" d="M204 {ry + 48} h26 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    ru.append(code_txt(246, ry + 54, b, 17, LIME, cls="pop", d=t + 1.1))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: only the fronts can be next ----------
FT = "Which nodes could come next?"
f_nothing = at(FT, "nothing", 1)
f_always = at(FT, "always", 1)
f_four = at(FT, "four", 1)
f_take = at(FT, "take", 1)
f_new = at(FT, "new", 1)
FRY = [30, 72, 114, 156]
FRX = [84, 132, 180]
fr = [txt(8, FRY[i] + 5, NAMES[i], 13, MUT, anchor="start") for i in range(4)]
fr += [chain(FRX, FRY[i], LISTS[i], [i] * len(LISTS[i])) for i in (0, 1, 3)]
fr.append(chain(FRX[1:], FRY[2], LISTS[2][1:], [2, 2]))
# behind each front: same or bigger
for i in range(4):
    n = len(LISTS[i])
    if n > 1:
        x0, x1 = FRX[1] - 21, FRX[n - 1] + 21
        fr.append(cls_g(f'<rect x="{x0}" y="{FRY[i] - 19}" width="{x1 - x0}" height="38" rx="19" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>', "fade", f_nothing + 0.3 * i))
fr.append(cls_g(bold(352, FRY[0] + 5, "≥ its front", 13, MUT, anchor="end"), "fade", f_nothing + 0.6))
# rings on the fronts
fr += [cls_g(ring(FRX[0], FRY[i], LIME, 20), "pop", f_always + 0.25 * i) for i in (0, 1, 3)]
# take the smallest front: 1 from list3; only list3 gets a new front
fr.append(out_g(node(FRX[0], FRY[2], 1, 2) + arrow_between(FRX[0], FRX[1], FRY[2]) + cls_g(ring(FRX[0], FRY[2], LIME, 20), "pop", f_always + 0.5), f_take + 0.1))
fr.append(cls_g(ring(FRX[1], FRY[2], LIME, 20) + bold(FRX[2] + 26, FRY[2] - 22, "new front", 13, LIME, anchor="start"), "pop", f_new))
fr.append(cls_g(bold(352, FRY[2] + 5, "took 1 ✓", 14, LIME, anchor="end"), "fade", f_take + 0.4))
fr.append(panel(y=196, h=76, d=0.3, x=8, w=344))
fr.append(swap_text(180, 226, ["each list is in order", "behind a front: same or bigger", "the next node is a front", "4 lists: 4 fronts to check", "take 1: only list3 moves on"],
                    [0.4, f_nothing, f_always, f_four, f_take], fs=16, fills=[LW, LW, LIME, LIME, LIME]))
fr.append(swap_text(180, 254, [" ", "the other 3 fronts stay the same"], [0.4, f_new + 0.3], fs=14, fills=[LW, MUT]))
figs["Fronts"] = "\n".join(fr)

# ---------- The obvious way: merge the lists in, one at a time ----------
OT = "Merge the lists in, one at a time."
o_m1 = at(OT, "merge", 1)
o_m2 = at(OT, "merge", 2)
o_four = at(OT, "four", 1)
o_last = at(OT, "last", 1)
ONE = trace_one_at_a_time(LISTS)
assert [r for r, _ in ONE] == [[3, 7], [3, 5, 7], [1, 3, 5, 5, 7, 9], ANS]
ORY = [20, 50, 80, 110]
ORX = [70, 104, 138]
ON = []
for i in range(4):
    t_used = [o_m1, o_m1, o_m2, o_four][i]
    body = txt(8, ORY[i] + 5, NAMES[i], 13, MUT, anchor="start") + chain(ORX, ORY[i], LISTS[i], [i] * len(LISTS[i]), r=12, fs=13, head=5, m=2)
    ON.append(f'<g class="gone" style="--d:{t_used + 0.6:.2f}s">{body}</g>')


def src_styles(vals_by_list, result):
    """Which list each node of result came from, taking equal values in list order (a stable merge)."""
    pool = {}
    for i, vals in enumerate(vals_by_list):
        for v in vals:
            pool.setdefault(v, []).append(i)
    return [pool[v].pop(0) for v in result]


RX8 = [66 + 36 * k for k in range(8)]
rows = [([3, 5, 7], 158, "1 + 2", o_m1 + 0.3), ([1, 3, 5, 5, 7, 9], 206, "+ list3", o_m2 + 0.3), (ANS, 254, "+ list4", o_four + 0.3)]
for k, (vals, y, label, t) in enumerate(rows):
    sty = src_styles(LISTS[:k + 2], vals)
    body = txt(8, y + 5, label, 13, MUT, anchor="start") + chain(RX8, y, vals, sty, color=LIME, r=13, fs=14, head=5, m=2)
    el = cls_g(body, "up", t)
    if k < 2:
        el = f'<g class="gone" style="--d:{rows[k + 1][3] + 0.5:.2f}s">{el}</g>'
    ON.append(el)
ON.append(cls_g(bold(352, ORY[0] + 5, "merge 3 times", 13, LIME, anchor="end"), "fade", o_m2 - 0.4))
ON.append(cls_g(bold(352, 282, "answer ✓", 14, LIME, anchor="end"), "pop", o_last))
figs["OneByOne"] = "\n".join(ON)

# ---------- The cost: the growing result is walked again ----------
CT = "The result is walked again in every merge."
c_each = at(CT, "Each", 1)
c_nodes = at(CT, "nodes", 1)
c_ten = at(CT, "ten", 1)
c_fifty = at(CT, "fifty", 1)
KS = 8
per = [c for _, c in trace_one_at_a_time([[v] for v in range(KS)])]
assert per == list(range(KS))          # merge number m compares m - 1 times
WORST = one_at_a_time_comparisons([[v] for v in range(300)])
assert WORST == 300 * 299 // 2
BIG = 10000 * 9999 // 2
assert BIG == 49_995_000
cw = []
cw.append(txt(8, 20, "8 lists of one node each", 13, MUT, anchor="start", cls="fade", d=0.2))
cw.append(txt(268, 20, "compares", 13, MUT, anchor="middle", cls="fade", d=0.2))
row_t = [c_each + 0.3 * m for m in range(KS)]
for m in range(KS):
    y = 40 + 21 * m
    dots = []
    for j in range(m + 1):
        x = 40 + 22 * j
        if j < m:
            dots.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{CORAL}"/>')
        else:
            dots.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{LIME}"/>')
    body = "".join(dots) + bold(268, y + 5, str(per[m]), 14, CORAL if per[m] else MUT)
    cw.append(cls_g(body, "fade", row_t[m]))
cw.append(cls_g(f'<rect x="28" y="28" width="24" height="{21 * KS + 4}" rx="12" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="4 4"/>'
                + bold(64 + 22 * 3, 52, "list1: walked 7 times", 13, LW, anchor="start"), "fade", c_nodes))
cw.append(cls_g(bold(268, 40 + 21 * KS + 6, f"{sum(per)} in all", 14, CORAL), "fade", row_t[-1] + 0.6))
cw.append(panel(y=226, h=60, d=c_ten - 0.3, x=8, w=344, stroke=CORAL))
cw.append(bold(180, 250, "10,000 lists of one node", 15, LW, cls="fade", d=c_ten))
cw.append(bold(180, 274, "about 50,000,000 comparisons", 16, CORAL, cls="fade", d=c_fifty))
figs["Rewalk"] = "\n".join(cw)

# ---------- the merge board: lists on the left, the heap on the right, the merged chain below ----------
BRY = [30, 68, 106, 144]
BRX = [72, 112, 152]
SLX = 222                      # heap slot for each list, on that list's row
HBX, HBY, HBW, HBH = 186, 8, 166, 158
MY = 206
DUMX = 19
MX = [56 + 40 * k for k in range(8)]
NODE_R = 13
M_R = 13


def heap_box(d=None, label="min-heap"):
    body = [f'<rect x="{HBX}" y="{HBY}" width="{HBW}" height="{HBH}" rx="12" fill="{P}"/>']
    body += [f'<circle cx="{SLX}" cy="{BRY[i]}" r="16" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 3"/>' for i in range(4)]
    body.append(bold(306, 30, label, 13, MUT))
    body.append(txt(306, 48, "one front", 12, MUT))
    body.append(txt(306, 63, "per list", 12, MUT))
    s = "\n".join(body)
    return cls_g(s, "fade", d) if d is not None else s


def list_labels():
    return [txt(8, BRY[i] + 5, NAMES[i], 13, MUT, anchor="start") for i in range(4)]


def dummy_box():
    return (f'<rect x="{DUMX - 11}" y="{MY - 11}" width="22" height="22" rx="5" fill="{P}" stroke="{LW}" stroke-width="2" stroke-dasharray="4 3"/>'
            + txt(8, MY - 20, "dummy", 12, LW, anchor="start", extra=' font-weight="600"'))


def board_scene(t_push0, t_pop, t_push, ring_t0, n_steps=8):
    """Every node's path: list -> heap slot -> merged row. t_push0[i]: list i's front goes in.
    t_pop[k], t_push[k]: times of pop k and its push (None: nothing to push). Only the first n_steps pops are shown."""
    el = []
    left = {}                  # (i, j) -> time the node leaves its list row
    for i, vals in enumerate(LISTS):
        left[(i, 0)] = t_push0[i]
    path = {(i, j): [((BRX[j], BRY[i]), None)] for i, vals in enumerate(LISTS) for j in range(len(vals))}
    for i in range(4):
        path[(i, 0)].append(((SLX, BRY[i]), t_push0[i]))
    nxt = [0] * 4
    tops = []                  # (time, list index of the top, or None)
    for k, (v, i, pushed, heap_after) in enumerate(STEPS[:n_steps]):
        j = nxt[i]
        path[(i, j)].append(((MX[k], MY), t_pop[k]))
        nxt[i] += 1
        if pushed is not None:
            path[(i, j + 1)].append(((SLX, BRY[i]), t_push[k]))
            left[(i, j + 1)] = t_push[k]
        t_after = (t_push[k] if pushed is not None else t_pop[k]) + 0.45
        tops.append((t_after, heap_after[0][1] if heap_after else None))
    for (i, j), p in path.items():
        pos = [q for q, _ in p]
        times = [t for _, t in p[1:]]
        el.append(walk(node(pos[-1][0], pos[-1][1], LISTS[i][j], i, r=M_R, fs=14), pos, times))
    # list arrows fade as their node leaves the row
    arrows = []
    for i, vals in enumerate(LISTS):
        for j in range(len(vals) - 1):
            a = arrow_between(BRX[j], BRX[j + 1], BRY[i], MUT, r=NODE_R, m=3, head=6)
            arrows.append(out_g(a, left[(i, j)]) if (i, j) in left else a)
    # merged arrows: from the dummy or the previous node, once the node lands
    marrows = []
    for k in range(min(n_steps, len(STEPS))):
        x0 = DUMX + 13 if k == 0 else MX[k - 1] + M_R + 2
        marrows.append(cls_g(harrow(x0, MX[k] - M_R - 2, MY, LIME, head=5), "fade", t_pop[k] + 0.35))
    # the top ring: on the smallest front, hops after every step
    first_top = min(range(4), key=lambda i: (LISTS[i][0], i))
    rpath = [(SLX, BRY[first_top])]
    rtimes = []
    for t, i in tops:
        if i is None:
            continue
        if (SLX, BRY[i]) != rpath[-1]:
            rpath.append((SLX, BRY[i]))
            rtimes.append(t)
    ring_el = walk(ring(SLX, rpath[-1][1], LIME, 20) + bold(SLX + 24, rpath[-1][1] + 5, "top", 13, LIME, anchor="start"), rpath, rtimes)
    ring_el = cls_g(ring_el, "fade", ring_t0)
    if n_steps >= len(STEPS):
        ring_el = out_g(ring_el, t_pop[-1] + 0.2)
    return arrows, el, marrows, ring_el


# ---------- The key idea: the fronts go into a min-heap ----------
KT = "Keep every front in a min-heap."
k_this = at(KT, "This", 1)
k_here = at(KT, "Here", 1)
k_push = at(KT, "Push", 1)
k_small = at(KT, "smallest", 1)
k_pop = at(KT, "Pop", 1)
k_link = at(KT, "link", 1)
k_next = at(KT, "next", 1)
kp0 = [k_push + 0.5 * i for i in range(4)]
k_pop_t = max(k_link, k_pop + 0.5)
arrows, nodes_el, marrows, ring_el = board_scene(kp0, [k_pop_t], [max(k_next, k_pop_t + 0.6)], k_small, n_steps=1)
ki = [heap_box(d=k_here - 0.3)] + list_labels() + arrows + [dummy_box()] + marrows + nodes_el + [ring_el]
ki.append(f'<g class="pop" style="--d:{k_this:.2f}s"><rect x="40" y="232" width="280" height="30" rx="15" fill="{LIME}"/>'
          f'<text x="180" y="252" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 15</text></g>')
ki.append(swap_text(180, 285, [" ", "push each front", "the smallest is on top", "pop it, link it", "push the next from its list"],
                    [0.3, k_push, k_small, k_pop, max(k_next, k_pop + 0.6)], fs=15, fills=[LW, LW, LIME, LIME, LIME]))
figs["KeyIdea"] = "\n".join(ki)

# ---------- The walk: eight pops ----------
WT = "Eight pops link the whole chain."
WORDS = {1: "one", 2: "two", 3: "three", 5: "five", 7: "seven", 8: "eight", 9: "nine"}
t_pop = [at(WT, "Pop", 1), at(WT, "Pop", 2), at(WT, "Pop", 3), at(WT, "tie", 1), at(WT, "Pop", 4), at(WT, "seven", 2), at(WT, "eight", 3), at(WT, "nine", 2)]
t_push = [at(WT, "Push", 1), at(WT, "push", 2), at(WT, "push", 3), None, at(WT, "push", 4), None, None, None]
t_pop[3] = max(t_pop[3], at(WT, "goes", 1) - 0.2)
for k in range(5, 8):                       # seven, eight and nine are said quickly: keep the hops apart
    t_pop[k] = max(t_pop[k], t_pop[k - 1] + 0.55)
increasing(t_pop, 0.5, "walk pops")
wk = [heap_box()] + list_labels() + [dummy_box()]
arrows, nodes_el, marrows, ring_el = board_scene([-1.0, -0.8, -0.6, -0.4], t_pop, t_push, 0.0)
# the fronts start in the heap: a negative time means "already done" (the move ran before the card opened)
wk += arrows + marrows + nodes_el + [ring_el]
# tail follows the merged chain
tail_path = [(DUMX, MY)] + [(MX[k], MY) for k in range(8)]
tail_t = [t + 0.5 for t in t_pop]
wk.append(walk(dn_ptr(MX[7], "tail", MY, r=M_R), tail_path, tail_t))
wk.append(panel(y=252, h=36, d=0.2, x=8, w=344))
status = ["4 fronts in the heap", "pop 1, push 5 from list3", "pop 2, push 8 from list4", "pop 3, push 7 from list1",
          "tie: list2's 5 first. list2 is empty", "pop 5, push 9 from list3", "pop 7, 8 and 9: nothing to push ✓"]
st_t = [0.2, t_pop[0], t_pop[1], t_pop[2], t_pop[3], t_pop[4], t_pop[5]]
wk.append(swap_text(180, 275, status, st_t, fs=15, fills=[LW, LW, LW, LW, LIME, LW, LIME]))
figs["Walk"] = "\n".join(wk)

# ---------- The code: must match solution.py merge_k_lists exactly ----------
CD = "Push the fronts, then pop and push until empty."
c_push = at(CD, "Push", 2)
c_make = at(CD, "Make", 1)
c_while = at(CD, "While", 1)
c_link = at(CD, "link", 1)
c_if = at(CD, "If", 1)
CODE = [
    (0, [("def ", K), ("merge_k_lists(lists):", W)]),
    (1, [("heap = []", W)]),
    (1, [("for ", K), ("i, node ", W), ("in ", K), ("enumerate(lists):", W)]),
    (2, [("if ", K), ("node:", W)]),
    (3, [("heappush(heap, (node.val, i, node))", LIME)]),
    (1, [("dummy = tail = Node(0)", W)]),
    (1, [("while ", K), ("heap:", W)]),
    (2, [("_, i, node = heappop(heap)", LIME)]),
    (2, [("tail.next = node", W)]),
    (2, [("tail = node", W)]),
    (2, [("node = node.next", W)]),
    (2, [("if ", K), ("node:", W)]),
    (3, [("heappush(heap, (node.val, i, node))", LIME)]),
    (1, [("return ", K), ("dummy.next", W)]),
]
CY0, LH, TOP = 10, 17.5, 34


def bar(i, j, t_in, t_out=None):
    y = CY0 + TOP + i * LH - 13
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    return out_g(el, t_out) if t_out is not None else el


bars = [bar(1, 4, c_push, c_make - 0.05), bar(5, 5, c_make, c_while - 0.05), bar(6, 7, c_while, c_link - 0.05),
        bar(8, 9, c_link, c_if - 0.05), bar(10, 12, c_if)]
figs["Code"] = code_window(CODE, y0=CY0, lh=LH, top=TOP, under=bars, h=round(len(CODE) * LH + TOP - 4), d0=0.2)
assert CY0 + len(CODE) * LH + TOP - 4 <= 292

# ---------- Edge cases: never push an empty list ----------
ET = "Never push an empty list."
e_skip = at(ET, "skip", 1)
e_outer = at(ET, "outer", 1)
e_loop = at(ET, "loop", 1)
e_none = at(ET, "none", 1)
EY = [34, 76, 118]
EXS = [92, 136]
ed = [code_txt(8, 14, "lists = [[], [4, 6], []]", 13, MUT, d=0.1, weight="400")]
ed += [txt(8, EY[i] + 5, NAMES[i], 13, MUT, anchor="start") for i in range(3)]
ed.append(f'<rect x="{HBX + 20}" y="10" width="{HBW - 20}" height="134" rx="12" fill="{P}"/>')
ed.append(bold(296, 134, "min-heap", 13, MUT))
for i in (0, 2):
    ed.append(none_txt(EXS[0], EY[i], MUT, 13))
    ed.append(cls_g(bold(EXS[0] + 30, EY[i] + 5, "✗ skip", 14, CORAL, anchor="start"), "pop", e_skip + 0.3 * (i // 2)))
ed.append(harrow(EXS[1] + 17, EXS[1] + 40, EY[1], MUT, head=6))
ed.append(none_txt(EXS[1] + 58, EY[1], MUT, 12))
ed.append(out_g(arrow_between(EXS[0], EXS[1], EY[1], MUT, head=6), e_skip + 0.6))
ed.append(walk(node(240, EY[1], 4, 0), [(EXS[0], EY[1]), (240, EY[1])], [e_skip + 0.6]))
ed.append(node(EXS[1], EY[1], 6, 0))
ed.append(cls_g(bold(268, EY[1] + 5, "✓", 15, LIME, anchor="start"), "pop", e_skip + 1.1))
ed.append(panel(y=156, h=128, d=e_outer - 0.3, x=8, w=344))
ed.append(code_txt(24, 184, "[]  or  [[], []]", 16, LW, d=e_outer))
ed.append(f'<path class="fade" style="--d:{e_outer + 0.9:.2f}s" d="M190 178 h24 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
ed.append(bold(226, 184, "heap is empty", 14, LW, anchor="start", cls="fade", d=e_outer + 1.0))
ed.append(code_txt(24, 222, "while heap:", 16, LW, d=e_loop - 0.2))
ed.append(bold(150, 222, "never runs", 14, MUT, anchor="start", cls="fade", d=e_loop + 0.3))
ed.append(code_txt(24, 262, "return dummy.next", 16, LW, d=e_none - 1.2))
ed.append(f'<g class="pop" style="--d:{e_none:.2f}s"><rect x="210" y="244" width="70" height="28" rx="8" fill="{LIME}"/>'
          + code_txt(245, 264, "None", 16, G, anchor="middle", cls="", d=0) + '</g>')
figs["EdgeCases"] = "\n".join(s.replace(' class=""', "") for s in ed)

# ---------- Watch out: a tie compares two nodes ----------
TT = "A tie makes the heap compare two nodes."
t_comp = at(TT, "compares", 1)
t_tie = at(TT, "tie", 2)
t_crash = at(TT, "crashes", 1)
t_so = at(TT, "So", 1)
t_never = at(TT, "never", 1)
tie = [f'<g class="up" style="--d:{t_comp - 0.3:.2f}s"><rect x="8" y="8" width="344" height="128" rx="12" fill="{P}"/></g>',
       code_txt(20, 30, "(value, node)", 13, MUT, d=t_comp - 0.2, weight="400"),
       code_txt(40, 62, "(5, node)", 17, LW, d=t_comp),
       bold(180, 62, "vs", 14, MUT, cls="fade", d=t_comp),
       code_txt(206, 62, "(5, node)", 17, LW, d=t_comp)]
CH17 = 8.4 * 17 / 14          # one code character at 17px
tie.append(cls_g(f'<rect x="{40 + CH17 - 3:.1f}" y="44" width="{CH17 + 6:.1f}" height="26" rx="6" fill="none" stroke="{LIME}" stroke-width="2"/>'
                 + f'<rect x="{206 + CH17 - 3:.1f}" y="44" width="{CH17 + 6:.1f}" height="26" rx="6" fill="none" stroke="{LIME}" stroke-width="2"/>'
                 + bold(180, 92, "5 = 5, so compare the next item", 13, MUT), "fade", t_tie))
tie.append(f'<g class="pop" style="--d:{t_crash:.2f}s"><g class="shake" style="--d:{t_crash + 0.3:.2f}s"><rect x="60" y="102" width="240" height="26" rx="8" fill="{CORAL}"/>'
           f'<text x="180" y="120" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">node vs node: TypeError</text></g></g>')
tie += [f'<g class="up" style="--d:{t_so - 0.3:.2f}s"><rect x="8" y="148" width="344" height="136" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/></g>',
        code_txt(20, 170, "(value, list number, node)", 13, MUT, d=t_so - 0.2, weight="400"),
        code_txt(24, 204, "(5, 1, node)", 16, LW, d=t_so),
        bold(180, 204, "vs", 14, MUT, cls="fade", d=t_so),
        code_txt(214, 204, "(5, 2, node)", 16, LW, d=t_so),
        bold(180, 236, "5 = 5, then 1 < 2: done", 14, LIME, cls="fade", d=t_so + 1.0),
        bold(180, 266, "✓ two fronts never share a list number", 13, LIME, cls="fade", d=t_never)]
figs["Tie"] = "\n".join(tie)

# ---------- Another way: merge in pairs ----------
PT = "Or merge in pairs, round by round."
p_one = at(PT, "one", 1)
p_three = at(PT, "three", 1)
p_now = at(PT, "Now", 1)
p_those = at(PT, "those", 1)
p_each = at(PT, "Each", 1)
p_four = at(PT, "Four", 2)
p_ten = at(PT, "Ten", 1)
PR = trace_pairs(LISTS)
assert [r for r, _ in PR] == [[[3, 5, 7], [1, 2, 5, 8, 9]], [ANS]]
ROUNDS_BIG = len(trace_pairs([[v] for v in range(10000)])) if False else math.ceil(math.log2(10000))
assert ROUNDS_BIG == 14
PRY2 = [22, 54, 86, 118]
PRX2 = [68, 102, 136]
pa = []
r1_t = [p_one + 0.3, p_three + 0.3]
used_t = [r1_t[0], r1_t[0], r1_t[1], r1_t[1]]
for i in range(4):
    body = txt(8, PRY2[i] + 5, NAMES[i], 13, MUT, anchor="start") + chain(PRX2, PRY2[i], LISTS[i], [i] * len(LISTS[i]), r=12, fs=13, head=5, m=2)
    pa.append(f'<g class="gone" style="--d:{used_t[i] + 0.4:.2f}s">{body}</g>')
# brackets joining each pair
for a, t in ((0, r1_t[0]), (2, r1_t[1])):
    y0, y1 = PRY2[a], PRY2[a + 1]
    pa.append(cls_g(f'<path d="M178 {y0} h10 V{y1} h-10" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
                    + bold(198, (y0 + y1) / 2 + 5, "merge", 13, LIME, anchor="start"), "fade", t - 0.3))
R1Y, R2Y = 170, 234
A_X = [24 + 34 * k for k in range(3)]
B_X = [140 + 34 * k for k in range(5)]
A_S = src_styles([LISTS[0], LISTS[1]], [3, 5, 7])
B_S = [i + 2 for i in src_styles([LISTS[2], LISTS[3]], [1, 2, 5, 8, 9])]
r1a = cls_g(chain(A_X, R1Y, [3, 5, 7], A_S, color=LIME, r=12, fs=13, head=5, m=2), "up", r1_t[0])
r1b = cls_g(chain(B_X, R1Y, [1, 2, 5, 8, 9], B_S, color=LIME, r=12, fs=13, head=5, m=2), "up", r1_t[1])
pa.append(f'<g class="gone" style="--d:{p_those + 0.7:.2f}s">{r1a}{r1b}</g>')
pa.append(cls_g(bold(352, R1Y + 5, "round 1", 13, MUT, anchor="end"), "fade", r1_t[0]))
pa.append(cls_g(txt(8, R1Y - 22, "2 lists left", 13, LIME, anchor="start", extra=' font-weight="600"'), "fade", p_now))
R2X = [24 + 34 * k for k in range(8)]
R2S = src_styles(LISTS, ANS)
pa.append(cls_g(chain(R2X, R2Y, ANS, R2S, color=LIME, r=12, fs=13, head=5, m=2), "up", p_those + 0.3))
pa.append(cls_g(bold(352, R2Y + 5, "round 2", 13, MUT, anchor="end"), "fade", p_those + 0.3))
pa.append(swap_text(180, 284, [" ", "each round: every node at most once", "4 lists: 2 rounds", "10,000 lists: 14 rounds"],
                    [0.3, p_each, p_four, p_ten], fs=15, fills=[LW, LW, LIME, LIME]))
figs["Pairs"] = "\n".join(pa)

# ---------- The cost: bars to scale, ten thousand lists of one node ----------
ST = "Both fixes cut fifty million to thousands."
s_one = at(ST, "One", 1)
s_heap = at(ST, "heap", 1)
s_pairs = at(ST, "Pairs", 1)
s_holds = at(ST, "holds", 1)
WORST_IN = [[v] for v in range(10000)]
H = heap_comparisons(WORST_IN)
PC = pairs_comparisons(WORST_IN)
assert H == 131_029 and PC == 71_712
BARW = 328
hw = max(3, BARW * H / BIG)
pw = max(3, BARW * PC / BIG)
figs["Cost"] = "\n".join([
    bold(180, 22, "10,000 lists of one node each", 14, LW, cls="fade", d=0.3),
    txt(16, 52, "one at a time", 13, MUT, anchor="start", cls="fade", d=s_one - 0.3),
    f'<rect class="grow" style="--d:{s_one:.2f}s" x="16" y="60" width="{BARW}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 100, "about 50,000,000", 14, CORAL, anchor="end", cls="fade", d=s_one + 0.9),
    txt(16, 128, "min-heap", 13, MUT, anchor="start", cls="fade", d=s_heap - 0.3),
    f'<rect class="grow" style="--d:{s_heap:.2f}s" x="16" y="136" width="{hw:.1f}" height="22" rx="1.5" fill="{LIME}"/>',
    bold(30, 153, "about 131,000", 14, LIME, anchor="start", cls="fade", d=s_heap + 0.5),
    txt(16, 186, "pairs", 13, MUT, anchor="start", cls="fade", d=s_pairs - 0.3),
    f'<rect class="grow" style="--d:{s_pairs:.2f}s" x="16" y="194" width="{pw:.1f}" height="22" rx="1.5" fill="{LIME}"/>',
    bold(30, 211, "about 72,000", 14, LIME, anchor="start", cls="fade", d=s_pairs + 0.5),
    f'<g class="up" style="--d:{s_holds:.2f}s"><rect x="8" y="232" width="344" height="34" rx="10" fill="{P}"/>'
    f'<text x="180" y="254" text-anchor="middle" font-size="14" fill="{LW}">heap size: at most <tspan fill="{LIME}" font-weight="600">one node per list</tspan></text></g>',
    txt(344, 288, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=s_holds + 0.8),
])

# ---------- Code cards must match solution.py line for line ----------
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip() and not l.strip().startswith('"""')]


assert shown(CODE) == block("merge_k_lists"), (shown(CODE), block("merge_k_lists"))

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[^>]+>", body):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
