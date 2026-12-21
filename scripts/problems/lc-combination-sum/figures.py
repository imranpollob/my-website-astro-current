"""Generate the lc-combination-sum short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-combination-sum/figures.py src/components/shorts/figures/lc-combination-sum
Walk timings come from public/shorts/lc-combination-sum/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (combination_sum, combination_sum_forward, combination_sum_no_copy,  # noqa: E402
                      combination_sum_orders, forward_trace, loop_trace, orders_trace, work)

OUT = sys.argv[1]
SLUG = "lc-combination-sum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS, TARGET = [3, 4, 5], 10
assert combination_sum(NUMS, TARGET) == combination_sum_forward(NUMS, TARGET) == [[3, 3, 4], [5, 5]]
assert combination_sum_orders(NUMS, TARGET) == [[3, 3, 4], [5, 5]]
ORD_CALLS, ORD_SEQS, ORD_DEAD = orders_trace(NUMS, TARGET)
assert ORD_CALLS == 17 and ORD_SEQS == [(3, 3, 4), (3, 4, 3), (4, 3, 3), (5, 5)] and ((3, 3, 3), 1) in ORD_DEAD
assert work(NUMS, TARGET, True)[0] == 12
BIG = [2, 3, 5, 7, 9]
BIG_T = 30
BIG_ORD_CALLS, BIG_ORD_SEQS, _ = orders_trace(BIG, BIG_T)
assert BIG_ORD_CALLS == 120_712 and len(BIG_ORD_SEQS) == 39_105
BIG_FWD_CALLS, BIG_CHECKS_ALL = work(BIG, BIG_T, False)
_, BIG_CHECKS_STOP = work(BIG, BIG_T, True)
assert (BIG_FWD_CALLS, BIG_CHECKS_ALL, BIG_CHECKS_STOP) == (637, 1291, 1009) and len(combination_sum(BIG, BIG_T)) == 73
assert combination_sum_no_copy(NUMS, TARGET) == [[], []]
assert loop_trace([3, 4, 5, 7, 9], 0, 4) == [("take", 3), ("take", 4), ("stop", 5)]
EV = forward_trace(NUMS, TARGET)


# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def chip(cx, y, v, state="on", w=40, h=36, fs=18, cls="", d=None):
    return cell(cx - w / 2, y, w, h, v, state, fs, cls, d)


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls); a negative t_in means already there. Gone at t_out (negative: not drawn)."""
    if t_out is not None and t_out < 0:
        return ""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def swap_list(x, y, items, fs=15, anchor="middle"):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def arc(x1, x2, y, h, color=LIME, w=2.5, head=6):
    """An arc above a row from x1 to x2 (arrow at x2), peaking h px above y."""
    mx = (x1 + x2) / 2
    cy = y - 2 * h
    a = math.atan2(y - cy, x2 - mx)
    bx, by = x2 - head * math.cos(a), y - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path d="M{x1:.1f} {y:.1f} Q{mx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def panel(x, y, w, h, stroke=None, fill=P, rx=10, cls="", d=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'
    return g(cls, d, r) if cls else r


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "break"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def final_pick_lines():
    """The inner pick function of combination_sum, as it is in solution.py."""
    src = SRC.split("\n")
    i0 = next(i for i, l in enumerate(src) if l.startswith("def combination_sum("))
    start = next(i for i in range(i0, len(src)) if src[i].strip().startswith("def pick("))
    body = [src[start]]
    for l in src[start + 1:]:
        if not l.strip():
            break
        body.append(l)
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip()) - 4) // 4, colour_line(l)) for l in body]


figs = {}

# ---------- Cover ----------
cv = [txt(180, 26, "numbers you can reuse", 13, MUT)]
for k, v in enumerate(NUMS):
    cv.append(chip(120 + 60 * k, 36, v, "on", w=44, h=40, fs=20))
cv.append(panel(110, 94, 140, 40, LIME, rx=12))
cv.append(bold(180, 121, "target 10", 18, LW))
for r, grp in enumerate([(3, 3, 4), (5, 5)]):
    y = 152 + 50 * r
    for k, v in enumerate(grp):
        cv.append(chip(96 + 40 * k, y, v, "hit", w=34, h=34, fs=17))
    cv.append(bold(206, y + 24, "= 10", 17, LW, anchor="start"))
