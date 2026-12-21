"""Generate the lc-meeting-rooms-ii short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-meeting-rooms-ii/figures.py src/components/shorts/figures/lc-meeting-rooms-ii
Walk timings come from the narration's word timings (public/shorts/lc-meeting-rooms-ii/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import min_rooms_buggy_less_than, count_trace, heap_trace, min_rooms, min_rooms_count, min_rooms_scan, min_rooms_sweep, scan_trace, sweep_trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# our own example (hours on a clock), in the order the list arrives
M = [(12, 16), (8, 11), (9, 15), (11, 13), (10, 12)]
S = sorted(M)                                  # (8,11) (9,15) (10,12) (11,13) (12,16)
assert min_rooms(M) == min_rooms_scan(M) == min_rooms_count(M) == min_rooms_sweep(M) == 3
SC = scan_trace(M)
ROOM = [t[4] for t in SC]                      # room used by each sorted meeting: 0 1 2 0 2
assert ROOM == [0, 1, 2, 0, 2]
ROOM_OF = {S[k]: ROOM[k] for k in range(5)}

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-meeting-rooms-ii", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def card(title):
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) == len(c["words"]):
                return toks, c["words"]
    return None, None

def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    toks, words = card(title)
    if toks:
        hits = [words[i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
        if len(hits) >= n:
            return hits[n - 1]
    if MAN:
        raise KeyError(("narration word not found", title, word, n))
    if default is None:
        raise KeyError((title, word, n))
    return default

def atp(title, phrase, n=1, default=None):
    """Start time of the n-th occurrence of a phrase (consecutive words)."""
    toks, words = card(title)
    if toks:
        ph = [norm(w) for w in phrase.split()]
        nt = [norm(t) for t in toks]
        hits = [words[i][0] for i in range(len(nt) - len(ph) + 1) if nt[i:i + len(ph)] == ph]
        if len(hits) >= n:
            return hits[n - 1]
    if MAN:
        raise KeyError(("narration phrase not found", title, phrase, n))
    if default is None:
        raise KeyError((title, phrase, n))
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

def walk_x(inner, hops):
    """Like walk_y, sideways. hops: (delay, amount moved to the right)."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{-dx:g}px;--dy:0px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

# ---------- the timeline: hours 8 to 16 ----------
HW = 26
def X(h):
    return 72 + (h - 8) * HW

def axis(ytop, ybot, hours=(8, 10, 12, 14, 16), xf=None):
    xf = xf or X
    out = []
    for h in hours:
        out.append(f'<line x1="{xf(h):g}" y1="{ytop}" x2="{xf(h):g}" y2="{ybot}" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{xf(h):g}" y="{ybot + 15}" text-anchor="middle" font-size="12" fill="{MUT}">{h}</text>')
    return "\n".join(out)

STATES = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}

def bar(s, e, y, h=28, state="on", label=True, fs=12, xf=None, text=None):
    """One meeting on the timeline, its hours written inside."""
    xf = xf or X
    fill, ink = STATES[state]
    x0, x1 = xf(s), xf(e)
    out = [f'<rect x="{x0 + 1:g}" y="{y}" width="{x1 - x0 - 2:g}" height="{h}" rx="6" fill="{fill}"/>']
    if label:
        out.append(f'<text x="{(x0 + x1) / 2:g}" y="{y + h / 2 + 4:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{text or f"{s}–{e}"}</text>')
    return f'<g>{"".join(out)}</g>'

def bar_label(s, e, y, h, state="on", fs=12, xf=None):
    """Just the hours of a meeting, with a halo, so a line drawn under it does not cut the letters."""
    xf = xf or X
    fill, ink = STATES[state]
    x0, x1 = xf(s), xf(e)
    return (f'<text x="{(x0 + x1) / 2:g}" y="{y + h / 2 + 4:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" '
            f'fill="{ink}" stroke="{fill}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{s}–{e}</text>')

def tick(x, y, d, color=LIME, cls="pop"):
    return (f'<path class="{cls}" style="--d:{d:.2f}s" d="M{x - 6:g} {y} l4 5 l8 -10" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')

def cross(x, y, d, color=CORAL):
    return (f'<path class="pop" style="--d:{d:.2f}s" d="M{x - 5:g} {y - 5} l10 10 M{x + 5:g} {y - 5} l-10 10" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')

figs = {}
LANE_Y = [44, 94, 144]       # three lanes for the cover and the problem card

