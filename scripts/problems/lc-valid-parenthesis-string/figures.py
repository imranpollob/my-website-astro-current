"""Generate the lc-valid-parenthesis-string short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-valid-parenthesis-string/figures.py src/components/shorts/figures/lc-valid-parenthesis-string
Timings come from public/shorts/lc-valid-parenthesis-string/audio/manifest.json when it
exists; before narration they are estimated from word positions.
Set VPS_YAML to read a draft of the YAML from another path.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (all_readings, bug_no_high_check, bug_no_lift, check_valid_string,  # noqa: E402
                      count_updates, counts_trace, is_balanced, live_readings, open_counts,
                      range_trace, valid_by_counts, valid_by_every_reading)

OUT = sys.argv[1]
SLUG = "lc-valid-parenthesis-string"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

MAIN = "(*)*)"      # problem, obvious way, the set rung
WALK = "(*))(*"     # the two-ends walk
FAIL_HIGH = "*))**"
FAIL_LOW = "*((*"
for f in (valid_by_every_reading, valid_by_counts, check_valid_string):
    assert f(MAIN) and f(WALK) and not f(FAIL_HIGH) and not f(FAIL_LOW)

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("VPS_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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
if NARRATED and not os.environ.get("VPS_YAML"):
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, nth=1, word=0):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def rising(*ts):
    assert list(ts) == sorted(ts), ts
    return ts


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    if code:
        cls = (cls + " code").strip()
    a = ""
    if cls:
        a = f' class="{cls}"' + (f' style="--d:{d:.2f}s"' if d is not None else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(str(s))}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def move(body, d, dx=0, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.54 < 344, text
    return txt(180, y, text, fs, color, cls="fade", d=d, bold=True)


def panel(x, y, w, h, fill=P, rx=12, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=True):
    """values[k] shows from times[k] until times[k+1]."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = txt(x, y, v, fs, f, anchor, "fade", t, bold=True, code=code)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def tile(cx, y, ch, size=34, state=None):
    """One character of the string, centred on cx. Stars are outlined, brackets solid."""
    state = state or ("star" if ch == "*" else "br")
    fill, ink, stroke = {"br": (LW, G, None), "star": (P, LIME, LIME), "hit": (LIME, G, None),
                         "bad": (CORAL, INK, None), "off": (MID, MUT, None),
                         "none": (G, MUT, MID)}[state]
    fs = round(size * (0.68 if ch == "*" else 0.58))
    dy = fs * (0.50 if ch == "*" else 0.34)
    return (panel(cx - size / 2, y, size, size, fill, 6, stroke)
            + txt(cx, y + size / 2 + dy, ch, fs, ink, bold=True, code=True))


def tiles(s, y, x0, dx, size=34, states=None):
    states = states or {}
    return "".join(tile(x0 + dx * i, y, c, size, states.get(i)) for i, c in enumerate(s))


def dot(x, y, n, state="on", r=13, fs=15):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            + txt(x, y + fs * 0.36, n, fs, ink, bold=True, code=True))


