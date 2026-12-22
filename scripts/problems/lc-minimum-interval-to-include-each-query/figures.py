"""Generate the lc-minimum-interval-to-include-each-query short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-minimum-interval-to-include-each-query/figures.py src/components/shorts/figures/lc-minimum-interval-to-include-each-query
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import inspect, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import (brute_trace, heap_trace, min_interval, min_interval_buggy_if, open_list_trace,  # noqa: E402
                      smallest_first_trace)

OUT = sys.argv[1]
SLUG = "lc-minimum-interval-to-include-each-query"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# our own example, in the order it arrives
IV = [(8, 13), (2, 9), (6, 7), (4, 7)]
QS = [10, 6, 3, 15]
S = sorted(IV)                               # (2,9) (4,7) (6,7) (8,13)
ANS = min_interval(IV, QS)
assert ANS == [6, 2, 8, -1]
SQ = sorted(QS)
size = lambda iv: iv[1] - iv[0] + 1

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def says(title):
    """A lookup for one card: at(phrase, n) is when the n-th occurrence of phrase in the body text is spoken."""
    c = next((c for c in MAN if c["text"].startswith(title)), None)
    if MAN and c is None:
        raise KeyError(title)
    def at(phrase, n=1):
        if c is None:
            return 1.0               # no narration yet
        toks = [norm(w) for w in c["text"].split()]
        skip = len(title.split())
        ph = [norm(w) for w in phrase.split()]
        hits = [i for i in range(skip, len(toks) - len(ph) + 1) if toks[i:i + len(ph)] == ph]
        if len(hits) < n:
            raise KeyError((title, phrase, n))
        return c["words"][hits[n - 1]][0]
    return at

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def show(inner, t, cls="fade"):
    return f'<g class="{cls}" style="--d:{t:.2f}s">{inner}</g>'

def gone(inner, t):
    return f'<g class="out" style="--d:{t:.2f}s">{inner}</g>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, d=None, cls="fade"):
    c = " ".join(([cls] if d is not None else []) + (["code"] if code else []))
    a = (f' class="{c}"' if c else "") + (f' style="--d:{d:.2f}s"' if d is not None else "")
    b = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{b} fill="{fill}">{esc(str(s))}</text>'

def caption(s, d, y=284, color=LIME, fs=15):
    return txt(180, y, s, fs, color, bold=True, d=d)

def swap(x, y, items, fs=15, anchor="middle", code=False):
    """items: (time, text, colour). Each one replaces the one before it."""
    out = []
    for k, (t, s, f) in enumerate(items):
        el = txt(x, y, s, fs, f, anchor, bold=True, code=code, d=t)
        out.append(gone(el, items[k + 1][0] - 0.25) if k + 1 < len(items) else el)
    return "".join(out)

def walk(inner, hops, axis="x"):
    """inner is drawn at its last place. hops: (delay, step) in time order."""
    for d, step in hops[::-1]:
        dx, dy = (-step, 0) if axis == "x" else (0, -step)
        inner = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'
    return inner

def tick(x, y, d, color=LIME):
    return f'<path class="pop" style="--d:{d:.2f}s" d="M{x - 6:g} {y:g} l4 5 l8 -10" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'

# ---------- the number line: points 1 to 15, one cell each ----------
CW, X0 = 19, 10
X = lambda p: X0 + (p - 1) * CW              # left edge of point p's cell
XC = lambda p: X(p) + CW / 2
SX = 324                                     # the size column

LOOK = {"wait": (MID, MUT, None), "open": (LW, G, None), "hit": (LIME, G, None), "ended": (P, CORAL, CORAL)}

def ibar(iv, y, h=20, state="open", label=True, cells=False):
    fill, ink, stroke = LOOK[state]
    s, e = iv
    st = f' stroke="{stroke}" stroke-width="1.5" stroke-dasharray="4 3"' if stroke else ""
    # an opaque ground rect first, so a later state fully hides the one under it
    out = [f'<rect x="{X(s)}" y="{y}" width="{(e - s + 1) * CW}" height="{h}" rx="5" fill="{G}"/>',
           f'<rect x="{X(s) + 1}" y="{y + (1 if stroke else 0)}" width="{(e - s + 1) * CW - 2}" height="{h - (2 if stroke else 0)}" rx="5" fill="{fill}"{st}/>']
    if cells:
        out += [f'<line x1="{X(p)}" y1="{y + 2}" x2="{X(p)}" y2="{y + h - 2}" stroke="{G}" stroke-width="1.5" opacity=".45"/>' for p in range(s + 1, e + 1)]
        out += [txt(XC(p), y + h / 2 + 4.5, p, 12, ink, bold=True) for p in range(s, e + 1)]
    elif label:
        out.append(txt((X(s) + X(e + 1)) / 2, y + h / 2 + 4.5, f"{s}–{e}", 12, ink, bold=True, code=True))
    return "".join(out)

def line(y0, y1, d=0.1, ticks=True):
    """The faint cells and the numbers under them."""
    out = [f'<line x1="{X(p)}" y1="{y0}" x2="{X(p)}" y2="{y1}" stroke="{MID}" stroke-width="1" opacity=".7"/>' for p in range(1, 17)]
    if ticks:
        out += [txt(XC(p), y1 + 13, p, 12, MUT) for p in range(1, 16)]
    return show("".join(out), d) + "\x03"       # \x03: the query column's outline goes here, under the bars

def column(stops, y0, y1, t_in=None, label=True):
    """The query: a lit column that steps along. stops: (time, point)."""
    x = X(stops[-1][1])
    # the outline goes under the bars (between \x01 and \x02) and a soft shade over them, so no label is cut
    under = f'<rect x="{x}" y="{y0}" width="{CW}" height="{y1 - y0}" rx="4" fill="{LIME}" fill-opacity=".25" stroke="{LIME}" stroke-width="2"/>'
    over = f'<rect x="{x}" y="{y0 + 2}" width="{CW}" height="{y1 - y0 - 4}" fill="{G}" fill-opacity=".22"/>'
    if label:
        over += f'<rect x="{x - 4}" y="{y0 - 20}" width="{CW + 8}" height="20" rx="6" fill="{LIME}"/>'
        over += swap(x + CW / 2, y0 - 5.5, [(t if k else 0, str(p), G) for k, (t, p) in enumerate(stops)], fs=13)
    hops = [(stops[k][0], (stops[k][1] - stops[k - 1][1]) * CW) for k in range(1, len(stops))]
    t = stops[0][0] if t_in is None else t_in
    return "\x01" + show(walk(under, hops), t) + "\x02" + show(walk(over, hops), t)

def stack(draw, states, first="fade"):
    """Draw one thing in several states; each new state fades in over the last. states: (time, state)."""
    return "".join(show(draw(st), t, first if k == 0 else "fade") for k, (t, st) in enumerate(states))

def rows(ivs, y0, pitch, h, states, sizes=True, d=0.1):
    """states: interval -> list of (time, state)."""
    out = []
    if sizes:
        out.append(txt(SX, y0 - 8, "size", 12, MUT, d=d))
    for k, iv in enumerate(ivs):
        y = y0 + k * pitch
        out.append(stack(lambda st: ibar(iv, y, h, st), states[iv]))
        if sizes:
            out.append(txt(SX, y + h / 2 + 5, size(iv), 14, LW, bold=True, code=True, d=d + 0.1 * k))
    return "".join(out)

PW, PG = 78, 6
PX = lambda i: 15 + i * (PW + PG)

def answer_pills(qs, times, y, h=28, d=0.2, answers=None):
    """A row of slots, one per query; the answer drops in at its time."""
    out = []
    for i, q in enumerate(qs):
        a = answers[i] if answers else min_interval(IV, [q])[0]
        out.append(show(f'<rect x="{PX(i)}" y="{y}" width="{PW}" height="{h}" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                        + txt(PX(i) + 9, y + h / 2 + 5, f"at {q}", 13, MUT, "start"), d + 0.1 * i))
        out.append(txt(PX(i) + PW - 10, y + h / 2 + 6, a, 17, CORAL if a == -1 else LIME, "end", bold=True, code=True, d=times[i], cls="pop"))
    return "".join(out)

figs = {}

# ---------- Cover ----------
Y0, PI, H = 72, 34, 26
cv = [line(60, 208), txt(SX, 62, "size", 13, MUT, d=0.1)]
for k, iv in enumerate(IV):
    cv.append(show(ibar(iv, Y0 + k * PI, H, "hit" if iv == (6, 7) else "open"), 0.3 + 0.2 * k, "up"))
    cv.append(txt(SX, Y0 + k * PI + 19, size(iv), 16, LIME if iv == (6, 7) else MUT, bold=True, code=True, d=0.5 + 0.2 * k))
cv.append(column([(1.4, 6)], 50, 208))
cv.append(txt(XC(6) + 22, 45, "query 6", 14, LIME, "start", bold=True, d=1.5))
cv.append(txt(180, 262, "smallest size: 2 ✓", 26, LIME, bold=True, d=2.1, cls="pop"))
figs["Cover"] = "".join(cv)

# ---------- The problem: one query, sizes counted cell by cell ----------
a = says("Find the smallest interval around a point.")
t_here, t_size, t_q = a("Here are"), a("The size"), a("Take the")
t_c = {(2, 9): a("Two to nine"), (6, 7): a("Six to seven"), (4, 7): a("Four to seven")}
t_s = {(2, 9): a("size eight"), (6, 7): a("size two"), (4, 7): a("size four")}
t_a = a("The smallest size")
Y0, PI, H = 60, 40, 28
pr = [line(48, 214), txt(SX, 46, "size", 13, MUT, d=t_size)]
for k, iv in enumerate(IV):
    y = Y0 + k * PI
    pr.append(show(ibar(iv, y, H, "open", label=False, cells=True), t_here + 0.25 * k, "up"))
    if iv in t_c:
        pr.append(show(ibar(iv, y, H, "hit", cells=True), t_c[iv]))
        win = iv == (6, 7)
        pr.append(txt(SX, y + 21, size(iv), 20, LW, bold=True, code=True, d=t_s[iv], cls="pop"))
        if win:
            pr.append(f'<circle class="pop" style="--d:{t_a:.2f}s" cx="{SX}" cy="{y + 14}" r="17" fill="none" stroke="{LIME}" stroke-width="3"/>')
    else:
        pr.append(show(ibar(iv, y, H, "wait", cells=True), t_c[(2, 9)] - 0.1))
# after all three are found, only the smallest stays lit
for iv in ((2, 9), (4, 7)):
    pr.append(show(ibar(iv, Y0 + IV.index(iv) * PI, H, "open", cells=True), t_a))
pr.append(column([(t_q, 6)], 42, 214))
pr.append(txt(XC(6) + 22, 37, "query", 14, LIME, "start", bold=True, d=t_q))
pr.append(caption("answer for 6: size 2 ✓", a("so that is"), y=268, fs=18))
figs["TheProblem"] = "".join(pr)

# ---------- Four queries ----------
a = says("Every query gets its own answer.")
tq = [a("Ten sits"), a("Six gets"), a("Three sits"), a("Nothing contains")]
ta = [a("so its answer"), a("Six gets") + 0.5, a("so it gets eight"), a("so it gets minus")]
Y0, PI, H = 50, 33, 25
st = {iv: [(0.2 + 0.1 * k, "open")] for k, iv in enumerate(IV)}
BESTIV = {10: (8, 13), 6: (6, 7), 3: (2, 9), 15: None}
for j, q in enumerate(QS):
    b = BESTIV[q]
    if b:
        assert size(b) == ANS[j]
        st[b].append((tq[j] + 0.5, "hit"))
        st[b].append((tq[j + 1], "open"))
f4 = [line(38, 180), rows(IV, Y0, PI, H, st), column(list(zip(tq, QS)), 32, 180)]
f4.append(answer_pills(QS, ta, 214))
f4.append(caption("same order as the queries: 6, 2, 8, -1", a("Return the")))
figs["FourQueries"] = "".join(f4)

# ---------- The rules ----------
a = says("Both ends count.")
t1, t2, t3, t4 = a("An interval"), a("So its size"), a("Nine to nine"), a("Queries come")
t5 = a("There can")
ru = [show(f'<rect x="8" y="8" width="344" height="118" rx="12" fill="{P}"/>', t1)]
bx = lambda p: 24 + (p - 4) * 44
for p in range(4, 8):
    ru.append(show(f'<rect x="{bx(p) + 1}" y="24" width="42" height="36" rx="6" fill="{LW}"/>' + txt(bx(p) + 22, 48, p, 18, G, bold=True), t1 + 0.15 * (p - 4), "pop"))
for p in (4, 7):
    ru.append(f'<rect class="pop" style="--d:{a("both of") :.2f}s" x="{bx(p) + 1}" y="24" width="42" height="36" rx="6" fill="none" stroke="{CORAL}" stroke-width="3.5"/>')
ru.append(txt(112, 82, "size 4", 14, MUT, d=t2))
ru.append(txt(112, 110, "7 - 4 + 1 = 4", 17, LIME, bold=True, code=True, d=t2 + 0.8))
ru.append(show(f'<rect x="258" y="24" width="42" height="36" rx="6" fill="{LW}"/>' + txt(279, 48, 9, 18, G, bold=True), t3, "pop"))
ru.append(txt(279, 82, "size 1", 14, MUT, d=t3 + 0.4))
ru.append(txt(279, 110, "9–9", 17, LIME, bold=True, code=True, d=t3 + 0.4))
ru.append(show(f'<rect x="8" y="136" width="344" height="64" rx="12" fill="{P}"/>' + txt(24, 162, "queries: any order, repeats allowed", 14, LW, "start", bold=True)
               + txt(24, 186, "→ answer in the same order", 14, LIME, "start"), t4, "up"))
ru.append(show(f'<rect x="8" y="210" width="344" height="64" rx="12" fill="{P}"/>' + txt(24, 236, "100,000 intervals, 100,000 queries", 14, LW, "start", bold=True)
               + txt(24, 260, "→ too many to check every pair", 14, LIME, "start"), t5, "up"))
figs["TheRules"] = "".join(ru)

# ---------- Think first: step to the right ----------
a = says("What changes between two queries?")
ts = [a("Stand at"), a("Now step right"), a("Step right again")]
t_two, t_none, t_one, t_three, t_ask = a("Two more"), a("and none"), a("One more"), a("and three have"), a("Do you need")
st = {(2, 9): [(0.2, "wait"), (a("Only two"), "open"), (t_three, "ended")],
      (4, 7): [(0.3, "wait"), (t_two, "open"), (t_three, "ended")],
      (6, 7): [(0.4, "wait"), (t_two + 0.3, "open"), (t_three, "ended")],
      (8, 13): [(0.5, "wait"), (t_one, "open")]}
Y0, PI, H = 50, 33, 25
sr = [line(38, 180), rows(S, Y0, PI, H, st, sizes=False), column(list(zip(ts, [3, 6, 10])), 32, 180)]
for x, name, col, vals in [(100, "started", LW, [(a("Only two"), "1"), (t_two, "+2"), (t_one, "+1")]),
                           (260, "ended", CORAL, [(a("Only two"), "0"), (t_none, "0"), (t_three, "+3")])]:
    sr.append(show(f'<rect x="{x - 70}" y="206" width="140" height="50" rx="10" fill="{P}"/>' + txt(x - 56, 236, name, 14, MUT, "start"), ts[0]))
    sr.append(swap(x + 44, 240, [(t, v, col) for t, v in vals], fs=24, code=True))
sr.append(caption("Check the whole list again?", t_ask, y=284))
figs["StepRight"] = "".join(sr)

# ---------- The obvious way: every query looks at all four ----------
a = says("For each query, check every interval.")
tq = [a("For ten"), a("For six"), a("For three"), a("For fifteen")]
tres = [a("That is six"), a("The smallest is two"), a("That gives"), a("None contains")]
BT = brute_trace(IV, QS)
Y0, PI, H = 50, 30, 23
st = {iv: [(0.2 + 0.1 * k, "wait")] for k, iv in enumerate(IV)}
cur, best_items, count_items = [], [], []
for j, (q, states, best) in enumerate(BT):
    t0 = tq[j] + 0.55
    gap = max(0.35, min(0.75, (tres[j] - t0) / 4))
    end = tq[j + 1] - 0.1 if j < 3 else None
    b = None
    for k, iv in enumerate(IV):
        tl = t0 + k * gap
        cur.append((tl, k))
        count_items.append((tl, str(4 * j + k + 1), LW))
        if states[k] == "in":
            if b is None or size(iv) < b:
                b = size(iv)
                best_items.append((tl + 0.15, str(b), LIME))
            st[iv].append((tl + 0.1, "open"))
        if end and states[k] == "in":
            if size(iv) == best:
                st[iv].append((tres[j], "hit"))
            st[iv].append((end, "wait"))
    best_items.append((tq[j + 1] - 0.05, "none", MUT) if j < 3 else (tres[3], "none", CORAL))
best_items = [(tq[0], "none", MUT)] + best_items
ck = [line(38, 168), rows(IV, Y0, PI, H, st), column(list(zip(tq, QS)), 32, 168)]
frame = f'<rect x="{X(1) - 5}" y="{Y0 + cur[-1][1] * PI - 3}" width="340" height="{H + 6}" rx="7" fill="none" stroke="{LW}" stroke-width="2"/>'
hops = [(cur[i][0] - 0.12, (cur[i][1] - cur[i - 1][1]) * PI) for i in range(1, len(cur))]
ck.append(show(walk(frame, hops, "y"), cur[0][0] - 0.2))
for x, name, items in [(96, "best so far", best_items), (264, "checks", count_items)]:
    ck.append(show(f'<rect x="{x - 80}" y="192" width="160" height="36" rx="10" fill="{P}"/>' + txt(x - 66, 215, name, 13, MUT, "start"), 0.3))
    ck.append(swap(x + 48, 217, items, fs=18, code=True))
ck.append(answer_pills(QS, [t + 0.4 for t in tres], 244))
figs["CheckAll"] = "".join(ck)

# ---------- The cost of the obvious way ----------
a = says("Every query starts from nothing.")
t0, t5, tr, tb = a("Four queries"), a("Only five"), a("The rest"), a("For a hundred")
found = sum(s.count("in") for _, s, _ in BT)
assert found == 5 and len(IV) * len(QS) == 16
GX, GP, GY, GPY = 92, 62, 34, 33
gr = [txt(GX + c * GP + 28, 24, f"{s}–{e}", 13, MUT, code=True, d=0.2 + 0.1 * c) for c, (s, e) in enumerate(IV)]
NAMES = {"in": ("contains", LIME, G), "early": ("not yet", MID, MUT), "ended": ("ended", P, CORAL)}
for r, (q, states, best) in enumerate(BT):
    y = GY + r * GPY
    gr.append(txt(GX - 10, y + 18, f"query {q}", 13, MUT, "end", d=t0 + 0.3 * r))
    for c, s_ in enumerate(states):
        name, fill, ink = NAMES[s_]
        x = GX + c * GP
        t = t0 + 0.3 * r + 0.07 * c
        gr.append(show(f'<rect x="{x}" y="{y}" width="57" height="27" rx="6" fill="{MID}"/>', t, "pop"))
        gr.append(show(f'<rect x="{x}" y="{y}" width="57" height="27" rx="6" fill="{G}"/><rect x="{x + 1}" y="{y + 1}" width="55" height="25" rx="6" fill="{fill}"' + (f' stroke="{CORAL}" stroke-width="1.5"' if s_ == "ended" else "") + "/>"
                       + txt(x + 28.5, y + 18, name, 12, ink, bold=True), t5 if s_ == "in" else tr))
gr.append(txt(180, 190, "4 × 4 = 16 checks, 5 useful", 16, LW, bold=True, d=t5 + 0.6))
gr.append(txt(16, 222, "100,000 × 100,000", 14, MUT, "start", d=tb))
gr.append(f'<rect class="grow" style="--d:{tb + 0.3:.2f}s" x="16" y="232" width="328" height="20" rx="5" fill="{CORAL}"/>')
gr.append(txt(344, 276, "10 billion checks", 16, CORAL, "end", bold=True, d=a("ten billion")))
figs["CheckGrid"] = "".join(gr)

# ---------- The key idea: reorder both, then sweep ----------
a = says("Answer the queries from left to right.")
t_chip, t_si, t_sq, t_sw = a("This is"), a("Sort the intervals"), a("Sort the queries"), a("Then sweep")
t_open, t_close = a("An interval opens"), a("Once the sweep")
Y0, PI, H = 72, 27, 21
ky = [show(f'<rect x="62" y="6" width="236" height="24" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>' + txt(180, 23, "Coding Patterns, part 5", 13, LIME, bold=True), t_chip)]
ky.append(line(60, 180))
# where the sweep stands over time
stops = [(t_sw, 1), (t_open, 2), (t_open + 0.8, 4), (t_open + 1.6, 6), (t_close, 8), (t_close + 1.1, 10), (t_close + 2.2, 14)]
for k, iv in enumerate(S):
    y = Y0 + k * PI
    t_on = next(t for t, p in stops if p >= iv[0]) + 0.35
    t_off = next(t for t, p in stops if p > iv[1]) + 0.35
    body = stack(lambda s_: ibar(iv, y, H, s_), [(0.2 + 0.1 * k, "wait"), (t_on, "open"), (t_off, "ended")])
    ky.append(walk(body, [(t_si + 0.2 + 0.25 * k, (S.index(iv) - IV.index(iv)) * PI)], "y"))
ky.append(column(stops, 54, 180, label=False))
ky.append(txt(14, 220, "queries", 13, MUT, "start", d=0.4))
for k, q in enumerate(SQ):
    x = 82 + k * 66
    chip = f'<rect x="{x}" y="201" width="56" height="30" rx="8" fill="{LW}"/>' + txt(x + 28, 222, q, 17, G, bold=True, code=True)
    ky.append(show(walk(chip, [(t_sq + 0.2 + 0.25 * k, (k - QS.index(q)) * 66)]), 0.4 + 0.1 * k))
ky.append(swap(180, 262, [(t_si, "sort the intervals by start", LW), (t_sq, "sort the queries too", LW), (t_sw, "one sweep, left to right", LIME),
                          (t_open, "reach its start: open", LW), (t_close, "pass its end: closed for good", CORAL)], fs=16))
figs["KeyIdea"] = "".join(ky)

# ---------- chips: one open interval, first by its ends, later as (size, end) ----------
SLOT = lambda i: 15 + i * (PW + PG)
CH = 42

def chip(iv, x, y, state="open", heap=True, w=PW):
    fill, ink, stroke = {"open": (P, LW, MID), "hit": (LIME, G, LIME), "ended": (CORAL, INK, CORAL), "buried": (P, CORAL, CORAL)}[state]
    sub = {"open": MUT, "hit": G, "ended": INK, "buried": CORAL}[state]
    dash = ' stroke-dasharray="5 4"' if state == "buried" else ""
    a_, b_ = (f"size {size(iv)}", f"ends {iv[1]}") if heap else (f"{iv[0]}–{iv[1]}", f"size {size(iv)}")
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{CH}" rx="9" fill="{G}"/>'
            f'<rect x="{x + 1:g}" y="{y + 1:g}" width="{w - 2}" height="{CH - 2}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'
            + txt(x + w / 2, y + 18, a_, 15, ink, bold=True) + txt(x + w / 2, y + 34, b_, 12, sub))

def slot_chip(iv, y, places, states, t_out=None, heap=True):
    """A chip that slides between slots. places: (time, slot); states: (time, state)."""
    x = SLOT(places[-1][1])
    body = stack(lambda s_: chip(iv, x, y, s_, heap), states, "up")
    body = walk(body, [(places[k][0], (places[k][1] - places[k - 1][1]) * (PW + PG)) for k in range(1, len(places))])
    return gone(body, t_out) if t_out is not None else body

# ---------- Walk 1: a plain list of the open intervals ----------
a = says("Keep a list of the open intervals.")
OL = open_list_trace(IV, QS)
assert [x[5] for x in OL] == [8, 2, 6, -1]
tq = [a("At three"), a("At six"), a("At ten"), a("At fifteen")]
t_op = [a("two to nine"), a("two more"), a("eight to thirteen")]
t_l3, t_l4 = a("Look at all three"), a("Look at all four")
t_a1, t_a2, t_d3, t_a3 = a("so the answer"), a("The smallest"), a("Three have"), a("The answer is six")
t_d4, t_a4 = a("the last one"), a("The list is empty")
Y0, PI, H = 40, 25, 20
A_, B_, C_, D_ = S
st = {A_: [(0.2, "wait"), (t_op[0], "open"), (t_a1, "hit"), (tq[1], "open"), (t_d3, "ended")],
      B_: [(0.3, "wait"), (t_op[1], "open"), (t_d3 + 0.15, "ended")],
      C_: [(0.4, "wait"), (t_op[1] + 0.35, "open"), (t_a2, "hit"), (tq[2], "open"), (t_d3 + 0.3, "ended")],
      D_: [(0.5, "wait"), (t_op[2], "open"), (t_a3, "hit"), (tq[3], "open"), (t_d4 + 0.4, "ended")]}
wl = [line(30, 140), rows(S, Y0, PI, H, st), column(list(zip(tq, SQ)), 26, 140)]
CY = 178
wl.append(txt(15, 171, "open list", 13, MUT, "start", d=0.3))
drop = t_d3 + 1.0
wl.append(slot_chip(A_, CY, [(0, 0)], [(t_op[0] + 0.4, "open"), (t_a1, "hit"), (tq[1], "open"), (t_d3, "ended")], drop, heap=False))
wl.append(slot_chip(B_, CY, [(0, 1)], [(t_op[1] + 0.3, "open"), (t_d3 + 0.15, "ended")], drop, heap=False))
wl.append(slot_chip(C_, CY, [(0, 2)], [(t_op[1] + 0.6, "open"), (t_a2, "hit"), (tq[2], "open"), (t_d3 + 0.3, "ended")], drop, heap=False))
wl.append(slot_chip(D_, CY, [(0, 3), (drop + 0.2, 0)], [(t_op[2] + 0.4, "open"), (t_a3 + 0.2, "hit"), (tq[3], "open"), (t_d4 + 0.4, "ended")], t_a4 - 0.1, heap=False))
wl.append(txt(180, CY + 27, "empty", 16, CORAL, bold=True, d=t_a4 + 0.2))
def looks(t, n, until, end):
    """A bright bracket that visits n chips in turn."""
    step = min(0.6, (until - t) / n)
    r = f'<rect x="{SLOT(n - 1) - 3}" y="{CY - 4}" width="{PW + 6}" height="{CH + 8}" rx="12" fill="none" stroke="{LW}" stroke-width="3"/>'
    return gone(show(walk(r, [(t + step * k, PW + PG) for k in range(1, n)]), t - 0.2), end)
wl.append(looks(t_l3 - 0.6, 3, t_a2 - 0.1, t_a2 - 0.1))
wl.append(looks(t_l4 - 0.9, 4, t_d3 - 0.1, t_d3 - 0.1))
wl.append(swap(345, 171, [(t_a1 - 0.3, "1 look", LW), (t_l3 - 0.6, "3 looks", LW), (t_l4 - 0.9, "4 looks", LW), (t_d4 - 0.2, "1 look", LW)], fs=13, anchor="end"))
wl.append(answer_pills(SQ, [t_a1 + 0.5, t_a2 + 0.6, t_a3 + 0.4, t_a4 + 0.6], 244))
figs["WalkList"] = "".join(wl)

# ---------- A crowded list ----------
a = says("A crowded list is still slow.")
LONG = [(1 + k // 2, 13 + k // 2) for k in range(6)]
LQ = [5, 6, 7, 8, 9, 10]
CT = open_list_trace(LONG, LQ)
LOOKS = sum(len(x[2]) for x in CT)
assert LOOKS == 36 and all(len(x[4]) == 6 for x in CT)
t_long, t_none, t_each, t_six, t_big, t_but = a("Say every"), a("None of"), a("So each"), a("Six queries"), a("A hundred"), a("But a query")
cr = [line(28, 146, ticks=False)]
for k, iv in enumerate(LONG):
    cr.append(show(ibar(iv, 32 + k * 19, 16, "open", label=False), t_long + 0.12 * k, "up"))
qstep = (t_six - t_each) / 6
cr.append(column([(t_each + qstep * j, q) for j, q in enumerate(LQ)], 24, 146))
for j, q in enumerate(LQ):
    cells = "".join(f'<rect x="{66 + c * 23}" y="{158 + j * 15}" width="19" height="11" rx="3" fill="{CORAL}"/>' for c in range(6))
    cr.append(show(txt(56, 168 + j * 15, f"at {q}", 12, MUT, "end") + cells, t_each + qstep * j + 0.2))
cr.append(txt(280, 186, "6 × 6", 17, LW, bold=True, code=True, d=t_six))
cr.append(txt(280, 212, "36 looks", 20, LW, bold=True, d=a("thirty six")))
cr.append(swap(180, 280, [(t_big, "100,000 of each: 10 billion looks", CORAL), (t_but, "only the smallest one matters", LIME)], fs=16))
figs["CrowdedList"] = "".join(cr)

# ---------- A better rung: the smallest on top ----------
a = says("Keep the smallest open interval on top.")
TI = [(5, 7), (6, 14), (8, 12)]
assert heap_trace(TI, [9]) == [(9, [(3, 7), (9, 14), (5, 12)], [(3, 7)], [(5, 12), (9, 14)], 5)]
t_put, t_top, t_store, t_q, t_pop, t_next, t_ans = a("Put the"), a("The smallest is"), a("Store the"), a("Say the"), a("so pop it"), a("The next top"), a("The answer")
t_three = a("The top has")
st = {(5, 7): [(0.2, "open"), (a("but it ended"), "ended")], (6, 14): [(0.3, "open")], (8, 12): [(0.4, "open"), (t_ans, "hit")]}
sm = [line(34, 112), rows(TI, 40, 24, 19, st), column([(t_q, 9)], 28, 112)]
TW = 92
rootx, lx, rx_, ry, ky_ = 134, 60, 208, 158, 230
edge = lambda x2, d: f'<line class="fade" style="--d:{d:.2f}s" x1="180" y1="{ry + CH - 2}" x2="{x2}" y2="{ky_ + 2}" stroke="{MUT}" stroke-width="2.5"/>'
e2 = edge(rx_ + TW / 2, t_put + 0.4)
sm.append(edge(lx + TW / 2, t_put + 0.4))
sm.append(gone(e2, t_next - 0.1))
sm.append(txt(180, 150, "top", 14, LIME, bold=True, d=t_top))
sm.append(gone(show(f'<rect x="{rootx - 5}" y="{ry - 4}" width="{TW + 10}" height="{CH + 8}" rx="13" fill="none" stroke="{LIME}" stroke-width="3"/>', t_top), t_q))
sm.append(show(chip((6, 14), lx, ky_, "open", w=TW), t_put + 0.3, "up"))
sm.append(gone(stack(lambda s_: chip((5, 7), rootx, ry, s_, w=TW), [(t_put, "open"), (a("but it ended"), "ended")], "up"), t_pop + 0.5))
moved = stack(lambda s_: chip((8, 12), rootx, ry, s_, w=TW), [(t_put + 0.5, "open"), (t_ans, "hit")], "up")
sm.append(f'<g class="move" style="--d:{t_next:.2f}s;--dx:{rx_ - rootx}px;--dy:{ky_ - ry}px">{moved}</g>')
sm.append(show(txt(238, ry + 27, "← min heap", 14, MUT, "start"), t_put + 0.3))
sm[-1] = gone(sm[-1], t_three - 0.1)
sm.append(gone(txt(238, ry + 27, "7 < 9: pop", 15, CORAL, "start", bold=True, d=a("but it ended")), t_pop + 0.5))
sm.append(txt(238, ry + 27, "12 ≥ 9: read", 15, LIME, "start", bold=True, d=a("and it ends")))
sm.append(caption("answer: 5 ✓", t_ans + 0.2, y=292))
figs["SmallestOnTop"] = "".join(sm)

# ---------- Why it works: an ended entry can stay buried ----------
a = says("An ended interval can wait in the heap.")
BI = [(3, 9), (10, 12)]
assert heap_trace(BI, [11]) == [(11, [(7, 9), (3, 12)], [], [(3, 12), (7, 9)], 3)]
t_q, t_ev, t_so, t_bel, t_sev, t_no, t_if = a("Say the"), a("Everything"), a("So if"), a("and nothing"), a("The interval of"), a("Nobody"), a("If it ever")
st = {(3, 9): [(0.2, "open"), (t_sev + 0.6, "ended")], (10, 12): [(0.3, "open"), (t_so + 0.3, "hit")]}
bu = [line(36, 96), rows(BI, 42, 26, 21, st), column([(t_q, 11)], 30, 96)]
for iv, y in (((3, 9), 52), ((10, 12), 78)):
    bu.append(f'<circle class="pop" style="--d:{t_ev + 0.3:.2f}s" cx="{X(iv[0]) + 2}" cy="{y}" r="5.5" fill="{LIME}" stroke="{G}" stroke-width="2"/>')
bu.append(gone(txt(180, 128, "both starts are at or before 11", 14, LIME, bold=True, d=t_ev + 0.3), t_so - 0.1))
bx_ = 70
bu.append(f'<line class="fade" style="--d:0.6s" x1="{bx_ + 46}" y1="186" x2="{bx_ + 46}" y2="210" stroke="{MUT}" stroke-width="2.5"/>')
bu.append(stack(lambda s_: chip((10, 12), bx_, 146, s_, w=TW), [(0.5, "open"), (t_so + 0.3, "hit")], "up"))
bu.append(stack(lambda s_: chip((3, 9), bx_, 208, s_, w=TW), [(0.6, "open"), (t_sev + 0.6, "buried")], "up"))
bu.append(txt(bx_ - 10, 172, "top", 14, LIME, "end", bold=True, d=0.7))
bu.append(txt(178, 164, "12 ≥ 11: contains it", 14, LIME, "start", bold=True, d=t_so + 0.5))
bu.append(txt(178, 183, "smallest size here", 13, MUT, "start", d=t_bel))
bu.append(txt(178, 226, "9 < 11: ended", 14, CORAL, "start", bold=True, d=t_sev + 0.8))
bu.append(txt(178, 245, "never read down here", 13, MUT, "start", d=t_no))
bu.append(caption("Pop it only if it reaches the top.", t_if, y=284))
figs["BuriedEntry"] = "".join(bu)

# ---------- Walk 2: the heap, in two cards that share one layout ----------
HT = heap_trace(IV, QS)
assert [x[4] for x in HT] == [8, 2, 6, -1]
assert HT[1][3] == [(2, 7), (4, 7), (8, 9)] and HT[2][2] == [(2, 7), (4, 7)] and HT[2][3] == [(6, 13), (8, 9)]
RY, RP, RH, HY = 40, 25, 20, 178

def heap_stage(st, stops, times):
    return [line(30, 140, d=0.0), rows(S, RY, RP, RH, st, d=0.0), column(stops, 26, 140),
            txt(15, 171, "heap, smallest size first", 13, MUT, "start", d=0.0), answer_pills(SQ, times, 256, d=0.0)]

a = says("The first two queries only add.")
t1, t2 = a("At three"), a("At six")
p8, p4, p2 = a("Push size eight"), a("Push size four"), a("Then push")
r8, a8, r2, a2 = a("It is on top"), a("so the answer"), a("Size two is"), a("so the answer", 2)
st = {A_: [(0.1, "wait"), (a("two to nine"), "open"), (a8, "hit"), (t2, "open")],
      B_: [(0.2, "wait"), (a("two more"), "open")], C_: [(0.3, "wait"), (a("two more") + 0.3, "open"), (a2, "hit")], D_: [(0.4, "wait")]}
wp = heap_stage(st, [(t1, 3), (t2, 6)], [a8 + 0.5, a2 + 0.5, 99, 99])
def no_late(parts):
    """Drop the answers this card does not reach yet (their time is 99)."""
    return [re.sub(r'<text class="pop code" style="--d:99\.00s"[^>]*>[^<]*</text>', "", p) for p in parts]
wp = no_late(wp)
wp.append(slot_chip(A_, HY, [(0, 0), (p4, 1), (p2, 2)], [(p8, "open"), (a8, "hit"), (t2, "open")]))
wp.append(slot_chip(B_, HY, [(0, 0), (p2, 1)], [(p4 + 0.4, "open")]))
wp.append(slot_chip(C_, HY, [(0, 0)], [(p2 + 0.4, "open"), (r2 + 0.2, "hit")]))
wp.append(swap(180, 243, [(a("two to nine"), "2 ≤ 3: started", LW), (p8, "push size 8, ends 9", LW), (r8, "top ends 9, 9 ≥ 3: read 8", LIME),
                          (a("two more"), "4 ≤ 6 and 6 ≤ 6: started", LW), (p4, "push size 4, ends 7", LW), (p2, "push size 2, ends 7", LW), (r2, "top ends 7, 7 ≥ 6: read 2", LIME)], fs=15))
figs["WalkPush"] = "".join(wp)

a = says("The last two queries clear the top.")
t3, t4 = a("At ten"), a("At fifteen")
p6, e2_, x2, e4, x4 = a("push size six"), a("but it ended"), a("so pop it"), a("Size four"), a("so pop it", 2)
r6, a6, b8 = a("Now size six"), a("and the answer"), a("Size eight has")
e6, x6, e8, x8, em = a("size six has"), a("so pop it", 3), a("Size eight has", 2), a("so pop it", 4), a("The heap is")
st = {A_: [(0.0, "open"), (b8 + 0.4, "ended")], B_: [(0.0, "open"), (e4 + 0.4, "ended")],
      C_: [(0.0, "open"), (e2_, "ended")], D_: [(0.0, "wait"), (p6 - 0.4, "open"), (a6, "hit"), (t4, "open"), (e6, "ended")]}
wq = heap_stage(st, [(t3 - 0.3, 6), (t3, 10), (t4, 15)], [0.0, 0.0, a6 + 0.4, em + 0.6])
wq[2] = column([(0.0, 6), (t3, 10), (t4, 15)], 26, 140)
# slots: 2 4 8 -> 2 4 6 8 -> 4 6 8 -> 6 8 -> 8 -> empty
s1, s2, s3 = x2 + 0.75, x4 + 0.75, x6 + 0.75
wq.append(slot_chip(C_, HY, [(0, 0)], [(0.0, "open"), (e2_, "ended")], x2 + 0.4))
wq.append(slot_chip(B_, HY, [(0, 1), (s1, 0)], [(0.0, "open"), (max(e4 + 0.4, s1 + 0.4), "ended")], x4 + 0.4))
wq.append(slot_chip(A_, HY, [(0, 2), (p6, 3), (s1, 2), (s2, 1), (s3, 0)], [(0.0, "open"), (b8 + 0.4, "buried"), (e8 + 0.2, "ended")], x8 + 0.4))
wq.append(slot_chip(D_, HY, [(0, 2), (s1, 1), (s2, 0)], [(p6 + 0.4, "open"), (max(a6, s2 + 0.4), "hit"), (t4, "open"), (e6, "ended")], x6 + 0.4))
wq.append(txt(180, HY + 27, "empty", 16, CORAL, bold=True, d=em))
wq.append(swap(180, 243, [(p6, "push size 6, ends 13", LW), (e2_, "7 < 10: pop size 2", CORAL), (e4 + 0.4, "7 < 10: pop size 4", CORAL),
                          (r6, "13 ≥ 10: read 6", LIME), (b8, "9 < 10: ended, but it can wait", MUT), (e6, "13 < 15: pop size 6", CORAL),
                          (e8, "9 < 15: pop size 8", CORAL), (em, "nothing left: -1", CORAL)], fs=15))
figs["WalkPop"] = "".join(wq)

# ---------- Back to the asked order ----------
a = says("Give the answers back in the asked order.")
t1, t2, t3, t4, t5 = a("The sweep"), a("But the caller"), a("So store"), a("Then read"), a("A repeated")
tv = [a("Six", 3), a("two"), a("eight"), a("minus one")]
ao = [txt(180, 20, "answers stored by query", 14, MUT, d=t1)]
CXo = lambda i: 15 + i * 84
for i, q in enumerate(SQ):
    ao.append(show(f'<rect x="{CXo(i)}" y="32" width="78" height="66" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' + txt(CXo(i) + 39, 54, f"at {q}", 14, MUT), t1 + 0.35 * i, "up"))
    v = min_interval(IV, [q])[0]
    ao.append(txt(CXo(i) + 39, 84, v, 24, CORAL if v == -1 else LIME, bold=True, code=True, d=t3 + 0.25 * i, cls="pop"))
ao.append(txt(180, 186, "the order the caller asked", 14, MUT, d=t2))
for i, q in enumerate(QS):
    ao.append(show(f'<rect x="{CXo(i)}" y="198" width="78" height="66" rx="10" fill="{MID}"/>' + txt(CXo(i) + 39, 220, f"at {q}", 14, LW), t2 + 0.4 * i, "up"))
    j = SQ.index(q)
    v = ANS[i]
    ao.append(f'<path class="draw" pathLength="1" style="--d:{tv[i] - 0.3:.2f}s" d="M{CXo(j) + 39} 100 C{CXo(j) + 39} 140 {CXo(i) + 39} 134 {CXo(i) + 39} 168" fill="none" stroke="{CORAL if v == -1 else LIME}" stroke-width="2.5" opacity=".75"/>')
    val = txt(CXo(i) + 39, 251, v, 24, CORAL if v == -1 else LIME, bold=True, code=True)
    ao.append(show(f'<g class="move" style="--d:{tv[i]:.2f}s;--dx:{CXo(j) - CXo(i)}px;--dy:-167px">{val}</g>', tv[i] - 0.2))
ao.append(caption("asked twice? read it twice", t5, y=289, fs=14, color=MUT))
figs["AskedOrder"] = "".join(ao)

# ---------- The code: must match solution.min_interval line for line ----------
CODE = [
    (0, [("import ", K), ("heapq", W)]),
    (0, [("def ", K), ("min_interval(intervals, queries):", W)]),
    (1, [("todo = sorted(intervals, reverse=", W), ("True", K), (")", W)]),
    (1, [("heap, answer = [], {}", W)]),
    (1, [("for ", K), ("q ", W), ("in ", K), ("sorted(queries):", W)]),
    (2, [("while ", K), ("todo ", W), ("and ", K), ("todo[-1][0] <= q:", W)]),
    (3, [("start, end = todo.pop()", W)]),
    (3, [("size = end - start + 1", W)]),
    (3, [("heapq.heappush(heap, (size, end))", W)]),
    (2, [("while ", K), ("heap ", W), ("and ", K), ("heap[0][1] < q:", W)]),
    (3, [("heapq.heappop(heap)", W)]),
    (2, [("answer[q] = heap[0][0] ", W), ("if ", K), ("heap ", W), ("else ", K), ("-1", W)]),
    (1, [("return ", K), ("[answer[q] ", W), ("for ", K), ("q ", W), ("in ", K), ("queries]", W)]),
]
src = [l for l in inspect.getsource(solution.min_interval).split("\n") if l.strip() and not l.strip().startswith('"""')]
got = ["    " * i + "".join(t for t, _ in parts) for i, parts in CODE[1:]]
assert got == src, (got, src)
a = says("One sweep, one heap.")
marks = [((2, 2), a("Sort the")), ((4, 4), a("Take the")), ((5, 8), a("First push")), ((9, 10), a("Next while")),
         ((11, 11), a("Then the top")), ((12, 12), a("Last read"))]
