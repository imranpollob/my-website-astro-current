"""Generate the lc-min-stack short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-min-stack/figures.py src/components/shorts/figures/lc-min-stack
An optional second argument is another YAML file to read (used to draw before the short's YAML exists).
Walk timings come from public/shorts/lc-min-stack/audio/manifest.json when it exists;
before narration they are estimated from word positions. The piles replay the tested classes in solution.py.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (MinStack, OneSmallestStack, ScanStack, StrictTwoPileStack, TwoPileStack,  # noqa: E402
                      one_smallest_worst_reads, run, scan_worst_reads)

OUT = sys.argv[1]
SLUG = "lc-min-stack"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

SCAN_READS = scan_worst_reads()
ONE_READS = one_smallest_worst_reads()
assert SCAN_READS == 225_000_000 and ONE_READS == 100_000_000


def answers(cls, *steps):
    ops = [s if isinstance(s, tuple) else (s,) for s in steps]
    return [r for r in run(cls, ops) if r is not None]


WALK = (5, 8, 3, 6)
NOTES = []
_s = MinStack()
for _v in WALK:
    _s.push(_v)
    NOTES.append(_s.getMin())
assert NOTES == [5, 5, 3, 3]

# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out


WORDS = load_words()
if WORDS:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and kth-largest shorts) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "note": (P, LIME)}[state]
    stroke = f' stroke="{LIME}" stroke-width="1.5"' if state == "note" else ""
    return (f'<g><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cls = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    width = len(s) * fs * (0.6 if code else 0.55)
    left = {"middle": x - width / 2, "start": x, "end": x - width}[anchor]
    assert left >= 6 and left + width <= 354, (s, left, width)
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(s, d, y=284, color=LIME, fs=15):
    return txt(180, y, s, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def span(body, t_in=None, t_out=None):
    """body, fading in at t_in and gone from t_out."""
    assert t_in is None or t_out is None or t_out >= t_in + 0.35, (t_in, t_out, body[:80])
    if t_in is not None:
        body = g("fade", t_in, body)
    return body if t_out is None else g("out", t_out, body)


def move(d, dx, dy, body):
    if not dx and not dy:
        return body
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def walk_path(draw, path):
    """path: [(None, (x, y)), (t1, (x1, y1)), ...]; draw(x, y) at the final place, nested moves back."""
    fx, fy = path[-1][1]
    el = draw(fx, fy)
    for k in range(len(path) - 1, 0, -1):
        (px, py), (t, (qx, qy)) = path[k - 1][1], path[k]
        el = move(t, px - qx, py - qy, el)
    return el


def swap_text(x, y, values, times, fs=15, fills=None, code=False, anchor="middle"):
    """values[k] shows from times[k] until the next one takes its place."""
    fills = fills or [LW] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k], anchor, cls="fade", d=t, bold=True, code=code)
        if k < len(values) - 1:
            assert times[k + 1] - 0.3 >= t, (values, times)
            el = g("out", times[k + 1] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def frame_box(x, y, w, h, color=LIME, sw=3, rx=8, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def panel(x, y, w, h, rx=12):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{P}"/>'


def line(x1, y1, x2, y2, color=LW, sw=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{d}/>'


def arrow(x1, y1, x2, y2, color=LIME, sw=2.5, head=7):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - head * math.cos(a - s), y2 - head * math.sin(a - s)) for s in (0.7, -0.7)]
    return (line(x1, y1, x2, y2, color, sw)
            + f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" '
              f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, marks=()):
    """lines: list of (indent_level, [(text, color), ...]). marks: (first line, line count, start, end)."""
    h = len(lines) * lh + 32
    assert y0 + h <= 296
    out = [f'<rect x="8" y="{y0}" width="344" height="{h:g}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    for first, count, start, end in marks:
        el = g("fade", start, f'<rect x="14" y="{y0 + 40 + first * lh - 13:g}" width="332" height="{count * lh - 1:g}" rx="4" fill="{MID}"/>')
        out.append(g("out", end, el) if end else el)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 40 + i * lh
        assert 20 + 16 * ind + sum(len(t) for t, _ in parts) * fs * 0.6 < 348, parts
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.05 * i:.2f}s" x="{20 + 16 * ind}" y="{y:g}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the pile ----------
BASE, STEP, CH = 236, 40, 36


def sy(i, base=BASE):
    """Top edge of slot i, counted from the bottom."""
    return base - (i + 1) * STEP + 2


def cup(x, w, base=BASE, slots=4, color=MID):
    """An open-topped holder around a pile of `slots` entries w wide."""
    topy = base - slots * STEP + 4
    return (f'<path d="M{x - 7:g} {topy:g} V{base + 6:g} H{x + w + 7:g} V{topy:g}" fill="none" stroke="{color}" '
            f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def item(x, i, w, v, state="on", base=BASE, t_in=None, t_out=None, fs=18):
    """One entry of a pile: drops in from above at t_in, and lifts away at t_out."""
    path = [(None, (x, sy(i, base)))]
    if t_in is not None:
        path = [(None, (x, sy(i, base) - 34)), (t_in, (x, sy(i, base)))]
    if t_out is not None:
        assert t_in is None or t_out >= t_in + 0.5, (v, t_in, t_out)
        path.append((t_out, (x, sy(i, base) - 34)))
    el = walk_path(lambda a, b: cell(a, b, w, CH, v, state, fs), path)
    return span(el, t_in, None if t_out is None else t_out + 0.25)


def ring(x, i, w, color=LIME, base=BASE):
    return frame_box(x - 3, sy(i, base) - 3, w + 6, CH + 6, color, 3, 9)


figs = {}

# ---------- Cover: two piles and their answers (final state) ----------
assert answers(MinStack, ("push", 5), ("push", 8), ("push", 3), "getMin", "pop", "getMin") == [3, 5]
cv = [txt(180, 30, "push 5, push 8, push 3", 16, LW, bold=True, code=True)]
for x, vals, low in ((34, [5, 8, 3], 3), (236, [5, 8], 5)):
    cv.append(cup(x, 90, 210, 3))
    cv += [item(x, i, 90, v, "hit" if v == low else "on", 210) for i, v in enumerate(vals)]
    cv.append(panel(x - 16, 228, 122, 42, 10))
    cv.append(txt(x + 45, 255, f"getMin → {low}", 14, LIME, bold=True, code=True))
cv.append(arrow(152, 146, 208, 146, LW, 3, 9))
cv.append(txt(180, 132, "pop", 15, LW, bold=True, code=True))
cv.append(txt(180, 292, "smallest number, in one step", 14, MUT))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: push, pop, top ----------
C = card("A stack only works from the top.")
a_push, a_pop, a_top = at(C, "Push puts"), at(C, "Pop takes"), at(C, "Top reads")
a_5, a_8, a_3 = at(C, "Push five"), at(C, "then eight"), at(C, "then three")
a_say3 = at(C, "Top says three")
a_pp = at(C, "Pop and")
a_say8 = at(C, "top says eight")
assert answers(MinStack, ("push", 5), ("push", 8), ("push", 3), "top", "pop", "top") == [3, 8]
X, W = 42, 92
tp = [cup(X, W, BASE, 3), txt(X + W / 2, 270, "the stack", 13, MUT)]
tp += [item(X, 0, W, 5, t_in=a_5), item(X, 1, W, 8, t_in=a_8), item(X, 2, W, 3, t_in=a_3, t_out=a_pp)]
tp.append(span(ring(X, 2, W), a_say3, a_pp))
tp.append(span(ring(X, 1, W), a_say8))
for k, (name, what, t) in enumerate((("push(x)", "add on top", a_push), ("pop()", "remove the top", a_pop),
                                     ("top()", "read the top", a_top))):
    y = 24 + k * 50
    tp.append(g("up", t, panel(176, y, 168, 44, 10) + txt(188, y + 19, name, 14, LIME, "start", bold=True, code=True)
                + txt(188, y + 37, what, 13, MUT, "start")))
tp.append(span(panel(176, 190, 168, 46, 10), a_say3 - 0.2))
tp.append(swap_text(260, 219, ["top() → 3", "top() → 8"], [a_say3, a_say8], fs=17, fills=[LW, LIME], code=True))
figs["TheProblem"] = "\n".join(tp)

# ---------- One more call: get min ----------
C = card("One more call asks for the smallest.")
b_call = at(C, "Get min returns")
b_2, b_9 = at(C, "Push two"), at(C, "then nine")
b_say2 = at(C, "Get min says two")
b_bur = at(C, "buried under")
b_pop = at(C, "Pop twice")
b_gone = at(C, "the two is gone")
b_say5 = at(C, "get min says five")
assert answers(MinStack, ("push", 5), ("push", 8), ("push", 2), ("push", 9), "getMin", "pop", "pop", "getMin") == [2, 5]
gm = [cup(X, W), item(X, 0, W, 5), item(X, 1, W, 8),
      item(X, 2, W, 2, t_in=b_2, t_out=max(b_pop + 0.8, b_gone - 0.2)), item(X, 3, W, 9, t_in=b_9, t_out=b_pop),
      span(ring(X, 2, W), b_say2, b_pop + 0.5),
      span(txt(144, sy(2) + 24, "← buried", 13, LIME, "start", bold=True), b_bur, b_pop + 0.5),
      span(ring(X, 0, W), b_say5),
      span(txt(144, sy(0) + 24, "← smallest", 13, LIME, "start", bold=True), b_say5 + 0.2),
      g("up", b_call, panel(220, 16, 132, 66, 10) + txt(286, 43, "getMin()", 16, LIME, bold=True, code=True)
        + txt(286, 66, "the smallest", 13, MUT))]
gm.append(span(panel(220, 96, 132, 48, 10), b_say2 - 0.2))
gm.append(swap_text(286, 127, ["getMin → 2", "getMin → 5"], [b_say2, b_say5], fs=17, fills=[LW, LIME], code=True))
figs["GetMin"] = "\n".join(gm)

# ---------- The rules ----------
C = card("Every call must take constant time.")
r_tall = at(C, "However tall")
r_same = at(C, "about the same")
r_calls = at(C, "There can be")
r_neg = at(C, "Numbers can be")
r_empty = at(C, "Pop top and")
ru = [txt(70, 112, "3 items", 13, MUT), txt(190, 112, "30,000 items", 13, MUT)]
for k in range(3):
    ru.append(f'<rect class="fade" style="--d:{0.3 + 0.1 * k:.2f}s" x="46" y="{82 - k * 11}" width="48" height="9" rx="2" fill="{LW}"/>')
for k in range(9):
    ru.append(f'<rect class="fade" style="--d:{r_tall + 0.06 * k:.2f}s" x="166" y="{82 - k * 9}" width="48" height="7" rx="2" fill="{LW}"/>')
ru.append(span(txt(292, 52, "one call:", 15, LIME, bold=True) + txt(292, 72, "same cost", 15, LIME, bold=True)
               + txt(292, 92, "for both", 15, LIME, bold=True), r_same))
for y, s, t, color in ((126, "at most 30,000 calls", r_calls, LW),
                       (180, "numbers: anywhere in ±2.1 billion", r_neg, LW),
                       (234, "pop, top, getMin: never on empty", r_empty, LIME)):
    ru.append(g("up", t, panel(12, y, 336, 46, 10) + txt(180, y + 29, s, 14, color, bold=True)))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: who is next? ----------
C = card("The smallest just left. Who is next?")
w_holds = at(C, "The pile holds")
w_5, w_8, w_3 = at(C, "holds five", word=1), at(C, "eight then"), at(C, "three on top")
w_small = at(C, "The smallest is three")
w_pop = at(C, "Pop it")
w_again = at(C, "smallest is five again")
w_how = at(C, "But how would")
w_look = at(C, "without looking")
wn = [cup(X, W, BASE, 3), item(X, 0, W, 5, t_in=w_5), item(X, 1, W, 8, t_in=w_8),
      item(X, 2, W, 3, "hit", t_in=w_3, t_out=w_pop),
      span(ring(X, 2, W), w_small, w_pop),
      span(txt(150, sy(2) + 24, "← smallest", 13, LIME, "start", bold=True), w_small, w_pop),
      span(ring(X, 0, W), w_again),
      span(txt(150, sy(0) + 24, "← now 5", 13, LIME, "start", bold=True), w_again)]
wn.append(span(frame_box(X - 14, sy(1) - 8, W + 28, 2 * STEP + 10, MUT, 2, 8, True), w_how))
for k, (dx, dy) in enumerate(((250, 66), (290, 100), (252, 138))):
    wn.append(g("fade", w_how + 0.2 * k, g("drop", w_how + 0.2 * k, txt(dx, dy, "?", 34, CORAL, bold=True))))
wn.append(caption("...without searching the pile?", w_look, y=276, fs=16))
figs["WhoIsNext"] = "\n".join(wn)

# ---------- The obvious way: scan ----------
C = card("Search the whole pile each time.")
s_keep = at(C, "Keep a plain")
s_for = at(C, "For get min")
s_read = [at(C, "Read five"), at(C, "then eight"), at(C, "then three"), at(C, "then six")]
s_ans = at(C, "The answer is three")
s_quick = at(C, "Push pop and")
scan = ScanStack()
for v in WALK:
    scan.push(v)
assert scan.getMin() == 3 and scan.reads == 4
X2 = 64
sc = [cup(X2, W), txt(X2 + W / 2, 260, "a plain list", 13, MUT)]
sc += [item(X2, i, W, v, t_in=s_keep + 0.2 * i) for i, v in enumerate(WALK)]
spots = [(None, (X2 - 16, sy(0) + CH / 2))] + [(s_read[i], (X2 - 16, sy(i) + CH / 2)) for i in range(1, 4)]
sc.append(span(walk_path(lambda x, y: arrow(x - 30, y, x, y, LIME, 3, 9), spots), s_read[0]))
for i in range(4):
    sc.append(span(ring(X2, i, W), s_read[i], s_read[i + 1] if i < 3 else s_ans))
sc.append(g("up", s_for, panel(192, 72, 152, 82, 10) + txt(268, 96, "smallest so far", 13, MUT)))
sc.append(swap_text(268, 138, ["5", "3"], [s_read[0] + 0.2, s_read[2] + 0.2], fs=30, fills=[LW, LIME], code=True))
sc.append(span(panel(192, 164, 152, 42, 10) + txt(268, 191, "getMin → 3", 15, LIME, bold=True, code=True), s_ans))
sc.append(caption("push, pop, top: one step ✓", s_quick, y=288, fs=14))
figs["ScanWay"] = "\n".join(sc)

# ---------- The cost of scanning ----------
C = card("Every question reads it all again.")
k_push = at(C, "Push fifteen")
k_ask = at(C, "then ask for")
k_each = at(C, "Each question")
k_total = at(C, "two hundred and")
k_never = at(C, "The pile never")
k_again = at(C, "again and again")
co = [txt(180, 24, "15,000 pushes, then 15,000 getMin", 14, LW, cls="fade", d=k_push, bold=True)]


def strip_row(y, label, t):
    out = [txt(16, y + 17, label, 13, MUT, "start", cls="fade", d=t)]
    out.append(span("".join(f'<rect x="{112 + i * 19}" y="{y}" width="16" height="24" rx="3" fill="{MID}"/>' for i in range(12)), k_ask))
    out.append(f'<g class="grow" style="--d:{t:.2f}s">'
               + "".join(f'<rect x="{112 + i * 19}" y="{y}" width="16" height="24" rx="3" fill="{CORAL}"/>' for i in range(12))
               + "</g>")
    return "".join(out)


co.append(strip_row(46, "getMin 1", k_each))
co.append(strip_row(78, "getMin 2", k_each + 0.8))
co.append(strip_row(110, "getMin 3", k_each + 1.6))
co.append(txt(226, 156, "⋮", 20, MUT, cls="fade", d=k_each + 2.0, bold=True))
co.append(strip_row(166, "getMin 15,000", min(k_each + 2.2, k_total - 0.1)))
co.append(span(panel(30, 204, 300, 46, 10), k_total - 0.2))
co.append(txt(180, 234, "225,000,000 reads", 19, CORAL, cls="fade", d=k_total, bold=True, code=True))
co.append(txt(180, 272, "the pile never changed", 14, MUT, cls="fade", d=k_never, bold=True))
co.append(txt(180, 292, "same numbers, read over and over", 14, LW, cls="fade", d=k_again, bold=True))
figs["ScanCost"] = "\n".join(co)

# ---------- A better try: one remembered number ----------
C = card("Remember one smallest number.")
o_keep = at(C, "Keep one extra")
o_low = at(C, "A push lowers")
o_5 = at(C, "Push five")
o_is5 = at(C, "it is five")
o_8 = at(C, "Eight changes")
o_3 = at(C, "Three lowers")
o_to3 = at(C, "to three")
o_6 = at(C, "Six changes")
o_get = at(C, "Get min just")
one = OneSmallestStack()
seen = []
for v in WALK:
    one.push(v)
    seen.append(one.getMin())
assert seen == [5, 5, 3, 3]
on = [cup(X2, W), txt(X2 + W / 2, 260, "the stack", 13, MUT)]
on += [item(X2, i, W, v, t_in=t) for i, (v, t) in enumerate(zip(WALK, (o_5, o_8, o_3, o_6)))]
on.append(g("up", o_keep, panel(194, 46, 150, 100, 10) + txt(269, 70, "smallest", 14, MUT)))
on.append(swap_text(269, 122, ["5", "3"], [o_is5, o_to3], fs=36, fills=[LW, LIME], code=True))
on.append(swap_text(269, 172, ["smaller? lower it", "no change", "3 < 5: lower it", "no change"],
                    [o_low, o_8 + 0.2, o_3 + 0.2, o_6 + 0.2], fs=14, fills=[LW, MUT, LIME, MUT]))
on.append(span(panel(194, 190, 150, 42, 10) + txt(269, 217, "getMin → 3", 15, LIME, bold=True, code=True), o_get))
on.append(caption("one step, no search ✓", o_get + 0.6, y=288, fs=14))
figs["OneNumber"] = "\n".join(on)

# ---------- The catch: popping the smallest ----------
C = card("Popping the smallest forces a search.")
q_6 = at(C, "Pop the six")
q_right = at(C, "still right")
q_3 = at(C, "Pop the three")
q_wrong = at(C, "it is wrong")
q_search = at(C, "We must search")
q_find = at(C, "to find five")
q_tall = at(C, "On a pile")
q_total = at(C, "a hundred million")
one = OneSmallestStack()
for v in WALK:
    one.push(v)
one.pop()
assert (one.getMin(), one.reads) == (3, 0)
one.pop()
assert (one.getMin(), one.reads) == (5, 2)
pc = [cup(X2, W, 196), item(X2, 0, W, 5, base=196), item(X2, 1, W, 8, base=196),
      item(X2, 2, W, 3, base=196, t_out=q_3 + 0.1), item(X2, 3, W, 6, base=196, t_out=q_6 + 0.1),
      panel(194, 56, 150, 88, 10), txt(269, 80, "smallest", 14, MUT)]
pc.append(span(txt(269, 126, "3", 36, LIME, bold=True, code=True), None, q_wrong - 0.3))
pc.append(span(txt(269, 126, "3", 36, CORAL, cls="fade", d=q_wrong, bold=True, code=True), None, q_find - 0.3))
pc.append(txt(269, 126, "5", 36, LIME, cls="fade", d=q_find, bold=True, code=True))
pc.append(swap_text(269, 170, ["still right ✓", "3 is gone ✗", "search: 5, 8", "found 5"],
                    [q_right, q_wrong, q_search, q_find], fs=14, fills=[LIME, CORAL, CORAL, LIME]))
pc.append(span(ring(X2, 0, W, CORAL, 196), q_search, q_search + 0.6))
pc.append(span(ring(X2, 1, W, CORAL, 196), q_search + 0.7, q_find + 0.2))
pc.append(span(ring(X2, 0, W, LIME, 196), q_find + 0.2))
pc.append(g("up", q_tall, panel(12, 216, 336, 76, 10) + txt(180, 240, "10,000 items: push 1, pop, search, repeat", 13, LW, bold=True)))
pc.append(txt(180, 272, "100,000,000 reads", 19, CORAL, cls="fade", d=q_total, bold=True, code=True))
figs["PopCatch"] = "\n".join(pc)

# ---------- pairs: a number and its note ----------
VX, VW, NX, NW = 34, 78, 120, 78


def pair(i, v, note, base=BASE, t_in=None, t_note=None, t_out=None):
    """A value with its note beside it; both leave together."""
    value = item(VX, i, VW, v, base=base, t_in=t_in)
    mark = cell(NX, sy(i, base), NW, CH, note, "note")
    if t_note is not None:
        mark = g("fade", t_note, g("pop", t_note, mark))
    both = value + mark
    if t_out is None:
        return both
    return g("out", t_out + 0.25, move(t_out, 0, 34, f'<g transform="translate(0 -34)">{both}</g>'))


def heads(base=BASE, slots=4, d=None):
    y = base - slots * STEP - 6
    a = dict(cls="fade", d=d) if d is not None else {}
    return (txt(VX + VW / 2, y, "number", 13, MUT, **a) + txt(NX + NW / 2, y, "smallest", 13, LIME, bold=True, **a)
            + cup(VX, NX + NW - VX, base, slots))


# ---------- The key idea ----------
C = card("Each item notes the smallest so far.")
y_on = at(C, "When a number")
y_beside = at(C, "write beside it")
y_smaller = at(C, "That is the smaller")
y_below = at(C, "the note below")
y_top = at(C, "The top note")
y_never = at(C, "Nothing is ever")
ki = [heads(BASE, 3), pair(0, 5, 5), item(VX, 1, VW, 8, t_in=y_on)]
ki.append(span(frame_box(NX + 1, sy(1) + 1, NW - 2, CH - 2, LIME, 2, 6, True)
               + txt(NX + NW / 2, sy(1) + 24, "?", 18, LIME, bold=True), y_beside, y_below + 0.3))
ki.append(g("fade", y_below + 0.6, g("pop", y_below + 0.6, cell(NX, sy(1), NW, CH, 5, "note"))))
ki.append(g("up", y_smaller, panel(214, 178, 138, 64, 10) + txt(283, 200, "the smaller of", 13, MUT)
            + txt(283, 228, "min(8, 5) = 5", 14, LIME, bold=True, code=True)))
ki.append(span(frame_box(NX - 3, sy(0) - 3, NW + 6, CH + 6, MUT, 2.5, 8), y_below, y_top - 0.3))
ki.append(span(frame_box(NX - 3, sy(1) - 3, NW + 6, CH + 6, LIME, 3, 9)
               + arrow(238, sy(1) - 16, NX + NW + 9, sy(1) + 8) + txt(280, sy(1) - 18, "getMin()", 15, LIME, bold=True, code=True), y_top))
ki.append(caption("never search the pile", y_never, y=276, fs=16))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works ----------
C = card("What is under an item never changes.")
h_top = at(C, "only changes at")
h_in = at(C, "So while an")
h_below = at(C, "everything below")
h_true = at(C, "Its note stays")
h_pop = at(C, "Pop the item")
h_leaves = at(C, "its note leaves")
wy = [heads(BASE, 4), pair(0, 5, 5), pair(1, 8, 5, t_out=h_leaves)]
# two entries come and go above the watched item
for i, (v, note, t_in, t_out) in enumerate(((3, 3, h_top, h_true + 0.4), (6, 3, h_in, h_true)), 2):
    both = item(VX, i, VW, v, t_in=t_in) + g("fade", t_in + 0.2, cell(NX, sy(i), NW, CH, note, "note"))
    wy.append(g("out", t_out + 0.25, move(t_out, 0, 34, f'<g transform="translate(0 -34)">{both}</g>')))
wy.append(span(frame_box(VX - 3, sy(1) - 3, NX + NW - VX + 6, CH + 6, LIME, 3, 9)
               + txt(206, sy(1) + 24, "← watch this one", 13, LIME, "start", bold=True), h_in + 0.2, h_leaves))
wy.append(span(txt(206, sy(3) + 24, "changes happen", 13, CORAL, "start", bold=True)
               + txt(206, sy(3) + 42, "up here", 13, CORAL, "start", bold=True), h_top, h_pop))
wy.append(span(frame_box(VX - 3, sy(0) - 1, NX + NW - VX + 6, CH + 4, MUT, 2, 8, True)
               + txt(206, sy(0) + 24, "← stays put", 13, LW, "start", bold=True), h_below))
wy.append(span(txt(206, sy(2) + 30, "5 is still true ✓", 14, LIME, "start", bold=True), h_true + 0.8, h_pop))
wy.append(caption("Popped: item and note leave together", h_leaves + 0.4, y=276, fs=14))
figs["WhySafe"] = "\n".join(wy)

# ---------- The walk: pushes ----------
C = card("Write the note as each number arrives.")
p_in = [at(C, "Push five"), at(C, "Push eight"), at(C, "Push three"), at(C, "Push six")]
p_note = [at(C, "Its note is five", word=3), at(C, "the note says five", word=3),
          at(C, "its note says three", word=3), at(C, "Its note says three", word=3, nth=2)]
p_small = at(C, "Five is smaller")
p_new = at(C, "That is a new")
wp = [heads()]
for i, (v, note) in enumerate(zip(WALK, NOTES)):
    wp.append(pair(i, v, note, t_in=p_in[i], t_note=p_note[i]))
    wp.append(span(frame_box(VX - 3, sy(i) - 3, NX + NW - VX + 6, CH + 6, LIME, 3, 9), p_in[i],
                   p_in[i + 1] - 0.2 if i < 3 else None))
wp.append(panel(212, 120, 142, 76, 10))
wp.append(txt(283, 146, "note", 13, MUT))
wp.append(swap_text(283, 178, ["first: 5", "min(8,5) = 5", "min(3,5) = 3", "min(6,3) = 3"],
                    [p_in[0] + 0.3, p_small, p_new, p_in[3] + 0.3], fs=14, fills=[LW, LW, LIME, LW], code=True))
wp.append(caption("Each note: smallest from there down", p_note[3] + 0.5, y=280, fs=14))
figs["WalkPush"] = "\n".join(wp)

# ---------- The walk: pops ----------
C = card("A pop brings the old answer back.")
m_get = at(C, "Get min reads")
m_three = at(C, "note three", word=1)
m_pop1 = at(C, "The six leaves") - 0.2
m_say3 = at(C, "top note says three")
m_pop2 = at(C, "The three takes")
m_say5 = at(C, "top note says five")
m_top = at(C, "Top reads eight")
assert answers(MinStack, *[("push", v) for v in WALK], "getMin", "pop", "getMin", "pop", "getMin", "top") == [3, 3, 5, 8]
wo = [heads(), pair(0, 5, 5), pair(1, 8, 5), pair(2, 3, 3, t_out=m_pop2 + 0.1), pair(3, 6, 3, t_out=m_pop1)]


def note_ring(i):
    return frame_box(NX - 3, sy(i) - 3, NW + 6, CH + 6, LIME, 3, 9)


wo.append(span(note_ring(3), m_get, m_pop1))
wo.append(span(note_ring(2), m_say3, m_pop2))
wo.append(span(note_ring(1), m_say5, m_top))
wo.append(span(frame_box(VX - 3, sy(1) - 3, VW + 6, CH + 6, LIME, 3, 9), m_top))
wo.append(span(panel(212, 96, 142, 76, 10), m_three - 0.2))
wo.append(swap_text(283, 128, ["getMin → 3", "pop: 6 leaves", "getMin → 3", "pop: 3 leaves", "getMin → 5"],
                    [m_three, m_pop1, m_say3, m_pop2, m_say5 - 0.3], fs=15,
                    fills=[LIME, CORAL, LIME, CORAL, LIME], code=True))
wo.append(txt(283, 158, "top → 8", 15, LW, cls="fade", d=m_top, bold=True, code=True))
wo.append(caption("No searching: just read the top ✓", m_top + 0.7, y=280, fs=14))
figs["WalkPop"] = "\n".join(wo)

# ---------- Code (must match solution.py line for line) ----------
KW, WH = LIME, LW
CODE = [
    (0, [("class ", KW), ("MinStack:", WH)]),
    (1, [("def ", KW), ("__init__(self):", WH)]),
    (2, [("self.stack = []", WH)]),
    (1, [("def ", KW), ("push(self, val):", WH)]),
    (2, [("low = val", WH)]),
    (2, [("if ", KW), ("self.stack:", WH)]),
    (3, [("low = min(val, self.stack[-1][1])", LIME)]),
    (2, [("self.stack.append((val, low))", WH)]),
    (1, [("def ", KW), ("pop(self):", WH)]),
    (2, [("self.stack.pop()", WH)]),
    (1, [("def ", KW), ("top(self):", WH)]),
    (2, [("return ", KW), ("self.stack[-1][0]", WH)]),
    (1, [("def ", KW), ("getMin(self):", WH)]),
    (2, [("return ", KW), ("self.stack[-1][1]", LIME)]),
]
C = card("One list of pairs, four short methods.")
c_pair = at(C, "Each entry")
c_cmp = at(C, "Push compares")
c_add = at(C, "then adds")
c_pop = at(C, "Pop drops")
c_top = at(C, "Top reads")
c_get = at(C, "get min reads")
figs["Code"] = code_window(CODE, y0=4, fs=13, lh=18.4, marks=[
    (7, 1, c_pair, c_cmp), (3, 4, c_cmp, c_add), (7, 1, c_add, c_pop), (8, 2, c_pop, c_top),
    (10, 2, c_top, c_get), (12, 2, c_get, None)])

# ---------- Cost: bars to scale ----------
C = card("No call ever searches the pile.")
z_calls = at(C, "There are thirty")
z_scan = at(C, "Searching every time")
z_one = at(C, "Remembering one")
z_note = at(C, "With a note")
z_steps = at(C, "a few small")
z_price = at(C, "The price is")


def bar(y, v, color, d):
    w = max(3, 328 * v / SCAN_READS)
    return f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{w:.1f}" height="22" rx="{min(5, w / 2):g}" fill="{color}"/>'


figs["Cost"] = "\n".join([
    txt(180, 24, "30,000 calls: a hard case for each", 14, LW, cls="fade", d=z_calls, bold=True),
    txt(16, 58, "search on every getMin", 13, MUT, "start", cls="fade", d=z_scan),
    bar(66, SCAN_READS, CORAL, z_scan + 0.1),
    txt(344, 108, "225,000,000 reads", 14, CORAL, "end", cls="fade", d=z_scan + 1.0, bold=True),
    txt(16, 126, "one remembered number", 13, MUT, "start", cls="fade", d=z_one),
    bar(134, ONE_READS, CORAL, z_one + 0.1),
    txt(16 + 328 * ONE_READS / SCAN_READS + 8, 150, "100,000,000", 14, CORAL, "start", cls="fade", d=z_one + 1.0, bold=True),
    txt(16, 184, "a note on every item", 13, MUT, "start", cls="fade", d=z_note),
    bar(192, 30_000, LIME, z_note + 0.1),
    txt(28, 208, "no search: a few steps per call", 14, LIME, "start", cls="fade", d=z_steps, bold=True),
    g("up", z_price, panel(16, 232, 328, 56, 10) + txt(180, 256, "price: one extra number per item", 14, LW, bold=True)
      + txt(180, 276, "bars to scale by entries searched", 13, MUT)),
])

# ---------- The leaner version: two piles ----------
LX, RX, TW = 40, 228, 88


def two_heads():
    return (txt(LX + TW / 2, 36, "numbers", 14, MUT) + txt(RX + TW / 2, 36, "notes", 14, LIME, bold=True)
            + cup(LX, TW, 210) + cup(RX, TW, 210))


C = card("Write down only the new smallest numbers.")
l_second = at(C, "Keep a second")
l_only = at(C, "A number goes")
l_in = [at(C, "Push five", word=1), at(C, "eight three"), at(C, "three and six"), at(C, "three and six", word=2)]
l_only53 = at(C, "Only five and")
l_pop6 = at(C, "Pop the six")
l_stay = at(C, "the notes stay")
l_pop3 = at(C, "Pop the three")
l_both = at(C, "it leaves both")
two = TwoPileStack()
for v in WALK:
    two.push(v)
assert two.mins == [5, 3]
two.pop()
assert (two.values, two.mins) == ([5, 8, 3], [5, 3])
two.pop()
assert (two.values, two.mins) == ([5, 8], [5])


def fly_note(nslot, vslot, v, t):
    path = [(None, (LX, sy(vslot, 210))), (t, (RX, sy(nslot, 210)))]
    return g("fade", t - 0.05, walk_path(lambda x, y: cell(x, y, TW, CH, v, "note"), path))


def leave(body, t):
    return g("out", t + 0.25, move(t, 0, 34, f'<g transform="translate(0 -34)">{body}</g>'))


tw = [span(two_heads(), l_second)]
pop6 = l_pop6 + 0.3
pop3 = max(l_both, l_pop3 + 0.3)
tw.append(item(LX, 0, TW, 5, base=210, t_in=l_in[0]))
tw.append(item(LX, 1, TW, 8, base=210, t_in=l_in[1]))
tw.append(item(LX, 2, TW, 3, base=210, t_in=l_in[2], t_out=pop3))
tw.append(item(LX, 3, TW, 6, base=210, t_in=l_in[3], t_out=pop6))
tw.append(fly_note(0, 0, 5, l_in[0] + 0.5))
tw.append(leave(fly_note(1, 2, 3, l_in[2] + 0.5), pop3))
tw.append(span(txt(180, sy(1, 210) + 24, "8 > 5", 14, CORAL, bold=True, code=True), l_in[3] + 0.5, l_pop6))
tw.append(span(txt(180, sy(3, 210) + 24, "6 > 3", 14, CORAL, bold=True, code=True), l_in[3] + 0.5, l_pop6))
tw.append(span(frame_box(RX - 4, sy(1, 210) - 4, TW + 8, 2 * STEP + 4, LIME, 3, 9), l_only53, l_pop6))
tw.append(panel(20, 232, 320, 60, 10))
tw.append(swap_text(180, 257, ["new value <= top note? write it", "pop 6: not the top note", "pop 3: it is the top note"],
                    [l_only, l_pop6, l_pop3], fs=14, fills=[LW, LW, LW]))
tw.append(swap_text(180, 281, ["notes: 5, 3", "notes stay: 5, 3", "notes: 5"], [l_only53, l_stay, pop3 + 0.3],
                    fs=14, fills=[LIME, LIME, LIME]))
figs["TwoPiles"] = "\n".join(tw)

# ---------- Watch out: ties ----------
C = card("A tie needs its own note.")
v_rule = at(C, "The rule is")
v_not = at(C, "not just less")
v_5, v_3, v_33 = at(C, "Push five", word=1), at(C, "three and another"), at(C, "another three", word=1)
v_no = at(C, "gets no note")
v_pop = at(C, "Pop it")
v_goes = at(C, "goes too")
v_get = at(C, "Get min says")
v_still = at(C, "a three is still")
bad = StrictTwoPileStack()
for v in (5, 3, 3):
    bad.push(v)
assert bad.mins == [5, 3]
bad.pop()
assert bad.getMin() == 5 and bad.values == [5, 3]
good = TwoPileStack()
for v in (5, 3, 3):
    good.push(v)
good.pop()
assert good.getMin() == 3
WB = 216
tie = [g("up", v_rule, panel(8, 6, 344, 30, 8) + txt(20, 26, "if val <= self.mins[-1]:  ✓", 13, LIME, "start", bold=True, code=True)),
       g("up", v_not, panel(8, 42, 344, 30, 8) + txt(20, 62, "if val < self.mins[-1]:   ✗", 13, CORAL, "start", bold=True, code=True)),
       txt(LX + TW / 2, 92, "numbers", 13, MUT), txt(RX + TW / 2, 92, "notes with <", 13, CORAL, bold=True),
       cup(LX, TW, WB, 3), cup(RX, TW, WB, 3)]
popped = max(v_goes - 0.3, v_pop + 0.2)
tie.append(item(LX, 0, TW, 5, base=WB, t_in=v_5))
tie.append(item(LX, 1, TW, 3, base=WB, t_in=v_3))
tie.append(item(LX, 2, TW, 3, base=WB, t_in=v_33, t_out=v_pop + 0.1))


def fly_w(nslot, vslot, v, t, state="note"):
    path = [(None, (LX, sy(vslot, WB))), (t, (RX, sy(nslot, WB)))]
    return walk_path(lambda x, y: cell(x, y, TW, CH, v, state), path)


tie.append(g("fade", v_5 + 0.45, fly_w(0, 0, 5, v_5 + 0.5)))
tie.append(leave(g("fade", v_3 + 0.45, fly_w(1, 1, 3, v_3 + 0.5)), popped))
# the second 3 tries to reach the notes and is turned away
tie.append(span(fly_w(2, 2, 3, v_no - 0.1, "bad"), v_no - 0.15, v_no + 0.7))
tie.append(span(txt(180, sy(2, WB) + 24, "3 < 3? no", 14, CORAL, bold=True, code=True), v_no, v_pop))
tie.append(span(ring(RX, 0, TW, CORAL, WB), v_get))
tie.append(span(ring(LX, 1, TW, CORAL, WB), v_still))
tie.append(span(panel(30, 232, 300, 58, 10), v_get - 0.2))
tie.append(txt(180, 258, "getMin → 5 ✗", 18, CORAL, cls="fade", d=v_get, bold=True, code=True))
tie.append(txt(180, 281, "but a 3 is still in the pile", 14, LW, cls="fade", d=v_still, bold=True))
figs["WatchOut"] = "\n".join(tie)


# ---------- write ----------
def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}
want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))

# the code on the cards must match the tested file line for line
SRC = open(os.path.join(HERE, "solution.py")).read()
cls_src = SRC.split("class MinStack:")[1].split("\n\n\nclass ")[0]
body = ["class MinStack:"] + [l.strip() for l in cls_src.splitlines() if l.strip() and not l.strip().startswith('"""')]
assert body == ["".join(t for t, _ in p) for _, p in CODE], body
for cond in ("if not self.mins or val <= self.mins[-1]:", "if not self.mins or val < self.mins[-1]:"):
    assert cond in SRC

os.makedirs(OUT, exist_ok=True)
for name, fig in figs.items():
    fig = "\n".join(l for l in fig.split("\n") if l.strip())
    assert "{" not in fig and "}" not in fig and 'id="' not in fig, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', fig):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', fig):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(fig.strip() + "\n")
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
