"""Generate the lc-valid-parentheses short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-valid-parentheses/figures.py src/components/shorts/figures/lc-valid-parentheses
Walk timings come from the narration's word timings (public/shorts/lc-valid-parentheses/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import cancel_round, trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-valid-parentheses", "audio", "manifest.json")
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
        print("WARNING default timing used:", title, word, n, file=sys.stderr)
    return default

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

CW, GAP = 30, 4
STEP = CW + GAP

def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2

def cxn(i, n, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2

def row(y, vals, states=None, w=CW, gap=GAP, h=40, fs=18):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)  # highlight bars: above the panel, below the code text
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def walk(inner, hops):
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def arc(xa, xb, base, top, d, color=LIME, dash=False, cls="draw"):
    """A bracket-like arc from xa to xb, rising from y=base to y=top."""
    dash_a = f' stroke-dasharray="5 4"' if dash else ""
    return (f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="M{xa:g} {base} V{top + 10} Q{xa:g} {top} {xa + 10:g} {top} '
            f'H{xb - 10:g} Q{xb:g} {top} {xb:g} {top + 10} V{base}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"{dash_a}/>')

def cross(x, y, d, s=7):
    return (f'<g class="pop" style="--d:{d:.2f}s"><path d="M{x - s:g} {y - s:g} l{2 * s} {2 * s} m0 {-2 * s} l{-2 * s} {2 * s}" '
            f'stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/></g>')

figs = {}

# ---------- Cover: two strings and their answers, no technique ----------
CWD, CGAP, CH = 36, 4, 44
cv = [txt(180, 30, "same six brackets, two orders", 13, MUT, cls="fade", d=0.1)]
for (s_, y, ok, d) in [("{[()]}", 46, True, 0.3), ("{[(])}", 150, False, 1.1)]:
    states = ["on"] * 6
    cv.append(f'<g class="up" style="--d:{d:.2f}s">{row(y, s_, states, w=CWD, gap=CGAP, h=CH, fs=22)}</g>')
    cv.append(f'<text class="pop code" style="--d:{d + 0.6:.2f}s" x="180" y="{y + CH + 42}" text-anchor="middle" font-size="26" font-weight="600" '
              f'fill="{LIME if ok else CORAL}">{"true ✓" if ok else "false ✗"}</text>')
figs["Cover"] = "\n".join(cv)

# ---------- The problem: every opener has its own closer, nested ----------
T1 = "Every opener needs its own closer."
S1 = "{[()]}"
t_round = at(T1, "round", 2, default=7.0)
t_square = at(T1, "square", 2, default=8.2)
t_curly = at(T1, "curly", 2, default=9.4)
t_boxes = at(T1, "boxes", default=6.0)
W1, G1 = 40, 6
RY1 = 128
pr = [f'<g class="up" style="--d:.2s">{row(RY1, S1, w=W1, gap=G1, h=48, fs=22)}</g>']
for (a, b, d, top, name) in [(2, 3, t_round, 84, "round"), (1, 4, t_square, 58, "square"), (0, 5, t_curly, 32, "curly")]:
    xa, xb = cxn(a, 6, W1, G1), cxn(b, 6, W1, G1)
    pr.append(arc(xa, xb, RY1 - 6, top, d))
    pr.append(txt(180, top - 6, f"{name} pair", 13, MUT, cls="fade", d=d + 0.3))
t_op, t_cl = at(T1, "opening", default=7.7), at(T1, "closed", default=8.7)
x_a, x_b, x_c, x_d = cxn(0, 6, W1, G1) - 20, cxn(2, 6, W1, G1) + 20, cxn(3, 6, W1, G1) - 20, cxn(5, 6, W1, G1) + 20
pr.append(f'<g class="fade" style="--d:{t_op:.2f}s"><rect x="{x_a:g}" y="{RY1 + 56}" width="{x_b - x_a:g}" height="4" rx="2" fill="{LIME}"/>'
          f'<text x="{(x_a + x_b) / 2:g}" y="{RY1 + 78}" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">openers</text></g>')
pr.append(f'<g class="fade" style="--d:{t_cl:.2f}s"><rect x="{x_c:g}" y="{RY1 + 56}" width="{x_d - x_c:g}" height="4" rx="2" fill="{MUT}"/>'
          f'<text x="{(x_c + x_d) / 2:g}" y="{RY1 + 78}" text-anchor="middle" font-size="13" font-weight="600" fill="{MUT}">closers</text></g>')
pr.append(caption("Each pair sits inside the next.", t_curly + 1.2, y=250))
pr.append(f'<text class="pop code" style="--d:{t_curly + 1.8:.2f}s" x="180" y="284" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">valid ✓</text>')
figs["TheProblem"] = "\n".join(pr)

# ---------- Four ways to fail ----------
T2 = "Four ways a string can fail."
fails = [("wrong kind", "[}", 1, "false", at(T2, "wrong", default=3.0)),
         ("pairs cross", "{[}]", 2, "false", at(T2, "cross", default=5.0)),
         ("left open at the end", "[[]", 0, "false", at(T2, "left", default=7.0)),
         ("closer with nothing open", "{}}", 2, "false", at(T2, "nothing", default=10.0))]
fw = []
for k, (label, s_, bad, verdict, d) in enumerate(fails):
    y = 8 + k * 62
    fw.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="54" rx="10" fill="{P}"/>'
              f'<text x="22" y="{y + 20}" font-size="13" fill="{MUT}">{esc(label)}</text>'
              f'<text x="22" y="{y + 44}" class="code" font-size="18" font-weight="600" fill="{LW}">{esc(s_)}</text>'
              f'<rect x="{22 + 10.8 * bad:.1f}" y="{y + 48}" width="10.8" height="3" rx="1.5" fill="{CORAL}"/>'
              f'<text x="336" y="{y + 44}" text-anchor="end" class="code" font-size="16" font-weight="600" fill="{CORAL}">{verdict} ✗</text></g>')
fw.append(caption("Each one is false.", fails[-1][4] + 1.5, y=284))
figs["WaysToFail"] = "\n".join(fw)

# ---------- The rules ----------
T3 = "Up to ten thousand characters."
rules = [("1 to 10,000 characters", "rereading it again and again adds up", 0.3),
         ("only ( ) [ ] { }", "every character opens or closes", at(T3, "Only", default=5.0)),
         ("three kinds of bracket", "the kind and the order both matter", at(T3, "three", default=9.5))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Aim for one pass.", at(T3, "pass", default=12.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: which open bracket does a closer meet? ----------
T4 = "Which open bracket does a closer meet?"
t_open = at(T4, "open", 2, default=3.0)
t_arrive = at(T4, "arrives", default=6.5)
t_q = at(T4, "Which", 2, default=8.5)
OP = "{[("
XO = 36
th = [txt(110, 70, "all still open", 13, MUT, cls="fade", d=t_open)]
for i, ch in enumerate(OP):
    th.append(cell(XO + i * 52, 100, 44, 52, ch, "on", 24, cls="up", d=0.3 + 0.4 * i))
th.append(f'<g class="fade" style="--d:{t_arrive:.2f}s"><g class="move" style="--d:{t_arrive:.2f}s;--dx:130px">{cell(XO + 3 * 52 + 52, 100, 44, 52, ")", "hit", 24)}</g></g>')
for i in range(3):
    th.append(f'<text class="pop" style="--d:{t_q + 0.35 * i:.2f}s" x="{XO + i * 52 + 22}" y="188" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">?</text>')
th.append(caption("Which of the three can it close?", t_q + 1.4, y=250))
figs["WhichOne"] = "\n".join(th)

# ---------- The obvious way: cancel touching pairs, round after round ----------
T5 = "Cancel the touching pairs, again and again."
S5 = "{[()()]}"
rounds = [S5]
while cancel_round(rounds[-1]) != rounds[-1]:
    rounds.append(cancel_round(rounds[-1]))
assert rounds == ["{[()()]}", "{[]}", "{}", ""]
t_h = [at(T5, "touches", default=3.5), at(T5, "again", 3, default=8.5), at(T5, "three", default=12.5)]
t_r = [at(T5, "Remove", default=5.5), at(T5, "repeat", default=9.8), at(T5, "rounds", default=13.2)]
t_ok = at(T5, "valid", default=15.0)
ob = []
ROWY = [40, 102, 164, 226]
LAB = ["the string", "after round one", "after round two", "after round three"]
PAIR_POS = [(2, 3), (4, 5)], [(1, 2)], [(0, 1)]  # positions of touching pairs inside each row
for k, r in enumerate(rounds):
    y = ROWY[k]
    t_show = 0.2 if k == 0 else t_r[k - 1]
    ob.append(txt(12, y - 6, LAB[k], 13, MUT, anchor="start", cls="fade", d=t_show))
    if r:
        x0 = x0_for(len(r))
        ob.append(f'<g class="{"up" if k else "fade"}" style="--d:{t_show:.2f}s">{row(y, r, h=36, fs=18)}</g>')
        if k < 3:
            for (a, b) in PAIR_POS[k]:
                for i in (a, b):
                    ob.append(cell(x0 + i * STEP, y, CW, 36, r[i], "hit", fs=18, cls="fade", d=t_h[k]))
    else:
        ob.append(f'<text class="pop code" style="--d:{t_show:.2f}s" x="180" y="{y + 26}" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME}">empty</text>')
ob.append(caption("Empty at the end: valid ✓", t_ok, y=290))
figs["CancelWay"] = "\n".join(ob)

# ---------- Cost of the obvious way: a staircase of rounds ----------
T6 = "Each round reads the whole string again."
t_nest = at(T6, "five", default=3.5)
t_one = at(T6, "just", default=8.0)
t_tot = at(T6, "Together", default=12.5)
NB = 10
cs = [txt(180, 26, "5,000 openers, then 5,000 closers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 52, "round 1: all 10,000 characters read", 13, MUT, anchor="start", cls="fade", d=t_nest)]
for k in range(NB):
    w = 328 * (1 - 0.9 * k / (NB - 1))
    cs.append(f'<rect class="grow" style="--d:{t_nest + 0.15 * k:.2f}s" x="16" y="{58 + k * 17}" width="{w:.0f}" height="13" rx="3" fill="{CORAL}"/>')
cs.append(txt(16, 246, "round 5,000: only 2 characters left", 13, MUT, anchor="start", cls="fade", d=t_nest + 1.8))
cs.append(f'<g class="up" style="--d:{t_one:.2f}s"><rect x="196" y="170" width="148" height="46" rx="10" fill="{P}"/>'
          f'<text x="270" y="190" text-anchor="middle" font-size="13" fill="{MUT}">pairs removed per round</text>'
          f'<text x="270" y="209" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">just one</text></g>')
cs.append(txt(344, 158, "about 25 million", 17, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_tot))
cs.append(caption("Brackets that did nothing new, read again.", t_tot + 1.5, y=284, color=MUT))
figs["CancelCost"] = "\n".join(cs)

# ---------- The key idea: a pile, add on top, compare with the top ----------
T7 = "The latest open bracket must close first."
t_pile = at(T7, "pile", default=6.5)
t_on = at(T7, "top", 1, default=8.0)
t_closer = at(T7, "closer", default=10.0)
t_cmp = at(T7, "compare", default=11.0)
t_stack = at(T7, "stack", default=13.0)
PX, PW, SH = 70, 64, 40
base = 246
ki = [txt(PX + PW / 2, 100, "the pile", 13, MUT, cls="fade", d=t_pile),
      f'<rect x="{PX - 10}" y="{base + 2}" width="{PW + 20}" height="4" rx="2" fill="{MID}"/>']
for j, ch in enumerate(OP):
    y = base - (j + 1) * (SH + 4) + 4
    d = t_pile + 0.2 + 0.5 * j
    if j == 2:
        ki.append(f'<g class="out" style="--d:{t_cmp + 1.2:.2f}s"><g class="fade" style="--d:{d:.2f}s"><g class="drop" style="--d:{d:.2f}s">{cell(PX, y, PW, SH, ch, "on", 22)}</g></g></g>')
    else:
        ki.append(f'<g class="fade" style="--d:{d:.2f}s"><g class="drop" style="--d:{d:.2f}s">{cell(PX, y, PW, SH, ch, "on", 22)}</g></g>')
ytop = base - 3 * (SH + 4) + 4
ki.append(f'<g class="out" style="--d:{t_cmp + 1.2:.2f}s"><g class="fade" style="--d:{t_on:.2f}s"><path d="M{PX + PW + 14} {ytop + SH / 2} l12 -8 v16 z" fill="{LIME}"/>'
          f'<text x="{PX + PW + 32}" y="{ytop + SH / 2 + 5}" font-size="13" font-weight="600" fill="{LIME}">top</text></g></g>')
ki.append(f'<g class="out" style="--d:{t_cmp + 1.2:.2f}s"><g class="fade" style="--d:{t_closer:.2f}s"><g class="move" style="--d:{t_closer:.2f}s;--dx:130px">{cell(PX + PW + 100, ytop, 48, SH, ")", "hit", 22)}</g></g></g>')
ki.append(f'<g class="out" style="--d:{t_cmp + 1.2:.2f}s"><g class="pop" style="--d:{t_cmp:.2f}s"><rect x="{PX - 4}" y="{ytop - 4}" width="{PW + 8}" height="{SH + 8}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/></g></g>')
t_mono = at(T7, "monotonic", default=16.5)
ki.append(f'<g class="up" style="--d:{t_mono:.2f}s"><rect x="172" y="150" width="180" height="62" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="262" y="174" text-anchor="middle" font-size="13" fill="{MUT}">Coding Patterns, part 19</text>'
          f'<text x="262" y="196" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">same pile, plus a rule</text></g>')
# a nested row up top while the narration explains the nesting: the pair opened last closes first
t_look, t_last, t_first = at(T7, "Look", default=3.2), at(T7, "last", default=5.8), at(T7, "closes", 1, default=6.8)
x06 = x0_for(6)
ki.append(f'<g class="up" style="--d:{t_look:.2f}s">{row(24, "{[()]}", h=36, fs=18)}</g>')
ki.append(cell(x06 + 2 * STEP, 24, CW, 36, "(", "hit", fs=18, cls="fade", d=t_last))
ki.append(cell(x06 + 3 * STEP, 24, CW, 36, ")", "hit", fs=18, cls="fade", d=t_first))
ki.append(txt(180, 80, "opened last, closes first", 13, LIME, cls="fade", d=t_first + 0.2))
ki.append(caption("Add on top. Compare with the top.", t_stack + 0.5, y=284))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: skipping the top makes pairs cross ----------
T8 = "Only the top can be the partner."
t_w1 = at(T8, "closer", default=3.0)
t_w2 = at(T8, "deeper", default=6.0)
t_w3 = at(T8, "inside", default=9.0)
t_w4 = at(T8, "false", default=13.0)
S8 = "{[}]"
W8, G8 = 48, 8
RY8 = 150
wy = [txt(180, 28, "a closer meets the wrong top", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:.2s">{row(RY8, S8, w=W8, gap=G8, h=50, fs=24)}</g>']
xs = [cxn(i, 4, W8, G8) for i in range(4)]
wy.append(f'<g class="fade" style="--d:{t_w1:.2f}s"><rect x="{xs[1] - 24:g}" y="{RY8 + 56}" width="48" height="4" rx="2" fill="{LIME}"/>'
          f'<text x="{xs[1]:g}" y="{RY8 + 80}" text-anchor="middle" font-size="13" fill="{LIME}">top of pile</text></g>')
wy.append(arc(xs[0], xs[2], RY8 - 6, 62, t_w2, color=CORAL))
wy.append(arc(xs[1], xs[3], RY8 - 6, 96, t_w3, color=CORAL))
t_x = at(T8, "cross", default=14.0)
wy.append(cross(xs[2], 96, t_x))
wy.append(txt(180, 258, "pairs may nest, never cross", 14, MUT, cls="fade", d=t_x + 0.3))
wy.append(caption("A wrong top means false for good.", t_w4 + 0.2, y=286, color=CORAL))
figs["WhyTop"] = "\n".join(wy)

# ---------- Stack walks, driven by solution.trace ----------
SX, SW, SLH = 44, 56, 36
SBASE = 262

def slot_y(j):
    return SBASE - (j + 1) * (SLH + 2) + 2

def build_stack_walk(s, ev_times, status, end, pre_extra=None, arrive=None):
    """ev_times[k]: when event k shows. status[k]: (text, fill). end: (time, text, fill)."""
    events, ok = trace(s)
    n = len(s)
    x0 = x0_for(n)
    WY = 34
    parts = [f'<g class="fade" style="--d:.1s">{row(WY, s, h=40)}</g>',
             txt(SX + SW / 2, 142, "stack", 13, MUT, cls="fade", d=0.2),
             f'<rect x="{SX - 8}" y="{SBASE + 2}" width="{SW + 16}" height="4" rx="2" fill="{MID}"/>',
             f'<rect class="fade" style="--d:.3s" x="124" y="146" width="220" height="116" rx="12" fill="{P}"/>']
    pops = {}
    for k, (kind, i, st, partner) in enumerate(events):
        if kind == "pop":
            pops[partner] = ev_times[k]
    hops = []
    for k, (kind, i, st, partner) in enumerate(events):
        t = ev_times[k]
        if k > 0:
            hops.append(((arrive[k] if arrive and arrive[k] is not None else max(t - 0.45, 0.4)), -STEP))
        if kind == "push":
            depth = len(st) - 1
            cellg = f'<g class="fade" style="--d:{t:.2f}s"><g class="drop" style="--d:{t:.2f}s">{cell(SX, slot_y(depth), SW, SLH, s[i], "on", 20)}</g></g>'
            if i in pops:
                cellg = f'<g class="out" style="--d:{pops[i]:.2f}s">{cellg}</g>'
            parts.append(cellg)
        elif kind == "pop":
            for j in (i, partner):
                parts.append(cell(x0 + j * STEP, WY, CW, 40, s[j], "hit", fs=18, cls="fade", d=t))
        elif kind == "mismatch":
            for j in (i, partner):
                parts.append(f'<g class="fade" style="--d:{t:.2f}s"><g class="shake" style="--d:{t:.2f}s">{cell(x0 + j * STEP, WY, CW, 40, s[j], "bad", fs=18)}</g></g>')
            depth = len(st) - 1
            parts.append(f'<g class="fade" style="--d:{t:.2f}s"><g class="shake" style="--d:{t:.2f}s">{cell(SX, slot_y(depth), SW, SLH, s[partner], "bad", 20)}</g></g>')
    parts.append(walk(ptr_up(x0 + events[-1][1] * STEP + CW / 2, WY + 46, "now"), hops))
    texts = [t for t, _ in status] + [end[1]]
    times = list(ev_times) + [end[0]]
    fills = [f for _, f in status] + [end[2]]
    parts.append(swap_text(234, 210, texts, times, fs=15, fills=fills))
    if pre_extra:
        parts += pre_extra(events, x0, WY)
    return parts, events, ok

T9 = "Push the openers. Pop at each closer."
S9 = "{[()()]}"
c9 = [at(T9, "curly", 1, default=2.5), at(T9, "square", 1, default=3.3), at(T9, "round", 1, default=4.1),
      at(T9, "pop", 2, default=7.5), at(T9, "Push", 3, default=9.5), at(T9, "pop", 3, default=11.0),
      at(T9, "matches", 1, default=13.0), at(T9, "matches", 2, default=15.0)]
st9 = [("push {", LW), ("push [", LW), ("push (", LW), (") meets (: pop", LIME), ("push (", LW), (") meets (: pop", LIME),
       ("] meets [: pop", LIME), ("} meets {: pop", LIME)]
t_end9 = at(T9, "empty", default=17.5)
c9[5] = at(T9, "closer", 3, default=11.0)  # the second pop lands on the word closer
arr9 = [None, None, None, at(T9, "closer", 2, default=5.8), None, at(T9, "next", 2, default=10.4), None, None]
w9, ev9, ok9 = build_stack_walk(S9, c9, st9, (t_end9, "empty: true ✓", LIME), arrive=arr9)
assert ok9 and [e[0] for e in ev9] == ["push", "push", "push", "pop", "push", "pop", "pop", "pop"]
w9.append(caption("Every closer found its partner.", at(T9, "true", default=t_end9 + 1.0) + 0.5, y=290))
figs["Walk"] = "\n".join(w9)

T10 = "A wrong kind on top ends it."
S10 = "[{]}"
c10 = [at(T10, "Square", 3, default=5.7), at(T10, "curly", 2, default=6.3), at(T10, "meets", default=8.6)]
arr10 = [None, None, at(T10, "closing", 2, default=7.8)]
st10 = [("push [", LW), ("push {", LW), ("] vs {: differ ✗", CORAL)]
t_end10 = at(T10, "false", default=9.5)
def extra10(events, x0, WY):
    kind, i, st, partner = events[-1]
    unread = list(range(i + 1, len(S10)))
    t = at(T10, "never", default=12.0)
    out = [f'<g class="fade" style="--d:{t:.2f}s">' + "".join(
        f'<rect x="{x0 + j * STEP}" y="{WY}" width="30" height="40" rx="6" fill="{G}" opacity=".7"/>' for j in unread) + "</g>",
        txt(x0 + unread[0] * STEP + CW / 2, WY - 8, "never read", 13, MUT, cls="fade", d=t)]
    return out
w10, ev10, ok10 = build_stack_walk(S10, c10, st10, (t_end10, "return false", CORAL), extra10, arrive=arr10)
assert not ok10 and [e[0] for e in ev10] == ["push", "push", "mismatch"]
w10.append(caption("False after only three characters.", at(T10, "never", default=12.0) + 1.0, y=290, color=CORAL))
figs["WalkMismatch"] = "\n".join(w10)

# ---------- The code: must match solution.is_valid line for line ----------
CODE = [
    (0, [("def ", K), ("is_valid(s):", W)]),
    (1, [("pairs = ", W), ('{")": "(", "]": "[", "}": "{"}', MUT)]),
    (1, [("stack = []", W)]),
    (1, [("for ", K), ("c ", W), ("in ", K), ("s:", W)]),
    (2, [("if ", K), ("c ", W), ("not in ", K), ("pairs:", W)]),
    (3, [("stack.append(c)", LIME)]),
    (2, [("elif not ", K), ("stack:", W)]),
    (3, [("return ", K), ("False", CORAL)]),
    (2, [("elif ", K), ("stack.pop() != pairs[c]:", W)]),
    (3, [("return ", K), ("False", CORAL)]),
    (1, [("return not ", K), ("stack", LIME)]),
]
T11 = "Push openers, and match every closer."
cues11 = [((1, 1), at(T11, "dictionary", default=3.0)), ((3, 5), at(T11, "opener", 2, default=6.0)),
          ((6, 7), at(T11, "closer", 3, default=8.5)), ((8, 9), at(T11, "pop", default=11.0)),
          ((10, 10), at(T11, "end", default=14.0))]
Y0, LH = 6, 21
bars = []
for k, ((a, b), t) in enumerate(cues11):
    y = Y0 + 44 + a * LH - 15
    hgt = (b - a + 1) * LH - 1
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues11) - 1:
        rect = f'<g class="out" style="--d:{cues11[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 30, under=bars)

# ---------- The cost: old against new ----------
T12 = "One pass, each bracket pushed or popped once."
c_old = at(T12, "cancel", default=4.0)
c_new = at(T12, "stack", default=9.0)
c_mem = at(T12, "Memory", default=13.0)
figs["Cost"] = "\n".join([
    txt(180, 26, "10,000 nested brackets", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 56, "cancel way: characters read", 13, MUT, anchor="start", cls="fade", d=c_old),
    f'<rect class="grow" style="--d:{c_old + 0.1:.2f}s" x="16" y="62" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 106, "about 25,000,000", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_old + 0.8),
    txt(16, 142, "stack way: pushes and pops", 13, MUT, anchor="start", cls="fade", d=c_new),
    f'<rect class="grow" style="--d:{c_new + 0.1:.2f}s" x="16" y="148" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 192, "at most 10,000", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_new + 0.4),
    f'<g class="up" style="--d:{c_mem:.2f}s"><rect x="8" y="208" width="344" height="48" rx="10" fill="{P}"/>'
    f'<text x="24" y="228" font-size="13" fill="{MUT}">memory</text>'
    f'<text x="336" y="240" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">both up to 10,000 brackets</text></g>',
    caption("Bars drawn to scale. Time is the win.", c_mem + 1.6, y=284, color=MUT),
])

# ---------- Watch out: three bugs that look fine ----------
T13 = "Three bugs that look fine."
bugs = [("counting each kind, should be false", "[{]}", "true ✗", at(T13, "Counting", default=3.0)),
        ("popping with nothing on the stack", "}", "crash ✗", at(T13, "Popping", default=8.0)),
        ("no check that the stack is empty", "[[", "true ✗", at(T13, "forgetting", default=12.0))]
bg = []
for k, (label, s_, verdict, d) in enumerate(bugs):
    y = 12 + k * 82
    bg.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
              f'<text x="22" y="{y + 24}" font-size="13" fill="{CORAL}">{esc(label)}</text>'
              f'<text x="22" y="{y + 54}" class="code" font-size="20" font-weight="600" fill="{LW}">{esc(s_)}</text>'
              f'<text x="336" y="{y + 54}" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{CORAL}">{esc(verdict)}</text></g>')
bg.append(caption("Order, empty and leftovers all matter.", bugs[-1][3] + 2.0, y=284))
figs["WatchOut"] = "\n".join(bg)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