# ---------- Cover: the meetings in three rooms, and the answer ----------
cv = [axis(34, 180)]
for r in range(3):
    cv.append(txt(10, LANE_Y[r] + 20, f"room {r + 1}", 13, MUT, anchor="start", cls="fade", d=0.1 + 0.15 * r))
for k, m in enumerate(S):
    cv.append(f'<g class="up" style="--d:{0.3 + 0.25 * k:.2f}s">{bar(m[0], m[1], LANE_Y[ROOM[k]], 32)}</g>')
cv.append(txt(180, 22, "5 meetings, start hour to end hour", 13, MUT, cls="fade", d=0.1))
cv.append(f'<text class="pop code" style="--d:2.1s" x="180" y="250" text-anchor="middle" font-size="32" font-weight="600" fill="{LIME}">3 rooms ✓</text>')
figs["Cover"] = "\n".join(cv)

# ---------- The problem: five meetings, then three rooms ----------
T1 = "How many rooms do five meetings need?"
p_here = atp(T1, "Here are five", default=9.0)
p_two = atp(T1, "Two meetings that", default=6.0)
p_put = atp(T1, "Put them", default=13.0)
p_three = atp(T1, "Three rooms", default=17.0)
ROWY = [44 + 36 * i for i in range(5)]
pr = []
pr.append(swap_text(180, 22, ["five meetings", "three rooms"], [0.3, p_put + 0.3], fs=14, fill=MUT, final_fill=LIME, code=False))
pr.append(f'<g class="fade" style="--d:0.3s">{axis(34, 222)}</g>')
for k, m in enumerate(M):
    r = ROOM_OF[m]
    i = k
    dy = ROWY[i] - LANE_Y[r]
    pr.append(f'<g class="fade" style="--d:{0.4 + 0.3 * k:.2f}s"><g class="move" style="--d:{p_put + 0.25 * k:.2f}s;--dx:0px;--dy:{dy}px">{bar(m[0], m[1], LANE_Y[r], 28)}</g></g>')
# overlap band: meetings 8-11 and 9-15 run together between 9 and 11
iy = [ROWY[M.index((8, 11))], ROWY[M.index((9, 15))]]
band_y0, band_y1 = min(iy) - 4, max(iy) + 32
pr.append(f'<g class="out" style="--d:{p_put - 0.2:.2f}s"><rect class="pop" style="--d:{p_two:.2f}s" x="{X(9)}" y="{band_y0}" width="{2 * HW}" height="{band_y1 - band_y0}" rx="4" fill="{CORAL}" opacity=".25" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/></g>')
pr.append(txt(X(10) - 26, band_y0 - 6, "same time: two rooms", 13, CORAL, extra=' font-weight="600"', cls="fade", d=p_two + 0.3))
pr[-1] = f'<g class="out" style="--d:{p_put - 0.2:.2f}s">{pr[-1]}</g>'
for r in range(3):
    pr.append(txt(10, LANE_Y[r] + 20, f"room {r + 1}", 13, MUT, anchor="start", cls="fade", d=p_put + 1.6 + 0.2 * r))