CY0, LH = 8, 19.2
co = [f'<rect x="8" y="{CY0}" width="344" height="284" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>']
co += [f'<circle cx="{26 + 14 * i}" cy="{CY0 + 14}" r="4" fill="{c}"/>' for i, c in enumerate((CORAL, MUT, LIME))]
ly = lambda i: CY0 + 41 + i * LH
for k, ((i, j), t) in enumerate(marks):
    r = show(f'<rect x="13" y="{ly(i) - 14:.1f}" width="334" height="{(j - i + 1) * LH:.1f}" rx="4" fill="{MID}"/>', t)
    co.append(gone(r, marks[k + 1][1] - 0.05) if k + 1 < len(marks) else gone(r, t + 3.5))
for i, (ind, parts) in enumerate(CODE):
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    co.append(f'<text class="fade code" style="--d:{0.1 + 0.05 * i:.2f}s" x="{20 + 15 * ind}" y="{ly(i):.1f}" font-size="12.5" fill="{LW}">{spans}</text>')
figs["Code"] = "".join(co)

# ---------- The cost, to scale ----------
a = says("In once, and out at most once.")
N = 100_000
OLD, NEW = N * N, 4 * N * math.log2(N)       # two sorts, the pushes and the pops, each about n log n
assert OLD == 10 ** 10 and 6.5e6 < NEW < 7e6
FULL = 328
wn = FULL * NEW / OLD                        # the new bar's true width, in pixels
assert wn < 1
t_a, t_b, t_c = a("Checking everything"), a("A crowded"), a("With the heap")
def costrow(y, label, value, w, color, t, tv_):
    return (txt(16, y, label, 14, MUT, "start", d=t) + f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 9}" width="{w:.2f}" height="20" rx="{min(5, w / 2):.2f}" fill="{color}"/>'
            + txt(344, y + 50, value, 16, color, "end", bold=True, d=tv_))
