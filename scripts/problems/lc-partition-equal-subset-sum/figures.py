"""Generate the lc-partition-equal-subset-sum short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-partition-equal-subset-sum/figures.py \
         src/components/shorts/figures/lc-partition-equal-subset-sum [draft.yaml]
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (can_partition, can_partition_bits, can_partition_greedy, can_partition_plain,  # noqa: E402
                      memo_trace, plain_calls_all_twos, row_checks, row_trace, search_trace)

OUT = sys.argv[1]
SLUG = "lc-partition-equal-subset-sum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [3, 5, 3, 4, 5]
NONE = [3, 3, 3, 3, 4]
HALF = 10
assert sum(NUMS) == 2 * HALF
assert can_partition(NUMS) and can_partition_plain(NUMS) and can_partition_bits(NUMS)
assert not can_partition_greedy(NUMS)
assert not can_partition(NONE) and sum(NONE) == 16
CALLS_NONE = len(search_trace(NONE))
MEMO = memo_trace(NONE)
assert CALLS_NONE == 51 and len(MEMO) == 25
TWOS = plain_calls_all_twos(31)
assert TWOS == 2_748_564_037
STEPS = row_trace(NUMS)
assert [(x, n) for x, n, _ in STEPS] == [(3, [3]), (5, [5, 8]), (3, [6]), (4, [4, 7, 9, 10])]


# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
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



# ---------- helpers (from the lc-coin-change and two-pointers templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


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


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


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


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if"}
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


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]



# ---------- shared pieces ----------
def chip(x, y, v, state="on", w=46, h=38, fs=18, cls="", d=None):
    return cell(x, y, w, h, v, state, fs, cls, d)


def chips(x0, y, vals, state="on", w=46, gap=10, h=38, fs=18, states=None):
    states = states or [state] * len(vals)
    return "".join(chip(x0 + i * (w + gap), y, v, s, w, h, fs) for i, (v, s) in enumerate(zip(vals, states)))


def moving(x, y, v, sx, sy, d, state="on", w=46, h=38, fs=18, pop=0.2):
    """A chip that sits at (sx, sy) until time d, then travels to (x, y)."""
    body = f'<g class="move" style="--d:{d:.2f}s;--dx:{sx - x:g}px;--dy:{sy - y:g}px">{chip(x, y, v, state, w, h, fs)}</g>'
    return g("pop", pop, body)


def box(x, y, w, h, stroke=None, fill=P, rx=12, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


figs = {}

# ---------- Cover ----------
cv = [txt(180, 30, "every number goes into one group", 13, MUT),
      chips(45, 46, NUMS),
      arrow(116, 96, 92, 128, MUT, 2, 6), arrow(244, 96, 268, 128, MUT, 2, 6),
      box(12, 136, 140, 88, LIME), box(184, 136, 164, 88, LIME),
      chips(34, 148, [5, 5], "hit", w=42, gap=12),
      chips(196, 148, [3, 3, 4], "hit", w=42, gap=7),
      bold(82, 212, "= 10", 16, LW, code=True), bold(266, 212, "= 10", 16, LW, code=True),
      bold(168, 186, "=", 22, LIME, code=True),
      caption("Two equal groups: True", 0.3, y=264, fs=18)]
figs["Cover"] = "\n".join(cv)

# ---------- The problem: split ----------
C = card("Split the numbers into two")
tq_one, tq_two = at(C, "one of two groups"), at(C, "two fives")
tq_ten, tq_other, tq_too, tq_true = at(C, "makes ten"), at(C, "other three"), at(C, "make ten too"), at(C, "answer is true")
q = [txt(180, 26, "split these into two equal groups", 13, MUT, cls="fade", d=0.1)]
q.append(g("fade", tq_one, box(12, 140, 140, 70, MUT) + box(184, 140, 164, 70, MUT)
          + txt(82, 232, "group one", 13, MUT) + txt(266, 232, "group two", 13, MUT)))
start = [45 + i * 56 for i in range(5)]
dest = {1: (34, tq_two), 4: (88, tq_two + 0.15), 0: (196, tq_other), 2: (245, tq_other + 0.15), 3: (294, tq_other + 0.3)}
for i, v in enumerate(NUMS):
    x, t = dest[i]
    q.append(moving(x, 156, v, start[i], 50, t, w=42, pop=0.3 + 0.1 * i))
q.append(bold(82, 128, "5 + 5 = 10", 15, LIME, cls="fade", d=tq_ten, code=True))
q.append(bold(266, 128, "3 + 3 + 4 = 10", 15, LIME, cls="fade", d=tq_too, code=True))
q.append(g("pop", tq_true, box(130, 250, 100, 36, fill=LIME, rx=10) + bold(180, 274, "True", 18, G, code=True)))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: no split ----------
C = card("Sometimes no split")
ns_sum, ns_need = at(C, "sixteen"), at(C, "needs eight")
ns_t = [at(C, "make six"), at(C, "make seven"), at(C, "make nine")]
ns_none, ns_false = at(C, "nothing makes eight"), at(C, "answer is false")
ns = [chips(45, 16, NONE),
      bold(180, 82, "total 16", 15, LW, cls="fade", d=ns_sum, code=False),
      bold(180, 104, "each group needs 8", 15, LIME, cls="fade", d=ns_need, code=False)]
tries = [([0, 1], "= 6"), ([0, 4], "= 7"), ([0, 1, 2], "= 9")]
for k, ((used, lab), t) in enumerate(zip(tries, ns_t)):
    y = 122 + k * 38
    states = ["hit" if i in used else "off" for i in range(5)]
    assert sum(NONE[i] for i in used) == int(lab.split()[1])
    ns.append(g("up", t - 0.5, chips(52, y, NONE, w=30, gap=6, h=28, fs=14, states=states)
                + bold(252, y + 20, lab, 16, LW, anchor="start", code=True)
                + bold(300, y + 20, "✗", 16, CORAL, anchor="start", code=False)))
ns.append(g("pop", ns_none, box(20, 246, 210, 38, CORAL) + bold(125, 270, "no pick makes 8", 15, CORAL)))
ns.append(g("pop", ns_false, box(240, 246, 100, 38, fill=CORAL) + bold(290, 271, "False", 18, INK, code=True)))
figs["NoSplit"] = "\n".join(ns)

# ---------- The rules ----------
C = card("Many numbers, but")
rt = [at(C, "one to a hundred") - 0.8, at(C, "twenty thousand") - 0.8, at(C, "two hundred numbers can")]
rules = [("1 to 200 numbers, each 1 to 100", "whole numbers, never zero or negative"),
         ("total at most 20,000", "so a group needs at most 10,000"),
         ("200 numbers: 2^200 ways to pick", "that number has 61 digits")]
assert len(str(2 ** 200)) == 61
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rt)):
    y = 24 + k * 88
    col = CORAL if k == 2 else LIME
    rl.append(g("up", max(0.2, t), box(8, y, 344, 72, rx=10)
                + bold(24, y + 31, a, 15, LW, anchor="start", code=False)
                + bold(24, y + 56, "→ " + b, 14, col, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first ----------
C = card("What must each group")
eg_same, eg_hold, eg_total = at(C, "same sum"), at(C, "every number"), at(C, "the total first")
eg = [g("fade", eg_same, box(30, 34, 126, 70, LW) + box(204, 34, 126, 70, LW)
        + bold(93, 80, "?", 30, LW, code=True) + bold(267, 80, "?", 30, LW, code=True)
        + bold(180, 80, "=", 26, LIME, code=True)
        + txt(93, 124, "group one", 13, MUT) + txt(267, 124, "group two", 13, MUT))]
eg.append(g("fade", eg_hold, arrow(93, 134, 130, 162, MUT, 2, 6) + arrow(267, 134, 230, 162, MUT, 2, 6)))
eg.append(g("up", eg_hold, chips(45, 168, NUMS)))
eg.append(g("pop", eg_total, box(60, 224, 240, 42, LIME) + bold(180, 251, "3+5+3+4+5 = 20", 17, LW, code=True)))
eg.append(caption("Start from the total.", eg_total + 0.8, y=288))
figs["EachGroup"] = "\n".join(eg)

# ---------- The obvious way: biggest first ----------
C = card("Biggest first into")
bf_sh = at(C, "biggest to smallest")
bf = [at(C, "five and five", 0), at(C, "five and five", 2), at(C, "four joins"), at(C, "three joins"), at(C, "the last three")]
bf_vs, bf_no, bf_yes = at(C, "nine against eleven"), at(C, "says no"), at(C, "answer is yes")
order = sorted(NUMS, reverse=True)
assert order == [5, 5, 4, 3, 3]
groups, place = [0, 0], []
for v in order:
    k = groups.index(min(groups))
    place.append((k, sum(1 for p in place if p[0] == k)))
    groups[k] += v
assert groups == [9, 11]
b = [txt(180, 22, "biggest first", 13, MUT, cls="fade", d=0.1),
     box(22, 92, 112, 148, MUT), box(226, 92, 112, 148, MUT),
     txt(78, 258, "group one", 13, MUT), txt(282, 258, "group two", 13, MUT)]
for i, v in enumerate(order):
    k, slot = place[i]
    x = (78 if k == 0 else 282) - 23
    y = 196 - slot * 42
    b.append(moving(x, y, v, 45 + i * 56, 36, bf[i], w=46, h=36, pop=bf_sh + 0.08 * i))
b.append(swap_text(78, 282, ["0", "5", "9"], [0.3, bf[0] + 0.4, bf[2] + 0.4], fs=18, final_fill=CORAL))
b.append(swap_text(282, 282, ["0", "5", "8", "11"], [0.3, bf[1] + 0.4, bf[3] + 0.4, bf[4] + 0.4], fs=18, final_fill=CORAL))
b.append(bold(180, 172, "9 ≠ 11", 16, CORAL, cls="fade", d=bf_vs, code=True))
b.append(g("pop", bf_no, bold(180, 200, "✗", 30, CORAL, code=False)))
b.append(g("pop", bf_yes, box(14, 52, 332, 34, LIME) + bold(180, 74, "but 5+5 = 3+3+4: True", 15, LIME, code=True)))
figs["BiggestFirst"] = "\n".join(b)

# ---------- The obvious way: try every pick ----------
C = card("Hunt for one group")
tr_t3, tr_t5, tr_two = at(C, "take three take", 0), at(C, "take five and"), at(C, "two is left")
tr_big, tr_back, tr_out = at(C, "three four and five"), at(C, "so back up"), at(C, "five out")
tr_n3, tr_n4, tr_ten = at(C, "next three"), at(C, "then four"), at(C, "makes ten", 0, 1)
calls = [(i, n) for i, n, _ in search_trace(NUMS)]
assert calls == [(0, 10), (1, 7), (2, 2), (3, -1), (3, 2), (4, -2), (4, 2), (5, -3), (5, 2), (2, 7), (3, 4), (4, 0)]
XS = [45 + i * 56 for i in range(5)]
te = [chips(45, 14, NUMS)]


def over(i, state, t_in, t_out=None):
    return flash(chip(XS[i], 14, NUMS[i], state), t_in, t_out)


te.append(over(0, "hit", tr_t3))
te.append(over(1, "hit", tr_t5, tr_out))
te.append(over(1, "off", tr_out))
for k, i in enumerate((2, 3, 4)):
    te.append(over(i, "bad", tr_big + 0.35 * k, tr_back - 0.1))
te.append(over(2, "hit", tr_n3))
te.append(over(3, "hit", tr_n4))
te.append(over(4, "off", tr_ten))
log = [("take 3", "7 left", tr_t3, LW), ("take 5", "2 left", tr_t5, LW),
       ("3, 4, 5 are too big", "✗", tr_big + 0.7, CORAL), ("back up, leave 5", "7 left", tr_out, MUT),
       ("take 3", "4 left", tr_n3, LW), ("take 4", "0 left ✓", tr_n4, LIME)]
for k, (a, bb, t, col) in enumerate(log):
    y = 66 + k * 33
    te.append(g("up", t, box(20, y, 320, 28, rx=7) + bold(34, y + 19, a, 14, col, anchor="start")
                + bold(326, y + 19, bb, 14, col, anchor="end")))
te.append(caption("3 + 3 + 4 = 10", tr_ten, y=285, fs=17))
figs["TryEvery"] = "\n".join(te)

# ---------- the tree of choices (cost card and memo walk) ----------
# key: (x, y, need)
TREE = {"r": (180, 40, 8), "t": (96, 108, 5), "l": (264, 108, 8),
        "tt": (50, 176, 2), "tl": (138, 176, 5), "lt": (222, 176, 5), "ll": (310, 176, 8)}
EDGES = [("r", "t"), ("r", "l"), ("t", "tt"), ("t", "tl"), ("l", "lt"), ("l", "ll")]
NW, NH = 70, 30
for k, (x, y, need) in TREE.items():
    used = 3 * k.count("t") if k != "r" else 0
    assert need == 8 - used, k


def node(k, stroke=LW, fill=P, ink=LW):
    x, y, need = TREE[k]
    return box(x - NW / 2, y - NH / 2, NW, NH, stroke, fill, 8) + bold(x, y + 5, f"{need} left", 14, ink, code=True)


def edge(a, b, col=MUT, w=1.8):
    (x1, y1, _), (x2, y2, _) = TREE[a], TREE[b]
    return f'<line x1="{x1:g}" y1="{y1 + NH / 2:g}" x2="{x2:g}" y2="{y2 - NH / 2:g}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def edge_label(a, b):
    (x1, y1, _), (x2, y2, _) = TREE[a], TREE[b]
    taken = b.endswith("t")
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return txt(mx - 15 if x2 < x1 else mx + 15, my, "take 3" if taken else "leave", 12, MUT, anchor="end" if x2 < x1 else "start")


def stubs(k):
    x, y, _ = TREE[k]
    return "".join(f'<line x1="{x}" y1="{y + NH / 2}" x2="{x + dx}" y2="{y + NH / 2 + 14}" stroke="{MUT}" stroke-width="1.4" stroke-dasharray="3 3"/>' for dx in (-14, 14))


def base_tree(d0=0.2):
    out = [g("fade", d0, edge(a, b) + edge_label(a, b)) for a, b in EDGES]
    out += [g("fade", d0, node(k, MID)) for k in TREE]
    out += [g("fade", d0, stubs(k)) for k in ("tt", "tl", "lt", "ll")]
    return out


C = card("The same question gets")
ag_first, ag_second = at(C, "the first three"), at(C, "or take the second")
ag_five, ag_same, ag_twice, ag_31 = at(C, "five is left"), at(C, "same three numbers"), at(C, "solves it twice"), at(C, "thirty one twos")
assert [p for i, n, p in search_trace(NONE) if (i, n) == (2, 5)] == [(3,), (3,)]
ag = [txt(12, 20, "3 3 3 3 4", 14, LW, anchor="start", extra=' font-weight="600" class="code"'),
      txt(348, 20, "8 needed", 13, MUT, anchor="end")]
ag += base_tree()
ag.append(g("fade", ag_first, edge("r", "t", LIME, 3) + edge("t", "tl", LIME, 3) + node("tl", LIME)))
ag.append(g("fade", ag_second, edge("r", "l", LIME, 3) + edge("l", "lt", LIME, 3) + node("lt", LIME)))
ag.append(g("pop", ag_five, node("tl", CORAL, CORAL, INK) + node("lt", CORAL, CORAL, INK)))
for k in ("tl", "lt"):
    ag.append(bold(TREE[k][0], 222, "with 3 3 4", 13, CORAL, cls="fade", d=ag_same))
ag.append(bold(180, 240, "the same question, twice", 14, LW, cls="fade", d=ag_twice))
ag.append(g("up", ag_31, box(8, 252, 344, 38, CORAL, rx=10) + bold(180, 276, f"31 twos: {TWOS:,} calls", 15, CORAL, code=True)))
figs["AskedAgain"] = "\n".join(ag)

# ---------- The key idea ----------
C = card("Only what is left matters")
ki_two, ki_how, ki_once = at(C, "two things"), at(C, "how you got there"), at(C, "answer it once")
ki_knap, ki_half, ki_num, ki_short = at(C, "this is the knapsack"), at(C, "half the total"), at(C, "half the total") + 1.2, at(C, "that short showed")
ki = [g("fade", ki_how, bold(82, 26, "take the 1st 3", 13, MUT) + bold(278, 26, "take the 2nd 3", 13, MUT)
        + arrow(82, 34, 140, 56, MUT, 2, 6) + arrow(278, 34, 220, 56, MUT, 2, 6)),
      g("pop", ki_two, box(56, 60, 248, 46, LW) + bold(180, 89, "(3rd number, 5 left)", 16, LW, code=True)),
      g("fade", ki_once, arrow(180, 110, 180, 134, LIME, 2.5, 7)),
      g("pop", ki_once, box(96, 138, 168, 36, fill=LIME, rx=10) + bold(180, 162, "saved: no ✗", 15, G)),
      g("up", ki_knap, box(8, 188, 344, 98, LIME) + bold(24, 212, "knapsack, Coding Patterns Part 20", 14, LIME, anchor="start")),
      bold(24, 238, "the bag: half the total, here 8", 14, LW, anchor="start", cls="fade", d=ki_half),
      bold(24, 260, "each number: take it or leave it", 14, LW, anchor="start", cls="fade", d=ki_num),
      txt(24, 279, "it split 2, 3, 5: now we build up to that", 13, MUT, anchor="start", cls="fade", d=ki_short)]
figs["SaveIt"] = "\n".join(ki)

# ---------- The walk: saved answers ----------
C = card("The second time")
mw_start, mw_t3, mw_again = at(C, "start with eight"), at(C, "take three"), at(C, "take again")
mw_f1, mw_leave, mw_f2 = at(C, "that fails"), at(C, "leave it instead"), at(C, "that fails too")
mw_top, mw_sec, mw_saved, mw_25 = at(C, "back at the top"), at(C, "taking the second"), at(C, "it is saved"), at(C, "twenty five calls")
order = [(i, n) for i, n, _ in MEMO]
assert order[:3] == [(0, 8), (1, 5), (2, 2)] and order.index((2, 5)) < order.index((1, 8))
assert MEMO[order.index((1, 8)) + 1] == (2, 5, True)
mw = base_tree()
mw.append(g("pop", mw_start, node("r", LW, LW, G)))
for a, bb, t in (("r", "t", mw_t3), ("t", "tt", mw_again), ("t", "tl", mw_leave), ("r", "l", mw_top), ("l", "lt", mw_sec)):
    mw.append(g("fade", t, edge(a, bb, LW, 3) + node(bb, LW)))


def failed(k, t, label="no ✗"):
    x, y, _ = TREE[k]
    return g("pop", t, node(k, CORAL) + "") + bold(x, y - 20 if k in ("t",) else y + 46, label, 13, CORAL, cls="fade", d=t)


mw.append(failed("tt", mw_f1))
mw.append(failed("tl", mw_f2))
mw.append(g("pop", mw_f2 + 0.4, node("t", CORAL)))
mw.append(g("pop", mw_saved, node("lt", LIME, LIME, G)))
mw.append(bold(222, 222, "saved: no", 13, LIME, cls="fade", d=mw_saved))
mw.append(g("fade", mw_saved - 0.1, f'<path d="M158 188 Q180 206 202 188" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'))
mw.append(readout_box(0.4, y=236, h=52))
mw.append(swap_text(180, 258, ["", "3rd number, 2 left → no", "3rd number, 5 left → no", "3rd number, 5 left? already saved"],
                    [0.3, mw_f1, mw_f2, mw_saved], fs=13, code=False))
mw.append(swap_text(180, 280, ["", f"{len(MEMO)} calls instead of {CALLS_NONE}"], [0.3, mw_25], fs=14, fill=LIME, code=False))
figs["MemoWalk"] = "\n".join(mw)

# ---------- the row of sums ----------
CW, CG = 28, 3


def row_x(s, n=11):
    return (360 - (n * (CW + CG) - CG)) / 2 + s * (CW + CG)


def mid(s, n=11):
    return row_x(s, n) + CW / 2


def yes(s, y, state="on", cls="", d=None, n=11, v="✓"):
    return cell(row_x(s, n), y, CW, 34, v, state, 16, cls, d)


def blank(s, y, n=11):
    return cell(row_x(s, n), y, CW, 34, "", "panel", 16)


def labels(y, n=11, d=0.2):
    return g("fade", d, "".join(txt(mid(s, n), y, str(s), 13, MUT, extra=' font-weight="600"') for s in range(n)))


def jump(a, b, y, h, color=LIME, n=11):
    return arc(mid(a, n) + 2, mid(b, n) - 2, y, h, color, 2.2)


# ---------- Bottom up: one yes or no per sum ----------
C = card("Keep one yes or no")
or_two, or_mem, or_sums = at(C, "two million"), at(C, "far less memory"), at(C, "which sums")
or_zero, or_add = at(C, "only zero"), at(C, "add a number")
assert 200 * 10_000 == 2_000_000 and 10_000 + 1 == 10_001
assert STEPS[1] == (5, [5, 8], [0, 3, 5, 8])
or_every = at(C, "every yes")
RY = 148
o = [g("fade", or_two, box(40, 10, 280, 38, CORAL, rx=10) + bold(180, 34, "saved answers: up to 2,000,000", 14, CORAL)),
     bold(180, 72, "one row of sums: 10,001 cells", 15, LIME, cls="fade", d=or_mem),
     g("fade", or_sums, "".join(blank(s, RY) for s in range(11))),
     labels(RY + 52, d=or_sums),
     txt(180, RY + 70, "sum", 13, MUT, cls="fade", d=or_sums),
     yes(0, RY, "on", "pop", or_zero)]
o.append(g("fade", or_add, txt(180, 100, "say 0 and 3 are on, and 5 arrives", 13, MUT)))
o.append(yes(3, RY, "on", "pop", or_add + 0.3))
o.append(g("fade", or_every, jump(0, 5, RY - 2, 16) + jump(3, 8, RY - 2, 28) + bold(mid(9) + 8, RY - 14, "+5", 14, LIME, code=True)))
o.append(yes(5, RY, "hit", "pop", or_every + 0.4))
o.append(yes(8, RY, "hit", "pop", or_every + 0.6))
o.append(caption("Old yes cells stay. New ones join.", or_every + 1.2, y=262))
figs["OneRow"] = "\n".join(o)

# ---------- The walk: fill the row (main animation) ----------
C = card("Feed the numbers in")
rw_t = [at(C, "three turns on"), at(C, "five turns on"), at(C, "next three"), at(C, "then four")]
rw_land = [[at(C, "turns on three", 2)],
           [at(C, "on five and eight", 1), at(C, "on five and eight", 3)],
           [at(C, "adds six", 1)],
           [at(C, "four seven nine and ten", k) for k in (0, 1, 2, 4)]]
rw_stop, rw_behind = at(C, "ten is on"), at(C, "behind that ten")
RY = 140
XS = [45 + i * 56 for i in range(5)]
rw = [chips(45, 12, NUMS, h=34)]
for i in range(4):
    t_out = rw_t[i + 1] - 0.05 if i < 3 else rw_stop
    rw.append(flash(ring(XS[i], 12, 46, 34, LIME, 3), rw_t[i], t_out))
rw += [blank(s, RY) for s in range(1, 11)]
rw.append(yes(0, RY))
rw.append(labels(RY + 52))
rw.append(txt(row_x(0), RY + 70, "sum", 13, MUT, anchor="start"))
have = [0]
for i, (x, new, after) in enumerate(STEPS):
    t_out = rw_t[i + 1] - 0.1 if i < 3 else rw_stop
    arcs = ""
    for k, s in enumerate(new):
        src = s - x
        assert src in have
        arcs += jump(src, s, RY - 2, 20 + 9 * k)
        rw.append(yes(s, RY, "hit" if s == HALF else "on", "pop", rw_land[i][k]))
    rw.append(flash(arcs + bold(180, RY - 68, f"+{x}", 16, LIME, code=True), rw_t[i] + 0.1, t_out))
    have = after
rw.append(readout_box(0.3, y=222, h=40))
rw.append(swap_text(180, 247, ["", "3: new sum 3", "5: new sums 5, 8", "3: new sum 6", "4: new sums 4, 7, 9, 10", "10 is on: stop, True"],
                    [0.3, rw_t[0], rw_t[1], rw_t[2], rw_t[3], rw_stop], fs=14, final_fill=LIME, code=False))
rw.append(g("pop", rw_stop, ring(row_x(10), RY, CW, 34, LIME, 3)))
for i in (0, 2, 3):
    rw.append(g("pop", rw_behind + 0.2 * (i > 0) + 0.2 * (i > 2), chip(XS[i], 12, NUMS[i], "hit", h=34)))
rw.append(caption("3 + 3 + 4 = 10, and 5 + 5 is the rest", rw_behind + 0.8, y=285))
figs["RowWalk"] = "\n".join(rw)

# ---------- Watch out: high to low ----------
C = card("Fill from high to low")
hl_take, hl_need = at(C, "take two and six"), at(C, "need four")
hl_low, hl_z, hl_new, hl_true = at(C, "from low to high"), at(C, "zero turns on two"), at(C, "new two turns on four"), at(C, "says true")
hl_high, hl_off = at(C, "from high to low four"), at(C, "still off")
W, N = 5, 5


def hrow(y):
    return "".join(cell(84 + s * 40, y, 34, 32, "", "panel", 15) for s in range(N)) + cell(84, y, 34, 32, "✓", "on", 15)


def hx(s):
    return 101 + s * 40


hw = [bold(180, 22, "numbers 2 and 6", 14, LW, cls="fade", d=0.3),
      bold(180, 42, "each group needs 4", 14, LIME, cls="fade", d=hl_need, code=False),
      g("fade", hl_low, bold(12, 82, "low to", 13, CORAL, anchor="start") + bold(12, 100, "high", 13, CORAL, anchor="start") + hrow(72)),
      g("fade", hl_low, "".join(txt(hx(s), 122, str(s), 13, MUT, extra=' font-weight="600"') for s in range(N)))]
hw.append(g("fade", hl_z, arc(hx(0) + 2, hx(2) - 2, 70, 14, LW, 2.2)))
hw.append(cell(84 + 80, 72, 34, 32, "✓", "on", 15, "pop", hl_z + 0.5))
hw.append(g("fade", hl_new, arc(hx(2) + 2, hx(4) - 2, 70, 14, CORAL, 2.2)))
hw.append(g("pop", hl_new + 0.5, g("shake", hl_new + 0.9, cell(84 + 160, 72, 34, 32, "✓", "bad", 15))))
hw.append(bold(348, 94, "True ✗", 15, CORAL, anchor="end", cls="fade", d=hl_true))
hw.append(g("fade", hl_high, bold(12, 194, "high to", 13, LIME, anchor="start") + bold(12, 212, "low", 13, LIME, anchor="start") + hrow(184)
            + "".join(txt(hx(s), 234, str(s), 13, MUT, extra=' font-weight="600"') for s in range(N))))
hw.append(g("fade", hl_high + 0.5, arc(hx(2) + 2, hx(4) - 2, 182, 14, MUT, 2.2)))
hw.append(flash(ring(84 + 80, 184, 34, 32, CORAL), hl_off, hl_off + 0.85))
hw.append(cell(84 + 80, 184, 34, 32, "✓", "on", 15, "pop", hl_off + 0.9))
hw.append(bold(348, 206, "False ✓", 15, LIME, anchor="end", cls="fade", d=hl_off + 1.3))
hw.append(caption("The 6 is bigger than 4, so it marks nothing.", hl_off + 1.6, y=274, color=MUT, fs=13))
figs["HighToLow"] = "\n".join(hw)

# ---------- The code ----------
figs["Code"] = code_window(source_lines("can_partition"), y0=4, h=286, fs=13, lh=18, hl=(7, 8, 9))

# ---------- Better rung: shift the whole row ----------
C = card("Pack the whole row")
sh_bits, sh_five, sh_or, sh_all = at(C, "one bit"), at(C, "shift a copy"), at(C, "combine the copy"), at(C, "every sum")
old, shifted = [0, 3], [5, 8]
assert [s for s in range(11) if ((1 | 1 << 3) << 5) >> s & 1] == shifted


def bit_row(y, ones, state="hit", cls="", d=None):
    body = "".join(cell(row_x(s), y, CW, 34, 1 if s in ones else 0, state if s in ones else "panel", 16) for s in range(11))
    return g(cls, d, body) if cls else body


sh = [labels(24, d=0.1), txt(348, 40, "sum, and bit number", 12, MUT, anchor="end", cls="fade", d=0.2),
      txt(row_x(0), 68, "row: 0 and 3 are on", 13, MUT, anchor="start", cls="fade", d=sh_bits),
      bit_row(76, old, "on", "fade", sh_bits),
      txt(row_x(0), 140, "copy, shifted up 5", 13, MUT, anchor="start", cls="fade", d=sh_five),
      g("fade", sh_five, "".join(blank(s, 148) for s in range(11)))]
for k, s in enumerate(old):
    body = cell(row_x(s + 5), 148, CW, 34, 1, "hit", 16)
    sh.append(g("fade", sh_five, f'<g class="move" style="--d:{sh_five + 0.6:.2f}s;--dx:{-5 * (CW + CG)}px;--dy:-72px">{body}</g>'))
sh.append(txt(row_x(0), 212, "old row  or  copy", 13, MUT, anchor="start", cls="fade", d=sh_or))
sh.append(bit_row(220, old + shifted, "hit", "up", sh_or))
sh.append(g("pop", sh_all, box(70, 262, 220, 30, LIME, rx=9) + bold(180, 282, "bits |= bits << 5", 15, LIME, code=True)))
figs["ShiftIt"] = "\n".join(sh)

# ---------- The code: bits ----------
figs["CodeBits"] = (code_window(source_lines("can_partition_bits"), y0=10, fs=13, lh=21, hl=(6, 7)) + "\n"
                    + caption("[3, 5, 3, 4, 5] returns True", 2.0, y=280, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From billions of calls")
cs_plain, cs_row, cs_bits, cs_lim = at(C, "plain recursion makes"), at(C, "row checks"), at(C, "bits need thirty"), at(C, "at the limits")
NR = row_checks([2] * 31)
assert NR == 930 and 200 * 10_000 == 2_000_000
assert row_checks([100] * 200) == 1_980_200


def bar(y, v, col, t):
    w = max(3, round(328 * v / TWOS))
    return f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y}" width="{w}" height="20" rx="{1.5 if w < 10 else 5}" fill="{col}"/>'


cs = [txt(180, 22, "31 twos, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 48, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain),
      bar(54, TWOS, CORAL, cs_plain + 0.1),
      txt(344, 92, f"{TWOS:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 108, "the row", 13, MUT, anchor="start", cls="fade", d=cs_row),
      bar(114, NR, LIME, cs_row + 0.1),
      txt(28, 129, f"{NR} cell checks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_row + 0.3),
      txt(16, 158, "the bits", 13, MUT, anchor="start", cls="fade", d=cs_bits),
      bar(164, 31, LIME, cs_bits + 0.1),
      txt(28, 179, "31 shifts", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_bits + 0.3),
      g("up", cs_lim, box(8, 198, 344, 66, rx=10) + bold(24, 222, "at the limits: 200 numbers", 14, LW, anchor="start")
        + bold(24, 248, "row: ≈ 2,000,000 checks, bits: 200 shifts", 14, LIME, anchor="start")),
      caption("Tiny bars are drawn at least 3 px wide.", cs_lim + 1.0, y=286, color=MUT, fs=13)]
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
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