cv.append(caption("Two groups add up to ten", 0.3, y=262, fs=17))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: three, four, five make ten ----------
C = card("Find every group")
tc = [at(C, "three four and five", w) for w in (0, 1, 3)]
t_pill = at(C, "so they add up to ten")
g1 = [at(C, "three three and four work", w) for w in (0, 1, 3)]
t_ok1 = at(C, "and four work", 2)
g2 = [at(C, "do five and five", w) for w in (1, 3)]
t_ok2 = g2[1] + 0.8
q = [txt(16, 22, "numbers", 13, MUT, anchor="start", cls="fade", d=0.1)]
for k, v in enumerate(NUMS):
    q.append(chip(120 + 60 * k, 30, v, "on", w=44, h=38, fs=20, cls="pop", d=tc[k]))
q.append(g("pop", t_pill, panel(100, 84, 160, 38, LIME, rx=12) + bold(180, 109, "target 10", 18, LW)))
for r, (grp, ts, tok) in enumerate([((3, 3, 4), g1, t_ok1), ((5, 5), g2, t_ok2)]):
    y = 138 + 56 * r
    q.append(panel(12, y - 4, 336, 46, None, P, rx=10, cls="fade", d=ts[0] - 0.1))
    run, vals = 0, []
    for k, v in enumerate(grp):
        q.append(chip(48 + 46 * k, y, v, "hit", w=40, h=38, fs=19, cls="pop", d=ts[k]))
        run += v
        vals.append(str(run))
    q.append(swap_text(262, y + 27, vals, ts, fs=19, fill=LW, final_fill=LIME))
    q.append(g("pop", tok, bold(318, y + 28, "✓", 20, LIME)))
q.append(caption("Two groups add up to ten.", t_ok2 + 0.6, y=270))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: order makes no new group, and the empty answer ----------
C = card("Order makes no new group")
ta = [at(C, "three three and four is", w) for w in (0, 1, 3)]
t_eq = at(C, "is the same group")
tb = [at(C, "as four three and three", w) for w in (1, 2, 4)]
t_once = at(C, "list it once")
t_46 = at(C, "like four and six")
t_t5 = at(C, "a target of five")
t_empty = at(C, "empty list")
s = []
for k, v in enumerate([3, 3, 4]):
    s.append(chip(44 + 40 * k, 16, v, "hit", w=34, h=34, fs=17, cls="pop", d=ta[k]))
s.append(g("fade", t_eq, bold(182, 40, "=", 22, LIME)))
for k, v in enumerate([4, 3, 3]):
    s.append(chip(240 + 40 * k, 16, v, "on", w=34, h=34, fs=17, cls="pop", d=tb[k]))
s.append(bold(180, 78, "one group, listed once", 15, LIME, cls="fade", d=t_once))
s.append(line(16, 100, 344, 100, MID, 2))
s.append(txt(16, 124, "numbers", 13, MUT, anchor="start", cls="fade", d=t_46))
s.append(chip(100, 108, 4, "on", w=40, h=34, fs=18, cls="pop", d=t_46))
s.append(chip(150, 108, 6, "on", w=40, h=34, fs=18, cls="pop", d=t_46 + 0.3))
s.append(g("pop", t_t5, panel(206, 108, 138, 34, LIME, rx=10) + bold(275, 131, "target 5", 16, LW)))
for k, (msg, col) in enumerate([("4 is too small", MUT), ("6 is too big", CORAL), ("4 + 4 is already 8", CORAL)]):
    s.append(bold(180, 170 + 24 * k, msg, 15, col, cls="fade", d=t_t5 + 0.4 + 0.7 * k))
s.append(g("pop", t_empty, panel(100, 246, 160, 36, LIME, rx=12) + bold(180, 270, "answer: [ ]", 17, LIME, code=True)))
figs["SameGroup"] = "\n".join(s)

# ---------- The rules ----------
C = card("Every number is at least two")
tr_two = at(C, "each number is at least two")
tr_40 = at(C, "target is at most forty")
tr_fill = at(C, "so a group has")
tr_20 = at(C, "at most twenty numbers")
tr_diff = at(C, "numbers are all different")
tr_150 = at(C, "fewer than one hundred and fifty")
r = [txt(16, 24, "smallest number: 2", 13, MUT, anchor="start", cls="fade", d=tr_two),
     txt(344, 24, "target: 40", 13, MUT, anchor="end", cls="fade", d=tr_40)]