cs = [txt(180, 20, "100,000 intervals, 100,000 queries", 14, LW, bold=True, d=0.1),
      costrow(46, "check everything", "10 billion checks", FULL, CORAL, t_a, a("ten billion")),
      costrow(120, "open list, all crowded", "10 billion looks", FULL, CORAL, t_b, a("ten billion", 2)),
      costrow(194, "heap: 2 sorts, pushes and pops", "about 7 million steps", wn, LIME, t_c, a("about seven"))]
cs.append(show(f'<path d="M20 213 l11 -6 v12 z" fill="{LIME}"/>' + txt(37, 218, "thinner than one pixel", 13, LIME, "start"), t_c + 1.0))
cs.append(caption("Bars drawn to scale: over 1,000 times less", a("about seven") + 1.0, y=282, color=LW, fs=14))
assert OLD / NEW > 1000
figs["Cost"] = "".join(cs)

# ---------- Another way: smallest interval first ----------
a = says("Or let the smallest interval go first.")
SF = smallest_first_trace(IV, QS)
assert SF == [((6, 7), 2, [6]), ((4, 7), 4, []), ((8, 13), 6, [10]), ((2, 9), 8, [3])]
t_sort = a("Sort the")
tt = [a("Six to seven"), a("Four to seven"), a("Eight to thirteen"), a("Two to nine")]
t_left, t_uf = a("Fifteen is"), a("A union find")
BS = [x[0] for x in SF]
Y0, PI, H = 40, 31, 24
st = {iv: [(0.2 + 0.1 * k, "wait"), (tt[k], "hit"), (tt[k + 1] if k < 3 else t_left, "open")] for k, iv in enumerate(BS)}
sf = [line(30, 162, d=0.1), txt(SX, 32, "size", 12, MUT, d=0.1)]
for k, iv in enumerate(BS):
    y = Y0 + k * PI
    body = stack(lambda s_: ibar(iv, y, H, s_), st[iv]) + txt(SX, y + 17, size(iv), 14, LW, bold=True, code=True, d=0.3)
    sf.append(walk(body, [(t_sort + 0.3 + 0.15 * k, (k - IV.index(iv)) * PI)], "y"))
