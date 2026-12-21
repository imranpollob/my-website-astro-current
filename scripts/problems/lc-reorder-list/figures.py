"""Generate the lc-reorder-list short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-reorder-list/figures.py src/components/shorts/figures/lc-reorder-list
Walk timings come from the narration's word timings (public/shorts/lc-reorder-list/audio/manifest.json).
Card titles are read from the short's YAML, so a title edit never breaks a timing key.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (build, split_halves, trace_array, trace_flip, trace_middle, trace_walk,  # noqa: E402
                      trace_weave, round_hops, walk_hops_formula)

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
R = 14

# ---------- the YAML gives every card's title, the manifest gives the word timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", "lc-reorder-list.yaml")
Y = yaml.safe_load(open(YAML_PATH))
TITLE = {"cover": Y["title"]}
for c in Y["cards"]:
    if "figure" in c:
        TITLE[c["figure"].split("/")[1]] = c["title"]

MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-reorder-list", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(fig, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose figure is fig."""
    title = TITLE[fig]
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                if os.environ.get("AT_DEBUG"):
                    idx = [i for i, t in enumerate(toks) if norm(t) == norm(word)][n - 1]
                    print(f"{fig:15s} {word!r}#{n} t={hits[n - 1]:5.1f}  {' '.join(toks[max(0, idx - 2):idx + 4])}", file=sys.stderr)
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((fig, word, n))
    if MAN:
        print("WARNING: default used for", fig, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers, linked-list-reversal and lc-reverse-linked-list templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        if not parts:
            continue
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def panel(y=232, h=40, d=0.3, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def ring(x, y, color=LIME, r=19, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


# ---------- list pieces: six nodes on slots 0 to 5, None at the right ----------
XS = [22, 74, 126, 178, 230, 282]
NONE_X = 332
VALS = [5, 8, 2, 6, 9, 3]
ANS = [5, 3, 8, 9, 2, 6]


def node(x, y, label, fill=P, ink=LW, cls="", d=None, r=R, fs=14, stroke=MID):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    t = f'<text x="{x:g}" y="{y + fs * 0.34:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>' if label != "" else ""
    return f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>{t}</g>'


def harrow(x0, x1, y, color=MUT, w=2.5):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * 7
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 5:g} L{bx:g} {y + 5:g} z" fill="{color}"/>')


def lk(a, b, color=MUT, y=120, xs=XS, r=R):
    """Arrow from slot a to slot b, edge to edge."""
    s = 1 if xs[b] > xs[a] else -1
    return harrow(xs[a] + s * (r + 3), xs[b] - s * (r + 3), y, color)


def lk_none(a, y, color=MUT, xs=XS, r=R):
    return harrow(xs[a] + r + 3, NONE_X - 17, y, color) + none_txt(NONE_X, y)


def none_txt(x, y, cls="", d=None, color=MUT, fs=12):
    c = (cls + " code") if cls else "code"
    st = f' style="--d:{d:.2f}s"' if d is not None else ""
    return f'<text class="{c}"{st} x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{color}">None</text>'


def up_ptr(x, label, color=LW, y=120, r=R):
    tip = y - r - 4
    return (f'<path d="M{x:g} {tip} l-7 -11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip - 17}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def dn_ptr(x, label, color=LIME, y=120, r=R):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-7 11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def arrow_between(p, q, color=LIME, w=2.5, r=R):
    """A straight arrow from the circle at p to the circle at q, edge to edge."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sx, sy = x0 + ux * (r + 3), y0 + uy * (r + 3)
    tx, ty = x1 - ux * (r + 3), y1 - uy * (r + 3)
    bx, by = tx - ux * 8, ty - uy * 8
    nx, ny = -uy, ux
    return (f'<path d="M{sx:.1f} {sy:.1f} L{bx:.1f} {by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{tx:.1f} {ty:.1f} L{bx + nx * 5:.1f} {by + ny * 5:.1f} L{bx - nx * 5:.1f} {by - ny * 5:.1f} z" fill="{color}"/>')


def arc(xa, xb, y, depth, side, color=LIME, w=2.5, r=R, d=0.0, tag=True):
    """A curved arrow between two nodes on a row, over the top (side 'top') or under the bottom (side 'bottom').
    The curve draws itself, then the head pops."""
    s = -1 if side == "top" else 1
    y0 = y + s * (r + 1)
    c = depth / 0.75
    ye = y0 + s * 9
    path = (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{xa:g} {y0:g} C{xa:g} {y0 + s * c:g} {xb:g} {y0 + s * c:g} {xb:g} {ye:g}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
    head = f'<path class="pop" style="--d:{d + 0.5:.2f}s" d="M{xb:g} {y0:g} l-5 {s * 10} h10 z" fill="{color}"/>'
    return path + head


def slot_walk(inner, slots, times, y=120, xs=XS):
    return walk(inner, [(xs[s], y) for s in slots], times)


def chain(y, vals, color=MUT, none=True, fill=P, ink=LW, cls="", d=0.0, xs=XS):
    out = [lk(k, k + 1, color, y=y, xs=xs) for k in range(len(vals) - 1)]
    if none:
        out.append(lk_none(len(vals) - 1, y, color, xs=xs))
    out += [node(xs[k], y, v, fill, ink) for k, v in enumerate(vals)]
    body = "\n".join(out)
    return cls_g(body, cls, d) if cls else body


figs = {}

# ---------- Cover: one example, input and answer ----------
figs["Cover"] = "\n".join([
    txt(16, 34, "input", 13, MUT, anchor="start", cls="fade", d=0.2),
    chain(76, VALS, cls="up", d=0.1),
    f'<g class="fade" style="--d:.9s"><path d="M180 126 V160" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/><path d="M180 170 l-8 -12 h16 z" fill="{LIME}"/></g>',
    txt(16, 190, "answer", 13, MUT, anchor="start", cls="fade", d=1.2),
    chain(232, ANS, color=LIME, cls="up", d=1.3, fill=LW, ink=G),
])

# ---------- The problem: take from the front, then the back ----------
F = "the-problem"
PICK = [0, 5, 1, 4, 2, 3]       # input slots in the order they are taken
tp = [at(F, "first", 2, 6.0), at(F, "last", 1, 8.0), at(F, "second", 1, 10.0), at(F, "last", 2, 12.5),
      at(F, "inwards", 1, 15.0), at(F, "used", 1, 17.5)]
TY, AY = 80, 190
prob = [txt(16, 28, "the list you get", 13, MUT, anchor="start", cls="fade", d=0.3),
        chain(TY, VALS, cls="up", d=0.4),
        txt(16, 150, "the list you return", 13, MUT, anchor="start", cls="fade", d=tp[0] - 0.6)]
for k, s in enumerate(PICK):
    badge = (f'<circle cx="{XS[s]}" cy="{TY - 33}" r="9" fill="{LIME}"/>'
             f'<text x="{XS[s]}" y="{TY - 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">{k + 1}</text>')
    prob.append(cls_g(ring(XS[s], TY, LIME, 19) + badge, "pop", tp[k]))
    prob.append(node(XS[k], AY, ANS[k], LW, G, cls="pop", d=tp[k] + 0.3))
    if k:
        prob.append(cls_g(lk(k - 1, k, LIME, y=AY), "fade", tp[k] + 0.3))
prob.append(cls_g(lk_none(5, AY, LIME), "fade", tp[5] + 0.5))
prob.append(caption("Front, back, front, back.", tp[5] + 0.8, y=264))
figs["TheProblem"] = "\n".join(prob)

# ---------- The rules ----------
F = "the-rules"
t_head = at(F, "least", 1, 2.0) - 0.3
rows = [
    (46, "an odd count", at(F, "odd", 1, 11.0) - 0.2, "[4, 1, 7, 3, 9]", "[4, 9, 1, 3, 7]", "the centre node ends up last"),
    (124, "one node", at(F, "one", 3, 15.0) - 0.2, "[7]", "[7]", "stays as it is"),
    (202, "two nodes", at(F, "two", 1, 16.0) - 0.1, "[4, 9]", "[4, 9]", "stay as they are"),
]
rl = [f'<g class="fade" style="--d:{t_head:.2f}s"><rect x="8" y="8" width="344" height="30" rx="12" fill="{P}"/>'
      f'<text x="180" y="28" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">1 to 50,000 nodes. Values never change.</text></g>']
for ry, label, d, a, b, note in rows:
    rl.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="70" rx="12" fill="{P}"/></g>')
    rl.append(txt(20, ry + 22, label, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rl.append(f'<text class="fade code" style="--d:{d + 0.2:.2f}s" x="20" y="{ry + 54}" font-size="15" font-weight="600" fill="{LW}">{esc(a)}</text>')
    rl.append(f'<path class="fade" style="--d:{d + 0.6:.2f}s" d="M168 {ry + 48} h24 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    rl.append(f'<text class="pop code" style="--d:{d + 0.8:.2f}s" x="208" y="{ry + 54}" font-size="15" font-weight="600" fill="{LIME}">{esc(b)}</text>')
    rl.append(txt(340, ry + 22, note, 13, LIME, anchor="end", cls="fade", d=d + 0.9, extra=' font-weight="600"'))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: which nodes belong together ----------
F = "think-pairs"
YC = 66
pa = [at(F, "Five", 1, 3.5), at(F, "Eight", 1, 7.5), at(F, "Two", 1, 11.5)]
pairs = [(0, 5, 82, 178, "5 and 3"), (1, 4, 56, 154, "8 and 9"), (2, 3, 30, 130, "2 and 6")]
tpair = [chain(YC, VALS)]
for k, (a, b, depth, ly, lab) in enumerate(pairs):
    t = pa[k]
    tpair.append(arc(XS[a], XS[b], YC, depth, "bottom", LIME, d=t - 0.2))
    tpair.append(cls_g(ring(XS[a], YC, LIME, 19) + ring(XS[b], YC, LIME, 19), "pop", t - 0.2))
    tpair.append(bold(152, ly if k == 0 else ly, lab, 14, LIME, cls="fade", d=t + 0.4))
t_every = at(F, "Every", 1, 14.5)
tpair.append(panel(y=214, h=44, d=0.3))
tpair.append(swap_text(180, 242, ["the answer pairs nodes", "one from the front, one from the back"], [0.4, t_every], fs=15, final_fill=LIME))
tpair.append(caption("Outside in.", t_every + 1.0, y=282, color=MUT))
figs["ThinkPairs"] = "\n".join(tpair)

# ---------- Think first: how far away is the last node ----------
F = "think-reach"
s1 = at(F, "five", 1, 5.0) - 1.4
s2 = at(F, "four", 1, 10.0) - 1.0
Y1, Y2 = 80, 170
reach = []
for yy, label, last, s, word in [(Y1, "to the last node", 5, s1, "5 arrows"), (Y2, "to the one before it", 4, s2, "4 arrows")]:
    hops = [s + 0.5 * k for k in range(1, last + 1)]
    reach.append(chain(yy, VALS))
    reach.append(txt(16, yy - 30, label, 13, MUT, anchor="start", cls="fade", d=s - 0.2))
    reach.append(cls_g(walk(ring(XS[last], yy, LIME, 19), [(XS[k], yy) for k in range(last + 1)], hops), "fade", s - 0.1))
    reach.append(swap_text(300, yy - 30, [str(k) for k in range(last)] + [word], [s - 0.1] + hops[:-1] + [hops[-1]],
                           fs=14, final_fill=LIME, code=True))
t_only = at(F, "only", 1, 7.0)
t_walk = at(F, "walk", 1, 17.0)
reach.append(panel(y=226, h=44, d=0.3))
reach.append(swap_text(180, 254, ["arrows only lead forward", "the back is always a walk"], [t_only - 0.3, t_walk - 0.5], fs=15, final_fill=LIME))
figs["ThinkReach"] = "\n".join(reach)

# ---------- The obvious way: walk to the end, move the last node up ----------
F = "obvious-walk"
w1, c1, sp1 = at(F, "Walk", 2, 3.5), at(F, "cut", 1, 7.0), at(F, "splice", 1, 8.2)
w2, c2, sp2 = at(F, "Walk", 3, 14.0), at(F, "cut", 2, 17.0), at(F, "splice", 2, 18.2)
t_stop = at(F, "stop", 1, 22.0)
OY = [54, 130, 206]
ROW1 = [5, 3, 8, 2, 6, 9]
ROW2 = ANS
assert round_hops(build(VALS)) == [5, 3]      # the arrows the walk figure counts
ow = [txt(16, OY[0] - 26, "the list", 13, MUT, anchor="start", cls="fade", d=0.3), chain(OY[0], VALS)]
# round 1: walk five arrows to the tail, cut it, splice it in after five
h1 = [w1 + (c1 - w1 - 0.3) * k / 5 for k in range(1, 6)]
ow.append(cls_g(walk(ring(XS[5], OY[0], LW, 19), [(XS[k], OY[0]) for k in range(6)], h1), "fade", w1 - 0.1))
ow.append(swap_text(292, OY[0] - 26, ["0", "1", "2", "3", "4", "walk 5 arrows"], [w1 - 0.1] + h1[:-1] + [h1[-1]], fs=13, final_fill=CORAL, code=True))
ow.append(cls_g(node(XS[5], OY[0], 3, CORAL, INK), "pop", c1))
ow.append(cls_g(txt(16, OY[1] - 26, "round 1: three moves up", 13, MUT, anchor="start") + chain(OY[1], ROW1) + node(XS[1], OY[1], 3, LIME, G), "fade", sp1))
# round 2: walk three arrows from eight to the new tail
h2 = [w2 + (c2 - w2 - 0.3) * k / 3 for k in range(1, 4)]
ow.append(cls_g(walk(ring(XS[5], OY[1], LW, 19), [(XS[k], OY[1]) for k in range(2, 6)], h2), "fade", w2 - 0.1))
ow.append(swap_text(292, OY[1] - 26, ["0", "1", "2", "walk 3 arrows"], [w2 - 0.1] + h2[:-1] + [h2[-1]], fs=13, final_fill=CORAL, code=True))
ow.append(cls_g(node(XS[5], OY[1], 9, CORAL, INK), "pop", c2))
ow.append(cls_g(txt(16, OY[2] - 26, "round 2: nine moves up", 13, MUT, anchor="start") + chain(OY[2], ROW2) + node(XS[3], OY[2], 9, LIME, G), "fade", sp2))
ow.append(caption("Two and six already sit together.", t_stop + 0.2, y=262, color=LIME))
figs["ObviousWalk"] = "\n".join(ow)

# ---------- The cost of the walks ----------
F = "walk-cost"
t_first, t_adds, t_six = at(F, "first", 1, 5.0), at(F, "adds", 1, 21.0), at(F, "six", 1, 22.0)
NB = 12
wc = []
for k in range(NB):
    wdt = 310 - k * 24
    t = t_first + (t_adds - t_first - 0.6) * k / (NB - 1)
    wc.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{14 + k * 17}" width="{wdt}" height="13" rx="4" fill="{CORAL}"/>')
wc.append(txt(22, 14 + 10, "about 50,000 arrows", 12, INK, anchor="start", cls="fade", d=t_first + 0.4, extra=' font-weight="600"'))
wc.append(txt(20, 232, "...", 18, MUT, anchor="start", cls="fade", d=t_adds - 0.8, extra=' font-weight="600"'))
wc.append(txt(344, 234, "about 25,000 rounds", 13, MUT, anchor="end", cls="fade", d=t_adds - 0.8))
wc.append(bold(180, 268, "over 600,000,000 steps", 20, CORAL, cls="pop", d=t_six))
figs["WalkCost"] = "\n".join(wc)

# ---------- A better way: nodes in an array, link from both ends ----------
F = "array-way"
ARR = [(0, 5), (5, 1), (1, 4), (4, 2), (2, 3), (3, None)]
ev = trace_array(build(VALS))
assert ev == [(5, 3), (3, 8), (8, 9), (9, 2), (2, 6), (6, None)], ev
t_walk1, t_arr = at(F, "Walk", 1, 3.0), at(F, "array", 1, 5.0)
a1 = at(F, "last", 1, 9.0) - 0.3
a2 = at(F, "second", 1, 11.5) - 0.3
a3 = at(F, "last", 3, 16.0) - 0.4
a4 = at(F, "inwards", 1, 18.0) - 0.4
a5, a6 = a4 + 0.9, a4 + 1.8
at_ = [a1, a2, a3, a4, a5, a6]
LY = 156
aw = [txt(16, 18, "array", 13, MUT, anchor="start", cls="fade", d=t_arr - 0.3)]
for i in range(6):
    t = t_walk1 + (t_arr - t_walk1) * i / 5
    cell = (f'<rect x="{XS[i] - 22}" y="26" width="44" height="32" rx="7" fill="{LW}"/>'
            f'<text x="{XS[i]}" y="48" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{VALS[i]}</text>'
            f'<text x="{XS[i]}" y="74" text-anchor="middle" font-size="12" fill="{MUT}">{i}</text>')
    aw.append(cls_g(cell, "pop", t))
# the original arrows, each replaced at the moment its node gets a new arrow
old = [(0, 1, a1), (1, 2, a3), (2, 3, a5), (3, 4, a6), (4, 5, a4)]
for a, b, t in old:
    aw.append(cls_g(cls_g(lk(a, b, MUT, y=LY), "fade", 0), "out", t))
aw.append(cls_g(cls_g(lk_none(5, LY, MUT), "fade", 0), "out", a2))
aw += [node(XS[k], LY, v) for k, v in enumerate(VALS)]
aw.append(arc(XS[0], XS[5], LY, 62, "top", LIME, d=a1))
aw.append(arc(XS[5], XS[1], LY, 56, "bottom", LIME, d=a2))
aw.append(arc(XS[1], XS[4], LY, 40, "top", LIME, d=a3))
aw.append(arc(XS[4], XS[2], LY, 30, "bottom", LIME, d=a4))
aw.append(arc(XS[2], XS[3], LY, 22, "top", LIME, d=a5))
aw.append(panel(y=244, h=38, d=0.3))
aw.append(swap_text(180, 269, ["put every node in an array", "5 → 3", "3 → 8", "8 → 9", "9 → 2", "2 → 6", "6 → None ✓"],
                    [t_walk1 - 0.4, a1, a2, a3, a4, a5, a6], fs=15, final_fill=LIME))
figs["ArrayWay"] = "\n".join(aw)

# ---------- The cost of the array ----------
F = "array-cost"
c_array, c_fifty, c_entries = at(F, "array", 1, 5.0), at(F, "Fifty", 1, 9.0), at(F, "entries", 1, 11.5)
c_could = at(F, "Could", 1, 13.0)
ac = [txt(16, 28, "the list", 13, MUT, anchor="start", cls="fade", d=0.2)]
N = 20
for k in range(N):
    ac.append(f'<rect class="fade" style="--d:{0.3 + 0.02 * k:.2f}s" x="{16 + k * 16.4:.1f}" y="38" width="12" height="12" rx="3" fill="{LW}"/>')
ac.append(f'<rect x="8" y="94" width="344" height="116" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
ac.append(txt(20, 116, "the array", 13, MUT, anchor="start", cls="fade", d=c_array))
step = max(0.05, min(0.2, (c_entries - c_fifty - 0.8) / N))
for k in range(N):
    row_, col = divmod(k, 10)
    x, y = 20 + col * 33, 128 + row_ * 36
    ac.append(f'<g class="pop" style="--d:{c_fifty + 0.2 + step * k:.2f}s"><rect x="{x}" y="{y}" width="28" height="28" rx="6" fill="{CORAL}"/></g>')
    ac.append(f'<path class="draw" style="--d:{c_fifty + 0.1 + step * k:.2f}s" pathLength="1" d="M{16 + k * 16.4 + 6:.1f} 52 V80" stroke="{MID}" stroke-width="1.5" fill="none"/>')
ac.append(txt(180, 238, "50,000 nodes", 15, LW, extra=' font-weight="600"', cls="fade", d=c_fifty))
ac.append(txt(180, 258, "50,000 entries", 15, CORAL, extra=' font-weight="600"', cls="fade", d=c_entries - 0.3))
ac.append(caption("One entry for every node.", c_could, y=284, color=MUT))
figs["ArrayCost"] = "\n".join(ac)

# ---------- The key idea: two patterns, three steps ----------
F = "key-idea"
k1, k2, k3 = at(F, "Fast", 1, 5.0), at(F, "In", 1, 11.0), at(F, "weave", 1, 20.0)
chips = [
    (10, "1", "find the middle", "fast and slow pointers, part 3", LIME, G, k1),
    (92, "2", "flip the back half", "in place reversal, part 7", LIME, G, k2),
    (174, "3", "weave the halves", "one node from each, in turn", MID, LW, k3),
]
ki = []
for cy, num, title, pill, pf, pi, t in chips:
    ki.append(f'<g class="up" style="--d:{t - 0.4:.2f}s"><rect x="8" y="{cy}" width="344" height="72" rx="14" fill="{P}" stroke="{MID}" stroke-width="2"/>'
              f'<circle cx="38" cy="{cy + 36}" r="16" fill="{LIME}"/>'
              f'<text x="38" y="{cy + 42}" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">{num}</text>'
              f'<text class="h" x="64" y="{cy + 30}" font-size="18" fill="{LW}">{esc(title)}</text>'
              f'<rect x="64" y="{cy + 40}" width="{len(pill) * 7.6 + 20:.0f}" height="24" rx="12" fill="{pf}"/>'
              f'<text x="74" y="{cy + 57}" font-size="13" font-weight="600" fill="{pi}">{esc(pill)}</text></g>')
ki.append(caption("Two old patterns, one new problem.", k3 + 1.2, y=276))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: the flipped half lines up with the front ----------
F = "why-works"
COL = [96, 186, 276]
AY2, BY = 66, 150
t_split, t_flip, t_same = at(F, "Split", 1, 2.5), at(F, "Flip", 1, 9.0), at(F, "same", 1, 20.0)
tm = [at(F, "Five", 2, 14.0), at(F, "eight", 2, 16.0), at(F, "two", 3, 18.0)]
ww = [
    cls_g(txt(12, AY2 + 4, "front half", 13, MUT, anchor="start") + chain(AY2, [5, 8, 2], xs=COL), "fade", t_split),
    cls_g(cls_g(txt(12, BY + 4, "back half", 13, MUT, anchor="start") + chain(BY, [6, 9, 3], xs=COL), "fade", 0), "out", t_flip),
    cls_g(txt(12, BY + 4, "flipped", 13, LIME, anchor="start") + chain(BY, [3, 9, 6], color=LIME, fill=LW, ink=G, xs=COL), "fade", t_flip + 0.4),
]
for k in range(3):
    ww.append(f'<path class="draw" style="--d:{tm[k] - 0.3:.2f}s" pathLength="1" d="M{COL[k]} {AY2 + R + 4} V{BY - R - 4}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="3 6" stroke-linecap="round" fill="none"/>')
ww.append(panel(y=206, h=44, d=0.3))
ww.append(swap_text(180, 234, ["split the list in two", "flip the back half", "the same pairs as before ✓"],
                    [t_split - 0.3, t_flip - 0.2, t_same], fs=15, final_fill=LIME))
ww.append(caption("Both halves now read forward.", t_same + 1.5, y=280, color=MUT))
figs["WhyWorks"] = "\n".join(ww)

# ---------- The walk, step one: find the middle ----------
F = "walk-middle"
steps, mid_val = trace_middle(build(VALS))
assert steps == [(5, 8), (8, 6), (2, 3)] and mid_val == 2
mv = [at(F, "moves", k, 8.0 + 2.0 * k) for k in (3, 4, 5, 6)]
t_stop, t_half = at(F, "stop", 1, 18.0), at(F, "half", 1, 21.0)
MY = 100
wm = [chain(MY, VALS)]
wm.append(f'<g class="fade" style="--d:0.3s">{slot_walk(dn_ptr(XS[2], "slow", LIME, y=MY), [0, 1, 2], [mv[0] - 0.1, mv[2] - 0.1], y=MY)}</g>')
wm.append(f'<g class="fade" style="--d:0.3s">{slot_walk(up_ptr(XS[5], "fast", CORAL, y=MY), [1, 3, 5], [mv[1] - 0.1, mv[3] - 0.1], y=MY)}</g>')
wm.append(txt(260, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3))
wm.append(swap_text(276, 24, ["0", "1", "2"], [0.3, mv[0] - 0.1, mv[2] - 0.1], fs=15, code=True))
wm.append(cls_g(f'<path d="M{XS[0] - 16} 56 V48 H{XS[2] + 16} V56" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
                + bold((XS[0] + XS[2]) / 2, 36, "front half", 13, LIME), "pop", t_half))
wm.append(panel(y=192, h=48, d=0.3))
wm.append(swap_text(180, 222, ["slow on 5, fast on 8", "step 1: slow on 8, fast on 6", "step 2: slow on 2, fast on 3",
                               "fast has nothing after it: stop", "slow is on 2, the end of the front half ✓"],
                    [0.4, mv[0] - 0.1, mv[2] - 0.1, t_stop, t_half], fs=15, final_fill=LIME))
figs["WalkMiddle"] = "\n".join(wm)

# ---------- The walk, step two: flip the back half ----------
F = "walk-flip"
assert trace_flip(build([6, 9, 3])) == [(6, None), (9, 6), (3, 9)]
pt = [at(F, "points", k, 6.0 + 2.5 * k) for k in (1, 2, 3, 4)]
t_starts = at(F, "starts", 1, 20.0)
FY = 96
# the base holds only the arrows that never change; the others fade out and their new ones pop in
wf = ["\n".join([lk(0, 1, MUT, y=FY), lk(1, 2, MUT, y=FY)] + [node(XS[k], FY, v) for k, v in enumerate(VALS)])]
# the arrow 2 to 3 is the cut: it stays until the last step, then fades
# the arrows that change are drawn over the plain chain: fade the old, pop the new
wf.append(cls_g(cls_g(lk(3, 4, MUT, y=FY), "fade", 0), "out", pt[0]))
wf.append(cls_g(f'<path d="M{XS[3]} {FY + R + 2} V{FY + R + 14}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<path d="M{XS[3]} {FY + R + 22} l-5 -9 h10 z" fill="{LIME}"/>' + none_txt(XS[3], FY + R + 34, color=LIME), "pop", pt[0] + 0.2))
wf.append(cls_g(cls_g(lk(4, 5, MUT, y=FY), "fade", 0), "out", pt[1]))
wf.append(cls_g(lk(4, 3, LIME, y=FY), "pop", pt[1] + 0.2))
wf.append(cls_g(cls_g(lk_none(5, FY, MUT), "fade", 0), "out", pt[2]))
wf.append(cls_g(lk(5, 4, LIME, y=FY), "pop", pt[2] + 0.2))
wf.append(cls_g(cls_g(lk(2, 3, MUT, y=FY), "fade", 0), "out", pt[3]))
wf.append(cls_g(f'<path d="M{XS[2]} {FY + R + 2} V{FY + R + 14}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<path d="M{XS[2]} {FY + R + 22} l-5 -9 h10 z" fill="{LIME}"/>' + none_txt(XS[2], FY + R + 34, color=LIME), "pop", pt[3] + 0.2))
wf.append(f'<g class="fade" style="--d:{pt[0] - 0.6:.2f}s">{slot_walk(ring(XS[5], FY, LW, 19), [3, 4, 5], [pt[1] - 0.3, pt[2] - 0.3], y=FY)}</g>')
wf.append(cls_g(f'<path d="M{XS[5]} {FY - 44} V{FY - 24}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/><path d="M{XS[5]} {FY - 20} l-5 -9 h10 z" fill="{LIME}"/>'
                + bold(XS[5], FY - 52, "starts here", 13, LIME), "pop", t_starts))
wf.append(txt(XS[1], 176, "front half", 13, MUT, cls="fade", d=0.5))
wf.append(txt(XS[4], 176, "back half", 13, MUT, cls="fade", d=0.5))
wf.append(panel(y=206, h=48, d=0.3))
wf.append(swap_text(180, 236, ["the back half is 6, 9, 3", "6 → None", "9 → 6", "3 → 9", "cut: 2 → None", "the back half now starts on 3 ✓"],
                    [0.4, pt[0], pt[1], pt[2], pt[3], t_starts], fs=15, final_fill=LIME))
figs["WalkFlip"] = "\n".join(wf)

# ---------- The walk, step three: weave the halves ----------
F = "walk-weave"
assert trace_weave(build([5, 8, 2]), build([3, 9, 6])) == [(5, 3, 8, 9), (8, 9, 2, 6), (2, 6, None, None)]
lt = [at(F, "links", k, 6.0 + 2.5 * k) for k in (1, 2, 3, 4, 5)]
t_none = at(F, "points", 1, 20.0)
CA = [96, 186, 276]
YA, YB, YR = 66, 134, 214
A_V, B_V = [5, 8, 2], [3, 9, 6]
# links in order: (from point, to point, time)
LINKS = [((CA[0], YA), (CA[0], YB)), ((CA[0], YB), (CA[1], YA)), ((CA[1], YA), (CA[1], YB)), ((CA[1], YB), (CA[2], YA)), ((CA[2], YA), (CA[2], YB))]
ww3 = [cls_g(txt(12, YA + 4, "front half", 13, MUT, anchor="start"), "fade", 0.3),
       cls_g(txt(12, YB + 4, "back half", 13, MUT, anchor="start"), "fade", 0.3)]
# the plain halves; the old arrows that get replaced fade out at the right moment
ww3.append(cls_g("".join(node(CA[k], YA, A_V[k]) for k in range(3)) + "".join(node(CA[k], YB, B_V[k], LW, G) for k in range(3)), "fade", 0.2))
old_a = [(0, 1, lt[0]), (1, 2, lt[2])]
for a, b, t in old_a:
    ww3.append(cls_g(cls_g(lk(a, b, MUT, y=YA, xs=CA), "fade", 0.2), "out", t))
ww3.append(cls_g(cls_g(harrow(CA[2] + 17, NONE_X - 17, YA, MUT) + none_txt(NONE_X, YA), "fade", 0.2), "out", lt[4]))
for a, b, t in [(0, 1, lt[1]), (1, 2, lt[3])]:
    ww3.append(cls_g(cls_g(lk(a, b, MUT, y=YB, xs=CA), "fade", 0.2), "out", t))
ww3.append(cls_g(harrow(CA[2] + 17, NONE_X - 17, YB, MUT) + none_txt(NONE_X, YB), "fade", 0.2))
for k, (p, q) in enumerate(LINKS):
    ww3.append(cls_g(arrow_between(p, q, LIME), "pop", lt[k]))
# pointers a and b step to the next pair after each pair is linked
ww3.append(f'<g class="fade" style="--d:0.3s">{walk(up_ptr(CA[2], "a", LW, y=YA), [(CA[0], YA), (CA[1], YA), (CA[2], YA)], [lt[1] + 0.2, lt[3] + 0.2])}</g>')
ww3.append(f'<g class="fade" style="--d:0.3s">{walk(dn_ptr(CA[2], "b", LIME, y=YB), [(CA[0], YB), (CA[1], YB), (CA[2], YB)], [lt[1] + 0.2, lt[3] + 0.2])}</g>')
# the woven list, built node by node
res_t = [lt[0] - 0.1, lt[0] + 0.1, lt[1] + 0.1, lt[2] + 0.1, lt[3] + 0.1, lt[4] + 0.1]
for k in range(6):
    ww3.append(node(XS[k], YR, ANS[k], LW, G, cls="pop", d=res_t[k]))
    if k:
        ww3.append(cls_g(lk(k - 1, k, LIME, y=YR), "fade", res_t[k]))
ww3.append(cls_g(lk_none(5, YR, LIME), "fade", t_none + 0.2))
ww3.append(panel(y=244, h=40, d=0.3))
ww3.append(swap_text(180, 270, ["a on 5, b on 3", "5 → 3", "3 → 8", "8 → 9", "9 → 2", "2 → 6", "6 → None ✓"],
                     [0.4, lt[0], lt[1], lt[2], lt[3], lt[4], t_none], fs=15, final_fill=LIME))
figs["WalkWeave"] = "\n".join(ww3)

# ---------- Edge cases ----------
F = "edge-cases"
assert split_halves([4, 1, 7, 3, 9]) == ([4, 1, 7], [9, 3])
assert split_halves([4, 9]) == ([4], [9]) and split_halves([7]) == ([7], [])
e5, e2, e1 = at(F, "With", 1, 2.0), at(F, "Two", 1, 17.0), at(F, "One", 2, 22.0)
e5r = at(F, "last", 1, 14.5)
erows = [
    (12, "five nodes", e5 - 0.3, "[4, 1, 7] + [9, 3]", "[4, 9, 1, 3, 7]", "seven ends up last", e5r - 0.5),
    (98, "two nodes", e2 - 0.3, "[4] + [9]", "[4, 9]", "same as before", e2 + 0.8),
    (184, "one node", e1 - 0.3, "[7] + []", "[7]", "no back half", e1 + 0.8),
]
ed = []
for ry, label, d, a, b, note, dr in erows:
    ed.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="78" rx="12" fill="{P}"/></g>')
    ed.append(txt(20, ry + 24, label, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    ed.append(f'<text class="fade code" style="--d:{d + 0.2:.2f}s" x="20" y="{ry + 58}" font-size="14" font-weight="600" fill="{LW}">{esc(a)}</text>')
    ed.append(f'<path class="fade" style="--d:{dr - 0.2:.2f}s" d="M182 {ry + 52} h20 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    ed.append(f'<text class="pop code" style="--d:{dr:.2f}s" x="214" y="{ry + 58}" font-size="14" font-weight="600" fill="{LIME}">{esc(b)}</text>')
    ed.append(txt(340, ry + 24, note, 13, LIME, anchor="end", cls="fade", d=dr + 0.2, extra=' font-weight="600"'))
figs["EdgeCases"] = "\n".join(ed)

# ---------- The code, overview: four calls ----------
F = "code"
cn, cf, cfl, cc, cw_ = at(F, "nothing", 1, 6.0), at(F, "find", 1, 8.0), at(F, "Flip", 1, 10.5), at(F, "Cut", 1, 13.0), at(F, "weave", 1, 18.0)
MAIN = [
    (0, [("def ", K), ("reorder_list(head):", W)]),
    (1, [("if not ", K), ("head ", W), ("or not ", K), ("head.next:", W)]),
    (2, [("return", K)]),
    (1, [("middle = find_middle(head)", LIME)]),
    (1, [("second = reverse_list(middle.next)", LIME)]),
    (1, [("middle.next = ", LIME), ("None", K)]),
    (1, [("weave(head, second)", LIME)]),
]
CY0, LH = 24, 25


def bar(i, j, t_in, t_out=None, lh=LH, cy0=CY0):
    y = cy0 + 44 + i * lh - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


bars = [bar(1, 2, cn, cf - 0.05), bar(3, 3, cf, cfl - 0.05), bar(4, 4, cfl, cc - 0.05), bar(5, 5, cc, cw_ - 0.05), bar(6, 6, cw_)]
figs["Code"] = (code_window(MAIN, y0=CY0, lh=LH, under=bars) + "\n" + caption("reverse_list is part seven's loop.", cc + 1.5, y=270, color=LIME))

# ---------- The code, the key lines of the two loops ----------
F = "code-key-lines"
kw, kmv, kwe, ksv, klk, kmo = (at(F, "while", 1, 6.0), at(F, "moves", 1, 3.0), at(F, "Weaving", 1, 8.0),
                               at(F, "saves", 1, 9.0), at(F, "points", 1, 12.0), at(F, "moves", 2, 17.0))
KEYS = [
    (0, [("def ", K), ("find_middle(head):", W)]),
    (1, [("while ", K), ("fast ", W), ("and ", K), ("fast.next:", W)]),
    (2, [("slow = slow.next", LIME)]),
    (2, [("fast = fast.next.next", LIME)]),
    (0, []),
    (0, [("def ", K), ("weave(a, b):", W)]),
    (1, [("while ", K), ("b:", W)]),
    (2, [("an, bn = a.next, b.next", LIME)]),
    (2, [("a.next = b", LIME)]),
    (2, [("b.next = an", LIME)]),
    (2, [("a, b = an, bn", LIME)]),
]
KY0, KLH = 8, 21
kb = [bar(2, 3, kmv, kw - 0.05, lh=KLH, cy0=KY0), bar(1, 1, kw, kwe - 0.05, lh=KLH, cy0=KY0), bar(7, 7, ksv, klk - 0.05, lh=KLH, cy0=KY0),
      bar(8, 9, klk, kmo - 0.05, lh=KLH, cy0=KY0), bar(10, 10, kmo, lh=KLH, cy0=KY0)]


def ktag(i, s, t):
    return txt(340, KY0 + 44 + i * KLH, s, 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


figs["CodeKeyLines"] = (code_window(KEYS, y0=KY0, lh=KLH, h=11 * KLH + 30, under=kb) + "\n" + ktag(2, "one step", kmv + 0.1) + ktag(3, "two steps", kmv + 0.3)
                        + ktag(7, "save both", ksv + 0.1) + ktag(8, "link", klk + 0.1) + ktag(9, "link", klk + 0.3) + ktag(10, "move on", kmo + 0.1))

# ---------- The cost: three ways, to scale ----------
F = "cost"
steps_walk = walk_hops_formula(50000)
assert 600_000_000 < steps_walk < 650_000_000
t_sq, t_arr_, t_best = at(F, "squared", 1, 5.0), at(F, "array", 1, 14.0), at(F, "best", 1, 20.0)
BW = 190


def bars_row(y, name, t, steps_frac, steps_label, mem_frac, mem_label, good):
    sc = CORAL if not good else LIME
    mc = CORAL if mem_frac > 0.5 else LIME
    return "\n".join([
        txt(16, y, name, 14, LW, anchor="start", cls="fade", d=t, extra=' font-weight="600"'),
        txt(16, y + 24, "steps", 12, MUT, anchor="start", cls="fade", d=t + 0.1),
        f'<rect class="grow" style="--d:{t + 0.2:.2f}s" x="66" y="{y + 12}" width="{max(3, steps_frac * BW):.0f}" height="14" rx="4" fill="{sc}"/>',
        txt(66 + max(3, steps_frac * BW) + 6, y + 24, steps_label, 12, sc, anchor="start", cls="fade", d=t + 0.9, extra=' font-weight="600"'),
        txt(16, y + 44, "memory", 12, MUT, anchor="start", cls="fade", d=t + 0.1),
        f'<rect class="grow" style="--d:{t + 0.5:.2f}s" x="66" y="{y + 32}" width="{max(3, mem_frac * BW):.0f}" height="14" rx="4" fill="{mc}"/>',
        txt(66 + max(3, mem_frac * BW) + 6, y + 44, mem_label, 12, mc, anchor="start", cls="fade", d=t + 1.1, extra=' font-weight="600"'),
    ])


figs["Cost"] = "\n".join([
    txt(180, 16, "at 50,000 nodes, bars drawn to scale", 13, MUT, cls="fade", d=0.3),
    bars_row(40, "walk to the end each round", t_sq - 0.5, 1.0, "625 million", 0.0, "none", False),
    bars_row(120, "nodes in an array", t_arr_ - 0.5, 50000 / steps_walk, "50,000", 1.0, "50,000 entries", False),
    bars_row(200, "flip and weave", t_best - 0.5, 75000 / steps_walk, "about 75,000", 3 / 50000, "a few pointers", True),
])

# ---------- Watch out: the forgotten cut ----------
F = "watch-out"
t_two, t_loop, t_never = at(F, "two", 1, 3.0), at(F, "six", 5, 14.0), at(F, "never", 1, 20.0)
WY1, WY2 = 84, 206
LOOPX = XS[5]
wo = [
    bold(16, 24, "without the cut", 14, CORAL, anchor="start", cls="fade", d=0.3),
    chain(WY1, ANS, none=False, cls="fade", d=0.3),
    cls_g(f'<path d="M{LOOPX - 8} {WY1 - R - 1} C{LOOPX - 30} {WY1 - 56} {LOOPX + 30} {WY1 - 56} {LOOPX + 8} {WY1 - R - 9}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>'
          f'<path d="M{LOOPX + 8} {WY1 - R - 1} l-5 -10 h10 z" fill="{CORAL}"/>', "pop", t_loop),
    f'<text class="fade code" style="--d:{t_never - 0.5:.2f}s" x="16" y="{WY1 + 40}" font-size="14" font-weight="600" fill="{CORAL}">5 3 8 9 2 6 6 6 6 6 ...</text>',
    bold(16, 166, "with the cut", 14, LIME, anchor="start", cls="fade", d=t_never),
    cls_g(chain(WY2, ANS, color=LIME, fill=LW, ink=G), "fade", t_never + 0.2),
    cls_g(f'<rect x="24" y="242" width="312" height="40" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text class="code" x="180" y="267" text-anchor="middle" font-size="14" fill="{LIME}">middle.next = None</text>', "pop", t_never + 0.6),
]
figs["WatchOut"] = "\n".join(wo)

# ---------- Code cards must match solution.py line for line ----------
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines if parts]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip() and not l.strip().startswith('"""')]


assert shown(MAIN) == block("reorder_list"), (shown(MAIN), block("reorder_list"))
pool = block("find_middle") + block("weave")
sk = shown(KEYS)
pos = 0
for line in sk:
    pos = pool.index(line, pos) + 1          # raises if a shown line is missing or out of order
assert sk[0] == "def find_middle(head):" and sk[4] == "def weave(a, b):"

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
