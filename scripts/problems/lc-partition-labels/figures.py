"""Generate the lc-partition-labels short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-partition-labels/figures.py src/components/shorts/figures/lc-partition-labels
Timings come from public/shorts/lc-partition-labels/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set PL_YAML to read a draft of the YAML from another path.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (block_string, crossing_letters, gap_looks, is_valid, partition_each_gap,  # noqa: E402
                      partition_every_cut, partition_labels, partition_no_max, pieces_of, sweep_trace)

OUT = sys.argv[1]
SLUG = "lc-partition-labels"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

S = "kmkxsmxtvtz"
N = len(S)
SIZES = [7, 3, 1]
assert partition_labels(S) == partition_each_gap(S) == partition_every_cut(S) == SIZES
CROSS = {g: crossing_letters(S, g) for g in range(1, N)}
SAFE = [g for g in CROSS if not CROSS[g]]
assert SAFE == [7, 10]
assert CROSS[1] == ["k"] and CROSS[3] == ["m"] and CROSS[8] == CROSS[9] == ["t"]
LAST = dict((c, i) for i, c in enumerate(S))
FIRST = dict((c, i) for i, c in reversed(list(enumerate(S))))
assert [LAST[c] for c in "kmxstvz"] == [2, 5, 6, 4, 9, 8, 10]
TRACE = sweep_trace(S)
assert [t[3] for t in TRACE] == [2, 5, 5, 6, 6, 6, 6, 9, 9, 9, 10]
assert [t[0] for t in TRACE if t[4]] == [6, 9, 10]
assert partition_no_max(S)[0] == 3
assert is_valid(["kmkxsmx", "tvtz"]) and not is_valid(pieces_of(S, [3, 8]))
SETS = 2 ** (N - 1)
assert SETS == 1024 and len(str(2 ** 499)) == 151
BIG_LOOKS = gap_looks(block_string())
assert 19_500_000 < BIG_LOOKS < 20_000_000
PASS_STEPS = 2 * 500

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("PL_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES = {}
DISPLAY = {}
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
if NARRATED and not os.environ.get("PL_YAML"):
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers and coin-change templates) ----------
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


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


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
    # drop the docstring line: the card shows code only
    body = [l for l in body if not l.strip().startswith('"""')]
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


# ---------- the row of letters ----------
CW, STEP, RH = 27, 30, 36
X0 = (360 - (N * STEP - (STEP - CW))) / 2


def cxl(i):
    return X0 + STEP * i


def cx(i):
    return cxl(i) + CW / 2


def gx(g):
    """x of the gap before index g."""
    return cxl(g) - (STEP - CW) / 2


def row(y, states=None, fs=17, h=RH):
    states = states or {}
    return "".join(cell(cxl(i), y, CW, h, c, states.get(i, "on"), fs) for i, c in enumerate(S))


def idxrow(y, d=None, fs=12):
    body = "".join(txt(cx(i), y, str(i), fs, MUT) for i in range(N))
    return g("fade", d, body) if d is not None else body


def cut(at_gap, y1, y2, color=LIME, w=3):
    x = gx(at_gap)
    return f'<line x1="{x:g}" y1="{y1:g}" x2="{x:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}" stroke-dasharray="6 4" stroke-linecap="round"/>'


def bracket(a, b, y, label="", color=LIME, fs=15):
    """A bracket under cells a..b, with a label below it."""
    x1, x2 = cxl(a) + 1, cxl(b) + CW - 1
    out = f'<path d="M{x1:g} {y:g} V{y + 6:g} H{x2:g} V{y:g}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    if label:
        out += bold((x1 + x2) / 2, y + 23, label, fs, color)
    return out


def tri(x, y, color=LIME):
    return f'<path d="M{x:g} {y:g} L{x - 8:g} {y + 12:g} L{x + 8:g} {y + 12:g} Z" fill="{color}"/>'


def tri_down(x, y, color=CORAL):
    return f'<path d="M{x:g} {y:g} L{x - 8:g} {y - 12:g} L{x + 8:g} {y - 12:g} Z" fill="{color}"/>'