fill_ts = [tr_fill + 0.09 * k for k in range(20)]
fill_ts[-1] = max(fill_ts[-1], tr_20 - 0.2)
for k in range(20):
    r.append(cell(16 + 16.4 * k, 34, 15, 30, 2, "on", 12, "pop", fill_ts[k]) if k else cell(16, 34, 15, 30, 2, "on", 12, "pop", tr_two))
r.append(g("fade", tr_20, line(16, 78, 344, 78, LIME, 3) + bold(180, 100, "at most 20 numbers", 15, LIME)))
for k, (msg, t) in enumerate([("numbers from 2 to 40", tr_two + 0.5), ("all different", tr_diff), ("under 150 groups", tr_150)]):
    y = 118 + 46 * k
    r.append(g("up", t, panel(16, y, 328, 38, None, P, rx=10) + bold(36, y + 25, "✓", 17, LIME, anchor="start") + bold(66, y + 25, msg, 16, LW, anchor="start")))
r.append(caption("Short groups, and a small answer.", tr_150 + 1.2, y=282, fs=15))
figs["Rules"] = "\n".join(r)

# ---------- Think first: what is left ----------
C = card("What is left after")
tw_t = at(C, "the target is ten")
tw_3a = at(C, "pick a three")
tw_7 = at(C, "seven is left")
tw_same = at(C, "same question")
tw_3b = at(C, "pick another three")
tw_4 = at(C, "four is left")
tw_0 = at(C, "when zero is left")
CW0, CY0 = 30, 46
w = []
for k in range(10):
    w.append(f'<rect x="{CW0 + 30 * k}" y="{CY0}" width="30" height="38" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
w.append(g("fade", tw_t, bold(180, 30, "target 10", 15, LW)))
for (a, b, v, t, st) in [(0, 3, 3, tw_3a, "hit"), (3, 6, 3, tw_3b, "hit"), (6, 10, 4, tw_0, "hit")]:
    w.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{CW0 + 30 * a + 1}" y="{CY0 + 1}" width="{30 * (b - a) - 2}" height="36" rx="4" fill="{LIME}"/>')
    w.append(bold(CW0 + 30 * (a + b) / 2, CY0 + 62, f"pick {v}", 14, LIME, cls="fade", d=t + 0.3))
w.append(txt(180, 142, "still to find", 14, MUT, cls="fade", d=tw_t + 0.5))
w.append(swap_text(180, 196, ["10", "7", "4", "0"], [tw_t + 0.5, tw_7, tw_4, tw_0], fs=54, fill=LW, final_fill=LIME))
w.append(caption("Same question, smaller target.", tw_same + 0.4, y=262))
figs["WhatsLeft"] = "\n".join(w)

# ---------- The obvious way: every order ----------
C = card("Try every number")
ROWS = [((3, 3, 3), "stuck", [7, 4, 1], "three three and three", "nothing fits"),
        ((3, 3, 4), "ok", [7, 4, 0], "three three and four reach", "reach zero"),
        ((3, 4, 3), "ok", [7, 3, 0], "so do three four and three", None),
        ((4, 3, 3), "ok", [6, 3, 0], "and four three and three", None),
        ((5, 5), "ok", [5, 0], "five and five work too", None)]
eo = []
for ri, (grp, kind, lefts, phrase, _) in enumerate(ROWS):
    y = 20 + 46 * ri
    ws = [i for i in range(len(grp))]
    if ri == 2:
        ws = [2, 3, 5]
    elif ri == 3:
        ws = [1, 2, 4]
    elif ri == 4:
        ws = [0, 2]
    ts = [at(C, phrase, wi) for wi in ws]
    if ri == 3:
        ts = [at(C, "four three and three", wi) for wi in (0, 1, 3)]
    eo.append(panel(10, y - 3, 340, 42, None, P, rx=10, cls="fade", d=ts[0] - 0.15))
    for k, v in enumerate(grp):
        eo.append(chip(40 + 44 * k, y, v, "bad" if (kind == "stuck" and k == 2) else "on", w=38, h=36, fs=19, cls="pop", d=ts[k]))
    vals = [f"{x} left" for x in lefts]
    if kind == "stuck":
        vals[-1] = "1 left, stuck"
    else:
        vals[-1] = "0 left  ✓"
    eo.append(swap_text(270, y + 24, vals, [t + 0.15 for t in ts], fs=15, fill=LW, final_fill=CORAL if kind == "stuck" else LIME, code=False))
eo.append(caption("Four sequences add up to ten.", at(C, "five and five work too", 3) + 0.3, y=282))
figs["EveryOrder"] = "\n".join(eo)

# ---------- The cost: the same group in every order ----------
C = card("The same group is found")
rp_3 = at(C, "found three times")
rp_each = at(C, "once for each order")
rp_sort = at(C, "sort each answer")
rp_throw = at(C, "throw away the copies")
rp_big = at(C, "over one hundred and twenty thousand calls")
rp_73 = at(C, "seventy three groups")
rp = []
for k, grp in enumerate([(3, 3, 4), (3, 4, 3), (4, 3, 3)]):
    y = 14 + 48 * k
    row = "".join(chip(40 + 40 * j, y, v, "on", w=34, h=34, fs=17) for j, v in enumerate(grp))
    t = rp_3 + 0.35 * k
    row += arrow(142, y + 17, 192, 76, MUT, 2, 6)
    row = g("up", t - 0.5, row)
    rp.append(row if k == 0 else g("gone", rp_throw + 0.4 * (k - 1), row))
rp.append(g("pop", rp_sort, panel(196, 48, 150, 56, LIME, rx=12) + "".join(chip(238 + 34 * j, 54, v, "hit", w=30, h=30, fs=16) for j, v in enumerate((3, 3, 4)))
            + bold(271, 98, "sorted: one group", 13, LIME)))
rp.append(g("pop", rp_3 + 0.8, f'<circle cx="338" cy="48" r="16" fill="{CORAL}"/>' + bold(338, 54, "×3", 15, INK)))
rp.append(panel(12, 168, 336, 108, None, P, rx=12, cls="fade", d=rp_big - 0.5))
rp.append(txt(180, 190, "five numbers, target 30", 13, MUT, cls="fade", d=rp_big - 0.4))
rp.append(bold(180, 228, f"{BIG_ORD_CALLS:,} calls", 30, CORAL, cls="pop", d=rp_big))
rp.append(bold(180, 262, "for just 73 groups", 17, LIME, cls="fade", d=rp_73))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: only pick forward ----------
C = card("Only pick forward")
k_start = at(C, "keep a start position")
k_pick = at(C, "after you pick a number")
k_same = at(C, "that same number")
k_later = at(C, "or a later one")
k_pat = at(C, "this is the backtracking pattern")
CXS = [90, 180, 270]
CHW = 56
kf = [txt(180, 22, "numbers", 13, MUT, cls="fade", d=0.1)]
for k, v in enumerate(NUMS):
    kf.append(chip(CXS[k], 70, v, "on", w=CHW, h=44, fs=22))
kf.append(g("fade", k_pick, chip(CXS[0], 70, 3, "off", w=CHW, h=44, fs=22)))
kf.append(life(line(CXS[0] - 28, 128, CXS[2] + 28, 128, LIME, 5) + bold(180, 152, "next pick: from here on", 14, LIME), k_start, k_pick - 0.1))
kf.append(g("fade", k_pick, line(CXS[1] - 28, 128, CXS[2] + 28, 128, LIME, 5) + bold(225, 152, "next pick: from here on", 14, LIME)))
kf.append(g("pop", k_pick, chip(CXS[1], 70, 4, "hit", w=CHW, h=44, fs=22)))
kf.append(g("fade", k_same, ring(CXS[1] - 28, 70, CHW, 44, LIME)))
kf.append(g("fade", k_later, ring(CXS[2] - 28, 70, CHW, 44, LIME)))
kf.append(g("fade", k_later + 0.9, arc(CXS[1] - 10, CXS[0] + 10, 62, 26, CORAL, 3) + bold(135, 30, "✗", 20, CORAL)))
kf.append(g("pop", k_pat, panel(40, 186, 280, 72, LIME, rx=14) + bold(180, 218, "backtracking", 22, LIME)
           + bold(180, 244, "Coding Patterns, part 18", 14, LW)))
figs["ForwardOnly"] = "\n".join(kf)

# ---------- Why it works: one order per group ----------
C = card("Every group is built")
o_in = at(C, "write any group in the order")
o_small = at(C, "small to large")
o_never = at(C, "never steps back")
o_other = at(C, "any other order")
o_never2 = at(C, "never builds it")
o_once = at(C, "each group appears once")
BX = [50, 126, 202]
orr = []
for ri, (grp, ok) in enumerate([((3, 3, 4), True), ((3, 4, 3), False), ((4, 3, 3), False)]):
    y = 24 + 66 * ri
    t0 = o_in if ri == 0 else o_other + 0.5 * (ri - 1)
    tv = o_never if ri == 0 else o_never2 + 0.5 * (ri - 1)
    for k, v in enumerate(grp):
        orr.append(chip(BX[k], y, v, "on", w=44, h=40, fs=20, cls="pop", d=t0 + 0.25 * k))
    for k in range(2):
        back = grp[k + 1] < grp[k]
        x1, x2 = BX[k] + 24, BX[k + 1] - 24
        if back:
            orr.append(g("fade", tv, arrow(x2, y + 20, x1, y + 20, CORAL, 3, 6) + bold((x1 + x2) / 2, y + 12, "✗", 17, CORAL)))
        else:
            orr.append(g("fade", t0 + 0.25 * k + 0.2, arrow(x1, y + 20, x2, y + 20, LIME, 3, 6)))
    if ok:
        orr.append(g("pop", tv, panel(262, y - 2, 86, 44, None, LIME, rx=10) + bold(305, y + 26, "✓ built", 16, G)))
    else:
        orr.append(g("pop", tv, panel(262, y - 2, 86, 44, CORAL, rx=10, fill=P) + bold(305, y + 18, "steps back,", 13, CORAL) + bold(305, y + 34, "never built", 13, CORAL)))
orr.append(caption("Each group has one way in.", o_once + 0.4, y=270))
figs["OneOrder"] = "\n".join(orr)

# ---------- The walk: the call tree ----------
POS = {(): (190, 26), (3,): (104, 74), (4,): (254, 74), (5,): (334, 74),
       (3, 3): (44, 122), (3, 4): (104, 122), (3, 5): (164, 122), (4, 4): (224, 122), (4, 5): (284, 122), (5, 5): (334, 122),
       (3, 3, 3): (24, 170), (3, 3, 4): (64, 170)}
STYLE = {"on": (LW, G), "found": (LIME, G), "dead": (CORAL, INK)}


def tnode(x, y, label, state="on", r=13, fs=14):
    fill, ink = STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


def pick_dot(x, y, v):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{P}" stroke="{MUT}" stroke-width="1.2"/>'
            f'<text x="{x:.1f}" y="{y + 4.2:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{LW}">{v}</text>')