pr.append(caption("3 rooms is enough ✓", p_three, y=268))
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "Touching meetings can share a room."
rules = [("ends at 11, the next starts at 11", "they can share a room", atp(T2, "A meeting that", default=2.3)),
         ("every start is before its end", "every meeting has some length", atp(T2, "Every start", default=7.8)),
         ("an empty list", "needs 0 rooms", atp(T2, "The list can", default=10.5)),
         ("100,000 meetings, hours to 1,000,000", "too many to compare in pairs", atp(T2, "It can hold", default=14.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 66
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="14" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 46}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
figs["TheRules"] = "\n".join(ru)

# ---------- scene: a moving line counts the meetings running at one moment ----------
def count_scene(steps, t_rows, y0, pitch, h, best=False, rows=S):
    """steps: list of (time, hour, count, best). The line starts at the first hour and steps along."""
    out = [axis(y0 - 8, y0 + len(rows) * pitch - 6)]
    for k, (s, e) in enumerate(rows):
        out.append(f'<g class="up" style="--d:{t_rows + 0.2 * k:.2f}s">{bar(s, e, y0 + k * pitch, h, label=False)}</g>')
    runs = []
    for j, (t, hr, cnt, bst) in enumerate(steps):
        run = [k for k, (s, e) in enumerate(rows) if s <= hr < e]
        assert len(run) == cnt, (hr, run, cnt)
        runs.append(run)
        grp = "".join(bar(rows[k][0], rows[k][1], y0 + k * pitch, h, "hit", label=False) for k in run)
        grp = f'<g class="fade" style="--d:{t:.2f}s">{grp}</g>'
        if j < len(steps) - 1:
            grp = f'<g class="out" style="--d:{steps[j + 1][0] - 0.05:.2f}s">{grp}</g>'
        out.append(grp)
    hops = [(steps[j + 1][0], (steps[j + 1][1] - steps[j][1]) * HW) for j in range(len(steps) - 1)]
    line = (f'<line x1="{X(steps[-1][1]):g}" y1="{y0 - 12}" x2="{X(steps[-1][1]):g}" y2="{y0 + len(rows) * pitch - 6}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<g class="fade" style="--d:{steps[0][0] - 0.2:.2f}s">{walk_x(line, hops)}</g>')
    for k, (s, e) in enumerate(rows):
        out.append(f'<g class="up" style="--d:{t_rows + 0.2 * k:.2f}s">{bar_label(s, e, y0 + k * pitch, h)}</g>')
    for j, (t, hr, cnt, bst) in enumerate(steps):
        grp = "".join(bar_label(rows[k][0], rows[k][1], y0 + k * pitch, h, "hit") for k in runs[j])
        grp = f'<g class="fade" style="--d:{t:.2f}s">{grp}</g>'
        if j < len(steps) - 1:
            grp = f'<g class="out" style="--d:{steps[j + 1][0] - 0.05:.2f}s">{grp}</g>'
        out.append(grp)
    out.append(txt(322, y0 + 6, "running", 12, MUT, cls="fade", d=steps[0][0]))
    out.append(swap_text(322, y0 + 44, [str(s[2]) for s in steps], [s[0] for s in steps], fs=34, fill=LIME))
    if best:
        out.append(txt(322, y0 + 92, "most so far", 12, MUT, cls="fade", d=steps[0][0]))
        out.append(swap_text(322, y0 + 130, [str(s[3]) for s in steps], [s[0] for s in steps], fs=34, fill=LW))
    return out

# ---------- Think first: the busiest moment ----------
T3 = "What is the busiest moment?"
t_pick = atp(T3, "Pick any", default=0.5)
t_cnt = atp(T3, "Count the", default=3.0)
t_half = atp(T3, "At half", default=9.5)
t_own = atp(T3, "Each one", default=6.5)
t_q = atp(T3, "So what", default=13.0)
st3 = [(t_cnt + 0.2, 8.5, 1, 1), (t_cnt + 1.7, 9.5, 2, 2), (t_half + 0.2, 10.5, 3, 3)]
th = count_scene(st3, 0.2, 40, 36, 26)
th.append(caption("Which moment needs the most rooms?", t_q + 0.2, y=282))
figs["BusiestMoment"] = "\n".join(th)

# ---------- The obvious way: count at every start ----------
T4 = "Count the running meetings at every start."
o_trace = count_trace(S)
assert o_trace == [(8, 1), (9, 2), (10, 3), (11, 3), (12, 3)]
o_t = [atp(T4, "At eight", default=9.0), atp(T4, "At nine", default=11.0), atp(T4, "At ten", default=12.0),
       atp(T4, "At eleven", default=14.0), atp(T4, "At twelve", default=17.0)]
best = 0
st4 = []
for (hr, cnt), t in zip(o_trace, o_t):
    best = max(best, cnt)
    st4.append((t, hr, cnt, best))
ob = count_scene(st4, 0.2, 40, 36, 26, best=True)
ob.append(txt(180, 22, "count at each start hour", 13, MUT, cls="fade", d=0.2))
ob.append(caption("The biggest count is the answer: 3", at(T4, "biggest", default=17.0) + 0.3, y=282))
figs["EveryStart"] = "\n".join(ob)

# ---------- The cost of the obvious way: a grid of checks ----------
T5 = "Every start looks at every meeting."
g_row = [atp(T5, "Five starts", default=8.0) + 0.5 * k for k in range(5)]
g_big = atp(T5, "For a hundred", default=14.0)
GX0, GP, GY0, GPY = 84, 40, 56, 32
gr = [txt(180, 18, "meetings", 12, MUT, cls="fade", d=0.2)]
for c, (s, e) in enumerate(S):
    gr.append(txt(GX0 + c * GP + 17, 38, f"{s}–{e}", 12, MUT, cls="fade", d=0.2 + 0.1 * c))
for r, (hr, cnt) in enumerate(o_trace):
    y = GY0 + r * GPY
    row = [txt(GX0 - 8, y + 21, f"at {hr}", 13, MUT, anchor="end")]
    for c, (s, e) in enumerate(S):
        on = s <= hr < e
        row.append(f'<rect x="{GX0 + c * GP}" y="{y}" width="34" height="26" rx="6" fill="{LIME if on else MID}"/>')
    gr.append(f'<g class="up" style="--d:{g_row[r]:.2f}s">{"".join(row)}</g>')
gr.append(txt(180, GY0 + 5 * GPY + 14, "5 starts × 5 meetings = 25 checks", 15, LW, extra=' font-weight="600"', cls="fade", d=g_row[4] + 0.6))
gr.append(f'<rect class="grow" style="--d:{g_big:.2f}s" x="16" y="{GY0 + 5 * GPY + 28}" width="328" height="16" rx="5" fill="{CORAL}"/>')
gr.append(txt(344, 274, "100,000 meetings: 10 billion checks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=g_big + 0.5))
figs["CheckGrid"] = "\n".join(gr)

# ---------- The key idea: sort by start, hand out rooms ----------
T6 = "Sort by start, then hand out rooms."
k_chip = atp(T6, "This is", default=0.5)
k_sort = at(T6, "Sort", 2, default=7.0)
k_free = atp(T6, "If a room", default=11.0)
k_busy = atp(T6, "If every", default=13.5)
k_ans = atp(T6, "The rooms", default=16.5)
ky = [f'<g class="fade" style="--d:{k_chip:.2f}s"><rect x="62" y="8" width="236" height="24" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="180" y="25" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">Coding Patterns, part 5</text></g>',
      axis(42, 42 + 5 * 28 - 6)]
for k, (s, e) in enumerate(S):
    ky.append(f'<g class="up" style="--d:{k_sort + 0.3 * k:.2f}s">{bar(s, e, 46 + k * 28, 22)}</g>')
ky.append(f'<g class="up" style="--d:{k_free:.2f}s"><rect x="8" y="204" width="344" height="34" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="24" y="226" font-size="14" font-weight="600" fill="{LW}">a room is free</text><text x="336" y="226" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">reuse it</text></g>')
ky.append(f'<g class="up" style="--d:{k_busy:.2f}s"><rect x="8" y="244" width="344" height="34" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="24" y="266" font-size="14" font-weight="600" fill="{LW}">every room is busy</text><text x="336" y="266" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">open a new one</text></g>')
figs["KeyIdea"] = "\n".join(ky)

# ---------- Why it works: a new room opens only at a crowd ----------
T7 = "A new room opens only at a crowd."
w_say = atp(T7, "Say we", default=1.0)
w_two = atp(T7, "Rooms one", default=5.5)
w_three = atp(T7, "So three", default=9.0)
w_never = atp(T7, "We only", default=12.5)
WY = [56, 106, 156]
wy = [axis(44, 196)]
for r in range(3):
    wy.append(txt(10, WY[r] + 20, f"room {r + 1}", 13, MUT, anchor="start", cls="fade", d=w_say if r == 2 else w_two))
wy.append(f'<g class="up" style="--d:{w_say:.2f}s">{bar(10, 12, WY[2], 32, "on")}</g>')
wy.append(f'<g class="up" style="--d:{w_two:.2f}s">{bar(8, 11, WY[0], 32, "on")}</g>')
wy.append(f'<g class="up" style="--d:{w_two + 0.5:.2f}s">{bar(9, 15, WY[1], 32, "on")}</g>')
wy.append(f'<line class="fade" style="--d:{w_two + 1.0:.2f}s" x1="{X(10)}" y1="38" x2="{X(10)}" y2="196" stroke="{LIME}" stroke-width="3" stroke-dasharray="6 4"/>')
wy.append(txt(X(10), 28, "at 10", 14, LIME, extra=' font-weight="600"', cls="fade", d=w_two + 1.0))
for r, (s, e) in [(0, (8, 11)), (1, (9, 15)), (2, (10, 12))]:
    wy.append(f'<g class="fade" style="--d:{w_three:.2f}s">{bar(s, e, WY[r], 32, "bad")}</g>')
wy.append(txt(180, 232, "3 meetings running at 10", 16, CORAL, extra=' font-weight="600"', cls="fade", d=w_three + 0.2))
wy.append(caption("Rooms opened = busiest moment", w_never + 0.2, y=270))
figs["WhyCrowd"] = "\n".join(wy)

# ---------- Walk 1: hand out rooms by scanning ----------
T8 = "Give each meeting a free room."
sc_t = [atp(T8, "Eight to eleven", default=3.0), atp(T8, "Nine to fifteen", default=8.0), atp(T8, "Ten to twelve", default=12.0),
        atp(T8, "Eleven to thirteen", default=16.0), atp(T8, "Twelve to sixteen", default=21.0)]
LY = [92, 140, 188]
TOPY = 34
sw = [axis(66, 218)]
sw.append(txt(10, TOPY + 18, "next", 13, MUT, anchor="start", cls="fade", d=0.2))
for k, (s, e, before, scanned, used, opened, after) in enumerate(SC):
    t0 = sc_t[k]
    marks_t = [t0 + 0.9 + 0.55 * j for j in range(scanned)]
    t_move = (marks_t[-1] + 0.55) if scanned else t0 + 1.0
    dy = TOPY - LY[used]
    sw.append(f'<g class="fade" style="--d:{t0:.2f}s"><g class="move" style="--d:{t_move:.2f}s;--dx:0px;--dy:{dy}px">{bar(s, e, LY[used], 30)}</g></g>')
    # the incoming bar sits in the "next" row until it moves, so nothing else is drawn there
    for j in range(scanned):
        busy = before[j] > s if j < len(before) else False
        free = (not busy)
        col = LIME if free else CORAL
        mark = (f'<g class="fade" style="--d:{marks_t[j]:.2f}s"><rect x="292" y="{LY[j] + 2}" width="60" height="26" rx="13" fill="{P}" stroke="{col}" stroke-width="2"/>'
                f'<text x="322" y="{LY[j] + 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{"free" if free else "busy"}</text></g>')
        nxt = sc_t[k + 1] if k + 1 < len(SC) else t_move + 2.5
        sw.append(f'<g class="out" style="--d:{nxt - 0.1:.2f}s">{mark}</g>')
    if opened:
        sw.append(txt(10, LY[used] + 20, f"room {used + 1}", 13, MUT, anchor="start", cls="fade", d=t_move + 0.3))
# the "ends" values: one swap_text per lane, replaced whenever a room is reused
for r in range(3):
    vals, times = [], []
    for k, (s, e, before, scanned, used, opened, after) in enumerate(SC):
        if used == r:
            t0 = sc_t[k]
            marks_t = [t0 + 0.9 + 0.55 * j for j in range(scanned)]
            t_move = (marks_t[-1] + 0.55) if scanned else t0 + 1.0
            vals.append(f"ends {e}")
            times.append(t_move + 0.3)
    sw.append(swap_text(10, LY[r] + 40, vals, times, fs=12, fill=MUT, code=False, anchor="start"))
msgs = ["no rooms yet: open room 1", "room 1 busy: open room 2", "rooms 1 and 2 busy: open room 3",
        "room 1 is free: reuse it", "room 3 is free: reuse it"]
m_t = []
for k, (s, e, before, scanned, used, opened, after) in enumerate(SC):
    t0 = sc_t[k]
    marks_t = [t0 + 0.9 + 0.55 * j for j in range(scanned)]
    m_t.append((marks_t[-1] + 0.1) if scanned else t0 + 0.6)
t_done = atp(T8, "Three rooms in all", default=30.0)
sw.append(swap_text(180, 252, msgs + ["3 rooms in all ✓"], m_t + [t_done], fs=15, fills=[MUT, CORAL, CORAL, LIME, LIME, LIME], code=False))
figs["WalkScan"] = "\n".join(sw)

# ---------- The cost of scanning ----------
T9 = "A crowded day makes the scan long."
sc_start = atp(T9, "Eight meetings", default=7.0)
sc_big = atp(T9, "For a hundred", default=11.0)
sc_next = atp(T9, "We only", default=15.0)
cs = [txt(16, 22, "every meeting overlaps", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k in range(8):
    y = 36 + k * 24
    t = sc_start + 0.3 * k - 0.5
    row = [f'<text x="16" y="{y + 15}" font-size="12" fill="{MUT}">meeting {k + 1}</text>']
    for j in range(k):
        row.append(f'<rect x="{104 + j * 24}" y="{y + 1}" width="20" height="18" rx="4" fill="{CORAL}"/>')
    cs.append(f'<g class="up" style="--d:{max(t, 0.5):.2f}s">{"".join(row)}</g>')
cs.append(txt(104 + 7 * 24 + 40, 36 + 7 * 24 + 15, "← 7 looks", 12, CORAL, anchor="start", cls="fade", d=sc_start + 2.4))
cs.append(txt(180, 252, "1 + 2 + … + 7 = 28 looks", 15, LW, extra=' font-weight="600"', cls="fade", d=sc_start + 2.8))
cs.append(txt(180, 276, "100,000 meetings: about 5 billion", 14, CORAL, extra=' font-weight="600"', cls="fade", d=sc_big))
figs["ScanCost"] = "\n".join(cs)

# ---------- The better rung: only the room that ends first matters ----------
T10 = "Only the room that ends first matters."
HT = heap_trace(M)
assert HT[4] == (12, 16, [12, 13, 15], 12, [13, 15, 16])
e_rooms = atp(T10, "A new meeting", default=1.0)
e_first = atp(T10, "If the room", default=5.5)
e_one = atp(T10, "So look", default=9.0)
e_heap = atp(T10, "Keep the", default=12.0)
e_top = atp(T10, "If the top", default=19.0)
e_else = atp(T10, "Otherwise", default=22.0)

def chips(vals, y, xs0=None, fills=None, cls="", d=0.0, hi=None, w=52):
    n = len(vals)
    out = []
    for i, v in enumerate(vals):
        x = 180 + (i - (n - 1) / 2) * (w + 12) - w / 2
        top = i == 0
        fill = (fills or {}).get(i, P)
        stroke = LIME if (hi is not None and i == hi) else MID
        out.append(f'<rect x="{x:g}" y="{y}" width="{w}" height="40" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>'
                   f'<text x="{x + w / 2:g}" y="{y + 27}" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{LW}">{v}</text>')
    return out

er = []
er.append(txt(180, 24, "end time of each room", 13, MUT, cls="fade", d=e_rooms))
er.append(f'<g class="up" style="--d:{e_rooms + 0.3:.2f}s">' + "".join(chips([13, 15, 12], 40)) + "</g>")
er.append(txt(180, 106, "in order, smallest end on top", 13, LIME, extra=' font-weight="600"', cls="fade", d=e_heap))
# the same rooms, put in order, with the top marked
er.append(f'<g class="fade" style="--d:{e_first:.2f}s">' + "".join(chips([12, 13, 15], 130, hi=0)) + "</g>")
er.append(txt(84, 155, "top →", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=e_first + 0.3))
er.append(f'<g class="up" style="--d:{e_one:.2f}s"><rect x="40" y="188" width="280" height="30" rx="10" fill="{P}"/>'
          f'<text x="180" y="208" text-anchor="middle" font-size="14" fill="{LW}">next meeting starts at 12</text></g>')
er.append(txt(180, 242, "top 12 ≤ start 12: reuse that room ✓", 15, LIME, extra=' font-weight="600"', cls="fade", d=e_top))
er.append(txt(180, 270, "a top of 13 instead: open a new room", 14, CORAL, cls="fade", d=e_else))
figs["EarliestEnd"] = "\n".join(er)

# ---------- Walk 2: the heap ----------
T11 = "The heap holds the room end times."
h_t = [atp(T11, "Eight to eleven", default=3.0), atp(T11, "Nine to fifteen", default=7.0), atp(T11, "Ten to twelve", default=10.5),
       atp(T11, "Eleven to thirteen", default=13.0), atp(T11, "Twelve to sixteen", default=18.0)]
t_end = atp(T11, "Three rooms", default=23.0)
RY0, RP = 14, 26
hw = [axis(RY0 - 6, RY0 + 5 * RP - 8)]
for k, (s, e) in enumerate(S):
    hw.append(f'<g class="up" style="--d:{0.2 + 0.15 * k:.2f}s">{bar(s, e, RY0 + k * RP, 20, "on", fs=12)}</g>')
frame = f'<rect x="4" y="{RY0 + 4 * RP - 3}" width="352" height="{RP - 1}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
hw.append(f'<g class="fade" style="--d:{h_t[0] - 0.2:.2f}s">{walk_y(frame, [(h_t[k], -RP) for k in range(1, 5)])}</g>')
CY = 186
hw.append(txt(180, CY - 12, "end times in the heap, smallest first", 12, MUT, cls="fade", d=0.3))
actions, a_t, a_f, c_t = [], [], [], []
def first_show(k):
    """When the state after step k-1 must be replaced: the next step's first picture."""
    return h_t[k] if HT[k][3] is not None else h_t[k] + 2.0
for k, (s, e, before, popped, after) in enumerate(HT):
    t0 = h_t[k]
    if popped is not None:
        pi = before.index(popped)
        hw.append(f'<g class="out" style="--d:{t0 + 2.45:.2f}s"><g class="fade" style="--d:{t0:.2f}s">{"".join(chips(before, CY, w=46))}</g></g>')
        hw.append(f'<g class="out" style="--d:{t0 + 3.25:.2f}s"><g class="fade" style="--d:{t0 + 2.5:.2f}s">{"".join(chips(before, CY, fills=dict([(pi, CORAL)]), w=46))}</g></g>')
        t_after = t0 + 3.3
        actions.append(f"pop {popped}, push {e}")
        a_t.append(t0 + 2.5)
    else:
        t_after = t0 + 2.0
        actions.append(f"push {e}")
        a_t.append(t_after)
    grp_a = "".join(chips(after, CY, hi=0, w=46))
    if k + 1 < len(HT):
        grp_a = f'<g class="out" style="--d:{first_show(k + 1) + 0.25:.2f}s">{grp_a}</g>'
    hw.append(f'<g class="fade" style="--d:{t_after:.2f}s">{grp_a}</g>')
    a_f.append(CORAL if popped is not None else LW)
    c_t.append(t_after + 0.2)
hw.append(swap_text(180, 250, actions, a_t, fs=16, fills=a_f, code=False))
hw.append(swap_text(180, 270, [f"{len(t[4])} room" + ("s" if len(t[4]) > 1 else "") for t in HT], c_t, fs=18, fill=LIME, code=False))
figs["WalkHeap"] = "\n".join(hw)

# ---------- The code: must match solution.min_rooms line for line ----------
CODE = [
    (0, [("import ", K), ("heapq", W)]),
    (0, [("def ", K), ("min_rooms(intervals):", W)]),
    (1, [("meetings = sorted(intervals)", W)]),
    (1, [("ends = []", W)]),
    (1, [("for ", K), ("start, end ", W), ("in ", K), ("meetings:", W)]),
    (2, [("if ", K), ("ends ", W), ("and ", K), ("ends[0] <= start:", W)]),
    (3, [("heapq.heappop(ends)", W)]),
    (2, [("heapq.heappush(ends, end)", W)]),
    (1, [("return ", K), ("len(ends)", W)]),
]
T12 = "Sort, then keep the end times in a heap."
c12 = [((2, 3), atp(T12, "Sort the", default=2.5)), ((4, 4), atp(T12, "For each", default=8.0)),
       ((5, 6), atp(T12, "if the smallest", default=10.0)), ((7, 7), atp(T12, "Then push", default=16.0)),
       ((8, 8), atp(T12, "The heap size", default=20.0))]
Y0c, LH = 10, 26
bars = []
for k, ((a, b), t) in enumerate(c12):
    y = Y0c + 44 + a * LH - 18
    hgt = (b - a + 1) * LH - 2
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(c12) - 1:
        rect = f'<g class="out" style="--d:{c12[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0c, lh=LH, fs=13, h=len(CODE) * LH + 34, under=bars)

# ---------- The cost: old against new ----------
T13 = "From billions of checks to a few million."
c_a = atp(T13, "Counting at", default=3.0)
c_b = atp(T13, "Scanning", default=8.0)
c_c = atp(T13, "The heap", default=11.0)
def costrow(y, label, value, w, color, t):
    return "\n".join([
        txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=t),
        f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 8}" width="{w}" height="22" rx="5" fill="{color}"/>',
        txt(344, y + 54, value, 15, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t + 0.5)])
figs["Cost"] = "\n".join([
    txt(180, 22, "100,000 meetings", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    costrow(46, "count at every start", "10 billion checks", 328, CORAL, c_a),
    costrow(120, "scan the rooms, worst case", "5 billion looks", 164, CORAL, c_b),
    costrow(194, "keep the ends in a heap, plus the sort", "about 3 million steps", 3, LIME, c_c),
    caption("Bars drawn to scale.", c_c + 2.4, y=284, color=MUT)])

# ---------- A second way: starts and ends on their own ----------
T14 = "Starts and ends, sorted on their own."
starts, ends, SW = sweep_trace(M)
assert starts == [8, 9, 10, 11, 12] and ends == [11, 12, 13, 15, 16]
sw_t = [atp(T14, "Eight, nine", default=12.0), at(T14, "nine", default=12.5), at(T14, "ten", default=13.0),
        atp(T14, "Eleven and", default=16.0), at(T14, "twelve", default=17.0)]
t_s1 = atp(T14, "Sort the", default=1.5)
t_walk = atp(T14, "Walk the", default=4.5)
CP, CX0 = 56, 70
def cx(i):
    return CX0 + i * CP
sd = [txt(10, 80, "starts", 13, MUT, anchor="start", cls="fade", d=t_s1), txt(10, 168, "ends", 13, MUT, anchor="start", cls="fade", d=t_s1 + 0.4)]
for i, v in enumerate(starts):
    sd.append(f'<g class="up" style="--d:{t_s1 + 0.1 * i:.2f}s"><rect x="{cx(i)}" y="62" width="48" height="30" rx="8" fill="{LW}"/>'
              f'<text x="{cx(i) + 24}" y="83" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{G}">{v}</text></g>')
for i, v in enumerate(ends):
    sd.append(f'<g class="up" style="--d:{t_s1 + 0.4 + 0.1 * i:.2f}s"><rect x="{cx(i)}" y="150" width="48" height="30" rx="8" fill="{MID}"/>'
              f'<text x="{cx(i) + 24}" y="171" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">{v}</text></g>')
# the start pointer steps along the starts; the end pointer moves when a room is reused
ptr_s = f'<path d="M{cx(4) + 24} 56 l-9 -14 h18 z" fill="{LIME}"/>'
sd.append(f'<g class="fade" style="--d:{t_walk:.2f}s">{walk_x(ptr_s, [(sw_t[k], CP) for k in range(1, 5)])}</g>')
e_hops = []
for k, (s, eb, reused, rooms) in enumerate(SW):
    if reused:
        e_hops.append((sw_t[k] + 0.7, CP))
ptr_e = f'<path d="M{cx(2) + 24} 186 l-9 14 h18 z" fill="{CORAL}"/>'
sd.append(f'<g class="fade" style="--d:{t_walk:.2f}s">{walk_x(ptr_e, e_hops)}</g>')
# the rows below follow the pointers
msgs2 = []
for k, (s, eb, reused, rooms) in enumerate(SW):
    msgs2.append(f"{s} ≥ {ends[eb]}: reuse" if reused else f"{s} < {ends[eb]}: new room")
sd.append(swap_text(180, 232, msgs2, [t + 0.15 for t in sw_t], fs=15, fills=[CORAL if not r else LIME for _, _, r, _ in SW], code=False))
cnt_vals = [f"{r} room" + ("s" if r > 1 else "") for _, _, _, r in SW]
t_ans = atp(T14, "The answer", default=21.0)
sd.append(swap_text(180, 270, cnt_vals + ["3 rooms ✓"], [t + 0.15 for t in sw_t] + [t_ans], fs=20, fill=LIME, code=False))
figs["Sweep"] = "\n".join(sd)

# ---------- Watch out: touching ----------
TOUCH = [(9, 10), (10, 11)]
assert min_rooms(TOUCH) == 1 and min_rooms_buggy_less_than(TOUCH) == 2
T15 = "Use less than or equal, not less than."
XT = lambda h: 60 + (h - 9) * 120
t_a = atp(T15, "Nine to ten", default=0.5)
t_b = atp(T15, "Compare", default=8.0)
t_c = atp(T15, "Using only", default=12.0)
wo = [axis(24, 100, hours=(9, 10, 11), xf=XT)]
wo.append(txt(12, 16, "less than or equal: 1 room ✓", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_b))
for k, (s, e) in enumerate(TOUCH):
    wo.append(f'<g class="up" style="--d:{t_a + 0.6 * k:.2f}s">{bar(s, e, 44, 30, "on", xf=XT)}</g>')
wo.append(f'<circle class="pop" style="--d:{t_b + 0.5:.2f}s" cx="{XT(10)}" cy="59" r="7" fill="{LIME}" stroke="{G}" stroke-width="2"/>')
LY2 = [176, 214]
wo.append(f'<g class="fade" style="--d:{t_c:.2f}s">{axis(150, 246, hours=(9, 10, 11), xf=XT)}</g>')
wo.append(txt(12, 142, "less than: 2 rooms ✗", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_c))
for k, (s, e) in enumerate(TOUCH):
    wo.append(f'<g class="up" style="--d:{t_c + 0.4 + 0.5 * k:.2f}s">{bar(s, e, LY2[k], 30, "bad", xf=XT)}</g>')
wo.append(caption("A touch is not a clash.", t_c + 2.2, y=284))
figs["Touching"] = "\n".join(wo)

# ---------- checks: the code card matches solution.py line for line ----------
src = [l for l in inspect.getsource(solution.min_rooms).split("\n") if l.strip() and not l.strip().startswith('"""')]
def render(ind_parts):
    ind, parts = ind_parts
    return "    " * ind + "".join(t for t, _ in parts)
code_lines = [render(c) for c in CODE[1:]]
assert code_lines == src, (code_lines, src)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
