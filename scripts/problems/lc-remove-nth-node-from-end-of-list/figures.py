"""Generate the lc-remove-nth-node-from-end-of-list short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-remove-nth-node-from-end-of-list/figures.py src/components/shorts/figures/lc-remove-nth-node-from-end-of-list
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Index 0 is the spare node, nodes are 1 to size, and the index after the last node is the end (None).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import gap_trace, two_pass_trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-remove-nth-node-from-end-of-list"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
VALS = [14, 38, 25, 91, 47, 63]   # the short's example, n = 3
N = 3
SIZE = len(VALS)
CUT = SIZE - N + 1                # position of the node to cut: 4 (value 91)
assert VALS[CUT - 1] == 91 and VALS[CUT - 2] == 25
GAP = gap_trace(SIZE, N)
TWO = two_pass_trace(SIZE, N)
assert GAP["head_start"][-1] == (3, 0) and GAP["together"] == [(4, 1), (5, 2), (6, 3)] and GAP["target"] == CUT
assert TWO["stop"] == 3 and TWO["target"] == CUT

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:
        return default
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def caption(text, d, y=270, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code"' if cls else ' class="code"'
    st = f' style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, groups=()):
    """lines: list of (indent_level, [(text, color), ...]). groups: (rows, start, end or None) highlight bands."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for rows, t0, t1 in groups:
        for i in rows:
            y = y0 + 44 + i * lh
            band = f'<rect class="fade" style="--d:{t0:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            out.append(g("out", t1, band) if t1 else band)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "while", "if", "else", "return"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|while|if|else|return)\b)", line.strip()):
        if tok:
            spans.append((tok, LIME if tok in KW else LW))
    return ind, spans


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


# ---------- a linked list drawn as nodes and arrows ----------
class Lst:
    def __init__(self, xs, y, vals, r=13):
        """xs: x of every index (the last one is the None slot). vals: value per node index (index 0 may be the spare)."""
        self.xs, self.y, self.vals, self.r = xs, y, vals, r
        self.end = len(xs) - 1

    def x(self, i):
        return self.xs[i]

    def node(self, i, fill=LW, ink=G, stroke=None, op=None):
        x, y, r = self.x(i), self.y, self.r
        s = f' stroke="{stroke}" stroke-width="3"' if stroke else ""
        o = f' fill-opacity="{op}"' if op is not None else ""
        return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"{o}{s}/>'
                f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{esc(str(self.vals[i]))}</text>')

    def spare(self, color=LIME):
        x, y, r = self.x(0), self.y, self.r
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{P}" stroke="{color}" stroke-width="2.5" stroke-dasharray="4 3"/>'

    def none(self, color=MUT):
        return txt(self.x(self.end), self.y + 4, "None", 12, color, extra=' class="code"')

    def link(self, a, b, color=MUT, w=2.5):
        x0, x1 = self.x(a), self.x(b)
        gap = self.r + 3 if b != self.end else self.r + 3
        if b == self.end:
            x1 -= 17
        else:
            x1 -= self.r + 3
        x0 += self.r + 3
        bx = x1 - 7
        y = self.y
        return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
                f'<path d="M{x1:g} {y:g} L{bx:g} {y - 5:g} L{bx:g} {y + 5:g} z" fill="{color}"/>')

    def arch(self, a, b, color=LIME, d=0.0, lift=44):
        """The bypass arrow that skips the nodes between a and b: draws, then its head fades in."""
        x0, x1 = self.x(a), self.x(b)
        y0 = self.y - self.r - 2
        cx, cy = (x0 + x1) / 2, y0 - lift
        dx, dy = x1 - cx, y0 - cy
        n = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / n, dy / n
        bx, by = x1 - 9 * ux, y0 - 9 * uy
        px, py = -uy, ux
        head = f'<path d="M{x1:g} {y0:g} L{bx + 5 * px:.1f} {by + 5 * py:.1f} L{bx - 5 * px:.1f} {by - 5 * py:.1f} z" fill="{color}"/>'
        path = (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x0:g} {y0:g} Q{cx:g} {cy:g} {x1 - 4 * ux:g} {y0 - 4 * uy:g}" '
                f'fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="1"/>')
        return path + g("fade", d + 0.45, head)

    def tag(self, i, s, dy=None, fill=MUT, fs=13, above=False):
        dy = dy if dy is not None else (-(self.r + 14) if above else self.r + 21)
        return txt(self.x(i), self.y + dy, s, fs, fill, extra=' font-weight="600"')

    def ring(self, i, color=LIME, r=None, w=3):
        r = r or self.r + 5
        return f'<circle cx="{self.x(i):g}" cy="{self.y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def chain(L, idxs, nodes=True, cls="fade", d0=0.2, step=0.1, skip_links=()):
    """All nodes and links of the given indexes, appearing one after another."""
    out = []
    for k, i in enumerate(idxs):
        d = d0 + step * k
        out.append(g(cls, d, L.node(i)))
        nxt = idxs[k + 1] if k + 1 < len(idxs) else None
        if nxt is not None and (i, nxt) not in skip_links:
            out.append(g("fade", d + 0.05, L.link(i, nxt)))
    return out


