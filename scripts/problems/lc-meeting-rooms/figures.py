"""Generate the lc-meeting-rooms short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-meeting-rooms/figures.py src/components/shorts/figures/lc-meeting-rooms
Walk timings come from the narration's word timings (public/shorts/lc-meeting-rooms/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import pair_trace, walk_trace, can_attend_all, can_attend_all_pairs  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# our own examples (hours on a clock)
M1 = [(13, 15), (9, 11), (14, 16), (11, 12)]   # clash: 13-15 and 14-16
M2 = [(15, 17), (8, 10), (12, 13), (10, 12)]   # no clash, with touching meetings
assert not can_attend_all(M1) and not can_attend_all_pairs(M1)
assert can_attend_all(M2) and can_attend_all_pairs(M2)

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-meeting-rooms", "audio", "manifest.json")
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
    return default

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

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
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def walk_y(inner, hops):
    """Wrap inner so it starts sum(dy) away and steps into place. hops: (delay, dy) in time order."""
    out = inner
    for d, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:0px;--dy:{dy}px">{out}</g>'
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

# ---------- the timeline: hours 8 to 17 ----------
HW = 31            # pixels per hour
def X(h):
    return 72 + (h - 8) * HW

def axis(ytop, ybot, d=0.0, hours=(8, 10, 12, 14, 16)):
    out = []
    for h in hours:
        out.append(f'<line x1="{X(h)}" y1="{ytop}" x2="{X(h)}" y2="{ybot}" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{X(h)}" y="{ybot + 15}" text-anchor="middle" font-size="12" fill="{MUT}">{h}</text>')
    return "\n".join(out)

def bar(s, e, y, h=26, state="on", num=None, label=True, fs=12):
    """One meeting: a number badge, a time label and a bar on the timeline."""
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    out = [f'<rect x="{X(s) + 1}" y="{y}" width="{(e - s) * HW - 2}" height="{h}" rx="6" fill="{fill}"/>']
    lab = f"{s}–{e}"
    cy = y + h / 2
    if num is not None:
        out.append(f'<circle cx="18" cy="{cy:g}" r="9" fill="{MID}"/>'
                   f'<text x="18" y="{cy + 4:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{LW}">{num}</text>')
        if label:
            out.append(f'<text x="32" y="{cy + 4:g}" class="code" font-size="{fs}" fill="{MUT}">{lab}</text>')
    elif label:
        out.append(f'<text x="12" y="{cy + 4:g}" class="code" font-size="{fs}" fill="{MUT}">{lab}</text>')
    return f'<g>{"".join(out)}</g>'

def ycell(i, y0, pitch):
    return y0 + i * pitch

figs = {}
PITCH = 38

# ---------- Cover: an example list and its answer, no technique ----------
CY0 = 20
cv = []
cv.append(axis(CY0 - 4, CY0 + 4 * PITCH - 8))
cv.append(f'<rect class="pop" style="--d:1.4s" x="{X(14)}" y="{CY0 - 6}" width="{HW}" height="{3 * PITCH - 2}" rx="4" fill="{CORAL}" opacity=".22" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/>')
for i, (s, e) in enumerate(M1):
    st = "bad" if i in (0, 2) else "on"
    cv.append(f'<g class="up" style="--d:{0.2 + 0.25 * i:.2f}s">{bar(s, e, CY0 + i * PITCH, 28, st)}</g>')
cv.append(txt(180, 218, "can one person attend every meeting?", 13, MUT, cls="fade", d=1.6))
cv.append(f'<text class="pop code" style="--d:2.0s" x="180" y="260" text-anchor="middle" font-size="30" font-weight="600" fill="{CORAL}">false ✗</text>')
figs["Cover"] = "\n".join(cv)

# ---------- The problem: bars appear, two overlap ----------
T1 = "Can one person attend every meeting?"
p_t = [at(T1, "Each", default=3.0) + 0.45 * k for k in range(4)]
t_over = at(T1, "overlap", default=11.0)
t_false = at(T1, "false", default=13.0)
PY0 = 36
pr = [txt(180, 22, "four meetings, start hour to end hour", 13, MUT, cls="fade", d=0.1), axis(PY0 - 4, PY0 + 4 * PITCH - 8)]
pr.append(f'<rect class="pop" style="--d:{t_over:.2f}s" x="{X(14)}" y="{PY0 - 6}" width="{HW}" height="{3 * PITCH - 2}" rx="4" fill="{CORAL}" opacity=".22" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/>')
for i, (s, e) in enumerate(M1):
    pr.append(f'<g class="up" style="--d:{p_t[i]:.2f}s">{bar(s, e, PY0 + i * PITCH, 28)}</g>')
for i in (0, 2):
    s, e = M1[i]
    pr.append(f'<g class="fade" style="--d:{t_over:.2f}s">{bar(s, e, PY0 + i * PITCH, 28, "bad")}</g>')
pr.append(txt(X(14) + HW / 2, PY0 + 4 * PITCH + 24, "two places at once", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_over + 0.4))
pr.append(f'<text class="pop code" style="--d:{t_false:.2f}s" x="180" y="272" text-anchor="middle" font-size="26" font-weight="600" fill="{CORAL}">false ✗</text>')
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "Touching meetings are fine."
rules = [("start is always before end", "every meeting has some length", at(T2, "Every", default=2.3)),
         ("one ends at 11, the next starts at 11", "touching is not a clash", at(T2, "If", default=4.7)),
         ("an empty list, or one meeting", "the answer is true", at(T2, "An", default=9.2)),
         ("thousands of meetings", "checking every pair gets slow", at(T2, "And", default=12.6))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 66
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="15" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 46}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: line them up by start hour ----------
T3 = "What if you listed them by start hour?"
t_sort = at(T3, "order", default=5.0) - 0.3
t_frame = at(T3, "thirteen", default=6.6)
t_q = at(T3, "Which", default=8.3)
TY0 = 34
SORTED1 = sorted(M1)
th = [axis(TY0 - 4, TY0 + 4 * PITCH - 8),
      txt(180, 20, "input order", 13, MUT, cls="fade", d=0.1)]
th[-1] = swap_text(180, 20, ["as given", "in start order"], [0.1, t_sort + 0.2], fs=13, fill=MUT, final_fill=LIME, code=False)
for i, m in enumerate(M1):
    j = SORTED1.index(m)
    dy = (i - j) * PITCH
    th.append(f'<g class="fade" style="--d:{0.2 + 0.2 * i:.2f}s"><g class="move" style="--d:{t_sort:.2f}s;--dx:0px;--dy:{dy}px">{bar(m[0], m[1], TY0 + j * PITCH, 28)}</g></g>')
j13 = SORTED1.index((13, 15))
th.append(f'<rect class="pop" style="--d:{t_frame:.2f}s" x="6" y="{TY0 + j13 * PITCH - 5}" width="348" height="{PITCH - 2}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
th.append(caption("Which of these could clash with 13–15?", t_q + 0.3, y=250))
figs["ListByStart"] = "\n".join(th)

# ---------- The obvious way: every pair ----------
T4 = "Compare every meeting with every other one."
ev_p, ok_p = pair_trace(M1)
assert not ok_p and ev_p == [(0, 1, False), (0, 2, True)]
tp1 = at(T4, "two", 2, default=8.3) - 0.3
tp2 = at(T4, "three", default=9.8) - 0.4
t_chk = at(T4, "Check", default=6.7)
t_stop = at(T4, "stop", default=11.0)
t_false4 = at(T4, "false", default=12.0)
OY0, OPITCH = 14, 28
ow = [axis(OY0 - 2, OY0 + 4 * OPITCH - 4)]
for i, (s, e) in enumerate(M1):
    ow.append(f'<g class="up" style="--d:{0.2 + 0.2 * i:.2f}s">{bar(s, e, OY0 + i * OPITCH, 22, "on", num=i + 1)}</g>')
pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
CWD, CH = 106, 30
for k, (i, j) in enumerate(pairs):
    cx = 15 + (k % 3) * (CWD + 6)
    cy = 170 + (k // 3) * 38
    if k < 2:
        t = [tp1, tp2][k]
        bad = ev_p[k][2]
        col = CORAL if bad else LIME
        ow.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="{cx}" y="{cy}" width="{CWD}" height="{CH}" rx="8" fill="{P}" stroke="{col}" stroke-width="2"/>'
                  f'<text x="{cx + 12}" y="{cy + 20}" class="code" font-size="14" font-weight="600" fill="{LW}">{i + 1} and {j + 1}</text>'
                  f'<text x="{cx + CWD - 12}" y="{cy + 21}" text-anchor="end" font-size="16" font-weight="600" fill="{col}">{"✗" if bad else "✓"}</text></g>')
        for r in (i, j):   # highlight the two meetings being compared
            box = f'<rect x="4" y="{OY0 + r * OPITCH - 3}" width="352" height="{OPITCH - 2}" rx="7" fill="none" stroke="{col}" stroke-width="2.5"/>'
            if k == 0:
                box = f'<g class="out" style="--d:{tp2 - 0.1:.2f}s">{box}</g>'
            ow.append(f'<g class="fade" style="--d:{t - 0.4:.2f}s">{box}</g>')
    else:
        ow.append(f'<g class="fade" style="--d:{t_stop:.2f}s"><rect x="{cx}" y="{cy}" width="{CWD}" height="{CH}" rx="8" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>'
                  f'<text x="{cx + CWD / 2:g}" y="{cy + 20}" text-anchor="middle" class="code" font-size="14" fill="{MID}">{i + 1} and {j + 1}</text></g>')
ow.append(txt(180, 160, "pairs checked", 13, MUT, cls="fade", d=t_chk))
ow.append(txt(180, 258, "not needed: we already have an answer", 13, MUT, cls="fade", d=t_stop + 0.2))
ow.append(caption("Overlap found, so false ✗", t_false4, y=284, color=CORAL))
figs["EveryPair"] = "\n".join(ow)

# ---------- The cost of the obvious way ----------
T5 = "It also checks meetings hours apart."
c_arcs = at(T5, "list", default=2.5)
c_big = at(T5, "ten", default=6.8)
c_fifty = at(T5, "fifty", default=9.6)
c_far = at(T5, "Many", default=11.3)
DY = 124
xs = [48, 132, 228, 312]
hours = [9, 11, 13, 14]
oc = [txt(180, 22, "4 meetings, 6 pairs", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
arcs = [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3)]
for k, (a, b) in enumerate(arcs):
    x1, x2 = xs[a], xs[b]
    w = x2 - x1
    far = (b - a) >= 2
    col = CORAL if far else LIME
    cyc = DY - 12 - w * 0.36
    oc.append(f'<path class="draw" style="--d:{c_arcs + 0.35 * k:.2f}s" pathLength="1" d="M{x1} {DY - 8} Q{(x1 + x2) / 2:g} {cyc:g} {x2} {DY - 8}" fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>')
for x, h in zip(xs, hours):
    oc.append(f'<circle cx="{x}" cy="{DY}" r="9" fill="{LW}"/><text x="{x}" y="{DY + 4}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{h}</text>')
oc.append(txt(180, DY + 30, "meetings, by start hour", 12, MUT, cls="fade", d=0.3))
oc.append(txt(16, 188, "10,000 meetings", 13, MUT, anchor="start", cls="fade", d=c_big))
oc.append(f'<rect class="grow" style="--d:{c_big + 0.1:.2f}s" x="16" y="196" width="328" height="20" rx="5" fill="{CORAL}"/>')
oc.append(txt(344, 238, "about 50 million pairs", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_fifty))
oc.append(caption("Many pairs are plainly fine.", c_far + 1.0, y=282, color=MUT))
figs["PairCost"] = "\n".join(oc)

# ---------- The key idea: sort, then neighbours ----------
T6 = "Sort by start, then check neighbours."
k_sort = at(T6, "Sort", 2, default=7.0)
k_chip = at(T6, "Coding", default=5.6) - 0.2
k_check = at(T6, "Now", default=9.1)
k_just = at(T6, "just", default=11.2)
k_so = at(T6, "So", default=12.5)
KY0 = 44
ky = [f'<g class="fade" style="--d:{k_chip:.2f}s"><rect x="62" y="8" width="236" height="24" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="180" y="25" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">Coding Patterns, part 5</text></g>',
      axis(KY0 - 4, KY0 + 4 * PITCH - 8)]
for i, (s, e) in enumerate(SORTED1):
    ky.append(f'<g class="up" style="--d:{k_sort + 0.25 * i:.2f}s">{bar(s, e, KY0 + i * PITCH, 28, "on", num=i + 1)}</g>')
for k in range(3):
    yr = KY0 + k * PITCH
    ky.append(f'<path class="draw" style="--d:{k_check + 0.5 * k:.2f}s" pathLength="1" d="M18 {yr + 26} V{yr + 34}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
              f'<path class="pop" style="--d:{k_check + 0.5 * k + 0.3:.2f}s" d="M13 {yr + 33} l5 6 l5 -6" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
ky.append(txt(180, KY0 + 4 * PITCH + 26, "3 neighbour checks, not 6 pairs", 14, LW, extra=' font-weight="600"', cls="fade", d=k_so))
ky.append(caption("Only the one just before can clash.", k_just, y=282))
figs["KeyIdea"] = "\n".join(ky)

# ---------- Why it works: a clash always reaches a neighbour ----------
T7 = "A clash always reaches a neighbour."
w_say = at(T7, "Say", default=2.8)
w_far = at(T7, "further", default=4.4)
w_later = at(T7, "starts", 1, default=6.8)
w_before = at(T7, "before", default=7.2)
w_mid = at(T7, "right", default=9.3) - 0.3
w_mid_lab = at(T7, "starts", 2, default=10.4)
w_mid_bad = at(T7, "clashes", 2, default=11.8)
w_cap = at(T7, "too", default=13.1)
WY0, WP = 52, 60
FIRST, MIDDLE, LATER = (8, 12), (9, 10), (11, 13)
wy = [axis(WY0 - 22, WY0 + 3 * WP - 4)]
wy.append(f'<g class="up" style="--d:{w_say:.2f}s">{bar(*FIRST, WY0, 30)}</g>')
wy.append(f'<g class="up" style="--d:{w_far:.2f}s">{bar(*LATER, WY0 + 2 * WP, 30)}</g>')
wy.append(f'<g class="up" style="--d:{w_mid:.2f}s">{bar(*MIDDLE, WY0 + WP, 30)}</g>')
wy.append(txt(X(12), 16, "first one ends at 12", 13, LIME, extra=' font-weight="600"', cls="fade", d=w_say + 0.5))
wy.append(f'<line class="fade" style="--d:{w_say + 0.6:.2f}s" x1="{X(12)}" y1="24" x2="{X(12)}" y2="{WY0 + 3 * WP - 4}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 4"/>')
for r, m in [(0, FIRST), (2, LATER)]:
    wy.append(f'<g class="fade" style="--d:{w_before:.2f}s">{bar(*m, WY0 + r * WP, 30, "bad")}</g>')
wy.append(f'<g class="fade" style="--d:{w_mid_bad:.2f}s">{bar(*MIDDLE, WY0 + WP, 30, "bad")}</g>')
wy.append(txt(X(12) + 10, WY0 + 2 * WP + 49, "starts at 11: before 12", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=w_later))
wy.append(txt(X(12) + 10, WY0 + WP + 20, "starts at 9: before 12", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=w_mid_lab))
wy.append(caption("The neighbour clashes too.", w_cap, y=284))
figs["WhyNeighbours"] = "\n".join(wy)

# ---------- Walks, driven by solution.walk_trace ----------
def build_walk(ms_in, cues, t_sort, status_label, t_end, end_text):
    """cues[k] = (show time, move time) for event k. Rows start in input order and slide into start order."""
    ms, events, ok = walk_trace([list(m) for m in ms_in])
    ms = [tuple(m) for m in ms]
    Y0 = 44
    parts = [swap_text(180, 26, ["input order", "sorted by start"], [0.1, t_sort + 0.2], fs=13, fill=MUT, final_fill=LIME, code=False),
             axis(Y0 - 4, Y0 + 4 * PITCH - 8)]
    for i, m in enumerate(ms_in):
        j = ms.index(tuple(m))
        parts.append(f'<g class="fade" style="--d:{0.2 + 0.2 * i:.2f}s"><g class="move" style="--d:{t_sort:.2f}s;--dx:0px;--dy:{(i - j) * PITCH}px">{bar(m[0], m[1], Y0 + j * PITCH, 28, "on", num=None)}</g></g>')
    status, st_t, st_fill = [], [], []
    hops = []
    for k, (i, s, e, bad) in enumerate(events):
        show, move = cues[k]
        col = CORAL if bad else LIME
        # the two dots and the line that join the end above to the start below
        ya, yb = Y0 + (i - 1) * PITCH + 14, Y0 + i * PITCH + 14
        grp = (f'<line x1="{X(e)}" y1="{ya}" x2="{X(s)}" y2="{yb}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
               f'<circle cx="{X(e)}" cy="{ya}" r="6" fill="{col}" stroke="{G}" stroke-width="2"/><circle cx="{X(s)}" cy="{yb}" r="6" fill="{col}" stroke="{G}" stroke-width="2"/>')
        grp = f'<g class="fade" style="--d:{show:.2f}s">{grp}</g>'
        if not bad and k < len(events) - 1:
            grp = f'<g class="out" style="--d:{cues[k + 1][0] - 0.05:.2f}s">{grp}</g>'
        parts.append(grp)
        status.append(f"start {s} < end {e}?  " + ("yes: clash ✗" if bad else "no: fine ✓")); st_t.append(show); st_fill.append(col)
        if k > 0:
            hops.append((move, -PITCH))
    # the frame around the pair being compared: steps down one row per check
    n_ev = len(events)
    last_i = events[-1][0]
    frame = f'<rect x="5" y="{Y0 + (last_i - 1) * PITCH - 4}" width="350" height="{2 * PITCH - 4}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    parts.append(f'<g class="fade" style="--d:{cues[0][0] - 0.2:.2f}s">{walk_y(frame, hops)}</g>')
    if not ok:  # the clash: the frame turns coral where it stops
        parts.append(f'<rect class="fade" style="--d:{cues[-1][0]:.2f}s" x="5" y="{Y0 + (last_i - 1) * PITCH - 4}" width="350" height="{2 * PITCH - 4}" rx="9" fill="none" stroke="{CORAL}" stroke-width="3"/>')
    if ok:
        status.append(end_text); st_t.append(t_end); st_fill.append(LIME)
    parts.append(f'<rect class="fade" style="--d:.3s" x="30" y="{Y0 + 4 * PITCH + 24}" width="300" height="46" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, Y0 + 4 * PITCH + 54, status, st_t, fs=15, fills=st_fill, code=False))
    return parts, events, ok

T8 = "Sort, then check each neighbour."
w1_sort = at(T8, "sort", 2, default=3.0)
cues1 = [(at(T8, "Eleven", 3, default=9.0), None),
         (at(T8, "Thirteen", 2, default=12.0), at(T8, "Thirteen", 2, default=12.0) - 0.6),
         (at(T8, "Fourteen", 2, default=15.0), at(T8, "Fourteen", 2, default=15.0) - 0.6)]
cues1[0] = (cues1[0][0], cues1[0][0])
cues1[1] = (cues1[1][0], cues1[1][0] - 0.5)
cues1[2] = (cues1[2][0], cues1[2][0] - 0.5)
wp, ev1, ok1 = build_walk(M1, cues1, w1_sort, "", 0, "")
assert not ok1 and [e[3] for e in ev1] == [False, False, True]
wp.append(caption("Overlap found: return false ✗", at(T8, "Return", default=18.0), y=284, color=CORAL))
figs["Walk"] = "\n".join(wp)

T9 = "When every neighbour passes."
w2_sort = at(T9, "Sorted", default=3.0)
cues2 = [(at(T9, "Ten", 3, default=9.6), 0), (at(T9, "Twelve", 3, default=11.5), 0), (at(T9, "Fifteen", 2, default=13.5), 0)]
cues2 = [(a, a - 0.5) for a, _ in cues2]
t_true = at(T9, "true", default=17.0)
wp2, ev2, ok2 = build_walk(M2, cues2, w2_sort, "", t_true, "every neighbour passes: true ✓")
assert ok2 and [e[3] for e in ev2] == [False, False, False]
wp2.append(caption("No clash anywhere: true ✓", t_true + 0.5, y=284))
figs["WalkTrue"] = "\n".join(wp2)

# ---------- The code: must match solution.can_attend_all line for line ----------
CODE = [
    (0, [("def ", K), ("can_attend_all(intervals):", W)]),
    (1, [("meetings = sorted(intervals)", W)]),
    (1, [("for ", K), ("i ", W), ("in ", K), ("range(1, len(meetings)):", W)]),
    (2, [("if ", K), ("meetings[i][0] < meetings[i - 1][1]:", W)]),
    (3, [("return ", K), ("False", CORAL)]),
    (1, [("return ", K), ("True", LIME)]),
]
T10 = "Sort once, then one loop."
cues10 = [((1, 1), at(T10, "Sort", 2, default=3.0)), ((2, 2), at(T10, "loop", 2, default=6.0)),
          ((3, 4), at(T10, "If", 1, default=9.0)), ((5, 5), at(T10, "If", 2, default=14.0))]
Y0c, LH = 16, 26
bars = []
for k, ((a, b), t) in enumerate(cues10):
    y = Y0c + 44 + a * LH - 18
    hgt = (b - a + 1) * LH - 2
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues10) - 1:
        rect = f'<g class="out" style="--d:{cues10[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0c, lh=LH, fs=13, h=len(CODE) * LH + 34, under=bars)

# ---------- The cost: old against new ----------
T11 = "Sorting is now the biggest cost."
c_loop = at(T11, "loop", default=3.5)
c_sort = at(T11, "Sorting", 2, default=6.0)
c_old = at(T11, "fifty", default=12.0)
figs["Cost"] = "\n".join([
    txt(180, 26, "10,000 meetings", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    f'<g class="up" style="--d:{c_loop:.2f}s"><rect x="8" y="40" width="344" height="40" rx="10" fill="{P}"/>'
    f'<text x="24" y="65" font-size="14" fill="{MUT}">the loop</text>'
    f'<text x="336" y="65" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">one step per meeting, 10,000</text></g>',
    txt(16, 110, "every pair: about 50 million checks", 13, MUT, anchor="start", cls="fade", d=c_old - 0.6),
    f'<rect class="grow" style="--d:{c_old - 0.5:.2f}s" x="16" y="118" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(16, 172, "sort, then neighbours: about 130,000 steps", 13, MUT, anchor="start", cls="fade", d=c_sort),
    f'<rect class="grow" style="--d:{c_sort + 0.1:.2f}s" x="16" y="180" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 224, "n log n for the sort", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_sort + 0.5),
    caption("Bars drawn to scale.", c_old + 1.6, y=284, color=MUT),
])

# ---------- Watch out: touching is not a clash ----------
T12 = "Touching is not a clash."
e_b1 = at(T12, "Nine", default=2.3)
e_b2 = at(T12, "eleven", 2, default=3.4)
e_line = at(T12, "only", default=4.9)
e_txt = at(T12, "Eleven", 4, default=6.7)
e_bug = at(T12, "Using", default=10.2)
e_empty = at(T12, "An", default=13.5)
e_same = at(T12, "two", default=15.3)
WO = 32
we = [axis(WO - 6, WO + 2 * 34 - 4)]
we.append(f'<g class="up" style="--d:{e_b1:.2f}s">{bar(9, 11, WO, 24, "on")}</g>')
we.append(f'<g class="up" style="--d:{e_b2:.2f}s">{bar(11, 12, WO + 34, 24, "on")}</g>')
we.append(f'<line class="fade" style="--d:{e_line:.2f}s" x1="{X(11)}" y1="{WO - 8}" x2="{X(11)}" y2="{WO + 66}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 4"/>')
we.append(txt(180, 134, "start 11 < end 11?  no, so no clash ✓", 15, LIME, extra=' font-weight="600"', cls="fade", d=e_txt))
we.append(f'<g class="up" style="--d:{e_bug:.2f}s"><rect x="8" y="148" width="344" height="34" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="180" y="170" text-anchor="middle" font-size="14" font-weight="600" fill="{CORAL}">using ≤ would wrongly say clash ✗</text></g>')
we.append(f'<g class="up" style="--d:{e_empty:.2f}s"><rect x="8" y="192" width="344" height="36" rx="10" fill="{P}"/>'
          f'<text x="22" y="215" font-size="14" fill="{MUT}">empty list</text><text x="338" y="215" text-anchor="end" class="code" font-size="15" font-weight="600" fill="{LIME}">true</text></g>')
we.append(f'<g class="up" style="--d:{e_same:.2f}s"><rect x="8" y="236" width="344" height="36" rx="10" fill="{P}"/>'
          f'<text x="22" y="259" font-size="14" fill="{MUT}">same start, 9–11 and 9–10</text><text x="338" y="259" text-anchor="end" class="code" font-size="15" font-weight="600" fill="{CORAL}">false</text></g>')
figs["Touching"] = "\n".join(we)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
