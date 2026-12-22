"""Generate the lc-permutation-in-string short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-permutation-in-string/figures.py src/components/shorts/figures/lc-permutation-in-string
Walk timings come from the narration's word timings (public/shorts/lc-permutation-in-string/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (LETTERS, balances, check_inclusion, check_plain_dict_bug, counts_cost,  # noqa: E402
                      sort_cost, stretches, trace, wrong_cost)

OUT = sys.argv[1]
SLUG = "lc-permutation-in-string"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

S1, S2 = "oot", "zottkoto"  # the example
M, N = len(S1), len(S2)
SHOWN = "otzk"              # the letters that ever get a score
NO = "otbot"                # the false example
assert check_inclusion(S1, S2) and not check_inclusion(S1, NO)
WIN = stretches(S1, S2)
assert WIN[0] == "zot" and WIN[-1] == "oto" and len(WIN) == 6

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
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


def row(y, vals, states=None, h=36, fs=18, x0=None, w=CW, gap=GAP):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap) if x0 is None else x0
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def caption(text, d, y=286, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


BOLD = ' font-weight="600"'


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


def walk(inner, hops):
    """Wrap inner (drawn at its final place) so it steps there. hops: (delay, dx) in time order,
    dx = where it was before that hop, relative to where it ends up after the hop."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=26, fill=LW, code=True, fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else fill
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def outline(x, y, w, h, d, color=LIME, cls="pop", dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x:g}" y="{y}" width="{w:g}" height="{h}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="3"{da}/>')


def frame_box(i, y, h, m=M, color=LIME, x0=X0):
    """The outline around cells i .. i+m-1 of a row at y with height h."""
    return (f'<rect x="{x0 + i * STEP - 4:g}" y="{y - 4}" width="{m * STEP - GAP + 8:g}" height="{h + 8}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="3"/>')


def chips(y, letters, label, w=30, h=30, fs=17, state="on"):
    """A row of letters with a label on its left, centred as a group. Returns (svg, x of each chip)."""
    lw = 7.3 * len(label) + 12
    total = lw + len(letters) * (w + 4) - 4
    x = 180 - total / 2
    parts = [txt(x, y + h / 2 + 5, label, 14, MUT, anchor="start")]
    xs = []
    for k, ch in enumerate(letters):
        xx = x + lw + k * (w + 4)
        xs.append(xx)
        parts.append(cell(xx, y, w, h, ch, state, fs))
    return "".join(parts), xs


figs = {}

# ---------- Cover ----------
c_chips, _ = chips(22, S1, "find a shuffle of")
figs["Cover"] = "\n".join([
    f'<g class="fade" style="--d:.1s">{c_chips}</g>',
    txt(180, 90, "inside", 14, MUT, cls="fade", d=0.3),
    f'<g class="up" style="--d:.4s">{row(102, S2, h=44, fs=20)}</g>',
    "\n".join(cell(X0 + i * STEP, 102, CW, 44, S2[i], "hit", 20, cls="fade", d=1.0 + 0.15 * (i - 5)) for i in range(5, 8)),
    f'<path class="draw" style="--d:1.6s" pathLength="1" d="M{X0 + 5 * STEP:g} 156 v9 H{X0 + 7 * STEP + CW:g} v-9" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    txt(X0 + 6 * STEP + CW / 2, 188, "o, t, o", 14, LIME, extra=BOLD, cls="fade", d=1.8),
    f'<text class="pop code" style="--d:2.2s" x="180" y="250" text-anchor="middle" font-size="40" font-weight="600" fill="{LIME}">true</text>',
])

# ---------- The problem: any order counts ----------
T1 = "Is a shuffle of the first string hiding inside?"
t_take = at(T1, "Take", default=3.0)
t_o1 = at(T1, "write", default=5.0)
t_o2 = at(T1, "or", 1, default=7.0)
t_o3 = at(T1, "or", 2, default=8.5)
t_long = at(T1, "longer", default=10.0)
t_end = at(T1, "end", default=12.0)
t_true = at(T1, "true", default=14.5)
c1, _ = chips(8, S1, "shuffle of")
pr = [f'<g class="fade" style="--d:{t_take:.2f}s">{c1}</g>']
for k, (word, d) in enumerate(zip(["oot", "oto", "too"], [t_o1, t_o2, t_o3])):
    x = 26 + k * 108
    pr.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="52" width="92" height="38" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
              f'<text x="{x + 46}" y="78" text-anchor="middle" class="code" font-size="19" font-weight="600" fill="{LW}">{word}</text></g>')