def link(i, j, y, h, color, w=2.5):
    """An arc above a row from cell i to cell j."""
    x1, x2 = cx(i), cx(j)
    return f'<path d="M{x1:g} {y:g} Q{(x1 + x2) / 2:g} {y - 2 * h:g} {x2:g} {y:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def panel(x, y, w, h, fill=P, rx=12):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"/>'


def grow(x, y, w, h, color, d, rx=4):
    return f'<rect class="grow" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{color}"/>'


PIECE_STATE = {i: ("hit" if i < 7 else "on" if i < 10 else "hit") for i in range(N)}
figs = {}

# ---------- Cover: the string and its answer, no technique ----------
Y = 112
figs["Cover"] = "\n".join([
    txt(180, 44, "cut it into pieces", 15, MUT),
    txt(180, 68, "no letter may be in two pieces", 15, MUT),
    row(Y, PIECE_STATE),
    cut(7, Y - 14, Y + RH + 14), cut(10, Y - 14, Y + RH + 14),
    bracket(0, 6, Y + RH + 22, "7", LIME, 20),
    bracket(7, 9, Y + RH + 22, "3", LW, 20),
    bracket(10, 10, Y + RH + 22, "1", LIME, 20),
    caption("answer: [7, 3, 1]", 0.3, y=262, fs=18),
])

# ---------- The problem ----------
C = card("Cut the string")
a_cut, a_one, a_best, a_seven = at(C, "cut this string"), at(C, "only one piece"), at(C, "three pieces"), at(C, "seven three", nth=1)
a_three, a_1 = at(C, "seven three", 1), at(C, "and one", 1)
Y = 112
q = [txt(180, 44, "one string, cut left to right", 14, MUT, cls="fade", d=0.1),
     g("up", 0.2, row(Y)),
     g("fade", a_cut, txt(180, 76, "each letter stays in one piece", 14, LW, extra=' font-weight="600"')),
     g("fade", a_best, cut(7, Y - 12, Y + RH + 14)), g("fade", a_best + 0.25, cut(10, Y - 12, Y + RH + 14)),
     g("pop", a_seven, "".join(cell(cxl(i), Y, CW, RH, S[i], "hit", 17) for i in range(7))),
     g("fade", a_seven, bracket(0, 6, Y + RH + 22, "7", LIME, 20)),
     g("fade", a_three, bracket(7, 9, Y + RH + 22, "3", LW, 20)),
     g("pop", a_1, cell(cxl(10), Y, CW, RH, S[10], "hit", 17)),
     g("fade", a_1, bracket(10, 10, Y + RH + 22, "1", LIME, 20)),
     caption("answer: [7, 3, 1]", a_1 + 0.5, y=262, fs=18)]
figs["TheQuestion"] = "\n".join(q)

# ---------- One wrong cut ----------
C = card("One wrong cut")
w_cut, w_m, w_no, w_none, w_one = at(C, "cut after"), at(C, "one m lands"), at(C, "not allowed"), at(C, "making no cut"), at(C, "only one piece")
Y = 92
wc = [txt(180, 24, "a cut after the third letter", 14, MUT, cls="fade", d=0.1),
      row(Y),
      g("fade", w_cut, cut(3, Y - 14, Y + RH + 16, CORAL)),
      g("pop", w_m, cell(cxl(1), Y, CW, RH, "m", "bad", 17)), g("pop", w_m + 0.4, cell(cxl(5), Y, CW, RH, "m", "bad", 17)),
      g("fade", w_m + 0.5, link(1, 5, Y - 4, 24, CORAL)),
      g("pop", w_no, bold(300, 52, "✗ m is split", 15, CORAL)),
      txt(180, 184, "no cut at all", 14, MUT, cls="fade", d=w_none),
      g("up", w_none + 0.2, row(196, fs=16, h=32)),
      g("fade", w_one, bracket(0, 10, 234, "legal, but only 1 piece", LW, 15))]
figs["WrongCut"] = "\n".join(wc)

# ---------- The rules ----------
C = card("Five hundred letters")
r_a, r_b, r_c = at(C, "one to five"), at(C, "each piece is"), at(C, "no letter is")


def rule_row(y, left, line1, line2, d, h=78):
    body = (panel(14, y, 332, h) + left
            + bold(148, y + 33, line1, 15, LW, "start") + txt(148, y + 56, line2, 13, MUT, anchor="start"))
    return g("up", d, body)