# the query points sit under the line, and take the size of the first interval that reaches them
QY = 198
who = {q: (k, iv) for k, (iv, _, took) in enumerate(SF) for q in took}
for q in SQ:
    x = XC(q)
    sf.append(show(f'<circle cx="{x}" cy="{QY}" r="14" fill="{P}" stroke="{LW}" stroke-width="2"/>' + txt(x, QY + 5, q, 14, LW, bold=True), 0.5, "pop"))
    if q in who:
        k, iv = who[q]
        t = tt[k] + 0.8
        y = Y0 + k * PI + H
        sf.insert(1, gone(f'<line class="draw" pathLength="1" style="--d:{t - 0.3:.2f}s" x1="{x}" y1="{y}" x2="{x}" y2="162" stroke="{LIME}" stroke-width="3"/>', tt[k + 1] if k < 3 else t_left))
        sf.append(show(f'<circle cx="{x}" cy="{QY}" r="15" fill="{LIME}"/>' + txt(x, QY + 5, q, 14, G, bold=True), t))
        sf.append(txt(x, QY + 34, f"{size(iv)}", 18, LIME, bold=True, code=True, d=t + 0.1, cls="pop"))
    else:
        sf.append(txt(x, QY + 34, "-1", 18, CORAL, bold=True, code=True, d=t_left + 0.5, cls="pop"))