def tree_scene(evs, bar_y=236):
    """evs: (kind, path, rest, t); t < 0 means it already happened before this card starts."""
    place_t, rest_of, outcome, lit_out = {}, {(): TARGET}, {}, {}
    for kind, path, rest, t in evs:
        if kind == "place":
            place_t[path] = t
            rest_of[path] = rest
        elif kind in ("found", "dead"):
            outcome[path] = (kind, t)
        elif kind == "undo":
            lit_out[path] = t
    out = []
    shown = set(place_t)
    for path, t in place_t.items():
        (px, py), (x, y) = POS[path[:-1]], POS[path]
        out.append(life(line(px, py, x, y, MUT, 2), t))
        if t >= 0:
            lit = line(px, py, x, y, LIME, 4, "draw", t)
            out.append(g("out", lit_out[path], lit) if path in lit_out else lit)
    out.append(f'<rect x="{POS[()][0] - 24}" y="{POS[()][1] - 13}" width="48" height="26" rx="13" fill="{LW}"/>'
               f'<text x="{POS[()][0]}" y="{POS[()][1] + 5}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{G}">{TARGET}</text>')
    for path, t in place_t.items():
        (px, py), (x, y) = POS[path[:-1]], POS[path]
        o = outcome.get(path)
        if t < 0:
            out.append(tnode(x, y, rest_of[path], o[0] if o else "on"))
            if o and o[0] == "found":
                out.append(bold(x, y + 29, "✓", 15, LIME))
        else:
            out.append(g("pop", t, tnode(x, y, rest_of[path], "on")))
            if o:
                out.append(g("fade", o[1], tnode(x, y, rest_of[path], o[0])))
                if o[0] == "found":
                    out.append(g("pop", o[1], bold(x, y + 29, "✓", 15, LIME)))
        # the number picked, on the edge
        mx, my = px + (x - px) * 0.5, py + (y - py) * 0.5
        out.append(life(pick_dot(mx, my, path[-1]), t))
    return out, shown