mini = "".join(cell(28 + 23 * k, 122, 20, 28, c, "hit" if k < 3 else "on", 14) for k, c in enumerate("kmktt"))
mini += f'<line x1="95.5" y1="114" x2="95.5" y2="158" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 3"/>'
figs["Rules"] = "\n".join([
    rule_row(14, bold(80, 62, "1 to 500", 22, LIME, code=True), "letters", "lowercase a to z", r_a),
    rule_row(104, mini, "neighbours only", "pieces rejoin in order", r_b),
    rule_row(194, bold(80, 243, "≤ 26", 28, LIME, code=True), "pieces, at most", "a letter is used once", r_c),
])

# ---------- Think first: the first letter ----------
C = card("How far must")
h_k, h_two, h_both, h_q = at(C, "starts with a"), at(C, "another k"), at(C, "both copies"), at(C, "so what is")
Y = 104
fr = [txt(180, 36, "the first piece starts here", 14, MUT, cls="fade", d=0.1),
      row(Y), idxrow(Y + RH + 18, d=0.2),
      g("pop", h_k, cell(cxl(0), Y, CW, RH, "k", "hit", 17)),
      g("fade", 0.3, f'<path d="M{cx(0):g} 46 V{Y - 8:g}" stroke="{LIME}" stroke-width="2.5"/>' + tri_down(cx(0), Y - 4, LIME)),
      g("pop", h_two, cell(cxl(2), Y, CW, RH, "k", "hit", 17)),
      g("fade", h_two + 0.3, link(0, 2, Y - 4, 16, LIME)),
      grow(cxl(0), Y + RH + 30, cxl(2) + CW - cxl(0), 14, LIME, h_both),
      txt(cxl(0), Y + RH + 66, "must be in the piece", 13, LIME, anchor="start", cls="fade", d=h_both + 0.4),
      g("pop", h_q, bold(cxl(2) + CW + 24, Y + RH + 43, "?", 22, CORAL)),
      caption("where is the earliest it can end?", h_q + 0.6, y=262, fs=16)]
figs["FirstReach"] = "\n".join(fr)

# ---------- Think first: what came along ----------
C = card("Is stopping at")
s_stop, s_m, s_in, s_more = at(C, "stop there"), at(C, "an m came"), at(C, "safely inside"), at(C, "show up again")
Y = 104
pa = [txt(180, 36, "stop at the second k?", 14, MUT, cls="fade", d=0.1),
      row(Y, {0: "hit", 2: "hit"}), idxrow(Y + RH + 18, d=0.2),
      g("fade", s_stop, cut(3, Y - 16, Y + RH + 24, LW)),
      grow(cxl(0), Y + RH + 30, cxl(2) + CW - cxl(0), 14, LIME, 0.3),
      g("pop", s_m, g("shake", s_m + 0.4, cell(cxl(1), Y, CW, RH, "m", "bad", 17))),
      g("fade", s_m + 0.3, bold(cx(1), Y - 14, "came along", 13, CORAL)),
      g("fade", s_more, f'<path class="draw" style="--d:{s_more:.2f}s" pathLength="1" d="M{cx(1):g} {Y + RH + 56:g} H{cx(9):g}" stroke="{CORAL}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'),
      g("pop", s_more + 0.6, bold(cx(10), Y + RH + 64, "?", 24, CORAL)),
      caption("is there another m further right?", s_more + 0.9, y=262, fs=16)]
figs["Passenger"] = "\n".join(pa)

# ---------- The obvious way: a few of the sets ----------
C = card("Try every set")
e_gap, e_build, e_three, e_first, e_next, e_wins = (at(C, "ten gaps"), at(C, "build every"), at(C, "here are three"),
                                                    at(C, "the first one"), at(C, "next two"), at(C, "three pieces wins"))
