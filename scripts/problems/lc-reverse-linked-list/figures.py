"""Generate the lc-reverse-linked-list short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-reverse-linked-list/figures.py src/components/shorts/figures/lc-reverse-linked-list
Walk timings come from the narration's word timings (public/shorts/lc-reverse-linked-list/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import build, trace_calls, trace_loop  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NR = 16

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-reverse-linked-list", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
    if MAN:
        print("WARNING: default used for", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers, linked-list-reversal and lc-linked-list-cycle templates) ----------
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


def panel(y=232, h=40, d=0.3, x=24, w=312):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def ring(x, y, color=LIME, r=21, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


# ---------- list pieces ----------
X = [30, 94, 158, 222, 286, 338]      # slot 0 and 5: None. Slots 1 to 4: the four nodes.
VALS = [6, 2, 8, 4]
REV_VALS = VALS[::-1]


def node(x, y, label, fill=P, ink=LW, cls="", d=None, r=NR, fs=15, stroke=MID):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    t = f'<text x="{x:g}" y="{y + fs * 0.34:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>' if label != "" else ""
    return f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>{t}</g>'


def harrow(x0, x1, y, color=MUT, w=2.5):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * 7
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 5:g} L{bx:g} {y + 5:g} z" fill="{color}"/>')


def link(a, b, color=MUT, y=120, xs=X, r=NR):
    """Arrow from slot a to slot b, edge to edge."""
    s = 1 if xs[b] > xs[a] else -1
    return harrow(xs[a] + s * (r + 3), xs[b] - s * (r + 3), y, color)


def none_txt(x, y, cls="", d=None, color=MUT, fs=12):
    c = (cls + " code") if cls else "code"
    st = f' style="--d:{d:.2f}s"' if d is not None else ""
    return f'<text class="{c}"{st} x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{color}">None</text>'


def up_ptr(x, label, color=LW, y=120, r=NR):
    tip = y - r - 4
    return (f'<path d="M{x:g} {tip} l-7 -11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip - 17}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def dn_ptr(x, label, color=LIME, y=120, r=NR):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-7 11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def slot_walk(inner, slots, times, y=120):
    return walk(inner, [(X[s], y) for s in slots], times)


def flip(a, b, t, y=120):
    """The arrow from slot a to slot b fades out at t, and the reversed arrow from b to a pops in, in lime."""
    return cls_g(cls_g(link(a, b, y=y), "fade", 0), "out", t) + "\n" + cls_g(link(b, a, LIME, y=y), "pop", t + 0.2)


def chain(y, vals, color=MUT, head=True, none_right=True, fill=P, ink=LW, cls="", d=0.0, first=1, head_dy=34):
    """Nodes on slots first.. with forward arrows, an optional None on the right and a head label."""
    n = len(vals)
    out = [link(first + k, first + k + 1, color, y=y) for k in range(n - 1 + (1 if none_right else 0))]
    out += [node(X[first + k], y, v, fill, ink) for k, v in enumerate(vals)]
    if none_right:
        out.append(none_txt(X[first + n], y))
    if head:
        out.append(txt(X[first], y + head_dy, "head", 13, MUT))
    body = "\n".join(out)
    return cls_g(body, cls, d) if cls else body


figs = {}

# ---------- Cover: one example, input and answer ----------
figs["Cover"] = "\n".join([
    txt(16, 34, "input", 13, MUT, anchor="start", cls="fade", d=0.2),
    chain(76, VALS, cls="up", d=0.1),
    f'<g class="fade" style="--d:.9s"><path d="M180 126 V160" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/><path d="M180 170 l-8 -12 h16 z" fill="{LIME}"/></g>',
    txt(16, 190, "answer", 13, MUT, anchor="start", cls="fade", d=1.2),
    chain(232, REV_VALS, color=LIME, cls="up", d=1.3, fill=LW, ink=G),
])

# ---------- The problem: an example solved by hand ----------
T = "Read the chain from the other end."
t_last = at(T, "last", 1, 11.5)
t_first = at(T, "first", 1, 8.5)
t_ret = at(T, "Return", 1, 9.5)
t_same = at(T, "same", 1, 10.3)
pt = [t_last + 0.3 + 0.45 * k for k in range(4)]
prow = [node(X[1 + k], 214, v, LW, G, cls="pop", d=pt[k]) for k, v in enumerate(REV_VALS)]
parr = [cls_g(link(1 + k, 2 + k, LIME, y=214), "fade", pt[k + 1] - 0.1) for k in range(3)]
figs["TheProblem"] = "\n".join([
    txt(16, 34, "the list you get", 13, MUT, anchor="start", cls="fade", d=0.3),
    chain(76, VALS, cls="up", d=0.4),
    cls_g(f'<path d="M{X[1]} 40 V50" stroke="{LW}" stroke-width="2"/>{ring(X[1], 76, LW, 21)}', "pop", t_first),
    txt(16, 168, "the same chain, turned around", 13, MUT, anchor="start", cls="fade", d=t_ret),
    *parr, *prow,
    cls_g(none_txt(X[5], 214), "fade", pt[-1] + 0.3),
    txt(X[1], 248, "new first node", 13, LIME, cls="fade", d=pt[0] + 0.4, extra=' font-weight="600"'),
    caption("Last node first.", pt[-1] + 0.6, y=284),
])

# ---------- The rules: empty, one node, repeats and negatives ----------
RT = "Up to five thousand nodes, maybe none."
rd = [at(RT, "empty", 1, 3.0) - 0.3, at(RT, "One", 1, 6.5) - 0.1, at(RT, "Values", 1, 9.5) - 0.2]
ra = [at(RT, "empty", 2, 5.0), at(RT, "reverse", 1, 8.0), at(RT, "nothing", 1, 14.0) - 0.4]
rrows = [(12, "empty list", "[]", "[]"), (98, "one node", "[6]", "[6]"), (184, "repeats and negatives", "[-3, 7, 7]", "[7, 7, -3]")]
rules = []
for k, (ry, label, a, b) in enumerate(rrows):
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="78" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, ry + 24, label, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(f'<text class="fade code" style="--d:{d + 0.2:.2f}s" x="20" y="{ry + 56}" font-size="18" font-weight="600" fill="{LW}">{esc(a)}</text>')
    rules.append(f'<path class="fade" style="--d:{ra[k] - 0.2:.2f}s" d="M150 {ry + 50} h26 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    rules.append(f'<text class="pop code" style="--d:{ra[k]:.2f}s" x="192" y="{ry + 56}" font-size="18" font-weight="600" fill="{LIME}">{esc(b)}</text>')
figs["TheRules"] = "\n".join(rules)

# ---------- Think first: what can you reach from a node? ----------
S = "Standing on a node, what can you reach?"
s_stand = at(S, "Stand", 1, 4.0)
s_ahead = at(S, "four", 1, 7.5)
s_back = at(S, "back", 1, 10.0)
s_only = at(S, "only", 1, 13.0)
TY = 92
figs["CanSeeBehind"] = "\n".join([
    chain(TY, VALS, head=False),
    cls_g(ring(X[3], TY, LIME, 22), "pop", s_stand),
    txt(X[3], TY - 40, "you are here", 13, LIME, cls="fade", d=s_stand + 0.2, extra=' font-weight="600"'),
    f'<g class="fade" style="--d:{s_ahead - 0.2:.2f}s">{link(3, 4, LIME, y=TY)}</g>',
    txt(X[4], TY + 40, "ahead: 4", 13, LIME, cls="fade", d=s_ahead, extra=' font-weight="600"'),
    f'<path class="draw" style="--d:{s_back:.2f}s" pathLength="1" d="M{X[3] - 14} {TY + 22} C{X[3] - 30} {TY + 56} {X[2] + 30} {TY + 56} {X[2] + 14} {TY + 22}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="3 6" stroke-linecap="round"/>',
    f'<text class="pop" style="--d:{s_back + 0.5:.2f}s" x="{(X[2] + X[3]) / 2:g}" y="{TY + 80}" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">?</text>',
    txt((X[2] + X[3]) / 2, TY + 104, "behind: no arrow", 13, CORAL, cls="fade", d=s_back + 0.6, extra=' font-weight="600"'),
    panel(y=222, h=56, d=0.3),
    swap_text(180, 256, ["you can only look forward", "a node knows only the one in front"], [0.4, s_only], fs=15, final_fill=LIME),
])

# ---------- The obvious way: copy the values, write them back backwards ----------
O = "Copy the values, then write them back backwards."
o_once = at(O, "once", 1, 3.2)
o_array = at(O, "array", 1, 5.4)
o_again = at(O, "again", 1, 7.2)
o_end = at(O, "end", 1, 9.5)
o_nodes = at(O, "nodes", 1, 12.0)
NY, AY = 66, 150
p1 = [o_once + 0.3 + 0.5 * k for k in range(4)]
o_write = at(O, "write", 3, 11.0)
p2 = [o_write + 0.2 + 0.6 * k for k in range(4)]
cells = []
for k, v in enumerate(VALS):
    x = X[1 + k]
    used = p2[3 - k]   # cells are taken from the end, so the last cell goes first
    cell = (f'<rect x="{x - 21}" y="{AY - 18}" width="42" height="36" rx="7" fill="{LW}"/>'
            f'<text x="{x}" y="{AY + 6}" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">{v}</text>')
    cells.append(f'<g class="gone" style="--d:{used + 0.2:.2f}s">{cls_g(cell, "pop", p1[k] + 0.15)}</g>')
nodes_vals = []
for k in range(4):
    nodes_vals.append(swap_text(X[1 + k], NY + 5, [str(VALS[k]), str(REV_VALS[k])], [0.3, p2[k] + 0.1], fs=15, fill=LW, fills=[LW, LIME]))
figs["CopyValues"] = "\n".join([
    *[link(1 + k, 2 + k, MUT, y=NY) for k in range(4)],
    *[node(X[1 + k], NY, "") for k in range(4)],
    none_txt(X[5], NY),
    *nodes_vals,
    txt(16, AY - 34, "array", 13, MUT, anchor="start", cls="fade", d=o_array - 0.4),
    *[f'<rect class="fade" style="--d:{o_array - 0.4:.2f}s" x="{X[1 + k] - 21}" y="{AY - 18}" width="42" height="36" rx="7" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>' for k in range(4)],
    *cells,
    cls_g(walk(ring(X[4], NY, LW, 22), [(X[1], NY), (X[2], NY), (X[3], NY), (X[4], NY)], p1[1:]), "fade", o_once - 0.1),
    cls_g(walk(ring(X[4], NY, LIME, 25), [(X[1], NY), (X[2], NY), (X[3], NY), (X[4], NY)], p2[1:]), "fade", o_again + 0.4),
    panel(y=204, h=44, d=0.3),
    swap_text(180, 232, ["two walks and a copy", "walk one: every value into the array", "walk two: back out, last one first", "4, 8, 2, 6 ✓"],
              [0.4, o_once, o_again, p2[-1] + 0.5], fs=15, final_fill=LIME),
    caption("Same nodes. Different values.", o_nodes + 1.0, y=276, color=MUT),
])

# ---------- The cost of the copy ----------
C1 = "It works, but it copies every value."
c_array = at(C1, "array", 1, 3.0)
c_five = at(C1, "Five", 1, 5.5)
c_walks = at(C1, "walks", 1, 10.0)
c_nodes = at(C1, "Only", 1, 12.0)
cost1 = [txt(16, 28, "the list", 13, MUT, anchor="start", cls="fade", d=0.2)]
N = 20
for k in range(N):
    x = 16 + k * 16.4
    cost1.append(f'<rect class="fade" style="--d:{0.3 + 0.02 * k:.2f}s" x="{x:.1f}" y="38" width="12" height="12" rx="3" fill="{LW}"/>')
cost1.append(f'<rect x="8" y="94" width="344" height="116" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
cost1.append(txt(20, 116, "the array", 13, MUT, anchor="start", cls="fade", d=c_array))
step = max(0.08, min(0.2, (c_walks - c_five - 0.8) / N))
for k in range(N):
    row_, col = divmod(k, 10)
    x = 20 + col * 33
    y = 128 + row_ * 36
    cost1.append(f'<g class="pop" style="--d:{c_five + 0.2 + step * k:.2f}s"><rect x="{x}" y="{y}" width="28" height="28" rx="6" fill="{CORAL}"/></g>')
    cost1.append(f'<path class="draw" style="--d:{c_five + 0.1 + step * k:.2f}s" pathLength="1" d="M{16 + k * 16.4 + 6:.1f} 52 V80" stroke="{MID}" stroke-width="1.5" fill="none"/>')
cost1.append(txt(180, 238, "5,000 nodes", 15, LW, extra=' font-weight="600"', cls="fade", d=c_five))
cost1.append(txt(180, 258, "5,000 entries and two walks", 15, CORAL, extra=' font-weight="600"', cls="fade", d=c_walks - 0.5))
cost1.append(caption("The nodes never move.", c_nodes, y=284, color=MUT))
figs["CopyCost"] = "\n".join(cost1)

# ---------- The key idea: leave the values, turn the arrows ----------
KI = "Leave the values. Turn the arrows."
k_pat = at(KI, "This", 1, 2.5)
k_keep = at(KI, "keeps", 1, 9.0)
k_arrow = at(KI, "arrow", 1, 12.0)
k_prev = at(KI, "previous", 1, 17.0)
KY = 124
ARC = (f'<path d="M{X[3] - 6} {KY - NR - 3} C{X[3] - 14} {KY - NR - 40} {X[2] + 14} {KY - NR - 40} {X[2] + 6} {KY - NR - 6}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
       f'<path d="M{X[2] + 5} {KY - NR - 2} l-1 -11 l11 4 z" fill="{LIME}"/>')
figs["KeyIdea"] = "\n".join([
    f'<g class="pop" style="--d:{k_pat:.2f}s"><rect x="40" y="10" width="280" height="34" rx="17" fill="{LIME}"/>'
    f'<text x="180" y="32" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 7</text></g>',
    link(1, 2, MUT, y=KY), link(2, 3, MUT, y=KY),
    cls_g(cls_g(link(3, 4, MUT, y=KY), "fade", 0), "out", k_arrow),
    cls_g(link(4, 5, MUT, y=KY), "fade", 0),
    *[node(X[1 + k], KY, v) for k, v in enumerate(VALS)],
    none_txt(X[5], KY),
    cls_g("".join(f'<circle cx="{X[1 + k]}" cy="{KY}" r="22" fill="none" stroke="{LW}" stroke-width="2.5"/>' for k in range(4)), "fade", k_keep),
    txt(180, 204, "every value stays put", 14, LW, cls="fade", d=k_keep + 0.3, extra=' font-weight="600"'),
    cls_g(ARC, "pop", k_arrow + 0.25),
    cls_g(dn_ptr(X[2], "previous", LW, y=KY), "pop", k_prev),
    cls_g(dn_ptr(X[3], "current", LIME, y=KY), "pop", k_arrow - 0.2),
    panel(y=228, h=44, d=0.3),
    swap_text(180, 256, ["turn the arrows, not the values", "8 now points at 2, the node behind it"], [0.4, k_arrow + 0.5], fs=15, final_fill=LIME),
])

# ---------- The walk: the loop on six, two, eight, four ----------
WT = "Four steps turn six, two, eight, four around."
C = [at(WT, "points", k, 6.0 + 2.2 * k) for k in (1, 2, 3, 4)]
w_stop = at(WT, "stop", 1, 14.5)
w_head = at(WT, "head", 1, 18.5)
WY = 112
ev = trace_loop(build(VALS))
assert ev == [(6, None), (2, 6), (8, 2), (4, 8)]
tr = [*[node(X[1 + k], WY, v) for k, v in enumerate(VALS)], none_txt(X[0], WY), none_txt(X[5], WY)]
# each forward arrow fades out as its node is fixed, and the reversed arrow pops in, in lime.
# the first node points at None (slot 0), the others at the node behind them.
for k in (1, 2, 3, 4):
    old = link(k, k + 1, y=WY)
    tr.append(cls_g(cls_g(old, "fade", 0), "out", C[k - 1] + 0.05))
    tr.append(cls_g(link(k, k - 1, LIME, y=WY), "pop", C[k - 1] + 0.25))
tr.append(f'<g class="fade" style="--d:{C[0] - 0.4:.2f}s">{slot_walk(up_ptr(X[5], "next", MUT, y=WY), [2, 3, 4, 5], [c - 0.35 for c in C[1:]], y=WY)}</g>')
tr.append(slot_walk(up_ptr(X[4], "prev", LW, y=WY), [0, 1, 2, 3, 4], [c + 0.6 for c in C], y=WY))
tr.append(slot_walk(dn_ptr(X[5], "curr", LIME, y=WY), [1, 2, 3, 4, 5], [c + 0.85 for c in C], y=WY))
tr.append(node(X[4], WY, 4, LIME, G, cls="pop", d=w_head + 0.3))
tr.append(bold(X[4], WY + 74, "new head", 13, LIME, cls="fade", d=w_head + 0.4))
tr.append(txt(300, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3))
tr.append(swap_text(316, 24, [str(k) for k in range(5)], [0.3] + C, fs=15, code=True))
tr.append(panel(y=220, h=48))
tr.append(swap_text(180, 250, ["prev None, curr 6", "6 → None", "2 → 6", "8 → 2", "4 → 8", "curr is None: stop", "prev is on 4, the new head ✓"],
                    [0.4] + [c + 0.1 for c in C] + [w_stop, w_head], fs=15, final_fill=LIME))
figs["Walk"] = "\n".join(tr)

# ---------- Edge cases: the same loop on empty, one and two nodes ----------
E = "The same loop handles tiny lists."
e_empty = at(E, "empty", 1, 3.5)
e_one = at(E, "One", 1, 9.5)
e_two = at(E, "Two", 1, 15.0)
RY = [46, 130, 214]
R2 = 12


SP = 52   # spacing of the mini nodes


def mini(x, y, vals, color=MUT, fill=P, ink=LW):
    out = []
    for k, v in enumerate(vals):
        out.append(f'<circle cx="{x + SP * k}" cy="{y}" r="{R2}" fill="{fill}" stroke="{MID}" stroke-width="2"/>'
                   f'<text x="{x + SP * k}" y="{y + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{v}</text>')
        out.append(harrow(x + SP * k + R2 + 3, x + SP * (k + 1) - 8 - (0 if k < len(vals) - 1 else 12), y, color, 2))
    out.append(f'<text class="code" x="{x + SP * len(vals) + 2}" y="{y + 4}" text-anchor="middle" font-size="12" fill="{MUT}">None</text>')
    return "".join(out)


def mini_none(x, y):
    return (f'<text class="code" x="{x}" y="{y + 4}" text-anchor="middle" font-size="12" fill="{MUT}">None</text>')


ed = []
ET = [e_empty, e_one, e_two]
notes = ["the loop never runs", "one step, one arrow", "two steps"]
labels = ["empty list", "one node", "two nodes"]
before = [lambda y: mini_none(60, y), lambda y: mini(34, y, [7]), lambda y: mini(34, y, [5, 9])]
after = [lambda y: mini_none(250, y), lambda y: mini(220, y, [7], LIME, LW, G), lambda y: mini(220, y, [9, 5], LIME, LW, G)]
for k in range(3):
    ry = RY[k]
    d = ET[k] - 0.5
    ed.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry - 36}" width="344" height="76" rx="12" fill="{P}"/></g>')
    ed.append(txt(20, ry - 18, labels[k], 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    ed.append(f'<g class="fade" style="--d:{d + 0.2:.2f}s">{before[k](ry + 4)}</g>')
    ed.append(f'<g class="fade" style="--d:{d + 0.2:.2f}s"><path d="M168 {ry + 4} h26 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    ed.append(f'<g class="pop" style="--d:{d + 1.4:.2f}s">{after[k](ry + 4)}</g>')
    ed.append(txt(340, ry - 18, notes[k], 13, LIME, anchor="end", cls="fade", d=d + 1.4, extra=' font-weight="600"'))
figs["EdgeCases"] = "\n".join(ed)

# ---------- Code: must match solution.py reverse_list exactly ----------
CD = "Four lines in a loop."
c_start = at(CD, "Start", 1, 3.0)
c_while = at(CD, "While", 1, 7.0)
c_save = at(CD, "save", 1, 9.0)
c_point = at(CD, "point", 1, 11.0)
c_move = at(CD, "move", 1, 13.0)
c_ret = at(CD, "return", 1, 17.0)
REV = [
    (0, [("def ", K), ("reverse_list(head):", W)]),
    (1, [("prev, curr = ", W), ("None", K), (", head", W)]),
    (1, [("while ", K), ("curr:", W)]),
    (2, [("nxt = curr.next", LIME)]),
    (2, [("curr.next = prev", LIME)]),
    (2, [("prev = curr", LIME)]),
    (2, [("curr = nxt", LIME)]),
    (1, [("return ", K), ("prev", W)]),
]
CY0, LH = 24, 24


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t):
    y = CY0 + 44 + i * LH
    return txt(340, y, s, 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


bars = [bar(1, 1, c_start, c_while - 0.05), bar(2, 2, c_while, c_save - 0.05), bar(3, 3, c_save, c_point - 0.05),
        bar(4, 4, c_point, c_move - 0.05), bar(5, 6, c_move, c_ret - 0.05), bar(7, 7, c_ret)]
figs["Code"] = (code_window(REV, y0=CY0, lh=LH, under=bars) + "\n" + tag(3, "save", c_save + 0.1) + tag(4, "flip", c_point + 0.1)
                + tag(5, "move", c_move + 0.1) + tag(6, "move", c_move + 0.3) + "\n" + caption("Returns prev, the new head.", 2.2, y=276))

# ---------- The follow up, the idea: let the rest reverse itself ----------
RI = "Let the rest of the list reverse itself."
r_follow = at(RI, "follow", 1, 3.5)
r_suppose = at(RI, "Suppose", 1, 6.0)
r_turns = at(RI, "turns", 1, 10.5)
r_tail = at(RI, "tail", 1, 15.5)
r_point = at(RI, "Point", 1, 17.5)
r_then = at(RI, "then", 1, 21.0)
# the chain after the call on the rest: 4 -> 8 -> 2, and six still points at two
figs["RecIdea"] = "\n".join([
    txt(16, 26, "the list", 13, MUT, anchor="start", cls="fade", d=0.2),
    cls_g(chain(54, VALS, head=False), "fade", 0.3),
    cls_g(f'<rect x="{X[2] - 24}" y="30" width="{X[4] - X[2] + 48}" height="48" rx="24" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>', "fade", r_suppose + 0.5),
    txt((X[2] + X[4]) / 2, 96, "the rest", 13, LIME, cls="fade", d=r_suppose + 0.7, extra=' font-weight="600"'),
    # after the call on the rest: 4 -> 8 -> 2 and six still points at two
    txt(16, 138, "after the call on the rest", 13, MUT, anchor="start", cls="fade", d=r_turns - 0.3),
    cls_g("".join([link(1, 2, LIME, y=172), link(2, 3, LIME, y=172),
                   node(X[1], 172, 4, LIME, G), node(X[2], 172, 8, LIME, G), node(X[3], 172, 2, LIME, G)]), "fade", r_turns),
    cls_g(node(X[4], 172, 6) , "fade", r_turns + 0.3),
    cls_g(cls_g(f'<path d="M{X[4] - 12} {172 - NR - 2} C{X[4] - 30} {172 - NR - 34} {X[3] + 30} {172 - NR - 34} {X[3] + 12} {172 - NR - 4}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<path d="M{X[3] + 11} {172 - NR - 2} l-2 -11 l11 3 z" fill="{CORAL}"/>'
                + txt((X[3] + X[4]) / 2, 124, "old arrow", 13, CORAL, extra=' font-weight="600"'), "fade", r_turns + 0.5), "out", r_point),
    txt(X[3] + 4, 172 + 38, "tail", 13, LIME, cls="fade", d=r_tail, extra=' font-weight="600"'),
    cls_g(link(3, 4, LIME, y=172), "pop", r_point + 0.3),
    cls_g(link(4, 5, LIME, y=172) + none_txt(X[5], 172), "pop", r_then + 0.2),
    panel(y=226, h=56, d=0.3, x=8, w=344),
    f'<text class="fade code" style="--d:{r_point:.2f}s" x="180" y="249" text-anchor="middle" font-size="13" fill="{LW}">head.next.next = head</text>',
    f'<text class="fade code" style="--d:{r_then:.2f}s" x="180" y="271" text-anchor="middle" font-size="13" fill="{LW}">head.next = None</text>',
])

# ---------- The follow up, the walk: calls down, fixes on the way back ----------
CW = "Calls go down, then fix one arrow each on the way back."
tc = trace_calls(build(VALS))
assert tc == [("call", 6), ("call", 2), ("call", 8), ("call", 4), ("base", 4), ("fix", 8), ("fix", 2), ("fix", 6)]
cw_call = [at(CW, "six", 1, 3.0), at(CW, "two", 1, 4.4), at(CW, "eight", 1, 5.6), at(CW, "four", 1, 7.0)]
cw_base = at(CW, "itself", 1, 11.0)
cw_back = at(CW, "Back", 2, 12.5)
cw_f8 = at(CW, "points", 1, 14.0)
cw_f2 = at(CW, "two", 2, 17.0)
cw_f6 = at(CW, "six", 2, 19.0)
RYW = 56
fy = [108 + 32 * k for k in range(4)]
vals_call = [6, 2, 8, 4]
cw = [*[node(X[1 + k], RYW, v) for k, v in enumerate(VALS)], none_txt(X[0], RYW), none_txt(X[5], RYW)]
# arrows: each original forward arrow is replaced, in the order the fixes happen
orig = {1: (1, 2, cw_f6), 2: (2, 3, cw_f2), 3: (3, 4, cw_f8)}
for k in (1, 2, 3):
    a, b, t = orig[k]
    cw.append(cls_g(cls_g(link(a, b, y=RYW), "fade", 0), "out", t))
    cw.append(cls_g(link(b, a, LIME, y=RYW), "pop", t + 0.25))
cw.append(cls_g(cls_g(link(4, 5, MUT, y=RYW), "fade", 0), "out", cw_base + 0.3))
cw.append(cls_g(link(1, 0, LIME, y=RYW), "pop", cw_f6 + 0.25))
# the arrow out of four is cut once, when its call fixes
# ring walks down with the calls and back up with the fixes
cw.append(cls_g(walk(ring(X[1], RYW, LIME, 22), [(X[1], RYW), (X[2], RYW), (X[3], RYW), (X[4], RYW), (X[3], RYW), (X[2], RYW), (X[1], RYW)],
                     [cw_call[1], cw_call[2], cw_call[3], cw_f8 - 0.4, cw_f2 - 0.4, cw_f6 - 0.4]), "fade", 0.2))
for k in range(4):
    ret_t = [cw_f6, cw_f2, cw_f8, cw_base][k] + 0.9
    fr = (f'<rect x="16" y="{fy[k]}" width="200" height="26" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text class="code" x="28" y="{fy[k] + 18}" font-size="13" fill="{LW}">reverse({vals_call[k]})</text>')
    cw.append(f'<g class="out" style="--d:{ret_t:.2f}s">{cls_g(fr, "pop", cw_call[k])}</g>')
cw.append(f'<g class="out" style="--d:{cw_base + 0.9:.2f}s">' + txt(228, fy[3] + 18, "returns 4", 13, LIME, anchor="start", cls="fade", d=cw_base, extra=' font-weight="600"') + "</g>")
cw.append(caption("One arrow fixed per call.", cw_f6 + 1.4, y=184, color=MUT))
cw.append(node(X[4], RYW, 4, LIME, G, cls="pop", d=cw_f6 + 0.6))
cw.append(bold(X[4], RYW + 36, "new head", 13, LIME, cls="fade", d=cw_f6 + 0.7))
cw.append(panel(y=240, h=40))
cw.append(swap_text(180, 266, ["call on 6", "call on 2", "call on 8", "call on 4", "4 is last: return 4", "4 → 8", "8 → 2", "2 → 6, and 6 → None ✓"],
                    [0.4] + cw_call[1:] + [cw_base, cw_f8 + 0.1, cw_f2 + 0.1, cw_f6 + 0.1],
                    fs=15, final_fill=LIME))
figs["RecWalk"] = "\n".join(s for s in cw if s)

# ---------- The cost: three bars at n = 5,000 ----------
CS = "Three ways, side by side."
s_time = at(CS, "time", 1, 4.0)
s_copy = at(CS, "copy", 1, 7.0)
s_rec = at(CS, "recursive", 1, 11.5)
s_cap = at(CS, "caps", 1, 16.0)
s_loop = at(CS, "loop", 1, 21.0)
figs["Cost"] = "\n".join([
    f'<g class="up" style="--d:{s_time - 0.3:.2f}s"><rect x="16" y="8" width="328" height="36" rx="10" fill="{P}"/>'
    f'<text x="180" y="31" text-anchor="middle" font-size="14" fill="{LW}">time: every way visits each node, n steps</text></g>',
    bold(180, 68, "extra memory for n = 5,000 nodes", 14, LW, cls="fade", d=s_copy - 0.6),
    txt(16, 94, "copy the values", 13, MUT, anchor="start", cls="fade", d=s_copy),
    f'<rect class="grow" style="--d:{s_copy + 0.1:.2f}s" x="16" y="102" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 142, "5,000 entries", 14, CORAL, anchor="end", cls="fade", d=s_copy + 0.9),
    txt(16, 168, "recursion", 13, MUT, anchor="start", cls="fade", d=s_rec),
    f'<rect class="grow" style="--d:{s_rec + 0.1:.2f}s" x="16" y="176" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 216, "5,000 open calls", 14, CORAL, anchor="end", cls="fade", d=s_rec + 0.9),
    txt(16, 242, "the loop", 13, MUT, anchor="start", cls="fade", d=s_loop),
    f'<rect class="grow" style="--d:{s_loop + 0.1:.2f}s" x="16" y="250" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    bold(28, 267, "3 pointers, any length", 14, LIME, anchor="start", cls="fade", d=s_loop + 0.5),
    txt(344, 290, "bars drawn to scale", 13, MUT, anchor="end", cls="fade", d=s_loop + 1.2),
])

# ---------- Watch out: two bugs ----------
WO = "Return previous, and save next first."
w_ret = at(WO, "return", 2, 4.0)
w_save = at(WO, "save", 2, 11.0)
w_fix = at(WO, "lost", 1, 17.0)
bad1 = code_window([
    (0, [("while ", K), ("curr:", W)]),
    (1, [("...", MUT)]),
    (0, [("return ", K), ("curr", CORAL)]),
], y0=10, h=104, d0=0.3, w=344)
bad2 = code_window([
    (0, [("curr.next = prev", CORAL)]),
    (0, [("nxt = curr.next", W)]),
    (0, [("# nxt is prev now", MUT)]),
], y0=122, h=104, d0=0.3, w=344)
figs["WatchOut"] = "\n".join([
    f'<g class="up" style="--d:{w_ret - 0.5:.2f}s">{bad1}'
    f'<text x="338" y="38" text-anchor="end" font-size="13" font-weight="600" fill="{CORAL}">✗ gives back None</text></g>',
    f'<g class="up" style="--d:{w_save - 0.5:.2f}s">{bad2}'
    f'<text x="338" y="150" text-anchor="end" font-size="13" font-weight="600" fill="{CORAL}">✗ the rest is lost</text></g>',
    f'<g class="pop" style="--d:{w_fix:.2f}s"><rect x="8" y="234" width="344" height="48" rx="12" fill="{LIME}"/>'
    f'<text x="180" y="263" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">save, flip, move, return prev</text></g>',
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
    lines = [l for l in src[i:j] if l.strip() and not l.strip().startswith('"""')]
    return lines


assert shown(REV) == block("reverse_list"), (shown(REV), block("reverse_list"))
assert [l.strip() for l in block("reverse_recursive")][-3:-1] == ["head.next.next = head", "head.next = None"]

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