def thin(ms, gap=0.7):
    """Drop the less important of two messages that come closer than gap."""
    ms = [m[:] for m in ms]
    while True:
        close = [k for k in range(len(ms) - 1) if ms[k + 1][0] - ms[k][0] < gap]
        if not close:
            return [tuple(m[:3]) for m in ms]
        k = close[0]
        drop = k if ms[k][3] < ms[k + 1][3] else k + 1
        del ms[drop]


def walk_card(card_evs, times, static_evs=(), cap=None, cap_t=None):
    evs = [(k, p, r, -1) for k, p, r in static_evs] + [(k, p, r, t) for (k, p, r), t in zip(card_evs, times)]
    body, _ = tree_scene(evs)
    msgs = []
    for (kind, path, rest), t in zip(card_evs, times):
        expr = " + ".join(map(str, path))
        if kind == "place":
            msgs.append([t, f"pick {path[-1]}: {rest} left", LW, 1])
        elif kind == "found":
            msgs.append([t, f"0 left: a group, {expr}", LIME, 3])
        elif kind == "dead":
            msgs.append([t, f"{rest} left, nothing fits", CORAL, 2])
        else:
            msgs.append([t, "undo, try the next number", MUT, 0])
    body.append(txt(10, 18, "circle: still to find", 12, MUT, anchor="start"))
    body.append(txt(10, 34, "dot: number picked", 12, MUT, anchor="start"))
    body.append(panel(8, 206, 344, 44, None, P, rx=10))
    body.append(swap_list(180, 234, thin(msgs), fs=15))
    if cap:
        body.append(caption(cap, cap_t, y=278))
    return "\n".join(body)


