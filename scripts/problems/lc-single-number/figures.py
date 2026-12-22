"""Generate the lc-single-number short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-single-number/figures.py src/components/shorts/figures/lc-single-number
Walk timings come from the narration's word timings (public/shorts/lc-single-number/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_scan, trace_set, trace_xor  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [8, 3, 10, 8, 5, 3, 10]            # the example: 5 is alone
N = len(NUMS)
ALONE = 5
GROWS = [4, 6, 9, 11, 2, 4, 6, 9, 11]     # every first copy arrives before any second copy
assert solution.single_number(NUMS) == ALONE

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-single-number", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def _card(title):
    for c in MAN:
        if c and c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) == len(c["words"]):
                return c, toks
    return None, None

def _sents(toks):
    out, cur = [], []
    for i, t in enumerate(toks):
        cur.append(i)
        if re.search(r"[.?!][\"')]*$", t):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out

def S(title, k, default=None):
    """Start time of sentence k (0 is the title)."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][0]][0]
    if MAN:
        raise KeyError((title, k))
    return 1.0 + 2.6 * k if default is None else default

def E(title, k, default=None):
    """End time of sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][-1]][1]
    if MAN:
        raise KeyError((title, k))
    return 1.0 + 2.6 * k + 2.2 if default is None else default

def Wd(title, k, word, n=1, default=None):
    """Start time of the n-th occurrence of word inside sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            hits = [i for i in ss[k] if norm(toks[i]) == norm(word)]
            if len(hits) >= n:
                return c["words"][hits[n - 1]][0]
    if MAN:
        raise KeyError((title, k, word, n))
    return 1.0 + 2.6 * k + 0.7 if default is None else default

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

CW, GAP = 40, 6

def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2

def cxn(i, n=N, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2

def row(y, vals, states=None, w=CW, gap=GAP, h=44, fs=20):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))

