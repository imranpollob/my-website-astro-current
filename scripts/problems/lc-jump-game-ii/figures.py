"""Generate the lc-jump-game-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-jump-game-ii/figures.py src/components/shorts/figures/lc-jump-game-ii
Timings come from public/shorts/lc-jump-game-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set JG2_YAML to read a draft of the YAML from another path.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (jump, jump_past_end, jump_path, jump_plain, jump_table, longest_jumps, plain_calls,  # noqa: E402
                      sweep_trace, table_looks, table_trace, worst_calls)

OUT = sys.argv[1]
SLUG = "lc-jump-game-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the examples, checked against the tested code ----------
MAIN = [3, 2, 4, 1, 1, 3, 1, 2]
TREE = [2, 2, 1, 3]
BUG = [3, 1, 1, 1]
N = len(MAIN)
assert jump(MAIN) == jump_table(MAIN) == jump_plain(MAIN) == 3
SLOW, FAST, LONG = [0, 1, 3, 4, 5, 7], [0, 2, 5, 7], longest_jumps(MAIN)
assert all(1 <= b - a <= MAIN[a] for p in (SLOW, FAST, LONG) for a, b in zip(p, p[1:]))
assert [b - a for a, b in zip(SLOW, SLOW[1:])] == [1, 2, 1, 1, 2] and LONG == [0, 3, 4, 5, 7]
assert jump_path(MAIN) == FAST
CALLS = plain_calls(TREE)
assert [c for c, _, _ in CALLS] == [0, 1, 2, 3, 3, 2, 3]
BEST, TSTEPS = table_trace(MAIN)
assert BEST == [3, 3, 2, 3, 2, 1, 1, 0]
SWEEP = sweep_trace(MAIN)
assert SWEEP == [(0, 3, 1, 3), (1, 3, 1, 3), (2, 6, 1, 3), (3, 6, 2, 6), (4, 6, 2, 6), (5, 8, 2, 6), (6, 8, 3, 8)]
assert jump(BUG) == 1 and jump_past_end(BUG) == 2
assert worst_calls(12) == 2 ** 11
PLAIN_40 = 2 ** 39
assert f"{PLAIN_40:,}" == "549,755,813,888"
TABLE_10K = table_looks([1000] * 10_000)
assert TABLE_10K == 9_499_500
STEPS_10K = len(sweep_trace([1000] * 10_000))
assert STEPS_10K == 9_999
# the runs: cells first reached with 0, 1, 2 and 3 jumps
RUNS = [(0, 0), (1, 3), (4, 6), (7, 7)]
for k, (a, b) in enumerate(RUNS):
    for i in range(a, b + 1):
        assert jump(MAIN[:i + 1]) == k, (i, k)

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("JG2_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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
if NARRATED and not os.environ.get("JG2_YAML"):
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


# ---------- the row of eight cells ----------
CW, STEP, X0, RH = 36, 42, 15, 40
assert X0 * 2 + N * CW + (N - 1) * (STEP - CW) == 360


def cx(i):
    return X0 + CW / 2 + STEP * i


def cxl(i):
    return X0 + STEP * i


def numrow(nums, y, states=None, fs=17):
    states = states or {}
    return "".join(cell(cxl(i), y, CW, RH, v, states.get(i, "on"), fs) for i, v in enumerate(nums))


def hit(i, y, v=None, state="hit", fs=17):
    return cell(cxl(i), y, CW, RH, MAIN[i] if v is None else v, state, fs)


def idxrow(y, n=N, d=None, fs=13):
    body = "".join(txt(cx(i), y, str(i), fs, MUT, extra=' font-weight="600"') for i in range(n))
    return g("fade", d, body) if d is not None else body


def hop(i, j, y, color=LIME, badge=True, h=None, w=2.5):
    """A jump arc from cell i to cell j, drawn above a row whose cells start at y."""
    h = h or 10 + 9 * (j - i)
    out = arc(cx(i) + 3, cx(j) - 3, y - 3, h, color, w)
    if badge:
        mx = (cx(i) + cx(j)) / 2
        out += (f'<circle cx="{mx:g}" cy="{y - 3 - h - 1:g}" r="10" fill="{P}" stroke="{color}" stroke-width="2"/>'
                f'<text x="{mx:g}" y="{y - 3 - h + 3.5:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{LW}">{j - i}</text>')
    return out


def tri(x, y, color=LIME):
    return f'<path d="M{x:g} {y:g} L{x - 8:g} {y + 12:g} L{x + 8:g} {y + 12:g} Z" fill="{color}"/>'


def band(a, b, y, color, h=14):
    return f'<rect x="{cxl(a):g}" y="{y}" width="{cxl(b) + CW - cxl(a):g}" height="{h}" rx="5" fill="{color}"/>'


def ends(row_y, d=0.2):
    return (g("fade", d, txt(cx(0), row_y + RH + 40, "start", 13, LIME, extra=' font-weight="600"')
              + txt(cx(N - 1), row_y + RH + 40, "end", 13, LIME, extra=' font-weight="600"')))


RUN_COL = [MUT, LIME, LW, LIME]
figs = {}

# ---------- Cover ----------
Y = 128
figs["Cover"] = "\n".join(
    [txt(180, 36, "each number is the longest jump", 14, MUT), numrow(MAIN, Y, {i: "hit" for i in FAST})]
    + [hop(a, b, Y) for a, b in zip(FAST, FAST[1:])]
    + [idxrow(Y + RH + 20), ends(Y), caption("Fewest jumps to the end: 3", 0.3, y=262, fs=18)])

# ---------- The problem: two ways across ----------
C = card("Cross the row")
q_start = at(C, "start on the first")
q_slow = [at(C, "hops one two", 1), at(C, "hops one two", 2), at(C, "one one and", 0), at(C, "one one and", 1), at(C, "and two cells", 1)]
q_five, q_fast = at(C, "which is five"), at(C, "another way needs")
q_three = at(C, "only three")
assert q_start < q_slow[0] and q_slow == sorted(q_slow) and q_slow[-1] < q_fast < q_three
Y = 130
q = [txt(180, 26, "each number is the longest jump", 14, MUT, cls="fade", d=0.1),
     numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2), g("pop", q_start, hit(0, Y))]
slow_hops = []
for (a, b), t in zip(zip(SLOW, SLOW[1:]), q_slow):
    slow_hops.append(g("fade", t, hop(a, b, Y, LW)))
q.append(g("out", q_fast, "".join(slow_hops)))
count_t = q_slow
q.append(g("out", q_fast, swap_text(180, 54, [f"jumps: {k}" for k in range(1, 6)], count_t, fs=20, fill=LW)))
t3 = [q_fast + 0.3, q_fast + 0.9, max(q_fast + 1.5, q_three)]
for (a, b), t in zip(zip(FAST, FAST[1:]), t3):
    q.append(g("fade", t, hop(a, b, Y)))
    q.append(g("pop", t + 0.2, hit(b, Y)))
q.append(swap_text(180, 54, [f"jumps: {k}" for k in range(1, 4)], t3, fs=20, fill=LIME))
q.append(caption("five jumps works, three is fewer", t3[-1] + 0.5, y=262, fs=16))
figs["TheQuestion"] = "\n".join(q)

# ---------- The rules ----------
C = card("The end can always")
r_a, r_b, r_c, r_d = at(C, "ten thousand cells"), at(C, "always reachable"), at(C, "a zero"), at(C, "only one cell")


def rule_row(y, left, line1, line2, d):
    body = (f'<rect x="14" y="{y}" width="332" height="62" rx="12" fill="{P}"/>' + left
            + bold(122, y + 27, line1, 14, LW, "start") + txt(122, y + 48, line2, 13, MUT, anchor="start"))
    return g("up", d, body)


figs["Rules"] = "\n".join([
    rule_row(12, bold(64, 50, "10,000", 22, LIME, code=True), "cells, at most", "each number: 0 to 1,000", r_a),
    rule_row(84, bold(64, 124, "✓", 30, LIME), "the end is reachable", "never a no answer", r_b),
    rule_row(156, cell(47, 170, 34, 34, 0, "bad", 16), "a zero is a dead end", "you cannot jump from it", r_c),
    rule_row(228, cell(47, 242, 34, 34, 7, "hit", 16), "one cell: you are there", "so zero jumps", r_d),
])

# ---------- Think first: the longest jump ----------
C = card("Is the longest jump")
lt = [at(C, "land on index", 0), at(C, "then one step", 0), at(C, "one more to", 0), at(C, "a last jump", 0)]
l_say, l_four = at(C, "say you always"), at(C, "that is four")
l_three = at(C, "three were enough")
assert l_say < lt[0] and lt == sorted(lt) and lt[-1] < l_four < l_three
Y = 130
lj = [txt(180, 26, "always jump as far as you can", 14, MUT, cls="fade", d=l_say),
      numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2), ends(Y), g("pop", l_say + 0.2, hit(0, Y))]
for (a, b), t in zip(zip(LONG, LONG[1:]), lt):
    lj.append(g("fade", t, hop(a, b, Y, CORAL)))
    lj.append(g("pop", t + 0.25, hit(b, Y, state="bad")))
lj.append(swap_text(180, 54, [f"jumps: {k}" for k in range(1, 5)], lt, fs=20, fill=CORAL))
lj.append(g("fade", l_four, bold(180, 250, "longest first: 4 jumps", 16, CORAL)))
lj.append(caption("but 3 jumps were enough", l_three, y=276, fs=16))
figs["LongestTrap"] = "\n".join(lj)

# ---------- Think first: which landing ----------
C = card("What makes one")
la, lb, lc_ = at(C, "one two or", 0), at(C, "one two or", 1), at(C, "or three", 1)
l_after, l_look = at(C, "after you land"), at(C, "look at each")
Y = 140
lc = [numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2), g("pop", 0.3, hit(0, Y))]
for j, t, h in zip((1, 2, 3), (la, lb, lc_), (20, 44, 68)):
    lc.append(g("fade", t, hop(0, j, Y, h=h, badge=False)))
    lc.append(g("pop", t + 0.25, hit(j, Y, state="panel")))
    lc.append(g("pop", t + 0.25, ring(cxl(j), Y, CW, RH, LIME)))
    lc.append(g("pop", l_after + 0.25 * (j - 1), bold(cx(j), Y + RH + 46, "?", 22, LIME)))
lc.append(caption("Which landing would you pick?", l_look, y=270, fs=17))
figs["LandingChoice"] = "\n".join(lc)


# ---------- The obvious way: every try, as a tree ----------
def tree(pos, state=None):
    """pos: (x, y) per call, in call order. Returns (edges, nodes) as SVG strings."""
    R = 16
    edges, nodes = [], []
    for k, (c, par, _) in enumerate(CALLS):
        x, y = pos[k]
        if par is None:
            edges.append("")
        else:
            px, py = pos[par]
            dx, dy = x - px, y - py
            ln = math.hypot(dx, dy)
            edges.append(f'<line x1="{px + dx / ln * R:.1f}" y1="{py + dy / ln * R:.1f}" x2="{x - dx / ln * R:.1f}" y2="{y - dy / ln * R:.1f}" stroke="{MUT}" stroke-width="2"/>')
        fill, ink = (state or {}).get(k, (LW, G))
        nodes.append(f'<circle cx="{x}" cy="{y}" r="{R}" fill="{fill}"/>'
                     f'<text x="{x}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{ink}">{c}</text>')
    return edges, nodes


def tree_pos(y0, gap):
    xy = [(180, 0), (90, 1), (50, 2), (50, 3), (140, 2), (270, 1), (270, 2)]
    return [(x, y0 + gap * lv) for x, lv in xy]


# the row the tree is built from
def small_row(y, d):
    body = "".join(cell(222 + 34 * i, y, 30, 28, v, "on", 14) + txt(222 + 34 * i + 15, y + 42, str(i), 12, MUT) for i, v in enumerate(TREE))
    return g("fade", d, body)


C = card("Try every jump")
ta, tfrom, tlast, tother = at(C, "take a short"), at(C, "from a cell"), at(C, "the last cell"), at(C, "every other cell")
pos = tree_pos(70, 62)
edges, nodes = tree(pos)
# calls appear in order while the narration describes trying the jumps
TT = [tfrom + (tlast - tfrom - 0.4) * k / (len(CALLS) - 1) for k in range(len(CALLS))]
assert ta < tfrom < tlast < tother
tr = [small_row(8, ta)]
for k in range(len(CALLS)):
    if edges[k]:
        tr.append(g("fade", TT[k] - 0.15, edges[k]))
    tr.append(g("pop", TT[k], nodes[k]))


def badge(k, val, color=LIME, ink=G):
    x, y = pos[k]
    return (f'<circle cx="{x + 22}" cy="{y - 8}" r="10" fill="{color}"/>'
            f'<text x="{x + 22}" y="{y - 3.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{val}</text>')


leaves = [k for k in range(len(CALLS)) if CALLS[k][0] == len(TREE) - 1]
for n_, k in enumerate(leaves):
    tr.append(g("pop", tlast + 0.3 + 0.2 * n_, badge(k, CALLS[k][2])))
# inner calls get their answer after all their children have one
inner = sorted((k for k in range(len(CALLS)) if k not in leaves), key=lambda k: (-pos[k][1], k))
for n_, k in enumerate(inner):
    tr.append(g("pop", tother + 0.4 + 0.5 * n_, badge(k, CALLS[k][2])))
assert inner[-1] == 0
tr.append(g("fade", TT[0], txt(16, 24, "circle: a cell", 13, MUT, anchor="start")))
tr.append(g("fade", tlast + 0.3, txt(16, 44, "green: jumps to end", 13, LIME, anchor="start")))
tr.append(caption("from cell 0: 2 jumps", tother + 0.4 + 0.5 * len(inner), y=288, fs=15))
figs["TryAll"] = "\n".join(tr)

# ---------- The cost: repeats ----------
C = card("The same cell is solved")
ra, rb, rc, rd = at(C, "index two was"), at(C, "index three was"), at(C, "each extra cell"), at(C, "with forty cells")
r_bil = at(C, "over five hundred")
pos = tree_pos(30, 54)
dup2 = [k for k, c in enumerate(CALLS) if c[0] == 2]
dup3 = [k for k, c in enumerate(CALLS) if c[0] == 3]
assert len(dup2) == 2 and len(dup3) == 3
edges, nodes = tree(pos, {k: (MID, MUT) for k in range(len(CALLS)) if k not in dup2 + dup3})
rp = [e for e in edges if e] + nodes
for t, ks, col in ((ra, dup2, CORAL), (rb, dup3, LIME)):
    for k in ks:
        x, y = pos[k]
        rp.append(g("pop", t, f'<circle cx="{x}" cy="{y}" r="21" fill="none" stroke="{col}" stroke-width="3"/>'))
rp.append(g("fade", ra, bold(344, 40, "cell 2: twice", 14, CORAL, "end")))
rp.append(g("fade", rb, bold(344, 62, "cell 3: 3 times", 14, LIME, "end")))
rp.append(g("up", rd, f'<rect x="14" y="220" width="332" height="72" rx="12" fill="{P}"/>'
            + txt(180, 242, "40 cells, every jump reaching the end", 13, MUT)))
rp.append(g("pop", r_bil, bold(180, 274, f"{PLAIN_40:,} calls", 20, CORAL, code=True)))
figs["Repeats"] = "\n".join(rp)

# ---------- A better rung: the table, from the right ----------
C = card("Work from the right")
T = {7: at(C, "index seven is"), 6: at(C, "index six needs"), 5: at(C, "so does five", 2), 4: at(C, "index four needs"),
     3: at(C, "index three needs"), 2: at(C, "index two can"), 1: at(C, "index one needs"), 0: at(C, "index zero can")}
t_ans = at(C, "the answer is three")
assert [T[i] for i in range(7, -1, -1)] == sorted(T.values()) and T[0] < t_ans
Y, BY = 100, 190
tw = [txt(180, 22, "fewest jumps from each cell to the end", 14, MUT, cls="fade", d=0.1),
      numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2),
      "".join(cell(cxl(i), BY, CW, RH, "", "panel") for i in range(N)),
      txt(16, BY + RH + 22, "saved answers", 13, MUT, anchor="start", cls="fade", d=0.3)]
order = [i for i, _, _ in TSTEPS]
for k, (i, looked, val) in enumerate(TSTEPS):
    t = T[i]
    t_next = T[order[k + 1]] - 0.05 if k + 1 < len(order) else t_ans
    if looked:
        best_j = min(looked, key=lambda j: (BEST[j], -j))
        arcs = "".join(arc(cx(i) + 3, cx(j) - 3, Y - 3, 8 + 9 * (j - i), LIME if j == best_j else MID, 2.5) for j in looked)
        tw.append(flash(arcs, t, t_next))
        tw.append(flash(ring(cxl(best_j), BY, CW, RH, LIME), t + 0.3, t_next))
    tw.append(flash(ring(cxl(i), Y, CW, RH, LIME), t, t_next))
    tw.append(g("pop", t + 0.45, cell(cxl(i), BY, CW, RH, val, "hit" if i == 0 else "on", 17)))
tw.append(caption("index 0: 3 jumps", t_ans, y=276, fs=18))
figs["TableWalk"] = "\n".join(tw)

# ---------- The cost: every cell scans its reach ----------
C = card("Better, but every cell")
sc_a, sc_b, sc_c, sc_d = at(C, "each cell looks"), at(C, "with ten thousand"), at(C, "about nine and"), at(C, "neighbours look")
assert sc_a < sc_b < sc_c < sc_d
tc = [txt(180, 24, "the cells each one looks at", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for i in range(6):
    y = 40 + 27 * i
    t = sc_a + 0.35 * i
    x = 74 + 18 * i
    tc.append(txt(16, y + 14, f"cell {i}", 13, MUT, anchor="start", cls="fade", d=t))
    tc.append(f'<circle class="pop" style="--d:{t:.2f}s" cx="{x}" cy="{y + 9}" r="7" fill="{LW}"/>')
    tc.append(f'<rect class="grow" style="--d:{t + 0.15:.2f}s" x="{x + 11}" y="{y}" width="165" height="18" rx="5" fill="{CORAL}"/>')
# the part every one of those six looks at again
x_lo, x_hi = 74 + 18 * 5 + 11, 74 + 11 + 165
assert x_lo < x_hi
tc.append(g("fade", sc_d, f'<rect x="{x_lo}" y="36" width="{x_hi - x_lo}" height="163" rx="6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + txt((x_lo + x_hi) / 2, 217, "looked at 6 times", 13, LW, extra=' font-weight="600"')))
tc.append(g("up", sc_b, f'<rect x="14" y="228" width="332" height="62" rx="12" fill="{P}"/>'
            + txt(180, 250, "10,000 cells, each reaching 1,000 ahead", 13, MUT)))
tc.append(g("pop", sc_c, bold(180, 278, f"{TABLE_10K:,} looks", 19, CORAL, code=True)))
figs["TableCost"] = "\n".join(tc)

# ---------- The key idea: runs ----------
C = card("Count runs")
k_one, k_two, k_count, k_ends, k_greedy = (at(C, "one jump away"), at(C, "two jumps away"), at(C, "so count runs"),
                                           at(C, "each run ends"), at(C, "greedy pattern"))
assert k_one < k_two < k_count < k_ends < k_greedy
Y = 140
kr = [numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2)]
BY = Y + RH + 30
labels = ["0 jumps", "1 jump", "2 jumps", "3 jumps"]
for k, ((a, b), t) in enumerate(zip(RUNS, [0.3, k_one, k_two, k_count])):
    kr.append(g("fade", t, band(a, b, BY, RUN_COL[k])))
    lx = min(max((cxl(a) + cxl(b) + CW) / 2, 36), 326)
    kr.append(g("fade", t + 0.2, txt(lx, BY + 34 + (0 if k != 0 else 0), labels[k], 13, RUN_COL[k], extra=' font-weight="600"')))
for n_, (a, b) in enumerate([(0, 3), (2, 6), (5, 7)]):
    kr.append(g("fade", k_ends + 0.55 * n_, hop(a, b, Y, LIME, badge=False, h=14 + 9 * (b - a))))
kr.append(g("pop", k_greedy, f'<rect x="40" y="10" width="280" height="34" rx="17" fill="{LIME}"/>'
            + bold(180, 33, "Greedy · Coding Patterns, Part 22", 14, G)))
kr.append(caption("the last cell is in run 3", k_greedy + 1.2, y=282, fs=16))
figs["CountRuns"] = "\n".join(kr)

# ---------- Why it works ----------
C = card("One run fixes")
n_less, n_side, n_next, n_ends, n_path = (at(C, "always jump less"), at(C, "side by side"), at(C, "the next run is"),
                                          at(C, "it ends at"), at(C, "no path can"))
assert n_less < n_side < n_next < n_ends < n_path
Y = 120
BY = Y + RH + 30
ng = [numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2),
      txt(16, 24, "fewest jumps to get to each cell", 13, MUT, anchor="start", cls="fade", d=n_less)]
counts = [jump(MAIN[:i + 1]) for i in range(N)]
assert counts == [0, 1, 1, 1, 2, 2, 2, 3]
for i, c_ in enumerate(counts):
    ng.append(g("pop", n_less + 0.15 * i, cell(cxl(i), BY, CW, 26, c_, "panel", 14)))
ng.append(g("fade", n_side, f'<rect x="{cxl(1) - 3}" y="{BY - 3}" width="{cxl(3) + CW - cxl(1) + 6}" height="32" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
for n_, (a, b) in enumerate([(1, 3), (2, 6), (3, 4)]):
    ng.append(g("fade", n_next + 0.5 * n_, hop(a, b, Y, LIME if b == 6 else MUT, badge=False, h=10 + 10 * (b - a))))
for n_, (i, s) in enumerate(((1, "1+2=3"), (2, "2+4=6"), (3, "3+1=4"))):
    ng.append(g("pop", n_ends + 0.4 * n_, bold(58 + 122 * n_, 246, s, 16, LIME if i == 2 else MUT, code=True)))
ng.append(g("pop", n_ends + 1.3, ring(cxl(6), Y, CW, RH, LIME)))
ng.append(caption("next run ends at 6, the largest", n_path, y=282, fs=16))
figs["NoGaps"] = "\n".join(ng)

# ---------- The walks ----------
Y = 128
IY = Y + RH + 4        # pointer
BY = Y + RH + 36       # run bands


def panel():
    out = []
    for x, name in ((14, "jumps"), (128, "end"), (242, "far")):
        out.append(f'<rect x="{x}" y="8" width="104" height="54" rx="12" fill="{P}"/>' + txt(x + 52, 28, name, 13, MUT, extra=' font-weight="600"'))
    return "".join(out)


def counter(x, values, times, final=None):
    return swap_text(x, 54, values, times, fs=22, fill=LIME, final_fill=final)


def end_line(i):
    x = cxl(i) + CW + 3
    return f'<line x1="{x:g}" y1="{Y - 8}" x2="{x:g}" y2="{Y + RH + 8}" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>'


def far_ring(i):
    return f'<rect x="{cxl(i) - 4}" y="{Y - 4}" width="{CW + 8}" height="{RH + 8}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'


def move_line(where, times):
    """Shows where[k] from times[k] on: one copy per value, each gone when the next comes."""
    out = []
    for k, (body, t) in enumerate(zip(where, times)):
        out.append(flash(body, t, times[k + 1] - 0.05 if k + 1 < len(times) else None))
    return "".join(out)


def legend():
    return (f'<line x1="70" y1="70" x2="70" y2="84" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>'
            + txt(80, 82, "run ends", 13, MUT, anchor="start")
            + f'<rect x="200" y="70" width="14" height="14" rx="3" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 3"/>'
            + txt(220, 82, "farthest reach", 13, MUT, anchor="start"))


def formula(values, times):
    return swap_text(180, 261, values, times, fs=15, fill=LW)


# first walk: indexes 0 to 3
C = card("Count a jump each")
w0, w0r, w0j, w0n = at(C, "start at index"), at(C, "it reaches three"), at(C, "count jump one"), at(C, "next run ends", 0)
w1, w1n = at(C, "index one reaches"), at(C, "nothing new")
w2 = at(C, "index two reaches")
w3, w3end, w3j, w6 = at(C, "index three reaches"), at(C, "the run ends", 1), at(C, "count jump two"), at(C, "next run ends at six")
assert w0 < w0r < w0j < w0n < w1 < w2 < w3 < w3end < w3j < w6, (w0, w0r, w0j, w0n, w1, w2, w3, w3end, w3j, w6)
sf = [panel(), numrow(MAIN, Y), legend(), idxrow(Y + RH + 30, d=0.2)]
sf.append(counter(66, ["0", "1", "2"], [0.3, w0j + 0.2, w3j + 0.2]))
sf.append(counter(180, ["0", "3", "6"], [0.3, w0n + 0.2, w6 + 0.2]))
sf.append(counter(294, ["0", "3", "6"], [0.3, w0r + 0.2, w2 + 0.3]))
sf.append(move_line([end_line(0), end_line(3), end_line(6)], [0.4, w0n + 0.2, w6 + 0.2]))
sf.append(move_line([far_ring(3), far_ring(6)], [w0r + 0.2, w2 + 0.3]))
for a, b, t0, t1 in ((0, 3, w0r, w1), (1, 3, w1, w2), (2, 6, w2, w3), (3, 4, w3, None)):
    sf.append(flash(hop(a, b, Y, LIME, badge=False, h=8 + 7 * (b - a)), t0, None if t1 is None else t1 - 0.05))
ptr_t = [w0, w1, w2, w3]
sf.append(g("fade", w0, walk(tri(cx(3), BY - 4), [(t, -STEP) for t in ptr_t[1:]])))
BB = BY + 30
sf.append(g("fade", w0n + 0.2, band(1, 3, BB, LIME) + txt(cx(2), BB + 30, "run 1", 13, LIME, extra=' font-weight="600"')))
sf.append(g("fade", w6 + 0.2, band(4, 6, BB, LW) + txt(cx(5), BB + 30, "run 2", 13, LW, extra=' font-weight="600"')))
figs["SweepFirst"] = "\n".join(sf)

# second walk: indexes 4 to 6
C = card("The third run holds")
v4, v4n = at(C, "index four reaches"), at(C, "changes nothing")
v5, v5p = at(C, "index five reaches"), at(C, "past the end")
v6, v6j = at(C, "index six is"), at(C, "count jump three")
v_holds, v_ans, v_never = at(C, "that run holds"), at(C, "the answer is"), at(C, "never picked")
assert v4 < v4n < v5 < v5p < v6 < v6j < v_holds < v_ans < v_never
sl = [panel(), numrow(MAIN, Y), legend(), idxrow(Y + RH + 30, d=0.2)]
sl.append(counter(66, ["2", "3"], [0.3, v6j + 0.2], final=LIME))
sl.append(counter(180, ["6", "8"], [0.3, v6j + 0.6]))
sl.append(counter(294, ["6", "8"], [0.3, v5 + 0.4]))
sl.append(move_line([end_line(6), end_line(7)], [0.4, v6j + 0.6]))
sl.append(move_line([far_ring(6), far_ring(7)], [0.4, v5 + 0.4]))
for a, b, t0, t1 in ((4, 5, v4, v5), (5, 7, v5, v6), (6, 7, v6, None)):
    sl.append(flash(hop(a, b, Y, LIME, badge=False, h=8 + 7 * (b - a)), t0, None if t1 is None else t1 - 0.05))
ptr_t = [v4, v5, v6]
sl.append(g("fade", 0.3, walk(tri(cx(6), BY - 4), [(v4, -STEP), (v5, -STEP), (v6, -STEP)])))
sl.append(band(1, 3, BB, LIME) + txt(cx(2), BB + 30, "run 1", 13, LIME, extra=' font-weight="600"'))
sl.append(band(4, 6, BB, LW) + txt(cx(5), BB + 30, "run 2", 13, LW, extra=' font-weight="600"'))
sl.append(g("fade", v6j + 0.6, band(7, 7, BB, LIME) + txt(cx(7), BB + 30, "run 3", 13, LIME, extra=' font-weight="600"')))
sl.append(g("pop", v_holds, ring(cxl(7), Y, CW, RH, LIME)))
sl.append(caption("answer: 3 jumps", v_ans, y=286, fs=17))
figs["SweepLast"] = "\n".join(sl)

# ---------- The path ----------
C = card("The best cell of each")
p_two, p_five = at(C, "index two reached"), at(C, "index five did")
p_a, p_b, p_c, p_legal = at(C, "zero to two"), at(C, "then to five"), at(C, "then to the end"), at(C, "every hop is")
assert p_two < p_five < p_a < p_b < p_c < p_legal
Y = 130
BB = Y + RH + 34
pp = [numrow(MAIN, Y), idxrow(Y + RH + 20, d=0.2)]
for k, (a, b) in enumerate(RUNS[1:3], 1):
    pp.append(g("fade", 0.3 * k, band(a, b, BB, RUN_COL[k]) + txt(cx((a + b) // 2), BB + 32, f"run {k}", 13, RUN_COL[k], extra=' font-weight="600"')))
pp.append(g("pop", p_two, hit(2, Y)) + g("fade", p_two + 0.2, bold(cx(2), BB + 56, "2 + 4 = 6", 14, LIME, code=True)))
pp.append(g("pop", p_five, hit(5, Y)) + g("fade", p_five + 0.2, bold(cx(5), BB + 56, "5 + 3 = 8", 14, LW, code=True)))
pp.append(g("pop", p_a, hit(0, Y)))
for (a, b), t in zip(zip(FAST, FAST[1:]), (p_a, p_b, p_c)):
    pp.append(g("fade", t, hop(a, b, Y)))
pp.append(g("pop", p_c + 0.3, hit(7, Y)))
pp.append(caption("3 hops, matching the count", p_legal, y=282, fs=16))
figs["PickPath"] = "\n".join(pp)

# ---------- The code ----------
code_lines = source_lines("jump")
assert len(code_lines) == 8
figs["Code"] = (code_window(code_lines, y0=14, hl=(4, 5, 6)) + "\n"
                + caption("jump([3, 2, 4, 1, 1, 3, 1, 2]) returns 3", 2.2, y=274, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From billions")
cs_plain, cs_table, cs_one = at(C, "trying every jump"), at(C, "the table needs"), at(C, "the single pass")
assert cs_plain < cs_table < cs_one


def bar_w(v):
    return max(3, round(328 * v / TABLE_10K))


figs["Cost"] = "\n".join([
    txt(180, 24, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 54, "trying every jump, just 40 cells", 13, MUT, anchor="start", cls="fade", d=cs_plain),
    g("pop", cs_plain + 0.2, bold(16, 82, f"{PLAIN_40:,} calls", 20, CORAL, "start", code=True)),
    txt(16, 100, "too big to draw", 13, MUT, anchor="start", cls="fade", d=cs_plain + 0.6),
    txt(16, 132, "the table, 10,000 cells", 13, MUT, anchor="start", cls="fade", d=cs_table),
    f'<rect class="grow" style="--d:{cs_table + 0.1:.2f}s" x="16" y="140" width="{bar_w(TABLE_10K)}" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 182, f"{TABLE_10K:,} looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_table + 0.9),
    txt(16, 214, "one pass, 10,000 cells", 13, MUT, anchor="start", cls="fade", d=cs_one),
    f'<rect class="grow" style="--d:{cs_one + 0.1:.2f}s" x="16" y="222" width="{bar_w(STEPS_10K)}" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 239, f"{STEPS_10K:,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_one + 0.3),
    caption("Tiny bars are drawn at least 3 px wide.", cs_one + 1.5, y=278, color=MUT, fs=13)])

# ---------- Watch out ----------
C = card("Visit the last cell")
w_stop, w_jump, w_if, w_count, w_right = (at(C, "the loop must"), at(C, "one jump covers"), at(C, "if the loop"),
                                          at(C, "counts a second"), at(C, "the right answer"))
assert w_stop < w_jump < w_if < w_count < w_right
CW4, ST4, X4, Y = 52, 66, 55, 120
assert X4 * 2 + 4 * CW4 + 3 * (ST4 - CW4) == 360
bx = lambda i: X4 + CW4 / 2 + ST4 * i
pe = [txt(180, 24, "the loop also visits the last cell", 14, MUT, cls="fade", d=w_stop),
      "".join(cell(X4 + ST4 * i, Y, CW4, RH, v, "on", 18) for i, v in enumerate(BUG)),
      "".join(txt(bx(i), Y + RH + 20, str(i), 13, MUT, extra=' font-weight="600"') for i in range(4)),
      g("fade", w_jump, arc(bx(0) + 3, bx(3) - 3, Y - 3, 34, LIME) + bold((bx(0) + bx(3)) / 2, Y - 3 - 34 - 8, "one jump", 14, LIME)),
      g("fade", w_if, tri(bx(3), Y + RH + 26, CORAL)),
      g("fade", w_if, txt(bx(3), Y + RH + 54, "i == end", 13, CORAL, extra=' class="code"')),
      g("pop", w_count, g("shake", w_count + 0.3, ring(X4 + ST4 * 3, Y, CW4, RH, CORAL))),
      g("fade", w_count, bold(180, 252, "it returns 2 (wrong)", 16, CORAL)),
      caption("stop before the last cell: 1", w_right, y=282, fs=16)]
figs["PastEnd"] = "\n".join(pe)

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
block = SRC.split("def jump(nums):")[1].split("\ndef ")[0]
shown = [l for l in CODE_SHOWN]
real = ["def jump(nums):"] + [l for l in block.split("\n") if l.strip() and not l.strip().startswith('"""')]
assert shown == real, (shown, real)
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