sf.append(swap(180, 268, [(tt[0], "answers 6 with size 2", LIME), (tt[1], "6 is already answered: skip", MUT), (tt[2], "answers 10 with size 6", LIME),
                          (tt[3], "answers 3 with size 8", LIME), (t_left, "15 is left over", CORAL), (t_uf, "union find skips answered queries", LW)], fs=15))
figs["SmallestFirst"] = "".join(sf)

# ---------- Watch out: while, not if ----------
a = says("Use while, not if, to clear the top.")
assert min_interval_buggy_if(IV, SQ[:3])[-1] == 4 and min_interval(IV, SQ[:3])[-1] == 6
t_at, t_if, t_left4, t_ans4, t_wh, t_ans6 = a("At ten"), a("With an if"), a("Size four"), a("You would"), a("With a while"), a("Then you")
wo = []
def lane(y, title, color, t, pops, t_pops, t_read, right, verdict):
    order = [C_, B_, D_, A_]
    out = [txt(15, y, title, 15, color, "start", bold=True, code=True, d=t)]
    n = len(pops)
    for i, iv in enumerate(order):
        dead = iv in pops
        states = [(t_at + 0.12 * i, "open")] + ([(t_pops[pops.index(iv)], "ended")] if dead else [])
        if not dead and i == n:
            states.append((t_read, "hit" if right else "ended"))
        hops = [(0, i)]
        for j in range(min(i, n)):
            hops.append((t_pops[j] + 0.75, i - j - 1))
        out.append(slot_chip(iv, y + 12, hops, states, t_pops[pops.index(iv)] + 0.4 if dead else None))
    out.append(txt(345, y, verdict, 15, color, "end", bold=True, d=t_read + 0.3))
    return "".join(out)
wo.append(txt(180, 20, "query 10, heap: smallest size first", 14, MUT, d=0.2))
wo.append(lane(56, "if", CORAL, t_if, [C_], [a("you pop") + 0.2], t_ans4, False, "answers 4 ✗"))
wo.append(txt(180, 132, "size 4 ended at 7, before 10", 14, CORAL, bold=True, d=t_left4 + 0.8))
wo.append(lane(180, "while", LIME, t_wh, [C_, B_], [t_wh + 0.5, t_wh + 1.6], t_ans6, True, "answers 6 ✓"))
wo.append(caption("13 ≥ 10: the top has not ended", t_ans6 + 0.3, y=262, fs=14))
figs["WhileNotIf"] = "".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    outline = "".join(re.findall("\x01(.*?)\x02", body, re.S))
    body = re.sub("\x01.*?\x02", "", body, flags=re.S).replace("\x03", outline, 1)
    assert "{" not in body and "}" not in body and not re.search("[\x01-\x03]", body), name
    body = re.sub(r"><(?!/?tspan|/text)", ">\n<", body)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