def line(x1, y1, x2, y2, color=MUT, w=2, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def pair_arc(x1, x2, y, depth, color=LIME):
    """A U-shaped link under two brackets that pair up."""
    return (f'<path d="M{x1:g} {y:g} C{x1:g} {y + depth:g} {x2:g} {y + depth:g} {x2:g} {y:g}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round"/>')


figs = {}

# ---------- Cover ----------
X = [76 + 52 * i for i in range(5)]
PICKS = ("", "(")                       # the choice that works for MAIN
FILLED = ["(", "", ")", "(", ")"]
assert "".join(FILLED) == "()()" and is_balanced("".join(FILLED))
cov = [txt(180, 28, "each star: open, close, or nothing", 14, MUT),
       tiles(MAIN, 48, X[0], 52, 40),
       txt(180, 124, "↓", 24, LIME, bold=True)]
for i, ch in enumerate(FILLED):
    cov.append(tile(X[i], 138, ch or "–", 40, "none" if not ch else ("hit" if MAIN[i] == "*" else "br")))
cov += [pair_arc(X[0], X[2], 184, 30), pair_arc(X[3], X[4], 184, 30),
        txt(180, 250, "valid: true", 20, LIME, bold=True),
        txt(180, 278, "every bracket has a partner", 14, MUT)]
figs["Cover"] = "\n".join(cov)

# ---------- The problem: three choices ----------
C = card("A star can be")
t_hold, t_each, t_drop, t_open, t_pair, t_true = rising(
    at(C, "the string holds"), at(C, "each star becomes"), at(C, "drop the first"),
    at(C, "make the second"), at(C, "every bracket then"), at(C, "answer is true"))
q = [g("fade", 0.2, tiles(MAIN, 24, X[0], 52, 40))]
for i in (1, 3):
    opts = "".join(tile(X[i], 80 + 32 * k, ch, 28, "none" if ch == "–" else "br") for k, ch in enumerate(["(", ")", "–"]))
    q.append(g("up", t_each + 0.3 * (i // 2), opts))
q.append(txt(16, 98, "open", 13, MUT, "start", "fade", t_each))
q.append(txt(16, 130, "close", 13, MUT, "start", "fade", t_each + 0.4))
q.append(txt(16, 162, "nothing", 13, MUT, "start", "fade", t_each + 0.8))
# the chosen options light up
q.append(g("pop", t_drop, tile(X[1], 144, "–", 28, "hit")))
q.append(g("pop", t_open, tile(X[3], 80, "(", 28, "hit")))
row = 188
for i, ch in enumerate(FILLED):
    if MAIN[i] == "*":
        t = t_drop + 0.35 if i == 1 else t_open + 0.35
        q.append(g("pop", t, tile(X[i], row, ch or "–", 36, "hit" if ch else "none")))
    else:
        q.append(g("fade", t_drop, tile(X[i], row, ch, 36)))
q.append(g("fade", t_pair, pair_arc(X[0], X[2], row + 40, 26)))
q.append(g("fade", t_pair + 0.4, pair_arc(X[3], X[4], row + 40, 26)))
q.append(caption("answer: true", t_true, y=282, fs=18))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: order matters ----------
C = card("Order matters")
r1, r2, r3, r3b = rising(at(C, "a close bracket needs"), at(C, "a star followed"), at(C, "flip them round"), at(C, "it works"))


def verdict_row(y, s, note, ok, d, d_mark, shown=None):
    body = panel(12, y, 336, 72) + tiles(s, y + 18, 46, 40, 34)
    out = [g("up", d, body)]
    col = LIME if ok else CORAL
    mark = txt(128, y + 34, "✓ valid" if ok else "✗ not valid", 16, col, "start", bold=True) + txt(128, y + 57, note, 13, MUT, "start")
    out.append(g("fade", d_mark, mark))
    return "".join(out)


assert not valid_by_every_reading(")(") and not valid_by_every_reading("*(") and valid_by_every_reading("(*")
figs["OrderMatters"] = "\n".join([
    verdict_row(12, ")(", "the close comes too early", False, r1, r1 + 1.6),
    verdict_row(94, "*(", "nothing after to close it", False, r2, r2 + 1.6),
    verdict_row(176, "(*", "the star closes it", True, r3, r3b),
    caption("same symbols, order decides", r3b + 0.6, y=282),
])

# ---------- The rules ----------
C = card("Up to a hundred")
ra, rb, rc, rd, re_, rf = rising(at(C, "only three kinds"), at(C, "at most a hundred"), at(C, "three meanings"),
                                 at(C, "two stars give"), at(C, "ten stars give"), at(C, "a long string"))


def rule_row(y, left, line1, line2, d):
    body = panel(14, y, 332, 56) + left + txt(152, y + 25, line1, 14, LW, "start", bold=True) + txt(152, y + 45, line2, 13, MUT, "start")
    return g("up", d, body)


figs["TheRules"] = "\n".join([
    rule_row(10, tiles("()*", 22, 42, 36, 32), "3 kinds only", "brackets and stars", ra),
    rule_row(72, txt(78, 109, "≤ 100", 22, LIME, bold=True, code=True), "characters", "short, but not tiny", rb),
    rule_row(134, tile(42, 146, "*", 32) + txt(66, 167, "→", 18, MUT) + tiles(["(", ")", "–"], 148, 87, 24, 22), "3 meanings", "for every star", rc),
    g("fade", rd, panel(14, 198, 332, 66) + txt(30, 224, "2 stars", 14, MUT, "start") + txt(330, 224, "9 strings", 16, LW, "end", bold=True, code=True)),
    txt(30, 250, "10 stars", 14, MUT, "start", "fade", re_) + txt(330, 250, f"{3 ** 10:,} strings", 16, CORAL, "end", "fade", re_, bold=True, code=True),
    caption("3 × 3 × 3 × ... grows fast", rf, y=286, color=CORAL),
])

# ---------- Think first: count without stars ----------
C = card("With no stars")
ca, cb, cc, cd, ce = rising(at(C, "read from left"), at(C, "open bracket adds"), at(C, "close bracket takes"),
                            at(C, "never drop below"), at(C, "must be zero"))
PLAIN = "(()())"
OC = open_counts(PLAIN)
assert OC == [1, 2, 1, 2, 1, 0] and open_counts(")(") == [-1, 0]
PX = [72 + 46 * i for i in range(6)]
cy = lambda k: 150 - 34 * k
times = [cb, cb + 0.7, cc, cc + 0.7, cc + 1.4, cc + 2.1]
rising(*times)
assert times[-1] < ce
cc_ = [g("fade", ca, tiles(PLAIN, 14, PX[0], 46, 32)),
       txt(14, 68, "open", 13, MUT, "start", "fade", ca, bold=True)]
for k in (0, 1, 2):
    cc_.append(g("fade", ca, line(46, cy(k), 340, cy(k), MID, 1.5) + txt(30, cy(k) + 5, k, 13, MUT, code=True)))
prev = (46, cy(0))
for i, (k, t) in enumerate(zip(OC, times)):
    cur = (PX[i], cy(k))
    cc_.append(g("fade", t, line(*prev, *cur, LIME, 3)))
    cc_.append(g("pop", t, dot(*cur, k, "on", 12, 14)))
    prev = cur
cc_.append(g("pop", ce, f'<circle cx="{PX[5]}" cy="{cy(0)}" r="17" fill="none" stroke="{LIME}" stroke-width="3"/>'))
cc_.append(g("fade", cd, panel(12, 182, 336, 70) + tiles(")(", 196, 46, 40, 34)
             + txt(128, 212, "count: −1", 16, CORAL, "start", bold=True, code=True)
             + txt(128, 236, "below zero: broken", 13, MUT, "start")))
cc_.append(caption("never below 0, and end at 0", ce + 0.3, y=282))
figs["CountCheck"] = "\n".join(cc_)

# ---------- Think first: two pasts ----------
C = card("What must you")
pa, pb, pc, pd = rising(at(C, "add stars"), at(C, "here are two"), at(C, "both leave"), at(C, "does it matter"))
assert open_counts("()(")[-1] == 1 and open_counts("(")[-1] == 1
tp = [txt(180, 22, "the same start of a string", 13, MUT, cls="fade", d=0.2),
      g("fade", pa, tiles("(**", 34, 140, 40, 34))]


def reading_row(y, chars, label, d):
    body = panel(14, y, 214, 52) + txt(26, y + 31, label, 13, MUT, "start")
    for i, ch in enumerate(chars):
        body += tile(96 + 44 * i, y + 9, ch, 34, "none" if ch == "–" else ("br" if i == 0 else "hit"))
    return g("up", d, body)


tp.append(reading_row(86, ["(", "–", "–"], "way 1", pb))
tp.append(reading_row(150, ["(", ")", "("], "way 2", pb + 0.6))
tp.append(g("fade", pc, line(232, 112, 266, 138, LIME, 3)))
tp.append(g("fade", pc + 0.2, line(232, 176, 266, 150, LIME, 3)))
tp.append(g("pop", pc + 0.4, f'<circle cx="306" cy="144" r="38" fill="{LIME}"/>'
            + txt(306, 147, "1", 30, G, bold=True, code=True) + txt(306, 167, "open", 13, G, bold=True)))
tp.append(g("up", pd, panel(14, 220, 332, 40, G, 10, MUT) + txt(180, 245, "rest of the string ...", 15, LW)))
tp.append(caption("does the past still matter?", pd + 0.6, y=286))
figs["TwoPasts"] = "\n".join(tp)

# ---------- The obvious way: every reading ----------
C = card("Try every meaning")
ga, gb, gc, gd, ge = rising(at(C, "give each star"), at(C, "check every"), at(C, "two stars make"),
                            at(C, "seven of them"), at(C, "two of them pass"))
READ = all_readings(MAIN)
assert len(READ) == 9 and sum(ok for *_, ok in READ) == 2


def why_fails(t):
    oc = open_counts(t)
    if min(oc) < 0:
        return "dips below 0"
    return "ends at 0" if oc[-1] == 0 else f"ends at {oc[-1]}"


# columns: the two picks, the finished string, the verdict
ev = [g("fade", 0.2, tiles(MAIN, 6, 186, 30, 26)),
      txt(36, 24, "star 1", 13, MUT, cls="fade", d=ga), txt(88, 24, "star 2", 13, MUT, cls="fade", d=ga)]
step = (gd - ga - 0.4) / 9
step = max(0.12, min(step, 0.45))
for k, (picks, t, ok) in enumerate(READ):
    y = 44 + 24 * k + 4 * (k // 3)
    d = ga + 0.3 + step * k
    row = panel(10, y, 340, 22, P, 6)
    for j, ch in enumerate(picks):
        row += txt(36 + 52 * j, y + 16, ch or "–", 15, LIME, bold=True, code=True)
    row += txt(170, y + 16, t, 15, LW, bold=True, code=True)
    ev.append(g("fade", d, row))
    dv = gb + 0.3 + 0.16 * k
    if not ok:
        ev.append(g("fade", max(dv, gd + 0.1 * k), txt(222, y + 16, "✗ " + why_fails(t), 13, CORAL, "start", bold=True)))
    else:
        ev.append(g("pop", ge + (0.3 if t == "()()" else 0), panel(10, y, 340, 22, "none", 6, LIME)
                    + txt(222, y + 16, "✓ ends at 0", 13, LIME, "start", bold=True)))
ev.append(caption("2 of 9 work: true", ge + 0.9, y=290))
figs["EveryReading"] = "\n".join(ev)

# ---------- The cost: triples, and repeats ----------
C = card("Every star triples")
ta, tb, tc, td, te = rising(at(C, "triples the number"), at(C, "ninety nine stars"), at(C, "much of that"),
                            at(C, "five readings"), at(C, "three different counts"))
LIVE = sorted(live_readings("(*)*"))
assert LIVE == [0, 0, 1, 1, 2]
FIVE = [("()", 0), ("(())", 0), ("()(", 1), ("(()", 1), ("(()(", 2)]
assert sorted(c for _, c in FIVE) == LIVE
for s, c in FIVE:
    assert sum(1 if ch == "(" else -1 for ch in s) == c
tr = [txt(14, 18, "strings to check", 13, MUT, "start", "fade", 0.2, bold=True)]
for k in range(1, 5):
    h = 64 * 3 ** k / 81
    x = 14 + 46 * (k - 1)
    tr.append(g("up", ta + 0.3 * (k - 1), panel(x, 96 - h, 34, h, CORAL, 3)
                + txt(x + 17, 96 - h - 5, 3 ** k, 14, LW, bold=True, code=True)
                + txt(x + 17, 113, f"{k}★", 13, MUT)))
assert len(str(3 ** 99)) == 48
tr.append(g("pop", tb, panel(202, 32, 148, 74) + txt(276, 52, "99 stars", 13, MUT)
            + txt(276, 76, "48 digits", 20, CORAL, bold=True, code=True) + txt(276, 96, "of strings", 13, MUT)))
tr.append(g("fade", tc, line(14, 126, 346, 126, MID, 2) + txt(14, 148, "after  ( * ) *", 13, MUT, "start", bold=True)))
BX = {0: 70, 1: 180, 2: 290}
for c, x in BX.items():
    tr.append(g("fade", tc + 0.2, panel(x - 48, 196, 96, 76, P, 10)))
    tr.append(g("fade", tc + 0.2, txt(x, 265, f"{c} open", 14, LW, bold=True)))
seen = {}
for k, (s, c) in enumerate(FIVE):
    j = seen.get(c, 0)
    seen[c] = j + 1
    x, y = BX[c], 204 + 24 * j
    sx, sy = 44 + 68 * k, 158
    chip = panel(x - 30, y, 60, 21, LW, 5) + txt(x, y + 15.5, s, 14, G, bold=True, code=True)
    tr.append(g("fade", td + 0.12 * k, move(chip, te + 0.1 * k, sx - x, sy - y)))
tr.append(caption("5 readings, only 3 counts", te + 0.9, y=292, fs=14))
figs["Triples"] = "\n".join(tr)


# ---------- The count chart (the set rung, the key idea, the walk) ----------
class Chart:
    """Column i holds the open counts after i characters; column 0 is the start."""

    def __init__(self, s, x0, dx, y0, dy, ty, tsize=34):
        self.s, self.x0, self.dx, self.y0, self.dy, self.ty, self.tsize = s, x0, dx, y0, dy, ty, tsize

    def x(self, i):
        return self.x0 + self.dx * i

    def y(self, k):
        return self.y0 - self.dy * k

    def tile(self, i, state=None):
        return tile(self.x(i), self.ty, self.s[i - 1], self.tsize, state)

    def grid(self, kmax, d=0.1, below=True, label="open"):
        out = txt(14, self.y(kmax) - 22, label, 13, MUT, "start", bold=True)
        for k in range(kmax + 1):
            out += line(34, self.y(k), self.x(len(self.s)) + 14, self.y(k), MID, 1.5)
            out += txt(22, self.y(k) + 5, k, 13, MUT, code=True)
        if below:
            out += line(34, self.y(-1), self.x(len(self.s)) + 14, self.y(-1), CORAL, 1.5, "4 5")
            out += txt(22, self.y(-1) + 5, "−1", 13, CORAL, code=True)
        return g("fade", d, out)


SETS = counts_trace(MAIN)
assert SETS == [[0], [1], [0, 1, 2], [0, 1], [0, 1, 2], [0, 1]]
ch5 = Chart(MAIN, 62, 55, 208, 38, 14)


def set_links(chart, sets, i):
    """Thin lines from each count in column i-1 to the counts it leads to."""
    c = chart.s[i - 1]
    moves = {"(": [1], ")": [-1], "*": [-1, 0, 1]}[c]
    out = ""
    for a in sets[i - 1]:
        for m in moves:
            if a + m >= 0:
                out += line(chart.x(i - 1) + 12, chart.y(a), chart.x(i) - 14, chart.y(a + m), MUT, 1.5)
    return out


C = card("Keep every count")
s0, s1, s2, s3, s3b, s4, s5, s6 = rising(
    at(C, "start with zero"), at(C, "open bracket makes"), at(C, "the star spreads"), at(C, "the close bracket lowers"),
    at(C, "drops anything"), at(C, "next star spreads"), at(C, "last bracket lowers"), at(C, "zero is in"))
STIMES = [s0, s1, s2, s3, s4, s5]
cs = [ch5.grid(2)]
cs.append(g("fade", 0.2, "".join(ch5.tile(i) for i in range(1, 6))))
cs.append(txt(ch5.x(0), 36, "start", 13, MUT, cls="fade", d=0.2))
for i, (st, t) in enumerate(zip(SETS, STIMES)):
    if i:
        cs.append(g("pop", t, f'<rect x="{ch5.x(i) - 21:g}" y="{ch5.ty - 4}" width="42" height="42" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>')
                  if i == 5 else g("out", STIMES[i + 1] - 0.05, g("pop", t, f'<rect x="{ch5.x(i) - 21:g}" y="{ch5.ty - 4}" width="42" height="42" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>')))
        cs.append(g("fade", t, set_links(ch5, SETS, i)))
    for k in st:
        cs.append(g("pop", t + 0.15 if i else 0.3, dot(ch5.x(i), ch5.y(k), k)))
    if not i:
        cs.append(g("out", STIMES[1] - 0.05, g("pop", t, f'<circle cx="{ch5.x(0)}" cy="{ch5.y(0)}" r="18" fill="none" stroke="{LIME}" stroke-width="3"/>')))
# the dropped -1 at both close brackets
for i, t in ((3, max(s3b, s3 + 0.4)), (5, s5 + 0.4)):
    cs.append(g("pop", t, g("shake", t + 0.3, dot(ch5.x(i), ch5.y(-1), "✗", "bad", 11, 13))))
cs.append(g("pop", s6, f'<circle cx="{ch5.x(5)}" cy="{ch5.y(0)}" r="18" fill="none" stroke="{LIME}" stroke-width="3"/>'))
cs.append(caption("0 is still possible: true", s6 + 0.4, y=286))
figs["CountSets"] = "\n".join(cs)

# ---------- The cost of the set ----------
C = card("Fast enough")
ua, ub, uc, ud = rising(at(C, "no count can be"), at(C, "a hundred characters"), at(C, "easily passes"), at(C, "do you really"))
ALL = counts_trace("*" * 8)
assert all(st == list(range(i + 1)) for i, st in enumerate(ALL))
assert count_updates("*" * 100) == 15_150
sc = [txt(180, 18, "all stars: the sets at their biggest", 13, MUT, cls="fade", d=0.2, bold=True)]
for i, st in enumerate(ALL):
    col = "".join(dot(38 + 34 * i, 190 - 19 * k, k, "on", 9, 12) for k in st)
    sc.append(g("up", ua + 0.2 * i, col + txt(38 + 34 * i, 216, "★" if i else "start", 12, MUT)))
sc.append(txt(330, 125, "...", 22, MUT, cls="fade", d=ua + 1.8, bold=True))
sc.append(g("pop", ub, panel(14, 226, 332, 42) + txt(180, 252, "100 stars: about 15,000 updates", 15, LW, bold=True)))
sc.append(g("pop", uc, txt(30, 60, "✓ passes", 16, LIME, "start", bold=True)))
sc.append(g("fade", ud, f'<rect x="{38 + 34 * 7 - 14}" y="{190 - 19 * 7 - 13}" width="28" height="{19 * 7 + 26}" rx="12" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'))
sc.append(caption("list every single number?", ud + 0.3, y=290))
figs["SetCost"] = "\n".join(sc)


# ---------- The key idea: keep the two ends ----------
def band_piece(chart, lo, hi, i):
    """The shaded strip between columns i-1 and i."""
    pts = [(chart.x(i - 1), chart.y(hi[i - 1])), (chart.x(i), chart.y(hi[i])),
           (chart.x(i), chart.y(lo[i])), (chart.x(i - 1), chart.y(lo[i - 1]))]
    d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts) + " Z"
    return (f'<path d="{d}" fill="{LIME}" fill-opacity="0.2"/>'
            + line(*pts[0], *pts[1], LIME, 2.5) + line(*pts[3], *pts[2], LW, 2.5))


def end_dots(chart, i, lo, hi):
    if lo == hi:
        return dot(chart.x(i), chart.y(lo), lo, "hit", 12, 14)
    return dot(chart.x(i), chart.y(hi), hi, "hit", 12, 14) + dot(chart.x(i), chart.y(lo), lo, "on", 12, 14)


C = card("There are no gaps")
ka, kb, kc, kd, ke = rising(at(C, "every set was"), at(C, "keep just"), at(C, "greedy pattern"),
                            at(C, "low end reads"), at(C, "high end reads"))
LO, HI = [s[0] for s in SETS], [s[-1] for s in SETS]
ki = [ch5.grid(2, below=False), "".join(ch5.tile(i) for i in range(1, 6)),
      txt(ch5.x(0), 36, "start", 13, MUT)]
for i, st in enumerate(SETS):
    for k in st:
        if LO[i] < k < HI[i]:
            ki.append(g("gone", kb + 0.4, dot(ch5.x(i), ch5.y(k), k)))
for i in range(1, 6):
    ki.append(g("fade", kb + 0.15 * i, band_piece(ch5, LO, HI, i)))
for i in range(6):
    ki.append(end_dots(ch5, i, LO[i], HI[i]))
ki.append(g("pop", kc, panel(40, 222, 280, 30, LIME, 15) + txt(180, 242, "Greedy · Coding Patterns, Part 22", 14, G, bold=True)))
ki.append(g("fade", kd, f'<circle cx="24" cy="267" r="6" fill="{LW}"/>' + txt(38, 272, "low: a star is a close, unless none is open", 13, LW, "start", bold=True)))
ki.append(g("fade", ke, f'<circle cx="24" cy="287" r="6" fill="{LIME}"/>' + txt(38, 292, "high: a star is an open", 13, LIME, "start", bold=True)))
figs["TwoEnds"] = "\n".join(ki)

# ---------- Why: a star cannot tear a gap ----------
C = card("A star cannot")
na, nb, nc, nd, ne, nf = rising(at(C, "take the run"), at(C, "lower each count"), at(C, "keep it"),
                                at(C, "or raise it"), at(C, "shifted copies"), at(C, "bracket just slides"))
NX = lambda k: 144 + 44 * k


def run_row(y, ks, label, state, d, dx=0):
    out = txt(14, y + 22, label, 14, LW, "start", "fade", d, bold=True)
    for k in range(5):
        out += g("fade", d, panel(NX(k) - 19, y, 38, 32, P, 6))
    cells = "".join(panel(NX(k) - 19, y, 38, 32, {"on": LW, "hit": LIME}[state], 6) + txt(NX(k), y + 22, k, 16, G, bold=True, code=True) for k in ks)
    return out + g("fade", d, move(cells, d + 0.1, dx, 0) if dx else cells)


ng = [run_row(12, [1, 2, 3], "the run", "on", na),
      g("fade", na + 0.4, line(14, 58, 346, 58, MID, 2)),
      run_row(68, [0, 1, 2], "lower: −1", "on", nb, 44),
      run_row(108, [1, 2, 3], "keep: 0", "on", nc),
      run_row(148, [2, 3, 4], "raise: +1", "on", nd, -44),
      g("fade", ne, line(14, 196, 346, 196, MID, 2)),
      run_row(208, [0, 1, 2, 3, 4], "together", "hit", ne + 0.2),
      caption("no holes: still one run", ne + 1.0, y=268),
      txt(180, 290, "a bracket slides the whole run", 14, MUT, cls="fade", d=nf)]
figs["NoGaps"] = "\n".join(ng)

# ---------- Why: below zero ----------
C = card("A count below zero")
ba, bb, bc, bd, be = rising(at(C, "below zero means"), at(C, "if only the low"), at(C, "lift it back"),
                            at(C, "other readings survive"), at(C, "if even the high"))
ZX = lambda k: 110 + 58 * k      # k from -1 to 2


def nline(y):
    out = line(30, y, 250, y, MUT, 2)
    out += f'<rect x="28" y="{y - 26}" width="{ZX(0) - 29 - 28}" height="52" rx="8" fill="{CORAL}" fill-opacity="0.18"/>'
    for k in (-1, 0, 1, 2):
        out += line(ZX(k), y - 5, ZX(k), y + 5, MUT, 2)
        out += txt(ZX(k), y + 24, k if k >= 0 else "−1", 14, CORAL if k < 0 else MUT, code=True, bold=True)
    return out


bz = [txt(180, 20, "below 0: a close with no partner", 14, CORAL, cls="fade", d=ba, bold=True),
      g("fade", 0.3, txt(14, 46, "only low dips", 14, LW, "start", bold=True) + nline(92))]
# case 1: the run -1..1 is clipped to 0..1
bz.append(g("out", bc + 0.1, g("fade", bb, panel(ZX(-1) - 16, 78, ZX(1) - ZX(-1) + 32, 28, "none", 14, LIME))))
bz.append(g("out", bc + 0.1, g("fade", bb, dot(ZX(-1), 92, "lo", "bad", 13, 13))))
bz.append(g("fade", bb, dot(ZX(1), 92, "hi", "hit", 13, 13)))
bz.append(g("fade", bc + 0.1, panel(ZX(0) - 16, 78, ZX(1) - ZX(0) + 32, 28, "none", 14, LIME) + move(dot(ZX(0), 92, "lo", "on", 13, 13), bc + 0.15, -58, 0)))
bz.append(g("pop", bd, txt(304, 90, "lift low", 14, LIME, bold=True) + txt(304, 110, "keep going", 13, MUT)))
# case 2: the whole run is below zero
bz.append(g("fade", be - 0.3, line(14, 138, 346, 138, MID, 2) + txt(14, 164, "even high dips", 14, LW, "start", bold=True) + nline(210)))
bz.append(g("pop", be + 0.3, g("shake", be + 0.8, dot(ZX(-1), 210, "hi", "bad", 14, 13))))
bz.append(g("pop", be + 1.0, txt(304, 208, "all dead", 14, CORAL, bold=True) + txt(304, 228, "return false", 13, MUT)))
bz.append(caption("drop only what is dead", be + 1.6, y=282))
figs["BelowZero"] = "\n".join(bz)

# ---------- The walk ----------
C = card("Slide the two")
wt = rising(at(C, "try a new"), at(C, "open bracket sets"), at(C, "the star makes"), at(C, "a close bracket pushes"),
            at(C, "another close"), at(C, "open bracket gives"), at(C, "the last star"))
t_lift = at(C, "so lift it")
t_true = at(C, "low is zero")
assert wt[3] < t_lift < wt[4] and wt[6] < t_true
RT = range_trace(WALK)
assert [(r[3], r[2]) for r in RT] == [(1, 1), (0, 2), (0, 1), (0, 0), (1, 1), (0, 2)]
ch6 = Chart(WALK, 58, 46, 178, 36, 14)
WLO, WHI = [0] + [r[3] for r in RT], [0] + [r[2] for r in RT]
wk = [ch6.grid(2), txt(ch6.x(0), 36, "start", 13, MUT, cls="fade", d=0.2),
      g("fade", 0.2, "".join(ch6.tile(i) for i in range(1, 7)))]
wk += [g("fade", wt[i] + 0.1, band_piece(ch6, WLO, WHI, i)) for i in range(1, 7)]
wk.append(g("pop", wt[0], end_dots(ch6, 0, 0, 0)))
for i in range(1, 7):
    t = wt[i]
    ring_ = f'<rect x="{ch6.x(i) - 21:g}" y="{ch6.ty - 4}" width="42" height="42" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
    wk.append(g("pop", t, ring_) if i == 6 else g("out", wt[i + 1] - 0.05, g("pop", t, ring_)))
    raw = RT[i - 1][1]
    if raw < 0:
        t_up = t_lift if i == 3 else t + 0.9
        wk.append(g("out", t_up, g("pop", t + 0.2, dot(ch6.x(i), ch6.y(-1), "lo", "bad", 11, 12))))
        hi = WHI[i]
        if hi != WLO[i]:
            wk.append(g("pop", t + 0.2, dot(ch6.x(i), ch6.y(hi), hi, "hit", 12, 14)))
            wk.append(g("fade", t_up, move(dot(ch6.x(i), ch6.y(0), 0, "on", 12, 14), t_up + 0.05, 0, ch6.dy)))
        else:
            wk.append(g("fade", t_up, move(dot(ch6.x(i), ch6.y(0), 0, "hit", 12, 14), t_up + 0.05, 0, ch6.dy)))
    else:
        wk.append(g("pop", t + 0.2, end_dots(ch6, i, WLO[i], WHI[i])))
read_vals = ["low 0 · high 0"] + [f"low {WLO[i]} · high {WHI[i]}" for i in range(1, 7)]
read_times = [wt[0]] + [(t_lift + 0.2 if i == 3 else wt[i] + (1.0 if RT[i - 1][1] < 0 else 0.3)) for i in range(1, 7)]
rising(*read_times)
wk.append(g("fade", wt[0], panel(60, 228, 240, 34)))
wk.append(swap_text(180, 251, read_vals, read_times, fs=17, fill=LW, final_fill=LIME))
wk.append(caption("low ends at 0: true", t_true + 0.4, y=288))
figs["WalkTrue"] = "\n".join(wk)

# ---------- The walk: two ways to fail ----------
C = card("Two ways to fail")
fa, fb, fc, fd, fe, ff, fg_ = rising(
    at(C, "first a star"), at(C, "high falls"), at(C, "so stop"), at(C, "second a star"),
    at(C, "that star can"), at(C, "low ends at one"), at(C, "both are false"))
RH_, RL_ = range_trace(FAIL_HIGH), range_trace(FAIL_LOW)
assert len(RH_) == 3 and RH_[-1][3] is None and RL_[-1] == ("*", 1, 4, 1)
top = Chart(FAIL_HIGH, 58, 44, 100, 22, 10, 28)
fl = [g("fade", fa - 0.2, txt(top.x(0), 29, "start", 12, MUT)),
      top.grid(1, d=0.2, label="")]
fl.append(g("fade", 0.3, "".join(top.tile(i) for i in range(1, 4))))
fl.append(g("out", fc, g("fade", 0.3, top.tile(4) + top.tile(5))))
fl.append(g("fade", fc, top.tile(4, "off") + top.tile(5, "off")))
ft = [fa, fa + 0.6, fa + 1.3, fb]
rising(*ft, fc)
lo_, hi_ = [0, 0, 0], [0, 1, 0]
fl += [g("fade", ft[i], band_piece(top, lo_, hi_, i)) for i in (1, 2)]
fl.append(g("pop", ft[0], end_dots(top, 0, 0, 0)))
for i in (1, 2):
    fl.append(g("pop", ft[i] + 0.1, end_dots(top, i, lo_[i], hi_[i])))
fl.append(g("pop", fb, g("shake", fb + 0.4, dot(top.x(3), top.y(-1), "−1", "bad", 12, 13))))
fl.append(g("fade", fc, txt(318, 62, "high < 0", 13, CORAL, bold=True, code=True) + txt(318, 86, "false", 16, CORAL, bold=True)))
fl.append(g("fade", fc + 0.3, txt(244, 56, "never read", 12, MUT)))

bot = Chart(FAIL_LOW, 58, 48, 258, 19, 142, 28)
BLO, BHI = [0] + [r[3] for r in RL_], [0] + [r[2] for r in RL_]
fl.append(g("fade", fd - 0.3, line(14, 134, 346, 134, MID, 2) + txt(bot.x(0), 161, "start", 12, MUT)))
fl.append(bot.grid(4, d=fd - 0.3, below=False, label=""))
fl.append(g("fade", fd - 0.2, "".join(bot.tile(i) for i in range(1, 5))))
bt = [fd, fd + 0.6, fd + 1.2, fd + 1.8, max(fe, fd + 2.4)]
rising(*bt, ff)
fl += [g("fade", bt[i], band_piece(bot, BLO, BHI, i)) for i in range(1, 5)]
fl.append(g("pop", bt[0], dot(bot.x(0), bot.y(0), 0, "hit", 8, 12)))
for i in range(1, 5):
    d_ = dot(bot.x(i), bot.y(BHI[i]), BHI[i], "hit", 8, 12) + dot(bot.x(i), bot.y(BLO[i]), BLO[i], "on", 8, 12)
    fl.append(g("pop", bt[i] + 0.1, d_))
fl.append(g("pop", ff, f'<circle cx="{bot.x(4)}" cy="{bot.y(1)}" r="13" fill="none" stroke="{CORAL}" stroke-width="3"/>'
            + txt(308, 236, "low is 1", 14, CORAL, bold=True, code=True) + txt(308, 258, "false", 16, CORAL, bold=True)))
fl.append(caption("zero is out of reach, both times", fg_, y=290, color=CORAL, fs=14))
figs["WalkFalse"] = "\n".join(fl)


# ---------- The code ----------
def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...]); hl: {line: delay}."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            bar = f'<rect class="fade" style="--d:{hl[i]:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            later = [t for t in hl.values() if t > hl[i]]
            out.append(g("out", min(later) - 0.05, bar) if later else bar)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "else"}
SRC = open(os.path.join(HERE, "solution.py")).read()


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


def source_body(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    return [l for l in body if not l.strip().startswith('"""')]


body = source_body("check_valid_string")
assert len(body) == 9 and body[3].strip().startswith("low +=") and body[7].strip() == "low = max(low, 0)", body
C = card("One loop")
o0, o1, o2, o3, o4, o5 = rising(at(C, "start low and high"), at(C, "low goes up"), at(C, "high goes down"),
                                at(C, "drops below zero"), at(C, "lift low back"), at(C, "at the end"))
figs["Code"] = (code_window([((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body], y0=14,
                            hl={1: o0, 3: o1, 4: o2, 5: o3, 7: o4, 8: o5})
                + "\n" + caption('check_valid_string("(*)*)") is True', o5 + 0.6, y=276, color=MUT, fs=14))

# ---------- The cost ----------
C = card("One pass")
za, zb, zc, zd = rising(at(C, "trying every"), at(C, "keeping the set"), at(C, "two ends take"), at(C, "real gain"))
WORST_SET = count_updates("*" * 100)
assert round(WORST_SET, -3) == 15_000


def bar_w(v):
    return max(3, round(328 * v / WORST_SET))


figs["Cost"] = "\n".join([
    txt(180, 20, "work for 100 characters, to scale", 14, LW, cls="fade", d=0.2, bold=True),
    txt(16, 50, "every reading", 13, MUT, "start", "fade", za),
    g("pop", za + 0.2, txt(16, 78, "3 to the 99 strings", 19, CORAL, "start", bold=True, code=True)),
    txt(16, 96, "48 digits, too big to draw", 13, MUT, "start", "fade", za + 0.6),
    txt(16, 126, "the set of counts", 13, MUT, "start", "fade", zb),
    f'<rect class="grow" style="--d:{zb + 0.1:.2f}s" x="16" y="134" width="328" height="20" rx="5" fill="{MUT}"/>',
    txt(344, 172, "about 15,000 updates", 14, MUT, "end", "fade", zb + 0.8, bold=True),
    txt(16, 190, "the two ends", 13, MUT, "start", "fade", zc),
    f'<rect class="grow" style="--d:{zc + 0.1:.2f}s" x="16" y="198" width="{bar_w(100)}" height="20" rx="1.5" fill="{LIME}"/>',
    txt(28, 213, "100 steps", 14, LIME, "start", "fade", zc + 0.3, bold=True),
    g("up", zd, panel(14, 232, 332, 40) + txt(26, 257, "stored:", 13, MUT, "start")
      + txt(88, 257, "up to 101 counts → 2 numbers", 14, LW, "start", bold=True)),
    txt(180, 290, "tiny bar drawn at least 3 px wide", 12, MUT, cls="fade", d=zd),
])

# ---------- Watch out ----------
C = card("Both checks")
xa, xb, xc, xd = rising(at(C, "skip the lift"), at(C, "reads as false"), at(C, "skip the high"), at(C, "reads as true"))
assert bug_no_lift("*)") is False and check_valid_string("*)") is True
assert bug_no_high_check(")*") is True and check_valid_string(")*") is False


def bug_panel(y, title, s, rows, said, truth, d, dsaid):
    out = panel(12, y, 336, 126) + txt(26, y + 24, title, 14, CORAL, "start", bold=True)
    out += tiles(s, y + 36, 46, 40, 34)
    for i, (a, b) in enumerate(rows):
        out += txt(132, y + 50 + 22 * i, a, 13, MUT, "start") + txt(332, y + 50 + 22 * i, b, 13, LW, "end", code=True, bold=True)
    res = txt(26, y + 112, said, 14, CORAL, "start", bold=True) + txt(334, y + 112, truth, 14, LIME, "end", bold=True)
    return g("up", d, out) + g("fade", dsaid, res)


figs["WatchOut"] = "\n".join([
    bug_panel(8, "no lift", "*)", [("after *", "low −1 · high 1"), ("after )", "low −2 · high 0")],
              "says false ✗", "right: true", xa, xb),
    bug_panel(146, "no high check", ")*", [("after )", "low 0 · high −1"), ("after *", "low 0 · high 0")],
              "says true ✗", "right: false", xc, xd),
    caption("each line guards one kind of string", xd + 0.6, y=292, color=MUT, fs=13),
])

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, fig in figs.items():
    assert "{" not in fig and "}" not in fig, name
    assert 'id="' not in fig, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', fig):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', fig):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(fig.strip() + "\n")

# the code on the card must match the tested file line for line
shown = [re.sub(r"<[^>]+>", "", m) for m in re.findall(r'<text class="fade code"[^>]*>(<tspan.*?)</text>', figs["Code"])]
unesc = lambda s: s.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
assert [unesc(s) for s in shown] == [l.strip() for l in body], shown
assert "\n".join(body[1:]) in SRC
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