pr.append(txt(180, 124, "the longer string", 13, MUT, cls="fade", d=t_long))
pr.append(f'<g class="up" style="--d:{t_long:.2f}s">{row(134, S2, h=44, fs=20)}</g>')
for i in range(5, 8):
    pr.append(cell(X0 + i * STEP, 134, CW, 44, S2[i], "hit", 20, cls="fade", d=t_end + 0.15 * (i - 5)))
pr.append(outline(X0 + 5 * STEP - 4, 130, 3 * STEP - GAP + 8, 52, t_end + 0.5))
pr.append(f'<g class="pop" style="--d:{t_end + 0.6:.2f}s">' + txt(180, 208, "o, t, o is one of the orders ✓", 14, LIME, extra=BOLD) + "</g>")
pr.append(f'<text class="pop code" style="--d:{t_true:.2f}s" x="180" y="262" text-anchor="middle" font-size="36" font-weight="600" fill="{LIME}">true</text>')
figs["TheProblem"] = "\n".join(pr)

# ---------- Side by side ----------
T2 = "The letters have to sit side by side."
t_here = at(T2, "another", default=3.0)
t_all = at(T2, "all", 1, default=7.0)
t_every = at(T2, "every", default=9.0)
t_false = at(T2, "false", default=14.0)
XN = x0_for(len(NO))
c2, _ = chips(6, S1, "shuffle of")
sb = [f'<g class="fade" style="--d:.1s">{c2}</g>', f'<g class="up" style="--d:{t_here:.2f}s">{row(48, NO, h=38, fs=20)}</g>']
for i, ch in enumerate(NO):
    if ch in S1:
        sb.append(cell(XN + i * STEP, 48, CW, 38, ch, "hit", 20, cls="fade", d=t_all + 0.1 * i))
for k, w in enumerate(stretches(S1, NO)):
    d = t_every + 1.1 * k
    y = 104 + k * 40
    x = XN + k * STEP
    cells = "".join(cell(x + j * STEP, y, CW, 32, ch, "bad" if ch == "b" else "panel", 17) for j, ch in enumerate(w))
    sb.append(f'<g class="up" style="--d:{d:.2f}s">{cells}</g>')
    sb.append(txt(x + 3 * STEP + 4, y + 21, "has b ✗", 13, CORAL, anchor="start", extra=BOLD, cls="fade", d=d + 0.35))
sb.append(f'<text class="pop code" style="--d:{t_false:.2f}s" x="180" y="260" text-anchor="middle" font-size="32" font-weight="600" fill="{CORAL}">false</text>')
sb.append(caption("All there, but never side by side.", t_false + 0.8, color=MUT))
figs["SideBySide"] = "\n".join(sb)

