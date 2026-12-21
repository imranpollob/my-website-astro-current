"""Generate the lc-merge-two-sorted-lists short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-merge-two-sorted-lists/figures.py src/components/shorts/figures/lc-merge-two-sorted-lists
Walk timings come from the narration's word timings (public/shorts/lc-merge-two-sorted-lists/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_merge  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NR = 15
C1, C2 = LW, LIME    # list one nodes are light, list two nodes are lime

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-merge-two-sorted-lists", "audio", "manifest.json")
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
                if os.environ.get("DEBUG_AT"):
                    i = [k for k, t in enumerate(toks) if norm(t) == norm(word)][n - 1]
                    print(f"{title[:22]:22} {word!r}#{n} -> {hits[n - 1]:.1f}  ...{' '.join(toks[max(0, i - 2):i + 3])}", file=sys.stderr)
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
    if MAN:
        print("WARNING: default used for", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers, lc-reverse-linked-list and lc-linked-list-cycle templates) ----------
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
XS = [90, 140, 190, 240, 290]   # five slots for nodes (and the None after the last one)
NONE_X = 338


def node(x, y, label, fill=P, ink=LW, cls="", d=None, r=NR, fs=15, stroke=MID):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    t = f'<text x="{x:g}" y="{y + fs * 0.34:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>' if label != "" else ""
    return f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>{t}</g>'


def harrow(x0, x1, y, color=MUT, w=2.5):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * 7
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 5:g} L{bx:g} {y + 5:g} z" fill="{color}"/>')


def arrow_between(xa, xb, y, color=MUT, r=NR, m=3):
    """Arrow from the node at xa to the node at xb, edge to edge."""
    return harrow(xa + r + m, xb - r - m, y, color)


def none_txt(x, y, cls="", d=None, color=MUT, fs=12):
    c = (cls + " code") if cls else "code"
    st = f' style="--d:{d:.2f}s"' if d is not None else ""
    return f'<text class="{c}"{st} x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{color}">None</text>'


def dn_ptr(x, label, color=LIME, y=120, r=NR):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-7 11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def chain(xs, y, vals, fills, color=MUT, none=True, cls="", d=0.0, r=NR, m=3, label=None, label_x=8):
    """Nodes at xs[0..n-1] with forward arrows. fills is one colour per node. None sits at xs[n] when none=True."""
    n = len(vals)
    out = [arrow_between(xs[k], xs[k + 1], y, color, r, m) for k in range(n - 1)]
    if none:
        out.append(harrow(xs[n - 1] + r + m, xs[n] - 16, y, color))
        out.append(none_txt(xs[n], y))
    out += [node(xs[k], y, v, fills[k], G, r=r) for k, v in enumerate(vals)]
    if label:
        out.append(txt(label_x, y + 5, label, 13, MUT, anchor="start"))
    body = "\n".join(out)
    return cls_g(body, cls, d) if cls else body


def mnode(xs, y, v, c, cls="", d=None):
    return node(xs[0], y, v, c, G, cls=cls, d=d)


figs = {}
L1, L2 = [2, 6], [1, 5, 6]          # the walk example
picks, rest = trace_merge(L1, L2)
assert picks == [(2, 1, 1, "two"), (2, 5, 2, "one"), (6, 5, 5, "two"), (6, 6, 6, "one")] and rest == ("two", [6])
ANS = [1, 2, 5, 6, 6]
ANS_C = [C2, C1, C2, C1, C2]       # which list each answer node came from

# ---------- Cover: one example, input and answer ----------
CX = [40, 90, 140, 190, 240, 290, 336]
cl1, cl2 = [3, 5, 8], [1, 4, 9]
cans = [1, 3, 4, 5, 8, 9]
cfill = [C2, C1, C2, C1, C1, C2]
figs["Cover"] = "\n".join([
    txt(8, 28, "input", 13, MUT, anchor="start", cls="fade", d=0.2),
    cls_g(chain(CX, 54, cl1, [C1] * 3, label=None), "up", 0.1),
    cls_g(chain(CX, 108, cl2, [C2] * 3, label=None), "up", 0.2),
    f'<g class="fade" style="--d:.9s"><path d="M180 140 V166" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/><path d="M180 176 l-8 -12 h16 z" fill="{LIME}"/></g>',
    txt(8, 204, "answer", 13, MUT, anchor="start", cls="fade", d=1.2),
    cls_g(chain(CX, 238, cans, cfill, color=LIME), "up", 1.3),
])

# ---------- The problem: an example joined by hand ----------
T = "Join two ordered chains into one."
t_small = at(T, "smallest", 1, 4.6)
t_join = at(T, "Join", 2, 6.1)
t_single = at(T, "single", 1, 6.8)
t_no = at(T, "no", 1, 10.4)
t_only = at(T, "only", 1, 11.7)
PY1, PY2, PY3 = 44, 98, 200
pt = [t_single + 0.2 + 0.45 * k for k in range(5)]
figs["TheProblem"] = "\n".join([
    txt(8, 22, "list one and list two", 13, MUT, anchor="start", cls="fade", d=0.3),
    cls_g(chain(XS, PY1, L1, [C1] * 2, label="list1"), "up", 0.4),
    cls_g(chain(XS, PY2, L2, [C2] * 3, label="list2"), "up", 0.6),
    txt(8, 148, "one chain, smallest first", 13, MUT, anchor="start", cls="fade", d=t_join),
    *[cls_g(mnode([XS[k]], PY3 - 24, v, ANS_C[k]), "pop", pt[k]) for k, v in enumerate(ANS)],
    *[cls_g(arrow_between(XS[k], XS[k + 1], PY3 - 24, LIME), "fade", pt[k + 1] - 0.15) for k in range(4)],
    cls_g(harrow(XS[4] + NR + 3, NONE_X - 16, PY3 - 24, LIME) + none_txt(NONE_X, PY3 - 24), "fade", pt[4] + 0.3),
    caption("Same nodes. New arrows.", t_only, y=262),
])

# ---------- The rules ----------
RT = "At most fifty nodes each, and maybe none."
rd = [at(RT, "Either", 1, 3.2) - 0.2, at(RT, "If", 1, 4.9) - 0.2, at(RT, "Repeated", 1, 7.5) - 0.2]
ra = [rd[0] + 1.3, rd[1] + 1.3, rd[2] + 1.3]
rrows = [(12, "both empty", "[] and []", "[]"), (98, "one empty", "[] and [3, 8]", "[3, 8]"), (184, "repeats", "[4] and [4]", "[4, 4]")]
rules = []
for k, (ry, label, a, b) in enumerate(rrows):
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="78" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, ry + 24, label, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(f'<text class="fade code" style="--d:{d + 0.2:.2f}s" x="20" y="{ry + 56}" font-size="17" font-weight="600" fill="{LW}">{esc(a)}</text>')
    rules.append(f'<path class="fade" style="--d:{ra[k] - 0.2:.2f}s" d="M178 {ry + 50} h26 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    rules.append(f'<text class="pop code" style="--d:{ra[k]:.2f}s" x="222" y="{ry + 56}" font-size="17" font-weight="600" fill="{LIME}">{esc(b)}</text>')
rules.append(caption("Both lists are already in order.", at(RT, "order", 1, 10.9), y=284, color=MUT))
figs["TheRules"] = "\n".join(rules)

# ---------- Think first: where can the smallest node be? ----------
S = "Where could the smallest node be?"
s_one = at(S, "one", 1, 5.7)
s_two = at(S, "two", 1, 6.8)
s_all = at(S, "all", 1, 9.1)
TA = [3, 6, 8]
TB = [4, 5, 9]
TY1, TY2 = 60, 134
figs["FrontNodes"] = "\n".join([
    cls_g(chain(XS, TY1, TA, [C1] * 3, label="list1"), "fade", 0.2),
    cls_g(chain(XS, TY2, TB, [C2] * 3, label="list2"), "fade", 0.3),
    cls_g(ring(XS[0], TY1, LW, 22), "pop", s_one),
    cls_g(bold(XS[0] + 100, TY1 - 26, "smallest of list one?", 13, LW), "fade", s_one + 0.1),
    cls_g(ring(XS[0], TY2, LIME, 22), "pop", s_two),
    cls_g(bold(XS[0] + 100, TY2 + 38, "smallest of list two?", 13, LIME), "fade", s_two + 0.1),
    panel(y=208, h=64, d=0.3, x=8, w=344),
    swap_text(180, 246, ["both lists are in order", "smallest of all: ?"], [0.4, s_all], fs=18, fills=[LW, LIME]),
])

# ---------- The obvious way: pile every node up and sort it ----------
O = "Pile every node up and sort the pile."
o_walk = at(O, "drop", 1, 3.8)
o_array = at(O, "drop", 1, 3.8) + 0.2
o_sort = at(O, "Sort", 2, 5.9)
o_link = at(O, "link", 1, 7.8)
o_then = at(O, "becomes", 1, 12.5) - 1.5
OY1, OY2 = 76, 168
PILE = [2, 6, 1, 5, 6]
PILE_C = [C1, C1, C2, C2, C2]
p1 = [o_walk + 0.4 * k for k in range(5)]
srt = o_sort + 0.9
pile = []
for k, v in enumerate(PILE):
    cell = (f'<rect x="{XS[k] - 21}" y="{OY1 - 18}" width="42" height="36" rx="7" fill="{PILE_C[k]}"/>'
            f'<text x="{XS[k]}" y="{OY1 + 6}" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">{v}</text>')
    pile.append(f'<g class="gone" style="--d:{srt + 0.2:.2f}s">{cls_g(cell, "pop", p1[k])}</g>')
pk = [o_sort + 1.1 + 0.4 * k for k in range(5)]
pile += [cls_g(node(XS[k], OY2, v, ANS_C[k], G), "pop", pk[k]) for k, v in enumerate(ANS)]
pile += [cls_g(arrow_between(XS[k], XS[k + 1], OY2, LIME), "fade", o_link + 0.1 + 0.2 * k) for k in range(4)]
pile += [cls_g(harrow(XS[4] + NR + 3, NONE_X - 16, OY2, LIME) + none_txt(NONE_X, OY2), "fade", o_link + 1.0)]
figs["PileSort"] = "\n".join([
    f'<circle cx="24" cy="20" r="6" fill="{C1}"/>', txt(36, 25, "list1", 13, MUT, anchor="start"),
    f'<circle cx="96" cy="20" r="6" fill="{C2}"/>', txt(108, 25, "list2", 13, MUT, anchor="start"),
    txt(8, OY1 - 30, "array", 13, MUT, anchor="start", cls="fade", d=o_array - 0.4),
    *[f'<rect class="fade" style="--d:{o_array - 0.4:.2f}s" x="{XS[k] - 21}" y="{OY1 - 18}" width="42" height="36" rx="7" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>' for k in range(5)],
    *pile,
    txt(8, OY2 - 30, "sorted", 13, MUT, anchor="start", cls="fade", d=o_sort + 0.8),
    panel(y=214, h=44, d=0.3),
    swap_text(180, 242, ["every node, from both lists", "sort the array by value", "link the nodes in that order ✓"],
              [0.4, o_sort, o_link], fs=15, final_fill=LIME),
    caption("Nodes keep their value. Only the order changes.", o_then + 1.5, y=284, color=MUT),
])

# ---------- The cost of sorting ----------
SC = "It works, but it forgets the order."
c_knew = at(SC, "knew", 1, 3.7)
c_sort = at(SC, "Sorting", 1, 5.2)
c_gen = at(SC, "general", 1, 8.8)
c_hund = at(SC, "hundred", 1, 14.2)
figs["SortCost"] = "\n".join([
    txt(8, 24, "two lists, already in order", 13, MUT, anchor="start", cls="fade", d=0.2),
    cls_g(chain(XS, 56, L1, [C1] * 2, label="list1"), "fade", 0.3),
    cls_g(chain(XS, 100, L2, [C2] * 3, label="list2"), "fade", 0.4),
    bold(352, 61, "✓ in order", 13, LIME, anchor="end", cls="pop", d=c_knew),
    bold(352, 105, "✓ in order", 13, LIME, anchor="end", cls="pop", d=c_knew + 0.4),
    f'<g class="fade" style="--d:{c_sort - 0.2:.2f}s"><path d="M180 128 V146" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/><path d="M180 156 l-8 -12 h16 z" fill="{CORAL}"/></g>',
    f'<g class="up" style="--d:{c_sort:.2f}s"><rect x="40" y="162" width="280" height="50" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
    + txt(180, 183, "a sort forgets that", 14, LW, extra=' font-weight="600"') + txt(180, 202, "and finds the order again", 14, LW, extra=' font-weight="600"') + '</g>',
    bold(180, 242, "about n log n steps", 17, CORAL, cls="fade", d=c_gen),
    bold(180, 266, "100 nodes: about 660 comparisons", 14, CORAL, cls="fade", d=c_hund),
])

# ---------- The key idea: compare the two fronts, take the smaller ----------
KI = "Compare the two fronts. Take the smaller."
k_pat = at(KI, "This", 1, 3.1)
k_two = at(KI, "two", 3, 9.3)
k_heap = at(KI, "heap", 1, 11.6)
k_take = at(KI, "Take", 2, 12.9)
KY1, KY2 = 90, 150
figs["KeyIdea"] = "\n".join([
    f'<g class="pop" style="--d:{k_pat:.2f}s"><rect x="40" y="10" width="280" height="34" rx="17" fill="{LIME}"/>'
    f'<text x="180" y="32" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 15</text></g>',
    chain(XS, KY1, L1, [C1] * 2, label="list1"),
    chain(XS, KY2, L2, [C2] * 3, label="list2"),
    cls_g(ring(XS[0], KY1, LW, 22) + ring(XS[0], KY2, LIME, 22), "pop", k_two),
    cls_g(f'<rect x="262" y="{KY1 - 18}" width="90" height="{KY2 - KY1 + 36}" rx="12" fill="{P}"/>'
          + txt(307, KY1 + 4, "2 vs 1", 18, LW, extra=' font-weight="600"') + txt(307, KY2 - 6, "1 is smaller", 13, LIME, extra=' font-weight="600"'), "fade", k_two + 0.3),
    panel(y=204, h=64, d=0.3, x=8, w=344),
    swap_text(180, 233, ["two lists, so two fronts", "no heap needed", "take the smaller front ✓"], [0.4, k_heap, k_take], fs=16, final_fill=LIME),
    txt(180, 256, "move that list forward", 13, MUT, cls="fade", d=k_take + 0.4),
])

# ---------- Why it works: nothing behind a front is smaller ----------
WH = "Nothing behind a front can be smaller."
w_each = at(WH, "every", 1, 4.7)
w_front = at(WH, "every", 1, 4.7)
w_smaller = at(WH, "smaller", 2, 8.2)
w_other = at(WH, "because", 1, 12.2)
w_goes = at(WH, "So", 2, 15.0)
WY1, WY2 = 58, 128
figs["WhyItWorks"] = "\n".join([
    chain(XS, WY1, L1, [C1] * 2, label="list1"),
    chain(XS, WY2, L2, [C2] * 3, label="list2"),
    cls_g(f'<rect x="{XS[1] - 22}" y="{WY1 - 24}" width="44" height="48" rx="22" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>'
          + bold(XS[2] + 24, WY1 + 5, "all at least 2", 13, LW, anchor="start"), "fade", w_front),
    cls_g(f'<rect x="{XS[1] - 22}" y="{WY2 - 24}" width="{XS[2] - XS[1] + 44}" height="48" rx="24" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
          + bold(XS[3] + 28, WY2 + 5, "all at least 1", 13, LIME, anchor="start"), "fade", w_front + 1.0),
    cls_g(ring(XS[0], WY2, LIME, 22), "pop", w_goes),
    panel(y=176, h=96, d=0.3, x=8, w=344),
    swap_text(180, 208, ["behind a front: same or bigger", "1 is at most 2", "so 1 is at most everything left"], [0.4, w_smaller, w_other], fs=16, final_fill=LW),
    swap_text(180, 244, [" ", "1 is next ✓"], [0.4, w_goes + 0.2], fs=18, final_fill=LIME, fills=[LW, LIME]),
])

# ---------- A placeholder first: dummy and tail ----------
DM = "Start with a placeholder node."
d_first = at(DM, "first", 1, 2.5)
d_dummy = at(DM, "dummy", 1, 6.0)
d_tail = at(DM, "tail", 1, 8.9)
d_links = at(DM, "links", 1, 10.9)
d_end = at(DM, "end", 1, 12.7)
DY = 100
DX = [44, 112, 168, 224]
dm = []
dm.append(cls_g(f'<rect x="{DX[0] - 28}" y="{DY - 18}" width="56" height="36" rx="8" fill="{P}" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>'
                + txt(DX[0], DY + 5, "dummy", 13, LW, extra=' font-weight="600"'), "pop", d_dummy))
dm.append(cls_g(dn_ptr(DX[0], "tail", LIME, y=DY, r=18), "pop", d_tail))
dm.append(cls_g(harrow(DX[0] + 32, DX[1] - NR - 3, DY, LIME), "fade", d_links))
dm.append(cls_g(node(DX[1], DY, 1, C2, G), "pop", d_links))
dm.append(cls_g(arrow_between(DX[1], DX[2], DY, LIME) + node(DX[2], DY, 2, C1, G), "pop", d_links + 0.7))
dm.append(cls_g(arrow_between(DX[2], DX[3], DY, LIME) + node(DX[3], DY, 5, C2, G), "pop", d_links + 1.4))
dm.append(cls_g(f'<path d="M{DX[0] + 6} {DY - 30} V{DY - 52} H{DX[1]} V{DY - 24}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
                + f'<path d="M{DX[1]} {DY - 22} l-6 -9 h12 z" fill="{LIME}"/>'
                + bold(DX[1] + 64, DY - 58, "dummy.next", 14, LIME, anchor="start"), "fade", d_end))
figs["Dummy"] = "\n".join([
    *dm,
    panel(y=196, h=76, d=0.3, x=8, w=344),
    swap_text(180, 226, ["the first pick needs a node before it", "so start from a placeholder"], [0.4, d_dummy], fs=15, fills=[LW, LW]),
    swap_text(180, 256, [" ", "the answer is dummy.next ✓"], [0.4, d_end], fs=16, fills=[LW, LIME]),
])

# ---------- The walk ----------
WT = "Four picks, then link what is left."
CMP = [at(WT, "Compare", 1, 4.4), at(WT, "Two", 3, 8.9), at(WT, "Six", 1, 10.9), at(WT, "Six", 2, 13.1)]
ACT = [at(WT, "smaller", 1, 6.4), at(WT, "wins", 1, 10.2), at(WT, "wins", 2, 12.4), at(WT, "goes", 1, 15.1)]
w_empty = at(WT, "empty", 1, 16.8)
w_last = at(WT, "last", 1, 17.9)
w_done = at(WT, "Done", 1, 19.7)
YA, YB, YM = 52, 106, 192
MX = [XS[k] for k in range(5)]
wk = []
# the two input lists
wk.append(txt(8, YA + 5, "list1", 13, MUT, anchor="start"))
wk.append(txt(8, YB + 5, "list2", 13, MUT, anchor="start"))
src1 = [(XS[0], 2, 0), (XS[1], 6, 1)]
src2 = [(XS[0], 1, 0), (XS[1], 5, 1), (XS[2], 6, 2)]
takes = [("two", 0), ("one", 0), ("two", 1), ("one", 1)]   # which list, which index
gone_t = {}
for pi, (lst, idx) in enumerate(takes):
    gone_t[(lst, idx)] = ACT[pi]
gone_t[("two", 2)] = w_last
# draw nodes and arrows of the inputs, each node dims when it is taken
for lst, vals, y, col in (("one", L1, YA, C1), ("two", L2, YB, C2)):
    for i, v in enumerate(vals):
        t = gone_t[(lst, i)]
        wk.append(f'<g class="gone" style="--d:{t + 0.2:.2f}s">{node(XS[i], y, v, col, G)}</g>')
        if i + 1 < len(vals):
            wk.append(f'<g class="gone" style="--d:{t + 0.2:.2f}s">{arrow_between(XS[i], XS[i + 1], y)}</g>')
    wk.append(none_txt(XS[len(vals)], y))
    wk.append(harrow(XS[len(vals) - 1] + NR + 3, XS[len(vals)] - 16, y, MUT))
# fronts: a ring for each list
r1_path = [(XS[0], YA), (XS[1], YA), (XS[2], YA)]
r1_times = [ACT[1] + 0.3, ACT[3] + 0.3]
wk.append(cls_g(walk(ring(XS[2], YA, LW, 21), r1_path, r1_times), "fade", 0.3))
r2_path = [(XS[0], YB), (XS[1], YB), (XS[2], YB)]
r2_times = [ACT[0] + 0.3, ACT[2] + 0.3]
wk.append(cls_g(walk(ring(XS[2], YB, LIME, 21), r2_path, r2_times), "fade", 0.3))
# the merged row: dummy, five picked nodes and the arrows between them
DUMX = 30
wk.append(f'<rect x="{DUMX - 25}" y="{YM - 16}" width="50" height="32" rx="8" fill="{P}" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>')
wk.append(txt(DUMX, YM + 4, "dummy", 12, LW, extra=' font-weight="600"'))
pick_t = [ACT[0], ACT[1], ACT[2], ACT[3], w_last]
for k in range(5):
    t = pick_t[k] + 0.25
    if k == 0:
        arr = harrow(DUMX + 29, XS[0] - NR - 3, YM, LIME)
    else:
        arr = arrow_between(XS[k - 1], XS[k], YM, LIME)
    wk.append(cls_g(arr, "fade", t - 0.1))
    wk.append(cls_g(node(XS[k], YM, ANS[k], ANS_C[k], G), "pop", t))
wk.append(cls_g(harrow(XS[4] + NR + 3, NONE_X - 16, YM, LIME) + none_txt(NONE_X, YM), "fade", w_done - 0.5))
# the tail pointer moves along the merged row
tail_path = [(DUMX, YM)] + [(XS[k], YM) for k in range(5)]
tail_t = [ACT[0] + 0.5, ACT[1] + 0.5, ACT[2] + 0.5, ACT[3] + 0.5, w_last + 0.5]
wk.append(walk(dn_ptr(XS[4], "tail", LIME, y=YM), tail_path, tail_t))
# the comparison readout
RX = 308
wk.append(f'<rect x="{RX - 46}" y="{YA - 22}" width="92" height="{YB - YA + 44}" rx="12" fill="{P}"/>')
rd1 = ["2 vs 1", "2 vs 5", "6 vs 5", "6 vs 6"]
rd2 = ["1 wins", "2 wins", "5 wins", "tie: 6"]
wk.append(txt(RX, YA - 2, "compare", 12, MUT, cls="fade", d=0.4))
wk.append(swap_text(RX, YA + 22, rd1 + [" "], [CMP[0], CMP[1], CMP[2], CMP[3], w_empty], fs=17, fill=LW))
wk.append(swap_text(RX, YA + 46, [" "] + rd2 + ["list1 empty"], [0.4, ACT[0], ACT[1], ACT[2], ACT[3], w_empty], fs=13, fills=[LW, LIME, LIME, LIME, LIME, CORAL]))
wk.append(bold(RX, YB + 12, "link the rest", 13, LIME, cls="fade", d=w_last))
wk.append(panel(y=244, h=40, d=0.3))
wk.append(swap_text(180, 270, ["tail starts on the dummy", "1 is smaller: link it", "2 beats 5: link it", "5 beats 6: link it", "a tie: list one goes first", "list one is empty", "link the last 6 ✓"],
                    [0.4, ACT[0] + 0.1, ACT[1] + 0.1, ACT[2] + 0.1, ACT[3] + 0.1, w_empty, w_last], fs=15, final_fill=LIME))
figs["Walk"] = "\n".join(s for s in wk if s)

# ---------- The leftover: one list runs out ----------
LO = "Link the leftover, and never drop it."
l_when = at(LO, "When", 1, 3.1)
l_rest = at(LO, "rest", 1, 4.4)
l_link = at(LO, "link", 2, 6.8)
l_empty = at(LO, "empty", 1, 9.1)
l_both = at(LO, "both", 1, 13.5)
l_forget = at(LO, "Forget", 1, 15.5)
l_lost = at(LO, "lost", 1, 17.7)
AY = 52
lo = [
    f'<g class="up" style="--d:{l_when - 0.4:.2f}s"><rect x="8" y="6" width="344" height="94" rx="12" fill="{P}"/></g>',
    txt(20, 26, "one list ran out", 12, MUT, anchor="start", cls="fade", d=l_when),
    # merged so far: 1, 2, 5, then the leftover of list two: 7, 9
    cls_g(chain(XS, AY + 6, [1, 2, 5], [C2, C1, C2], none=False), "fade", l_when),
    cls_g(f'<rect x="{XS[3] - 24}" y="{AY + 6 - 24}" width="{XS[4] - XS[3] + 48}" height="48" rx="24" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
          + node(XS[3], AY + 6, 7, C2, G) + arrow_between(XS[3], XS[4], AY + 6, MUT) + node(XS[4], AY + 6, 9, C2, G), "fade", l_rest),
    cls_g(bold((XS[3] + XS[4]) / 2, AY + 48, "the leftover", 13, LIME), "fade", l_rest + 0.2),
    cls_g(arrow_between(XS[2], XS[3], AY + 6, LIME) + bold(XS[2] + 25, AY - 26, "one link", 13, LIME), "pop", l_link),
]
for ry, label, a, b, t in [(108, "list one is empty", "[] and [3, 8]", "[3, 8]", l_empty), (160, "both are empty", "[] and []", "None", l_both)]:
    lo.append(f'<g class="up" style="--d:{t - 0.4:.2f}s"><rect x="8" y="{ry}" width="344" height="46" rx="12" fill="{P}"/></g>')
    lo.append(txt(20, ry + 19, label, 12, MUT, anchor="start", cls="fade", d=t - 0.2))
    lo.append(f'<text class="fade code" style="--d:{t - 0.1:.2f}s" x="20" y="{ry + 38}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>')
    lo.append(f'<path class="fade" style="--d:{t + 0.6:.2f}s" d="M178 {ry + 32} h24 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    lo.append(f'<text class="pop code" style="--d:{t + 0.8:.2f}s" x="222" y="{ry + 38}" font-size="16" font-weight="600" fill="{LIME}">{esc(b)}</text>')
lo.append(f'<g class="up" style="--d:{l_forget:.2f}s"><rect x="8" y="210" width="344" height="32" rx="10" fill="{CORAL}"/>'
          f'<text x="180" y="231" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">no last link: the leftover is lost</text></g>')
lo.append(f'<g class="pop" style="--d:{l_lost + 0.2:.2f}s"><rect x="8" y="248" width="344" height="36" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="271" text-anchor="middle" font-size="14" font-weight="600" fill="{G}" class="code">tail.next = list1 or list2</text></g>')
figs["Leftover"] = "\n".join(lo)


# ---------- The code: must match solution.py merge_two_lists exactly ----------
CD = "Compare, link, move, then link the rest."
c_make = at(CD, "Make", 1, 3.1)
c_while = at(CD, "While", 1, 5.2)
c_link = at(CD, "Link", 3, 8.2)
c_tail = at(CD, "Move", 3, 11.6)
c_left = at(CD, "Then", 2, 14.1)
MERGE = [
    (0, [("def ", K), ("merge_two_lists(list1, list2):", W)]),
    (1, [("dummy = tail = Node(0)", W)]),
    (1, [("while ", K), ("list1 ", W), ("and ", K), ("list2:", W)]),
    (2, [("if ", K), ("list1.val <= list2.val:", W)]),
    (3, [("tail.next = list1", LIME)]),
    (3, [("list1 = list1.next", LIME)]),
    (2, [("else", K), (":", W)]),
    (3, [("tail.next = list2", LIME)]),
    (3, [("list2 = list2.next", LIME)]),
    (2, [("tail = tail.next", LIME)]),
    (1, [("tail.next = list1 ", W), ("or ", K), ("list2", W)]),
    (1, [("return ", K), ("dummy.next", W)]),
]
CY0, LH = 6, 21


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 15
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


bars = [bar(1, 1, c_make, c_while - 0.05), bar(2, 3, c_while, c_link - 0.05), bar(4, 8, c_link, c_tail - 0.05),
        bar(9, 9, c_tail, c_left - 0.05), bar(10, 11, c_left)]
figs["Code"] = code_window(MERGE, y0=CY0, lh=LH, under=bars, h=len(MERGE) * LH + 40, d0=0.2)


# ---------- The cost: merging against sorting, at one hundred nodes ----------
CS = "Merging beats sorting, side by side."
s_merge = at(CS, "Merging", 2, 3.2)
s_ninety = at(CS, "ninety", 1, 8.8)
s_sorting = at(CS, "Sorting", 2, 10.7)
s_array = at(CS, "array", 1, 15.1)
s_three = at(CS, "three", 1, 16.3)
SORT_CMP = round(100 * math.log2(100))
assert SORT_CMP == 664
BARW = 328
mw = max(4, BARW * 99 / SORT_CMP)
figs["Cost"] = "\n".join([
    bold(180, 24, "100 nodes in all", 14, LW, cls="fade", d=0.3),
    txt(16, 56, "comparisons: merge", 13, MUT, anchor="start", cls="fade", d=s_merge),
    f'<rect class="grow" style="--d:{s_merge + 0.2:.2f}s" x="16" y="64" width="{mw:.1f}" height="22" rx="5" fill="{LIME}"/>',
    bold(16 + mw + 10, 81, "at most 99", 14, LIME, anchor="start", cls="fade", d=s_ninety),
    txt(16, 116, "comparisons: sort the pile", 13, MUT, anchor="start", cls="fade", d=s_sorting - 0.5),
    f'<rect class="grow" style="--d:{s_sorting - 0.3:.2f}s" x="16" y="124" width="{BARW}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 164, "about 660", 14, CORAL, anchor="end", cls="fade", d=s_sorting + 0.7),
    txt(16, 200, "extra memory", 13, MUT, anchor="start", cls="fade", d=s_array - 0.6),
    f'<rect class="grow" style="--d:{s_array - 0.4:.2f}s" x="16" y="208" width="{BARW}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 248, "an array of 100 nodes", 14, CORAL, anchor="end", cls="fade", d=s_array + 0.4),
    f'<rect class="grow" style="--d:{s_three:.2f}s" x="16" y="258" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    bold(28, 275, "3 pointers, any length", 14, LIME, anchor="start", cls="fade", d=s_three + 0.3),
    txt(344, 292, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=s_three + 1.0),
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


assert shown(MERGE) == block("merge_two_lists"), (shown(MERGE), block("merge_two_lists"))

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