def event_times(c, mapping, evs):
    """mapping: (kind, path) -> (phrase, word); events without a phrase follow the one before."""
    ts = []
    for kind, path, rest in evs:
        key = (kind, path)
        ts.append(at(c, mapping[key][0], mapping[key][1]) if key in mapping else None)
    for k in range(len(ts)):
        if ts[k] is None:
            prev = max(t for t in ts[:k] if t is not None)
            ts[k] = prev + 0.3
    return increasing(ts, 0.2)


EV_THREE = [e for e in EV if e[1] and e[1][0] == 3]
assert EV_THREE[-1] == ("undo", (3,), 7) and EV_THREE[-2] == ("undo", (3, 5), 2)
EV_REST = [e for e in EV if e[1] and e[1][0] in (4, 5)]
C = card("Start with three")
MAP_A = {("place", (3,)): ("seven is left", 0), ("place", (3, 3)): ("four is left", 0), ("place", (3, 3, 3)): ("one is left", 0),
         ("dead", (3, 3, 3)): ("nothing fits", 0), ("undo", (3, 3, 3)): ("so undo", 1),
         ("place", (3, 3, 4)): ("zero is left", 0), ("found", (3, 3, 4)): ("first group", 0),
         ("undo", (3, 3)): ("back at three", 0),
         ("place", (3, 4)): ("four leaves three", 0), ("dead", (3, 4)): ("four leaves three", 2),
         ("place", (3, 5)): ("five leaves two", 0), ("dead", (3, 5)): ("neither can go on", 0)}
TA = event_times(C, MAP_A, EV_THREE)
figs["WalkThree"] = walk_card(EV_THREE, TA, cap="First group: 3 + 3 + 4", cap_t=at(C, "first group", 0) + 0.6)

C = card("Then four")
MAP_B = {("place", (4,)): ("six is left", 0), ("place", (4, 4)): ("four and four leave two", 0), ("dead", (4, 4)): ("four and four leave two", 4),
         ("place", (4, 5)): ("four and five leave one", 0), ("dead", (4, 5)): ("four and five leave one", 4),
         ("place", (5,)): ("five is left so", 0), ("place", (5, 5)): ("pick five and zero", 1),
         ("found", (5, 5)): ("second group", 0)}
