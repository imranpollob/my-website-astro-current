"""Generate the lc-koko-eating-bananas short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-koko-eating-bananas/figures.py src/components/shorts/figures/lc-koko-eating-bananas
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import hours_needed, hours_rounded_down, trace_search, trace_try_each  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-koko-eating-bananas"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

PILES, H = [9, 5, 12, 8], 6
ANSWER = solution.min_speed(PILES, H)
TOP = max(PILES)
assert ANSWER == 8 and TOP == 12 and solution.min_speed_try_each(PILES, H) == 8


def per_pile(k, piles=PILES):
    return [hours_needed([p], k) for p in piles]


def total(k):
    return hours_needed(PILES, k)


# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, occ=1, default=1.0):
    """Start time of the occ-th spoken run of phrase on the card whose narration starts with title.

    Without a manifest the default is used. With one, a missed cue fails loudly.
    """
    if not MAN:
        return default
    c = next(c for c in MAN if c["text"].startswith(title))
    toks = [norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (title, len(toks), len(c["words"]))
    p = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (title, phrase, occ, hits)
    return c["words"][hits[occ - 1]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def cell(x, y, w, h, v, state="on", fs=13, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "hid": (P, MUT)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = (f' class="{cl}"' if cl else "") + (f' style="--d:{d:.2f}s"' if d is not None else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=282, color=LIME, fs=15):
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def walk(inner, hops):
    """Wrap inner (drawn at its final place) so it starts away and steps in.
    hops: (delay, dx) in time order; dx is the offset before that hop."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fills=None, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        el = txt(x, y, v, fs, fills[k] if fills else LW, anchor=anchor, bold=True, code=code, cls="fade", d=t)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "".join(parts)


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-7 10 h14 z" fill="{color}"/>' + txt(x, y + 25, label, 13, color, bold=True))


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-7 -10 h14 z" fill="{color}"/>' + txt(x, y - 15, label, 13, color, bold=True))


def panel(x, y, w, h, d, stroke=None, cls="up"):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


# ---------- the speed row: one cell per speed from 1 to the biggest pile ----------
SPEEDS = list(range(1, TOP + 1))
CW, CH, STEP = 26, 36, 28
X0 = (360 - (TOP * CW + (TOP - 1) * (STEP - CW))) / 2


def X(k):
    """Left edge of speed k's cell."""
    return X0 + (k - 1) * STEP


def CX(k):
    return X(k) + CW / 2


def speed_cell(k, y, state="on", label=None, cls="", d=None, h=CH):
    return cell(X(k), y, CW, h, k if label is None else label, state, 13, cls, d)


def speed_row(y, states=None, h=CH):
    states = states or {}
    return "".join(speed_cell(k, y, states.get(k, "on"), h=h) for k in SPEEDS)


def ring(k, y, h=CH, color=LIME):
    return (f'<rect x="{X(k) - 3:g}" y="{y - 3:g}" width="{CW + 6}" height="{h + 6}" rx="8" fill="none" '
            f'stroke="{color}" stroke-width="2.5"/>')


def bracket_under(k0, k1, y, color, d, label=""):
    x1, x2 = X(k0), X(k1) + CW
    out = (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y - 6} V{y} H{x2:g} V{y - 6}" fill="none" '
           f'stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
    if label:
        out += txt((x1 + x2) / 2, y + 17, label, 13, color, bold=True, cls="fade", d=d + 0.2)
    return out


# ---------- piles of bananas ----------
PX = [57, 139, 221, 303]  # pile centres


def banana(cx, y, color):
    """One banana, 30 wide, lying in a slot whose top is y."""
    return (f'<path d="M{cx - 15:g} {y + 1:g} Q{cx:g} {y + 15:g} {cx + 15:g} {y + 1:g} '
            f'Q{cx:g} {y + 7:g} {cx - 15:g} {y + 1:g} Z" fill="{color}"/>')


def pile(cx, base, n, dy, color=LIME):
    """n bananas stacked up from base; banana j (0 = top) is at pile_y(base, n, dy, j)."""
    return "".join(banana(cx, pile_y(base, n, dy, j), color) for j in range(n))


def pile_y(base, n, dy, j):
    return base - (n - j) * dy


def piles(base, dy, d0=0.2, step=0.15, labels=True, ly=18):
    out = []
    for i, (cx, n) in enumerate(zip(PX, PILES)):
        body = pile(cx, base, n, dy)
        if labels:
            body += txt(cx, base + ly, str(n), 16, LW, bold=True, code=True)
        out.append(g("up", d0 + step * i, body))
    return "".join(out)


figs = {}

