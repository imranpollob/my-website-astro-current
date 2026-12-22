"""Generate the lc-merge-triplets-to-form-target-triplet short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-merge-triplets-to-form-target-triplet/figures.py src/components/shorts/figures/lc-merge-triplets-to-form-target-triplet
Timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set MT_YAML to read a draft of the YAML from another path.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (can_form, can_form_by_groups, can_form_no_filter, group_result,  # noqa: E402
                      groups_holding, merge, sweep_trace)

OUT = sys.argv[1]
SLUG = "lc-merge-triplets-to-form-target-triplet"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

ROWS = [[2, 5, 1], [9, 4, 8], [6, 2, 3], [1, 4, 2], [3, 1, 8]]
NO_ROWS = ROWS[:4] + [[3, 1, 7]]
TARGET = [6, 5, 8]
assert can_form(ROWS, TARGET) and can_form_by_groups(ROWS, TARGET)
assert not can_form(NO_ROWS, TARGET) and not can_form_by_groups(NO_ROWS, TARGET)
assert can_form_no_filter(NO_ROWS, TARGET)
SYES, SNO = sweep_trace(ROWS, TARGET), sweep_trace(NO_ROWS, TARGET)
assert [s for _, s, _ in SYES] == [True, False, True, True, True]
assert SYES[-1][2] == TARGET and SNO[-1][2] == [6, 5, 7]
assert groups_holding(5, 1) == (16, 31)

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("MT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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
if NARRATED and not os.environ.get("MT_YAML"):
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


# ---------- helpers (from the two-pointers and jump-game templates) ----------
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
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(str(s))}</text>'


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


KW = {"def", "for", "in", "return", "if", "and"}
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


# ---------- triplet rows ----------
CW, GAP = 40, 6
ROWW = 3 * CW + 2 * GAP


def col_x(x, k):
    return x + k * (CW + GAP)


def col_c(x, k):
    return col_x(x, k) + CW / 2


def trow(x, y, vals, states=None, h=30, fs=16, w=CW):
    states = states or {}
    return "".join(cell(x + k * (w + GAP), y, w, h, v, states.get(k, "on"), fs) for k, v in enumerate(vals))


def one(x, y, k, v, state="on", h=30, fs=16):
    return cell(col_x(x, k), y, CW, h, v, state, fs)


def strike(x, y, h=30, w=ROWW):
    return f'<line x1="{x - 6:g}" y1="{y + h / 2:g}" x2="{x + w + 6:g}" y2="{y + h / 2:g}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'


def label(x, y, s, fill=MUT, anchor="middle", fs=13, d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', "fade" if d is not None else "", d)


def down_arrow(x, y1, y2, color=LW):
    return (f'<line x1="{x:g}" y1="{y1:g}" x2="{x:g}" y2="{y2 - 6:g}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x:g} {y2:g} L{x - 5:g} {y2 - 7:g} L{x + 5:g} {y2 - 7:g} Z" fill="{color}"/>')


def right_arrow(x1, x2, y, color=LW):
    return (f'<line x1="{x1:g}" y1="{y:g}" x2="{x2 - 6:g}" y2="{y:g}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x2:g} {y:g} L{x2 - 7:g} {y - 5:g} L{x2 - 7:g} {y + 5:g} Z" fill="{color}"/>')


figs = {}

# ---------- Cover ----------
X = (360 - ROWW) / 2
cv = [label(X - 14, 41, "target", LIME, "end", 15),
      trow(X, 20, TARGET, {0: "hit", 1: "hit", 2: "hit"}),
      f'<line x1="40" y1="64" x2="320" y2="64" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>',
      label(X - 14, 96, "rows", MUT, "end", 15)]
for i, row in enumerate(ROWS):
    cv.append(trow(X, 76 + 36 * i, row))
cv.append(caption("Can merging make the target? yes", 0.3, y=276, fs=16))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: one merge ----------
C = card("A merge keeps")
m_a, m_b, m_res = at(C, "two five one"), at(C, "six two three"), at(C, "it becomes")
m_c = [at(C, "six five three", k) for k in range(3)]
m_often = at(C, "merge as often")
a, b = ROWS[0], ROWS[2]
res = merge(a, b)
AY, BY = 46, 170
mr = [g("up", 0.2, label(X - 14, AY + 26, "first", MUT, "end", 14) + trow(X, AY, a, h=40, fs=20)),
      g("up", 0.5, label(X - 14, BY + 26, "second", MUT, "end", 14) + trow(X, BY, b, h=40, fs=20)),
      flash(ring(X, AY, ROWW, 40, LIME, 3), m_a, m_b), flash(ring(X, BY, ROWW, 40, LIME, 3), m_b, m_res)]
for k in range(3):
    mr.append(g("fade", m_c[k], down_arrow(col_c(X, k), AY + 48, BY - 30, LIME)
              + bold(col_c(X, k), BY - 12, f"max {res[k]}", 13, LIME, code=True)))
    win_y = AY if a[k] > b[k] else BY
    mr.append(g("pop", m_c[k], ring(col_x(X, k), win_y, CW, 40, LIME)))
    mr.append(g("pop", m_c[k] + 0.25, one(X, BY, k, res[k], "hit", 40, 20)))
mr.append(g("fade", m_c[2] + 0.5, label(X + ROWW + 14, BY + 26, "now", LIME, "start", 14)))
mr.append(g("fade", m_c[2] + 0.5, txt(180, 240, "only the second row changes", 14, MUT)))
t_pick = at(C, "pick two different")
mr.append(flash(ring(X, AY, ROWW, 40, LW, 2) + ring(X, BY, ROWW, 40, LW, 2), t_pick, m_a - 0.05))
mr.append(caption("repeat with any two rows", m_often, y=276, fs=16))
figs["MergeRule"] = "\n".join(mr)

# ---------- The problem: solved by hand ----------
C = card("Can some row")
h_t, h_m1, h_r1, h_m2, h_r2, h_yes = (at(C, "the target here"), at(C, "merge the top"), at(C, "six five three"),
                                       at(C, "then merge the"), at(C, "now it reads"), at(C, "the answer is yes"))
RY = lambda i: 72 + 36 * i


def side_arrow(i, j, t):
    """A bent arrow on the left, from row i into row j."""
    x = X - 10
    y1, y2 = RY(i) + 15, RY(j) + 15
    bend = x - 26 - 8 * abs(j - i)
    return g("fade", t, f'<path d="M{x:g} {y1} C{bend:g} {y1} {bend:g} {y2} {x - 6:g} {y2}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
                        f'<path d="M{x + 2:g} {y2} L{x - 7:g} {y2 - 6} L{x - 7:g} {y2 + 6} Z" fill="{LIME}"/>')


bh = [g("fade", h_t, label(X - 14, 33, "target", LIME, "end", 15) + trow(X, 12, TARGET, {0: "hit", 1: "hit", 2: "hit"})),
      f'<line x1="40" y1="56" x2="320" y2="56" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>']
bh += [trow(X, RY(i), row) for i, row in enumerate(ROWS)]
first = merge(ROWS[0], ROWS[2])
second = merge(ROWS[4], first)
assert second == TARGET
bh.append(g("out", h_m2 - 0.1, side_arrow(0, 2, h_m1)))
for k in range(3):
    bh.append(g("pop", h_r1 + 0.25 * k, one(X, RY(2), k, first[k], "hit")))
bh.append(side_arrow(4, 2, h_m2))
t2 = h_m2 + 0.6
for k in range(3):
    if second[k] != first[k]:
        bh.append(g("pop", t2, g("shake", t2 + 0.4, one(X, RY(2), k, second[k], "hit"))))
bh.append(g("pop", h_r2, ring(X, RY(2), ROWW, 30, LIME, 3)))
bh.append(g("fade", h_r2 + 0.2, label(X + ROWW + 16, RY(2) + 20, "= target", LIME, "start", 14)))
bh.append(caption("the answer is yes", h_yes, y=278, fs=17))
figs["ByHand"] = "\n".join(bh)

# ---------- The problem: one number flips it ----------
C = card("Change one number")
o_seven, o_six, o_five, o_eight, o_no, o_why = (at(C, "ends in seven"), at(C, "a six a"), at(C, "a five and"),
                                                at(C, "an eight in"), at(C, "the answer is no"), at(C, "why"))
oc = [label(X - 14, 33, "target", LIME, "end", 15), trow(X, 12, TARGET, {0: "hit", 1: "hit", 2: "hit"}),
      f'<line x1="40" y1="56" x2="320" y2="56" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>']
oc += [trow(X, RY(i), row) for i, row in enumerate(ROWS)]
oc.append(g("pop", o_seven, g("shake", o_seven + 0.4, one(X, RY(4), 2, 7, "bad"))))
oc.append(g("fade", o_seven + 0.2, label(X + ROWW + 16, RY(4) + 20, "was 8", CORAL, "start", 14)))
for t, i, k in ((o_six, 2, 0), (o_five, 0, 1), (o_eight, 1, 2)):
    oc.append(g("pop", t, ring(col_x(X, k), RY(i), CW, 30, LIME, 3)))
oc.append(g("up", o_no, bold(180, 270, "answer: no", 18, CORAL)))
oc.append(g("pop", o_why, bold(318, 200, "?", 44, CORAL)))
figs["OneChange"] = "\n".join(oc)

# ---------- The rules ----------
C = card("Up to a hundred")
r_a, r_b, r_c, r_d = at(C, "up to a", nth=2), at(C, "numbers run"), at(C, "you may merge"), at(C, "already equals")


def rule_row(y, left, line1, line2, d):
    body = (f'<rect x="14" y="{y}" width="332" height="62" rx="12" fill="{P}"/>' + left
            + bold(132, y + 27, line1, 14, LW, "start") + txt(132, y + 48, line2, 13, MUT, anchor="start"))
    return g("up", d, body)


figs["Rules"] = "\n".join([
    rule_row(14, bold(70, 53, "100,000", 22, LIME, code=True), "rows, at most", "too many to try by hand", r_a),
    rule_row(84, bold(70, 123, "1..1000", 20, LIME, code=True), "every number", "three numbers in each row", r_b),
    rule_row(154, bold(70, 193, "0 merges", 18, LIME, code=True), "you may merge", "zero times or many times", r_c),
    rule_row(224, trow(25, 240, [4, 4, 4], {0: "hit", 1: "hit", 2: "hit"}, h=30, fs=15, w=26), "row equals target?", "then the answer is yes", r_d),
])

# ---------- Think first: order ----------
C = card("Does the order")
d_take, d_one, d_two, d_each, d_only = (at(C, "take the top"), at(C, "in one order"), at(C, "in another"),
                                        at(C, "each place ends"), at(C, "only the choice"))
SW = 28
SROW = 3 * SW + 2 * GAP


def small(x, y, vals, state="on"):
    return trow(x, y, vals, {0: state, 1: state, 2: state}, h=28, fs=15, w=SW)


def order_column(x, seq, t_head, t0, tag):
    out = [g("fade", t_head, label(x + SROW / 2, 24, tag, LW, fs=14))]
    got = ROWS[seq[0]]
    out.append(g("up", t_head + 0.1, small(x, 36, got)))
    for n, i in enumerate(seq[1:]):
        got = merge(ROWS[i], got)
        y = 36 + 80 * (n + 1)
        t = t0 + 0.6 + 0.8 * n
        out.append(g("fade", t, bold(x + SROW / 2, y - 34, "+ " + " ".join(map(str, ROWS[i])), 14, MUT, code=True)
                     + down_arrow(x + SROW / 2, y - 27, y - 6, MUT)))
        out.append(g("pop", t + 0.2, small(x, y, got)))
    assert got == TARGET
    return out


od = order_column(30, [0, 2, 4], 0.3, d_one, "top, third, last")
od += order_column(234, [4, 0, 2], 0.6, d_two, "last, top, third")
od.append(g("pop", d_each, small(30, 196, TARGET, "hit") + small(234, 196, TARGET, "hit")))
od.append(g("pop", d_each + 0.3, bold(180, 217, "=", 26, LIME)))
od.append(g("fade", d_each, txt(180, 250, "largest in each place, both times", 14, MUT)))
od.append(caption("only which rows went in matters", d_only, y=282, fs=15))
figs["MergeOrder"] = "\n".join(od)

# ---------- Think first: never down ----------
C = card("Can a number ever")
n_two, n_six, n_three, n_nine, n_next = (at(C, "starts at two"), at(C, "merge in a six"), at(C, "merge in a three"),
                                         at(C, "a row with nine"), at(C, "what happens next"))
XS = [20, 112, 204, 296]
nd = [txt(180, 40, "first place only", 14, MUT, cls="fade", d=0.1)]
nd.append(g("pop", 0.3, cell(XS[0], 150, 44, 48, 2, "on", 22)))
nd.append(g("fade", n_two, ring(XS[0], 150, 44, 48, LIME)))
for k, (t, add, val) in enumerate(((n_six, 6, 6), (n_three, 3, 6))):
    nd.append(g("up", t, cell(XS[k + 1], 76, 44, 36, add, "panel", 18) + down_arrow(XS[k + 1] + 22, 116, 146, MUT)))
    nd.append(g("fade", t + 0.3, right_arrow(XS[k] + 48, XS[k + 1] - 4, 174)))
    nd.append(g("pop", t + 0.5, cell(XS[k + 1], 150, 44, 48, val, "on", 22)))
nd.append(g("up", n_nine, cell(XS[3], 76, 44, 36, 9, "bad", 18) + down_arrow(XS[3] + 22, 116, 146, CORAL)))
nd.append(g("fade", n_nine + 0.3, right_arrow(XS[2] + 48, XS[3] - 4, 174)))
nd.append(g("pop", n_next, g("shake", n_next + 0.4, cell(XS[3], 150, 44, 48, "?", "panel", 24))))
nd.append(g("fade", n_next, txt(180, 250, "and after that, can it ever drop?", 15, LW)))
figs["NeverDown"] = "\n".join(nd)

# ---------- The obvious way: every group ----------
C = card("Try every group")
e_a, e_b, e_c, e_d, e_hit = (at(C, "the top row alone"), at(C, "the top two"), at(C, "the top and third"),
                             at(C, "add the last"), at(C, "it matches"))
GX, GY = 30, 52
RX, RYY = 214, 130
GROUPS = [([0], e_a), ([0, 1], e_b), ([0, 2], e_c), ([0, 2, 4], e_d)]
eg = [label(GX + ROWW / 2, 32, "rows", MUT, fs=14),
      label(RX + ROWW / 2, 32, "target", LIME, fs=14), trow(RX, 42, TARGET, {0: "hit", 1: "hit", 2: "hit"})]
eg += [trow(GX, GY + 40 * i, row) for i, row in enumerate(ROWS)]
eg.append(label(RX + ROWW / 2, RYY - 10, "group's merge", LW, fs=14, d=e_a))
eg.append(right_arrow(GX + ROWW + 14, RX - 10, RYY + 15, MUT))
t_some = at(C, "some group of")
eg.append(flash("".join(ring(GX, GY + 40 * i, ROWW, 30, LW, 2) for i in (0, 2)), t_some, t_some + 2.0))
for n, (grp, t) in enumerate(GROUPS):
    got = group_result(ROWS, grp)
    ok = got == TARGET
    marks = "".join(ring(GX, GY + 40 * i, ROWW, 30, LIME, 3) for i in grp)
    wrong = {k: "bad" for k in range(3) if got[k] != TARGET[k]}
    body = trow(RX, RYY, got, {0: "hit", 1: "hit", 2: "hit"} if ok else wrong)
    body += bold(RX + ROWW / 2, RYY + 62, "match ✓" if ok else "fails ✗", 17, LIME if ok else CORAL)
    nxt = GROUPS[n + 1][1] if n + 1 < len(GROUPS) else None
    eg.append(flash(marks, t, nxt - 0.05 if nxt else None))
    res_t = t + 0.35 if not ok else max(t + 0.35, e_hit)
    eg.append(flash(body, res_t, nxt - 0.05 if nxt else None))
eg.append(label(RX + ROWW / 2, 240, "31 groups exist", MUT, fs=14, d=e_a + 0.4))
figs["EveryGroup"] = "\n".join(eg)

# ---------- The cost: groups ----------
C = card("Half the groups")
c_31, c_16, c_fail, c_double, c_fifty = (at(C, "five rows make"), at(C, "sixteen of them"), at(C, "every one fails"),
                                         at(C, "each new row"), at(C, "fifty rows"))
from itertools import combinations  # noqa: E402

ALL = [grp for size in range(1, 6) for grp in combinations(range(5), size)]
assert len(ALL) == 31
ALL.sort(key=lambda grp: 1 not in grp)  # the sixteen that hold the nine come first
assert [1 in grp for grp in ALL] == [True] * 16 + [False] * 15
gc = [label(16, 22, "5 rows: 31 groups", LW, "start", 14)]
for n, grp in enumerate(ALL):
    x, y = 16 + 30 * (n % 11), 34 + 26 * (n // 11)
    gc.append(g("pop", c_31 + 0.02 * n, f'<rect x="{x}" y="{y}" width="24" height="20" rx="5" fill="{MID}"/>'))
    if 1 in grp:
        gc.append(g("pop", c_16 + 0.03 * n, f'<rect x="{x}" y="{y}" width="24" height="20" rx="5" fill="{CORAL}"/>'))
        gc.append(g("fade", c_fail + 0.03 * n, bold(x + 12, y + 15, "✗", 13, INK)))
gc.append(label(16, 126, "16 hold 9 4 8: all fail", CORAL, "start", 14, c_16 + 0.4))
# doubling bars, drawn to scale
gc.append(label(16, 148, "groups as rows are added", MUT, "start", 13, c_double - 0.2))
TOP = 2 ** 8 - 1
for n, rows in enumerate(range(3, 9)):
    v = 2 ** rows - 1
    y = 156 + 17 * n
    w = round(232 * v / TOP, 1)
    t = c_double + 0.3 * n
    gc.append(g("fade", t, txt(16, y + 11, f"{rows} rows", 12, MUT, anchor="start")))
    gc.append(f'<rect class="grow" style="--d:{t:.2f}s" x="72" y="{y}" width="{w}" height="12" rx="3" fill="{LIME}"/>')
    gc.append(g("fade", t + 0.5, txt(72 + w + 6, y + 11, str(v), 12, LW, anchor="start", extra=' font-weight="600"')))
assert 2 ** 50 - 1 == 1_125_899_906_842_623
gc.append(g("pop", c_fifty, bold(180, 281, f"50 rows: {2 ** 50 - 1:,}", 15, CORAL, code=True)))
figs["GroupCost"] = "\n".join(gc)

# ---------- The key idea ----------
C = card("Drop the rows")
k_drop, k_safe, k_merge, k_greedy = (at(C, "so drop it"), at(C, "every other row"), at(C, "merge all of"),
                                     at(C, "greedy pattern"))
KX, KY = 26, lambda i: 62 + 38 * i
ki = [label(KX + ROWW / 2, 52, "rows", MUT, fs=13)]
ki += [trow(KX, KY(i), row) for i, row in enumerate(ROWS)]
ki.append(g("pop", at(C, "with any number"), one(KX, KY(1), 0, 9, "bad")))
ki.append(g("pop", k_drop, trow(KX, KY(1), ROWS[1], {0: "bad", 1: "off", 2: "off"}) + strike(KX, KY(1))))
RX = 208
for n, i in enumerate((0, 2, 3, 4)):
    ki.append(g("fade", k_safe + 0.15 * n, ring(KX, KY(i), ROWW, 30, LIME)))
    ki.append(g("fade", k_merge + 0.15 * n, f'<path d="M{KX + ROWW + 8} {KY(i) + 15} C{RX - 30} {KY(i) + 15} {RX - 40} 153 {RX - 8} 153" fill="none" stroke="{LIME}" stroke-width="2"/>'))
ki.append(g("fade", k_merge + 0.6, label(RX + ROWW / 2, 126, "all merged", LW, fs=14)))
ki.append(g("pop", k_merge + 0.7, trow(RX, 138, TARGET, {0: "hit", 1: "hit", 2: "hit"})))
ki.append(g("fade", k_merge + 1.0, label(RX + ROWW / 2, 192, "= target ✓", LIME, fs=15)))
ki.append(g("pop", k_greedy, f'<rect x="40" y="8" width="280" height="30" rx="15" fill="{LIME}"/>'
            + bold(180, 28, "Greedy · Coding Patterns, Part 22", 14, G)))
ki.append(caption("safe: no place above the target", k_safe, y=282, color=MUT, fs=14))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: too big stays too big ----------
C = card("A number that is")
s_keep, s_nine, s_never, s_any = at(C, "a merge keeps"), at(C, "so a nine"), at(C, "it can never"), at(C, "any result")
UNIT, BX = 28, 62
LINE = BX + UNIT * TARGET[0]
sb = [label(16, 26, "first place, after each merge", LW, "start", 14)]
got = ROWS[1][0]
assert got == 9
for n, (tag, add) in enumerate((("start", None), ("+ 2", ROWS[0][0]), ("+ 6", ROWS[2][0]), ("+ 3", ROWS[4][0]))):
    if add is not None:
        got = max(got, add)
    assert got == 9
    y = 62 + 40 * n
    t = s_keep + 0.2 if add is None else s_nine + 0.6 * (n - 1)
    sb.append(g("fade", t, bold(46, y + 18, tag, 14, MUT, "end", code=True)))
    sb.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{BX}" y="{y}" width="{UNIT * got}" height="24" rx="5" fill="{CORAL}"/>')
    sb.append(g("fade", t + 0.6, bold(BX + UNIT * got + 12, y + 18, got, 17, CORAL, "start", code=True)))
sb.append(g("fade", s_never, f'<line x1="{LINE}" y1="50" x2="{LINE}" y2="218" stroke="{LIME}" stroke-width="3" stroke-dasharray="6 5"/>'
            + label(LINE, 236, "target 6", LIME, fs=14)))
sb.append(g("up", s_any, f'<rect x="14" y="248" width="332" height="40" rx="12" fill="{P}"/>'
            + bold(180, 273, "a row with that 9 can never be used", 14, CORAL)))
figs["StaysBig"] = "\n".join(sb)

# ---------- Why it works: safe rows ----------
C = card("Safe rows never")
f_safe, f_merge, f_more, f_all, f_no = (at(C, "a safe row"), at(C, "so merging safe"), at(C, "one more safe"),
                                        at(C, "if all of"), at(C, "no smaller group"))
safe_rows = [r for r in ROWS if all(v <= t for v, t in zip(r, TARGET))]
assert len(safe_rows) == 4 and group_result(ROWS, [0, 2, 3, 4]) == TARGET
BASE, U = 232, 21
CXS = [72, 180, 288]
sr = []
for k, name in enumerate(("first", "second", "third")):
    x = CXS[k]
    sr.append(label(x, 22, name, LW, fs=14))
    sr.append(f'<line x1="{x}" y1="{BASE}" x2="{x}" y2="{BASE - 8.6 * U}" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>')
    ty = BASE - TARGET[k] * U
    sr.append(g("fade", f_safe, f'<line x1="{x - 36}" y1="{ty}" x2="{x + 36}" y2="{ty}" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>'
                + label(x + 17, ty - 8, f"target {TARGET[k]}", LIME, "start", 12)))
    vals = [r[k] for r in safe_rows]
    for n, v in enumerate(vals):
        t = f_safe + 0.5 + 0.3 * n
        sr.append(g("pop", t, f'<circle cx="{x}" cy="{BASE - v * U}" r="9" fill="{LW}"/>'
                    + bold(x, BASE - v * U + 4.5, v, 12, G, code=True)))
    top = max(vals)
    assert top == TARGET[k]
    sr.append(g("pop", f_merge + 0.3 * k, f'<circle cx="{x}" cy="{BASE - top * U}" r="12" fill="{LIME}"/>'
                + bold(x, BASE - top * U + 5, top, 14, G, code=True)))
    sr.append(g("up", f_more, bold(x + 26, BASE - TARGET[k] * U + 34, "↑", 22, LIME)))
sr.append(g("up", f_all, bold(180, 260, "take all: the highest each place gets", 14, LIME)))
sr.append(g("fade", f_no, txt(180, 282, "still short? then no group can do it", 14, MUT)))
figs["SafeRows"] = "\n".join(sr)

# ---------- The walks ----------
WX, WY = 34, lambda i: 58 + 39 * i
OX = 206


def walk_down(inner, hops):
    out = inner
    for d, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:0px;--dy:{dy}px">{out}</g>'
    return out


def sweep(rows, trace, times, t_end):
    """One walk: a pointer down the rows, and the running result on the right."""
    out = [label(WX + ROWW / 2, 40, "rows", MUT, fs=13),
           label(OX + ROWW / 2, 40, "target", LIME, fs=13), trow(OX, 50, TARGET, {0: "panel", 1: "panel", 2: "panel"}),
           label(OX + ROWW / 2, 124, "result so far", LW, fs=14)]
    out += [trow(WX, WY(i), row) for i, row in enumerate(rows)]
    out.append(trow(OX, 134, [0, 0, 0], h=40, fs=20))
    prev = [0, 0, 0]
    for (i, safe, got), t in zip(trace, times):
        if safe:
            out.append(flash(ring(WX, WY(i), ROWW, 30, LIME, 3), t, t + 1.3 if i < 4 else None))
            for k in range(3):
                if got[k] != prev[k]:
                    state = "hit" if got[k] == TARGET[k] else "on"
                    out.append(g("pop", t + 0.45, one(OX, 134, k, got[k], state, 40, 20)))
            grew = got != prev
            word = "safe: merge it" if grew else "safe: adds nothing"
            color = LIME
        else:
            bad = {k: "bad" if rows[i][k] > TARGET[k] else "off" for k in range(3)}
            out.append(g("pop", t + 0.3, g("shake", t + 0.6, trow(WX, WY(i), rows[i], bad) + strike(WX, WY(i)))))
            word, color = f"{rows[i][0]} above 6: skip", CORAL
        nxt = times[i + 1] if i + 1 < len(times) else t_end
        out.append(flash(bold(OX + ROWW / 2, 204, word, 15, color), t + 0.2, nxt - 0.05))
        prev = got
    pointer = f'<path d="M{WX - 10} {WY(len(rows) - 1) + 15} l-13 -9 l0 18 Z" fill="{LIME}"/>'
    out.append(g("fade", times[0], walk_down(pointer, [(t, -39) for t in times[1:]])))
    return out


C = card("Read each row")
w = [at(C, "two five one"), at(C, "nine four eight"), at(C, "six two three"), at(C, "one four two"), at(C, "three one eight")]
w_start, w_target, w_yes = at(C, "start the result"), at(C, "that is the"), at(C, "so yes")
assert w_start < w[0] < w[1] < w[2] < w[3] < w[4] < w_target < w_yes
sy = sweep(ROWS, SYES, w, w_target)
sy.append(g("pop", w_target, ring(OX, 134, ROWW, 40, LIME, 3) + ring(OX, 50, ROWW, 30, LIME, 3)))
sy.append(g("up", w_yes, bold(OX + ROWW / 2, 214, "yes ✓", 22, LIME)))
sy.append(caption("one pass over the rows", w_yes + 0.4, y=278, color=MUT, fs=14))
figs["SweepYes"] = "\n".join(sy)

C = card("Without that eight")
n_last, n_skip, n_gone, n_safe, n_first, n_second, n_third, n_not, n_no = (
    at(C, "the last row is"), at(C, "nine four eight"), at(C, "its eight goes"), at(C, "the safe rows"),
    at(C, "six first"), at(C, "five second"), at(C, "only seven third"), at(C, "seven is not"), at(C, "the answer is no"))
# rows run quickly in order; the skipped row and the last row land on their words
times = [n_last + 0.8, n_skip, n_safe, n_first, n_third - 0.3]
assert times == sorted(times) and len(set(times)) == 5, times
sn = sweep(NO_ROWS, SNO, times, n_not)
sn.append(g("pop", n_last, ring(col_x(WX, 2), WY(4), CW, 30, CORAL, 3)))
sn.append(g("fade", n_gone, label(WX + ROWW + 12, WY(1) + 20, "8 gone", CORAL, "start", 13)))
sn.append(g("pop", n_not, g("shake", n_not + 0.3, one(OX, 134, 2, 7, "bad", 40, 20))))
sn.append(g("fade", n_not, bold(col_c(OX, 2), 198, "7 ≠ 8", 15, CORAL, code=True)))
sn.append(g("up", n_no, bold(OX + ROWW / 2, 232, "no ✗", 22, CORAL)))
figs["SweepNo"] = "\n".join(sn)

# ---------- The code ----------
code_lines = source_lines("can_form")
C = card("One loop and three")
figs["Code"] = (code_window(code_lines, y0=14, fs=13, hl=(4,)) + "\n"
                + caption("our five rows, target [6, 5, 8]: True", 2.4, y=284, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From counting every")
cs_ten, cs_pass, cs_big, cs_never = at(C, "at ten rows"), at(C, "one pass reads"), at(C, "at a hundred"), at(C, "would never finish")
assert 2 ** 10 - 1 == 1023
ct = [label(16, 26, "10 rows, drawn to scale", LW, "start", 14),
      txt(16, 56, "try every group", 13, MUT, anchor="start", cls="fade", d=cs_ten),
      f'<rect class="grow" style="--d:{cs_ten + 0.2:.2f}s" x="16" y="64" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 108, "1,023 groups", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_ten + 0.9),
      txt(16, 132, "one pass", 13, MUT, anchor="start", cls="fade", d=cs_pass),
      f'<rect class="grow" style="--d:{cs_pass + 0.2:.2f}s" x="16" y="140" width="{round(328 * 10 / 1023, 1)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 158, "10 rows", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_pass + 0.5),
      g("up", cs_big, f'<rect x="14" y="188" width="332" height="100" rx="12" fill="{P}"/>'
        + label(28, 212, "100,000 rows", LW, "start", 14)
        + txt(28, 238, "one pass", 13, MUT, anchor="start") + bold(332, 238, "100,000 steps", 16, LIME, "end", code=True)),
      g("fade", cs_never, txt(28, 270, "every group", 13, MUT, anchor="start") + bold(332, 270, "never finishes", 16, CORAL, "end"))]
figs["Cost"] = "\n".join(ct)

# ---------- Watch out ----------
C = card("Finding each number")
u_check, u_show, u_beside, u_yes, u_no, u_skip = (at(C, "only checks that"), at(C, "show up in"), at(C, "sits beside"),
                                                  at(C, "bug says yes"), at(C, "answer is no"), at(C, "skip unsafe"))
QY = lambda i: 58 + 36 * i
wo = [label(X - 14, 31, "target", LIME, "end", 14), trow(X, 10, TARGET, {0: "hit", 1: "hit", 2: "hit"})]
wo += [trow(X, QY(i), row) for i, row in enumerate(NO_ROWS)]
for n, (i, k) in enumerate(((2, 0), (0, 1), (1, 2))):
    wo.append(g("pop", u_show + 0.3 * n, ring(col_x(X, k), QY(i), CW, 30, LIME, 3)))
wo.append(g("pop", u_beside, g("shake", u_beside + 0.3, one(X, QY(1), 0, 9, "bad"))))
wo.append(g("up", u_yes, bold(16, 262, "bug says: yes", 15, CORAL, "start")))
wo.append(g("up", u_no, bold(344, 262, "truth: no", 15, LIME, "end")))
wo.append(g("fade", u_skip, trow(X, QY(1), NO_ROWS[1], {0: "bad", 1: "off", 2: "off"}) + strike(X, QY(1))))
wo.append(caption("drop unsafe rows, then look", u_skip + 0.3, y=286, fs=15))
figs["WatchOut"] = "\n".join(wo)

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
