"""Generate the lc-jump-game short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-jump-game/figures.py src/components/shorts/figures/lc-jump-game
Timings come from public/shorts/lc-jump-game/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set JG_YAML to read a draft of the YAML from another path.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (can_jump, can_jump_no_check, can_jump_plain, can_jump_table, plain_calls,  # noqa: E402
                      sweep_trace, table_checks, table_trace, worst_calls)

OUT = sys.argv[1]
SLUG = "lc-jump-game"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

YES = [2, 3, 0, 1, 1, 2]
NO = [2, 3, 0, 1, 0, 2]
N = 6
assert can_jump(YES) and can_jump_plain(YES) and can_jump_table(YES)
assert not can_jump(NO) and not can_jump_plain(NO) and not can_jump_table(NO)
PATH = [0, 1, 4, 5]
assert all(1 <= b - a <= YES[a] for a, b in zip(PATH, PATH[1:]))
CALLS = plain_calls(NO)
assert CALLS == [(0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (4, 2), (2, 1)]
_, TSTEPS = table_trace(YES)
SYES, SNO = sweep_trace(YES), sweep_trace(NO)
assert SYES == [(0, 0, 2, None), (1, 2, 4, None), (2, 4, 4, None), (3, 4, 4, None), (4, 4, 5, True)]
assert SNO[-1] == (5, 4, 4, False) and len(SNO) == 6
BAD = [1, 0, 0, 4, 1, 1]
assert can_jump(BAD) is False and can_jump_no_check(BAD) is True
assert worst_calls(12)[0] == 2 ** 10
PLAIN_40 = 2 ** 38
assert f"{PLAIN_40:,}" == "274,877,906,944"
TABLE_10K = table_checks(10_000)
assert TABLE_10K == 49_985_001
STAIR_N = 8
STAIR_NUMS = list(range(STAIR_N - 2, -1, -1)) + [0]
_, STAIR_STEPS = table_trace(STAIR_NUMS)
STAIR = {c: len(looked) for c, looked, _, _ in STAIR_STEPS}
assert [STAIR[c] for c in range(STAIR_N)] == [6, 5, 4, 3, 2, 1, 0, 0]
assert sum(STAIR.values()) == table_checks(STAIR_N)

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("JG_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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
if NARRATED and not os.environ.get("JG_YAML"):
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


KW = {"def", "for", "in", "return", "if", "not", "else", "and"}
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


# ---------- the row of six cells ----------
CW, STEP, X0, RH = 44, 52, 28, 44
assert X0 * 2 + 6 * CW + 5 * (STEP - CW) == 360


def cx(i):
    return X0 + CW / 2 + STEP * i


def cxl(i):
    return X0 + STEP * i


def numrow(nums, y, states=None, fs=17):
    states = states or {}
    return "".join(cell(cxl(i), y, CW, RH, v, states.get(i, "on"), fs) for i, v in enumerate(nums))


def idxrow(y, n=N, d=None, fs=13):
    body = "".join(txt(cx(i), y, str(i), fs, MUT, extra=' font-weight="600"') for i in range(n))
    return g("fade", d, body) if d is not None else body


def hop(i, j, y, color=LIME, badge=True, h=None, w=2.5):
    """A jump arc from cell i to cell j, drawn above a row whose cells start at y."""
    h = h or 12 + 9 * (j - i)
    out = arc(cx(i) + 3, cx(j) - 3, y - 3, h, color, w)
    if badge:
        mx = (cx(i) + cx(j)) / 2
        out += (f'<circle cx="{mx:g}" cy="{y - 3 - h - 1:g}" r="10" fill="{P}" stroke="{color}" stroke-width="2"/>'
                f'<text x="{mx:g}" y="{y - 3 - h + 3.5:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{LW}">{j - i}</text>')
    return out


def tri(x, y, color=LIME):
    return f'<path d="M{x:g} {y:g} L{x - 8:g} {y + 12:g} L{x + 8:g} {y + 12:g} Z" fill="{color}"/>'


def tick(x, y, color=LIME):
    return bold(x, y, "✓" if color == LIME else "✗", 18, color)


figs = {}

# ---------- Cover ----------
Y = 128
figs["Cover"] = "\n".join([
    txt(180, 36, "each number is the longest jump", 14, MUT),
    numrow(YES, Y, {0: "hit", 1: "hit", 4: "hit", 5: "hit"}),
    hop(0, 1, Y, LIME), hop(1, 4, Y, LIME), hop(4, 5, Y, LIME),
    idxrow(Y + RH + 22),
    txt(cx(0), Y + RH + 42, "start", 13, LIME, extra=' font-weight="600"'),
    txt(cx(5), Y + RH + 42, "end", 13, LIME, extra=' font-weight="600"'),
    caption("Reach the last cell: yes", 0.3, y=262, fs=18),
])

# ---------- The problem: one path ----------
C = card("Hop from the first")
t_start, t1, t2, t3, t_yes = at(C, "start on index"), at(C, "hop one"), at(C, "then three"), at(C, "then one"), at(C, "the answer is yes")
Y = 130
q = [txt(180, 36, "each number is the longest jump", 14, MUT, cls="fade", d=0.1),
     numrow(YES, Y),
     g("pop", t_start, cell(cxl(0), Y, CW, RH, YES[0], "hit", 17)),
     idxrow(Y + RH + 22, d=0.2),
     txt(cx(0), Y + RH + 42, "start", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_start),
     flash(hop(0, 1, Y), t1), g("pop", t1 + 0.3, cell(cxl(1), Y, CW, RH, YES[1], "hit", 17)),
     flash(hop(1, 4, Y), t2), g("pop", t2 + 0.3, cell(cxl(4), Y, CW, RH, YES[4], "hit", 17)),
     flash(hop(4, 5, Y), t3), g("pop", t3 + 0.3, cell(cxl(5), Y, CW, RH, YES[5], "hit", 17)),
     txt(cx(5), Y + RH + 42, "end", 13, LIME, extra=' font-weight="600"', cls="fade", d=t3 + 0.3),
     caption("Answer: yes", t_yes, y=262, fs=18)]
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: one cell flips it ----------
C = card("Change one number")
t_zero, t_land, t_stuck, t_none, t_no = at(C, "index four holds"), at(C, "land on index"), at(C, "stuck there"), at(C, "nothing else"), at(C, "the answer is no")
Y = 130
w = [txt(180, 36, "same row, one number changed", 14, MUT, cls="fade", d=0.1),
     numrow(NO, Y, {4: "off"}),
     g("pop", t_zero, cell(cxl(4), Y, CW, RH, 0, "bad", 17)),
     txt(cx(4), Y + RH + 42, "was 1", 13, MUT, cls="fade", d=t_zero + 0.3),
     idxrow(Y + RH + 22, d=0.2),
     flash(hop(3, 4, Y), t_land),
     g("pop", t_stuck, g("shake", t_stuck + 0.4, ring(cxl(4), Y, CW, RH, CORAL))),
     g("pop", t_none, f'<rect x="{cxl(5)}" y="{Y}" width="{CW}" height="{RH}" rx="5" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'
        + bold(cx(5), Y - 12, "✗", 20, CORAL)),
     caption("Answer: no", t_no, y=262, fs=18, color=CORAL)]
figs["NoWay"] = "\n".join(w)

# ---------- The rules ----------
C = card("Up to ten thousand")
r_a, r_b, r_c, r_d = at(C, "ten thousand", nth=2), at(C, "always jump less"), at(C, "dead end"), at(C, "row of one cell")


def rule_row(y, left, line1, line2, d):
    body = (f'<rect x="14" y="{y}" width="332" height="58" rx="12" fill="{P}"/>' + left
            + bold(112, y + 26, line1, 14, LW, "start") + txt(112, y + 46, line2, 13, MUT, anchor="start"))
    return g("up", d, body)


rules = [
    rule_row(10, bold(60, 50, "10,000", 22, LIME, code=True), "cells, at most", "every path is too many", r_a),
    rule_row(76, cell(36, 88, 34, 34, 5, "on", 16) + txt(92, 110, "", 13), "each number: longest jump", "you may always jump less", r_b),
    rule_row(142, cell(36, 154, 34, 34, 0, "bad", 16), "a zero is a dead end", "you cannot jump from it", r_c),
    rule_row(208, cell(36, 220, 34, 34, 4, "hit", 16), "one cell is already there", "so the answer is yes", r_d),
]
figs["Rules"] = "\n".join(rules)

# ---------- Think first: one jump opens a run ----------
C = card("One jump opens")
o_a, o_b, o_c, o_run = at(C, "one two or"), at(C, "two or three"), at(C, "or three cells"), at(C, "opens a run")
Y = 160
oj = [numrow([3, "", "", "", "", ""], Y, {i: "off" for i in range(1, 6)}),
      idxrow(Y + RH + 22, d=0.1),
      g("fade", o_a, hop(0, 1, Y, h=18)), g("pop", o_a + 0.25, cell(cxl(1), Y, CW, RH, "", "hit")),
      g("fade", o_b, hop(0, 2, Y, h=44)), g("pop", o_b + 0.25, cell(cxl(2), Y, CW, RH, "", "hit")),
      g("fade", o_c, hop(0, 3, Y, h=70)), g("pop", o_c + 0.25, cell(cxl(3), Y, CW, RH, "", "hit")),
      g("fade", o_run, f'<rect x="{cxl(1) - 4}" y="{Y + RH + 32}" width="{cxl(3) + CW - cxl(1) + 8}" height="8" rx="4" fill="{LIME}"/>'),
      caption("a run of cells, not one", o_run, y=270)]
# the first cell keeps its number; fix the blank text of the base row
figs["OneJump"] = "\n".join(oj)

# ---------- The obvious way: every try, as a tree ----------
NODES = [(0, None, 195, 40), (1, 0, 120, 100), (2, 1, 45, 160), (3, 1, 120, 160), (4, 3, 120, 220), (4, 1, 195, 160), (2, 0, 270, 100)]
assert [(c, int((y - 40) / 60)) for c, _, _, y in NODES] == CALLS
RN = 16
# a call fails when it is a dead end, or when all its children failed; here every call fails
KIDS = {i: [k for k, n in enumerate(NODES) if n[1] == i] for i in range(len(NODES))}


def tree_edges(upto=None):
    out = []
    for k, (c, par, x, y) in enumerate(NODES):
        if par is None:
            continue
        px, py = NODES[par][2], NODES[par][3]
        out.append((k, f'<line x1="{px}" y1="{py + RN}" x2="{x}" y2="{y - RN}" stroke="{MUT}" stroke-width="2"/>'))
    return out


def tree_node(k, state="on"):
    c, _, x, y = NODES[k]
    fill, ink = {"on": (LW, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<circle cx="{x}" cy="{y}" r="{RN}" fill="{fill}"/>'
            f'<text x="{x}" y="{y + 5.5}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{ink}">{c}</text>')


C = card("Try every jump")
ta, tb = at(C, "stand on a"), at(C, "the answer is yes")
TT = [ta + (tb - ta) * k / (len(NODES) - 1) for k in range(len(NODES))]
fail_at = {}
for k in reversed(range(len(NODES))):
    kids = KIDS[k]
    fail_at[k] = (TT[k] + 0.35) if not kids else max(fail_at[ch] for ch in kids) + 0.35
# the root fails last
tree = []
edges = dict(tree_edges())
for k in range(len(NODES)):
    if k in edges:
        tree.append(g("fade", TT[k] - 0.15, edges[k]))
    tree.append(g("pop", TT[k], tree_node(k, "on")))
    tree.append(g("pop", fail_at[k], tree_node(k, "bad")))
t_noword = at(C, "the no row")
tree.append(txt(180, 262, "each circle is one call, labelled by its index", 13, MUT, cls="fade", d=t_noword))
tree.append(caption("no path reaches index 5", max(fail_at.values()) + 0.2, y=284, color=CORAL, fs=15))
figs["TryAll"] = "\n".join(tree)

# ---------- The cost: repeats ----------
C = card("The same cells are tried")
ra, rb, rc, rd = at(C, "index two is"), at(C, "so is index four"), at(C, "calls double"), at(C, "forty cells")
rp = []
for k, e in tree_edges():
    rp.append(e)
dup2, dup4 = [k for k, n in enumerate(NODES) if n[0] == 2], [k for k, n in enumerate(NODES) if n[0] == 4]
assert len(dup2) == 2 and len(dup4) == 2
for k in range(len(NODES)):
    st = "on" if k in dup2 + dup4 else "off"
    rp.append(tree_node(k, st))
for k in dup2:
    c, _, x, y = NODES[k]
    rp.append(g("pop", ra, f'<circle cx="{x}" cy="{y}" r="{RN + 5}" fill="none" stroke="{CORAL}" stroke-width="3"/>'))
for k in dup4:
    c, _, x, y = NODES[k]
    rp.append(g("pop", rb, f'<circle cx="{x}" cy="{y}" r="{RN + 5}" fill="none" stroke="{LIME}" stroke-width="3"/>'))
rp.append(g("fade", ra, bold(45, 196, "2 twice", 14, CORAL)))
rp.append(g("fade", rb, bold(195, 196, "4 twice", 14, LIME)))
rp.append(g("fade", rc, f'<rect x="14" y="248" width="332" height="44" rx="12" fill="{P}"/>'
            + txt(180, 265, "a row of 40 cells can need", 13, MUT)))
rp.append(g("pop", rd, bold(180, 285, f"{PLAIN_40:,} calls", 17, CORAL, code=True)))
figs["Repeats"] = "\n".join(rp)

# ---------- A better rung: the table, from the right ----------
C = card("Work from the right")
tw_last, tw4, tw3, tw2, tw1, tw0 = (at(C, "the last cell is good"), at(C, "index four reaches"), at(C, "index three reaches"),
                                     at(C, "index two holds"), at(C, "index one reaches"), at(C, "index zero reaches"))
Y = 150
tw = [txt(180, 36, "good: you can finish from here", 14, MUT, cls="fade", d=0.1),
      numrow(YES, Y),
      idxrow(Y + RH + 22, d=0.2),
      g("pop", tw_last, cell(cxl(5), Y, CW, RH, YES[5], "hit", 17))]
good, steps = table_trace(YES)
times = {4: tw4, 3: tw3, 2: tw2, 1: tw1, 0: tw0}
for i, looked, hit, ok in steps[1:]:
    t = times[i]
    for j in looked:
        tw.append(flash(hop(i, j, Y, LIME if good[j] else CORAL, badge=False), t, t + 1.4))
    st = "hit" if ok else "bad"
    tw.append(g("pop", t + 0.35, g("shake", t + 0.9, cell(cxl(i), Y, CW, RH, YES[i], st, 17)) if not ok else cell(cxl(i), Y, CW, RH, YES[i], st, 17)))
tw.append(caption("index 0 is good: yes", tw0 + 1.0, y=270, fs=18))
figs["TableWalk"] = "\n".join(tw)


# ---------- The cost: every cell scans its reach ----------
C = card("Better, but every cell")
sc_a, sc_b, sc_c, sc_d, sc_e, sc_f = (at(C, "each cell scans"), at(C, "the first cell"), at(C, "the next nearly"),
                                      at(C, "and so on"), at(C, "for ten thousand"), at(C, "repeat what"))
tc = [txt(180, 26, "looks per cell, in a long row", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for i in range(STAIR_N):
    y = 44 + 24 * i
    t = [sc_a, sc_b, sc_c, sc_d, sc_d + 0.15, sc_d + 0.3, sc_d + 0.45, sc_d + 0.6][i]
    tc.append(txt(16, y + 13, f"cell {i}", 13, MUT, anchor="start", cls="fade", d=0.2))
    if STAIR[i]:
        tc.append(f'<rect class="grow" style="--d:{t:.2f}s" x="70" y="{y}" width="{40 * STAIR[i]}" height="17" rx="4" fill="{CORAL}"/>')
    tc.append(txt(70 + 40 * STAIR[i] + 8, y + 13, str(STAIR[i]), 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t + 1.0))
tc.append(g("up", sc_e, f'<rect x="14" y="238" width="332" height="52" rx="12" fill="{P}"/>'
            + txt(180, 258, "10,000 cells, every cell reaching far", 13, MUT)
            + bold(180, 280, f"{TABLE_10K:,} looks", 17, CORAL, code=True)))
figs["TableCost"] = "\n".join(tc)

# ---------- The key idea ----------
C = card("Keep one number")
k_walk, k_work, k_keep, k_greedy = at(C, "walk left to right"), at(C, "work out"), at(C, "keep the biggest"), at(C, "greedy pattern")
Y = 138
kn = [numrow(YES, Y), idxrow(Y + RH + 31, d=0.2),
      g("fade", k_walk, walk(tri(cx(1), Y + RH + 4), [(k_keep, -STEP)])),
      flash(hop(0, 2, Y), k_work, k_keep),
      g("fade", k_keep, hop(1, 4, Y)),
      f'<rect class="grow" style="--d:{k_work:.2f}s" x="{cxl(0)}" y="{Y + RH + 38}" width="{cxl(2) + CW - cxl(0)}" height="14" rx="4" fill="{LIME}"/>',
      f'<rect class="grow" style="--d:{k_keep:.2f}s" x="{cxl(2) + CW}" y="{Y + RH + 38}" width="{cxl(4) - cxl(2)}" height="14" rx="4" fill="{LIME}"/>',
      swap_text(180, Y + RH + 82, ["", "far = 2", "far = 4"], [0.3, k_work + 0.3, k_keep + 0.3], fs=20, fill=LW, final_fill=LIME),
      g("pop", k_greedy, f'<rect x="40" y="12" width="280" height="34" rx="17" fill="{LIME}"/>'
        + bold(180, 35, "Greedy · Coding Patterns, Part 22", 14, G))]
figs["ReachNumber"] = "\n".join(kn)

# ---------- Why it works: no gaps ----------
C = card("Everything up to")
n_less, n_four, n_gaps, n_past = at(C, "always jump less"), at(C, "on index four"), at(C, "has no gaps"), at(C, "nothing past it")
Y = 130
ng = [numrow(YES, Y), idxrow(Y + RH + 22, d=0.2)]
for k, j in enumerate((2, 3, 4)):
    ng.append(g("fade", n_less + 0.25 * k, arc(cx(1) + 3, cx(j) - 3, Y - 3, 12 + 9 * (j - 1), LIME, 2.2)))
for k, j in enumerate(range(0, 5)):
    ng.append(g("pop", n_four + 0.2 * k, bold(cx(j), Y + RH + 46, "✓", 18, LIME)))
ng.append(f'<rect class="grow" style="--d:{n_gaps:.2f}s" x="{cxl(0)}" y="{Y + RH + 58}" width="{cxl(4) + CW - cxl(0)}" height="14" rx="4" fill="{LIME}"/>')
ng.append(g("fade", n_gaps + 0.4, txt(cx(2), Y + RH + 92, "every cell here is open", 14, LIME, extra=' font-weight="600"')))
ng.append(g("pop", n_past, g("shake", n_past + 0.2, bold(cx(5), Y + RH + 46, "✗", 18, CORAL))))
ng.append(g("fade", n_past, txt(cx(5), Y + RH + 70, "out", 13, CORAL, extra=' font-weight="600"')))
figs["NoGaps"] = "\n".join(ng)


# ---------- The walks ----------
def sweep(C, nums, trace, ends_stuck, marks):
    """marks: dict with the narration times. Builds one sweep figure."""
    Y = 130
    n = len(nums)
    far_final = trace[-1][2]
    panel = (f'<rect x="14" y="10" width="332" height="54" rx="12" fill="{P}"/>'
             + txt(28, 30, "far", 13, MUT, anchor="start", extra=' font-weight="600"'))
    out = [panel, numrow(nums, Y), idxrow(Y + RH + 31, d=0.2)]
    # far number and formula
    out.append(swap_text(28, 56, marks["far_vals"], marks["far_times"], fs=24, fill=LIME, anchor="start"))
    out.append(swap_text(332, 44, marks["f_vals"], marks["f_times"], fs=14, fill=LW, anchor="end", final_fill=marks.get("f_final")))
    # reach bar, one segment per growth
    by = Y + RH + 42
    out.append(g("fade", 0.3, f'<rect x="{cxl(0)}" y="{by}" width="{CW}" height="14" rx="4" fill="{LIME}"/>'))
    for (x0, x1, t) in marks["segs"]:
        out.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{x0}" y="{by}" width="{x1 - x0}" height="14" rx="4" fill="{LIME}"/>')
    out.append(txt(cxl(0), by + 31, "cells you can land on", 13, MUT, anchor="start", cls="fade", d=0.4))
    # arcs
    for (i, j, t0, t1) in marks["arcs"]:
        out.append(flash(hop(i, j, Y, LIME, badge=False), t0, t1))
    # pointer
    hops = [(t, -STEP) for t in marks["ptr"][1:]]
    out.append(g("fade", marks["ptr"][0], walk(tri(cx(len(marks["ptr"]) - 1), Y + RH + 4), hops)))
    return out


# yes
C = card("Walk once")
y0, ya = at(C, "index zero holds"), at(C, "so reach becomes")
y1, yb, yb2 = at(C, "index one holds"), at(C, "one plus three"), at(C, "so reach is four")
y2, ync = at(C, "index two holds"), at(C, "no change")
y3 = at(C, "index three gives")
y4, y4b = at(C, "index four gives"), at(C, "index four gives five", 3)
y_last, y_yes = at(C, "five is the last"), at(C, "the answer is yes")
assert y0 < ya < y1 < yb < yb2 < y2 < ync < y3 < y4 < y4b < y_last < y_yes, (y0, ya, y1, yb, yb2, y2, ync, y3, y4, y4b, y_last, y_yes)
cl = lambda i: cxl(i) + CW
marks = dict(
    far_vals=["0", "2", "4", "5"], far_times=[0.3, ya, yb2, y4b],
    f_vals=["", "max(0, 0 + 2) = 2", "max(2, 1 + 3) = 4", "max(4, 2 + 0) = 4", "max(4, 3 + 1) = 4", "max(4, 4 + 1) = 5"],
    f_times=[0.3, ya, yb, ync, y3 + 0.2, y4],
    segs=[(cl(0), cl(2), ya), (cl(2), cl(4), yb2), (cl(4), cl(5), y4b)],
    arcs=[(0, 2, ya, y1), (1, 4, yb, y2), (3, 4, y3 + 0.2, y4), (4, 5, y4, y_last + 0.6)],
    ptr=[y0, y1, y2, y3, y4],
)
sy = sweep(C, YES, SYES, False, marks)
sy.append(g("pop", y_last, ring(cxl(5), 130, CW, RH, LIME)))
sy.append(caption("reach 5 is the last cell: yes", y_yes, y=282, fs=16))
figs["SweepYes"] = "\n".join(sy)

# no
C = card("A cell past")
n_far2, n_s1, n_far4, n_s2 = at(C, "grows to two"), at(C, "then four"), at(C, "then four", 1), at(C, "stays at four")
n_s3 = n_s2 + 0.7
n_s4, n_s5, n_past_r, n_no = at(C, "index four holds"), at(C, "next is index five"), at(C, "past the reach", nth=2), at(C, "the answer is no")
assert n_far2 < n_s1 < n_s2 < n_s3 < n_s4 < n_s5 < n_past_r < n_no, (n_far2, n_s1, n_s2, n_s3, n_s4, n_s5, n_past_r, n_no)
marks = dict(
    far_vals=["0", "2", "4"], far_times=[0.3, n_far2, n_s1 + 0.2],
    f_vals=["", "max(0, 0 + 2) = 2", "max(2, 1 + 3) = 4", "max(4, 2 + 0) = 4", "max(4, 3 + 1) = 4", "max(4, 4 + 0) = 4", "5 > 4: stuck"],
    f_times=[0.3, n_far2, n_s1 + 0.2, n_s2, n_s3, n_s4, n_s5 + 0.4], f_final=CORAL,
    segs=[(cl(0), cl(2), n_far2), (cl(2), cl(4), n_s1 + 0.2)],
    arcs=[(0, 2, n_far2, n_s1), (1, 4, n_s1 + 0.2, n_s2), (3, 4, n_s3, n_s4)],
    ptr=[0.4, n_s1, n_s2, n_s3, n_s4, n_s5],
)
sn = sweep(C, NO, SNO, True, marks)
sn.append(g("pop", n_past_r, ring(cxl(5), 130, CW, RH, CORAL)))
sn.append(g("pop", n_past_r + 0.3, bold(cx(5), 118, "✗", 20, CORAL)))
sn.append(caption("index 5 is out of reach: no", n_no, y=282, fs=16, color=CORAL))
figs["SweepNo"] = "\n".join(sn)

# ---------- The code ----------
code_lines = source_lines("can_jump")
figs["Code"] = (code_window(code_lines, y0=14, hl=(3, 5)) + "\n"
                + caption("can_jump([2, 3, 0, 1, 1, 2]) returns True", 2.2, y=262, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From billions")
cs_plain, cs_table, cs_sweep = at(C, "trying every jump"), at(C, "the table needs"), at(C, "the sweep visits")


def bar_w(v):
    return max(3, round(328 * v / TABLE_10K))


cost = [txt(180, 24, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
        txt(16, 54, "trying every jump, just 40 cells", 13, MUT, anchor="start", cls="fade", d=cs_plain),
        g("pop", cs_plain + 0.2, bold(16, 82, f"{PLAIN_40:,} calls", 20, CORAL, "start", code=True)),
        txt(16, 100, "too big to draw", 13, MUT, anchor="start", cls="fade", d=cs_plain + 0.6),
        txt(16, 132, "the table, 10,000 cells", 13, MUT, anchor="start", cls="fade", d=cs_table),
        f'<rect class="grow" style="--d:{cs_table + 0.1:.2f}s" x="16" y="140" width="328" height="22" rx="5" fill="{CORAL}"/>',
        txt(344, 182, f"{TABLE_10K:,} looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_table + 0.9),
        txt(16, 214, "the sweep, 10,000 cells", 13, MUT, anchor="start", cls="fade", d=cs_sweep),
        f'<rect class="grow" style="--d:{cs_sweep + 0.1:.2f}s" x="16" y="222" width="{bar_w(10_000)}" height="22" rx="1.5" fill="{LIME}"/>',
        txt(28, 262, "10,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_sweep + 0.3),
        caption("Tiny bars are drawn at least 3 px wide.", cs_sweep + 1.5, y=284, color=MUT, fs=13)]
figs["Cost"] = "\n".join(cost)

# ---------- Watch out ----------
C = card("Skip the stuck")
w_three, w_yes, w_none, w_check = at(C, "index three holds"), at(C, "it says yes", nth=2), at(C, "nothing can land"), at(C, "check first")
Y = 120
cf = [txt(180, 30, "no check: the row is read like this", 13, MUT, cls="fade", d=0.1),
      numrow(BAD, Y), idxrow(Y + RH + 22, d=0.2),
      g("fade", w_three, arc(cx(3) + 3, 346, Y - 3, 48, CORAL, 2.5)),
      g("fade", w_three + 0.2, bold(262, Y - 3 - 48 - 8, "3 + 4 = 7", 14, CORAL, code=True)),
      g("up", w_yes, bold(180, 252, "no check says: yes (wrong)", 15, CORAL)),
      f'<rect class="grow" style="--d:{w_none:.2f}s" x="{cxl(0)}" y="{Y + RH + 34}" width="{cxl(1) + CW - cxl(0)}" height="12" rx="4" fill="{LIME}"/>',
      g("pop", w_none + 0.3, ring(cxl(2), Y, CW, RH, CORAL)),
      g("fade", w_none + 0.3, txt(cx(2), Y + RH + 62, "nothing lands here", 13, CORAL, extra=' font-weight="600"')),
      caption("with the check: no (right)", w_check, y=278, fs=16)]
figs["CheckFirst"] = "\n".join(cf)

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