ev = [txt(180, 24, "11 letters, 10 gaps: cut or not", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
ev.append(g("fade", e_gap, "".join(f'<circle cx="{gx(k):g}" cy="36" r="3" fill="{LIME}"/>' for k in range(1, N))))
TRIES = [([3], e_three, e_first, False, "✗ m is split"),
         ([7], e_three + 0.5, e_next, True, "✓ 2 pieces"),
         ([7, 10], e_three + 1.0, e_next + 0.6, True, "✓ 3 pieces")]
for k, (cuts, t_show, t_judge, ok, label) in enumerate(TRIES):
    y = 48 + 76 * k
    assert is_valid(pieces_of(S, [b - a for a, b in zip([0] + cuts, cuts + [N])])) == ok
    lines = "".join(cut(c, y - 5, y + 35, LIME if ok else CORAL) for c in cuts)
    if k == 0:
        ev.append(row(y, fs=15, h=30) + g("fade", t_show, lines))
    else:
        ev.append(g("up", t_show, row(y, fs=15, h=30) + lines))
    if not ok:
        ev.append(g("pop", t_judge, cell(cxl(1), y, CW, 30, "m", "bad", 15) + cell(cxl(5), y, CW, 30, "m", "bad", 15)))
    ev.append(g("pop", t_judge, bold(180, y + 52, label, 15, LIME if ok else CORAL)))
ev.append(g("pop", e_wins, f'<rect x="8" y="196" width="344" height="66" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
ev.append(caption("keep the legal set with most pieces", e_wins + 0.3, y=288, fs=14))
figs["EverySet"] = "\n".join(ev)

# ---------- Cost: the sets double ----------
C = card("Every extra gap")
d_ten, d_five, d_dig, d_same = at(C, "ten gaps"), at(C, "five hundred letters"), at(C, "one hundred and"), at(C, "the same gap")
db = [txt(180, 22, "sets of cuts, as gaps are added", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
BASE = 160
for k in range(1, 11):
    h = max(2.0, 112 * 2 ** k / SETS)
    x = 22 + 32 * (k - 1)
    t = d_ten + 0.16 * (k - 1)
    db.append(g("up", t, f'<rect x="{x}" y="{BASE - h:g}" width="24" height="{h:g}" rx="2" fill="{CORAL}"/>'))
    db.append(txt(x + 12, BASE + 17, str(k), 12, MUT, cls="fade", d=0.2))
db.append(txt(180, BASE + 33, "gaps", 12, MUT, cls="fade", d=0.2))
db.append(g("pop", d_ten + 1.7, bold(322, 40, "1,024", 16, CORAL, code=True)))
db.append(g("up", d_five, panel(14, 202, 332, 56) + txt(180, 224, "500 letters: 499 gaps, 2^499 sets", 14, MUT)
            + g("fade", d_dig, bold(180, 247, "a number with 151 digits", 17, CORAL))))
db.append(caption("one gap, tested in set after set", d_same, y=282, color=LW, fs=15))
figs["Doubling"] = "\n".join(db)

# ---------- A better rung: one gap on its own ----------
C = card("A gap is safe or unsafe")
o_dep, o_oth, o_judge, o_take = at(C, "depends only"), at(C, "other cuts"), at(C, "judge each"), at(C, "take them all")
Y = 64


def chips(x0, y, letters, state="on"):
    return "".join(cell(x0 + 32 * k, y, 28, 30, c, state, 16) for k, c in enumerate(letters))


og = [txt(180, 26, "test one gap", 14, MUT, cls="fade", d=0.1),
      row(Y),
      g("fade", o_dep, g("drop", o_dep, tri_down(gx(7), Y - 8, LIME))),
      g("fade", o_dep, cut(7, Y - 6, Y + RH + 8)),
      g("up", o_dep + 0.2, panel(14, 130, 156, 80) + txt(92, 152, "letters on the left", 13, MUT) + chips(29, 164, "kmxs")),
      g("up", o_dep + 0.4, panel(190, 130, 156, 80) + txt(268, 152, "letters on the right", 13, MUT) + chips(222, 164, "tvz")),
      g("pop", o_dep + 1.0, bold(180, 232, "nothing shared: safe ✓", 16, LIME)),
      g("fade", o_oth, g("out", o_oth + 1.2, cut(3, Y - 6, Y + RH + 8, MUT) + cut(5, Y - 6, Y + RH + 8, MUT))),
      txt(180, 256, "other cuts change neither side", 13, MUT, cls="fade", d=o_oth + 0.2),
      g("fade", o_take, cut(10, Y - 6, Y + RH + 8)),
      caption("cut at every safe gap", o_take, y=284, fs=16)]
figs["OneGap"] = "\n".join(og)

# ---------- The gap walk ----------
C = card("Ten gaps, and only")
gw_t = {1: at(C, "at the first"), 3: at(C, "at the third"), 7: at(C, "the seventh"), 8: at(C, "t blocks"),
        10: at(C, "the tenth")}
gw_t[2] = (gw_t[1] + gw_t[3]) / 2
for k in (4, 5, 6):
    gw_t[k] = gw_t[3] + (gw_t[7] - gw_t[3]) * (k - 3) / 4
gw_t[9] = (gw_t[8] + gw_t[10]) / 2
assert [gw_t[k] for k in range(1, 11)] == sorted(gw_t.values()), gw_t
s7, s3, s1 = at(C, "the sizes are", 3), at(C, "seven three and", 1), at(C, "and one", 1)
Y = 70
gw = [txt(180, 24, "letters found on both sides", 14, MUT, cls="fade", d=0.1),
      row(Y), idxrow(Y + RH + 16, d=0.2)]
# the probe steps from gap to gap
probe = f'<line x1="{gx(10):g}" y1="{Y - 14}" x2="{gx(10):g}" y2="{Y + RH + 24}" stroke="{LW}" stroke-width="2"/>' + tri_down(gx(10), Y - 12, LW)
gw.append(g("fade", gw_t[1], g("out", s7 - 0.3, walk(probe, [(gw_t[k], -STEP) for k in range(2, 11)]))))
for k in range(1, 11):
    t = gw_t[k]
    ok = not CROSS[k]
    gw.append(g("pop", t + 0.1, bold(gx(k), Y + RH + 46, "✓" if ok else "✗", 17, LIME if ok else CORAL)))
    for j, c in enumerate(CROSS[k]):
        gw.append(g("fade", t + 0.2, bold(gx(k), Y + RH + 72 + 20 * j, c, 15, CORAL, code=True)))
    if ok:
        gw.append(g("fade", t + 0.2, cut(k, Y - 10, Y + RH + 24)))
gw.append(g("fade", s7, bracket(0, 6, 226, "7", LIME, 18)))
gw.append(g("fade", s3, bracket(7, 9, 226, "3", LW, 18)))
gw.append(g("fade", s1, bracket(10, 10, 226, "1", LIME, 18)))
gw.append(caption("2 safe gaps make 3 pieces", s1 + 0.4, y=282, fs=15))
figs["GapWalk"] = "\n".join(gw)

# ---------- Cost: the same letters again ----------
C = card("Every gap reads")
rr_hunt, rr_k, rr_five, rr_fact = at(C, "at each gap"), at(C, "the first k"), at(C, "for five hundred"), at(C, "only one fact")
rr = [txt(180, 22, "hunting the first k on the right", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for n, gap in enumerate((3, 4, 5, 6)):
    y = 36 + 42 * n
    t = rr_hunt + 0.2 * n if n < 1 else rr_k + 0.55 * (n - 1)
    assert "k" not in S[gap:]
    rr.append(g("fade", 0.2 + 0.1 * n, row(y, {0: "bad", **{i: "off" for i in range(1, gap)}}, fs=14, h=24) + cut(gap, y - 3, y + 27, LW, 2)))
    rr.append(grow(cxl(gap), y + 28, cxl(N - 1) + CW - cxl(gap), 6, CORAL, t, rx=3))
rr.append(g("fade", rr_k + 1.8, txt(180, 214, "gap after gap, and never found", 13, MUT)))
rr.append(g("up", rr_five, panel(14, 224, 332, 40) + txt(28, 249, "500 letters in blocks", 13, MUT, anchor="start")
            + bold(332, 250, f"{BIG_LOOKS:,} compares", 15, CORAL, "end", code=True)))
rr.append(caption("all we need: where does k stop?", rr_fact, y=285, fs=15))
figs["Rereads"] = "\n".join(rr)

# ---------- The key idea: last index of every letter ----------
C = card("Note where each letter")
ls_read, ls_note, ls_reach, ls_cut, ls_greedy = (at(C, "read the string"), at(C, "note the last"), at(C, "a piece only"),
                                                 at(C, "cut at the first"), at(C, "greedy pattern"))
Y = 78
LETTERS = "kmxstvz"
step_t = max(0.28, (ls_reach - ls_read - 0.3) / (N - 1))
read_t = [ls_read + step_t * i for i in range(N)]
ks = [g("pop", ls_greedy, f'<rect x="40" y="12" width="280" height="34" rx="17" fill="{LIME}"/>' + bold(180, 34, "Greedy · Coding Patterns, Part 22", 14, G)),
      row(Y), idxrow(Y + RH + 16, d=0.2),
      g("fade", read_t[0], g("out", ls_reach + 0.3, walk(tri(cx(N - 1), Y + RH + 22), [(t, -STEP) for t in read_t[1:]])))]
ks.append(g("fade", 0.3, txt(14, 160, "last index of each letter", 13, MUT, anchor="start")))
for k, c in enumerate(LETTERS):
    x = 14 + 48 * k
    seen = [i for i, ch in enumerate(S) if ch == c]
    ks.append(g("fade", 0.3 + 0.05 * k, panel(x, 170, 44, 64, rx=8) + bold(x + 22, 192, c, 17, LW, code=True)))
    vals = [""] + [str(i) for i in seen]
    times = [0.0] + [read_t[i] + 0.15 for i in seen]
    ks.append(swap_text(x + 22, 223, vals, times, fs=20, fill=LIME))
    # the last copy of each letter lights up
    ks.append(g("pop", read_t[LAST[c]] + 0.15, f'<rect x="{cxl(LAST[c]):g}" y="{Y + RH + 1}" width="{CW}" height="4" rx="2" fill="{LIME}"/>'))
ks.append(caption("reach them all, then cut", ls_cut, y=270, fs=16))
figs["LastSpots"] = "\n".join(ks)

# ---------- Why it works: stretches ----------
C = card("Cut only where")
st_draw, st_thru, st_safe, st_chain, st_merge = (at(C, "draw each letter"), at(C, "a cut through"), at(C, "anywhere else"),
                                                 at(C, "overlapping stretches"), at(C, "merge intervals"))
Y = 20
so = [row(Y, fs=15, h=30)]
for k, c in enumerate(LETTERS):
    y = 62 + 23 * k
    a, b = FIRST[c], LAST[c]
    t = st_draw + 0.22 * k
    so.append(grow(cxl(a), y, cxl(b) + CW - cxl(a), 17, LIME, t, rx=8))
    so.append(g("fade", t + 0.4, bold(cx(a), y + 13, c, 13, G, code=True)))
so.append(g("fade", st_thru, g("out", st_safe - 0.2, cut(3, 12, 224, CORAL) + bold(gx(3), 244, "✗ splits m", 14, CORAL))))
so.append(g("fade", st_safe, cut(7, 12, 224, LW) + cut(10, 12, 224, LW) + bold(gx(7), 244, "✓", 18, LIME) + bold(gx(10), 244, "✓", 18, LIME)))
so.append(g("fade", st_chain, bold(cx(3), 266, "size 7", 14, LIME) + bold(cx(8), 266, "size 3", 14, LIME) + bold(cx(10), 266, "1", 14, LIME)))
so.append(caption("overlaps merge, like intervals", st_merge, y=289, color=MUT, fs=14))
figs["Stretches"] = "\n".join(so)


# ---------- The walks ----------
def walk_frame(title_vals, title_times):
    return [panel(14, 8, 332, 52),
            bold(28, 40, "end", 14, MUT, "start"),
            swap_text(332, 40, title_vals, title_times, fs=15, fill=LW, final_fill=LIME, anchor="end")]


def end_flag(y, idx, hops, color=LW):
    body = tri_down(cx(idx), y - 4, color) + bold(cx(idx), y - 21, "end", 13, color)
    return walk(body, hops)


C = card("Stretch the end")
fp_keep, t0, t1, t2, t3, t4, t6, fp_cut, fp_size = (
    at(C, "keep a mark"), at(C, "k ends at"), at(C, "m ends at"), at(C, "the next k"), at(C, "x ends at"),
    at(C, "s and m"), at(C, "at index six"), at(C, "so cut", 1), at(C, "size is seven"))
t5 = (t4 + t6) / 2
W1 = [t0, t1, t2, t3, t4, t5, t6]
assert W1 == sorted(W1) and t6 < fp_cut < fp_size, (W1, fp_cut, fp_size)
e0, e1, e3 = at(C, "so end is two"), at(C, "so end moves"), at(C, "so end is six")
Y = 118
fp = walk_frame(["", "end = 2", "max(2, 5) = 5", "max(5, 2) = 5", "max(5, 6) = 6", "max(6, 4) = 6", "max(6, 5) = 6", "i = 6 = end"],
                [0, e0, e1, t2 + 0.2, e3, t4 + 0.2, t5 + 0.1, t6 + 0.2])
fp.append(row(Y))
fp.append(idxrow(Y + RH + 16, d=0.2))
fp.append(g("fade", e0, end_flag(Y, 6, [(e1, -3 * STEP), (e3, -STEP)])))
# the piece reaches as far as end
fp.append(grow(cxl(0), Y + RH + 46, cxl(2) + CW - cxl(0), 12, LIME, e0))
fp.append(grow(cxl(2) + CW, Y + RH + 46, cxl(5) - cxl(2), 12, LIME, e1))
fp.append(grow(cxl(5) + CW, Y + RH + 46, cxl(6) - cxl(5), 12, LIME, e3))
fp.append(g("fade", W1[0], walk(tri(cx(6), Y + RH + 22) + "", [(t, -STEP) for t in W1[1:]])))
fp.append(g("fade", fp_cut, cut(7, Y - 34, Y + RH + 62)))
fp.append(g("pop", fp_cut + 0.2, "".join(cell(cxl(i), Y, CW, RH, S[i], "hit", 17) for i in range(7))))
fp.append(g("fade", fp_size, bracket(0, 6, Y + RH + 70, "size 7", LIME, 18)))
figs["FirstPiece"] = "\n".join(fp)

C = card("Start a new piece")
lp_start, u7, e7, u8, e8, u9, lp_three, u10, lp_one, lp_ans = (
    at(C, "next piece starts"), at(C, "t ends at"), at(C, "so end is nine"), at(C, "v ends at"), at(C, "so end stays"),
    at(C, "at index nine"), at(C, "size of three"), at(C, "then z"), at(C, "size of one"), at(C, "the answer is"))
assert lp_start < u7 < u8 < u9 < u10 < lp_ans
lp = walk_frame(["", "end = 9", "max(9, 8) = 9", "i = 9 = end", "max(9, 10) = 10"], [0, e7, e8, u9 + 0.2, u10 + 0.2])
lp.append(row(Y, {i: "off" for i in range(7)}))
lp.append(idxrow(Y + RH + 16, d=0.2))
lp.append(cut(7, Y - 34, Y + RH + 62, MUT))
lp.append(bracket(0, 6, Y + RH + 70, "7", MUT, 18))
lp.append(g("fade", e7, end_flag(Y, 10, [(u10 + 0.2, -STEP)])))
lp.append(g("fade", lp_start, walk(tri(cx(10), Y + RH + 22), [(u8, -STEP), (u9, -STEP), (u10, -STEP)])))
lp.append(grow(cxl(7), Y + RH + 46, cxl(9) + CW - cxl(7), 12, LIME, e7))
lp.append(g("fade", u9 + 0.5, cut(10, Y - 34, Y + RH + 62)))
lp.append(g("pop", u9 + 0.7, "".join(cell(cxl(i), Y, CW, RH, S[i], "hit", 17) for i in range(7, 10))))
lp.append(g("fade", lp_three, bracket(7, 9, Y + RH + 70, "3", LIME, 18)))
lp.append(g("pop", u10 + 0.6, cell(cxl(10), Y, CW, RH, S[10], "hit", 17)))
lp.append(g("fade", lp_one, bracket(10, 10, Y + RH + 70, "1", LIME, 18)))
lp.append(caption("answer: [7, 3, 1]", lp_ans, y=282, fs=18))
figs["LaterPieces"] = "\n".join(lp)

# ---------- The code ----------
C = card("Two passes over")
c_save, c_walk, c_raise, c_when = at(C, "save the last"), at(C, "walk the string"), at(C, "raise end"), at(C, "when your index")
code_lines = source_lines("partition_labels")
assert len(code_lines) == 9, len(code_lines)
CY0, LH = 10, 22


def hl(first, last_line, t_in, t_out=None):
    y = CY0 + 44 + first * LH - 15
    body = f'<rect x="14" y="{y}" width="332" height="{(last_line - first + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    return flash(body, t_in, t_out)


win = code_window(code_lines, y0=CY0, h=len(code_lines) * LH + 30)
marks = "\n".join([hl(1, 1, c_save, c_walk), hl(3, 3, c_walk, c_raise), hl(4, 4, c_raise, c_when), hl(5, 7, c_when)])
# highlight bars sit above the panel and below the code text
first_text = win.index('<text')
figs["Code"] = (win[:first_text] + marks + "\n" + win[first_text:] + "\n"
                + caption('"kmkxsmxtvtz" returns [7, 3, 1]', 2.0, y=286, color=MUT, fs=13))

# ---------- Cost: old against new ----------
C = card("A thousand steps")
cs_all, cs_gap, cs_two, cs_mem = at(C, "trying every set"), at(C, "judging each gap"), at(C, "the two passes"), at(C, "extra memory")


def bar_w(v):
    return max(3, round(328 * v / BIG_LOOKS))


figs["Cost"] = "\n".join([
    txt(180, 24, "500 letters in blocks, to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 54, "every set of cuts", 13, MUT, anchor="start", cls="fade", d=cs_all),
    g("pop", cs_all + 0.2, bold(16, 80, "2^499 sets, too big to draw", 17, CORAL, "start")),
    txt(16, 116, "judging each gap", 13, MUT, anchor="start", cls="fade", d=cs_gap),
    grow(16, 124, bar_w(BIG_LOOKS), 22, CORAL, cs_gap + 0.1, rx=5),
    txt(344, 166, f"{BIG_LOOKS:,} compares", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_gap + 0.9),
    txt(16, 190, "two passes", 13, MUT, anchor="start", cls="fade", d=cs_two),
    grow(16, 198, bar_w(PASS_STEPS), 22, LIME, cs_two + 0.1, rx=1.5),
    txt(28, 215, f"{PASS_STEPS:,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_two + 0.3),
    g("up", cs_mem, panel(14, 232, 332, 34) + txt(180, 254, "extra memory: at most 26 indexes", 14, LW)),
    caption("Tiny bars are drawn at least 3 px wide.", cs_mem + 0.8, y=287, color=MUT, fs=12),
])

# ---------- Watch out: the end must not shrink ----------
C = card("Keep the largest")
km_drop, km_two, km_stand, km_three, km_m, km_back = (at(C, "drop the max"), at(C, "at index two"), at(C, "standing there"),
                                                      at(C, "three letters"), at(C, "m comes back"), at(C, "never move"))
k0 = km_drop + 0.4
k1 = (k0 + km_two) / 2
assert km_drop < k1 < km_two < km_stand < km_three < km_m < km_back
Y = 112
km = [panel(14, 8, 332, 34), bold(180, 31, "end = last[c]", 15, CORAL, code=True),
      row(Y), idxrow(Y + RH + 16, d=0.2),
      g("fade", k0, end_flag(Y, 2, [(k1, -3 * STEP), (km_two + 0.2, 3 * STEP)], CORAL)),
      g("fade", k0, walk(tri(cx(2), Y + RH + 22), [(k1, -STEP), (km_two, -STEP)])),
      g("fade", km_three, cut(3, Y - 34, Y + RH + 40, CORAL)),
      g("pop", km_m, cell(cxl(1), Y, CW, RH, "m", "bad", 17)), g("pop", km_m + 0.25, cell(cxl(5), Y, CW, RH, "m", "bad", 17)),
      g("fade", km_m + 0.3, bold(cx(5), Y + RH + 46, "✗ left out", 14, CORAL)),
      swap_text(180, 72, ["end = 2", "end = 5", "end = 2 again"], [k0, k1 + 0.1, km_two + 0.3], fs=16, fill=LW, final_fill=CORAL),
      g("up", km_back, panel(14, 222, 332, 40) + bold(180, 248, "end = max(end, last[c])", 15, LIME, code=True)),
      caption("end only ever moves right", km_back + 0.4, y=286, fs=15)]
figs["KeepMax"] = "\n".join(km)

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
shown = "\n".join(CODE_SHOWN)
assert shown in SRC, shown
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