TB = event_times(C, MAP_B, EV_REST)
figs["WalkFourFive"] = walk_card(EV_REST, TB, static_evs=EV_THREE, cap="2 groups, 12 calls (not 17)", cap_t=at(C, "twelve calls", 0))

# ---------- A faster loop: stop early ----------
C = card("Sort first")
e_sort = at(C, "sort the numbers once")
e_four = at(C, "say four is left")
e_3 = at(C, "three fits")
e_4 = at(C, "four fits")
e_5 = at(C, "five is too big")
e_stop = at(C, "so stop the loop")
e_skip = at(C, "skip seven and nine")
EX = [48, 114, 180, 246, 312]
es = [txt(16, 22, "sorted", 13, MUT, anchor="start", cls="fade", d=e_sort)]
es.append(g("pop", e_four, panel(236, 8, 108, 30, LIME, rx=10) + bold(290, 29, "4 left", 16, LW)))
for k, v in enumerate([3, 4, 5, 7, 9]):
    es.append(chip(EX[k], 52, v, "on", w=50, h=46, fs=22, cls="pop", d=e_sort + 0.15 * k))
for k, (t, mark, col) in enumerate([(e_3, "✓", LIME), (e_4, "✓", LIME), (e_5, "✗", CORAL)]):
    es.append(g("fade", t, ring(EX[k] - 25, 52, 50, 46, col) + bold(EX[k], 124, mark, 20, col)))
es.append(g("fade", e_5, bold(EX[2], 144, "too big", 13, CORAL)))
for k in (3, 4):
    es.append(g("gone", e_skip, chip(EX[k], 52, [3, 4, 5, 7, 9][k], "off", w=50, h=46, fs=22)))
    es.append(g("fade", e_skip, bold(EX[k], 124, "skipped", 13, MUT)))
es.append(g("fade", e_stop, line(213, 44, 213, 106, CORAL, 4) + bold(213, 162, "stop", 15, CORAL)))
es.append(txt(16, 196, "looks at this spot", 13, MUT, anchor="start", cls="fade", d=e_stop))
es.append(txt(16, 220, "no stop: 5", 14, MUT, anchor="start", cls="fade", d=e_skip))
es.append(f'<rect class="grow" style="--d:{e_skip + 0.1:.2f}s" x="150" y="206" width="190" height="18" rx="4" fill="{CORAL}"/>')
es.append(txt(16, 252, "stop early: 3", 14, LW, anchor="start", cls="fade", d=e_skip + 0.5))
es.append(f'<rect class="grow" style="--d:{e_skip + 0.6:.2f}s" x="150" y="238" width="114" height="18" rx="4" fill="{LIME}"/>')
es.append(caption("The numbers must be sorted first.", e_skip + 1.4, y=282, color=MUT, fs=14))
figs["EarlyStop"] = "\n".join(es)

# ---------- The code ----------
C = card("Choose, explore")
PICK = final_pick_lines()
assert len(PICK) == 10, len(PICK)
c_rest = at(C, "rest is what")
c_zero = at(C, "at zero")
c_big = at(C, "a number bigger")
c_add = at(C, "otherwise add it")
cd = [code_window(PICK, y0=8, lh=22, d0=0.2)]
LH, Y0 = 22, 8


def hl(i0, i1, t, t_out=None):
    y = Y0 + 44 + i0 * LH - 15
    body = f'<rect x="14" y="{y}" width="332" height="{(i1 - i0 + 1) * LH - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(body, t, t_out)


cd.append(hl(1, 3, c_zero, c_big - 0.1))
cd.append(hl(5, 6, c_big, c_add - 0.1))
cd.append(hl(7, 9, c_add))
cd.append(caption("sort first, then pick(0, target)", c_rest, y=284, color=MUT, fs=14))
figs["Code"] = "\n".join(cd)

