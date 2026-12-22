"""Generate the lc-add-two-numbers short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-add-two-numbers/figures.py src/components/shorts/figures/lc-add-two-numbers
Walk timings come from the narration's word timings (public/shorts/lc-add-two-numbers/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_add  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NR = 15
C1, C2 = LW, LIME    # list one nodes are light, list two nodes are lime

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-add-two-numbers", "audio", "manifest.json")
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


WHITE = "#fff"


def anode(x, y, v, cls="", d=None):
    """A node of the answer chain."""
    return node(x, y, v, WHITE, G, cls=cls, d=d, stroke=LIME)


def ghost(x, y, v="0", cls="", d=None):
    """A missing digit that counts as zero."""
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{NR}" fill="{G}" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="15" font-weight="600" fill="{MUT}">{v}</text></g>')


def token(x0, y0, x1, y1, v, d, r=12, fill=LIME, fs=14):
    """A digit that appears at (x0, y0) at d and glides to (x1, y1)."""
    body = (f'<circle cx="{x1:g}" cy="{y1:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x1:g}" y="{y1 + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{G}">{v}</text>')
    return (f'<g class="fade" style="--d:{d:.2f}s"><g class="move" style="--d:{d + 0.25:.2f}s;--dx:{x0 - x1:.1f}px;--dy:{y0 - y1:.1f}px">{body}</g></g>')


def down_arrow(x, y0, y1, d, color=LIME):
    return (f'<g class="fade" style="--d:{d:.2f}s"><path d="M{x:g} {y0:g} V{y1 - 8:g}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M{x:g} {y1:g} l-7 -11 h14 z" fill="{color}"/></g>')


def mono(x, y, s, fs=18, fill=LW, anchor="middle", cls="fade", d=0.3, weight="600"):
    return f'<text class="{cls} code" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


figs = {}

# ---------- Cover: two chains in, one chain out ----------
figs["Cover"] = "\n".join([
    txt(8, 22, "two numbers, ones digit first", 13, MUT, anchor="start", cls="fade", d=0.2),
    cls_g(chain(XS[:4], 56, [6, 4, 2], [C1] * 3), "up", 0.2),
    cls_g(chain(XS[:4], 108, [8, 7], [C2] * 2), "up", 0.4),
    mono(312, 62, "246", 20, LW, d=0.7),
    mono(312, 114, "78", 20, LIME, d=0.9),
    down_arrow(180, 138, 178, 1.2),
    txt(8, 196, "answer", 13, MUT, anchor="start", cls="fade", d=1.3),
    *[cls_g(arrow_between(XS[k], XS[k + 1], 224, LIME), "fade", 1.6 + 0.25 * k) for k in range(2)],
    cls_g(harrow(XS[2] + NR + 3, XS[3] - 16, 224, LIME) + none_txt(XS[3], 224), "fade", 2.2),
    *[anode(XS[k], 224, v, cls="pop", d=1.5 + 0.25 * k) for k, v in enumerate([4, 2, 3])],
    mono(312, 231, "324", 20, WHITE, d=2.3),
    caption("246 + 78 = 324", 2.6, y=278),
])

# ---------- The problem, 1: a chain is a number written backwards ----------
T1 = "Each chain is a number, written backwards."
p_one = at(T1, "ones", 1, 4.0)
p_ten = at(T1, "tens", 1, 5.0)
p_mean = at(T1, "means", 1, 7.6)
p_add = at(T1, "Add", 1, 9.3)
tp = []
for (y, vals, col, d0) in [(36, [3, 5], C1, p_mean - 0.6), (158, [1, 8], C2, p_mean - 0.3)]:
    tp.append(cls_g(chain(XS[:3], y, vals, [col] * 2), "fade", 0.3))
    tp.append(txt(8, y + 5, "list1" if col == C1 else "list2", 13, MUT, anchor="start"))
    tp.append(bold(XS[0], y + 32, "ones", 13, LIME, cls="pop", d=p_one))
    tp.append(bold(XS[1], y + 32, "tens", 13, LIME, cls="pop", d=p_ten))
    tp.append(txt(92, y + 72, "reads as", 13, MUT, cls="fade", d=d0 - 0.2))
    tp.append(token(XS[1], y, 148, y + 66, vals[1], d0, r=13, fill=col, fs=16))
    tp.append(token(XS[0], y, 180, y + 66, vals[0], d0 + 0.35, r=13, fill=col, fs=16))
    tp.append(bold(222, y + 72, "= " + "".join(str(v) for v in reversed(vals)), 18, LW, anchor="start", cls="pop", d=d0 + 1.2))
tp.append(caption("Add the two numbers: 53 + 81", p_add, y=284))
figs["Backwards"] = "\n".join(tp)

# ---------- The problem, 2: the answer goes back into a chain ----------
T2 = "Give the sum back the same way."
q_sum = at(T2, "one", 2, 4.8)
q_ans = at(T2, "answer", 1, 6.5)
q_four = at(T2, "four", 2, 9.0)
q_three = at(T2, "three", 2, 9.6)
q_one = at(T2, "one", 3, 10.2)
DIG = [(160, "1"), (180, "3"), (200, "4")]
sb = [
    mono(180, 40, "53 + 81 =", 22, LW, d=0.4),
    *[mono(x, 90, v, 32, LIME, cls="pop", d=q_sum + 0.1 * k) for k, (x, v) in enumerate(DIG)],
    txt(8, 154, "answer chain", 13, MUT, anchor="start", cls="fade", d=q_ans),
]
for k, (v, src_x, t, lab) in enumerate([(4, 200, q_four, "ones"), (3, 180, q_three, "tens"), (1, 160, q_one, "hundreds")]):
    x = XS[k]
    if k:
        sb.append(cls_g(arrow_between(XS[k - 1], x, 186, LIME), "fade", t + 0.6))
    sb.append(token(src_x, 80, x, 186, v, t, r=NR, fill=WHITE, fs=15))
    sb.append(bold(x, 222, lab, 13, LIME, cls="fade", d=t + 0.8))
sb.append(cls_g(harrow(XS[2] + NR + 3, XS[3] - 16, 186, LIME) + none_txt(XS[3], 186), "fade", q_one + 0.9))
sb.append(caption("134 comes back as 4, 3, 1", q_one + 1.2, y=272))
figs["SameWay"] = "\n".join(sb)

# ---------- The rules ----------
RT = "Up to a hundred digits, of any two lengths."
r_nodes = at(RT, "Each", 1, 3.0) - 0.2
r_len = at(RT, "different", 1, 7.6) - 0.6
r_zero = at(RT, "Neither", 1, 9.4) - 0.2
r_big = at(RT, "far", 1, 14.3) - 1.2
rl = []
for ry, h, d in [(6, 52, r_nodes), (64, 90, r_len), (160, 52, r_zero), (218, 76, r_big)]:
    rl.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="{h}" rx="12" fill="{P}"/></g>')
rl.append(bold(180, 38, "1 to 100 nodes, each 0 to 9", 16, LW, cls="fade", d=r_nodes + 0.2))
rl.append(cls_g(chain([60, 106, 152, 198], 88, [2, 8, 9], [C1] * 3), "fade", r_len + 0.2))
rl.append(cls_g(chain([60, 106, 152], 130, [6, 5], [C2] * 2), "fade", r_len + 0.5))
rl.append(bold(344, 114, "lengths differ", 13, LIME, anchor="end", cls="pop", d=r_len + 0.9))
rl.append(txt(20, 181, "no extra zero on the number", 13, MUT, anchor="start", cls="fade", d=r_zero + 0.2))
rl.append(mono(20, 202, "053", 16, CORAL, anchor="start", d=r_zero + 0.6))
rl.append(bold(62, 202, "✗", 15, CORAL, anchor="start", cls="pop", d=r_zero + 1.0))
rl.append(mono(110, 202, "0", 16, LIME, anchor="start", d=r_zero + 2.0))
rl.append(bold(128, 202, "✓ zero itself", 13, LIME, anchor="start", cls="pop", d=r_zero + 2.3))
BW = 214
rl.append(txt(20, 242, "allowed", 13, MUT, anchor="start", cls="fade", d=r_big))
rl.append(f'<rect class="grow" style="--d:{r_big + 0.2:.2f}s" x="96" y="230" width="{BW}" height="16" rx="4" fill="{LIME}"/>')
rl.append(bold(344, 243, "100", 13, LIME, anchor="end", cls="fade", d=r_big + 0.8))
rl.append(txt(20, 276, "64-bit", 13, MUT, anchor="start", cls="fade", d=r_big + 0.9))
rl.append(f'<rect class="grow" style="--d:{r_big + 1.1:.2f}s" x="96" y="264" width="{BW * len(str(2 ** 63 - 1)) / 100:.1f}" height="16" rx="4" fill="{CORAL}"/>')
rl.append(bold(96 + BW * 0.19 + 10, 277, "19 digits at most", 13, CORAL, anchor="start", cls="fade", d=r_big + 1.6))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first, 1: which end? ----------
S1 = "Which digit do you add first?"
u_paper = at(S1, "paper", 1, 4.0)
u_side = at(S1, "side", 1, 5.0)
u_chain = at(S1, "chains", 1, 7.0)
u_front = at(S1, "front", 1, 9.0)
th = [
    mono(196, 40, "982", 28, LW, anchor="end", d=0.3),
    mono(196, 76, "56", 28, LIME, anchor="end", d=0.5),
    mono(116, 76, "+", 24, MUT, anchor="end", d=0.5),
    f'<path class="fade" style="--d:.6s" d="M96 88 H200" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>',
    bold(224, 52, "start on the left?", 13, LW, anchor="start", cls="pop", d=u_side),
    bold(224, 76, "or on the right?", 13, LW, anchor="start", cls="pop", d=u_side + 0.5),
    cls_g(chain(XS, 150, [2, 8, 9], [C1] * 3, label="list1"), "fade", u_chain - 0.3),
    cls_g(chain(XS, 204, [6, 5], [C2] * 2, label="list2"), "fade", u_chain),
    cls_g(ring(XS[0], 150, LW, 21), "pop", u_front),
    cls_g(ring(XS[0], 204, LIME, 21), "pop", u_front + 0.2),
    cls_g(bold(XS[0], 250, "front", 13, LIME), "fade", u_front + 0.4),
    caption("Which digit sits at the front?", u_front + 0.8, y=284),
]
figs["WhichFirst"] = "\n".join(th)

# ---------- Think first, 2: two big digits ----------
S2 = "How big can two digits get?"
v_nine = at(S2, "nine", 1, 4.6)
v_plus = at(S2, "plus", 1, 5.0)
v_one = at(S2, "One", 1, 6.2)
v_where = at(S2, "where", 1, 8.4)
figs["TwoBig"] = "\n".join([
    node(90, 46, 9, C1, G, cls="pop", d=v_nine, r=24, fs=22),
    bold(180, 56, "+", 30, MUT, cls="fade", d=v_plus),
    node(270, 46, 9, C2, G, cls="pop", d=v_plus + 0.3, r=24, fs=22),
    down_arrow(180, 82, 116, v_plus + 0.8, MUT),
    f'<g class="pop" style="--d:{v_plus + 1.0:.2f}s"><g class="shake" style="--d:{v_one + 0.3:.2f}s"><circle cx="180" cy="152" r="32" fill="{CORAL}"/>'
    f'<text x="180" y="162" text-anchor="middle" font-size="28" font-weight="600" fill="{INK}">18</text></g></g>',
    bold(180, 208, "one node holds one digit: 0 to 9", 15, LW, cls="fade", d=v_one),
    cls_g(f'<rect x="84" y="228" width="192" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
          + bold(180, 256, "where does it go?", 16, LIME), "pop", v_where),
])

# ---------- The obvious way, 1: glue the digits into numbers ----------
EX1, EX2 = [2, 8, 9], [6, 5]
O1 = "Turn each chain into a whole number."
o_two = at(O1, "Two", 1, 5.0)
o_eighty = at(O1, "eighty", 1, 5.8)
o_nine = at(O1, "nine", 1, 6.8)
o_total = at(O1, "makes", 1, 8.0)
o_l2 = at(O1, "List", 2, 9.8)
o_sum = at(O1, "sum", 1, 11.6)
assert sum(d * 10 ** i for i, d in enumerate(EX1)) == 982 and sum(d * 10 ** i for i, d in enumerate(EX2)) == 56
ob = [
    txt(8, 42, "list1", 13, MUT, anchor="start"),
    txt(8, 132, "list2", 13, MUT, anchor="start"),
    chain(XS[:4], 36, EX1, [C1] * 3),
    chain(XS[:3], 126, EX2, [C2] * 2),
]
t1 = [o_two, o_eighty, o_nine]
t2 = [o_l2 + 0.3, o_l2 + 0.9]
for k, (s, t) in enumerate(zip(["2", "80", "900"], t1)):
    ob.append(cls_g(ring(XS[k], 36, LIME, 20), "fade", t) if k == 2 else f'<g class="out" style="--d:{t1[k + 1] - 0.05:.2f}s">{cls_g(ring(XS[k], 36, LIME, 20), "fade", t)}</g>')
    ob.append(mono(XS[k], 76, s, 16, LW, cls="pop", d=t + 0.15))
for k, (s, t) in enumerate(zip(["6", "50"], t2)):
    ob.append(mono(XS[k], 166, s, 16, LW, cls="pop", d=t))
ob.append(bold(352, 76, "= 982", 17, LIME, anchor="end", cls="pop", d=o_total))
ob.append(bold(352, 166, "= 56", 17, LIME, anchor="end", cls="pop", d=t2[1] + 0.5))
ob.append(panel(y=196, h=56, d=o_sum - 0.3, x=40, w=280))
ob.append(mono(180, 232, "982 + 56 = 1038", 22, LIME, cls="pop", d=o_sum))
ob.append(caption("Each digit times its place.", o_total + 0.4, y=280, color=MUT))
figs["Glue"] = "\n".join(ob)

# ---------- The obvious way, 2: cut the sum back into digits ----------
O2 = "Then cut the sum back into digits."
c_take = at(O2, "Take", 1, 4.6)
c_drop = at(O2, "drop", 1, 6.4)
c_rep = at(O2, "Repeat", 1, 8.0)
c_list = at(O2, "Eight", 1, 9.8)
ct = [c_take, c_rep + 0.1, c_rep + 0.8, c_rep + 1.5]
left = ["1038", "103", "10", "1", "0"]
cutd = [8, 3, 0, 1]
assert [int(c) for c in reversed("1038")] == cutd
cu = [
    txt(180, 24, "the sum, still to cut", 13, MUT, cls="fade", d=0.2),
    panel(y=36, h=62, d=0.3, x=96, w=168),
    swap_text(180, 80, left, [0.4, c_drop] + [t + 0.5 for t in ct[1:]], fs=34, fills=[LW, LW, LW, LW, MUT]),
    txt(8, 162, "answer chain", 13, MUT, anchor="start", cls="fade", d=c_take),
]
for k, v in enumerate(cutd):
    if k:
        cu.append(cls_g(arrow_between(XS[k - 1], XS[k], 196, LIME), "fade", ct[k] + 0.4))
    cu.append(token(180 + 18, 68, XS[k], 196, v, ct[k], r=NR, fill=WHITE, fs=15))
cu.append(cls_g(harrow(XS[3] + NR + 3, XS[4] - 16, 196, LIME) + none_txt(XS[4], 196), "fade", ct[3] + 0.8))
cu.append(panel(y=228, h=40, d=0.3))
cu.append(swap_text(180, 254, ["last digit becomes a node", "then drop that digit", "repeat until nothing is left", "8, 3, 0, 1 ✓"],
                    [c_take, c_drop, c_rep, c_list], fs=15, final_fill=LIME))
figs["Cut"] = "\n".join(cu)

# ---------- The cost of the detour ----------
CO = "It works here, but it takes a detour."
k_py = at(CO, "Python", 1, 3.2)
k_right = at(CO, "right", 1, 5.6)
k_sixty = at(CO, "signed", 1, 7.0)
k_hund = at(CO, "Our", 1, 11.0)
k_trip = at(CO, "round", 1, 13.6)
k_glue = at(CO, "glue", 1, 15.0)
k_pull = at(CO, "pull", 1, 17.0)
W64 = 328 * len(str(2 ** 63 - 1)) / 100
figs["Detour"] = "\n".join([
    f'<g class="pop" style="--d:{k_right:.2f}s"><rect x="40" y="8" width="280" height="32" rx="16" fill="{LIME}"/>'
    f'<text x="180" y="29" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Python: right answer ✓</text></g>',
    txt(16, 66, "a signed 64-bit integer holds", 13, MUT, anchor="start", cls="fade", d=k_sixty),
    f'<rect class="grow" style="--d:{k_sixty + 0.2:.2f}s" x="16" y="74" width="{W64:.1f}" height="18" rx="5" fill="{CORAL}"/>',
    bold(16 + W64 + 10, 88, "19 digits", 14, CORAL, anchor="start", cls="fade", d=k_sixty + 0.9),
    txt(16, 116, "our numbers can have", 13, MUT, anchor="start", cls="fade", d=k_hund),
    f'<rect class="grow" style="--d:{k_hund + 0.2:.2f}s" x="16" y="124" width="328" height="18" rx="5" fill="{LW}"/>',
    bold(344, 158, "100 digits", 14, LW, anchor="end", cls="fade", d=k_hund + 0.9),
    cls_g(f'<rect x="8" y="186" width="82" height="48" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(49, 215, "digits", 14, LW), "pop", k_trip),
    cls_g(harrow(94, 122, 210, CORAL), "fade", k_glue),
    cls_g(bold(108, 254, "glue", 13, CORAL), "fade", k_glue),
    cls_g(f'<rect x="126" y="186" width="108" height="48" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>' + bold(180, 215, "big number", 14, LW), "pop", k_glue + 0.4),
    cls_g(harrow(238, 266, 210, CORAL), "fade", k_pull),
    cls_g(bold(252, 254, "pull apart", 13, CORAL), "fade", k_pull),
    cls_g(f'<rect x="270" y="186" width="82" height="48" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(311, 215, "digits", 14, LW), "pop", k_pull + 0.4),
    caption("A round trip, only to come back to digits.", k_pull + 1.0, y=284, color=MUT),
])

# ---------- The key idea: one column at a time, with a carry ----------
KI = "Add one digit at a time, and carry."
i_paper = at(KI, "paper", 1, 3.4)
i_both = at(KI, "Both", 1, 6.4)
i_add = at(KI, "Add", 2, 10.0)
i_write = at(KI, "Write", 1, 12.6)
i_carry = at(KI, "carry", 3, 14.6)
assert trace_add([7, 3], [5, 4]) == [(7, 5, 0, 12, 2, 1), (3, 4, 1, 8, 8, 0)]
KX0, KX1 = 118, 228
KY1, KY2, KYS, KYA = 76, 128, 178, 232
ki = [
    f'<g class="pop" style="--d:{i_paper:.2f}s"><rect x="70" y="6" width="220" height="32" rx="16" fill="{LIME}"/>'
    f'<text x="180" y="27" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">the paper method</text></g>',
    txt(8, KY1 + 5, "list1", 13, MUT, anchor="start"),
    txt(8, KY2 + 5, "list2", 13, MUT, anchor="start"),
    txt(8, KYA + 5, "answer", 13, MUT, anchor="start"),
    cls_g(f'<rect x="{KX0 - 28}" y="{KY1 - 24}" width="56" height="{KY2 - KY1 + 48}" rx="16" fill="{P}" stroke="{LIME}" stroke-width="2"/>', "fade", i_both),
    harrow(KX0 + NR + 3, KX1 - NR - 3, KY1), harrow(KX0 + NR + 3, KX1 - NR - 3, KY2),
    harrow(KX1 + NR + 3, 312, KY1), harrow(KX1 + NR + 3, 312, KY2),
    none_txt(330, KY1), none_txt(330, KY2),
    node(KX0, KY1, 7, C1, G), node(KX0, KY2, 5, C2, G), node(KX1, KY1, 3, C1, G), node(KX1, KY2, 4, C2, G),
    mono(KX0, KYS + 6, "7+5=12", 16, LW, cls="pop", d=i_add),
    anode(KX0, KYA, 2, cls="pop", d=i_write),
    cls_g(f'<path d="M{KX0 + 32} 112 H{KX1 - 27}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
          f'<path d="M{KX1 - 20} 112 l-10 -6 v12 z" fill="{LIME}"/>' + bold((KX0 + KX1) / 2 + 3, 104, "carry 1", 13, LIME), "fade", i_carry),
    mono(KX1, KYS + 6, "3+4+1=8", 16, LIME, cls="pop", d=i_carry + 0.8),
    cls_g(arrow_between(KX0, KX1, KYA, LIME), "fade", i_carry + 1.2),
    anode(KX1, KYA, 8, cls="pop", d=i_carry + 1.4),
    caption("37 + 45 = 82", i_carry + 2.0, y=284),
]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: the carry is never more than one ----------
WH = "The carry is never more than one."
h_big = at(WH, "biggest", 1, 3.0)
h_nine = at(WH, "nine", 2, 4.6)
h_one = at(WH, "one", 2, 6.0)
h_19 = at(WH, "nineteen", 1, 7.4)
h_so = at(WH, "So", 1, 8.6)
h_later = at(WH, "later", 1, 12.8)
assert 9 + 9 + 1 == 19
BX, CW = 8, 344 / 19


def blocks(a, b, color, t):
    return "".join(f'<rect class="pop" style="--d:{t + 0.05 * (i - a):.2f}s" x="{BX + i * CW + 1.5:.1f}" y="52" width="{CW - 3:.1f}" height="34" rx="3" fill="{color}"/>' for i in range(a, b))


wy = [
    bold(180, 26, "the biggest column", 15, LW, cls="fade", d=h_big),
    blocks(0, 9, C1, h_big + 0.3), blocks(9, 18, C2, h_nine), blocks(18, 19, CORAL, h_one),
    bold(BX + 4.5 * CW, 108, "9", 15, C1, cls="fade", d=h_big + 0.5),
    bold(BX + 13.5 * CW, 108, "+ 9", 15, C2, cls="fade", d=h_nine),
    bold(BX + 18.5 * CW - 4, 108, "+1", 14, CORAL, cls="fade", d=h_one),
    cls_g(f'<path d="M{BX} 118 v8 H{BX + 10 * CW - 3:.1f} v-8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
          f'<path d="M{BX + 10 * CW + 3:.1f} 118 v8 H{BX + 19 * CW:.1f} v-8" fill="none" stroke="{LW}" stroke-width="2.5"/>', "fade", h_so),
    bold(BX + 5 * CW, 148, "ten: carry 1", 14, LIME, cls="fade", d=h_so + 0.2),
    bold(BX + 14.5 * CW, 148, "write 9", 14, LW, cls="fade", d=h_so + 0.6),
    mono(180, 184, "19 at most", 20, LIME, cls="pop", d=h_19),
    txt(8, 214, "digits already written", 13, MUT, anchor="start", cls="fade", d=h_later - 0.4),
    *[anode(XS[k], 240, v, cls="pop", d=h_later - 0.2 + 0.2 * k) for k, v in enumerate([8, 3])],
    cls_g(arrow_between(XS[0], XS[1], 240, LIME), "fade", h_later),
    bold(XS[1] + 34, 245, "never change ✓", 14, LIME, anchor="start", cls="pop", d=h_later + 0.6),
    caption("Each column passes on 0 or 1.", h_later + 1.0, y=284, color=MUT),
]
figs["SmallCarry"] = "\n".join(wy)

# ---------- A placeholder first: dummy and tail ----------
DM = "Start with a placeholder node."
d_first = at(DM, "first", 1, 2.5)
d_dummy = at(DM, "dummy", 1, 6.0)
d_tail = at(DM, "tail", 1, 8.0)
d_links = at(DM, "Link", 2, 9.8)
d_end = at(DM, "end", 1, 12.0)
DY = 100
DX = [44, 112, 168, 224]
dm = [
    cls_g(f'<rect x="{DX[0] - 28}" y="{DY - 18}" width="56" height="36" rx="8" fill="{P}" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>'
          + txt(DX[0], DY + 5, "dummy", 13, LW, extra=' font-weight="600"'), "pop", d_dummy),
    cls_g(walk(dn_ptr(DX[3], "tail", LIME, y=DY, r=18), [(DX[0], DY), (DX[1], DY), (DX[2], DY), (DX[3], DY)],
               [d_links + 0.4, d_links + 1.1, d_links + 1.8]), "fade", d_tail),
    cls_g(harrow(DX[0] + 32, DX[1] - NR - 3, DY, LIME) + anode(DX[1], DY, 8), "pop", d_links),
    cls_g(arrow_between(DX[1], DX[2], DY, LIME) + anode(DX[2], DY, 3), "pop", d_links + 0.7),
    cls_g(arrow_between(DX[2], DX[3], DY, LIME) + anode(DX[3], DY, 0), "pop", d_links + 1.4),
    cls_g(f'<path d="M{DX[0] + 6} {DY - 30} V{DY - 52} H{DX[1]} V{DY - 24}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
          + f'<path d="M{DX[1]} {DY - 22} l-6 -9 h12 z" fill="{LIME}"/>'
          + bold(DX[1] + 64, DY - 58, "dummy.next", 14, LIME, anchor="start"), "fade", d_end),
    panel(y=196, h=76, d=0.3, x=8, w=344),
    swap_text(180, 226, ["the first digit needs a node before it", "so start from a placeholder"], [0.4, d_dummy], fs=15, fills=[LW, LW]),
    swap_text(180, 256, [" ", "the answer is dummy.next ✓"], [0.4, d_end], fs=16, fills=[LW, LIME]),
]
figs["Dummy"] = "\n".join(dm)

# ---------- The walk, two cards ----------
W1, W2 = [2, 8, 9], [6, 5]
STEPS = trace_add(W1, W2)
assert STEPS == [(2, 6, 0, 8, 8, 0), (8, 5, 0, 13, 3, 1), (9, None, 1, 10, 0, 1), (None, None, 1, 1, 1, 0)]
YA, YB, YS, YM = 42, 92, 141, 190
DUMX = 30


def frame():
    """The two input chains and the empty answer row."""
    out = [txt(8, YA + 5, "list1", 13, MUT, anchor="start"), txt(8, YB + 5, "list2", 13, MUT, anchor="start")]
    for vals, y, col in ((W1, YA, C1), (W2, YB, C2)):
        out.append(chain(XS[:len(vals) + 1], y, vals, [col] * len(vals), none=False))
        out.append(harrow(XS[len(vals) - 1] + NR + 3, XS[len(vals)] - 16, y, MUT))
    out.append(f'<rect x="{DUMX - 25}" y="{YM - 16}" width="50" height="32" rx="8" fill="{P}" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>')
    out.append(txt(DUMX, YM + 4, "dummy", 12, LW, extra=' font-weight="600"'))
    out.append(f'<rect x="8" y="{YS - 21}" width="262" height="34" rx="10" fill="{P}"/>')
    out.append(f'<rect x="278" y="{YS - 21}" width="74" height="34" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
    out.append(txt(302, YS + 1, "carry", 13, MUT))
    return out


def column(path, times, d=0.3):
    """The dashed box around the column being added."""
    x = path[-1]
    box = f'<rect x="{x - 23}" y="{YA - 23}" width="46" height="{YB - YA + 46}" rx="14" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
    return cls_g(walk(box, [(p, 0) for p in path], times), "fade", d)


def linked(k, t):
    """Answer node k appears at t, linked from the one before."""
    arr = harrow(DUMX + 29, XS[0] - NR - 3, YM, LIME) if k == 0 else arrow_between(XS[k - 1], XS[k], YM, LIME)
    if t is None:
        return arr + anode(XS[k], YM, STEPS[k][4])
    return cls_g(arr, "fade", t) + anode(XS[k], YM, STEPS[k][4], cls="pop", d=t + 0.1)


def missing(x, y, t):
    """None turns into a dashed zero."""
    return (f'<g class="out" style="--d:{t:.2f}s">{none_txt(x, y)}</g>' + ghost(x, y, cls="pop", d=t + 0.05))


# walk 1: two columns
A = "Two columns, one carry."
a_start = at(A, "Start", 1, 2.0)
a_two = at(A, "Two", 2, 3.6)
a_w1 = at(A, "Write", 1, 5.6)
a_next = at(A, "Next", 1, 7.4)
a_13 = at(A, "thirteen", 1, 9.4)
a_w2 = at(A, "Write", 2, 10.6)
a_c1 = at(A, "carry", 4, 11.6)
w = frame()
w += [none_txt(XS[3], YA), none_txt(XS[2], YB)]
w.append(column([XS[0], XS[1]], [a_next], d=a_two - 0.3))
w.append(linked(0, a_w1))
w.append(linked(1, a_w2))
w.append(cls_g(walk(dn_ptr(XS[1], "tail", LIME, y=YM), [(DUMX, YM), (XS[0], YM), (XS[1], YM)], [a_w1 + 0.4, a_w2 + 0.4]), "fade", 0.4))
w.append(swap_text(139, YS + 3, ["digit + digit + carry", "2 + 6 + 0 = 8", "8 + 5 + 0 = 13"], [0.4, a_two, a_next + 0.5], fs=17, code=True, fills=[MUT, LW, LW]))
w.append(swap_text(334, YS + 3, ["0", "0", "1"], [a_start, a_w1 + 0.3, a_c1], fs=20, fills=[LW, LW, LIME]))
w.append(panel(y=244, h=40, d=0.3))
w.append(swap_text(180, 270, ["start with carry 0", "2 and 6 make 8", "write 8, carry 0", "next column", "8 and 5 make 13", "write 3, carry 1 ✓"],
                   [0.4, a_two, a_w1, a_next, a_13, a_w2], fs=15, final_fill=LIME))
figs["WalkColumns"] = "\n".join(w)

# walk 2: a chain ends, then only the carry is left
B = "A chain ends, but the sum goes on."
b_two = at(B, "List", 1, 2.6)
b_zero = at(B, "zero", 1, 4.6)
b_nine = at(B, "Nine", 1, 5.4)
b_ten = at(B, "ten", 1, 7.2)
b_write = at(B, "Write", 1, 8.0)
b_now = at(B, "Now", 1, 10.0)
b_still = at(B, "still", 1, 11.8)
b_make = at(B, "make", 1, 13.2)
b_read = at(B, "Backwards", 1, 14.8)
b_thou = at(B, "thousand", 1, 16.0)
w = frame()
w.append(missing(XS[2], YB, b_zero))
w.append(missing(XS[3], YA, b_now + 0.4))
w.append(ghost(XS[3], YB, cls="pop", d=b_now + 0.6))
w.append(column([XS[2], XS[3]], [b_now], d=0.4))
w += [linked(0, None), linked(1, None), linked(2, b_write), linked(3, b_make)]
w.append(cls_g(harrow(XS[3] + NR + 3, XS[4] - 16, YM, LIME) + none_txt(XS[4], YM), "fade", b_make + 0.9))
w.append(cls_g(walk(dn_ptr(XS[3], "tail", LIME, y=YM), [(XS[1], YM), (XS[2], YM), (XS[3], YM)], [b_write + 0.4, b_make + 0.4]), "fade", 0.4))
w.append(swap_text(139, YS + 3, ["digit + digit + carry", "9 + 0 + 1 = 10", "0 + 0 + 1 = 1"], [0.4, b_nine, b_now + 0.9], fs=17, code=True, fills=[MUT, LW, LW]))
w.append(swap_text(334, YS + 3, ["1", "1", "0"], [0.4, b_write + 0.3, b_make + 0.5], fs=20, fills=[LIME, LIME, LW]))
w.append(panel(y=244, h=40, d=0.3))
w.append(swap_text(180, 270, ["list two is out of digits", "no node counts as 0", "write 0, carry 1", "both empty, carry still 1", "one more node: 1", "8, 3, 0, 1 reads 1038 ✓"],
                   [b_two, b_zero, b_write, b_now, b_make, b_read], fs=15, final_fill=LIME))
figs["WalkEnd"] = "\n".join(w)

# ---------- The code: must match solution.py add_two_numbers exactly ----------
CD = "Loop while there is a digit or a carry."
m_make = at(CD, "Make", 1, 3.0)
m_loop = at(CD, "Loop", 2, 5.4)
m_take = at(CD, "Take", 1, 8.8)
m_add = at(CD, "Add", 1, 10.8)
m_write = at(CD, "Write", 1, 12.0)
m_step = at(CD, "step", 1, 14.8)
CODE = [
    (0, [("def ", K), ("add_two_numbers(l1, l2):", W)]),
    (1, [("dummy = tail = ListNode(0)", W)]),
    (1, [("carry = 0", W)]),
    (1, [("while ", K), ("l1 ", W), ("or ", K), ("l2 ", W), ("or ", K), ("carry:", W)]),
    (2, [("a = l1.val ", W), ("if ", K), ("l1 ", W), ("else ", K), ("0", W)]),
    (2, [("b = l2.val ", W), ("if ", K), ("l2 ", W), ("else ", K), ("0", W)]),
    (2, [("total = a + b + carry", LIME)]),
    (2, [("tail.next = ListNode(total % 10)", LIME)]),
    (2, [("tail = tail.next", W)]),
    (2, [("carry = total // 10", LIME)]),
    (2, [("l1 = l1.next ", W), ("if ", K), ("l1 ", W), ("else ", K), ("None", W)]),
    (2, [("l2 = l2.next ", W), ("if ", K), ("l2 ", W), ("else ", K), ("None", W)]),
    (1, [("return ", K), ("dummy.next", W)]),
]
CY0, LH = 6, 19


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 14
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


bars = [bar(1, 2, m_make, m_loop - 0.05), bar(3, 3, m_loop, m_take - 0.05), bar(4, 5, m_take, m_add - 0.05),
        bar(6, 6, m_add, m_write - 0.05), bar(7, 9, m_write, m_step - 0.05), bar(10, 11, m_step)]
figs["Code"] = code_window(CODE, y0=CY0, lh=LH, under=bars, h=len(CODE) * LH + 36, d0=0.2)

# ---------- The cost ----------
CS = "One pass, and one tiny number to remember."
z_once = at(CS, "once", 1, 4.0)
z_101 = at(CS, "one", 3, 6.0)
z_old = at(CS, "old", 1, 10.0)
z_new = at(CS, "column", 1, 14.0)
z_carry = at(CS, "carry", 1, 17.0)
assert len(str(2 * (10 ** 100 - 1))) == 101 and len(str(9 + 9 + 1)) == 2
big = 328
small = big * 2 / 101
figs["Cost"] = "\n".join([
    bold(180, 24, "two chains of 100 nodes", 15, LW, cls="fade", d=0.3),
    cls_g(f'<rect x="16" y="40" width="328" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          + bold(180, 68, "at most 101 turns of the loop", 16, LIME), "pop", z_101),
    txt(16, 118, "longest number held: convert, add, cut", 13, MUT, anchor="start", cls="fade", d=z_old),
    f'<rect class="grow" style="--d:{z_old + 0.2:.2f}s" x="16" y="126" width="{big}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 168, "101 digits", 14, CORAL, anchor="end", cls="fade", d=z_old + 0.9),
    txt(16, 196, "longest number held: column by column", 13, MUT, anchor="start", cls="fade", d=z_new),
    f'<rect class="grow" style="--d:{z_new + 0.2:.2f}s" x="16" y="204" width="{small:.1f}" height="22" rx="3" fill="{LIME}"/>',
    bold(16 + small + 10, 221, "2 digits: 19", 14, LIME, anchor="start", cls="fade", d=z_new + 0.7),
    cls_g(bold(180, 256, "extra to remember: carry, 0 or 1", 15, LW), "fade", z_carry),
    txt(344, 290, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=z_new + 1.2),
])

# ---------- Watch out: the last carry ----------
WO = "Do not forget the last carry."
y_five = at(WO, "Five", 1, 2.4)
y_two = at(WO, "two", 1, 4.4)
y_stop = at(WO, "stops", 1, 6.4)
y_lost = at(WO, "lost", 1, 8.2)
y_zero = at(WO, "zero", 1, 9.6)
y_keep = at(WO, "Keep", 1, 10.8)
assert trace_add([5], [5]) == [(5, 5, 0, 10, 0, 1), (None, None, 1, 1, 1, 0)]
wo = [
    mono(180, 30, "[5] + [5]", 22, LW, cls="pop", d=y_five),
    mono(180, 58, "5 + 5 = 10: two digits", 15, MUT, d=y_two),
    f'<g class="up" style="--d:{y_stop - 0.3:.2f}s"><rect x="8" y="74" width="344" height="92" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/></g>',
    mono(20, 98, "while l1 or l2:", 15, CORAL, anchor="start", d=y_stop),
    anode(60, 132, 0, cls="pop", d=y_stop + 0.4),
    cls_g(f'<g class="gone" style="--d:{y_lost:.2f}s"><circle cx="150" cy="132" r="15" fill="{CORAL}"/>'
          f'<text x="150" y="137" text-anchor="middle" font-size="15" font-weight="600" fill="{INK}">1</text></g>', "fade", y_stop + 0.8),
    bold(172, 137, "carry lost", 13, CORAL, anchor="start", cls="fade", d=y_lost),
    bold(340, 98, "returns [0] ✗", 14, CORAL, anchor="end", cls="pop", d=y_zero),
    f'<g class="up" style="--d:{y_keep - 0.2:.2f}s"><rect x="8" y="180" width="344" height="92" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/></g>',
    mono(20, 204, "while l1 or l2 or carry:", 15, LIME, anchor="start", d=y_keep),
    anode(60, 238, 0, cls="pop", d=y_keep + 0.4),
    cls_g(arrow_between(60, 112, 238, LIME), "fade", y_keep + 0.9),
    anode(112, 238, 1, cls="pop", d=y_keep + 1.0),
    bold(340, 243, "returns [0, 1] ✓", 14, LIME, anchor="end", cls="pop", d=y_keep + 1.5),
]
figs["LastCarry"] = "\n".join(wo)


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


assert shown(CODE) == block("add_two_numbers"), (shown(CODE), block("add_two_numbers"))

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
