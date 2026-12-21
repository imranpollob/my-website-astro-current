"""Generate the lc-minimum-window-substring short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-minimum-window-substring/figures.py src/components/shorts/figures/lc-minimum-window-substring
Walk timings come from the narration's word timings (public/shorts/lc-minimum-window-substring/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import brute_runs, covers, min_window, min_window_spare_bug, trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

S, T = "DEOOGXDE", "DOG"
ANS = min_window(S, T)
A0 = S.index(ANS)
N = len(S)
assert ANS == "OGXD" and A0 == 3

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-minimum-window-substring", "audio", "manifest.json")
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
                if os.environ.get("CUES"):
                    print(f"{title[:24]:24} {word:10} {n} {hits[n - 1]:6.2f}  of {len(hits)}", file=sys.stderr)
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
    if MAN:
        print("timing not found, using default:", title, word, n, file=sys.stderr)
    return default


def card_end(title, default):
    for c in MAN:
        if c["text"].startswith(title):
            return c["words"][-1][1]
    return default


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


CW, GAP = 34, 4
STEP = CW + GAP


def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2


X0 = x0_for(N)


def cx(i):
    return X0 + i * STEP + CW / 2


def row(y, vals, states=None, w=CW, gap=GAP, h=44, fs=18, x0=None):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap) if x0 is None else x0
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def caption(text, d, y=284, color=LIME):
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


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def arrow_h(x1, x2, y, d, color=LIME):
    head = "m-8 -7 l8 7 l-8 7" if x2 > x1 else "m8 -7 l-8 7 l8 7"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g} {head}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def chips(y, letters, label="need", xc=180, w=30, h=30, fs=16, state="on", cls="", d=None):
    """A small row of letters with a label on its left, centred on xc as a group."""
    lw = 7.2 * len(label) + 10
    total = lw + len(letters) * (w + 4) - 4
    x = xc - total / 2
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    parts = [txt(x, y + h / 2 + 5, label, 13, MUT, anchor="start")]
    xs = []
    for k, ch in enumerate(letters):
        xx = x + lw + k * (w + 4)
        xs.append(xx)
        parts.append(cell(xx, y, w, h, ch, state, fs))
    return f'<g{a}>' + "".join(parts) + "</g>", xs


def span_x(i, j, x0=X0, step=STEP, w=CW):
    return x0 + i * step, x0 + j * step + w


def outline(i, j, y, h, d, color=LIME, cls="pop", x0=X0, step=STEP, w=CW, dash=False):
    x1, x2 = span_x(i, j, x0, step, w)
    da = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x1 - 4:g}" y="{y - 4}" width="{x2 - x1 + 8:g}" height="{h + 8}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="2.5"{da}/>')


def bar(i, j, y, h, label, d, fill=LW, ink=G, cls="up", x0=X0, step=STEP, w=CW, stroke=None, fs=13):
    x1, x2 = span_x(i, j, x0, step, w)
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return (f'<g class="{cls}" style="--d:{d:.2f}s"><rect x="{x1:g}" y="{y}" width="{x2 - x1:g}" height="{h}" rx="6" fill="{fill}"{st}/>'
            f'<text x="{(x1 + x2) / 2:g}" y="{y + h / 2 + 4.5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text></g>')


figs = {}

# ---------- Cover: the strings and the answer, no technique ----------
cov_chips, _ = chips(30, T, "need")
figs["Cover"] = "\n".join([
    f'<g class="fade" style="--d:.1s">{cov_chips}</g>',
    txt(180, 94, "in this string", 13, MUT, cls="fade", d=0.3),
    f'<g class="up" style="--d:.4s">{row(104, S)}</g>',
    "\n".join(cell(X0 + i * STEP, 104, CW, 44, S[i], "hit", cls="fade", d=1.0 + 0.1 * (i - A0)) for i in range(A0, A0 + 4)),
    f'<path class="draw" style="--d:1.4s" pathLength="1" d="M{X0 + A0 * STEP:g} 158 v8 H{X0 + (A0 + 3) * STEP + CW:g} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>',
    txt(180, 196, "the shortest stretch that holds them", 13, MUT, cls="fade", d=1.6),
    f'<text class="pop code" style="--d:2.0s" x="180" y="246" text-anchor="middle" font-size="30" font-weight="600" fill="{LIME}">"{ANS}"</text>',
])

# ---------- The problem: three stretches that hold D, O and G ----------
T1 = "The shortest stretch that holds them all wins."
t_whole = at(T1, "whole", default=4.6)
t_start = at(T1, "start", default=6.4)
t_short = at(T1, "shortest", 2, default=9.8)
t_ret = at(T1, "Return", default=13.0)
c1, _ = chips(16, T, "need")
assert covers(S, T) and covers(S[:5], T) and covers(ANS, T)
pr = [f'<g class="fade" style="--d:.1s">{c1}</g>', row(62, S),
      bar(0, N - 1, 122, 24, "the whole string, 8 letters ✓", t_whole, fill=P, ink=LW, stroke=MUT),
      bar(0, 4, 154, 24, "5 letters ✓", t_start, fill=P, ink=LW, stroke=MUT),
      bar(A0, A0 + 3, 186, 24, "4 letters, shortest ✓", t_short, fill=LIME, ink=G),
      "\n".join(cell(X0 + i * STEP, 62, CW, 44, S[i], "hit", cls="fade", d=t_short + 0.05 * (i - A0)) for i in range(A0, A0 + 4)),
      f'<text class="pop code" style="--d:{t_ret:.2f}s" x="180" y="246" text-anchor="middle" font-size="24" font-weight="600" fill="{LIME}">return "{ANS}"</text>',
      caption("Return the letters, not the length.", t_ret + 1.0)]
figs["TheProblem"] = "\n".join(pr)

# ---------- Every copy counts, and case ----------
T2 = "Every copy counts, and so does case."
S2, T2S = "GOXDOE", "GOOD"
assert min_window(S2, T2S) == "GOXDO" and not covers("GOXD", T2S)
assert min_window("DOG", "dog") == ""
t_two = at(T2, "two", default=4.0)
t_only = at(T2, "only", default=6.5)
t_add = at(T2, "Add", default=9.0)
t_small = at(T2, "small", default=11.5)
t_empty = at(T2, "empty", default=15.5)
X02 = x0_for(len(S2))
c2, cxs = chips(12, T2S, "need")
ec = [f'<g class="fade" style="--d:.1s">{c2}</g>',
      # the two O chips light up on "two copies"
      cell(cxs[1], 12, 30, 30, "O", "hit", 16, cls="fade", d=t_two),
      cell(cxs[2], 12, 30, 30, "O", "hit", 16, cls="fade", d=t_two + 0.1),
      row(56, S2, h=40, x0=X02),
      bar(0, 3, 106, 24, "one O short ✗", t_only, fill=P, ink=CORAL, stroke=CORAL, x0=X02),
      bar(0, 4, 138, 24, "5 letters ✓", t_add, fill=LIME, ink=G, x0=X02),
      cell(X02 + 4 * STEP, 56, CW, 40, "O", "hit", cls="fade", d=t_add),
      f'<g class="up" style="--d:{t_small:.2f}s"><rect x="8" y="180" width="344" height="44" rx="10" fill="{P}"/>'
      f'<text x="22" y="207" class="code" font-size="15" fill="{LW}">need "dog" in "DOG"</text>'
      f'<text x="336" y="207" text-anchor="end" class="code" font-size="16" font-weight="600" fill="{CORAL}">→ ""</text></g>',
      txt(22, 244, "small d is not capital D", 13, MUT, anchor="start", cls="fade", d=t_small + 0.6),
      caption('Nothing holds it all? Return "".', t_empty)]
figs["EveryCopy"] = "\n".join(ec)

# ---------- The rules ----------
T3 = "Up to a hundred thousand letters each."
rules = [("1 to 100,000 letters in each", "every stretch: billions of steps", 0.3),
         ("small and capital letters", "52 kinds, and case matters", at(T3, "small", default=4.5)),
         ("the answer is unique", "one shortest stretch to return", at(T3, "unique", default=8.5))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Checking every stretch is too slow.", at(T3, "billions", default=12.0), color=CORAL))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: once complete, growing only adds length ----------
T4 = "Once a stretch holds everything, should it grow?"
t_read = at(T4, "read", default=4.2)
t_g = at(T4, "G", default=7.4)
t_more = at(T4, "One", default=9.5)
t_stop = at(T4, "stop", default=14.0)
RY = 92
c4, xs4 = chips(22, T, "need")
first = {ch: S.index(ch) for ch in T}  # D at 0, O at 2, G at 4
light = [t_read + (t_g - t_read) * i / 4 for i in range(5)]
sg = [f'<g class="fade" style="--d:.1s">{c4}</g>', row(RY, S)]
for i in range(5):
    sg.append(cell(X0 + i * STEP, RY, CW, 44, S[i], "hit", cls="fade", d=light[i]))
for k, ch in enumerate(T):
    sg.append(cell(xs4[k], 22, 30, 30, ch, "hit", 16, cls="fade", d=light[first[ch]]))
sg.append(swap_text(180, 180, [f"{n} letter" + ("s" if n > 1 else "") for n in range(1, 6)],
                    light, fs=16, fill=LW, code=False))
sg.append(f'<path class="draw" style="--d:{t_g + 0.3:.2f}s" pathLength="1" d="M{X0:g} 146 v8 H{X0 + 4 * STEP + CW:g} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
sg.append(txt(180, 206, "holds D, O and G ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_g + 0.4))
sg.append(outline(5, 5, RY, 44, t_more, color=MUT, dash=True))
sg.append(txt(cx(5), RY - 14, "+1", 14, MUT, extra=' font-weight="600"', cls="fade", d=t_more))
sg.append(txt(180, 238, "one more letter: still complete, but longer", 14, MUT, cls="fade", d=t_more + 0.5))
sg.append(caption("When should this start stop?", t_stop - 0.6))
figs["StopGrowing"] = "\n".join(sg)

# ---------- Think first: which letters can leave the front ----------
T5 = "Which letters can a complete stretch lose?"
t_take = at(T5, "Take", default=3.6)
t_dropE = at(T5, "E", 2, default=7.4)
t_dropO1 = at(T5, "one", default=9.6)
t_dropO2 = at(T5, "next", default=12.0)
t_front = at(T5, "front", default=16.0)
assert covers(S[1:7], T) and covers(S[2:7], T) and covers(S[3:7], T) and not covers(S[4:7], T)
DY = 70
df = [row(DY, S)]
for i in range(1, 7):
    df.append(cell(X0 + i * STEP, DY, CW, 44, S[i], "hit", cls="fade", d=t_take + 0.06 * i))
df.append(cell(X0 + 1 * STEP, DY, CW, 44, "E", "off", cls="fade", d=t_dropE))
df.append(cell(X0 + 2 * STEP, DY, CW, 44, "O", "off", cls="fade", d=t_dropO1))
df.append(f'<g class="fade" style="--d:{t_dropO2:.2f}s"><g class="shake" style="--d:{t_dropO2:.2f}s">{cell(X0 + 3 * STEP, DY, CW, 44, "O", "bad")}</g></g>')
# counts of D, O and G inside the stretch
for k, ch in enumerate(T):
    x = 70 + k * 110
    df.append(f'<g class="fade" style="--d:{t_take:.2f}s"><rect x="{x - 44}" y="140" width="88" height="44" rx="10" fill="{P}"/>'
              f'<text x="{x - 30}" y="168" class="code" font-size="16" font-weight="600" fill="{LIME}">{ch}</text></g>')
    if ch == "O":
        df.append(swap_text(x + 10, 169, ["×2", "×1", "×0"], [t_take, t_dropO1, t_dropO2], fs=16, fills=[LW, LW, CORAL]))
    else:
        df.append(txt(x + 10, 169, "×1", 16, LW, extra=' font-weight="600" class="code"', cls="fade", d=t_take))
df.append(swap_text(180, 222, ["holds everything ✓", "E gone: still holds everything ✓", "one O gone: still holds everything ✓", "second O gone: O is missing ✗"],
                    [t_take + 0.4, t_dropE, t_dropO1, t_dropO2], fs=15, code=False, fills=[LIME, LIME, LIME, CORAL]))
df.append(caption("Which letters can go from the front?", t_front - 0.8, color=MUT))
figs["DropFront"] = "\n".join(df)

# ---------- The obvious way: from every start, read until complete ----------
T7 = "From every start, read until nothing is missing."
runs = brute_runs(S, T)
assert [r[1] for r in runs] == [4, 6, 6, 6, None, None, None, None]
r_t = [at(T7, "five", 1, default=7.2), at(T7, "six", default=9.6), at(T7, "five", 2, default=10.6), at(T7, "four", default=11.6)]
t_fifth = at(T7, "fifth", default=13.4)
t_keep = at(T7, "shortest", 2, default=17.0)
es = [row(12, S, h=36, fs=16)]
RY0, RH = 60, 26
for k, (start, stop) in enumerate(runs):
    y = RY0 + k * RH
    if stop is not None:
        d = r_t[k] - 0.8
        x1, x2 = span_x(start, stop)
        es.append(f'<rect class="grow" style="--d:{d:.2f}s" x="{x1:g}" y="{y}" width="{x2 - x1:g}" height="20" rx="5" fill="{LW}"/>')
        es.append(txt(x2 + 8, y + 15, str(stop - start + 1), 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=r_t[k]))
    else:
        d = t_fifth + 0.25 * (k - 4)
        x1, x2 = span_x(start, N - 1)
        es.append(f'<rect class="grow" style="--d:{d:.2f}s" x="{x1:g}" y="{y}" width="{x2 - x1:g}" height="20" rx="5" fill="{MID}"/>')
        es.append(txt(x1 - 8, y + 15, "runs out ✗", 13, CORAL, anchor="end", cls="fade", d=d + 0.4))
x1, x2 = span_x(A0, A0 + 3)
es.append(f'<rect class="fade" style="--d:{t_keep:.2f}s" x="{x1:g}" y="{RY0 + 3 * RH}" width="{x2 - x1:g}" height="20" rx="5" fill="{LIME}"/>')
es.append(caption(f'Keep the shortest: "{ANS}"', t_keep + 0.3))
figs["EveryStart"] = "\n".join(es)

# ---------- The cost of the obvious way: letters read again and again ----------
T8 = "Each restart reads the same letters again."
reads = [0] * N
order = []  # (start, index) in reading order
for start, stop in runs:
    end = stop if stop is not None else N - 1
    for i in range(start, end + 1):
        order.append((start, i, reads[i]))
        reads[i] += 1
assert reads == [1, 2, 3, 4, 5, 5, 6, 4] and len(order) == 30
t_count = at(T8, "Count", default=3.2)
t_six = at(T8, "six", default=9.0)
t_thirty = at(T8, "thirty", default=12.5)
t_bill = at(T8, "billion", default=16.5)
rr = [row(14, S, h=36, fs=16)]
SQ_Y, SQ_H = 60, 11
for k, (start, i, level) in enumerate(order):
    d = 0.6 + 0.09 * k
    fill = LW if level == 0 else CORAL
    rr.append(f'<rect class="pop" style="--d:{d:.2f}s" x="{X0 + i * STEP + 3:g}" y="{SQ_Y + level * (SQ_H + 3)}" width="{CW - 6}" height="{SQ_H}" rx="3" fill="{fill}"/>')
for i in range(N):
    rr.append(txt(cx(i), 160, str(reads[i]), 15, LW if reads[i] == 1 else CORAL, extra=' font-weight="600"', cls="fade", d=t_count + 0.1 * i))
rr.append(outline(6, 6, 14, 36 + 152, t_six, color=CORAL))
rr.append(txt(14, 194, "first read", 13, MUT, anchor="start", cls="fade", d=t_count))
rr.append(f'<rect class="fade" style="--d:{t_count:.2f}s" x="88" y="185" width="14" height="10" rx="2" fill="{LW}"/>')
rr.append(txt(116, 194, "read again", 13, MUT, anchor="start", cls="fade", d=t_count))
rr.append(f'<rect class="fade" style="--d:{t_count:.2f}s" x="190" y="185" width="14" height="10" rx="2" fill="{CORAL}"/>')
rr.append(txt(180, 226, "8 letters, 30 reads", 16, LW, extra=' font-weight="600"', cls="fade", d=t_thirty))
rr.append(txt(180, 256, "100,000 letters: about 5,000,000,000 reads", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_bill))
rr.append(caption("Starts overlap, so letters are reread.", t_bill + 1.6, y=286, color=MUT))
figs["Rereads"] = "\n".join(rr)

# ---------- The key idea: grow on the right, shrink on the left ----------
T9 = "Grow on the right, shrink on the left."
t_pat = at(T9, "pattern", default=4.0)
t_keep9 = at(T9, "Keep", default=6.6)
t_grow = at(T9, "right", 3, default=10.0)
t_miss9 = at(T9, "missing", 1, default=11.6)
t_shrink = at(T9, "left", 3, default=13.0)
t_meas = at(T9, "measure", default=15.5)
KY = 110
ky = [f'<g class="fade" style="--d:{t_pat:.2f}s"><rect x="70" y="8" width="220" height="28" rx="14" fill="{P}"/>'
      f'<text x="180" y="27" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">Coding Patterns, Part 4</text></g>',
      row(KY, S)]
grow_t = [t_grow + 0.35 * i for i in range(5)]
for i in range(5):
    ky.append(cell(X0 + i * STEP, KY, CW, 44, S[i], "hit", cls="fade", d=grow_t[i]))
ky.append(f'<g class="pop" style="--d:{t_keep9:.2f}s">' + walk(ptr_down(cx(4), KY - 6, "right"), [(grow_t[i], -STEP) for i in range(1, 5)]) + "</g>")
ky.append(f'<g class="pop" style="--d:{t_keep9:.2f}s">' + walk(ptr_up(cx(1), KY + 50, "left"), [(t_shrink + 0.3, -STEP)]) + "</g>")
ky.append(txt(286, 62, "grow →", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_grow))
ky.append(f'<g class="out" style="--d:{t_shrink + 0.25:.2f}s">' + txt(262, 214, "nothing missing ✓", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_miss9) + "</g>")
ky.append(txt(262, 214, "D is missing", 15, CORAL, extra=' font-weight="600"', cls="fade", d=t_shrink + 0.3))
ky.append(cell(X0, KY, CW, 44, "D", "off", cls="fade", d=t_shrink + 0.3))
ky.append(txt(150, 190, "shrink →", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_shrink))
ky.append(f'<g class="out" style="--d:{t_shrink + 0.25:.2f}s">{outline(0, 4, KY, 44, t_miss9)}</g>')
ky.append(txt(180, 238, "measure each time", 15, LW, extra=' font-weight="600"', cls="fade", d=t_meas))
ky.append(caption("Grow until complete, then shrink.", t_meas + 1.0))
figs["KeyIdea"] = "\n".join(ky)

# ---------- Why it works: the ends never move back ----------
T10 = "A later start never ends earlier."
ends = [stop for _, stop in runs if stop is not None]
assert ends == [4, 6, 6, 6] and all(a <= b for a, b in zip(ends, ends[1:]))
e_t = [at(T10, "four", default=5.0), at(T10, "six", 1, default=6.0), at(T10, "six", 2, default=6.5), at(T10, "six", 3, default=7.0)]
t_back = at(T10, "back", default=13.0)
t_once = at(T10, "once", default=15.0)
nb = [row(12, S, h=36, fs=16)]
for i in range(N):
    nb.append(txt(cx(i), 64, str(i), 12, MUT))
for k, e in enumerate(ends):
    y = 76 + k * 28
    x1, x2 = span_x(k, e)
    nb.append(f'<rect class="grow" style="--d:{e_t[k] - 0.5:.2f}s" x="{x1:g}" y="{y}" width="{x2 - x1:g}" height="20" rx="5" fill="{LW}"/>')
    nb.append(f'<circle class="pop" style="--d:{e_t[k]:.2f}s" cx="{cx(e):g}" cy="{y + 10}" r="6" fill="{LIME}" stroke="{G}" stroke-width="2"/>')
pts = " ".join(f"{cx(e):g},{76 + k * 28 + 10}" for k, e in enumerate(ends))
nb.append(f'<polyline class="draw" style="--d:{e_t[3] + 0.4:.2f}s" pathLength="1" points="{pts}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linejoin="round"/>')
nb.append(txt(180, 210, "ends: 4, 6, 6, 6, never earlier", 15, LW, extra=' font-weight="600"', cls="fade", d=e_t[3] + 0.6))
nb.append(txt(180, 238, "so the right edge never moves back", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_back))
nb.append(caption("Each letter: in once, out at most once.", t_once))
figs["NeverBack"] = "\n".join(nb)

# ---------- The check: one number says what is missing ----------
T11 = "One number says what is missing."
t_slow = at(T11, "slow", default=6.0)
t_inst = at(T11, "Instead", default=6.8)
t_three = at(T11, "three", default=12.0)
t_lower = at(T11, "lowers", default=14.0)
t_fewer = at(T11, "fewer", default=16.0)
t_zero = at(T11, "zero", default=19.0)
ms = [txt(14, 24, "check all 52 kinds every move", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k in range(52):
    r_, c_ = divmod(k, 13)
    ms.append(f'<rect class="fade" style="--d:{0.4 + 0.04 * k:.2f}s" x="{14 + c_ * 12}" y="{34 + r_ * 12}" width="10" height="10" rx="2" fill="{MID}"/>')
ms.append(f'<text class="pop" style="--d:{t_slow:.2f}s" x="190" y="70" font-size="26" font-weight="600" fill="{CORAL}">✗</text>')
ms.append(txt(220, 66, "slow", 15, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_slow))
# the window's counts, against what is needed
ms.append(f'<g class="up" style="--d:{t_inst:.2f}s"><rect x="8" y="100" width="210" height="112" rx="10" fill="{P}"/>'
          f'<text x="62" y="122" text-anchor="middle" font-size="13" fill="{MUT}">letter</text>'
          f'<text x="124" y="122" text-anchor="middle" font-size="13" fill="{MUT}">need</text>'
          f'<text x="182" y="122" text-anchor="middle" font-size="13" fill="{MUT}">have</text></g>')
for k, ch in enumerate(T):
    y = 148 + k * 26
    ms.append(f'<g class="fade" style="--d:{t_inst + 0.2:.2f}s"><text x="62" y="{y}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LIME}">{ch}</text>'
              f'<text x="124" y="{y}" text-anchor="middle" class="code" font-size="16" fill="{LW}">1</text></g>')
    if ch == "O":
        ms.append(swap_text(182, y, ["0", "1", "2"], [t_inst + 0.2, t_lower, t_fewer + 0.4], fs=16, fills=[LW, LIME, CORAL]))
    else:
        ms.append(txt(182, y, "0", 16, LW, extra=' class="code"', cls="fade", d=t_inst + 0.2))
ms.append(f'<g class="up" style="--d:{t_three - 0.6:.2f}s"><rect x="230" y="100" width="122" height="112" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="291" y="124" text-anchor="middle" font-size="14" fill="{MUT}">missing</text></g>')
ms.append(swap_text(291, 180, ["3", "2"], [t_three - 0.4, t_lower], fs=40, fills=[LW, LIME]))
ms.append(swap_text(180, 238, ["O comes in: had 0 of 1, so missing drops", "a second O is a spare: missing stays"],
                    [t_lower, t_fewer + 0.4], fs=14, code=False, fills=[LIME, MUT]))
ms.append(caption("Zero missing: it holds everything.", t_zero))
figs["Missing"] = "\n".join(ms)

# ---------- The walks, driven by solution.trace ----------
EV = trace(S, T)
assert [e[0] for e in EV] == ["in"] * 5 + ["check", "out", "in", "in", "check", "out", "check", "out", "check", "out", "in"]
WY = 58           # row of letters
BOX_Y = 152       # counters


def walk_state(upto):
    """State after the first `upto` events: left, right, have counts, missing, best size, best start."""
    have = {ch: 0 for ch in T}
    missing, left, right, best, bstart = len(T), 0, -1, None, None
    for e in EV[:upto]:
        if e[0] == "in":
            right = e[1]
            if e[2] in have:
                have[e[2]] = e[3]
            missing = e[4]
        elif e[0] == "check":
            if best is None or e[3] < best:
                bstart = e[1]
            best = e[3]
        else:
            left = e[1] + 1
            if e[2] in have:
                have[e[2]] = e[3]
            missing = e[4]
    return left, right, have, missing, best, bstart


def build_walk(lo, hi, cues, status_texts, end_status=None):
    """Draw events EV[lo:hi]. cues[k] = time of event lo + k. status_texts[k] = status line for that event."""
    assert all(a < b for a, b in zip(cues, cues[1:])), cues
    left, right, have, missing, best, bstart = walk_state(lo)
    parts = [row(WY, S)]
    # cells already in the window or already dropped
    for i in range(N):
        if i < left:
            parts.append(cell(X0 + i * STEP, WY, CW, 44, S[i], "off"))
        elif i <= right:
            parts.append(cell(X0 + i * STEP, WY, CW, 44, S[i], "hit"))
    # counter boxes
    boxes = [(8, 56), (70, 56), (132, 56), (200, 70), (278, 74)]
    for (bx, bw), lab in zip(boxes, list(T) + ["missing", "best"]):
        parts.append(f'<rect x="{bx}" y="{BOX_Y}" width="{bw}" height="50" rx="9" fill="{P}"' + (f' stroke="{LIME}" stroke-width="2"' if lab == "missing" else "") + "/>")
        col = LIME if len(lab) == 1 else MUT
        parts.append(txt(bx + bw / 2, BOX_Y + 17, lab, 13, col, extra=' font-weight="600"' if len(lab) == 1 else ""))
    parts.append(txt(98, BOX_Y + 68, "have / need", 12, MUT))
    have_vals = {ch: [(f"{have[ch]}/1", 0.0)] for ch in T}
    miss_vals = [(str(missing), 0.0)]
    best_vals = [("none" if best is None else S[bstart:bstart + best], 0.0)]
    status = []
    r_hops, l_hops = [], []
    outs = []          # outline rects for checks
    rpos, lpos = max(right, 0), left
    for k, e in enumerate(EV[lo:hi]):
        t = cues[k]
        if e[0] == "in":
            i = e[1]
            parts.append(cell(X0 + i * STEP, WY, CW, 44, S[i], "hit", cls="fade", d=t))
            if i > rpos:
                r_hops.append((t, -STEP * (i - rpos)))
                rpos = i
            if e[2] in have:
                have_vals[e[2]].append((f"{e[3]}/1", t))
            if str(e[4]) != miss_vals[-1][0]:
                miss_vals.append((str(e[4]), t + 0.15))
        elif e[0] == "check":
            outs.append((e[1], e[2], t))
            new_best = S[e[1]:e[2] + 1] if e[3] == e[2] - e[1] + 1 and (best is None or e[3] < best) else None
            if new_best:
                best_vals.append((new_best, t + 0.3))
                best = e[3]
        else:
            i = e[1]
            parts.append(cell(X0 + i * STEP, WY, CW, 44, S[i], "off", cls="fade", d=t))
            l_hops.append((t, -STEP))
            lpos = i + 1
            if e[2] in have:
                have_vals[e[2]].append((f"{e[3]}/1", t))
            if str(e[4]) != miss_vals[-1][0]:
                miss_vals.append((str(e[4]), t + 0.15))
        status.append((status_texts[k], t))
    # check outlines: each one leaves when the next event starts
    for k, (a, b, t) in enumerate(outs):
        nxt = [c for c in cues if c > t]
        good = any(v == S[a:b + 1] and bt > t for v, bt in best_vals)
        o = outline(a, b, WY, 44, t, color=LIME if good else LW)
        if nxt:
            o = f'<g class="out" style="--d:{nxt[0] - 0.05:.2f}s">{o}</g>'
        parts.append(o)
    # pointers
    parts.append(walk(ptr_down(cx(rpos), WY - 6, "right"), r_hops))
    parts.append(walk(ptr_up(cx(lpos), WY + 50, "left"), l_hops))
    # counters
    for k, ch in enumerate(T):
        bx, bw = boxes[k]
        vals = have_vals[ch]
        fills = [CORAL if v.startswith("0") else (LIME if v == "1/1" else LW) for v, _ in vals]
        parts.append(swap_text(bx + bw / 2, BOX_Y + 40, [v for v, _ in vals], [t for _, t in vals], fs=16, fills=fills))
    parts.append(swap_text(235, BOX_Y + 42, [v for v, _ in miss_vals], [t for _, t in miss_vals], fs=22,
                           fills=[LIME if v == "0" else LW for v, _ in miss_vals]))
    parts.append(swap_text(315, BOX_Y + 40, [v for v, _ in best_vals], [t for _, t in best_vals], fs=15,
                           fills=[MUT if v == "none" else LIME for v, _ in best_vals]))
    sts = [s for s, _ in status] + ([end_status[0]] if end_status else [])
    stt = [t for _, t in status] + ([end_status[1]] if end_status else [])
    parts.append(f'<rect x="8" y="{BOX_Y + 78}" width="344" height="34" rx="10" fill="{P}"/>')
    parts.append(swap_text(180, BOX_Y + 100, sts, stt, fs=14, code=False,
                           fills=[CORAL if "✗" in s or "missing again" in s or "O is missing" in s else (LIME if "✓" in s else LW) for s in sts]))
    return parts


# Walk 1: five letters in, measure, drop D
T12 = "Five letters in, and nothing is missing."
w1 = [at(T12, "D", 1, default=3.2), at(T12, "E", 1, default=5.0), at(T12, "O", 1, default=6.4),
      at(T12, "second", default=8.2), at(T12, "G", 1, default=10.6), at(T12, "measure", default=12.4),
      at(T12, "drops", 3, default=15.8)]
st1 = ["D is needed: missing 3 → 2", "E is not needed", "O is needed: missing 2 → 1", "second O is a spare: missing stays 1",
       "G is needed: missing 1 → 0", "nothing missing: measure 5 ✓", "D leaves: D is missing again"]
wg = build_walk(0, 7, w1, st1)
figs["WalkGrow"] = "\n".join(wg) + "\n" + caption("Complete at five letters. Now shrink.", card_end(T12, 19.0) - 1.0, y=286)

# Walk 2: X, D, then shrink three times
T13 = "Shrink while nothing is missing."
w2 = [at(T13, "X", 1, default=2.4), at(T13, "D", 1, default=3.8), at(T13, "six", default=6.6),
      at(T13, "E", 1, default=8.4), at(T13, "Five", default=10.4), at(T13, "Drop", 2, default=12.8),
      at(T13, "Four", default=13.6), at(T13, "last", default=15.6), at(T13, "final", default=18.0)]
st2 = ["X is not needed", "D is needed: missing 1 → 0", "6 letters: no better than 5", "E leaves: nothing missing ✓",
       "5 letters: a tie, best stays", "spare O leaves: nothing missing ✓", "4 letters: new best ✓",
       "last O leaves: O is missing", "E is not needed"]
t_answer = at(T13, "answer", default=20.0)
ws = build_walk(7, 16, w2, st2, end_status=(f'the answer is "{ANS}" ✓', t_answer))
for i in range(A0, A0 + 4):  # the answer lights up again; the last E goes back to plain
    ws.append(cell(X0 + i * STEP, WY, CW, 44, S[i], "hit", cls="fade", d=t_answer))
ws.append(cell(X0 + 7 * STEP, WY, CW, 44, S[7], "on", cls="fade", d=t_answer))
ws.append(outline(A0, A0 + 3, WY, 44, t_answer, color=LIME))
figs["WalkShrink"] = "\n".join(ws)

# ---------- The code: must match solution.min_window line for line ----------
CODE = [
    (0, [("def ", K), ("min_window(s, t):", W)]),
    (1, [("need, have = Counter(t), Counter()", W)]),
    (1, [("missing, left = len(t), ", W), ("0", W)]),
    (1, [("start, size = ", W), ("0", W), (", len(s) + 1", W)]),
    (1, [("for ", K), ("right, ch ", W), ("in ", K), ("enumerate(s):", W)]),
    (2, [("have[ch] += 1", W)]),
    (2, [("if ", K), ("have[ch] <= need[ch]:", W)]),
    (3, [("missing -= 1", LIME)]),
    (2, [("while ", K), ("missing == 0:", W)]),
    (3, [("if ", K), ("right - left + 1 < size:", W)]),
    (4, [("start = left", W)]),
    (4, [("size = right - left + 1", W)]),
    (3, [("out = s[left]", W)]),
    (3, [("if ", K), ("have[out] <= need[out]:", W)]),
    (4, [("missing += 1", CORAL)]),
    (3, [("have[out] -= 1", W)]),
    (3, [("left += 1", W)]),
    (1, [("if ", K), ("size > len(s):", W)]),
    (2, [("return ", K), ('""', MUT)]),
    (1, [("return ", K), ("s[start:start + size]", W)]),
]
SPLIT = 8   # the grow card shows lines 0..7, the shrink card lines 8..19


def highlight_bars(cues, y0, lh):
    bars = []
    for k, ((a, b), t) in enumerate(cues):
        y = y0 + 44 + a * lh - 15
        hgt = (b - a + 1) * lh - 1
        rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
        if k < len(cues) - 1:
            rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
        bars.append(rect)
    return bars


T14 = "The right edge adds letters."
LH = 21
cg = [((1, 1), at(T14, "Count", default=3.0)), ((2, 2), at(T14, "Missing", default=6.0)),
      ((3, 3), at(T14, "Start", default=8.0)), ((4, 5), at(T14, "Each", default=10.5)),
      ((6, 7), at(T14, "If", default=13.5))]
Y0g = 30
figs["CodeGrow"] = code_window(CODE[:SPLIT], y0=Y0g, lh=LH, h=SPLIT * LH + 34, under=highlight_bars(cg, Y0g, LH)) + "\n" + \
    caption("Every letter comes in once.", card_end(T14, 16.0) - 0.8, y=276)

T15 = "The left edge shrinks it."
LH2 = 19
cs = [((0, 0), at(T15, "While", default=2.0)), ((1, 3), at(T15, "measure", default=3.5)),
      ((4, 6), at(T15, "If", default=6.0)), ((7, 8), at(T15, "Drop", default=9.0)),
      ((9, 11), at(T15, "end", default=12.0))]
Y0s = 6
figs["CodeShrink"] = code_window(CODE[SPLIT:], y0=Y0s, lh=LH2, h=(len(CODE) - SPLIT) * LH2 + 30, under=highlight_bars(cs, Y0s, LH2))

# ---------- The cost: old against new ----------
T16 = "One pass instead of every start."
c_moves = at(T16, "two", 1, default=7.5)
c_reads = at(T16, "billion", default=10.5)
c_kinds = at(T16, "fifty", default=13.5)
figs["Cost"] = "\n".join([
    txt(180, 26, "100,000 letters, worst case", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 60, "every start: letters read", 13, MUT, anchor="start", cls="fade", d=c_reads - 0.4),
    f'<rect class="grow" style="--d:{c_reads - 0.3:.2f}s" x="16" y="68" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 112, "about 5,000,000,000", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_reads),
    txt(16, 142, "window: edge moves", 13, MUT, anchor="start", cls="fade", d=c_moves - 0.4),
    f'<rect class="grow" style="--d:{c_moves - 0.3:.2f}s" x="16" y="150" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 168, "at most 200,000", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_moves),
    f'<g class="up" style="--d:{c_kinds:.2f}s"><rect x="8" y="196" width="344" height="44" rx="10" fill="{P}"/>'
    f'<text x="24" y="223" font-size="14" fill="{MUT}">memory</text>'
    f'<text x="336" y="223" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">counts for at most 52 kinds</text></g>',
    caption("Bars drawn to scale.", c_kinds + 1.4, color=MUT),
])

# ---------- Watch out: a spare copy must not lower missing ----------
T17 = "A spare copy must not count."
assert min_window_spare_bug("DEOO", T) == "DEOO" and min_window_spare_bug(S, T) == "OOG" and not covers("OOG", T)
b_o2 = at(T17, "spare", 2, default=7.0)
b_before = at(T17, "before", default=10.5)
b_ret = at(T17, "returning", default=13.0)
b_only = at(T17, "Only", default=16.5)
b_in = [0.6, 1.2, 1.8, b_o2]
wo = [row(40, S)]
for i in range(4):
    wo.append(cell(X0 + i * STEP, 40, CW, 44, S[i], "bad" if i == 3 else "hit", cls="fade", d=b_in[i]))
wo.append(f'<g class="up" style="--d:.2s"><rect x="8" y="100" width="344" height="52" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="22" y="131" font-size="14" fill="{MUT}">bug: missing</text></g>')
wo.append(swap_text(132, 133, ["3", "2", "1", "0"], [0.3, b_in[0] + 0.1, b_in[2] + 0.1, b_o2 + 0.1], fs=20, fills=[LW, LW, LW, CORAL], anchor="start"))
wo.append(txt(336, 132, "but no G yet ✗", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=b_before))
wo.append(f'<g class="up" style="--d:{b_ret:.2f}s"><rect x="8" y="166" width="344" height="40" rx="10" fill="{P}"/>'
          f'<text x="22" y="192" font-size="14" fill="{MUT}">bug returns</text>'
          f'<text x="150" y="193" class="code" font-size="17" font-weight="600" fill="{CORAL}">"OOG"</text>'
          f'<text x="336" y="192" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">no D ✗</text></g>')
wo.append(f'<g class="up" style="--d:{b_only:.2f}s"><rect x="8" y="216" width="344" height="40" rx="10" fill="{P}"/>'
          f'<text x="22" y="242" font-size="14" fill="{MUT}">correct</text>'
          f'<text x="150" y="243" class="code" font-size="17" font-weight="600" fill="{LIME}">"{ANS}"</text>'
          f'<text x="336" y="242" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">have ≤ need ✓</text></g>')
wo.append(caption("Spares never lower missing.", b_only + 1.4, y=284))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