def caption(text, d, y=284, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    classes = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{classes}"' if classes else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    b = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{b}>{esc(s)}</text>'

def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def out(d, body):
    return g("out", d, body)

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    h = h or (len(lines) * lh + 34)
    res = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    res += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        res.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(res)

def walk(inner, hops):
    """Wrap inner so it starts away and steps into place. hops: (delay, dx) in time order."""
    o = inner
    for d, dx in hops[::-1]:
        o = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{o}</g>'
    return o

def swap_text(x, y, values, times, fs=26, fill=LW, code=True, fills=None, weight="600"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else fill
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = out(times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)

def tri(x, y, color=LIME):          # points down, tip at y
    return f'<path d="M{x:g} {y:g} l-8 -12 h16 z" fill="{color}"/>'

def tri_up(x, y, color=LIME):       # points up, tip at y
    return f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'

def draw_path(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def ring(x, y, w, h, color=LIME, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="9" fill="none" stroke="{color}" stroke-width="3"{da}/>'

def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]

# ---------- four switches, one per bit ----------
PLACES = [8, 4, 2, 1]
SWX = [72, 144, 216, 288]           # column centres

def bits4(v):
    return [(v >> s) & 1 for s in (3, 2, 1, 0)]

def switch(cx, y, on):
    """A vertical toggle, 34 x 56: knob up and lime when on, down and muted when off."""
    fill, knob, ky = (LIME, G, y + 17) if on else (MID, MUT, y + 39)
    return (f'<rect x="{cx - 17}" y="{y}" width="34" height="56" rx="17" fill="{fill}"/>'
            f'<circle cx="{cx}" cy="{ky}" r="12" fill="{knob}"/>')

def states_over_time(draw, states, times):
    """draw(state) -> svg. Shows states[k] from times[k]; repeats are merged."""
    ss, ts = [states[0]], [times[0]]
    for s, t in zip(states[1:], times[1:]):
        if s != ss[-1]:
            ss.append(s)
            ts.append(t)
    res = []
    for k, (s, t) in enumerate(zip(ss, ts)):
        el = g("fade", t, draw(s))
        if k < len(ss) - 1:
            el = out(ts[k + 1] - 0.05, el)
        res.append(el)
    return "\n".join(res)

def switch_bank(y, values, times, label_d=0.2):
    """Four switches showing the bits of values[k] from times[k]."""
    res = []
    for b, cx in enumerate(SWX):
        res.append(txt(cx, y - 8, str(PLACES[b]), 15, LW, bold=True, cls="fade", d=label_d))
        res.append(states_over_time(lambda on, cx=cx: switch(cx, y, on), [bits4(v)[b] for v in values], times))
    return "\n".join(res)

figs = {}

# ---------- Cover: an example and its answer ----------
ccx = [cxn(i) for i in range(N)]

def arc(i, j, y, lift, t, color, below=False):
    s = 1 if below else -1
    return draw_path(f"M{ccx[i]:g} {y} C{ccx[i]:g} {y + s * lift} {ccx[j]:g} {y + s * lift} {ccx[j]:g} {y}", t, color, 2.5)

PAIRS = [(0, 3), (1, 5), (2, 6)]           # positions of the 8s, 3s and 10s
assert all(NUMS[i] == NUMS[j] for i, j in PAIRS)

cy = 86
figs["Cover"] = "\n".join([
    g("up", 0.1, row(cy, NUMS, ["on" if v != ALONE else "hit" for v in NUMS])),
    arc(0, 3, cy - 4, 30, 0.5, LW),
    arc(2, 6, cy - 4, 56, 0.8, MUT),
    arc(1, 5, cy + 48, 40, 1.1, LW, below=True),
    g("pop", 1.5, f'<rect x="60" y="196" width="240" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                  + txt(180, 233, "answer: 5", 28, LW, bold=True, code=True)),
])

# ---------- The problem: pair them up by hand ----------
T1 = "One number has no partner."
PY = 110
t_eight, t_three, t_ten = Wd(T1, 4, "eights"), Wd(T1, 5, "threes"), Wd(T1, 5, "tens")
t_left = S(T1, 6)
pb = [g("up", 0.2, row(PY, NUMS)),
      txt(180, 30, "every number has a twin, except one", 14, MUT, cls="fade", d=S(T1, 2))]
for (i, j), t, lift, below, color in ((PAIRS[0], t_eight, 34, False, LIME), (PAIRS[1], t_three, 46, True, LW), (PAIRS[2], t_ten, 66, False, MUT)):
    y = PY + 48 if below else PY - 4
    pb.append(arc(i, j, y, lift, t, color, below))
    for p in (i, j):
        pb.append(cell(x0_for(N) + p * (CW + GAP), PY, CW, 44, NUMS[p], "off", 20, "fade", t + 0.5))
pb.append(g("pop", t_left + 0.3, cell(x0_for(N) + 4 * (CW + GAP), PY, CW, 44, ALONE, "hit", 20)))
pb.append(g("pop", Wd(T1, 6, "answer"), txt(180, 252, "answer: 5", 28, LW, bold=True, code=True)))
figs["TheProblem"] = "\n".join(pb)

# ---------- The rules ----------
T2 = "Up to thirty thousand numbers, and two demands."
rules = [("up to 30,000 numbers", "negative ones too", S(T2, 1), None),
         ("one appears once, the rest twice", "so the length is odd", S(T2, 2), None),
         ("time grows with the list", "demand 1: about one pass", S(T2, 4), "demand"),
         ("a fixed amount of extra memory", "demand 2: does not grow with the list", S(T2, 5), "demand")]
ru = []
for k, (a, b, d, kind) in enumerate(rules):
    y = 8 + k * 68
    edge = f' stroke="{LIME}" stroke-width="2"' if kind else ""
    ru.append(g("up", d, f'<rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"{edge}/>'
                         + txt(24, y + 25, a, 16, LW, "start", bold=True)
                         + txt(24, y + 47, "→ " + b, 14, LIME, "start")))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: a switch flipped twice ----------
T3 = "What if a switch is flipped twice?"
t_on = Wd(T3, 2, "comes")
t_off = Wd(T3, 3, "goes")
t_pairs = S(T3, 4)
t_q = S(T3, 5)
track = lambda on: f'<rect x="56" y="54" width="128" height="62" rx="31" fill="{LIME if on else MID}"/>'
knob_off = f'<circle cx="87" cy="85" r="25" fill="{LW}"/>'
fl = [txt(120, 34, "a light switch", 14, MUT, cls="fade", d=0.3),
      states_over_time(track, [0, 1, 0], [0.2, t_on, t_off]),
      walk(knob_off, [(t_on - 0.1, -66), (t_off - 0.1, 66)]),
      g("fade", 0.2, f'<circle cx="276" cy="85" r="30" fill="{P}" stroke="{MID}" stroke-width="3"/>'),
      out(t_off + 0.1, g("fade", t_on + 0.2, f'<circle cx="276" cy="85" r="30" fill="{LIME}"/>')),
      swap_text(180, 148, ["off", "flip once: on", "flip again: off, as before"], [0.3, t_on, t_off], fs=17, code=False,
                fills=[MUT, LIME, LW]),
      g("up", t_pairs, cell(100, 168, 52, 44, 6, "on", 22) + cell(208, 168, 52, 44, 6, "on", 22)
        + txt(126, 232, "1st copy", 13) + txt(234, 232, "2nd copy", 13)),
      draw_path("M156 190 H202", t_pairs + 0.6, MUT, 3),
      caption("Can the second copy undo the first?", t_q, y=268)]
figs["FlipTwice"] = "\n".join(fl)

# ---------- The obvious way: search the list for each partner ----------
T4 = "Search for each number's partner."
ev_scan, ans_scan = trace_scan(NUMS)
assert ans_scan == ALONE and [len(e[2]) for e in ev_scan] == [3, 5, 6, 1, 6]
assert [e[3] for e in ev_scan] == [3, 5, 6, 0, None]
starts = [S(T4, 1), S(T4, 3), S(T4, 4), S(T4, 5), S(T4, 6)]
looks_t = [spread(Wd(T4, 1, "search"), E(T4, 2) - 0.6, 3),
           spread(Wd(T4, 3, "which"), E(T4, 3) - 0.5, 5),
           spread(Wd(T4, 4, "found") - 0.6, E(T4, 4) - 0.4, 6),
           [Wd(T4, 5, "searches")],
           spread(S(T4, 7) + 0.2, E(T4, 7) - 0.5, 6)]
all_looks = [t for ts in looks_t for t in ts]
assert not MAN or all(a < b for a, b in zip(all_looks, all_looks[1:])), all_looks
ends = [s - 0.1 for s in starts[1:]] + [999]
LY = 104
x_of = lambda i: x0_for(N) + i * (CW + GAP)
sc = [swap_text(180, 40, [f"find another {e[1]}" for e in ev_scan], starts, fs=22, fill=LIME),
      g("up", 0.2, row(LY, NUMS)),
      "\n".join(txt(ccx[i], LY + 82, str(i), 13, cls="fade", d=0.4) for i in range(N)),
      txt(180, LY + 100, "position", 13, cls="fade", d=0.4)]
for k, ((i, x, looked, partner), times) in enumerate(zip(ev_scan, looks_t)):
    who = g("fade", starts[k], ring(x_of(i), LY, CW, 44, LW, dash=True) + txt(ccx[i], LY - 30, "from", 13, LW))
    hops = [(times[m], ccx[looked[m - 1]] - ccx[looked[m]]) for m in range(1, len(looked))]
    pointer = g("fade", times[0], walk(tri_up(ccx[looked[-1]], LY + 50), hops))
    part = who + pointer
    if partner is not None:
        part += g("pop", times[-1] + 0.15, cell(x_of(partner), LY, CW, 44, x, "hit", 20) + ring(x_of(partner), LY, CW, 44, LIME))
    sc.append(out(ends[k], part) if k < 4 else part)
t_none = Wd(T4, 7, "nothing")
sc.append(g("pop", t_none, cell(x_of(4), LY, CW, 44, 5, "hit", 20)))
sc.append(swap_text(180, 244, [f"looks so far: {m + 1}" for m in range(len(all_looks))], all_looks, fs=17, code=False,
                    fills=[MUT] * len(all_looks)))
sc.append(g("pop", S(T4, 8), txt(180, 280, "no partner: answer 5", 22, LIME, bold=True, code=True)))
figs["SearchWay"] = "\n".join(sc)

# ---------- The cost of searching ----------
T5 = "The same pairs are searched again and again."
num_t = [Wd(T5, 2, "Three"), Wd(T5, 2, "five"), Wd(T5, 2, "six"), Wd(T5, 2, "one"), Wd(T5, 2, "six", 2)]
t_total = Wd(T5, 2, "twenty")
t_again = S(T5, 3)
t_big = S(T5, 4)
SQ, SG, SX0 = 26, 4, 92
c5 = []
for k, ((i, x, looked, partner), t) in enumerate(zip(ev_scan, num_t)):
    y = 6 + k * 33
    c5.append(txt(12, y + 19, f"find {x}", 14, LW, "start", bold=True, cls="fade", d=t - 0.15))
    for p, v in enumerate(NUMS):
        state = "hit" if p in looked else "off"
        body = cell(SX0 + p * (SQ + SG), y, SQ, SQ, v, state, 12)
        if p == i:
            body += f'<rect x="{SX0 + p * (SQ + SG)}" y="{y}" width="{SQ}" height="{SQ}" rx="6" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="4 3"/>'
        c5.append(g("fade", t - 0.15, body))
    c5.append(txt(348, y + 19, str(len(looked)), 16, LIME, "end", bold=True, cls="pop", d=t))
c5.append(f'<rect class="fade" style="--d:{t_again:.2f}s" x="6" y="{6 + 3 * 33 - 3}" width="348" height="32" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
c5.append(txt(180, 189, "3 + 5 + 6 + 1 + 6 = 21 looks", 16, LIME, bold=True, cls="pop", d=t_total))
c5.append(txt(180, 209, "the 8s had already met", 13, CORAL, bold=True, cls="fade", d=Wd(T5, 3, "yet")))
c5 += [txt(16, 234, "30,000 numbers", 13, MUT, "start", cls="fade", d=t_big),
       f'<rect class="grow" style="--d:{t_big + 0.2:.2f}s" x="16" y="241" width="328" height="16" rx="4" fill="{CORAL}"/>',
       txt(344, 275, "about 450,000,000 looks", 14, CORAL, "end", bold=True, cls="fade", d=Wd(T5, 4, "four")),
       txt(16, 292, "extra memory: almost none", 13, LIME, "start", bold=True, cls="fade", d=S(T5, 5))]
figs["SearchCost"] = "\n".join(c5)

# ---------- A step up: the set of numbers still waiting ----------
T6 = "Keep only the numbers still waiting."
ev_set, ans_set = trace_set(NUMS)
assert ans_set == ALONE
ev_t = [S(T6, 3), Wd(T6, 4, "three"), Wd(T6, 4, "ten"), Wd(T6, 5, "remove"), S(T6, 6),
        Wd(T6, 7, "Three") + 0.3, Wd(T6, 7, "ten") + 0.3]
assert not MAN or all(a < b for a, b in zip(ev_t, ev_t[1:])), ev_t
t_only = Wd(T6, 8, "five")
ws = [g("up", 0.2, row(22, NUMS, h=40)),
      f'<g class="fade" style="--d:{ev_t[0] - 0.2:.2f}s">'
      + walk(tri(ccx[-1], 18), [(ev_t[m] - 0.1, ccx[m - 1] - ccx[m]) for m in range(1, N)]) + "</g>",
      swap_text(180, 94, [f"{v} arrives: {act} it" for v, act, _ in ev_set], ev_t, fs=18,
                fills=[LIME if act == "add" else CORAL for _, act, _ in ev_set]),
      g("fade", S(T6, 1) + 0.4, f'<rect x="20" y="108" width="320" height="100" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
        + txt(34, 130, "set: still waiting", 14, LIME, "start", bold=True))]
SLOT = {8: 58, 3: 128, 10: 198, 5: 268}
for v, x in SLOT.items():
    add = next(t for (w, act, _), t in zip(ev_set, ev_t) if w == v and act == "add")
    rem = next((t for (w, act, _), t in zip(ev_set, ev_t) if w == v and act == "remove"), None)
    body = g("pop", add + 0.1, cell(x - 4, 146, 44, 44, v, "on", 20))
    ws.append(out(rem + 0.25, body) if rem else body)
ws.append(g("pop", t_only, cell(SLOT[5] - 4, 146, 44, 44, 5, "hit", 20)))
ws.append(txt(180, 234, "one look at the set per number", 14, MUT, cls="fade", d=S(T6, 2)))
ws.append(g("pop", t_only + 0.3, txt(180, 272, "answer: 5", 26, LW, bold=True, code=True)))
figs["WaitingSet"] = "\n".join(ws)

# ---------- The cost of the set: it can grow to half the list ----------
T7 = "One pass, but the set can grow large."
ev_g, ans_g = trace_set(GROWS)
sizes = [len(e[2]) for e in ev_g]
assert ans_g == 2 and sizes == [1, 2, 3, 4, 5, 4, 3, 2, 1]
M = len(GROWS)
GW, GG = 32, 5
gx = lambda i: x0_for(M, GW, GG) + i * (GW + GG)
t_first, t_full = S(T7, 2), S(T7, 3)
bar_t = spread(t_first + 0.3, t_full + 0.6, 5) + spread(E(T7, 3) + 0.1, E(T7, 3) + 1.0, 4)
assert not MAN or all(a < b for a, b in zip(bar_t, bar_t[1:])), bar_t
BASE, UNIT = 190, 20
sg = [g("up", 0.2, row(34, GROWS, w=GW, gap=GG, h=32, fs=15)),
      txt(180, 20, "a list of nine numbers", 13, cls="fade", d=0.3),
      txt(gx(0), 86, "numbers waiting in the set", 13, MUT, "start", cls="fade", d=t_first),
      f'<rect class="fade" style="--d:{t_first:.2f}s" x="14" y="{BASE}" width="332" height="2" fill="{MUT}"/>']
for i, (sz, t) in enumerate(zip(sizes, bar_t)):
    fill = CORAL if sz == 5 else LW
    sg.append(g("up", t, f'<rect x="{gx(i):g}" y="{BASE - sz * UNIT}" width="{GW}" height="{sz * UNIT}" rx="4" fill="{fill}"/>'
                + txt(gx(i) + GW / 2, BASE - sz * UNIT + 16, str(sz), 14, INK if sz == 5 else G, bold=True, code=True)))
sg += [txt(180, 218, "30,000 numbers: about 30,000 steps", 14, LIME, bold=True, cls="fade", d=Wd(T7, 1, "so")),
       txt(180, 244, "but up to 15,000 waiting at once", 16, CORAL, bold=True, cls="pop", d=Wd(T7, 4, "fifteen")),
       caption("Memory grows with the list.", S(T7, 5), y=280, color=CORAL)]
figs["SetCost"] = "\n".join(sg)

# ---------- The key idea: a pair cancels, zero changes nothing ----------
T8 = "Let each pair cancel itself."
t_xor, t_self, t_zero = S(T8, 1), Wd(T8, 2, "zero"), Wd(T8, 2, "zero", 2)
t_all, t_pat, t_why = S(T8, 3), S(T8, 4), S(T8, 5)

def column(x0, a, b, lab_a, lab_b, t, res_label):
    r = a ^ b
    res = []
    for k, (v, lab, y) in enumerate(((a, lab_a, 40), (b, lab_b, 74))):
        res.append(g("up", t + 0.2 * k, txt(x0 + 24, y + 20, lab, 16, LW, "end", bold=True, code=True)
                     + "".join(cell(x0 + 30 + j * 29, y, 26, 28, bit, "on" if bit else "off", 15) for j, bit in enumerate(bits4(v)))))
    res.append(f'<rect class="fade" style="--d:{t + 0.4:.2f}s" x="{x0 + 28}" y="108" width="118" height="2" fill="{MUT}"/>')
    for j, bit in enumerate(bits4(r)):
        res.append(g("pop", t + 0.6 + 0.12 * j, cell(x0 + 30 + j * 29, 116, 26, 28, bit, "hit" if bit else "off", 15)))
    res.append(g("pop", t + 1.1, txt(x0 + 87, 170, res_label, 18, LIME, bold=True, code=True)))
    return res

ki = [txt(180, 20, "XOR: 1 only where the bits differ", 14, LW, bold=True, cls="fade", d=t_xor)]
ki += column(8, 10, 10, "10", "10", t_self - 0.9, "10 ^ 10 = 0")
ki += column(188, 5, 0, "5", "0", t_zero - 0.6, "5 ^ 0 = 5")
ki += [g("pop", t_all + 0.4, txt(180, 200, "every pair disappears", 16, LIME, bold=True)),
       g("up", t_pat, f'<rect x="40" y="212" width="280" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
         + txt(180, 235, "Coding Patterns, Part 13", 14, MUT) + txt(180, 257, "Bitwise XOR", 17, LIME, bold=True)),
       caption("Why is one number enough?", t_why, y=290, color=MUT, fs=14)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: four switches, one per bit ----------
T9 = "Four switches, one for each bit."
t_bits, t_four, t_has = S(T9, 1), S(T9, 2), S(T9, 3)
t_order = S(T9, 4)
t_10, t_5, t_10b, t_end9 = Wd(T9, 5, "turns"), Wd(T9, 6, "turns"), Wd(T9, 7, "turns"), S(T9, 8)
steps = [0, 10, 10 ^ 5, 10 ^ 5 ^ 10]
assert steps == [0, 10, 15, 5]
st_t = [t_bits, t_10, t_5, t_10b]
fs_ = [swap_text(180, 28, ["number = four bits", "10 = 1 0 1 0", "5 = 0 1 0 1", "10 = 1 0 1 0 again"],
                 [t_bits, S(T9, 5), S(T9, 6), S(T9, 7)], fs=19)]
# which switches the current number flips
for num, t0, t1 in ((10, S(T9, 5), S(T9, 6) - 0.1), (5, S(T9, 6), S(T9, 7) - 0.1), (10, S(T9, 7), t_end9 - 0.1)):
    marks = "".join(tri(SWX[b], 66, LIME) for b in range(4) if bits4(num)[b])
    fs_.append(out(t1, g("fade", t0, marks)))
fs_.append(switch_bank(92, steps, st_t, label_d=t_four))
# the label sits above the pointers
fs_.append(out(t_order - 0.05, g("fade", t_has, txt(180, 46, "a 1 means: flip that switch", 13))))
fs_.append(g("fade", t_order, txt(180, 46, "only the number of flips counts", 13, LIME)))
# tracks of each switch: what flipped it
for k, (num, t) in enumerate(((10, t_10), (5, t_5), (10, t_10b))):
    y = 168 + k * 24
    fs_.append(txt(16, y + 6, f"{num}", 14, LW, "start", bold=True, code=True, cls="fade", d=t))
    for b in range(4):
        if bits4(num)[b]:
            fs_.append(g("pop", t + 0.15, f'<circle cx="{SWX[b]}" cy="{y}" r="8" fill="{LIME if num == 5 else LW}"/>'))
fs_.append(g("fade", t_10b + 0.6, f'<path d="M{SWX[0]} 177 V207 M{SWX[2]} 177 V207" stroke="{MUT}" stroke-width="2.5"/>'))
fs_.append(g("pop", t_end9 + 0.2, txt(180, 262, "left on: 4 + 1 = 5", 22, LIME, bold=True, code=True)))
fs_.append(caption("A pair flips the same switches twice.", t_end9 + 0.9, y=288, color=MUT, fs=14))
figs["FourSwitches"] = "\n".join(fs_)

# ---------- The walk: every number flips its switches ----------
T10 = "Run the whole list through the switches."
ev_x, ans_x = trace_xor(NUMS)
assert ans_x == ALONE and [e[2] for e in ev_x] == [8, 11, 1, 9, 12, 15, 5]
words = ["eight", "eleven", "one", "nine", "twelve", "fifteen", "five"]
arr = [S(T10, 2 + i) + 0.05 for i in range(N)]
chg = [Wd(T10, 2 + i, words[i], n=2 if words[i] == "eight" and i == 0 else 1) - 0.15 for i in range(N)]
assert not MAN or all(a < c for a, c in zip(arr, chg)), (arr, chg)
res = [0] + [e[2] for e in ev_x]
res_t = [S(T10, 1)] + chg
eq_v, eq_t = ["start: 0"], [S(T10, 1)]
for i, (x, before, after) in enumerate(ev_x):
    eq_v += [f"{before} ^ {x} = ?", f"{before} ^ {x} = {after}"]
    eq_t += [arr[i], chg[i]]
WY = 22
wk = [g("up", 0.2, row(WY, NUMS, h=38)),
      g("fade", arr[0], walk(tri(ccx[-1], WY - 4), [(arr[i] - 0.1, ccx[i - 1] - ccx[i]) for i in range(1, N)])),
      swap_text(180, 90, eq_v, eq_t, fs=20),
      switch_bank(122, res, res_t),
      f'<rect x="80" y="196" width="200" height="58" rx="12" fill="{P}"/>',
      txt(96, 230, "result", 13, MUT, "start", cls="fade", d=res_t[0]),
      swap_text(214, 238, [str(r) for r in res], res_t, fs=36, fills=[LW] * N + [LIME]),
      g("pop", E(T10, 8) + 0.1, txt(180, 282, "only 5 survives", 20, LIME, bold=True))]
figs["Walk"] = "\n".join(wk)

# ---------- The code: must match solution.single_number line for line ----------
CODE = [
    (0, [("def ", K), ("single_number(nums):", W)]),
    (1, [("result ", W), ("= ", W), ("0", LIME)]),
    (1, [("for ", K), ("x ", W), ("in ", K), ("nums:", W)]),
    (2, [("result ^= x", LIME)]),
    (1, [("return ", K), ("result", W)]),
]
src_lines = inspect.getsource(solution.single_number).rstrip("\n").split("\n")
shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in CODE]
assert shown == src_lines, (shown, src_lines)
T11 = "The whole solution is one loop."
cues = [((1, 1), S(T11, 1)), ((2, 3), S(T11, 2)), ((3, 3), S(T11, 3)), ((4, 4), S(T11, 4))]
Y0, LH = 10, 30
bars = []
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 20
    hgt = (b - a + 1) * LH - 3
    rect = g("fade", t, f'<rect x="14" y="{y}" width="332" height="{hgt}" rx="5" fill="{MID}"/>')
    if k < len(cues) - 1:
        rect = out(cues[k + 1][1] - 0.05, rect)
    bars.append(rect)
figs["Code"] = "\n".join([
    code_window(CODE, y0=Y0, lh=LH, fs=16, h=len(CODE) * LH + 36, under=bars),
    g("pop", S(T11, 3), f'<rect x="80" y="212" width="200" height="40" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      + txt(180, 238, "^ means XOR", 17, LIME, bold=True, code=True)),
    caption("One variable, one pass.", E(T11, 4) + 0.2, y=280)])

# ---------- The cost: old against new ----------
T12 = "One pass, and one number of memory."
c_scan, c_set, c_xor, c_both = S(T12, 1), S(T12, 2), S(T12, 3), S(T12, 4)

def bar(y, w, color, t):
    return f'<rect class="grow" style="--d:{t:.2f}s" x="112" y="{y}" width="{w:g}" height="16" rx="{min(4, w / 2):g}" fill="{color}"/>'

# drawn to scale: 450,000,000 looks against 30,000 steps, and 15,000 numbers against one
TW = 232
step_w = max(3, TW * 29_999 / 449_970_000)
cost = [txt(16, 18, "time, 30,000 numbers", 14, LW, "start", bold=True, cls="fade", d=0.2)]
for name, y, w, color, t, label, lt in (
        ("search", 28, TW, CORAL, c_scan, "about 450,000,000 looks", Wd(T12, 1, "four")),
        ("set", 66, step_w, LW, c_set, "about 30,000 steps", Wd(T12, 2, "thirty")),
        ("XOR loop", 104, step_w, LIME, c_xor, "about 30,000 steps", Wd(T12, 3, "thirty"))):
    cost.append(txt(16, y + 13, name, 14, MUT, "start", cls="fade", d=t))
    cost.append(bar(y, w, color, t + 0.1))
    cost.append(txt(112, y + 32, label, 13, color, "start", bold=True, cls="fade", d=lt))
cost.append(txt(16, 166, "extra memory", 14, LW, "start", bold=True, cls="fade", d=c_scan + 0.6))
for name, y, w, color, t, label in (
        ("search", 176, 3, LIME, c_scan + 0.8, "a few counters"),
        ("set", 204, TW, CORAL, Wd(T12, 2, "fifteen"), "up to 15,000 numbers"),
        ("XOR loop", 232, max(3, TW / 15_000), LIME, Wd(T12, 3, "one"), "one number")):
    cost.append(txt(16, y + 13, name, 14, MUT, "start", cls="fade", d=t))
    cost.append(bar(y, w, color, t + 0.1))
    if w == TW:
        cost.append(txt(336, y + 13, label, 13, INK, "end", bold=True, cls="fade", d=t + 0.7))
    else:
        cost.append(txt(124, y + 13, label, 13, color, "start", bold=True, cls="fade", d=t + 0.3))
cost.append(caption("XOR meets both demands.", c_both, y=282))
figs["Cost"] = "\n".join(cost)

# ---------- Watch out: three copies do not cancel ----------
T13 = "The others must come in pairs."
BAD = [6, 6, 6, 9]
assert solution.single_number(BAD) == 15 and 15 not in BAD
t_three, t_list, t_gives, t_not = S(T13, 1), S(T13, 2), Wd(T13, 2, "give"), Wd(T13, 2, "not")
t_two, t_third, t_check = S(T13, 3), Wd(T13, 3, "third"), S(T13, 4)
bw, bg = 56, 16
bx = lambda i: x0_for(4, bw, bg) + i * (bw + bg)
wo = [g("up", t_three, "".join(cell(bx(i), 34, bw, 46, v, "on", 22) for i, v in enumerate(BAD))),
      txt(180, 22, "a list that breaks the promise", 14, CORAL, bold=True, cls="fade", d=t_three),
      g("pop", t_gives, txt(180, 122, "result: 15", 28, LW, bold=True, code=True)),
      g("pop", t_not, txt(180, 148, "15 is not in the list", 15, CORAL, bold=True)),
      draw_path(f"M{bx(0) + bw / 2:g} 84 v8 H{bx(1) + bw / 2:g} v-8", t_two, LIME, 2.5),
      g("fade", t_two + 0.4, cell(bx(0), 34, bw, 46, 6, "off", 22) + cell(bx(1), 34, bw, 46, 6, "off", 22))]
wo.append(g("pop", t_third, ring(bx(2), 34, bw, 46, CORAL) + ring(bx(3), 34, bw, 46, CORAL)))
for k, (v, lab) in enumerate(((6, "6"), (9, "9"), (15, "15"))):
    y = 162 + k * 32 + (6 if k == 2 else 0)
    t = t_third + 0.4 * k + 0.3
    wo.append(g("up", t, txt(108, y + 19, lab, 16, LW, "end", bold=True, code=True)
                + "".join(cell(120 + j * 32, y, 28, 26, bit, ("bad" if k == 2 else "on") if bit else "off", 15)
                          for j, bit in enumerate(bits4(v)))))
wo.append(f'<rect class="fade" style="--d:{t_third + 0.9:.2f}s" x="116" y="224" width="132" height="2" fill="{MUT}"/>')
wo.append(caption("Exact pairs only.", t_check, y=290))
figs["ThreeCopies"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'<[^>]*class="[^"]*"[^>]*class=', body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
