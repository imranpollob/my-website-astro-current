"""Generate the lc-reverse-nodes-in-k-group short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-reverse-nodes-in-k-group/figures.py src/components/shorts/figures/lc-reverse-nodes-in-k-group
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Card titles are read from the short's YAML (or the file in SHORT_YAML while drafting), so a title edit never breaks a timing key.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (build, calls_open, pile_size, reverse_k_group, reverse_without_count, to_list,  # noqa: E402
                      trace_flip, trace_loop, trace_recursive, trace_stack)

SLUG = "lc-reverse-nodes-in-k-group"
OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- the YAML gives every card's title, the manifest gives the word timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
Y = yaml.safe_load(open(YAML_PATH))
TITLE = {"cover": Y["title"]}
for c in Y["cards"]:
    if "figure" in c:
        TITLE[c["figure"].split("/")[1]] = c["title"]

MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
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


# ---------- list pieces ----------
VALS, KK = [4, 7, 1, 8, 5, 3, 9, 6], 3
ROUNDS, LAST_BEFORE, LEFT = trace_loop(VALS, KK)
MIDL, ANS = ROUNDS[0]["list"], ROUNDS[1]["list"]      # the chain after round one, and the answer
assert MIDL == [1, 7, 4, 8, 5, 3, 9, 6] and ANS == [1, 7, 4, 3, 5, 8, 9, 6] and LEFT == [9, 6] and LAST_BEFORE == 8
XS = [20 + 40 * k for k in range(8)]
NONE_X = 337
R = 12


def node(x, y, label, fill=P, ink=LW, r=R, fs=14, stroke=MID, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    t = f'<text x="{x:g}" y="{y + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>' if label != "" else ""
    return f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>{t}</g>'


def harrow(x0, x1, y, color=MUT, w=2.5, hd=6):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * hd
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 4.5:g} L{bx:g} {y + 4.5:g} z" fill="{color}"/>')


def lk(a, b, y, color=MUT, xs=XS, r=R, w=2.5):
    s = 1 if xs[b] > xs[a] else -1
    return harrow(xs[a] + s * (r + 3), xs[b] - s * (r + 2), y, color, w)


def none_txt(x, y, color=MUT, fs=12):
    return f'<text class="code" x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{color}">None</text>'


def links(y, n=8, color=MUT, xs=XS, r=R, none_x=NONE_X):
    out = [lk(k, k + 1, y, color, xs, r) for k in range(n - 1)]
    if none_x:
        out.append(harrow(xs[n - 1] + r + 3, none_x - 16, y, color) + none_txt(none_x, y, color))
    return "".join(out)


def chain(y, vals, color=MUT, fill=P, ink=LW, xs=XS, r=R, none_x=NONE_X):
    return links(y, len(vals), color, xs, r, none_x) + "".join(node(xs[k], y, v, fill, ink, r) for k, v in enumerate(vals))


def bracket(xa, xb, y, color=MUT, up=False, w=2):
    s = -1 if up else 1
    return f'<path d="M{xa:g} {y:g} V{y + s * 6:g} H{xb:g} V{y:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arc(xa, xb, y, depth, side, d, color=LIME, r=R, w=2.5):
    """A curved arrow between two nodes on a row. The curve draws itself, then the head pops."""
    s = -1 if side == "top" else 1
    y0 = y + s * (r + 2)
    c = depth / 0.75
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{xa:g} {y0:g} C{xa:g} {y0 + s * c:g} {xb:g} {y0 + s * c:g} {xb:g} {y0 + s * 9:g}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path class="pop" style="--d:{d + 0.45:.2f}s" d="M{xb:g} {y0:g} l-5 {s * 10} h10 z" fill="{color}"/>')


def until(inner, t):
    """Visible from the start, gone from t."""
    return cls_g(inner, "out", t)


def badge(x, y, s, fill=LIME, ink=G):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{s}</text>')


def slide_group(old, new, y, t, xs=XS, r=R, fill=P, ink=LW, only=None):
    """Nodes drawn in the new order that slide there from their old slots at time t."""
    out = []
    for k, v in enumerate(new):
        if only is not None and v not in only:
            continue
        j = old.index(v)
        el = node(xs[k], y, v, fill, ink, r)
        out.append(walk(el, [(xs[j], y), (xs[k], y)], [t]) if j != k else el)
    return "".join(out)


figs = {}

# ---------- Cover ----------
def group_marks(y, color=MUT):
    return bracket(XS[0] - 11, XS[2] + 11, y, color) + bracket(XS[3] - 11, XS[5] + 11, y, color)


figs["Cover"] = "\n".join([
    txt(12, 30, "the chain", 13, MUT, anchor="start", cls="fade", d=0.2),
    cls_g(f'<rect x="284" y="12" width="64" height="28" rx="14" fill="{LIME}"/><text class="code" x="316" y="31" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">k = 3</text>', "pop", 0.8),
    cls_g(chain(72, VALS), "up", 0.2),
    cls_g(group_marks(94), "fade", 0.8),
    cls_g(f'<path d="M180 122 V150" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/><path d="M180 161 l-8 -12 h16 z" fill="{LIME}"/>', "fade", 1.1),
    txt(12, 186, "turned around in groups", 13, MUT, anchor="start", cls="fade", d=1.3),
    cls_g(links(228, 8, LIME) + "".join(node(XS[k], 228, v, LW if k < 6 else P, G if k < 6 else LW) for k, v in enumerate(ANS)), "up", 1.4),
    cls_g(group_marks(250, LIME), "fade", 1.8),
])

# ---------- The problem ----------
F = "the-problem"
TY, AY = 62, 190
g1, g2 = at(F, "four", 1), at(F, "eight", 1)
o1 = [at(F, "one", 2), at(F, "seven", 2), at(F, "four", 2)]
o2 = [at(F, "three", 4), at(F, "five", 2), at(F, "eight", 2)]
t9, t_not, t_stay = at(F, "nine", 1), at(F, "not", 1), at(F, "stay", 1)
pr = [txt(12, 24, "the chain you get", 13, MUT, anchor="start", cls="fade", d=0.3),
      bold(348, 24, "k = 3", 14, LIME, anchor="end", cls="pop", d=at(F, "k", 1)),
      cls_g(chain(TY, VALS), "fade", 0.3),
      cls_g(bracket(XS[0] - 11, XS[2] + 11, TY + 20, LIME) + bold(XS[1], TY + 44, "group 1", 13, LIME), "fade", g1 - 0.2),
      cls_g(bracket(XS[3] - 11, XS[5] + 11, TY + 20, LIME) + bold(XS[4], TY + 44, "group 2", 13, LIME), "fade", g2 - 0.2),
      cls_g(bracket(XS[6] - 11, XS[7] + 11, TY + 20, CORAL) + bold((XS[6] + XS[7]) / 2, TY + 44, "only 2", 13, CORAL), "fade", t9),
      txt(12, 158, "the chain you return", 13, MUT, anchor="start", cls="fade", d=o1[0] - 0.8)]
times = o1 + o2 + [t_stay, t_stay + 0.35]
for k, v in enumerate(ANS):
    src = VALS.index(v)
    el = node(XS[k], AY, v, LW if k < 6 else P, G if k < 6 else LW)
    pr.append(cls_g(walk(el, [(XS[src], TY), (XS[k], AY)], [times[k]]), "fade", times[k] - 0.05))
    if k:
        pr.append(cls_g(lk(k - 1, k, AY, LIME if k < 6 else MUT), "fade", times[k] + 0.45))
pr.append(cls_g(harrow(XS[7] + 15, NONE_X - 16, AY) + none_txt(NONE_X, AY), "fade", times[7] + 0.6))
pr.append(panel(y=228, h=42, d=0.4))
pr.append(swap_text(180, 254, ["turn full groups around", "4, 7, 1 becomes 1, 7, 4", "8, 5, 3 becomes 3, 5, 8", "9, 6 is short: it stays as it is"],
                    [0.5, o1[0] - 0.6, o2[0] - 0.5, t_not], fs=15, final_fill=LIME))
figs["TheProblem"] = "\n".join(pr)

# ---------- k sets the group size ----------
F = "group-sizes"
GX = [74 + 34 * k for k in range(8)]
gs = []
for r_, (k, t0, tm, note) in enumerate([(1, at(F, "one", 1), at(F, "nothing", 1), "nothing changes"),
                                        (2, at(F, "two", 1), at(F, "trade", 1), "neighbours trade places"),
                                        (8, at(F, "eight", 1), at(F, "turns", 1), "the whole chain turns around")]):
    y = 46 + 92 * r_
    new = to_list(reverse_k_group(build(VALS), k))
    gs.append(cls_g(f'<rect x="8" y="{y - 36}" width="344" height="84" rx="12" fill="{P}"/>', "fade", 0.3 + 0.15 * r_))
    gs.append(f'<text class="fade code" style="--d:{0.4 + 0.15 * r_:.2f}s" x="18" y="{y + 5}" font-size="14" font-weight="600" fill="{LIME}">k={k}</text>')
    gs.append(cls_g(links(y, 8, MUT, GX, 10, None), "fade", 0.4 + 0.15 * r_))
    gs.append(cls_g(slide_group(VALS, new, y, tm, GX, 10, MID, LW), "fade", 0.4 + 0.15 * r_))
    marks = "".join(bracket(GX[a] - 10, GX[a + k - 1] + 10, y + 15, LIME) for a in range(0, 8, k))
    gs.append(cls_g(marks, "fade", t0 - 0.1))
    gs.append(bold(193, y + 40, note, 13, LW, cls="fade", d=tm + 0.3))
figs["GroupSizes"] = "\n".join(gs)

# ---------- The rules ----------
F = "rules"
rv, ra, rn, rk, rf = at(F, "write", 1), at(F, "arrows", 1), at(F, "five", 1), at(F, "k", 1), at(F, "follow", 1)
ru = []
for x0, t, name, color in [(8, rv - 0.4, "new values", CORAL), (184, ra - 0.4, "new arrows", LIME)]:
    ru.append(cls_g(f'<rect x="{x0}" y="10" width="168" height="112" rx="12" fill="{P}"/>' + bold(x0 + 84, 108, name + (" ✗" if color == CORAL else " ✓"), 15, color), "up", t))
ru.append(cls_g(node(56, 56, "", r=17) + node(128, 56, "", r=17) + harrow(76, 109, 56), "fade", rv - 0.2))
ru.append(swap_text(56, 61, ["4", "7"], [rv - 0.2, rv + 0.7], fs=16, fills=[LW, CORAL]))
ru.append(swap_text(128, 61, ["7", "4"], [rv - 0.2, rv + 0.7], fs=16, fills=[LW, CORAL]))
ru.append(cls_g(node(232, 56, 4, r=17, fs=16) + node(304, 56, 7, r=17, fs=16), "fade", ra - 0.2))
ru.append(until(cls_g(harrow(252, 285, 56), "fade", ra - 0.2), ra + 0.6))
ru.append(cls_g(harrow(284, 251, 56, LIME), "pop", ra + 0.75))
for x0, t, big, small in [(8, rn - 0.3, "1 to 5,000", "nodes in the chain"), (184, rk - 0.3, "1 to n", "the group size k")]:
    ru.append(cls_g(f'<rect x="{x0}" y="132" width="168" height="66" rx="12" fill="{P}"/>' + bold(x0 + 84, 160, big, 18, LW) + txt(x0 + 84, 184, small, 13), "up", t))
ru.append(cls_g(f'<rect x="8" y="208" width="344" height="70" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + txt(180, 234, "follow up", 13)
                + bold(180, 260, "no extra memory that grows", 16, LIME), "up", rf - 0.3))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: is this group full ----------
F = "think-full"
s0, sk = at(F, "nine", 1), at(F, "knows", 1)
h1, h2, h3 = at(F, "Nine", 2), at(F, "six", 1), at(F, "chain", 1)
tu = at(F, "until", 1)
FY = 74
tf = [cls_g(chain(FY, VALS), "fade", 0.3),
      cls_g(walk(ring(NONE_X, FY, LW, 18), [(XS[6], FY), (XS[7], FY), (NONE_X, FY)], [h2 - 0.1, h3 - 0.1]), "fade", s0 - 0.1),
      cls_g(lk(6, 7, FY, LIME), "pop", sk),
      txt(180, 126, "count to three", 13, MUT, cls="fade", d=at(F, "walk", 1))]
tf.append(cls_g("".join(f'<rect x="{92 + 62 * k}" y="138" width="52" height="52" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' for k in range(3)), "fade", 0.5))
for k, (v, t) in enumerate([(9, h1), (6, h2)]):
    tf.append(cls_g(f'<rect x="{92 + 62 * k}" y="138" width="52" height="52" rx="10" fill="{LW}"/>' + bold(118 + 62 * k, 171, str(v), 20, G), "pop", t))
tf.append(cls_g(f'<rect x="216" y="138" width="52" height="52" rx="10" fill="none" stroke="{CORAL}" stroke-width="3"/>' + bold(242, 171, "?", 20, CORAL), "pop", h3 + 0.2))
tf.append(panel(y=218, h=44, d=0.4))
tf.append(swap_text(180, 246, ["9 only sees 6", "one", "two", "the chain ends: not a full group", "you only know after counting"],
                    [sk, h1, h2, h3 + 0.2, tu - 0.6], fs=15, fills=[LW, LW, LW, CORAL, LIME]))
figs["ThinkFull"] = "\n".join(tf)

# ---------- Think first: who comes after four ----------
F = "think-after"
a7, aA, a3, aL, aN = at(F, "seven", 1), at(F, "answer", 1), at(F, "three", 1), at(F, "last", 1), at(F, "not", 1)
Y1, Y2 = 76, 214
ta = [txt(12, 28, "the chain you get", 13, MUT, anchor="start", cls="fade", d=0.3),
      cls_g(chain(Y1, VALS), "fade", 0.3),
      cls_g(node(XS[0], Y1, 4, LIME, G) + lk(0, 1, Y1, LIME, w=3), "pop", a7 - 0.6),
      txt(12, 166, "the answer", 13, MUT, anchor="start", cls="fade", d=aA - 0.2),
      cls_g(chain(Y2, ANS), "fade", aA - 0.2),
      cls_g(node(XS[2], Y2, 4, LIME, G) + lk(2, 3, Y2, LIME, w=3), "pop", a3 - 0.6),
      cls_g(node(XS[3], Y2, 3, LW, G), "pop", a3),
      cls_g(bracket(XS[3] - 12, XS[5] + 12, Y1 - 18, MUT, up=True) + txt(XS[4], Y1 - 30, "next group", 13), "fade", aL - 0.4),
      cls_g(ring(XS[5], Y1, CORAL, 17), "pop", aL),
      cls_g(bracket(XS[0] - 12, XS[2] + 12, Y1 + 18, LIME) + bold(XS[1], Y1 + 42, "you are here", 13, LIME), "fade", at(F, "finish", 1)),
      cls_g(bold(XS[5], Y1 + 42, "not reached yet", 13, CORAL), "fade", aN),
      caption("4 → 3, but where is 3?", aN + 0.6, y=270)]
figs["ThinkAfter"] = "\n".join(ta)

# ---------- The obvious way: a pile ----------
F = "pile-way"
LY, SY, PX = 34, [186, 154, 122], 180
AY = 246
push = [at(F, "four", 1), at(F, "seven", 1), at(F, "one", 1), at(F, "eight", 1), at(F, "five", 1), at(F, "three", 1)]
p9 = at(F, "nine", 1) + 0.35
push += [p9, at(F, "six", 1) + 0.1]
pop_ = {1: at(F, "One", 2), 7: at(F, "seven", 2), 4: at(F, "four", 2), 3: push[5] + 0.45, 5: push[5] + 0.65, 8: push[5] + 0.85}
t_link = at(F, "link", 2)
pop_.update({9: t_link, 6: t_link + 0.4})
# the figure's own order of events must be the traced one
drawn = sorted([(push[j], "push", v) for j, v in enumerate(VALS)] + [(t, "keep" if v in LEFT else "pop", v) for v, t in pop_.items()])
assert [(kind, v) for _, kind, v in drawn] == [e[:2] for e in trace_stack(VALS, KK)], drawn
pw = [cls_g("".join(node(x, LY, "", G, LW) for x in XS), "fade", 0.2),
      f'<path class="fade" style="--d:.3s" d="M152 104 V206 H208 V104" fill="none" stroke="{MUT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
      txt(140, 160, "the pile", 13, MUT, anchor="end", cls="fade", d=0.4)]
for k, v in enumerate(ANS):
    j = VALS.index(v)
    el = node(XS[k], AY, v, LW if k < 6 else P, G if k < 6 else LW, r=R)
    pw.append(cls_g(walk(el, [(XS[j], LY), (PX, SY[j % 3]), (XS[k], AY)], [push[j], pop_[v]]), "fade", 0.2))
    if k:
        pw.append(cls_g(lk(k - 1, k, AY, LIME if k < 6 else MUT), "fade", pop_[v] + 0.5))
pw.append(cls_g(harrow(XS[7] + 15, NONE_X - 16, AY) + none_txt(NONE_X, AY), "fade", pop_[6] + 0.6))
pw.append(swap_text(282, 154, ["empty", "1 node", "2 nodes", "3 nodes: full", "off the top", "piling up", "3 nodes: full", "piling up", "2 nodes: short", "same order"],
                    [0.4, push[0] + 0.35, push[1] + 0.35, push[2] + 0.35, pop_[1] - 0.1, push[3], push[5] + 0.3, p9, push[7] + 0.4, t_link],
                    fs=14, fills=[MUT, LW, LW, LIME, LW, LW, LIME, LW, CORAL, LW]))
pw.append(caption("The short pile keeps its old order.", t_link + 1.0, y=284))
figs["PileWay"] = "\n".join(pw)

# ---------- The pile's cost ----------
F = "pile-cost"
N = 5000
FULL = 328
pc = [cls_g(f'<rect x="8" y="10" width="344" height="38" rx="12" fill="{P}"/>' + bold(180, 34, "time: in line with n ✓", 15, LIME), "up", at(F, "fine", 1) - 0.2),
      txt(16, 74, "nodes on the pile, for 5,000 nodes", 13, MUT, anchor="start", cls="fade", d=at(F, "memory", 1))]
for k, t, y, c in [(3, at(F, "holds", 1), 92, LIME), (500, at(F, "k", 2), 152, LW), (5000, at(F, "k", 3), 212, CORAL)]:
    w = max(2, FULL * pile_size(N, k) / N)
    pc.append(f'<text class="fade code" style="--d:{t:.2f}s" x="16" y="{y + 10}" font-size="14" font-weight="600" fill="{LW}">k = {k:,}</text>')
    pc.append(f'<rect class="grow" style="--d:{t + 0.3:.2f}s" x="16" y="{y + 18}" width="{w:.1f}" height="22" rx="{min(5, w / 2):g}" fill="{c}"/>')
    pc.append(bold(344, y + 10, f"{pile_size(N, k):,}", 14, c, anchor="end", cls="fade", d=t + 0.8))
pc.append(caption("Bars drawn to scale.", at(F, "every", 1), y=280, color=MUT))
figs["PileCost"] = "\n".join(pc)

# ---------- The key idea: flip inside, fix two edges ----------
F = "key-idea"
kin, ked = at(F, "arrows", 1), at(F, "edges", 2)
kb, ko = at(F, "before", 1), at(F, "old", 1)
KY = 126
ki = [cls_g(f'<rect x="{XS[3] - 18}" y="{KY - 22}" width="{XS[5] - XS[3] + 36}" height="44" rx="22" fill="{P}" stroke="{LIME}" stroke-width="2"/>', "fade", 0.8),
      cls_g(lk(0, 1, KY) + lk(1, 2, KY) + lk(6, 7, KY) + harrow(XS[7] + 15, NONE_X - 16, KY) + none_txt(NONE_X, KY), "fade", 0.3),
      until(cls_g(lk(3, 4, KY), "fade", 0.3), kin), until(cls_g(lk(4, 5, KY), "fade", 0.3), kin + 0.5),
      cls_g(lk(4, 3, KY, LIME), "pop", kin + 0.15), cls_g(lk(5, 4, KY, LIME), "pop", kin + 0.65),
      until(cls_g(lk(2, 3, KY), "fade", 0.3), kb + 0.6), until(cls_g(lk(5, 6, KY), "fade", 0.3), ko - 0.3),
      until(cls_g(lk(2, 3, KY, CORAL) + lk(5, 6, KY, CORAL), "fade", ked - 0.2), kb + 0.6),
      cls_g("".join(node(XS[k], KY, v) for k, v in enumerate(MIDL)), "fade", 0.3),
      arc(XS[2], XS[5], KY, 40, "top", kb + 0.8),
      arc(XS[3], XS[6], KY, 40, "bottom", ko),
      bold(XS[2] - 8, KY - 66, "front edge: 4 → 3", 14, LIME, cls="fade", d=kb + 1.2),
      bold(XS[6] - 10, KY + 74, "back edge: 8 → 9", 14, LIME, cls="fade", d=ko + 0.5),
      cls_g(f'<rect x="56" y="12" width="248" height="28" rx="14" fill="{LIME}"/>' + bold(180, 31, "in place reversal, part 7", 14, G), "pop", at(F, "in", 2)),
      panel(y=224, h=44, d=0.4),
      swap_text(180, 252, ["one group in the middle", "inside: turn the arrows", "outside: two edges to fix", "both edges fixed ✓"], [0.5, kin - 0.2, ked - 0.5, ko + 0.6], fs=15, final_fill=LIME)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Recursion: calls wait, then join on the way back ----------
F = "recursive-walk"
ev, _ = trace_recursive(VALS, KK)
assert ev == [("call", 4), ("call", 8), ("call", 9), ("return", 9), ("return", 3), ("return", 1)]
c1, c2, c3 = at(F, "first", 1) - 0.1, at(F, "second", 1) - 0.1, at(F, "third", 1) - 0.1
f1, f2 = at(F, "flips", 2) + 0.9, at(F, "flips", 3) + 0.9
w1, w2 = at(F, "wait", 1), at(F, "waits", 1)
short_, b9, e8 = at(F, "only", 1), at(F, "hands", 1), at(F, "points", 1)
b3, e4, tnew = at(F, "goes", 1), at(F, "points", 2), at(F, "one", 4)
CX = [94, 140, 186]
SLOT = 268
rec = []
PY = [6, 92, 178]
for i, (y, t, name) in enumerate([(PY[0], c1, "call 1"), (PY[1], c2, "call 2"), (PY[2], c3, "call 3")]):
    rec.append(cls_g(f'<rect x="8" y="{y}" width="344" height="76" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(20, y + 43, name, 13, MUT, anchor="start"), "up", t))
for y, old, t, tf_, tw, te, back, tb, wait in [(PY[0] + 38, [4, 7, 1], c1, f1, w1, e4, 3, b3, "waits"), (PY[1] + 38, [8, 5, 3], c2, f2, w2, e8, 9, b9, "waits")]:
    rec.append(cls_g(lk(0, 1, y, MUT, CX, 14) + lk(1, 2, y, MUT, CX, 14), "fade", t + 0.2))
    rec.append(cls_g(slide_group(old, old[::-1], y, tf_, CX, 14, MID, LW), "fade", t + 0.2))
    rec.append(until(cls_g(f'<circle cx="{SLOT}" cy="{y}" r="15" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>' + bold(SLOT + 22, y + 5, wait, 13, CORAL, anchor="start"), "fade", tw), tb + 0.45))
    rec.append(cls_g(harrow(CX[2] + 18, SLOT - 18, y, LIME), "pop", te))
y3 = PY[2] + 38
rec.append(cls_g(lk(0, 1, y3, MUT, CX, 14) + node(CX[0], y3, 9, MID, LW, 14) + node(CX[1], y3, 6, MID, LW, 14), "fade", c3 + 0.2))
rec.append(bold(178, y3 + 5, "only 2: leave them", 13, CORAL, anchor="start", cls="fade", d=short_ + 0.5))
# the returned node travels up into the waiting slot
rec.append(cls_g(walk(node(SLOT, PY[1] + 38, 9, LW, G, 14), [(CX[0], y3), (SLOT, PY[1] + 38)], [b9 + 0.4]), "fade", b9))
rec.append(cls_g(walk(node(SLOT, PY[0] + 38, 3, LW, G, 14), [(CX[0], PY[1] + 38), (SLOT, PY[0] + 38)], [b3 + 0.1]), "fade", b3 - 0.1))
rec.append(cls_g(node(CX[0], PY[0] + 38, 1, LIME, G, 14), "pop", tnew))
rec.append(caption("The new head is 1.", tnew + 0.5, y=284))
figs["RecursiveWalk"] = "\n".join(rec)

# ---------- Recursion's cost ----------
F = "recursion-cost"
FULLC = calls_open(5000, 2)
assert FULLC == 2501 and calls_open(5000, 500) == 11 and calls_open(5000, 50) == 101
tb_, tt, tl, tx = at(F, "big", 1), at(F, "k", 2), at(F, "stops", 1), at(F, "crashes", 1)
LX = 16 + FULL * 1000 / FULLC
rc = [txt(16, 26, "calls open at once, for 5,000 nodes", 13, MUT, anchor="start", cls="fade", d=at(F, "calls", 1))]
for k, t, y, c in [(500, tb_, 50, LIME), (50, tb_ + 0.6, 112, LIME), (2, tt, 174, CORAL)]:
    n_ = calls_open(5000, k)
    w = FULL * n_ / FULLC
    rc.append(f'<text class="fade code" style="--d:{t:.2f}s" x="16" y="{y + 10}" font-size="14" font-weight="600" fill="{LW}">k = {k}</text>')
    rc.append(f'<rect class="grow" style="--d:{t + 0.3:.2f}s" x="16" y="{y + 18}" width="{w:.1f}" height="22" rx="{min(5, w / 2):.1f}" fill="{c}"/>')
    rc.append(bold(344, y + 10, f"{n_:,}", 14, c, anchor="end", cls="fade", d=t + 0.8))
rc.append(cls_g(f'<path d="M{LX:.1f} 60 V222" stroke="{LW}" stroke-width="2" stroke-dasharray="5 5"/>' + bold(LX, 240, "Python stops at 1,000", 13, LW), "fade", tl))
rc.append(cls_g(cls_g(bold(180, 272, "k = 2 crashes ✗", 17, CORAL), "shake", tx + 0.4), "pop", tx))
figs["RecursionCost"] = "\n".join(rc)

# ---------- Four names ----------
F = "four-names"
ZX = [36, 108, 180, 252, 324]
ZR = 17
nb, nf, nl, na, nd = at(F, "Before", 2), at(F, "First", 1), at(F, "last", 1), at(F, "After", 1), at(F, "dummy", 1)
nz = at(F, "first", 2)


def zoom_links(y, color=MUT):
    return "".join(lk(k, k + 1, y, color, ZX, ZR) for k in range(4))


def dummy_node(x, y, r=ZR, fs=12, stroke=LIME):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{G}" stroke="{stroke}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<text class="code" x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="{fs}" fill="{stroke}">0</text>')


def name_tag(x, y, s, d, color=LIME):
    return cls_g(f'<path d="M{x:g} {y - ZR - 5:g} l-6 -9 h12 z" fill="{color}"/>' + bold(x, y - ZR - 20, s, 14, color), "pop", d)


fy, dy = 82, 212
fn = [cls_g(f'<rect x="{ZX[1] - 25}" y="{fy - 24}" width="{ZX[3] - ZX[1] + 50}" height="48" rx="24" fill="{P}"/>' + zoom_links(fy) + "".join(node(ZX[k], fy, v, MID, LW, ZR, 16) for k, v in enumerate([4, 8, 5, 3, 9])), "fade", 0.3),
      txt(180, fy + 44, "the group", 13, MUT, cls="fade", d=0.5),
      name_tag(ZX[0], fy, "before", nb), name_tag(ZX[1], fy, "first", nf), name_tag(ZX[3], fy, "last", nl), name_tag(ZX[4], fy, "after", na),
      cls_g(f'<rect x="{ZX[1] - 25}" y="{dy - 24}" width="{ZX[3] - ZX[1] + 50}" height="48" rx="24" fill="{P}"/>' + "".join(lk(k, k + 1, dy, MUT, ZX, ZR) for k in range(1, 4))
            + "".join(node(ZX[k], dy, v, MID, LW, ZR, 16) for k, v in enumerate([4, 7, 1, 8], 1)) + txt(180, dy + 44, "the first group", 13), "fade", nz - 0.2),
      until(cls_g(bold(ZX[0], dy + 7, "?", 20, CORAL), "pop", at(F, "nothing", 1)), nd - 0.1),
      cls_g(dummy_node(ZX[0], dy) + lk(0, 1, dy, LIME, ZX, ZR), "pop", nd),
      cls_g(bold(ZX[0], dy - 28, "dummy", 14, LIME), "fade", nd + 0.2),
      caption("Now every group has a node before it.", nd + 1.2, y=284)]
figs["FourNames"] = "\n".join(fn)

# ---------- The trick: flip toward after ----------
F = "flip-walk"
steps, end = trace_flip(VALS, KK)
assert steps == [(8, 4, (4, 8)), (4, 7, (7, 4)), (7, 1, (1, 7))] and end == (1, 8)
QX = [54, 138, 222, 306]
QY, QR = 116, 19
e1, e2, e3 = at(F, "four", 1) + 0.2, at(F, "seven", 1) + 0.4, at(F, "one", 1) + 0.3
m1, m2, m3 = e1 + 0.85, e2 + 0.85, e3 + 0.75
tpl, th, tb2 = at(F, "plain", 1), at(F, "eight", 1), at(F, "joined", 1)


def top_ptr(x, s, color, lift=0):
    stem = f'<path d="M{x:g} {QY - QR - 14} v{-lift}" stroke="{color}" stroke-width="2.5"/>' if lift else ""
    return stem + f'<path d="M{x:g} {QY - QR - 5} l-7 -11 h14 z" fill="{color}"/>' + bold(x, QY - QR - 22 - lift, s, 14, color)


fw = [cls_g(f'<rect x="{QX[0] - 28}" y="{QY - 27}" width="{QX[2] - QX[0] + 56}" height="54" rx="27" fill="{P}"/>', "fade", 0.3)]
for a, t in [(0, e1), (1, e2), (2, e3)]:
    fw.append(until(cls_g(lk(a, a + 1, QY, MUT, QX, QR), "fade", 0.3), t))
fw.append(cls_g("".join(node(QX[k], QY, v, MID, LW, QR, 17) for k, v in enumerate([4, 7, 1, 8])), "fade", 0.3))
fw.append(arc(QX[0], QX[3], QY, 58, "bottom", e1, LIME, QR, 3))
fw.append(cls_g(lk(1, 0, QY, LIME, QX, QR, 3), "pop", e2 + 0.1))
fw.append(cls_g(lk(2, 1, QY, LIME, QX, QR, 3), "pop", e3 + 0.1))
fw.append(cls_g(walk(top_ptr(QX[2], "previous", LIME, 24), [(QX[3], 0), (QX[0], 0), (QX[1], 0), (QX[2], 0)], [m1, m2, m3]), "fade", th))
fw.append(cls_g(walk(top_ptr(QX[3], "current", LW), [(QX[0], 0), (QX[1], 0), (QX[2], 0), (QX[3], 0)], [m1, m2, m3]), "fade", th + 0.2))
fw.append(bold(180, QY + 60, "the back edge", 14, LIME, cls="fade", d=tb2))
fw.append(panel(y=222, h=46, d=0.4))
fw.append(swap_text(180, 251, ["plain reversal: previous = none", "here: previous = 8, the node after", "4 → 8", "7 → 4", "1 → 7", "4 → 8 was the first flip ✓"],
                    [tpl, at(F, "Here", 1), e1, e2, e3, tb2], fs=15, final_fill=LIME))
figs["FlipWalk"] = "\n".join(fw)

# ---------- The walk: one card per round ----------
WY, MY_ = 80, 220
MX = [27 + 33 * k for k in range(9)]      # the dummy and eight nodes, small, at the bottom
MR = 11


def mini(old, new, t, cls_d=0.3):
    """The whole chain. Its nodes slide to their new places at t."""
    xs = MX[1:]
    return (cls_g(lk(0, 1, MY_, MUT, MX, MR) + links(MY_, 8, MUT, xs, MR, 333) + dummy_node(MX[0], MY_, MR, 12), "fade", cls_d)
            + cls_g(slide_group(old, new, MY_, t, xs, MR, MID, LW), "fade", cls_d))


def before_ptr(path, times_):
    x = path[-1]
    el = f'<path d="M{x:g} {MY_ + MR + 4} l-7 11 h14 z" fill="{LIME}"/>' + bold(x, MY_ + MR + 30, "before", 13, LIME)
    return cls_g(walk(el, [(p, 0) for p in path], times_), "fade", 0.4)


def round_walk(r, old, new, counts, t_flip, t_front, t_attach, t_move, path, notes, t_full):
    """Zoom on the group: count badges, three flips, the front arc; then the small chain follows."""
    vals = [r["before"]] + [a for a, _ in r["flips"]] + [r["after"]]
    assert r["flips"][0] == (r["first"], r["after"]) and vals[3] == r["last"]
    fl = [t_flip, t_flip + 0.55, t_flip + 0.95]
    out = [cls_g(f'<rect x="{ZX[1] - 25}" y="{WY - 24}" width="{ZX[3] - ZX[1] + 50}" height="48" rx="24" fill="{P}"/>', "fade", 0.3)]
    for a, t in [(0, t_attach), (1, fl[0]), (2, fl[1]), (3, fl[2])]:
        out.append(until(cls_g(lk(a, a + 1, WY, MUT, ZX, ZR), "fade", 0.3), t))
    out.append(cls_g((dummy_node(ZX[0], WY) if vals[0] == "dummy" else node(ZX[0], WY, vals[0], MID, LW, ZR, 16))
                     + "".join(node(ZX[k], WY, vals[k], MID, LW, ZR, 16) for k in range(1, 5)), "fade", 0.3))
    out.append(until(cls_g(ring(ZX[0], WY, LIME, ZR + 5, 2.5) + bold(ZX[0], WY + 40, "before", 13, LIME), "fade", 0.5), t_move))
    out.append(cls_g(ring(ZX[1], WY, LIME, ZR + 5, 2.5), "pop", t_move + 0.1))
    for k, t in enumerate(counts):
        out.append(until(cls_g(badge(ZX[k + 1], WY - 34, k + 1), "pop", t), t_front - 0.2))
    out.append(arc(ZX[1], ZX[4], WY, 46, "bottom", fl[0], LIME, ZR))
    out.append(cls_g(lk(2, 1, WY, LIME, ZX, ZR), "pop", fl[1] + 0.1))
    out.append(cls_g(lk(3, 2, WY, LIME, ZX, ZR), "pop", fl[2] + 0.1))
    out.append(arc(ZX[0], ZX[3], WY, 44, "top", t_attach, LIME, ZR))
    out.append(panel(y=156, h=38, d=0.3))
    out.append(swap_text(180, 180, [n for n, _ in notes], [t for _, t in notes], fs=15, final_fill=LIME))
    out.append(mini(old, new, t_attach + 0.7))
    out.append(before_ptr(path, [t_move]))
    return "\n".join(out)


F = "walk-one"
cn = [at(F, "Four", 1), at(F, "seven", 1), at(F, "one", 1)]
tfull, tfl, tfr, tat, tmv = at(F, "full", 1), at(F, "four", 2), at(F, "attach", 2), at(F, "points", 2), at(F, "moves", 1)
figs["WalkOne"] = round_walk(ROUNDS[0], VALS, MIDL, cn, tfl, tfr, tat, tmv, [MX[0], MX[3]],
                             [("before is on the dummy", 0.5), ("count three ahead", at(F, "Count", 2)), ("full group ✓", tfull), ("flip: 4 → 8, 7 → 4, 1 → 7", tfl),
                              ("attach: dummy → 1", tat), ("before moves to 4", tmv)], tfull) + "\n" + \
    cls_g(bracket(MX[1] - 11, MX[3] + 11, MY_ - 17, LIME, up=True), "fade", at(F, "finished", 1))

F = "walk-two"
cn = [at(F, "Eight", 1), at(F, "five", 1), at(F, "three", 1)]
tfull, tfl, tfr, tat, tmv = at(F, "full", 1), at(F, "eight", 2), at(F, "attach", 1), at(F, "lets", 1), at(F, "moves", 1)
figs["WalkTwo"] = round_walk(ROUNDS[1], MIDL, ANS, cn, tfl, tfr, tat + 0.4, tmv, [MX[3], MX[6]],
                             [("before is on 4", 0.5), ("count three ahead", at(F, "Count", 1)), ("full group ✓", tfull), ("flip: 8 → 9, 5 → 8, 3 → 5", tfl),
                              ("attach: 4 → 3", tat + 0.4), ("before moves to 8", tmv)], tfull) + "\n" + \
    cls_g(bracket(MX[1] - 11, MX[6] + 11, MY_ - 17, LIME, up=True), "fade", tmv + 0.6)

# ---------- The walk ends: a short count ----------
F = "walk-left"
l9, l6, ln = at(F, "Nine", 1), at(F, "six", 1), at(F, "none", 1)
lnot, lstop, lans, lone = at(F, "not", 1), at(F, "stop", 2), at(F, "answer", 1), at(F, "one", 1)
wl = [cls_g("".join(lk(k, k + 1, WY, MUT, ZX, ZR) for k in range(2)) + harrow(ZX[2] + ZR + 3, ZX[3] - 20, WY) + none_txt(ZX[3], WY, fs=14)
            + "".join(node(ZX[k], WY, v, MID, LW, ZR, 16) for k, v in enumerate([8, 9, 6])), "fade", 0.3),
      cls_g(ring(ZX[0], WY, LIME, ZR + 5, 2.5) + bold(ZX[0], WY + 40, "before", 13, LIME), "fade", 0.5),
      cls_g(badge(ZX[1], WY - 34, 1), "pop", l9), cls_g(badge(ZX[2], WY - 34, 2), "pop", l6),
      cls_g(badge(ZX[3], WY - 34, "✗", CORAL, INK) + bold(ZX[3], WY + 40, "no third node", 13, CORAL), "pop", ln),
      panel(y=156, h=38, d=0.3),
      swap_text(180, 180, ["count three ahead", "only two: not a full group", "touch nothing, stop", "the answer starts after the dummy", "1, 7, 4, 3, 5, 8, 9, 6 ✓"],
                [at(F, "Count", 2), lnot - 0.4, at(F, "touch", 1), lans, at(F, "reads", 1)], fs=15, final_fill=LIME),
      mini(ANS, ANS, 0)]
rd = [at(F, "one", 2), at(F, "seven", 1), at(F, "four", 1), at(F, "three", 1), at(F, "five", 1), at(F, "eight", 2), at(F, "nine", 2), at(F, "six", 2)]
for k, v in enumerate(ANS):
    wl.append(cls_g(node(MX[k + 1], MY_, v, LIME, G, MR), "pop", rd[k]))
wl.append(cls_g(f'<path d="M{MX[1]} {MY_ + MR + 6} l-7 11 h14 z" fill="{LW}"/>' + bold(MX[1] - 24, MY_ + MR + 33, "the new head", 14, LW, anchor="start"), "pop", lone))
figs["WalkLeft"] = "\n".join(wl)

# ---------- Why it works: whole after every round ----------
F = "why-whole"
rows = [("at the start", VALS, at(F, "start", 1), at(F, "seven", 1), 0), ("after round 1", MIDL, at(F, "After", 2), at(F, "eight", 1), 2), ("after round 2", ANS, at(F, "After", 3), at(F, "three", 1), 2)]
wh = []
for r_, (lab, vals, t, tp, s4) in enumerate(rows):
    y = 50 + 80 * r_
    assert vals[s4] == 4
    wh.append(txt(12, y - 24, lab, 13, MUT, anchor="start", cls="fade", d=t - 0.2))
    wh.append(cls_g(chain(y, vals), "fade", t - 0.2))
    wh.append(cls_g(lk(s4, s4 + 1, y, LIME, w=4) + node(XS[s4], y, 4, LIME, G), "pop", tp))
    wh.append(bold(348, y - 24, f"4 → {vals[s4 + 1]}", 14, LIME, anchor="end", cls="fade", d=tp))
rs, re_ = at(F, "every", 2), at(F, "reached", 1)
wh.append(until(cls_g(walk(ring(XS[7], 130, LW, 16), [(x, 130) for x in XS], [rs + (re_ + 0.4 - rs) * k / 7 for k in range(1, 8)]), "fade", rs - 0.2), re_ + 1.0))
wh.append(cls_g(bracket(XS[6] - 12, XS[7] + 12, 228, LIME) + bold(XS[6] + 20, 252, "already attached", 13, LIME), "fade", at(F, "leftovers", 1)))
wh.append(caption("Always one whole chain.", at(F, "attached", 1), y=282))
figs["WhyWhole"] = "\n".join(wh)

# ---------- The code ----------
def bar(i, j, t_in, t_out, lh, cy0):
    y = cy0 + 44 + i * lh - 15
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    return until(el, t_out) if t_out is not None else el


def bars(spec, lh, cy0):
    """spec: (first line, last line, start time) in time order; each bar leaves when the next one comes."""
    return [bar(i, j, t, spec[n + 1][2] - 0.05 if n + 1 < len(spec) else None, lh, cy0) for n, (i, j, t) in enumerate(spec)]


F = "code"
MAIN = [
    (0, [("def ", K), ("reverse_k_group(head, k):", W)]),
    (1, [("dummy = Node(0, head)", W)]),
    (1, [("before = dummy", W)]),
    (1, [("while ", K), ("last := step_ahead(before, k):", W)]),
    (2, [("first, after = before.next, last.next", W)]),
    (2, [("flip(first, after)", LIME)]),
    (2, [("before.next = last", LIME)]),
    (2, [("before = first", LIME)]),
    (1, [("return ", K), ("dummy.next", W)]),
]
sp = [(1, 2, at(F, "dummy", 1)), (3, 3, at(F, "While", 1)), (4, 4, at(F, "name", 1)), (5, 5, at(F, "Flip", 1)), (6, 6, at(F, "Point", 1)), (7, 7, at(F, "move", 1)), (8, 8, at(F, "return", 1))]
figs["Code"] = code_window(MAIN, y0=10, lh=25, fs=12.5, h=9 * 25 + 34, under=bars(sp, 25, 10)) + "\n" + caption("Count, flip, attach, move on.", sp[-1][2] + 1.2, y=290)

F = "code-helpers"
HELP = [
    (0, [("def ", K), ("step_ahead(node, k):", W)]),
    (1, [("while ", K), ("node ", W), ("and ", K), ("k > 0:", W)]),
    (2, [("node = node.next", LIME)]),
    (2, [("k -= 1", W)]),
    (1, [("return ", K), ("node", W)]),
    (0, []),
    (0, [("def ", K), ("flip(first, after):", W)]),
    (1, [("prev, curr = after, first", LIME)]),
    (1, [("while ", K), ("curr ", W), ("is not ", K), ("after:", W)]),
    (2, [("nxt = curr.next", W)]),
    (2, [("curr.next = prev", W)]),
    (2, [("prev = curr", W)]),
    (2, [("curr = nxt", W)]),
]
sp = [(1, 3, at(F, "follows", 1)), (4, 4, at(F, "gives", 1)), (9, 12, at(F, "loop", 1)), (7, 7, at(F, "Previous", 1)), (8, 8, at(F, "ends", 2))]
figs["CodeHelpers"] = (code_window(HELP, y0=8, lh=19, h=13 * 19 + 40, under=bars(sp, 19, 8))
                       + "\n" + bold(340, 8 + 44 + 4 * 19, "none: not full", 13, LIME, anchor="end", cls="fade", d=sp[1][2] + 0.5)
                       + "\n" + bold(340, 8 + 44 + 7 * 19, "after, not None", 13, LIME, anchor="end", cls="fade", d=sp[3][2] + 0.5))

# ---------- The cost: memory at both ends of k, to scale ----------
F = "cost"
tk1, tk2, tlp = at(F, "pile", 1) - 0.2, at(F, "calls", 1) - 0.2, at(F, "loop", 2)
BW = 196


def mem_block(y, k, t, data):
    out = [cls_g(f'<rect x="8" y="{y}" width="344" height="110" rx="12" fill="{P}"/>'
                 f'<text class="code" x="20" y="{y + 23}" font-size="14" font-weight="600" fill="{LW}">k = {k:,}</text>', "fade", 0.4)]
    for i, (name, v, lab, tb, c) in enumerate(data):
        yy = y + 34 + 24 * i
        w = max(2, BW * v / N)
        out.append(txt(20, yy + 13, name, 13, MUT, anchor="start", cls="fade", d=0.5))
        out.append(f'<rect class="grow" style="--d:{tb:.2f}s" x="66" y="{yy}" width="{w:.1f}" height="16" rx="{min(4, w / 2):.1f}" fill="{c}"/>')
        out.append(bold(66 + w + 7, yy + 13, lab, 13, c, anchor="start", cls="fade", d=tb + 0.7))
    return "\n".join(out)


assert (pile_size(N, 5000), calls_open(N, 5000), pile_size(N, 2), calls_open(N, 2)) == (5000, 2, 2, 2501)
figs["Cost"] = "\n".join([
    txt(180, 20, "extra memory at 5,000 nodes", 13, MUT, cls="fade", d=0.3),
    mem_block(30, 5000, tk1, [("pile", 5000, "5,000", tk1 + 0.2, CORAL), ("calls", 2, "2 open calls", tk2, LW), ("loop", 8, "a few pointers", tlp, LIME)]),
    mem_block(148, 2, tk2, [("pile", 2, "2 nodes", tk1 + 0.6, LW), ("calls", 2501, "2,501", tk2 + 0.2, CORAL), ("loop", 8, "a few pointers", tlp + 0.2, LIME)]),
    caption("Bars drawn to scale.", at(F, "handful", 1), y=282, color=MUT),
])

# ---------- Watch out ----------
F = "watch-out"
BUG = to_list(reverse_without_count(build(VALS), KK))
assert BUG == [1, 7, 4, 3, 5, 8, 6, 9]
tsk, t96, tdiff, there, talw = at(F, "Skip", 1), at(F, "turns", 1), at(F, "different", 1), at(F, "Here", 1), at(F, "always", 1)
OX = [31 + 36 * k for k in range(8)]
figs["WatchOut"] = "\n".join([
    cls_g(f'<rect x="8" y="10" width="344" height="112" rx="12" fill="{P}"/>' + bold(20, 34, "without the count ✗", 14, CORAL, anchor="start"), "fade", tsk - 0.2),
    cls_g(links(72, 8, MUT, OX, 11, 328) + "".join(node(OX[k], 72, v, MID, LW, 11) for k, v in enumerate(ANS[:6])), "fade", tsk),
    cls_g(slide_group(ANS, BUG, 72, t96, OX, 11, fill=CORAL, ink=INK, only=[9, 6]), "fade", tsk),
    bold(OX[6] + 20, 108, "flipped", 13, CORAL, cls="fade", d=t96 + 0.5),
    txt(20, 108, "a different problem's answer", 13, MUT, anchor="start", cls="fade", d=tdiff),
    cls_g(f'<rect x="8" y="132" width="344" height="100" rx="12" fill="{P}"/>' + bold(20, 156, "count first ✓", 14, LIME, anchor="start"), "fade", there - 0.2),
    cls_g(links(190, 8, MUT, OX, 11, 328) + "".join(node(OX[k], 190, v, MID if k < 6 else LIME, LW if k < 6 else G, 11) for k, v in enumerate(ANS)), "fade", there),
    bold(OX[6] + 20, 222, "they stay", 13, LIME, cls="fade", d=there + 0.6),
    cls_g(f'<rect x="8" y="244" width="344" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text class="code" x="180" y="269" text-anchor="middle" font-size="13" fill="{LIME}">while last := step_ahead(before, k):</text>', "pop", talw),
])

# ---------- Code cards must match solution.py line for line ----------
src_lines = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines if parts]


def block(name):
    i = next(k for k, l in enumerate(src_lines) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src_lines) and (src_lines[j] == "" or src_lines[j].startswith(" ")):
        j += 1
    return [l for l in src_lines[i:j] if l.strip()]


assert shown(MAIN) == block("reverse_k_group"), (shown(MAIN), block("reverse_k_group"))
assert shown(HELP) == block("step_ahead") + block("flip"), shown(HELP)
want = {re.sub(r"(?:^|-)(\w)", lambda m: m.group(1).upper(), f) for f in TITLE}
assert set(figs) == want, set(figs) ^ want

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