# ---------- Cover (its final state is the thumbnail) ----------
figs["Cover"] = "\n".join([
    txt(180, 34, "4 piles, 6 hours", 16, MUT, bold=True, cls="fade", d=0.1),
    piles(194, 11, 0.2),
    f'<path class="fade" style="--d:.8s" d="M24 197 H336" stroke="{MID}" stroke-width="2"/>',
    g("pop", 1.3, f'<rect x="66" y="236" width="228" height="48" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      + txt(180, 268, "slowest speed: 8", 22, LIME, bold=True, code=True)),
])

# ---------- The problem ----------
T = "Eat every pile before the guards return."
t_piles = at(T, "Koko has", default=2.4)
t_guards = at(T, "The guards", default=6.0)
t_speed = at(T, "She picks", default=8.4)
t_want = at(T, "We want", default=12.0)
p = [piles(146, 10, t_piles, 0.45)]
p.append(txt(16, 192, "guards back in", 14, MUT, anchor="start", bold=True, cls="fade", d=t_guards))
for k in range(H):
    p.append(cell(136 + k * 35, 176, 31, 24, f"h{k + 1}", "hid", 12, "pop", t_guards + 0.2 + 0.14 * k))
p.append(g("up", t_speed, f'<rect x="16" y="214" width="328" height="34" rx="10" fill="{P}"/>'
            + txt(180, 236, "one speed: k bananas an hour", 14, LW, bold=True)))
p.append(caption("Smallest k that finishes in time?", t_want, y=278))
figs["TheProblem"] = "\n".join(p)

# ---------- Each hour goes to one pile ----------
T = "Each hour goes to just one pile."
t_try = at(T, "Try eight", default=2.6)
t_nine = at(T, "The nine pile", default=4.0)
t_left = at(T, "because one", default=5.6)
t_not = at(T, "She does not", default=7.2)
t_five = at(T, "Five takes", default=9.4)
t_twelve = at(T, "twelve takes", default=10.8)
t_eight = at(T, "and eight takes", default=12.2)
t_six = at(T, "That is six", default=13.6)
K = 8
# hour by hour, pile by pile: (pile index, bananas already eaten, bananas eaten this hour)
hours = []
for i, n in enumerate(PILES):
    eaten = 0
    while eaten < n:
        take = min(K, n - eaten)
        hours.append((i, eaten, take))
        eaten += take
assert len(hours) == H and [h[2] for h in hours] == [8, 1, 5, 8, 4, 8]
assert [h[0] for h in hours] == [0, 0, 1, 2, 2, 3]
when = [t_nine, t_left, t_five, t_twelve, t_twelve + 0.55, t_eight]
assert when == sorted(when) and when[-1] < t_six
BASE, DY = 158, 11
hb = [txt(180, 20, "speed 8: up to 8 bananas an hour", 14, LW, bold=True, cls="fade", d=t_try),
      piles(BASE, DY, 0.2)]
for (i, done, take), t in zip(hours, when):
    n = PILES[i]
    hb.append(g("fade", t, "".join(banana(PX[i], pile_y(BASE, n, DY, j), MID) for j in range(done, done + take))))
for k, ((i, done, take), t) in enumerate(zip(hours, when)):
    x = 16 + k * 55
    hb.append(g("pop", t, f'<rect x="{x}" y="198" width="51" height="56" rx="8" fill="{P}"/>'
                + txt(x + 25.5, 217, f"hour {k + 1}", 12, MUT)
                + txt(x + 25.5, 242, str(take), 20, LW, bold=True, code=True)))
hb.append(g("out", t_five, g("fade", t_not, f'<rect x="71" y="198" width="51" height="56" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
                             + txt(96, 190, "only 1", 13, CORAL, bold=True))))
hb.append(caption("6 hours. Just in time ✓", t_six, y=282))
figs["HourByHour"] = "\n".join(hb)

# ---------- The rules ----------
T = "Ten thousand piles, a billion bananas each."
t_many = at(T, "There can", default=2.6)
t_big = at(T, "one pile can", default=4.4)
t_every = at(T, "Every pile needs", default=6.6)
t_so = at(T, "So the speed", default=10.0)
t_range = at(T, "The answer lies", default=13.0)
assert hours_needed(PILES, TOP) == len(PILES) == 4 <= H
r = []
for x, big, small, t in [(16, "10,000", "piles at most", t_many), (184, "1,000,000,000", "bananas in a pile", t_big)]:
    r.append(g("up", t, f'<rect x="{x}" y="14" width="160" height="58" rx="12" fill="{P}"/>'
               + txt(x + 80, 40, big, 18, LW, bold=True, code=True) + txt(x + 80, 60, small, 13, MUT)))
r.append(txt(180, 98, "one hour per pile, at least", 14, LW, bold=True, cls="fade", d=t_every))
for i, n in enumerate(PILES):
    r.append(cell(62 + i * 62, 108, 50, 30, n, "on", 14, "pop", t_every + 0.3 + 0.25 * i))
    r.append(txt(87 + i * 62, 156, "1 h", 13, LIME, bold=True, code=True, cls="fade", d=t_so + 0.2 * i))
r.append(txt(180, 184, "speed 12: 4 hours ≤ 6 ✓", 15, LIME, bold=True, code=True, cls="fade", d=t_so + 1.0))
r.append(f'<path class="draw" style="--d:{t_range:.2f}s" pathLength="1" d="M48 234 H312" stroke="{LIME}" stroke-width="5" stroke-linecap="round" fill="none"/>')
for x, big, small, t in [(48, "1", "slowest", t_range), (312, "12", "biggest pile", t_range + 0.5)]:
    r.append(g("pop", t, f'<circle cx="{x}" cy="234" r="9" fill="{LW}"/>' + txt(x, 220, big, 16, LW, bold=True, code=True)
               + txt(x, 262, small, 13, MUT)))
r.append(caption("The answer is somewhere in here.", t_range + 1.0, y=290, fs=14))
figs["TheRules"] = "\n".join(r)

# ---------- Think first ----------
T = "If nine is fast enough, what else is?"
t_at = at(T, "At nine", default=2.6)
t_five_h = at(T, "in five hours", default=5.0)
t_ontime = at(T, "That is on time", default=6.4)
t_before = at(T, "Before you try", default=8.0)
t_think = at(T, "think about", default=10.4)
assert per_pile(9) == [1, 1, 2, 1] and total(9) == 5
tf = [txt(180, 24, "speed 9", 16, LW, bold=True, cls="fade", d=t_at)]
for i, (n, hrs) in enumerate(zip(PILES, per_pile(9))):
    tf.append(cell(62 + i * 62, 36, 50, 30, n, "on", 14, "up", t_at + 0.2 * i))
    tf.append(txt(87 + i * 62, 86, f"{hrs} h", 14, LIME, bold=True, code=True, cls="fade", d=t_at + 0.8 + 0.25 * i))
tf.append(txt(180, 118, "1 + 1 + 2 + 1 = 5 hours", 17, LW, bold=True, code=True, cls="fade", d=t_five_h))
tf.append(txt(180, 144, "limit 6: on time ✓", 14, LIME, bold=True, cls="fade", d=t_ontime))
RY = 178
tf.append(txt(16, RY - 10, "speeds", 13, MUT, anchor="start", cls="fade", d=0.3))
tf.append(g("up", 0.3, speed_row(RY)))
tf.append(speed_cell(9, RY, "hit", cls="pop", d=t_ontime))
for j, k in enumerate((10, 11, 12)):
    tf.append(speed_cell(k, RY, "hid", "?", cls="pop", d=t_before + 0.35 * j))
tf.append(bracket_under(10, 12, RY + CH + 10, LW, t_think, ""))
tf.append(txt(344, RY + CH + 30, "and these?", 15, LW, anchor="end", bold=True, cls="fade", d=t_think + 0.2))
tf.append(caption("Do you need to try them?", t_think + 1.0, y=282))
figs["ThinkFaster"] = "\n".join(tf)

# ---------- The obvious way 1: count the hours for one speed ----------
T = "First, count the hours for one speed."
t_take = at(T, "Take four", default=2.6)
t_cut = at(T, "Cut each", default=4.2)
t_each = [at(T, "Nine takes", default=7.8), at(T, "five takes", default=9.2),
          at(T, "twelve takes", default=10.6), at(T, "and eight takes", default=12.0)]
t_ten = at(T, "Ten hours", default=13.6)
t_slow = at(T, "so four", default=15.6)
assert per_pile(4) == [3, 2, 3, 2] and total(4) == 10
U, BX = 19, 56  # pixels per banana, left edge of the bars
ch = [txt(180, 24, "speed 4: bites of up to 4", 15, LW, bold=True, cls="fade", d=t_take)]
for i, n in enumerate(PILES):
    y = 42 + i * 44
    ch.append(txt(30, y + 22, str(n), 17, LW, bold=True, code=True, cls="fade", d=0.2 + 0.12 * i))
    ch.append(g("fade", t_cut - 0.6, f'<rect x="{BX}" y="{y + 4}" width="{n * U - 3}" height="26" rx="5" fill="{MID}"/>'))
    left, j = n, 0
    while left:
        take = min(4, left)
        ch.append(g("pop", t_each[i] + 0.3 * j,
                    f'<rect x="{BX + 4 * U * j}" y="{y + 4}" width="{take * U - 3}" height="26" rx="5" fill="{LIME if take == 4 else LW}"/>'
                    + txt(BX + 4 * U * j + (take * U - 3) / 2, y + 22, str(take), 14, G, bold=True, code=True)))
        left -= take
        j += 1
    assert j == per_pile(4)[i]
    ch.append(txt(344, y + 22, f"{j} h", 16, LIME, anchor="end", bold=True, code=True, cls="fade", d=t_each[i] + 0.3 * j))
ch.append(txt(180, 244, "3 + 2 + 3 + 2 = 10 hours", 17, LW, bold=True, code=True, cls="fade", d=t_ten))
ch.append(caption("10 > 6: speed 4 is too slow ✗", t_slow, y=280, color=CORAL))
figs["CountHours"] = "\n".join(ch)

# ---------- The obvious way 2: try each speed ----------
T = "Then try speed one, two, three and up."
tries = trace_try_each(PILES, H)
assert tries == [(1, 34), (2, 18), (3, 12), (4, 10), (5, 8), (6, 7), (7, 7), (8, 6)]
t_start = at(T, "Start at", default=2.8)
t_two = at(T, "Two takes", default=6.0)
t_three = at(T, "Three takes", default=7.4)
t_keep = at(T, "Keep going", default=8.8)
t_seven = at(T, "Seven still", default=11.6)
t_eight = at(T, "Eight takes", default=13.6)
t_count = at(T, "That was", default=16.0)
look_t = [t_start + 0.4, t_two, t_three, t_keep, t_keep + 0.7, t_keep + 1.4, t_seven, t_eight]
assert look_t == sorted(look_t) and look_t[-1] < t_count
RY = 46
te = [txt(16, 30, "speed", 14, MUT, anchor="start", bold=True, cls="fade", d=0.2), g("up", 0.3, speed_row(RY))]
for k, hrs in tries[:-1]:
    te.append(speed_cell(k, RY, "bad", cls="fade", d=look_t[k - 1] + 0.35))
te.append(speed_cell(8, RY, "hit", cls="pop", d=look_t[-1] + 0.3))
te.append(walk(ptr_up(CX(8), RY + CH + 6, "try"), [(look_t[k], -STEP) for k in range(1, 8)]))
# hours bar, true to scale, against the six hour limit
U, BX, BY = 9, 24, 164
assert BX + 34 * U <= 344
te.append(txt(BX, BY - 14, "hours needed:", 14, MUT, anchor="start", bold=True, cls="fade", d=t_start))
te.append(swap_text(136, BY - 12, [str(h) for _, h in tries], look_t, fs=22, anchor="start",
                    fills=[CORAL] * 7 + [LIME]))
for k, (_, hrs) in enumerate(tries):
    bar = f'<rect class="fade" style="--d:{look_t[k]:.2f}s" x="{BX}" y="{BY}" width="{hrs * U}" height="30" rx="5" fill="{CORAL if hrs > H else LIME}"/>'
    if k < len(tries) - 1:
        bar = g("out", look_t[k + 1] - 0.05, bar)
    te.append(bar)
lx = BX + H * U
te.append(g("fade", t_start, f'<path d="M{lx} {BY - 6} V{BY + 40}" stroke="{LW}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + txt(lx, BY + 58, "limit 6", 13, LW, bold=True)))
te.append(caption("8 tries, so the answer is 8.", t_count, y=274))
figs["TryEach"] = "\n".join(te)

# ---------- The cost of trying each speed ----------
T = "Every new speed counts every pile again."
t_ans = at(T, "The answer can", default=2.8)
t_reads = at(T, "each try reads", default=5.6)
t_tril = at(T, "That is up", default=7.8)
t_yet = at(T, "Yet six", default=10.0)
t_told = at(T, "already told", default=11.8)
t_well = at(T, "one to five", default=13.0)
assert 10**9 * 10**4 == 10**13 and total(6) == 7
rc = [g("up", t_ans, f'<rect x="16" y="14" width="328" height="112" rx="12" fill="{P}"/>'),
      txt(32, 44, "tries", 14, MUT, anchor="start", cls="fade", d=t_ans),
      txt(328, 44, "up to 1,000,000,000", 15, LW, anchor="end", bold=True, code=True, cls="fade", d=t_ans + 0.2),
      txt(32, 72, "piles each try", 14, MUT, anchor="start", cls="fade", d=t_reads),
      txt(328, 72, "× 10,000", 15, LW, anchor="end", bold=True, code=True, cls="fade", d=t_reads + 0.2),
      f'<path class="draw" style="--d:{t_tril - 0.2:.2f}s" pathLength="1" d="M32 84 H328" stroke="{MUT}" stroke-width="1.5" fill="none"/>',
      txt(328, 112, "10,000,000,000,000", 18, CORAL, anchor="end", bold=True, code=True, cls="pop", d=t_tril),
      txt(32, 112, "steps", 14, MUT, anchor="start", cls="fade", d=t_tril)]
RY = 168
rc.append(txt(180, 150, "speed 6 takes 7 hours: too slow", 14, LW, bold=True, cls="fade", d=t_yet))
rc.append(g("up", t_yet, speed_row(RY)))
rc.append(speed_cell(6, RY, "bad", cls="pop", d=t_yet + 0.5))
rc.append(g("pop", t_yet + 0.5, ring(6, RY, color=CORAL)))
for j, k in enumerate((5, 4, 3, 2, 1)):
    rc.append(speed_cell(k, RY, "bad", cls="pop", d=max(t_told, t_well - 0.6) + 0.18 * j))
rc.append(bracket_under(1, 5, RY + CH + 12, CORAL, t_well + 0.4, "slower: also too slow"))
rc.append(caption("Trying them one by one wastes this.", t_well + 1.6, y=284, color=CORAL, fs=14))
figs["RepeatCost"] = "\n".join(rc)

# ---------- The key idea ----------
T = "Search the speeds, not the piles."
t_line = at(T, "Line up", default=4.6)
t_slow = at(T, "First they", default=6.2)
t_fast = at(T, "then they are", default=8.2)
t_flip = at(T, "flips only", default=10.6)
t_mid = at(T, "check the middle", default=12.2)
t_drop = at(T, "and drop", default=13.8)
assert [total(k) <= H for k in SPEEDS] == [False] * 7 + [True] * 5
RY = 100
ki = [txt(180, 28, "every speed, in order", 15, LW, bold=True, cls="fade", d=t_line),
      g("up", 0.3, speed_row(RY))]
for k in range(1, 8):
    ki.append(speed_cell(k, RY, "bad", "✗", cls="fade", d=t_slow + 0.1 * (k - 1)))
for k in range(8, 13):
    ki.append(speed_cell(k, RY, "hit", "✓", cls="fade", d=t_fast + 0.1 * (k - 8)))
for k in SPEEDS:
    ki.append(txt(CX(k), RY + CH + 17, str(k), 12, MUT, code=True, cls="fade", d=t_slow))
ki.append(bracket_under(1, 7, RY + CH + 30, CORAL, t_slow + 0.3, "too slow"))
ki.append(bracket_under(8, 12, RY + CH + 30, LIME, t_fast + 0.3, "fast enough"))
fx = X(8) - 1
ki.append(g("fade", t_flip, g("drop", t_flip, f'<path d="M{fx:g} {RY - 14} V{RY + CH + 4}" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'
                              + txt(fx, RY - 24, "one flip", 14, LW, bold=True))))
ki.append(g("pop", t_mid, ring(6, RY) + txt(CX(6), RY - 10, "mid", 13, LIME, bold=True)))
ki.append(g("fade", t_drop, f'<rect x="{X(1) - 3:g}" y="{RY - 3}" width="{5 * STEP + CW + 6}" height="{CH + 6}" rx="8" fill="{G}" opacity=".72"/>'))
ki.append(txt(180, 238, "6 is too slow: drop 1 to 6", 14, LW, bold=True, cls="fade", d=t_drop + 0.4))
ki.append(caption("The answer is the first ✓.", t_drop + 1.2, y=276))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: hours for every speed, true to scale ----------
T = "A faster speed never needs more hours."
t_raise = at(T, "Raise the speed", default=2.8)
t_total = at(T, "So the total", default=5.4)
t_fits = at(T, "Once one speed fits", default=8.2)
t_slower = at(T, "Once one is too slow", default=11.8)
vals = [total(k) for k in SPEEDS]
assert vals == [34, 18, 12, 10, 8, 7, 7, 6, 5, 5, 5, 4] and all(a >= b for a, b in zip(vals, vals[1:]))
BASE, SC = 222, 5.4
assert vals[0] * SC < 190
wf = [txt(344, 22, "hours at each speed", 14, LW, anchor="end", bold=True, cls="fade", d=0.2),
      f'<path d="M{X0 - 4:g} {BASE} H{X(TOP) + CW + 4:g}" stroke="{MUT}" stroke-width="1.5"/>']
for k, v in zip(SPEEDS, vals):
    d = t_raise + 0.2 * (k - 1)
    wf.append(f'<rect class="up" style="--d:{d:.2f}s" x="{X(k):g}" y="{BASE - v * SC:g}" width="{CW}" height="{v * SC:g}" rx="3" fill="{LIME if v <= H else CORAL}"/>')
    wf.append(txt(CX(k), BASE - 6, str(v), 12, INK if v > H else G, bold=True, code=True, cls="fade", d=d + 0.2))
    wf.append(txt(CX(k), BASE + 17, str(k), 12, MUT, code=True, cls="fade", d=d))
ly = BASE - H * SC - 0.5
wf.append(f'<path class="draw" style="--d:{t_total:.2f}s" pathLength="1" d="M{X0 - 4:g} {ly:g} H{X(TOP) + CW + 4:g}" stroke="{LW}" stroke-width="2" fill="none"/>')
wf.append(txt(344, ly - 12, "limit: 6 hours", 13, LW, anchor="end", bold=True, cls="fade", d=t_total + 0.4))
wf.append(bracket_under(8, 12, BASE + 30, LIME, t_fits, "all fit"))
wf.append(bracket_under(1, 7, BASE + 30, CORAL, t_slower, "all too slow"))
wf.append(caption("Faster: fewer hours, or the same.", t_total + 1.0, y=288, color=MUT, fs=14))
figs["WhyFlip"] = "\n".join(wf)


# ---------- the two walk cards, driven by solution.trace_search ----------
STEPS, FINAL = trace_search(PILES, H)
assert STEPS == [(1, 6, 12, 7), (7, 9, 12, 5), (7, 8, 9, 6), (7, 7, 8, 7)] and FINAL == 8


def walk_card(steps, cues, end=None, hours_at=None):
    """cues: per look (ring, sum, move) times. end: (time, text) when low meets high.
    hours_at: {look index: time the per pile hours show}, when the voice lists them."""
    low, high = steps[0][0], steps[0][2]
    RY = 62
    off0 = {k: "off" for k in SPEEDS if k < low or k > high}
    parts = [txt(180, 20, "limit: 6 hours", 14, MUT, bold=True, cls="fade", d=0.2),
             speed_row(RY, off0),
             panel(16, 160, 328, 86, 0.2, cls="fade")]
    for i, n in enumerate(PILES):
        parts.append(txt(62 + i * 62, 182, f"pile {n}", 12, MUT, cls="fade", d=0.3))
    parts.append(txt(314, 182, "total", 12, MUT, cls="fade", d=0.3))
    low_hops, high_hops = [], []
    head_v, head_t, hrs_v, hrs_t, tot_v, tot_t, tot_f, st_v, st_t, st_f = [], [], [], [], [], [], [], [], [], []
    for n, ((lo, mid, hi, tot), (t_ring, t_sum, t_move)) in enumerate(zip(steps, cues)):
        assert (lo, hi) == (low, high) and t_ring < t_sum < t_move, (t_ring, t_sum, t_move)
        parts.append(g("fade", t_ring, g("out", t_move + 0.5, ring(mid, RY))))
        head_v.append(f"middle speed: {mid}")
        head_t.append(t_ring)
        hrs_v.append(per_pile(mid))
        hrs_t.append((hours_at or {}).get(n, t_ring + 0.35))
        assert hrs_t[-1] + 0.45 < t_sum, "piles must show before their total"
        fits = tot <= H
        # until the sum lands, show no total and no verdict from the look before
        tot_v += ["?", str(tot)]
        tot_t += [t_ring, t_sum]
        tot_f += [MUT, LIME if fits else CORAL]
        if st_v:
            st_v.append("counting the hours")
            st_t.append(t_ring)
            st_f.append(MUT)
        # the verdict lands with the total, the pointer move joins it when the voice says so
        verdict = f"{tot} ≤ 6: fits" if fits else f"{tot} > 6: too slow"
        st_v += [verdict, f"{verdict}, high = {mid}" if fits else f"{verdict}, low = {mid + 1}"]
        st_t += [t_sum, t_move]
        st_f += [LIME if fits else CORAL] * 2
        if fits:
            new_low, new_high, drop = lo, mid, range(mid + 1, hi + 1)
            high_hops.append((t_move, (high - new_high) * STEP))
        else:
            new_low, new_high, drop = mid + 1, hi, range(lo, mid + 1)
            low_hops.append((t_move, (low - new_low) * STEP))
        for k in drop:
            parts.append(speed_cell(k, RY, "off", cls="fade", d=t_move))
        low, high = new_low, new_high
    if end:
        t_end, text = end
        assert low == high == FINAL and t_end > st_t[-1]
        st_v.append(text)
        st_t.append(t_end)
        st_f.append(LIME)
        # show the answer's own count, so the card does not end on the too slow speed
        head_v.append(f"answer speed: {FINAL}")
        head_t.append(t_end)
        hrs_v.append(per_pile(FINAL))
        hrs_t.append(t_end)
        tot_v.append(str(total(FINAL)))
        tot_t.append(t_end)
        tot_f.append(LIME)
        parts.append(speed_cell(FINAL, RY, "hit", cls="pop", d=t_end))
        parts.append(g("fade", t_end, ring(FINAL, RY)))
    low_ptr = walk(ptr_up(CX(low), RY + CH + 8, "low"), low_hops)
    high_ptr = walk(ptr_down(CX(high), RY - 6, "high"), high_hops)
    parts += [low_ptr, high_ptr]
    parts.append(swap_text(180, 156 - 3, head_v, head_t, fs=14, fills=[LW] * len(head_v)))
    for i in range(len(PILES)):
        parts.append(swap_text(62 + i * 62, 212, [f"{h[i]} h" for h in hrs_v], [t + 0.15 * i for t in hrs_t], fs=18))
    parts.append(swap_text(314, 212, tot_v, tot_t, fs=22, fills=tot_f))
    parts.append(swap_text(180, 236, st_v, st_t, fs=14, fills=st_f))
    return parts


T = "Six is too slow, nine is fast enough."
c1 = (at(T, "The middle is", default=4.6), at(T, "Seven is too", default=9.4), at(T, "so low moves", default=10.6))
c2 = (at(T, "Now the middle", default=13.0), at(T, "It takes five", default=14.8), at(T, "so high moves", default=18.0))
parts = walk_card(STEPS[:2], [c1, c2], hours_at={0: at(T, "The piles take", default=6.0)})
parts.append(caption("Left to search: speeds 7 to 9.", c2[2] + 1.0, y=278, fs=14))
figs["WalkFirst"] = "\n".join(parts)

T = "Two more looks pin down eight."
c3 = (at(T, "The middle of", default=2.4), at(T, "It takes six", default=4.6), at(T, "so high moves", default=6.6))
c4 = (at(T, "The middle of", 2, default=8.4), at(T, "It takes seven", default=10.6), at(T, "so low moves", default=12.4))
t_meet = at(T, "Low meets", default=14.2)
parts = walk_card(STEPS[2:], [c3, c4], (t_meet, "low = high = 8: answer 8 ✓"))
parts.append(caption("4 tries. One by one took 8.", at(T, "after only", default=16.4), y=278, fs=14))
figs["WalkSecond"] = "\n".join(parts)

# ---------- The code: hours_needed and min_speed, line for line ----------


def src(fn):
    return [l for l in inspect.getsource(fn).rstrip().splitlines() if not l.strip().startswith('"""')]


top, bottom = src(solution.hours_needed), src(solution.min_speed)
lines = top + [""] + bottom
assert len(top) == 5 and len(bottom) == 9 and lines[0] == "def hours_needed(piles, k):" and lines[-1] == "    return low", lines
KW = re.compile(r"\b(def|for|in|while|if|else|return)\b")
T = "The code keeps the smallest speed that fits."
hl = [((0, 4), at(T, "One small", default=2.8)), ((3, 3), at(T, "rounding each", default=4.8)),
      ((7, 7), at(T, "Low starts", default=6.6)), ((8, 9), at(T, "While low", default=12.4)),
      ((10, 11), at(T, "If it fits", default=14.6)), ((12, 13), at(T, "If not", default=16.4))]
Y0, LH, GAP = 8, 17, 8


def ly_of(i):
    """Baseline of code line i (the blank line takes only GAP)."""
    return Y0 + 42 + i * LH - ((LH - GAP) if i > 5 else 0)


Hh = ly_of(len(lines) - 1) - Y0 + 12
assert Y0 + Hh <= 292, Y0 + Hh
cd = [f'<rect x="8" y="{Y0}" width="344" height="{Hh}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 15}" r="4" fill="{LIME}"/>']
# highlight ranges are line indexes, the blank line at index 5 included
assert lines[5] == "" and lines[7].strip().startswith("low, high") and lines[8].strip().startswith("while")
assert lines[10].strip().startswith("if") and lines[12].strip() == "else:"
for k, ((a, b), t) in enumerate(hl):
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{ly_of(a) - 13}" width="332" height="{ly_of(b) - ly_of(a) + LH}" rx="4" fill="{MID}"/>'
    if k < len(hl) - 1:
        rect = g("out", hl[k + 1][1] - 0.05, rect)
    cd.append(rect)
for i, l in enumerate(lines):
    if not l:
        continue
    ind = (len(l) - len(l.lstrip())) // 4
    text = l.strip()
    spans, pos = [], 0
    for m in KW.finditer(text):
        if m.start() > pos:
            spans.append((text[pos:m.start()], LW))
        spans.append((m.group(0), LIME))
        pos = m.end()
    if pos < len(text):
        spans.append((text[pos:], LW))
    assert "".join(t for t, _ in spans) == text
    body = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
    assert 24 + 20 * ind + 7.8 * len(text) < 348, text
    cd.append(f'<text class="fade code" style="--d:{0.2 + 0.07 * i:.2f}s" x="{24 + 20 * ind}" y="{ly_of(i)}" font-size="13" fill="{LW}">{body}</text>')
figs["Code"] = "\n".join(cd)

# ---------- The cost ----------
T = "Thirty tries, not a billion."
t_bil = at(T, "A billion possible", default=2.0)
t_thirty = at(T, "at most thirty", default=4.0)
t_half = at(T, "because each", default=5.4)
t_piles = at(T, "With ten thousand", default=8.0)
t_three = at(T, "about three", default=9.8)
t_inst = at(T, "instead of ten", default=11.6)
t_mem = at(T, "It only", default=13.6)
assert (10**9 - 1).bit_length() == 30 and 30 * 10**4 == 300_000
co = [txt(180, 22, "1,000,000,000 possible speeds", 15, LW, bold=True, cls="fade", d=t_bil)]
for i in range(30):
    x, y = 16 + (i % 10) * 33, 36 + (i // 10) * 28
    co.append(g("pop", t_thirty + 0.08 * i, f'<rect x="{x}" y="{y}" width="30" height="24" rx="6" fill="{P}"/>'
                + txt(x + 15, y + 17, str(i + 1), 12, LIME, bold=True, code=True)))
co.append(txt(180, 138, "30 tries, each drops half", 14, MUT, bold=True, cls="fade", d=max(t_half, t_thirty + 2.5)))
co.append(txt(180, 168, "steps with 10,000 piles", 14, LW, bold=True, cls="fade", d=t_piles))
BW = 328
for k, (label, n, shown, col, t) in enumerate([("search the speeds", 300_000, "300,000", LIME, t_three),
                                               ("try each speed", 10**13, "10,000,000,000,000", CORAL, t_inst)]):
    y = 194 + k * 36
    w = max(BW * n / 10**13, 2)  # true to scale, but never thinner than 2 pixels
    co.append(txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=t))
    co.append(txt(344, y, shown, 14, col, anchor="end", bold=True, code=True, cls="fade", d=t + 0.3))
    co.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 6}" width="{w:g}" height="12" fill="{col}"/>')
co.append(caption("Memory: a few numbers.", t_mem, y=290, color=MUT, fs=14))
figs["Cost"] = "\n".join(co)

# ---------- Watch out 1: high = mid - 1 throws away a speed that fits ----------
T = "Do not throw away a speed that fits."
assert solution.min_speed_drops_mid(PILES, 5) == 8 and solution.min_speed(PILES, 5) == 9 and total(8) == 6 and total(9) == 5
w_say = at(T, "Say the", default=2.6)
w_write = at(T, "Write high", default=5.0)
w_drop = at(T, "the search drops", default=7.2)
w_fit = at(T, "even though", default=8.6)
w_ans = at(T, "It answers", default=10.2)
w_takes = at(T, "which takes", default=11.6)
w_keep = at(T, "Keep the middle", default=13.2)
RY = 92
km = [txt(180, 22, "new limit: 5 hours", 15, LW, bold=True, cls="fade", d=w_say),
      txt(180, 48, "wrong: high = mid - 1", 15, CORAL, bold=True, code=True, cls="fade", d=w_write),
      g("up", 0.3, speed_row(RY))]
km.append(g("pop", w_write, ring(9, RY) + txt(CX(9), RY - 12, "mid: 5 h ✓", 13, LIME, bold=True)))
for k in range(1, 7):
    km.append(speed_cell(k, RY, "off", cls="fade", d=w_write - 0.4))
for k in (10, 11, 12):
    km.append(speed_cell(k, RY, "off", cls="fade", d=w_drop))
km.append(speed_cell(9, RY, "bad", cls="pop", d=w_drop + 0.2))
km.append(txt(CX(9), RY + CH + 20, "dropped, though it fits", 13, CORAL, bold=True, cls="fade", d=w_fit))
km.append(speed_cell(7, RY, "off", cls="fade", d=w_ans - 0.5))
km.append(g("pop", w_ans, ring(8, RY, color=CORAL)))
km.append(txt(180, 172, "answer 8 needs 6 hours > 5 ✗", 15, CORAL, bold=True, code=True, cls="fade", d=w_takes))
km.append(panel(16, 190, 328, 70, w_keep, LIME))
km.append(txt(180, 218, "right: high = mid", 16, LIME, bold=True, code=True, cls="fade", d=w_keep + 0.2))
km.append(txt(180, 245, "9 stays in, so the answer is 9 ✓", 14, LW, bold=True, cls="fade", d=w_keep + 0.9))
km.append(caption("The middle may be the answer.", w_keep + 1.8, y=288, fs=14))
figs["KeepMid"] = "\n".join(km)

# ---------- Watch out 2: rounding down ----------
T = "Round every pile up, never down."
down = [p // 5 for p in PILES]
assert down == [1, 1, 2, 1] and sum(down) == hours_rounded_down(PILES, 5) == 5
assert per_pile(5) == [2, 1, 3, 2] and total(5) == 8 and (9 + 5 - 1) // 5 == 2
u_div = at(T, "Divide and", default=2.4)
u_nine = at(T, "a nine pile", default=4.4)
u_really = at(T, "It really", default=6.8)
u_total = at(T, "The total then", default=8.4)
u_fine = at(T, "so it looks", default=11.0)
u_true = at(T, "The true total", default=12.4)
u_add = at(T, "Add the speed", default=14.6)
ru = [txt(180, 22, "speed 5", 15, LW, bold=True, cls="fade", d=u_div),
      txt(16, 76, "rounded down", 13, CORAL, anchor="start", bold=True, cls="fade", d=u_div),
      txt(16, 122, "rounded up", 13, LIME, anchor="start", bold=True, cls="fade", d=u_really)]
for i, n in enumerate(PILES):
    x = 122 + i * 46
    ru.append(cell(x, 32, 40, 26, n, "on", 13, "up", 0.2 + 0.1 * i))
    d_down = u_nine + 0.2 if i == 0 else u_total + 0.3 * i
    d_up = u_really + 0.2 if i == 0 else u_true + 0.25 * i
    ru.append(cell(x, 62, 40, 24, down[i], "bad", 14, "pop", d_down))
    ru.append(cell(x, 108, 40, 24, per_pile(5)[i], "hit", 14, "pop", d_up))
ru.append(txt(332, 76, "5", 18, CORAL, bold=True, code=True, cls="pop", d=u_total + 1.3))
ru.append(txt(332, 122, "8", 18, LIME, bold=True, code=True, cls="pop", d=u_true + 1.1))
ru.append(txt(180, 162, "5 ≤ 6: looks fine ✗", 15, CORAL, bold=True, code=True, cls="fade", d=u_fine))
ru.append(txt(180, 186, "8 > 6: too slow", 15, LIME, bold=True, code=True, cls="fade", d=u_true + 1.4))
ru.append(panel(16, 202, 328, 72, u_add, LIME))
ru.append(txt(180, 230, "(p + k - 1) // k", 18, LW, bold=True, code=True, cls="fade", d=u_add + 0.2))
ru.append(txt(180, 258, "(9 + 4) // 5 = 2 ✓", 15, LIME, bold=True, code=True, cls="fade", d=u_add + 1.4))
figs["RoundUp"] = "\n".join(ru)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
