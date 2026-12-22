"""Generate the lc-copy-list-with-random-pointer short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-copy-list-with-random-pointer/figures.py src/components/shorts/figures/lc-copy-list-with-random-pointer

The traces and numbers come from the tested module solution.py. The walk timings come from the
narration's word timings (public/shorts/<slug>/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import EX, map_counts, map_trace, walk_steps, walk_trace, woven, worst  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-copy-list-with-random-pointer"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the facts every figure relies on ----------
VALS = [v for v, _ in EX]
RAND = [r for _, r in EX]
assert VALS == [7, 3, 7, 5] and RAND == [2, None, 2, 1]
WALK = walk_trace(EX)
assert [s for _, _, s in WALK] == [2, 0, 2, 1] and walk_steps(EX) == 5
WORST = walk_steps(worst(1000))
ENTRIES, LOOKUPS = map_counts(worst(1000))
assert (WORST, ENTRIES, LOOKUPS) == (999_000, 1000, 2000)
assert [c for _, c in woven(EX)] == [False, True] * 4 and [v for v, _ in woven(EX)] == [7, 7, 3, 3, 7, 7, 5, 5]
assert map_trace(EX)[4:] == [("wire", 0, 1, 2), ("wire", 1, 2, None), ("wire", 2, 3, 2), ("wire", 3, None, 1)]

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0):
    """Start time of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits, c["text"])
    return c["words"][hits[occ - 1]][0]


def times(card, specs):
    """specs: (phrase, occurrence, default). Returns the start times, checked to be in order."""
    ts = [at(card, p, o, d) for p, o, d in specs]
    assert all(b >= a for a, b in zip(ts, ts[1:])), (card, ts)
    return ts


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    c = (cls + (" code" if code else "")).strip()
    a = f' class="{c}"' if c else ""
    st = f' style="--d:{d:.2f}s"' if d is not None else ""
    w = ' font-weight="600"' if bold else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def span(t_in, t_out, body, cls="fade"):
    """body appears at t_in and is gone at t_out (None: stays)."""
    el = g(cls, t_in, body) if t_in is not None else body
    return g("out", t_out, el) if t_out is not None else el