# ---------- The rules ----------
T3 = "Small letters, up to ten thousand of them."
rules = [("1 to 10,000 letters in each", "checking must be quick", 0.3),
         ("small English letters only", "26 kinds at most", at(T3, "kinds", default=5.0) - 1.0),
         ("a shuffle keeps the length", "only stretches as long as s1", at(T3, "shuffle", default=8.0)),
         ("s1 longer than s2", "the answer is false", at(T3, "longer", default=13.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 10 + k * 70
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 25}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 47}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: too many orders ----------
T4 = "Do you have to try every order?"
t_three = at(T4, "Three", default=2.0)
t_ten = at(T4, "ten", default=4.5)
t_mill = at(T4, "million", default=7.0)
t_hope = at(T4, "hopeless", default=9.5)
t_q = at(T4, "Can", 2, default=11.0)
eo = [txt(180, 22, "3 letters, like o, o, t", 14, MUT, cls="fade", d=t_three)]
for k, w in enumerate(["oot", "oto", "too"]):
    eo.append(cell(52 + k * 92, 32, 72, 34, w, "panel", 18, cls="pop", d=t_three + 0.3 * k))
eo.append(txt(180, 98, "10 different letters", 14, MUT, cls="fade", d=t_ten))
words = ["abcdefghij", "abcdefghji", "abcdefgihj", "abcdefgijh", "abcdefgjhi", "abcdefgjih"]
for k, w in enumerate(words):
    x = 14 + (k % 3) * 114
    y = 108 + (k // 3) * 30
    eo.append(f'<g class="fade" style="--d:{t_ten + 0.2 * k:.2f}s"><rect x="{x}" y="{y}" width="104" height="24" rx="6" fill="{P}"/>'
              f'<text x="{x + 52}" y="{y + 16}" text-anchor="middle" class="code" font-size="13" fill="{LW}">{w}</text></g>')
eo.append(txt(180, 182, "...", 18, MUT, cls="fade", d=t_ten + 1.3))
eo.append(f'<text class="pop" style="--d:{t_mill:.2f}s" x="180" y="216" text-anchor="middle" font-size="26" font-weight="600" fill="{CORAL}">3,628,800 orders</text>')
eo.append(f'<g class="shake" style="--d:{t_hope:.2f}s">' + txt(180, 242, "searching for each: hopeless", 14, CORAL, cls="fade", d=t_hope) + "</g>")
eo.append(caption("Test one stretch without listing orders?", t_q))
figs["EveryOrder"] = "\n".join(eo)

# ---------- Think first: what stays the same ----------
T5 = "What stays the same when letters are shuffled?"
t_w = at(T5, "Watch", default=3.0)
t_s1 = at(T5, "turn", default=4.2)
t_s2 = at(T5, "then", default=6.0)
t_places = at(T5, "places", default=8.5)
t_else = at(T5, "else", default=10.5)
t_name = at(T5, "name", default=13.0)
TW, TG, TY = 60, 16, 66
TX = x0_for(3, TW, TG)
px = [TX + i * (TW + TG) for i in range(3)]
# three tiles: o1, o2, t. Their places in oot, oto, too.
places = {"o1": (0, 0, 1), "o2": (1, 2, 2), "t": (2, 1, 0)}
ss = [txt(180, 30, "same letters, new places", 14, MUT, cls="fade", d=t_w)]
for name, (p0, p1, p2) in places.items():
    ch = name[0]
    tile = cell(px[p2], TY, TW, 56, ch, "on" if ch == "o" else "hit", 28)
    hops = []
    if p1 != p0:
        hops.append((t_s1, px[p0] - px[p1]))
    if p2 != p1:
        hops.append((t_s2, px[p1] - px[p2]))
    ss.append(f'<g class="fade" style="--d:{t_w:.2f}s">{walk(tile, hops)}</g>')
for k, (w, d) in enumerate(zip(["oot", "oto", "too"], [t_w + 0.4, t_s1 + 0.4, t_s2 + 0.4])):
    ss.append(cell(52 + k * 92, 148, 72, 34, w, "panel", 18, cls="up", d=d))
ss.append(txt(180, 208, "the places change every time", 14, CORAL, extra=BOLD, cls="fade", d=t_places))
ss.append(txt(180, 234, "something else never changes", 14, LIME, extra=BOLD, cls="fade", d=t_else))
ss.append(f'<text class="pop" style="--d:{t_name:.2f}s" x="180" y="284" text-anchor="middle" font-size="36" font-weight="600" fill="{LIME}">?</text>')
figs["StaysSame"] = "\n".join(ss)

# ---------- The obvious way: sort every stretch ----------
T7 = "Sort every stretch and compare."
srt = ["".join(sorted(w)) for w in WIN]
want = "".join(sorted(S1))
assert srt == ["otz", "ott", "ktt", "kot", "kot", "oot"] and want == "oot"
t_get = at(T7, "get", default=3.2)
t_cut = at(T7, "cut", default=5.0)
t_five = at(T7, "Five", default=12.0)
t_sixth = at(T7, "sixth", default=14.0)
sort_t = [t_cut + (t_five + 0.6 - t_cut) * k / 4 for k in range(5)] + [max(t_sixth, t_five + 1.3)]
es = [f'<g class="up" style="--d:{t_get:.2f}s"><rect x="84" y="4" width="192" height="28" rx="8" fill="{P}"/>'
      f'<text x="180" y="23" text-anchor="middle" font-size="14" fill="{MUT}">s1 sorted: <tspan class="code" font-size="16" font-weight="600" fill="{LIME}">{want}</tspan></text></g>',
      row(46, S2, h=34)]
box = frame_box(5, 46, 34)
es.append(f'<g class="fade" style="--d:{sort_t[0]:.2f}s">' + walk(box, [(sort_t[k], -STEP) for k in range(1, 6)]) + "</g>")
for k, (w, s) in enumerate(zip(WIN, srt)):
    y = 92 + k * 29
    ok = s == want
    es.append(f'<g class="up" style="--d:{sort_t[k] + 0.2:.2f}s"><rect x="28" y="{y}" width="304" height="25" rx="7" fill="{LIME if ok else P}"/>'
              f'<text x="70" y="{y + 18}" class="code" font-size="16" font-weight="600" fill="{G if ok else LW}">{w}</text>'
              f'<text x="150" y="{y + 18}" text-anchor="middle" font-size="14" fill="{G if ok else MUT}">sort →</text>'
              f'<text x="196" y="{y + 18}" class="code" font-size="16" font-weight="600" fill="{G if ok else LW}">{s}</text>'
              f'<text x="304" y="{y + 18}" text-anchor="middle" font-size="15" font-weight="600" fill="{G if ok else CORAL}">{"✓" if ok else "✗"}</text></g>')
es.append(caption("Same sorted form: a shuffle.", sort_t[5] + 0.9, y=286))
figs["SortEvery"] = "\n".join(es)

# ---------- The cost of sorting: neighbours share letters ----------
T8 = "Neighbouring stretches are almost the same."
letters, steps = sort_cost(10_000, 5_000)
assert letters == 25_005_000 and 300e6 < steps < 320e6
t_share = at(T8, "share", default=4.0)
t_each = at(T8, "each", default=6.0)
t_ten8 = at(T8, "ten", default=9.0)
t_steps = at(T8, "million", default=14.0)
nb = [row(10, S2, h=34)]
for k in (0, 1):
    y = 62 + k * 46
    cells = "".join(cell(X0 + (k + j) * STEP, y, CW, 34, ch, "panel") for j, ch in enumerate(WIN[k]))
    nb.append(f'<g class="up" style="--d:{0.5 + 0.6 * k:.2f}s">{cells}</g>')
    nb.append(txt(X0 + (k + 3) * STEP + 8, y + 22, f"sort → {srt[k]}", 14, MUT, anchor="start", extra=' class="code"', cls="fade", d=t_each + 0.5 * k))
    for j, ch in enumerate(WIN[k]):
        i = k + j
        if i in (1, 2):
            nb.append(cell(X0 + i * STEP, y, CW, 34, ch, "hit", cls="fade", d=t_share + 0.1 * j))
nb.append(txt(180, 164, "two of three letters are the same", 14, LIME, extra=BOLD, cls="fade", d=t_share + 0.4))
nb.append(f'<g class="up" style="--d:{t_ten8:.2f}s"><rect x="8" y="180" width="344" height="78" rx="10" fill="{P}"/>'
          f'<text x="180" y="204" text-anchor="middle" font-size="14" fill="{MUT}">s2 = 10,000 letters, s1 = 5,000</text>'
          f'<text x="180" y="226" text-anchor="middle" font-size="14" fill="{LW}">5,001 stretches × 5,000 letters</text></g>')
nb.append(f'<text class="pop" style="--d:{t_steps:.2f}s" x="180" y="249" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">about 300,000,000 steps</text>')
nb.append(caption("The same letters, sorted again and again.", t_steps + 1.0, color=MUT))
figs["Neighbours"] = "\n".join(nb)

# ---------- The key idea: one window, two letters change ----------
T9 = "Keep one window, and swap two letters."
t_pat = at(T9, "pattern", default=4.0)
t_make = at(T9, "Make", default=7.0)
t_order = at(T9, "Order", default=10.0)
t_moves = at(T9, "moves", default=13.5)
t_in = at(T9, "comes", default=14.3)
t_out = at(T9, "goes", default=15.6)
KY = 96
slide_t = max(t_moves, t_order + 2.0)
t_in = max(t_in, slide_t + 0.4)
t_out = max(t_out, t_in + 0.6)
ky = [f'<g class="fade" style="--d:{t_pat:.2f}s"><rect x="70" y="10" width="220" height="28" rx="14" fill="{P}"/>'
      f'<text x="180" y="29" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">Coding Patterns, Part 4</text></g>',
      row(KY, S2, h=44, fs=20)]
for i in range(3):
    ky.append(cell(X0 + i * STEP, KY, CW, 44, S2[i], "hit", 20, cls="fade", d=t_make + 0.1 * i))
ky.append(f'<g class="pop" style="--d:{t_make:.2f}s">' + walk(frame_box(1, KY, 44), [(slide_t, -STEP)]) + "</g>")
ky.append(txt(X0 + 2 * STEP + CW / 2, KY - 16, "always 3 long", 14, LIME, extra=BOLD, cls="fade", d=t_make + 0.5))
ky.append(cell(X0, KY, CW, 44, S2[0], "off", 20, cls="fade", d=slide_t + 0.2))
ky.append(cell(X0 + 3 * STEP, KY, CW, 44, S2[3], "hit", 20, cls="fade", d=slide_t + 0.2))
ky.append(f'<g class="up" style="--d:{t_order:.2f}s"><rect x="40" y="160" width="280" height="36" rx="10" fill="{P}"/>'
          f'<text x="180" y="183" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">order is ignored: only how many</text></g>')
ky.append(f'<g class="pop" style="--d:{t_in:.2f}s"><rect x="194" y="212" width="124" height="36" rx="10" fill="{LIME}"/>'
          f'<text x="256" y="235" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">t comes in</text></g>')
ky.append(f'<g class="pop" style="--d:{t_out:.2f}s"><rect x="42" y="212" width="124" height="36" rx="10" fill="{CORAL}"/>'
          f'<text x="104" y="235" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">z goes out</text></g>')
ky.append(caption("One letter in, one out, per step.", t_out + 1.0))
figs["KeyIdea"] = "\n".join(ky)

# ---------- the score board ----------
TR = trace(S1, S2, SHOWN)
assert [t[2] for t in TR] == [2, 2, 3, 2, 2, 0]
COLX = [58, 128, 198, 268]
BW = 42


def fmt(v):
    return "0" if v == 0 else (f"+{v}" if v > 0 else f"−{-v}")


def score_mark(x, zero, unit, v):
    """The bar and number for one score."""
    col = LIME if v == 0 else CORAL
    if v == 0:
        body = f'<rect x="{x - BW / 2:g}" y="{zero - 3}" width="{BW}" height="6" rx="3" fill="{col}"/>'
        ty = zero - 9
    elif v > 0:
        body = f'<rect x="{x - BW / 2:g}" y="{zero - v * unit}" width="{BW}" height="{v * unit}" rx="5" fill="{col}"/>'
        ty = zero - v * unit - 7
    else:
        body = f'<rect x="{x - BW / 2:g}" y="{zero}" width="{BW}" height="{-v * unit}" rx="5" fill="{col}"/>'
        ty = zero - v * unit + 19
    return body + f'<text x="{x:g}" y="{ty}" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{col}">{fmt(v)}</text>'


def timed(values, times, draw):
    """values[k] is drawn from times[k] until times[k + 1]."""
    out = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = f'<g class="fade" style="--d:{t:.2f}s">{draw(v)}</g>'
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        out.append(el)
    return "\n".join(out)


def board(columns, zero, unit, label_y, others=True, d=0.2):
    """columns: one list of (score, time) per shown letter."""
    out = [f'<path d="M24 {zero} H302" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4"/>',
           txt(14, zero + 5, "0", 13, MUT)]
    for k, ch in enumerate(SHOWN):
        x = COLX[k]
        out.append(cell(x - 15, label_y, 30, 28, ch, "panel", 17))
        vals = columns[k]
        out.append(timed([v for v, _ in vals], [t for _, t in vals], lambda v, x=x: score_mark(x, zero, unit, v)))
    if others:
        out.append(txt(328, zero - 9, "0", 17, LIME, extra=' class="code" font-weight="600"'))
        out.append(f'<rect x="312" y="{zero - 3}" width="32" height="6" rx="3" fill="{LIME}"/>')
        out.append(txt(328, label_y + 13, "other", 12, MUT))
        out.append(txt(328, label_y + 27, "22", 12, MUT))
    return f'<g class="fade" style="--d:{d:.2f}s">' + "\n".join(out) + "</g>"


# ---------- The score of each letter ----------
T10 = "Give each letter a score."
t_score = at(T10, "score", 2, default=2.0)
t_zero = at(T10, "Zero", default=6.0)
t_plus = at(T10, "Plus", default=8.0)
t_minus = at(T10, "minus", 2, default=9.5)
t_zot = at(T10, "In", default=11.5)
t_extra = at(T10, "extra", default=12.5)
t_short = at(T10, "short", 2, default=14.0)
t_when = at(T10, "When", default=15.5)
ZERO = 148
bl = [row(10, S2, h=34)]
for i in range(3):
    bl.append(cell(X0 + i * STEP, 10, CW, 34, S2[i], "hit", cls="fade", d=0.3))
bl.append(f'<g class="pop" style="--d:.3s">{frame_box(0, 10, 34)}</g>')
bl.append(f'<g class="up" style="--d:{t_score:.2f}s"><rect x="60" y="56" width="240" height="30" rx="8" fill="{P}"/>'
          f'<text x="180" y="76" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">score = have − need</text></g>')
first = TR[0][1]
cols = []
show_at = {"o": t_short, "t": t_zot + 0.4, "z": t_extra, "k": t_zot + 0.6}
for k, ch in enumerate(SHOWN):
    cols.append([(first[k], show_at[ch])])
bl.append(board(cols, ZERO, 30, 218, d=t_score + 0.3))
bl.append(swap_text(180, 270, ["0: just right", "+: too many", "−: short", "all zero would mean: a shuffle"],
                    [t_zero, t_plus, t_minus, t_when], fs=15, code=False, fills=[LIME, CORAL, CORAL, LIME]))
figs["Scores"] = "\n".join(bl)


# ---------- the walks: slides of the window, scores and the wrong number ----------
def slide_scores(step):
    """The two updates of slide `step` (1..5), in code order: the new letter, then the old one."""
    return (S2[step + M - 1], +1), (S2[step - 1], -1)


def walk_fig(first_step, cues, zero=138, unit=28, label_y=220, badge=True, status=None, extra=()):
    """cues: list of (t_in, t_out) for slides first_step, first_step + 1, ..."""
    pos0 = first_step - 1
    scores = {ch: TR[pos0][1][k] for k, ch in enumerate(SHOWN)}
    cols = {ch: [(scores[ch], 0.0)] for ch in SHOWN}
    wrong = TR[pos0][2]
    wrongs = [(str(wrong), 0.0)]
    out = [row(30, S2, h=36)]
    for i in range(N):
        if i < pos0:
            out.append(cell(X0 + i * STEP, 30, CW, 36, S2[i], "off"))
        elif i < pos0 + M:
            out.append(cell(X0 + i * STEP, 30, CW, 36, S2[i], "hit"))
    hops, notes = [], []
    for n, (t_in, t_out) in enumerate(cues):
        step = first_step + n
        assert t_in < t_out, (first_step, cues)
        new, old = S2[step + M - 1], S2[step - 1]
        hops.append((t_in, -STEP))
        out.append(cell(X0 + (step + M - 1) * STEP, 30, CW, 36, new, "hit", cls="fade", d=t_in))
        out.append(cell(X0 + (step - 1) * STEP, 30, CW, 36, old, "off", cls="fade", d=t_out))
        notes.append((f"+ {new} comes in", t_in, LIME))
        notes.append((f"− {old} goes out", t_out, CORAL))
        for (ch, d), t in zip(slide_scores(step), (t_in, t_out)):
            before = scores[ch]
            scores[ch] += d
            cols[ch].append((scores[ch], t + 0.3))
            wrong += (scores[ch] != 0) - (before != 0)
            wrongs.append((str(wrong), t + 0.5))
        assert [scores[ch] for ch in SHOWN] == TR[step][1] and wrong == TR[step][2]
    last = first_step + len(cues) - 1
    final_pos = last
    out.append(walk(frame_box(final_pos, 30, 36), hops))
    out.append(swap_text(180, 18, [n[0] for n in notes], [n[1] for n in notes], fs=15, code=False, fills=[n[2] for n in notes]))
    # keep only the moments where a score or the number really changes
    def dedupe(vals):
        keep = [vals[0]]
        for v, t in vals[1:]:
            if v != keep[-1][0]:
                keep.append((v, t))
        return keep
    out.append(board([dedupe(cols[ch]) for ch in SHOWN], zero, unit, label_y, d=0.1))
    if badge:
        ws = dedupe(wrongs)
        out.append(f'<rect x="92" y="250" width="176" height="42" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
        out.append(txt(150, 277, "wrong =", 16, MUT))
        out.append(swap_text(214, 281, [v for v, _ in ws], [t for _, t in ws], fs=28,
                             fills=[LIME if v == "0" else LW for v, _ in ws]))
    if status:
        out.append(swap_text(180, 278, [s for s, _, _ in status], [t for _, t, _ in status], fs=15, code=False,
                             fills=[c for _, _, c in status]))
    return out + list(extra)


# One slide, compared letter by letter
T11 = "One slide moves only two scores."
t_t = at(T11, "T", 1, default=4.0)
t_z = at(T11, "Z", default=7.5)
t_o = at(T11, "O", default=10.0)
t_others = at(T11, "other", default=12.0)
t_why = at(T11, "why", default=14.0)
so = walk_fig(1, [(t_t, t_z)], badge=False, status=[
    ("t: 0 → +1", t_t + 0.3, CORAL), ("z: +1 → 0", t_z + 0.3, LIME), ("o stays at −1", t_o, LW),
    ("the other letters never moved", t_others, MUT), ("why compare all 26 again?", t_why, LIME)])
so.append(outline(COLX[0] - 27, 116, 54, 136, t_o, color=LW, dash=True))
figs["SlideOnce"] = "\n".join(so)

# The wrong number
T12 = "Keep one number: how many are wrong."
t_call = at(T12, "Call", default=3.0)
t_here2 = at(T12, "Here", default=6.0)
t_off = at(T12, "take", default=10.0)
t_chg = at(T12, "change", default=12.0)
t_put = at(T12, "put", default=13.5)
t_done = at(T12, "reaches", default=16.5)
on = []
ott = TR[1][1]
assert ott == [-1, 1, 0, 0] and TR[1][2] == 2
on.append(board([[(v, 0.3)] for v in ott], 70, 30, 126, d=0.2))
for k, v in enumerate(ott):
    if v != 0:
        on.append(outline(COLX[k] - 25, 18, 50, 140, t_here2 + 0.3 * k, color=LW))
on.append(f'<g class="up" style="--d:{t_call:.2f}s"><rect x="92" y="164" width="176" height="42" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="150" y="191" text-anchor="middle" font-size="16" fill="{MUT}">wrong =</text></g>')
on.append(f'<text class="pop code" style="--d:{t_here2 + 0.5:.2f}s" x="214" y="195" text-anchor="middle" font-size="28" font-weight="600" fill="{LW}">2</text>')
for k, (s, d) in enumerate([("1. take the letter off: was it wrong?", t_off), ("2. change its score", t_chg),
                            ("3. put it back: is it wrong now?", t_put)]):
    y = 229 + k * 20
    on.append(txt(48, y, s, 14, LW, anchor="start", cls="fade", d=d))
on.append(caption("wrong = 0 means found.", t_done, y=292))
figs["OneNumber"] = "\n".join(on)

# Two more slides
T13 = "Two more slides, and nothing yet."
w13 = [(at(T13, "K", default=3.0), at(T13, "O", 1, default=4.6)),
       (at(T13, "O", 2, default=9.0), at(T13, "T", 1, default=10.5))]
figs["WalkMiddle"] = "\n".join(walk_fig(2, w13))

# The last two slides
T14 = "Five slides in, every score is zero."
w14 = [(at(T14, "T", 1, default=3.2), at(T14, "T", 2, default=4.4)),
       (at(T14, "O", 1, default=8.0), at(T14, "K", default=9.5))]
t_ans = at(T14, "true", default=16.0)
we = walk_fig(3 + 1, w14)
we.append(f'<g class="pop" style="--d:{t_ans:.2f}s"><rect x="274" y="250" width="78" height="42" rx="10" fill="{LIME}"/>'
          f'<text x="313" y="278" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{G}">true</text></g>')
same = at(T14, "nothing", default=6.0)
we.append(f'<g class="out" style="--d:{w14[1][0] - 0.1:.2f}s">' + txt(46, 275, "no change", 13, MUT, cls="fade", d=same) + "</g>")
figs["WalkEnd"] = "\n".join(we)

# ---------- The code: must match solution.check_inclusion line for line ----------
CODE = [
    (0, [("def ", K), ("check_inclusion(s1, s2):", W)]),
    (1, [("m = len(s1)", W)]),
    (1, [("if ", K), ("m > len(s2):", W)]),
    (2, [("return ", K), ("False", MUT)]),
    (1, [("bal = [", W), ("0", W), ("] * 26", W)]),
    (1, [("for ", K), ("i ", W), ("in ", K), ("range(m):", W)]),
    (2, [("bal[ord(s2[i]) - 97] += 1", LIME)]),
    (2, [("bal[ord(s1[i]) - 97] -= 1", CORAL)]),
    (1, [("wrong = sum(x != 0 for x in bal)", W)]),
    (1, [("for ", K), ("right ", W), ("in ", K), ("range(m, len(s2)):", W)]),
    (2, [("if ", K), ("wrong == 0:", W)]),
    (3, [("return ", K), ("True", MUT)]),
    (2, [("new, old = s2[right], s2[right - m]", W)]),
    (2, [("for ", K), ("ch, step ", W), ("in ", K), ("(new, 1), (old, -1):", W)]),
    (3, [("i = ord(ch) - 97", W)]),
    (3, [("wrong -= bal[i] != 0", CORAL)]),
    (3, [("bal[i] += step", W)]),
    (3, [("wrong += bal[i] != 0", LIME)]),
    (1, [("return ", K), ("wrong == 0", W)]),
]
SPLIT = 9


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


T15 = "Score the first window."
cg = [((2, 3), at(T15, "longer", default=2.5)), ((4, 4), at(T15, "starts", default=5.0)),
      ((5, 6), at(T15, "Add", default=7.5)), ((7, 7), at(T15, "subtract", default=10.0)),
      ((8, 8), at(T15, "count", default=12.5))]
figs["CodeStart"] = code_window(CODE[:SPLIT], y0=20, lh=23, h=SPLIT * 23 + 34, under=highlight_bars(cg, 20, 23)) + "\n" + \
    caption("Plus for the window, minus for s1.", at(T15, "zero", 2, default=14.0), y=282)

T16 = "Then slide, two updates at a time."
cs = [((0, 2), at(T16, "Before", default=2.5)), ((3, 4), at(T16, "take", default=5.0)),
      ((5, 6), at(T16, "remove", default=7.0)), ((7, 7), at(T16, "change", default=9.0)),
      ((8, 8), at(T16, "put", default=10.5)), ((9, 9), at(T16, "After", default=12.5))]
figs["CodeSlide"] = code_window(CODE[SPLIT:], y0=18, lh=24, h=(len(CODE) - SPLIT) * 24 + 34, under=highlight_bars(cs, 18, 24))

# ---------- The cost ----------
T17 = "Two updates a step, whatever the length."
assert counts_cost(10_000, 5_000) == 150_026 and wrong_cost(10_000, 5_000) == 20_000
c_sort = at(T17, "Sorting", default=2.5)
c_cmp = at(T17, "Comparing", default=7.0)
c_one = at(T17, "Keeping", default=12.0)
c_mem = at(T17, "memory", default=16.0)
BAR = 328
co = [txt(180, 22, "s2 = 10,000 letters, s1 = 5,000", 14, LW, extra=BOLD, cls="fade", d=0.1)]
for k, (lab, val, shown, d, color) in enumerate([
        ("sort every stretch", steps, "about 300,000,000", c_sort, CORAL),
        ("compare 26 scores", counts_cost(10_000, 5_000), "about 150,000", c_cmp, LW),
        ("one number: wrong", wrong_cost(10_000, 5_000), "20,000", c_one, LIME)]):
    y = 40 + k * 56
    width = max(BAR * val / steps, 1.5)
    co.append(txt(16, y + 14, lab, 14, MUT, anchor="start", cls="fade", d=d))
    co.append(txt(344, y + 14, shown, 15, color, anchor="end", extra=BOLD, cls="fade", d=d + 0.3))
    co.append(f'<rect class="grow" style="--d:{d + 0.2:.2f}s" x="16" y="{y + 22}" width="{width:g}" height="18" rx="{min(5, width / 2):g}" fill="{color}"/>')
co.append(f'<g class="up" style="--d:{c_mem:.2f}s"><rect x="8" y="214" width="344" height="40" rx="10" fill="{P}"/>'
          f'<text x="24" y="239" font-size="14" fill="{MUT}">memory</text>'
          f'<text x="336" y="239" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">26 scores</text></g>')
co.append(caption("Bars drawn to scale.", c_mem + 1.0, y=282, color=MUT))
figs["Cost"] = "\n".join(co)

# ---------- Watch out: a zero left in a dictionary ----------
T18 = "A zero left in a dictionary breaks the match."
assert check_plain_dict_bug(S1, S2) is False
w_dict = at(T18, "Some", default=3.5)
w_gone = at(T18, "gone", default=6.5)
w_zero = at(T18, "zero", 2, default=8.0)
w_diff = at(T18, "different", default=11.0)
w_false = at(T18, "false", default=13.0)
w_fix = at(T18, "Delete", default=14.5)
wo = [row(8, S2, h=34)]
for i in range(5, 8):
    wo.append(cell(X0 + i * STEP, 8, CW, 34, S2[i], "hit", cls="fade", d=0.3))


def pairs(y, label, items, d):
    out = [f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="52" rx="10" fill="{P}"/>',
           f'<text x="22" y="{y + 31}" font-size="14" fill="{MUT}">{label}</text></g>']
    for k, (ch, v) in enumerate(items):
        x = 104 + k * 60
        out.append(f'<g class="fade" style="--d:{d + 0.2:.2f}s"><rect x="{x}" y="{y + 10}" width="52" height="32" rx="7" fill="{MID}"/>'
                   f'<text x="{x + 26}" y="{y + 31}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LW}">{ch}:{v}</text></g>')
    return out


wo += pairs(56, "need", [("o", 2), ("t", 1)], w_dict)
wo += pairs(116, "window", [("o", 2), ("t", 1)], w_dict + 0.4)
for k, ch in enumerate(["z", "k"]):
    x = 224 + k * 60
    d = w_gone + 0.4 * k
    wo.append(f'<g class="pop" style="--d:{d:.2f}s"><rect x="{x}" y="126" width="52" height="32" rx="7" fill="{CORAL}"/>'
              f'<text x="{x + 26}" y="147" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{INK}">{ch}:0</text></g>')
wo.append(txt(180, 192, "left over, with a count of zero", 14, CORAL, cls="fade", d=w_zero))
wo.append(f'<g class="pop" style="--d:{w_diff:.2f}s">' + txt(180, 220, "need != window  →  returns False ✗", 15, CORAL, extra=BOLD) + "</g>")
wo.append(f'<g class="up" style="--d:{w_fix:.2f}s"><rect x="8" y="236" width="344" height="46" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="180" y="264" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">delete the key at zero, or use [0] * 26</text></g>')
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