def front_ptr(x, y, label="front", color=LIME, r=13):
    tip = y - r - 4
    return (f'<path d="M{x:g} {tip} l-7 -11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip - 17}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def back_ptr(x, y, label="back", color=LW, r=13):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-7 11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def gap_bracket(xa, xb, y=52, label="gap = 3", color=LIME):
    return (f'<path d="M{xa:g} {y + 8} V{y} H{xb:g} V{y + 8}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'
            + txt((xa + xb) / 2, y - 10, label, 14, color, extra=' font-weight="600"'))


# two layouts. A: six nodes, no spare (indexes 1 to 6, None is 7). B: spare at 0, six nodes, None is 7.
XA = [0] + [34 + 50 * k for k in range(6)] + [332]
XB = [22 + 45 * k for k in range(7)] + [338]
A_VALS = [None] + VALS
figs = {}
NY = 112   # node row for the marker cards


def listB(y, vals=A_VALS):
    return Lst(XB, y, vals)


# ---------- 1. Cover: the example and its answer ----------
La = Lst(XA, 100, A_VALS, r=15)
out_vals = [None, 14, 38, 25, 47, 63]
Lo = Lst([0] + [34 + 50 * k for k in range(5)] + [284], 200, out_vals, r=15)
cov = [code_txt(180, 30, "n = 3", 18, LW),
       txt(10, 62, "input", 13, MUT, anchor="start", cls="fade", d=0.2),
       txt(10, 162, "output", 13, MUT, anchor="start", cls="fade", d=1.5)]
cov += chain(La, [1, 2, 3, 4, 5, 6], step=0.12)
cov.append(g("fade", 0.9, La.link(6, 7) + La.none()))
cov.append(g("pop", 1.0, La.node(4, CORAL, INK)))
cov.append(g("fade", 1.2, La.tag(4, "third from the end", fill=CORAL)))
cov += chain(Lo, [1, 2, 3, 4, 5], cls="up", d0=1.6, step=0.1)
cov.append(g("fade", 2.1, Lo.link(5, 6) + Lo.none()))
cov.append(caption("One node cut. The rest keep their order.", 2.4, y=262, color=LIME, fs=14))
figs["Cover"] = "\n".join(cov)

# ---------- 2. The problem: count from the end ----------
c = 2
L = Lst(XA, 130, A_VALS, r=15)
t_chain = T(c, "A linked list is a chain")
t_val = T(c, "Each node holds a value")
t_arrow = T(c, "and an arrow to the next one")
t_n = T(c, "Here n is three")
t_1 = T(c, "Sixty three is first")
t_2 = T(c, "forty seven is second")
t_3 = T(c, "and ninety one is third")
t_cut = T(c, "Cut ninety one out")
f2 = chain(L, [1, 2, 3, 4, 5, 6], d0=t_chain, step=0.28)
f2.append(g("fade", t_chain + 1.8, L.link(6, 7) + L.none()))
f2.append(g("out", t_n - 0.1, g("fade", t_val, txt(L.x(1) - 4, 84, "value", 13, LIME, extra=' font-weight="600"') +
            f'<path d="M{L.x(1)} 90 V108" stroke="{LIME}" stroke-width="2"/>')))
f2.append(g("out", t_n - 0.1, g("fade", t_arrow, txt(L.x(2) + 8, 84, "arrow", 13, LIME, extra=' font-weight="600"') +
            f'<path d="M{L.x(2) + 8} 90 L{(L.x(1) + L.x(2)) / 2} 124" stroke="{LIME}" stroke-width="2"/>')))
f2.append(code_txt(180, 34, "n = 3", 20, LW, cls="fade", d=t_n))
f2.append(g("fade", t_1, L.tag(6, "1st", fill=LIME)))
f2.append(g("fade", t_2, L.tag(5, "2nd", fill=LIME)))
f2.append(g("fade", t_3, L.tag(4, "3rd", fill=CORAL)))
f2.append(g("pop", t_cut, L.node(4, CORAL, INK)))
f2.append(caption("Count from the right, starting at one.", t_1 - 0.2, y=262, color=LW, fs=14))
figs["CountBack"] = "\n".join(f2)

# ---------- 3. The problem: cutting a node means skipping it ----------
c = 3
L = Lst(XA, 140, A_VALS, r=15)
t_erase = T(c, "You do not erase")
t_point = T(c, "You make the node before it point past it")
t_job = T(c, "So the job is to reach")
t_here = T(c, "Here that is twenty five")
f3 = chain(L, [1, 2, 3, 4, 5, 6], d0=0.2, step=0.08, skip_links=((3, 4),))
f3.append(g("out", t_point + 0.2, g("fade", 0.4, L.link(3, 4))))
f3.append(g("fade", 0.7, L.link(6, 7) + L.none()))
f3.append(g("out", t_point + 0.2, g("fade", t_erase + 0.3, L.ring(4, CORAL) + txt(L.x(4), 187, "not erased", 14, CORAL, extra=' font-weight="600"'))))
f3.append(L.arch(3, 5, LIME, d=t_point + 0.5, lift=58))
f3.append(g("fade", t_point + 1.6, L.node(4, MID, MUT)))
f3.append(g("fade", t_job + 0.4, f'<path d="M{L.x(3)} {140 + 19} l-7 11 h14 z" fill="{LIME}"/>' + txt(L.x(3), 140 + 19 + 28, "stand here", 14, LIME, extra=' font-weight="600"')))
f3.append(caption("Reach the node before it, then skip.", t_job + 1.2, y=268, color=LW, fs=14))
figs["SkipOver"] = "\n".join(f3)

# ---------- 4. The rules ----------
c = 4
rt = [T(c, "There are one to thirty nodes"), T(c, "and n is never bigger"), T(c, "So speed is not the worry"),
      T(c, "Arrows only point forward"), T(c, "and the length is not stored"), T(c, "And when n equals the length")]
rules = [("1 ≤ size ≤ 30", "a tiny list: speed is no worry", MUT, rt[0], rt[2]),
         ("1 ≤ n ≤ size", "n always names a real node", MUT, rt[1], rt[1] + 1.2),
         ("arrows go forward only", "no way back, no stored length", CORAL, rt[3], rt[4]),
         ("n = size", "the first node is cut", LIME, rt[5], rt[5] + 1.4)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 8 + k * 69
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>' + code_txt(24, y + 26, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 47, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp)

# ---------- 5. Think first: the end is out of sight ----------
c = 5
L = Lst(XA, 130, A_VALS, r=15)
t_start = T(c, "You start at the first node")
t_fwd = T(c, "only walk forward")
t_third = T(c, "Third from the end is the same spot")
t_fourth = T(c, "fourth from the front")
t_but = T(c, "But that only helps")
t_len = T(c, "And nothing tells you the length")
f5 = chain(L, [1, 2, 3, 4, 5, 6], d0=0.1, step=0.06)
f5.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f5.append(g("pop", t_start, f'<path d="M{L.x(1)} {130 - 19} l-7 -11 h14 z" fill="{LIME}"/>' + txt(L.x(1), 130 - 19 - 17, "start", 13, LIME, extra=' font-weight="600"')))
f5.append(g("draw", t_fwd, f'<path pathLength="1" d="M{L.x(1) + 20} 62 H{L.x(6)}" stroke="{LIME}" stroke-width="3" stroke-linecap="round" fill="none" stroke-dasharray="1"/>')
          + g("fade", t_fwd + 0.7, f'<path d="M{L.x(6) + 8} 62 l-9 -6 v12 z" fill="{LIME}"/>') + txt(180, 48, "walk forward only", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_fwd))
f5.append(g("fade", t_third, L.ring(4, CORAL) + L.tag(4, "3rd from the end", dy=38, fill=CORAL)))
f5.append(g("fade", t_fourth, L.tag(4, "4th from the front", dy=-34, fill=LW)))
f5.append(swap_text(180, 238, ["4th from the front = 3rd from the end", "that needs the length", "length = ?"], [t_fourth + 0.4, t_but, t_len], fs=15,
                    fill=LW, final_fill=CORAL))
figs["OutOfSight"] = "\n".join(f5)

# ---------- 6. Think first: a gap stays the same size ----------
c = 6
L = Lst(XA, 132, A_VALS, r=15)
t_put = T(c, "Put one finger on a node")
t_ahead = T(c, "another finger three arrows ahead")
t_s1 = T(c, "Slide both forward one step")
t_still = T(c, "The gap is still three arrows")
t_s2 = T(c, "Slide again")
t_what = T(c, "What could that gap tell you")
f6 = chain(L, [1, 2, 3, 4, 5, 6], d0=0.1, step=0.06)
f6.append(g("fade", 0.5, L.link(6, 7) + L.none()))
STEP = 50
# back finger starts on node 1, front on node 4; two slides take them to nodes 3 and 6
back_final = back_ptr(L.x(3), 132, "back", r=15)
front_final = front_ptr(L.x(6), 132, "front", r=15)
brk_final = gap_bracket(L.x(3), L.x(6), y=52, label="3 arrows")
h1, h2 = t_s1 + 0.5, t_s2 + 0.4
f6.append(g("pop", t_put, walk(back_final, [(h1, -STEP), (h2, -STEP)])))
f6.append(g("pop", t_ahead, walk(front_final, [(h1, -STEP), (h2, -STEP)])))
f6.append(g("fade", t_ahead + 0.5, walk(brk_final, [(h1, -STEP), (h2, -STEP)])))
f6.append(swap_text(180, 236, ["gap = 3", "still 3", "still 3"], [t_ahead + 0.6, t_still - 0.2, t_s2 + 1.0], fs=18, fill=LW, final_fill=LIME))
f6.append(caption("What does a steady gap tell you?", t_what, y=276, color=LW, fs=14))
figs["SameGap"] = "\n".join(f6)

# ---------- 8. The obvious way: count, then walk again ----------
c = 8
L = listB(NY)
t_spare = T(c, "Put a spare node in front")
t_cnt = T(c, "Walk once to count")
t_six = T(c, "There are six nodes")
t_again = T(c, "Walk again from the spare node")
t_steps = T(c, "for six minus three steps")
t_stop = T(c, "You stop on twenty five")
t_cut = T(c, "Cut the node after it")
f8 = chain(L, [1, 2, 3, 4, 5, 6], d0=0.1, step=0.06, skip_links=((3, 4),))
f8.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f8.append(g("fade", t_spare, L.spare() + L.link(0, 1, LIME)))
f8.append(g("fade", t_spare + 0.3, txt(L.x(0), 176, "spare", 13, LIME, extra=' font-weight="600"')))
# pass one: counts appear above the nodes
cg = (t_six - 0.2 - t_cnt - 0.3) / 6
for k in range(6):
    f8.append(g("out", t_again - 0.1, g("pop", t_cnt + 0.3 + cg * k, txt(L.x(k + 1), NY - 24, str(k + 1), 15, LIME, extra=' font-weight="600"'))))
# pass two: the walker steps from the spare node three times
hops = [t_steps - 0.5, t_steps + 0.2, t_steps + 0.9]
f8.append(g("fade", t_again, walk(back_ptr(L.x(3), NY, "walk", LW), [(h, -45) for h in hops])))
f8.append(g("fade", t_stop, L.ring(3, LIME)))
f8.append(swap_text(180, 236, ["count: 1 to 6", "size = 6", "walk 6 − 3 = 3 steps", "stop on 25"], [t_cnt + 0.2, t_six, t_steps - 0.3, t_stop], fs=17, fill=LW, final_fill=LIME))
f8.append(g("out", t_cut + 0.2, g("fade", 0.3, L.link(3, 4))))
f8.append(L.arch(3, 5, LIME, d=t_cut + 0.3))
f8.append(g("fade", t_cut + 0.9, L.node(4, MID, MUT)))
figs["TwoPass"] = "\n".join(f8)

# ---------- 9. The obvious way: two passes over the same nodes ----------
c = 9
NY9 = 92
L = listB(NY9)
t_first = T(c, "the first pass only learns")
t_second = T(c, "The second pass walks over")
t_same = T(c, "the same nodes again")
t_thirty = T(c, "For thirty nodes")
t_59 = T(c, "up to fifty nine steps")
t_can = T(c, "Can we find the spot")
f9 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05)
f9[0] = g("fade", 0.1, L.spare())
f9.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f9.append(txt(L.x(0), NY9 + 34, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
y1, y2 = 150, 196
f9.append(g("draw", t_first, f'<path pathLength="1" d="M{L.x(1) - 10} {y1} H{L.x(6) + 10}" stroke="{LW}" stroke-width="4" stroke-linecap="round" fill="none" stroke-dasharray="1"/>'))
f9.append(txt(180, y1 + 24, "pass 1: counts all six nodes", 14, LW, extra=' font-weight="600"', cls="fade", d=t_first))
f9.append(g("draw", t_second, f'<path pathLength="1" d="M{L.x(0)} {y2} H{L.x(3)}" stroke="{LIME}" stroke-width="4" stroke-linecap="round" fill="none" stroke-dasharray="1"/>'))
f9.append(txt(L.x(1) + 20, y2 + 24, "pass 2: three steps again", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_second))
twice = "".join(L.ring(i, CORAL, w=3) for i in (1, 2, 3))
f9.append(g("fade", t_same, twice + txt((L.x(1) + L.x(3)) / 2, NY9 - 34, "walked twice", 14, CORAL, extra=' font-weight="600"')))
f9.append(swap_text(180, 252, ["30 nodes, n = 1", "30 + 29 = 59 steps"], [t_thirty, t_59], fs=17, fill=LW, final_fill=CORAL))
f9.append(caption("Can one pass do it?", t_can, y=284, color=LIME))
figs["TwoPassCost"] = "\n".join(f9)

# ---------- 10. The key idea: two markers, n apart ----------
c = 10
NY10 = 130
L = listB(NY10)
t_pat = T(c, "This is the two pointers pattern")
t_here = T(c, "Here both pointers start together")
t_gap = T(c, "with a gap of n between them")
t_when = T(c, "When the front one reaches the end")
t_back = T(c, "the back one is n behind it")
S3 = 3 * 45
f10 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05)
f10[0] = g("fade", 0.1, L.spare())
f10.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f10.append(txt(L.x(0), NY10 + 64, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
f10.append(g("up", t_pat, f'<rect x="76" y="6" width="208" height="30" rx="15" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + txt(180, 26, "two pointers · part one", 14, LIME, extra=' font-weight="600"')))
f10.append(g("pop", t_here, walk(front_ptr(L.x(6), NY10), [(t_gap, -S3), (t_when, -S3)])))
f10.append(g("pop", t_here, walk(back_ptr(L.x(3), NY10), [(t_when, -S3)])))
f10.append(g("fade", t_gap + 0.5, walk(gap_bracket(L.x(3), L.x(6), y=72, label="gap n"), [(t_when, -S3)])))
f10.append(swap_text(180, 246, ["both start on the spare", "front runs n ahead", "front reaches the end", "back is n behind it"],
                     [t_here + 0.3, t_gap, t_when, t_back], fs=16, fill=LW, final_fill=LIME))
figs["KeyIdea"] = "\n".join(f10)

# ---------- 11. The walk: the front marker runs ahead ----------
c = 11
NY11 = 130
L = listB(NY11)
t_both = T(c, "Both markers start on the spare node")
t_move = T(c, "Move the front marker forward n steps")
t_one = T(c, "One")
t_two = T(c, "two")
t_three = T(c, "three")
t_wait = T(c, "The back marker waits")
t_now = T(c, "Now the gap is three arrows")
f11 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05)
f11[0] = g("fade", 0.1, L.spare())
f11.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f11.append(txt(L.x(0), NY11 + 64, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
hh = [t_one - 0.15, t_two - 0.15, t_three - 0.15]
f11.append(g("pop", t_both, walk(front_ptr(L.x(3), NY11), [(h, -45) for h in hh])))
f11.append(g("pop", t_both + 0.2, back_ptr(L.x(0), NY11)))
f11.append(g("fade", t_now, gap_bracket(L.x(0), L.x(3), y=72, label="gap = 3")))
f11.append(swap_text(180, 246, ["n = 3", "1 of 3 steps", "2 of 3 steps", "3 of 3 steps", "back waits on the spare"],
                     [t_move + 0.3, t_one, t_two, t_three, t_wait], fs=17, fill=LW, final_fill=LIME))
figs["HeadStart"] = "\n".join(f11)

# ---------- 12. The walk: both move, then the cut ----------
c = 12
NY12 = 130
L = listB(NY12)
t_mv = T(c, "Move both markers together")
t_gs = T(c, "The gap stays three")
t_stp = T(c, "Stop when the front marker")
t_lastn = T(c, "on the last node")
t_bk = T(c, "The back marker is on twenty five")
t_skip = T(c, "Its arrow skips ninety one")
t_ct = T(c, "and the node is cut")
hm = [t_mv + 0.3, t_mv + 1.4, t_mv + 2.5]
f12 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05, skip_links=((3, 4),))
f12[0] = g("fade", 0.1, L.spare())
f12.append(g("out", t_skip + 0.1, g("fade", 0.4, L.link(3, 4))))
f12.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f12.append(txt(L.x(0), NY12 + 64, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
f12.append(g("fade", 0.3, walk(front_ptr(L.x(6), NY12), [(h, -45) for h in hm])))
f12.append(g("fade", 0.3, walk(back_ptr(L.x(3), NY12), [(h, -45) for h in hm])))
f12.append(g("fade", 0.3, walk(gap_bracket(L.x(3), L.x(6), y=72, label="gap = 3"), [(h, -45) for h in hm])))
f12.append(g("fade", t_lastn, L.ring(6, LIME)))
f12.append(g("fade", t_bk + 0.3, L.ring(3, LIME)))
f12.append(L.arch(3, 5, LIME, d=t_skip + 0.2, lift=40))
f12.append(g("fade", t_ct, L.node(4, MID, MUT)))
f12.append(swap_text(180, 246, ["move both together", "the gap stays 3", "front on the last node: stop", "back is on 25", "skip the node after back", "14, 38, 25, 47, 63"],
                     [t_mv, t_gs - 0.1, t_stp, t_bk, t_skip - 0.2, t_ct], fs=16, fill=LW, final_fill=LIME))
figs["Together"] = "\n".join(f12)

# ---------- 13. Why it works: the gap does the counting ----------
c = 13
NY13 = 112
L = listB(NY13)
t_l = T(c, "The last node is first from the end")
t_3 = T(c, "three arrows behind it")
t_4 = T(c, "fourth from the end")
t_b = T(c, "That is the node just before the third")
t_x = T(c, "It is exactly the one we need")
f13 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05)
f13[0] = g("fade", 0.1, L.spare())
f13.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f13.append(txt(L.x(0), NY13 + 34, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
f13.append(g("fade", t_l, L.ring(6, LIME) + L.tag(6, "front", dy=-30, fill=LIME)))
f13.append(g("fade", t_l + 0.3, L.tag(6, "1st", dy=40, fill=LIME)))
f13.append(g("fade", t_3 + 0.1, gap_bracket(L.x(3), L.x(6), y=52, label="3 arrows")))
f13.append(g("fade", t_3 + 0.5, L.tag(5, "2nd", dy=40, fill=MUT)))
f13.append(g("fade", t_3 + 1.0, L.tag(4, "3rd", dy=40, fill=CORAL)))
f13.append(g("fade", t_4, L.ring(3, LIME) + L.tag(3, "back", dy=-30, fill=LIME) + L.tag(3, "4th", dy=40, fill=LIME)))
f13.append(g("fade", t_b, L.ring(4, CORAL) + txt(L.x(4) - 4, NY13 + 66, "the node to cut", 13, CORAL, anchor="start", extra=' font-weight="600"')))
f13.append(g("fade", t_x, txt(L.x(3) + 14, NY13 + 66, "stand here", 13, LIME, anchor="end", extra=' font-weight="600"')))
f13.append(swap_text(180, 244, ["front = 1st from the end", "back = 3 arrows behind = 4th", "so back is just before the 3rd"], [t_l, t_4 - 0.4, t_b], fs=15, fill=LW, final_fill=LIME))
figs["GapCounts"] = "\n".join(f13)

# ---------- 14. Why it works: the first node ----------
c = 14
NY14 = 130
L14 = Lst([40, 110, 180, 250, 322], NY14, [None, 52, 17, 80])
t_what = T(c, "What if n equals the length")
t_take = T(c, "Take three nodes")
t_cutth = T(c, "cut the third from the end")
t_first = T(c, "That is the first node")
t_noth = T(c, "and nothing stands before it")
t_does = T(c, "The spare node does")
t_never = T(c, "The back marker never leaves")
t_skips = T(c, "and the spare skips the first node")
L = L14
f14 = chain(L, [1, 2, 3], d0=0.1, step=0.12, skip_links=((1, 2), ))
f14.append(g("out", t_skips + 0.2, g("fade", 0.4, L.link(1, 2))))
f14.append(g("fade", 0.6, L.link(3, 4) + L.none()))
f14.append(g("fade", t_take + 0.2, L.tag(3, "1st", fill=MUT)))
f14.append(g("fade", t_take + 0.7, L.tag(2, "2nd", fill=MUT)))
f14.append(g("fade", t_cutth + 0.4, L.tag(1, "3rd", fill=CORAL) + L.ring(1, CORAL)))
f14.append(g("out", t_skips, g("fade", t_first, txt(L.x(1), NY14 - 30, "first node", 14, CORAL, extra=' font-weight="600"'))))
# nothing stands before it: a question mark in the spare's place, then the spare
f14.append(g("out", t_does - 0.05, g("fade", t_noth, f'<circle cx="{L.x(0)}" cy="{NY14}" r="13" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="4 3"/>'
                                                     + txt(L.x(0), NY14 + 6, "?", 17, CORAL, extra=' font-weight="600"'))))
f14.append(g("fade", t_does, L.spare() + L.link(0, 1, LIME)))
f14.append(g("out", t_skips + 0.2, g("fade", t_does, "")))
f14.append(txt(L.x(0), NY14 + 64, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_does))
hh = [t_never - 0.5, t_never - 0.1, t_never + 0.3]
f14.append(g("pop", t_does + 0.4, walk(front_ptr(L.x(3), NY14), [(h, -70) for h in hh])))
f14.append(g("pop", t_does + 0.6, back_ptr(L.x(0), NY14)))
f14.append(L.arch(0, 2, LIME, d=t_skips + 0.3, lift=48))
f14.append(g("fade", t_skips + 1.0, L.node(1, MID, MUT)))
f14.append(swap_text(180, 250, ["n = 3 = the length", "nothing before the first node", "front takes all 3 steps", "back never leaves the spare", "the spare skips node 52"],
                     [t_what + 0.3, t_noth, t_does + 0.6, t_never + 0.4, t_skips], fs=15, fill=LW, final_fill=LIME))
figs["FirstNode"] = "\n".join(f14)

# ---------- 15. The code ----------
c = 15
src = source_lines("remove_nth_from_end")
assert len(src) == 10, src
t_mk = T(c, "Make a spare node")
t_mvf = T(c, "Move front n steps")
t_whl = T(c, "While front has a next node")
t_sk = T(c, "Then skip the node after back")
t_rt = T(c, "and return what follows")
groups = [((1, 2), t_mk, t_mvf - 0.1), ((3, 4), t_mvf, t_whl - 0.1), ((5, 6, 7), t_whl, t_sk - 0.1), ((8,), t_sk, t_rt - 0.1), ((9,), t_rt, None)]
figs["Code"] = code_window([colorize(l) for l in src], y0=8, fs=14, lh=24, h=272, groups=groups)

# ---------- 16. The cost ----------
c = 16
t_st = T(c, "Both versions take steps")
t_mem = T(c, "and need no extra memory")
t_gain = T(c, "The gain is not speed")
t_one = T(c, "It is one pass")
t_fol = T(c, "That is the follow up")
U = 5.4
f16 = [txt(180, 24, "steps for 30 nodes, n = 1", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
       txt(16, 56, "two passes", 13, MUT, anchor="start", cls="fade", d=t_st),
       f'<rect class="grow" style="--d:{t_st:.2f}s" x="20" y="64" width="{30 * U:g}" height="22" rx="4" fill="{LW}"/>',
       f'<rect class="grow" style="--d:{t_st + 0.5:.2f}s" x="{20 + 30 * U + 3:g}" y="64" width="{29 * U - 3:g}" height="22" rx="4" fill="{MUT}"/>',
       txt(20 + 15 * U, 106, "count 30", 13, LW, cls="fade", d=t_st + 0.6),
       txt(20 + 30 * U + 14.5 * U, 106, "walk 29", 13, MUT, cls="fade", d=t_st + 1.1),
       txt(16, 142, "two markers", 13, MUT, anchor="start", cls="fade", d=t_st + 1.4),
       f'<rect class="grow" style="--d:{t_st + 1.5:.2f}s" x="20" y="150" width="{30 * U:g}" height="22" rx="4" fill="{LIME}"/>',
       f'<rect class="grow" style="--d:{t_st + 2.0:.2f}s" x="{20 + 30 * U + 3:g}" y="150" width="{29 * U - 3:g}" height="22" rx="4" fill="{LIME}" fill-opacity="0.6"/>',
       txt(20 + 15 * U, 192, "front 30", 13, LIME, cls="fade", d=t_st + 2.1),
       txt(20 + 30 * U + 14.5 * U, 192, "back 29", 13, LIME, cls="fade", d=t_st + 2.6),
       txt(344, 126, "59 steps", 14, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=t_st + 1.4),
       txt(344, 212, "59 steps", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_st + 3.0),
       txt(16, 238, "extra memory:  none, none", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_mem),
       swap_text(180, 270, ["same speed", "2 passes → 1 pass"], [t_gain, t_one], fs=18, fill=LW, final_fill=LIME)]
figs["Cost"] = "\n".join(f16)

# ---------- 17. Watch out: stopping one step late ----------
c = 17
NY17 = 112
L = listB(NY17)
t_bug = T(c, "A common bug loops until")
t_fall = T(c, "falls off the end")
t_land = T(c, "Then the back marker lands")
t_np = T(c, "and nothing points back at it")
t_stop = T(c, "Stop while the front marker")
f17 = chain(L, [0, 1, 2, 3, 4, 5, 6], d0=0.1, step=0.05)
f17[0] = g("fade", 0.1, L.spare())
f17.append(g("fade", 0.5, L.link(6, 7) + L.none()))
f17.append(txt(L.x(0), NY17 + 64, "spare", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.4))
hf = t_fall + 0.3
bug = (walk(front_ptr(L.x(7), NY17, "front", CORAL), [(hf, -(L.x(7) - L.x(6)))]) +
       walk(back_ptr(L.x(4), NY17, "back", CORAL), [(hf, -45)]) +
       g("fade", t_land + 0.8, L.ring(4, CORAL)) +
       g("fade", t_np, f'<path d="M{L.x(4) - 6} {NY17 - 38} H{L.x(3) + 10}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4" fill="none"/>'
         f'<path d="M{L.x(3) + 4} {NY17 - 38} l8 -5 v10 z" fill="{CORAL}"/>' + txt((L.x(3) + L.x(4)) / 2 + 2, NY17 - 46, "✗", 16, CORAL, extra=' font-weight="600"')))
f17.append(g("fade", 0.3, g("out", t_stop - 0.1, bug)))
good = front_ptr(L.x(6), NY17, "front") + back_ptr(L.x(3), NY17, "back") + L.ring(3, LIME)
f17.append(g("fade", t_stop + 0.1, good))
f17.append(swap_text(180, 232, ["while front:", "while front.next:"], [t_bug, t_stop], fs=18, fill=CORAL, final_fill=LIME))
f17.append(swap_text(180, 262, ["front falls off, back lands on the cut node", "back stops just before the cut node"], [t_land, t_stop + 0.2], fs=14, fill=CORAL, final_fill=LIME, code=False))
figs["WatchOut"] = "\n".join(f17)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