def swap(x, y, values, ts, fs=15, fill=LW, final=LIME):
    """One line of status text whose value changes at ts[k]; the old one is gone before the new shows."""
    out = []
    for k, (v, t) in enumerate(zip(values, ts)):
        last = k == len(values) - 1
        el = txt(x, y, v, fs, final if last else fill, cls="fade", d=t, bold=True)
        if not last:
            el = g("out", ts[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def caption(text, d, y=290, color=LIME):
    return txt(180, y, text, 15, color, cls="fade", d=d, bold=True)


def panel(x, y, w, h, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="12" fill="{P}"{s}/>'


# ---------- nodes and arrows ----------
def node(x, y, label, kind="orig", r=17, fs=15):
    fill, ink, stroke = {"orig": (LW, G, LW), "copy": (LIME, G, LIME), "ghost": (G, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[kind]
    dash = ' stroke-dasharray="4 4"' if kind == "ghost" else ""
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'
            f'<text x="{x:g}" y="{y + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


def ring(x, y, color=LIME, r=22, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def head(ex, ey, ux, uy, color, size=8, cls="", d=None):
    hx, hy = ex - ux * size, ey - uy * size
    px, py = -uy * size * 0.6, ux * size * 0.6
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<path{a} d="M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/>'


def line_arrow(x1, x2, y, r=17, color=LW, w=2.5, size=7, cls="", d=None):
    """A next arrow between two nodes on one row."""
    a, b = x1 + r + 2, x2 - r - 1
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a_}><path d="M{a:g} {y:g} L{b - size + 1:g} {y:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            + head(b, y, 1, 0, color, size) + '</g>')


def arc(x1, x2, y, side, h, r=17, color=LIME, w=2.5, d=None, size=8, dash=False):
    """A random arrow. side -1 goes over the row, +1 under it. x1 == x2 is a loop on one node.
    With d the line draws itself from d and the head pops; without, it is already there."""
    if x1 == x2:
        sx, sy = x1 + 1, y + side * r
        ex, ey = x1 + r * 0.8, y + side * r * 0.66
        c1 = (x1 - 6, y + side * (r + h * 1.3))
        c2 = (x1 + r + 22, y + side * (r + h * 1.1))
    else:
        s = 1 if x2 > x1 else -1
        sx, sy = x1 + s * 6, y + side * (r - 1)
        ex, ey = x2 - s * 7, y + side * (r + 0.5)
        cy = y + side * (r + h * 1.33)
        c1, c2 = (x1 + s * 22, cy), (x2 - s * 22, cy)
    tx, ty = ex - c2[0], ey - c2[1]
    L = math.hypot(tx, ty)
    ux, uy = tx / L, ty / L
    path = f"M{sx:.1f} {sy:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {ex - ux * 5:.1f} {ey - uy * 5:.1f}"
    da = ' stroke-dasharray="6 5"' if dash else ""
    if d is None:
        return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>'
                + head(ex, ey, ux, uy, color, size))
    if dash:
        return g("fade", d, f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>'
                 + head(ex, ey, ux, uy, color, size))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            + head(ex, ey, ux, uy, color, size, "fade", d + 0.55))


def nothing(x, y, side=-1, r=17, color=LIME, fs=12):
    """A random arrow that points nowhere: a short slanted stub ending in a slashed circle."""
    x1, y1 = x - r * 0.6, y + side * r * 0.82
    x2, y2 = x1 - 8, y1 + side * 11
    cx, cy = x2 - 4, y2 + side * 6
    return (f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="7" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{cx - 5:g} {cy + 5:g} L{cx + 5:g} {cy - 5:g}" stroke="{color}" stroke-width="2"/>')


def walk(inner, path, ts):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at ts[k - 1]."""
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx or dy:
            out = f'<g class="move" style="--d:{ts[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def vlink(x, y1, y2, color=MUT, r=17):
    """A dotted link from an original to its copy: one entry of the dictionary."""
    return f'<path d="M{x:g} {y1 + r + 3:g} L{x:g} {y2 - r - 3:g}" stroke="{color}" stroke-width="2.5" stroke-dasharray="2 6" stroke-linecap="round" fill="none"/>'


XS = [86, 160, 234, 308]                  # the four nodes
ARC_H = {0: 42, 2: 26, 3: 54}             # arc height per source node


def rand_arc(i, y, side, d=None, color=LIME, dash=False, xs=XS, r=17):
    j = RAND[i]
    if j is None:
        el = nothing(xs[i], y, side, r, color)
        return g("fade", d, el) if d is not None else el
    return arc(xs[i], xs[j], y, side, ARC_H[i], r, color, d=d, dash=dash)


def chain(y, kind="orig", xs=XS, r=17):
    return "".join(line_arrow(xs[k], xs[k + 1], y, r) for k in range(3)) + "".join(node(xs[k], y, VALS[k], kind, r) for k in range(4))


def row_label(y, s, color=MUT):
    return txt(8, y + 5, s, 13, color, "start", bold=True)


def full(y, side, kind="orig", label=None):
    """A whole list: next arrows, nodes and random arrows."""
    out = chain(y, kind) + "".join(rand_arc(i, y, side) for i in range(4))
    if label:
        out += row_label(y, label, MUT if kind == "orig" else LIME)
    return out


figs = {}

# ---------- Cover (card 1) ----------
cv = [full(84, -1, "orig", "list"),
      g("up", 0.5, full(188, 1, "copy", "copy")),
      txt(14, 276, "input", 13, MUT, "start"), txt(58, 276, "[[7,2],[3,null],[7,2],[5,1]]", 14, LW, "start", bold=True, code=True),
      txt(14, 296, "value, then where random points", 12, MUT, "start")]
figs["Cover"] = "\n".join(cv)

# ---------- The problem (card 2) ----------
C = 2
t_chain, t_next, t_rand, t_any, t_self, t_none, t_copy = times(C, [
    ("A linked list", 1, 0.2), ("next arrow", 1, 4.0), ("random arrow", 1, 6.5), ("any node", 1, 8.5),
    ("even itself", 1, 10.0), ("at nothing", 1, 11.5), ("Copy the whole", 1, 13.0)])
Y = 130
pr = []
pr.append("".join(g("pop", t_chain + 0.25 * k, node(XS[k], Y, VALS[k])) for k in range(4)))
pr.append("".join(line_arrow(XS[k], XS[k + 1], Y, cls="fade", d=t_next + 0.2 * k) for k in range(3)))
pr.append(row_label(Y, "list"))
pr.append(g("fade", t_next, txt((XS[0] + XS[1]) / 2, Y + 38, "next", 13, LW, bold=True)))
pr.append(rand_arc(0, Y, -1, d=t_rand) + rand_arc(3, Y, -1, d=t_any) + rand_arc(2, Y, -1, d=t_self) + rand_arc(1, Y, -1, d=t_none))
pr.append(g("fade", t_rand + 0.4, txt(XS[1], 40, "random", 13, LIME, bold=True)))
pr.append(g("pop", t_copy, panel(8, 200, 344, 66, LIME) + txt(180, 228, "copy every node and every arrow", 16, LIME, bold=True)
              + txt(180, 252, "values, next and random", 13, MUT)))
figs["TheProblem"] = "\n".join(pr)

# ---------- A copy shares nothing (card 3) ----------
C = 3
t_new, t_never, t_if, t_third = times(C, [("A deep copy", 1, 0.3), ("never on", 1, 7.0), ("If the first", 1, 9.5), ("points at the third", 2, 14.0)])
Y1, Y2 = 80, 210
dc = [full(Y1, -1, "orig", "list")]
dc.append("".join(g("pop", t_new + 0.3 + 0.25 * k, node(XS[k], Y2, VALS[k], "copy")) for k in range(4)))
dc.append("".join(line_arrow(XS[k], XS[k + 1], Y2, cls="fade", d=t_new + 1.5) for k in range(3)))
dc.append(g("fade", t_new, row_label(Y2, "copy", LIME)))
# the mistake: the copy's random aims at an original
wrong = (f'<path d="M{XS[0] + 8} {Y2 - 16} C{XS[0] + 40} {Y2 - 60} {XS[2] - 40} {Y1 + 80} {XS[2] - 4} {Y1 + 27}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5"/>'
         + head(XS[2], Y1 + 18, 0.45, -0.89, CORAL, 10))
dc.append(span(t_never - 0.3, t_if - 0.35, wrong + ring(XS[2], Y1, CORAL) + txt(348, 152, "lands on an original ✗", 14, CORAL, "end", bold=True)))
dc.append(g("fade", t_if, ring(XS[0], Y1) + ring(XS[2], Y1)))
dc.append(g("fade", t_third - 0.8, ring(XS[0], Y2) + ring(XS[2], Y2)))
dc.append(arc(XS[0], XS[2], Y2, 1, 42, d=t_third))
dc.append(g("fade", t_third + 0.8, txt(180, 292, "copy lands on copy ✓", 15, LIME, bold=True)))
figs["DeepCopy"] = "\n".join(dc)

# ---------- The rules (card 4) ----------
C = 4
t_1000, t_rep, t_ahead, t_behind, t_own, t_no, t_empty = times(C, [
    ("at most", 1, 0.3), ("Values can", 1, 4.0), ("point ahead", 1, 8.0), ("behind", 1, 9.2),
    ("its own", 1, 10.4), ("or nowhere", 1, 11.6), ("can be empty", 1, 13.0)])
rl = [g("up", t_1000, panel(8, 8, 168, 84) + txt(92, 52, "1,000", 34, LIME, bold=True) + txt(92, 78, "nodes at most", 13, LW))]
rl.append(g("up", t_rep, panel(184, 8, 168, 84) + node(226, 40, 7, "orig", 15, 14) + node(310, 40, 7, "orig", 15, 14)
              + txt(268, 46, "=", 20, CORAL, bold=True) + txt(268, 78, "values can repeat", 13, LW)))


def mini(x0, y0, label, a, b, t):
    """One kind of random arrow, on a row of three small nodes."""
    xs = [x0 + 36, x0 + 84, x0 + 132]
    y = y0 + 52
    body = panel(x0, y0, 168, 86)
    body += "".join(line_arrow(xs[k], xs[k + 1], y, 11, MUT, 2, 6) for k in range(2))
    body += "".join(node(xs[k], y, "", "orig" if k == a else "ghost", 11) for k in range(3))
    body += txt(x0 + 84, y0 + 80, label, 13, LIME, bold=True)
    if b is None:
        stub = nothing(xs[a], y, -1, 11)
    else:
        stub = arc(xs[a], xs[b], y, -1, 20 if a != b else 16, 11)
    return g("up", t, body) + g("fade", t + 0.35, stub)


rl.append(mini(8, 98, "ahead", 0, 2, t_ahead - 0.3))
rl.append(mini(184, 98, "behind", 2, 0, t_behind - 0.2))
rl.append(mini(8, 190, "its own node", 1, 1, t_own - 0.2))
rl.append(mini(184, 190, "nowhere", 1, None, t_no - 0.2))
rl.append(g("pop", t_empty, txt(180, 295, "empty list: the copy is empty too", 14, LW, bold=True)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: which copy (card 5) ----------
C = 5
t_easy, t_walk, t_first, t_which, t_seven = times(C, [
    ("Copying the next", 1, 0.3), ("Walk the list", 1, 2.5), ("But the first", 1, 6.0), ("which new node", 1, 10.5), ("Seven appears", 1, 13.5)])
Y1, Y2 = 80, 196
tf = [chain(Y1) + row_label(Y1, "list")]
tf.append(g("fade", t_easy, row_label(Y2, "copy", LIME)))
tf.append("".join(g("pop", t_walk + 0.55 * k, node(XS[k], Y2, VALS[k], "copy")) for k in range(4)))
tf.append("".join(line_arrow(XS[k], XS[k + 1], Y2, cls="fade", d=t_walk + 0.55 * k + 0.35) for k in range(3)))
tf.append(arc(XS[0], XS[2], Y1, -1, 42, d=t_first))
tf.append(g("fade", t_first, ring(XS[0], Y1)))
tf.append(g("fade", t_which, ring(XS[2], Y1) + ring(XS[0], Y2) ))
tf.append(g("fade", t_seven, ring(XS[2], Y2, CORAL) + ring(XS[0], Y2, CORAL)))
tf.append(g("pop", t_which, txt(XS[2], Y2 - 30, "?", 24, CORAL, bold=True)))
tf.append(g("pop", t_seven, txt(XS[0], Y2 - 30, "?", 24, CORAL, bold=True)))
tf.append(g("up", t_seven + 0.5, panel(8, 236, 344, 52, CORAL) + txt(180, 259, "two nodes say 7", 16, CORAL, bold=True)
              + txt(180, 278, "a value cannot name a node", 13, LW)))
figs["ThinkFirst"] = "\n".join(tf)

# ---------- The obvious way: two walkers (card 7) ----------
C = 7
t_chain, t_aim, t_a, t_b, t_c, t_d = times(C, [
    ("Copy the values", 1, 0.3), ("Now aim", 1, 3.5), ("first arrow", 1, 11.0), ("second points", 1, 14.0),
    ("third takes", 1, 16.0), ("last takes", 1, 18.5)])
Y1, Y2 = 80, 192


def up_ptr(x, y, color):
    return f'<path d="M{x:g} {y + 21:g} l-7 11 h14 z" fill="{color}"/>'


def dn_ptr(x, y, color):
    return f'<path d="M{x:g} {y - 21:g} l-7 -11 h14 z" fill="{color}"/>'


ob = [chain(Y1) + "".join(rand_arc(i, Y1, -1, color=MUT) for i in range(4)) + row_label(Y1, "list")]
ob.append(g("fade", t_chain, row_label(Y2, "copy", LIME)))
ob.append("".join(g("pop", t_chain + 0.25 * k, node(XS[k], Y2, VALS[k], "copy")) for k in range(4)))
ob.append("".join(line_arrow(XS[k], XS[k + 1], Y2, cls="fade", d=t_chain + 0.25 * k + 0.2) for k in range(3)))
starts = [t_a, t_b, t_c, t_d]
after = [t_b, t_c, t_d, t_d + 3.4]
count_vals, count_ts = ["paired steps: 0"], [t_aim]
total_steps = 0
for i, target, steps in WALK:
    t0, t_end = starts[i], after[i]
    # the source of this arrow
    ob.append(span(t0, t_end - 0.3 if i < 3 else None, ring(XS[i], Y1, LIME, 21)))
    ob.append(span(t0, t_end - 0.3 if i < 3 else None, g("fade", t0, ring(XS[i], Y2, LIME, 21))))
    if target is None:
        ob.append(span(t0 + 0.5, None, nothing(XS[i], Y2, 1)))
        continue
    hop = [t0 + 0.55 + 0.55 * k for k in range(steps)]
    path = [(XS[k], 0) for k in range(steps + 1)]
    walkers = walk(up_ptr(XS[steps], Y1, CORAL), path, hop) + walk(dn_ptr(XS[steps], Y2, CORAL), path, hop)
    land = hop[-1] + 0.45
    ob.append(span(t0 + 0.1, land + 0.7, walkers))
    ob.append(span(land, land + 0.7, ring(XS[target], Y2, CORAL, 21)))
    ob.append(rand_arc(i, Y2, 1, d=land + 0.15))
    for k in range(steps):
        total_steps += 1
        count_vals.append(f"paired steps: {total_steps}")
        count_ts.append(hop[k])
assert total_steps == 5
ob.append(swap(180, 291, count_vals, count_ts))
figs["ObviousWalk"] = "\n".join(ob)

# ---------- The cost of the walks (card 8) ----------
C = 8
t_five, t_over, t_thousand, t_million, t_again = times(C, [
    ("five paired", 1, 1.0), ("starts over", 1, 3.5), ("thousand nodes", 1, 7.0), ("nine hundred", 1, 11.0), ("same walk", 1, 15.0)])
wc = [txt(14, 22, "our list: steps for each random", 13, MUT, "start")]
for k, (i, target, steps) in enumerate(WALK):
    y = 34 + 28 * k
    wc.append(txt(52, y + 16, f"{['1st', '2nd', '3rd', '4th'][k]}", 13, LW, "end", "fade", t_five - 0.6 + 0.2 * k))
    for s in range(steps):
        wc.append(g("pop", t_five - 0.5 + 0.2 * k + 0.12 * s,
                    f'<rect x="{62 + 30 * s}" y="{y}" width="26" height="22" rx="5" fill="{CORAL}"/>'))
    wc.append(txt(62 + 30 * steps + 8, y + 16, str(steps), 14, CORAL if steps else MUT, "start", "fade", t_five + 0.2 * k, True))
wc.append(g("up", t_over, txt(230, 80, "every one begins", 13, LIME, "start", bold=True) + txt(230, 98, "at the front", 13, LIME, "start", bold=True)))
BW = 332
wc.append(txt(14, 170, "1,000 nodes, every random at the last one", 13, MUT, "start", "fade", t_thousand))
wc.append(txt(14, 194, "nodes to copy: 1,000", 13, LW, "start", "fade", t_thousand + 0.3, True))
wc.append(f'<rect class="grow" style="--d:{t_thousand + 0.5:.2f}s" x="14" y="201" width="{max(2, BW * 1000 / WORST):.1f}" height="16" rx="1" fill="{LIME}"/>')
wc.append(txt(14, 240, f"paired steps: {WORST:,}", 15, CORAL, "start", "fade", t_million, True))
wc.append(f'<rect class="grow" style="--d:{t_million + 0.2:.2f}s" x="14" y="248" width="{BW}" height="20" rx="4" fill="{CORAL}"/>')
wc.append(g("fade", t_again, caption("The same walk, again and again.", 0, y=292, color=LW)))
figs["WalkCost"] = "\n".join(wc)

# ---------- The key idea: a dictionary (card 9) ----------
C = 9
t_keep, t_key, t_now, t_look, t_one = times(C, [
    ("Keep a hash", 1, 0.3), ("The key is", 1, 4.5), ("Now any arrow", 1, 7.0), ("Look up", 1, 9.0), ("One lookup", 1, 12.0)])
Y1, Y2 = 70, 196
ki = [chain(Y1) + row_label(Y1, "list")]
ki.append(g("fade", t_keep, row_label(Y2, "copy", LIME) + txt(8, (Y1 + Y2) / 2 + 5, "map", 13, MUT, "start", bold=True)))
for k in range(4):
    t = t_keep + 0.3 + 0.35 * k
    ki.append(g("fade", t, vlink(XS[k], Y1, Y2)))
    ki.append(g("pop", t + 0.2, node(XS[k], Y2, VALS[k], "copy")))
# keyed by node: the two sevens have separate entries
ki.append(g("fade", t_key, vlink(XS[0], Y1, Y2, LIME) + vlink(XS[2], Y1, Y2, LIME) + ring(XS[0], Y1) + ring(XS[2], Y1)))
ki.append(span(t_key, t_now - 0.3, txt(180, 250, "two 7s, two separate entries", 15, LIME, bold=True)))
# translate one arrow: the first node's random
ki.append(arc(XS[0], XS[2], Y1, -1, 42, color=LIME, d=t_now))
ki.append(g("fade", t_look, ring(XS[2], Y1, CORAL, 22)))
ki.append(g("fade", t_look + 0.6, f'<path d="M{XS[2]} {Y1 + 20} L{XS[2]} {Y2 - 20}" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" fill="none"/>' + ring(XS[2], Y2, CORAL, 22)))
ki.append(arc(XS[0], XS[2], Y2, 1, 42, d=t_look + 1.5))
ki.append(g("fade", t_one, caption("look up the target, use its copy", 0, y=282)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why two passes (card 10) ----------
C = 10
t_all, t_then, t_ahead, t_none, t_never = times(C, [
    ("Make all", 1, 0.3), ("then set", 1, 3.0), ("points far", 1, 5.5), ("points at nothing", 1, 10.0), ("nothing is ever", 1, 13.0)])
wf = [g("up", 0.1, panel(8, 8, 344, 122, CORAL) + txt(20, 30, "wiring while copying", 14, CORAL, "start", bold=True)),
      g("up", 0.1, panel(8, 140, 344, 122, LIME) + txt(20, 162, "all copies first", 14, LIME, "start", bold=True))]
wf.append(node(XS[0], 96, 7, "copy") + "".join(node(XS[k], 96, "", "ghost") for k in (1, 2, 3)))
wf.append(g("fade", 1.0, arc(XS[0], XS[2], 96, -1, 28, color=CORAL, dash=True) + txt(XS[2], 101, "✗", 18, CORAL, bold=True)
              + txt(XS[2], 124, "not made yet", 12, CORAL)))
wf.append("".join(g("pop", t_all + 0.35 * k, node(XS[k], 228, VALS[k], "copy")) for k in range(4)))
wf.append(arc(XS[0], XS[2], 228, -1, 28, d=t_ahead))
wf.append(g("fade", t_ahead + 0.8, ring(XS[2], 228, LIME, 21)))
wf.append(g("fade", t_none, nothing(XS[1], 228, 1, 17, LIME)) )
wf.append(g("fade", t_never, caption("Every target is already there.", 0, y=290)))
figs["WhyFirst"] = "\n".join(wf)

# ---------- The walk, pass one (card 11) ----------
C = 11
t_w, t_7, t_3, t_7b, t_5, t_four = times(C, [
    ("Walk the list", 1, 0.3), ("first seven", 1, 2.5), ("the three", 1, 5.5), ("second seven", 1, 7.0), ("the five", 1, 10.5), ("Four entries", 1, 12.0)])
Y1, Y2 = 66, 190
po = [chain(Y1) + "".join(rand_arc(i, Y1, -1, color=MUT) for i in range(4)) + row_label(Y1, "list")]
po.append(g("fade", t_w, row_label(Y2, "copy", LIME) + txt(8, (Y1 + Y2) / 2 + 5, "map", 13, MUT, "start", bold=True)))
made = [t_7, t_3, t_7b, t_5]
for k in range(4):
    t = made[k]
    po.append(span(t, made[k + 1] - 0.3 if k < 3 else None, ring(XS[k], Y1, LIME, 22)))
    po.append(g("fade", t + 0.4, vlink(XS[k], Y1, Y2, LIME)))
    po.append(g("pop", t + 0.55, node(XS[k], Y2, VALS[k], "copy")))
po.append(txt(XS[0], Y2 + 36, "1st 7", 12, MUT, cls="fade", d=made[0] + 0.7))
po.append(txt(XS[2], Y2 + 36, "2nd 7", 12, MUT, cls="fade", d=made[2] + 0.7))
po.append(swap(180, 262, ["entries: 0", "entries: 1", "entries: 2", "entries: 3", "entries: 4"],
               [t_w] + [m + 0.55 for m in made]))
po.append(g("fade", t_four, caption("No copy arrows yet.", 0, y=290, color=MUT)))
figs["PassOne"] = "\n".join(po)

# ---------- The walk, pass two (card 12) ----------
C = 12
t_w, t_1, t_1n, t_1r, t_2, t_2n, t_2r, t_3, t_3n, t_3r, t_4, t_4n, t_4r = times(C, [
    ("Walk the list", 1, 0.2), ("The first seven", 1, 2.0), ("points next", 1, 3.0), ("and random", 1, 4.5),
    ("Three has", 1, 9.0), ("a next", 1, 9.8), ("no random", 1, 10.8),
    ("The second seven", 2, 12.5), ("points next", 2, 13.8), ("and random", 2, 15.2),
    ("Five has", 1, 18.0), ("no next", 1, 18.8), ("points back", 1, 20.5)])
Y1, Y2 = 70, 196
pt = [chain(Y1) + "".join(rand_arc(i, Y1, -1, color=MUT) for i in range(4)) + row_label(Y1, "list")]
pt.append(row_label(Y2, "copy", LIME) + "".join(vlink(XS[k], Y1, Y2) for k in range(4)) + "".join(node(XS[k], Y2, VALS[k], "copy") for k in range(4)))
starts = [t_1, t_2, t_3, t_4]
for i in range(4):
    nxt = starts[i + 1] - 0.3 if i < 3 else None
    pt.append(span(starts[i], nxt, ring(XS[i], Y1, LIME, 22) + ring(XS[i], Y2, LIME, 22)))
# the original arrow lights up, the target's copy rings, the copy arrow draws
for i, tn, tr in [(0, t_1n, t_1r), (1, t_2n, t_2r), (2, t_3n, t_3r), (3, t_4n, t_4r)]:
    end = starts[i + 1] - 0.3 if i < 3 else t_4r + 1.4
    if i < 3:
        pt.append(span(tn, tr - 0.3, line_arrow(XS[i], XS[i + 1], Y1, color=CORAL, w=4, size=9) + ring(XS[i + 1], Y2, CORAL, 21)))
        pt.append(line_arrow(XS[i], XS[i + 1], Y2, cls="fade", d=tn + 0.4))
    else:
        pt.append(span(tn, tr - 0.3, txt(XS[3], Y2 + 38, "no next", 12, CORAL, bold=True)))
    j = RAND[i]
    if j is None:
        pt.append(g("fade", tr + 0.2, nothing(XS[i], Y2, 1)))
    else:
        lit = arc(XS[i], XS[j], Y1, -1, ARC_H[i], color=CORAL, w=4, size=10) + ring(XS[j], Y2, CORAL, 21)
        pt.append(span(tr, end, lit))
        pt.append(rand_arc(i, Y2, 1, d=tr + 0.5))
pt.append(g("fade", t_4r + 1.6, caption("Same shape, all new nodes.", 0, y=294)))
figs["PassTwo"] = "\n".join(pt)


# ---------- Code cards: highlights follow the narration ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "if", "return", "while"}


def colour(line):
    merged = []
    for tok in re.split(r"(\s+)", line):
        col = LIME if tok in KW else LW
        if tok.strip() == "" and merged:
            merged[-1] = (merged[-1][0] + tok, merged[-1][1])
        elif merged and merged[-1][1] == col:
            merged[-1] = (merged[-1][0] + tok, col)
        else:
            merged.append((tok, col))
    return merged


def block(name):
    i = next(k for k, l in enumerate(SRC) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(SRC) and (SRC[j] == "" or SRC[j].startswith(" ")):
        j += 1
    return [l for l in SRC[i:j] if l.strip()]


def code_card(lines, fs, lh, y0, spots, indent=16):
    """lines: source lines. spots: [(first line, last line, time)] in time order: one highlight at a time."""
    cw = fs * 0.6
    base = min(len(l) - len(l.lstrip()) for l in lines)
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 296, ("code window too tall", y0 + h)
    out = [panel(8, y0, 344, h, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for k, (a, b, t) in enumerate(spots):
        bar = f'<rect x="13" y="{y0 + 44 + a * lh - 15}" width="334" height="{(b - a + 1) * lh - 2}" rx="4" fill="{MID}"/>'
        end = spots[k + 1][2] - 0.25 if k < len(spots) - 1 else None
        out.append(span(t, end, bar))
    for i, line in enumerate(lines):
        ind = (len(line) - len(line.lstrip()) - base) // 4
        x = 18 + indent * ind
        body = line.strip()
        assert x + cw * len(body) <= 348, ("code line too wide", body, x + cw * len(body))
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour(body))
        out.append(f'<text class="fade code" style="--d:{0.15 + 0.05 * i:.2f}s" x="{x}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


C = 13
MAP_SRC = block("copy_with_map")
assert len(MAP_SRC) == 12 and MAP_SRC[1].strip() == "new = {}", MAP_SRC
t_d, t_l1, t_l2, t_miss, t_ret = times(C, [
    ("dictionary starts", 1, 0.3), ("first loop", 1, 2.5), ("second loop", 1, 6.0), ("missing target", 1, 10.0), ("return the", 1, 12.5)])
figs["CodeMap"] = code_card(MAP_SRC, 12, 21, 6, [(1, 1, t_d), (3, 5, t_l1), (7, 10, t_l2), (8, 9, t_miss), (11, 11, t_ret)])

WEAVE = block("copy_by_weaving")
cut = next(k for k, l in enumerate(WEAVE) if l.strip().startswith("dummy"))
part1, part2 = WEAVE[:cut], WEAVE[cut:]
assert len(part1) == 10 and len(part2) == 9, (len(part1), len(part2))

C = 18
t_f, t_skip, t_s, t_if, t_after = times(C, [
    ("first loop", 1, 0.3), ("skips over", 1, 3.0), ("second visits", 1, 5.5), ("If there is", 1, 8.0), ("node after", 1, 11.0)])
figs["CodeWeave"] = code_card(part1, 13, 23, 12, [(2, 3, t_f), (4, 4, t_skip), (6, 9, t_s), (7, 7, t_if), (8, 8, t_after)])

C = 19
t_dm, t_take, t_join, t_hang, t_ret = times(C, [
    ("dummy node", 1, 0.3), ("take the copy", 1, 3.5), ("join the original", 1, 5.0), ("Hang the copy", 1, 8.0), ("Return the", 1, 10.5)])
# the lines: dummy, node = head, while, copy =, node.next =, tail.next =, tail =, node =, return
figs["CodeUnzip"] = code_card(part2, 14, 24, 16, [(0, 0, t_dm), (3, 3, t_take), (4, 4, t_join), (5, 6, t_hang), (8, 8, t_ret)])

# ---------- The dictionary's cost (card 14) ----------
C = 14
t_e, t_l, t_m, t_table, t_could = times(C, [
    ("thousand entries", 1, 1.0), ("two thousand", 1, 3.0), ("almost a million", 1, 5.0), ("But the table", 1, 8.0), ("Could the", 1, 11.0)])
mc = [txt(14, 20, "1,000 nodes, drawn to scale", 13, MUT, "start")]
mc.append(txt(14, 46, f"walking: {WORST:,} paired steps", 14, CORAL, "start", "fade", 0.3, True))
mc.append(f'<rect class="grow" style="--d:0.4s" x="14" y="54" width="332" height="18" rx="4" fill="{CORAL}"/>')
mc.append(txt(14, 98, f"dictionary: {LOOKUPS:,} look-ups", 14, LIME, "start", "fade", t_l, True))
mc.append(f'<rect class="grow" style="--d:{t_l + 0.2:.2f}s" x="14" y="106" width="{max(2, 332 * LOOKUPS / WORST):.1f}" height="18" rx="1" fill="{LIME}"/>')
mc.append(g("fade", t_e - 0.2, panel(8, 138, 344, 112) + txt(20, 158, f"the table: {ENTRIES:,} entries", 14, LW, "start", bold=True)
            + txt(340, 158, "each square is 10", 12, MUT, "end")))
for k in range(100):
    row_, col = divmod(k, 25)
    mc.append(g("pop", t_e + 0.012 * k, f'<rect x="{23 + 12.6 * col:.1f}" y="{170 + 18 * row_}" width="10" height="13" rx="2" fill="{CORAL}"/>'))
mc.append(span(t_m, t_table, f'<rect x="10" y="50" width="340" height="26" rx="6" fill="none" stroke="{LW}" stroke-width="3"/>'))
mc.append(g("fade", t_table, txt(180, 268, "one entry for every node: it grows", 14, CORAL, bold=True)))
mc.append(g("fade", t_could, caption("Could the list itself remember?", 0, y=292)))
figs["MapCost"] = "\n".join(mc)

# ---------- Weave the copies in (card 15) ----------
C = 15
t_w, t_seq, t_after, t_map = times(C, [("slip a copy", 1, 1.0), ("Seven its copy", 1, 4.0), ("copy of any", 1, 8.0), ("list itself", 1, 11.5)])
WX = [26 + 44 * k for k in range(8)]
OX = WX[0::2]
CX = WX[1::2]
Y = 130
wv = []
# the four originals start wide and slide together into every other place
wv.append(g("out", t_w - 0.35, "".join(line_arrow(XS[k], XS[k + 1], Y, 17) for k in range(3))))
for k in range(4):
    wv.append(walk(node(OX[k], Y, VALS[k], "orig", 15, 14), [(XS[k], Y), (OX[k], Y)], [t_w]))
for k in range(4):
    t = t_w + 0.7 + 0.5 * k
    wv.append(g("fade", t, g("drop", t, node(CX[k], Y, VALS[k], "copy", 15, 14))))
    wv.append(line_arrow(OX[k], CX[k], Y, 15, LIME, 2.5, 6, "fade", t + 0.35))
    if k < 3:
        wv.append(line_arrow(CX[k], OX[k + 1], Y, 15, LW, 2.5, 6, "fade", t + 0.45))
for k in range(4):
    wv.append(txt((OX[k] + CX[k]) / 2, Y + 38, ["1st 7", "3", "2nd 7", "5"][k], 12, MUT, cls="fade", d=t_seq + 0.5 * k))
    wv.append(g("fade", t_seq + 0.5 * k, f'<path d="M{OX[k] - 14} {Y + 22} v5 h{CX[k] - OX[k] + 28} v-5" fill="none" stroke="{MUT}" stroke-width="2"/>'))
wv.append(g("fade", t_after, ring(OX[2], Y, CORAL, 19) + ring(CX[2], Y, CORAL, 19)
            + f'<path d="M{OX[2]} {Y - 24} C{OX[2] + 8} {Y - 52} {CX[2] - 8} {Y - 52} {CX[2]} {Y - 27}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
            + head(CX[2], Y - 19, 0.2, 0.98, CORAL, 9) + txt(224, Y - 56, "node.next is its copy", 14, CORAL, bold=True)))
wv.append(g("up", t_map, panel(8, 200, 344, 62, LIME) + txt(180, 228, "no dictionary", 17, LIME, bold=True) + txt(180, 250, "the position is the note", 13, LW)))
figs["WeaveIn"] = "\n".join(wv)


def woven_row(y):
    out = []
    for k in range(4):
        out.append(line_arrow(OX[k], CX[k], y, 15, LIME, 2.5, 6))
        if k < 3:
            out.append(line_arrow(CX[k], OX[k + 1], y, 15, LW, 2.5, 6))
    out += [node(OX[k], y, VALS[k], "orig", 15, 14) + node(CX[k], y, VALS[k], "copy", 15, 14) for k in range(4)]
    return "".join(out)


# ---------- Follow random, then one more step (card 16) ----------
C = 16
t_orig, t_after, t_first, t_three, t_self, t_five = times(C, [
    ("leads to an original", 1, 0.8), ("sits right after", 1, 3.0), ("The first copy", 1, 9.0),
    ("Three's copy", 1, 12.5), ("second seven's", 1, 14.5), ("five's copy", 1, 18.0)])
Y = 132
wr = [woven_row(Y)]
wr.append("".join(rand_arc(i, Y, -1, color=MUT, xs=OX, r=15) for i in range(4)))
wr.append(row_label(Y - 95, "originals above", MUT) + txt(8, Y + 90, "copies below", 13, LIME, "start", bold=True))


def follow(i, t, end):
    """Follow original i's random (lit), step one right to the target's copy, then draw the copy's random."""
    j = RAND[i]
    lit = arc(OX[i], OX[j], Y, -1, ARC_H[i], 15, CORAL, 4, size=10) + ring(OX[i], Y, CORAL, 18)
    out = [span(t, end, lit)]
    step = (f'<path d="M{OX[j]} {Y + 19} Q{(OX[j] + CX[j]) / 2} {Y + 40} {CX[j] - 3} {Y + 22}" fill="none" stroke="{CORAL}" stroke-width="3"/>'
            + head(CX[j], Y + 17, 0.62, -0.78, CORAL, 9))
    out.append(span(t + 0.7, end, step))
    out.append(arc(CX[i], CX[j], Y, 1, ARC_H[i], 15, d=t + 1.4))
    return "\n".join(out)


ta_demo = t_orig
wr.append(span(ta_demo, t_first - 0.35, arc(OX[0], OX[2], Y, -1, ARC_H[0], 15, CORAL, 4, size=10) + ring(OX[2], Y, CORAL, 18)))
wr.append(span(t_after, t_first - 0.35, f'<path d="M{OX[2]} {Y + 19} Q{(OX[2] + CX[2]) / 2} {Y + 42} {CX[2] - 3} {Y + 22}" fill="none" stroke="{CORAL}" stroke-width="3"/>'
               + head(CX[2], Y + 17, 0.62, -0.78, CORAL, 9) + txt(180, 254, "one more step: its copy", 15, CORAL, bold=True)))
wr.append(follow(0, t_first, t_three - 0.35))
wr.append(g("fade", t_three, nothing(CX[1], Y, 1, 15, LIME)))
wr.append(follow(2, t_self, t_five - 0.35))
wr.append(follow(3, t_five, t_five + 3.2))
wr.append(g("fade", t_five + 3.2, caption("copy.random = random.next", 0, y=262)))
figs["WeaveRandom"] = "\n".join(wr)

# ---------- Unzip (card 17) ----------
C = 17
t_pull, t_orig, t_copy, t_back, t_ret = times(C, [
    ("pull the two", 1, 0.5), ("Point each original", 1, 3.0), ("Point each copy", 1, 6.0), ("old list is", 1, 9.0), ("Return the", 1, 15.0)])
YM, Y1, Y2 = 140, 78, 206
uz = []
# the woven arrows, gone before the lists move apart
before = "".join(line_arrow(OX[k], CX[k], YM, 15, LIME, 2.5, 6) for k in range(4))
before += "".join(line_arrow(CX[k], OX[k + 1], YM, 15, LW, 2.5, 6) for k in range(3))
before += "".join(rand_arc(i, YM, -1, color=MUT, xs=OX, r=15) for i in range(4))
before += "".join(rand_arc(i, YM, 1, xs=CX, r=15) for i in range(4))
uz.append(g("out", t_pull, before))
move_t = t_pull + 0.45
for k in range(4):
    uz.append(walk(node(XS[k], Y1, VALS[k], "orig", 17, 15), [(OX[k], YM), (XS[k], Y1)], [move_t]))
    uz.append(walk(node(XS[k], Y2, VALS[k], "copy", 17, 15), [(CX[k], YM), (XS[k], Y2)], [move_t]))
uz.append(g("fade", move_t + 0.4, row_label(Y1, "list") + row_label(Y2, "copy", LIME)))
uz.append("".join(line_arrow(XS[k], XS[k + 1], Y1, cls="fade", d=t_orig + 0.45 * k) for k in range(3)))
uz.append("".join(line_arrow(XS[k], XS[k + 1], Y2, cls="fade", d=t_copy + 0.45 * k) for k in range(3)))
uz.append("".join(rand_arc(i, Y1, -1, d=t_back + 0.2 * i, color=MUT) for i in range(4)))
uz.append("".join(rand_arc(i, Y2, 1, d=t_back + 1.6 + 0.2 * i) for i in range(4)))
uz.append(g("pop", t_ret, ring(XS[0], Y2, LIME, 23) + txt(180, 296, "return the first copy", 15, LIME, bold=True)))
figs["Unzip"] = "\n".join(uz)

# ---------- The three ways (card 20) ----------
C = 20
t_walk, t_dict, t_weave, t_extra = times(C, [("Walking can", 1, 2.0), ("The dictionary", 1, 6.0), ("Weaving takes", 1, 10.0), ("Only the new", 1, 14.0)])
ct = [txt(14, 18, "1,000 nodes, step bars drawn to scale", 13, MUT, "start")]
rows = [("walk both lists", t_walk, WORST, f"{WORST:,} paired steps", CORAL, "no table", LIME),
        ("dictionary", t_dict, 2 * 1000, "2 passes: 2,000 visits", LIME, f"table: {ENTRIES:,} entries", CORAL),
        ("weave", t_weave, 3 * 1000, "3 passes: 3,000 visits", LIME, "no table", LIME)]
for k, (name, t, steps, label, col, mem, mc_) in enumerate(rows):
    y = 30 + 82 * k
    w = max(2, 332 * steps / WORST)
    ct.append(g("up", t - 0.4, panel(8, y, 344, 74) + txt(20, y + 24, name, 15, LW, "start", bold=True) + txt(340, y + 24, mem, 13, mc_, "end", bold=True)))
    ct.append(f'<rect class="grow" style="--d:{t:.2f}s" x="14" y="{y + 36}" width="{w:.1f}" height="14" rx="{1 if w < 10 else 4}" fill="{col}"/>')
    ct.append(txt(20, y + 66, label, 13, col, "start", "fade", t + 0.3, True))
ct.append(g("fade", t_extra, caption("Beyond the copy: a few variables.", 0, y=292)))
figs["Cost"] = "\n".join(ct)

# ---------- Watch out (card 21) ----------
C = 21
t_crash, t_test, t_stop, t_un = times(C, [("crashes", 1, 1.0), ("test the random", 1, 2.5), ("do not stop", 1, 6.0), ("unzip it fully", 1, 10.0)])
wo = [g("up", 0.1, panel(8, 8, 344, 110, CORAL) + txt(20, 30, "random points at nothing", 14, CORAL, "start", bold=True))]
wo.append(node(46, 92, 3, "orig", 15, 14) + nothing(46, 92, -1, 15, LIME))
wo.append(g("fade", t_crash, txt(206, 66, "node.random.next", 13, CORAL, bold=True, code=True) + txt(206, 84, "crashes ✗", 13, CORAL, bold=True)))
wo.append(g("pop", t_test, txt(206, 106, "if node.random:  ✓", 13, LIME, bold=True, code=True)))
wo.append(g("up", 0.1, panel(8, 128, 344, 160, LIME) + txt(20, 150, "the original must come back", 14, LIME, "start", bold=True)))
for k in range(4):
    wo.append(walk(node(XS[k], 246, VALS[k], "orig", 15, 14), [(OX[k], 184), (XS[k], 246)], [t_un]))
    wo.append(g("out", t_un - 0.05, node(CX[k], 184, VALS[k], "copy", 15, 14)))
woven_links = "".join(line_arrow(OX[k], CX[k], 184, 15, LIME, 2.5, 6) for k in range(4)) + "".join(line_arrow(CX[k], OX[k + 1], 184, 15, LW, 2.5, 6) for k in range(3))
wo.append(g("out", t_un - 0.3, woven_links))
wo.append(span(t_stop, t_un - 0.3, txt(180, 222, "stop here and the list stays woven ✗", 14, CORAL, bold=True)))
wo.append("".join(line_arrow(XS[k], XS[k + 1], 246, 15, LW, 2.5, 7, "fade", t_un + 0.8) for k in range(3)))
wo.append(g("fade", t_un + 1.2, txt(180, 278, "unzipped: just as it started ✓", 14, LIME, bold=True)))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = re.sub(r"\n\s*\n", "\n", body)
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^<>]*class="', body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