# ---------- Watch out: save a copy ----------
C = card("Save a copy")
w_save = at(C, "if you save the list itself")
w_empty = at(C, "it is emptied")
w_every = at(C, "every saved answer")
w_copy = at(C, "save a copy instead")
cp = [panel(8, 8, 344, 124, None, P, rx=12)]
cp.append(g("fade", w_save - 0.3, f'<text class="code" x="22" y="36" font-size="14" font-weight="600" fill="{CORAL}">answers.append(path)</text>'))
for k in range(2):
    x = 24 + 160 * k
    cp.append(g("pop", w_save + 0.3 * k, f'<rect x="{x}" y="52" width="140" height="36" rx="8" fill="{LW}"/>'))
    cp.append(swap_text(x + 70, 76, ["same path", ""], [w_save + 0.3 * k + 0.1, w_empty + 0.15 * k], fs=15, fill=G))
    cp.append(g("fade", w_empty + 0.15 * k, f'<rect x="{x}" y="52" width="140" height="36" rx="8" fill="{CORAL}"/>' + bold(x + 70, 76, "[ ]", 15, INK, code=True)))
cp.append(g("fade", w_every, bold(180, 114, "every saved answer ends up empty", 14, CORAL)))
cp.append(g("up", w_copy, panel(8, 146, 344, 130, LIME, rx=12)))
cp.append(g("fade", w_copy + 0.2, f'<text class="code" x="22" y="176" font-size="14" font-weight="600" fill="{LIME}">answers.append(path[:])</text>'))
for k, grp in enumerate(["[3, 3, 4]", "[5, 5]"]):
    x = 24 + 160 * k
    cp.append(g("pop", w_copy + 0.5 + 0.3 * k, f'<rect x="{x}" y="194" width="140" height="36" rx="8" fill="{LIME}"/>' + bold(x + 70, 218, grp, 15, G, code=True)))
cp.append(g("fade", w_copy + 1.3, bold(180, 256, "a copy keeps its numbers", 14, LIME)))
figs["Copy"] = "\n".join(cp)

# ---------- The cost ----------
C = card("From a hundred thousand")
k_big = at(C, "building every order")
k_fwd = at(C, "going forward only")
k_chk = at(C, "the early stop")
k_to = at(C, "to one thousand and nine")


def bw(v, top):
    return max(3, round(328 * v / top))


cs = [txt(180, 22, "five numbers, target 30", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 48, "calls", 13, MUT, anchor="start", cls="fade", d=k_big),
      txt(16, 70, "every order", 13, LW, anchor="start", cls="fade", d=k_big),
      f'<rect class="grow" style="--d:{k_big + 0.1:.2f}s" x="16" y="76" width="328" height="22" rx="5" fill="{CORAL}"/>',
      txt(340, 114, f"{BIG_ORD_CALLS:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=k_big + 0.9),
      txt(16, 136, "forward only", 13, LW, anchor="start", cls="fade", d=k_fwd),
      f'<rect class="grow" style="--d:{k_fwd + 0.1:.2f}s" x="16" y="142" width="{bw(BIG_FWD_CALLS, BIG_ORD_CALLS)}" height="22" rx="1.5" fill="{LIME}"/>',
      txt(26, 182, f"{BIG_FWD_CALLS} calls", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=k_fwd + 0.4),
      txt(16, 206, "loop checks, forward only", 13, MUT, anchor="start", cls="fade", d=k_chk),
      f'<rect class="grow" style="--d:{k_chk + 0.1:.2f}s" x="16" y="212" width="{bw(BIG_CHECKS_ALL, BIG_CHECKS_ALL)}" height="18" rx="4" fill="{MID}"/>',
      txt(24, 226, f"{BIG_CHECKS_ALL:,} checks, all numbers", 13, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=k_chk + 0.4),
      f'<rect class="grow" style="--d:{k_to + 0.1:.2f}s" x="16" y="238" width="{bw(BIG_CHECKS_STOP, BIG_CHECKS_ALL)}" height="18" rx="4" fill="{LIME}"/>',
      txt(24, 252, f"{BIG_CHECKS_STOP:,} with the early stop", 13, G, anchor="start", extra=' font-weight="600"', cls="fade", d=k_to + 0.4),
      caption("Tiny bars are drawn at least 3 px wide.", k_to + 1.4, y=282, color=MUT, fs=13)]
figs["Cost"] = "\n".join(cs)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
for s_ in ("candidates = sorted(candidates)", "pick(0, target)", "answers.append(path)", "answers.append(path[:])"):
    assert s_ in SRC, s_
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
