"""Generate the lc-climbing-stairs short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-climbing-stairs/figures.py src/components/shorts/figures/lc-climbing-stairs
Walk timings come from public/shorts/lc-climbing-stairs/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (all_ways, climb_off_by_one, climb_stairs, plain_calls, plain_calls_total,  # noqa: E402
                      table_trace, two_trace)

OUT = sys.argv[1]
SLUG = "lc-climbing-stairs"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

N = 6
WAYS, READS = table_trace(N)
assert WAYS == [1, 1, 2, 3, 5, 8, 13] and climb_stairs(N) == 13
PAIRS = two_trace(N)
assert PAIRS == [(1, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 13)]
FOUR = all_ways(4)
assert FOUR == [[1, 1, 1, 1], [1, 1, 2], [1, 2, 1], [2, 1, 1], [2, 2]]
CALLS = plain_calls(N)
assert CALLS == [5, 8, 5, 3, 2, 1, 1] and sum(CALLS) == plain_calls_total(N) == 25
CALLS_45 = plain_calls_total(45)
assert CALLS_45 == 3_672_623_805 and climb_stairs(45) == 1_836_311_903
assert climb_off_by_one(1) == 2 and climb_stairs(1) == 1


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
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


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`, with an optional badge on it."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    out = (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
           f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')
    if badge is not None:
        mx = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * cx + u * u * x2
        my = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cy + u * u * y2
        out += (f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="9" fill="{color}"/>'
                f'<text x="{mx:.1f}" y="{my + 4.3:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">{badge}</text>')
    return out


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
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


# ---------- the staircase: stairs 0 (the ground) to 6 ----------
CW, CG, X0 = 44, 4, 14
BASE = 204


def colx(i):
    return X0 + i * (CW + CG)


def ccx(i):
    return colx(i) + CW / 2


def height(i):
    return 34 + 14 * i


def top(i, base=BASE):
    return base - height(i)


def blocks(d=0.2, base=BASE, n=7):
    body = "".join(f'<rect x="{colx(i)}" y="{top(i, base)}" width="{CW}" height="{height(i)}" rx="4" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                   for i in range(n))
    return g("fade", d, body)


def scell(i, v, state="on", cls="", d=None, base=BASE):
    return cell(colx(i) + 4, top(i, base) + 4, 36, 26, v, state, 15, cls, d)


def index_row(y=BASE + 16, d=None):
    body = "".join(txt(ccx(i), y, str(i), 13, MUT, extra=' font-weight="600"') for i in range(7))
    return g("fade", d, body) if d is not None else body


def stair_hop(src, dst, color, base=BASE):
    """The arc for one move from stair src up to stair dst, with its size on a badge."""
    size = dst - src
    x1, y1 = ccx(src), top(src, base) + 1
    x2 = ccx(dst) + (-9 if size == 1 else 9)
    y2 = top(dst, base) + 1
    return hop(x1, y1, x2, y2, 20 if size == 1 else 40, color, badge=size, u=0.5 if size == 1 else 0.3)


def hop_color(size):
    return LW if size == 1 else LIME


figs = {}

# ---------- Cover ----------
CB = 214
cv = [txt(180, 26, "one stair or two per move", 13, MUT), blocks(0.1, CB)]
path = [0, 2, 3, 5, 6]
for k, (a, b) in enumerate(zip(path, path[1:])):
    x1, y1 = ccx(a) + 3, top(a, CB) - 8
    x2, y2 = ccx(b) - 5, top(b, CB) - 9
    cv.append(g("fade", 0.3 + 0.2 * k, hop(x1, y1, x2, y2, 20 if b - a == 1 else 40, hop_color(b - a), badge=b - a, u=0.5 if b - a == 1 else 0.3)))
for k, i in enumerate(path):
    cv.append(g("pop", 0.2 + 0.2 * k, f'<circle cx="{ccx(i):.1f}" cy="{top(i, CB) - 6}" r="5" fill="{LW}"/>'))
cv.append(txt(ccx(6), top(6, CB) - 20, "top", 13, LIME, extra=' font-weight="600"'))
cv.append(txt(ccx(0), CB + 16, "ground", 13, MUT))
cv.append(txt(ccx(6), CB + 16, "stair 6", 13, MUT))
cv.append(bold(180, 262, "13 ways", 20, LIME, cls="fade", d=1.2))
cv.append(txt(180, 284, "to climb 6 stairs", 14, MUT, cls="fade", d=1.3))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: all five ways up four stairs ----------
C = card("Count the ways to climb four")
q_rows = at(C, "here are all five")
q_a, q_b = at(C, "one one two"), at(C, "one two one")
q_end = end_of(C)
DX0, DXS = 40, 52
RY = [62, 102, 142, 182, 222]
qs = [txt(DX0 + 4 * DXS, 28, "top", 13, LIME, extra=' font-weight="600"'), txt(DX0, 28, "ground", 13, MUT)]
LY0 = 142
sample = (f'<line x1="{DX0}" y1="{LY0}" x2="{DX0 + 4 * DXS}" y2="{LY0}" stroke="{MID}" stroke-width="2"/>'
          + "".join(f'<circle cx="{DX0 + k * DXS}" cy="{LY0}" r="4" fill="{LW}"/>' for k in range(5)))
q_one, q_two = at(C, "one stair or two", 0), at(C, "one stair or two", 3)
qs.append(g("out", q_rows - 0.1, g("fade", 0.3, sample)
            + g("fade", q_one, hop(DX0 + 3, LY0 - 6, DX0 + DXS - 5, LY0 - 6, 14, hop_color(1), w=2.6, head=6, badge=1))
            + g("fade", q_two, hop(DX0 + DXS + 3, LY0 - 6, DX0 + 3 * DXS - 5, LY0 - 6, 26, hop_color(2), w=2.6, head=6, badge=2))))
for r, (moves, cy) in enumerate(zip(FOUR, RY)):
    t = q_rows + 0.5 * r
    body = f'<line x1="{DX0}" y1="{cy}" x2="{DX0 + 4 * DXS}" y2="{cy}" stroke="{MID}" stroke-width="2"/>'
    pos = 0
    pts = [pos]
    for m in moves:
        pos += m
        pts.append(pos)
    for k in range(5):
        body += f'<circle cx="{DX0 + k * DXS}" cy="{cy}" r="4" fill="{MUT if k not in pts else LW}"/>'
    for a, b in zip(pts, pts[1:]):
        x1, x2 = DX0 + a * DXS, DX0 + b * DXS
        body += hop(x1 + 3, cy - 6, x2 - 5, cy - 6, 12 if b - a == 1 else 22, hop_color(b - a), w=2.2, head=5)
    body += bold(292, cy + 5, " ".join(str(m) for m in moves), 15, LW, anchor="start", code=True)
    qs.append(g("up", t, body))
qs.append(flash(ring(8, RY[1] - 18, 344, 36, LIME), q_a, q_b - 0.1))
qs.append(flash(ring(8, RY[2] - 18, 344, 36, LIME), q_b, q_end + 0.2))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The rules ----------
C = card("Up to forty five")
rule_t = [at(C, "between one and forty five"), at(C, "about one point eight"), at(C, "counted not listed"), at(C, "a single stair")]
rules = [("1 to 45 stairs", "n is at most forty five"),
         ("45 stairs: 1,836,311,903 ways", "about one point eight billion"),
         ("too many to write down", "count the ways, do not list them"),
         ("1 stair: 1 way", "one move, nothing else to count")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    col = CORAL if k == 2 else LW
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, col, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: cut off the last move ----------
C = card("How does each way finish")
lm_ways, lm_one, lm_two = at(C, "take the five ways"), at(C, "a one stair move"), at(C, "a two stair move")
lm_cut, lm_left = at(C, "cut that last move"), at(C, "what is left")
CHW, CHH, CHG = 26, 24, 4
groups = [(1, "last move: one stair", 28, [[1, 1, 1, 1], [1, 2, 1], [2, 1, 1]], 3),
          (2, "last move: two stairs", 150, [[1, 1, 2], [2, 2]], 2)]
assert sorted(m for _, _, _, rows, _ in groups for m in rows) == sorted(FOUR)
lm = []
for last, label, y0, rows, count in groups:
    t_head = lm_one if last == 1 else lm_two
    lm.append(txt(24, y0, label, 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_head))
    for r, moves in enumerate(rows):
        y = y0 + 10 + r * 32
        t = lm_ways + 0.3 * (r + (0 if last == 1 else 3))
        row = "".join(cell(24 + k * (CHW + CHG), y, CHW, CHH, m, "on", 15) for k, m in enumerate(moves[:-1]))
        last_chip = cell(24 + (len(moves) - 1) * (CHW + CHG), y, CHW, CHH, moves[-1], "hit", 15)
        lm.append(g("up", t, row + g("out", lm_cut, last_chip)))
    mid_y = y0 + 10 + (len(rows) - 1) * 16
    lm.append(g("fade", lm_left, bold(190, mid_y + 4, f"{count} ways", 18, LIME, anchor="start", code=False)
                + txt(190, mid_y + 24, f"to reach stair {4 - last}", 13, MUT, anchor="start")))
lm.append(caption("The rest is a smaller question.", lm_left + 0.8, y=282))
figs["LastMove"] = "\n".join(lm)

# ---------- The obvious way: ask the same question for smaller stairs ----------
C = card("Smaller staircases")
pr_from, pr_add, pr_same, pr_base = at(C, "you came from"), at(C, "so add"), at(C, "each asks the same"), at(C, "the ground and stair one")
pr = [g("pop", 0.3, f'<circle cx="180" cy="38" r="21" fill="{LW}"/>' + bold(180, 45, "6", 20, G, code=True))]
for (x, a, size) in [(92, 5, 1), (268, 4, 2)]:
    t = pr_from + (0 if size == 1 else 0.7)
    pr.append(g("fade", t, arrow(180 + (x - 180) * 0.22, 58, x + (180 - x) * 0.12, 98, LW, 2.4, 7)))
    mx, my = (180 + x) / 2 + (x - 180) * 0.12, 78
    pr.append(g("pop", t, f'<circle cx="{mx:.1f}" cy="{my}" r="11" fill="{hop_color(size)}"/>' + bold(mx, my + 4.5, f"-{size}", 13, G, code=True)))
    pr.append(g("pop", t + 0.15, f'<circle cx="{x}" cy="118" r="19" fill="{LW}"/>' + bold(x, 124, str(a), 18, G, code=True)))
    fan = "".join(f'<line x1="{x}" y1="140" x2="{x + dx}" y2="162" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>' for dx in (-22, 0, 22))
    pr.append(g("fade", pr_same + (0 if size == 1 else 0.3), fan))
pr.append(txt(180, 176, "the same question, smaller", 13, MUT, cls="fade", d=pr_same))
pr.append(readout_box(0.3, y=190, h=40))
pr.append(swap_text(180, 216, ["", "ways(6) = ways(5) + ways(4)"], [0.3, pr_add], fs=15))
pr.append(g("up", pr_base, f'<rect x="14" y="240" width="332" height="46" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 260, "the ground and stair 1: 1 way each", 14, LW, code=False)
            + bold(180, 278, "ways(0) = 1,  ways(1) = 1", 14, LIME, code=True)))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same stairs are asked again ----------
C = card("The same stairs are asked")
rp_six, rp_four, rp_three, rp_two, rp_one = (at(C, "for six stairs"), at(C, "stair four is asked"), at(C, "stair three three"),
                                              at(C, "stair two five"), at(C, "stair one is asked"))
rp_25, rp_45 = at(C, "twenty five calls"), at(C, "for forty five stairs")
t_bar = {6: rp_six, 5: rp_six + 0.2, 4: rp_four, 3: rp_three, 2: rp_two, 1: rp_one, 0: rp_25 - 0.8}
BB, BS = 236, 17
rp = [txt(180, 24, "times each stair is asked, for 6 stairs", 13, MUT, cls="fade", d=0.2)]
for i in range(7):
    h = CALLS[i] * BS
    col = CORAL if CALLS[i] >= 2 else MUT
    t = t_bar[i]
    rp.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{colx(i) + 6}" y="{BB - h}" width="32" height="{h}" rx="3" fill="{col}"/>')
    rp.append(bold(ccx(i), BB - h - 6, str(CALLS[i]), 14, CORAL if CALLS[i] >= 2 else LW, cls="fade", d=t + 0.3, code=True))
    rp.append(txt(ccx(i), BB + 16, str(i), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
rp.append(swap_text(180, 284, ["25 calls for 13 ways", "45 stairs: 3,672,623,805 calls"], [rp_25, rp_45], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: count each stair once ----------
C = card("Count each stair once")
co_six, co_ground, co_write = at(C, "stair six needs"), at(C, "start at the ground"), at(C, "write each count down")
co_never, co_fib = at(C, "never ask twice"), at(C, "this is the fibonacci")
co = [blocks(0.2)]
co += [scell(i, "?", "panel", "fade", 0.3) for i in range(7)]
co.append(index_row(d=0.3))
co.append(g("pop", co_six, ring(colx(6) + 4, top(6) + 4, 36, 26, LIME)))
co.append(g("pop", co_ground, ring(colx(0) + 4, top(0) + 4, 36, 26, LIME)))
for i in range(6):
    t = co_write + 0.18 * i
    x1, y1 = ccx(i) + 8, top(i) - 4
    x2, y2 = ccx(i + 1) - 8, top(i + 1) - 4
    co.append(g("fade", t, arrow(x1, y1, x2, y2 - 2, LW, 2.2, 5)))
co.append(txt(ccx(0), top(0) - 14, "start", 13, LIME, extra=' font-weight="600"', cls="fade", d=co_ground))
co.append(g("fade", co_never, f'<rect x="14" y="40" width="150" height="30" rx="9" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(89, 60, "never ask twice", 14, CORAL, code=False)))
co.append(g("up", co_fib, f'<rect x="8" y="236" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 258, "Coding Patterns, Part 24", 15, LIME, code=False)
            + bold(180, 277, "dynamic programming: the Fibonacci pattern", 13, LW, code=False)))
figs["CountOnce"] = "\n".join(co)

# ---------- The walk: the counts climb the staircase ----------
C = card("The counts climb")
w_g, w_1 = at(C, "the ground has one way"), at(C, "and so does stair one")
sched = {}
for i, (adds, so) in {2: ("stair two adds", "so two"), 3: ("stair three adds", "so three"), 4: ("stair four adds", "so five"),
                      5: ("stair five adds", "so eight"), 6: ("stair six adds", "so thirteen")}.items():
    sched[i] = (at(C, adds), at(C, so))
for i in range(2, 6):
    assert sched[i + 1][0] > sched[i][1] + 0.1, (i, sched[i], sched[i + 1])
wk = [txt(16, 24, "ways to reach each stair", 13, MUT, anchor="start", cls="fade", d=0.1), blocks(0.2)]
wk += [scell(i, "", "panel", "fade", 0.3) for i in range(7)]
wk.append(index_row(d=0.3))
wk.append(scell(0, 1, "on", "pop", w_g))
wk.append(scell(1, 1, "on", "pop", w_1))
l1, l2, tm = [""], [""], [0.3]
l2_vals, l2_times = [""], [0.3]
for i in range(2, 7):
    t_in, t_v = sched[i]
    t_out = sched[i + 1][0] - 0.05 if i < 6 else None
    one, two = i - 1, i - 2
    assert READS[i] == (one, two)
    body = (stair_hop(one, i, hop_color(1)) + stair_hop(two, i, hop_color(2))
            + ring(colx(i) + 4, top(i) + 4, 36, 26, LW, 2))
    wk.append(flash(body, t_in, t_out))
    wk.append(scell(i, WAYS[i], "hit" if i == 6 else "on", "pop", t_v))
    l1.append(f"stair {i} reads stairs {one} and {two}")
    tm.append(t_in)
    l2_vals += ["", f"{WAYS[one]} + {WAYS[two]} = {WAYS[i]}"]
    l2_times += [t_in, t_v]
wk.append(readout_box(0.3, y=232, h=52))
wk.append(swap_text(180, 252, l1, tm, fs=14))
wk.append(swap_text(180, 274, l2_vals, l2_times, fs=15, fill=LIME))
WALK_END = sched[6][1]
figs["Walk"] = "\n".join(wk)

# ---------- Save space: only the last two counts ----------
C = card("Only the last two counts")
tn_read, tn_never = at(C, "stair six read only"), at(C, "nothing below was needed")
tn_keep = at(C, "so keep two numbers")
PAIR_SAY = ["one and one", "one and two", "two and three", "three and five", "five and eight", "eight and thirteen"]
T = [tn_keep + 0.2] + [at(C, say, 0, 1) for say in PAIR_SAY[1:]]
assert at(C, PAIR_SAY[0]) < T[1]
assert all(T[k + 1] - T[k] > 0.5 for k in range(len(T) - 1)), T
tn = [blocks(0.1), index_row(d=0.2)]
# phase A: the full staircase, and what stair six reads
a_out = tn_keep - 0.15
for i in range(7):
    cellsvg = scell(i, WAYS[i], "hit" if i == 6 else "on")
    if i <= 3:
        cellsvg = g("gone", tn_never, cellsvg)
    tn.append(g("out", a_out, g("fade", 0.2, cellsvg)))
tn.append(g("out", a_out, g("fade", tn_read, stair_hop(5, 6, hop_color(1)) + stair_hop(4, 6, hop_color(2)))))
# phase B: a window of two cells climbs, one stair per step
for j in range(7):
    first = T[max(j - 1, 0)]
    last = T[j + 1] - 0.05 if j + 1 < len(T) else None
    el = scell(j, WAYS[j], "hit" if j == 6 else "on")
    el = g("fade", first, el)
    tn.append(g("out", last, el) if last is not None else el)
win = f'<rect x="{colx(5) - 3}" y="{top(6) + 1}" width="{2 * CW + CG + 6}" height="46" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
tn.append(g("fade", T[0], walk2(win, [(T[k], -(CW + CG), 14) for k in range(1, 6)])))
BX1, BX2 = 36, 196
for bx, label, vals in [(BX1, "before", [p for p, _ in PAIRS]), (BX2, "latest", [c for _, c in PAIRS])]:
    tn.append(g("fade", T[0], f'<rect x="{bx}" y="236" width="128" height="50" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + txt(bx + 64, 252, label, 13, MUT)))
    tn.append(swap_text(bx + 64, 278, [str(v) for v in vals], T, fs=20, fill=LW, final_fill=LIME))
figs["TwoNumbers"] = "\n".join(tn)

# ---------- The code ----------
code_lines = source_lines("climb_stairs")
figs["Code"] = (code_window(code_lines, y0=14, fs=15, lh=32, hl=(1, 3)) + "\n"
                + caption("climb_stairs(6) returns 13", 2.2, y=252, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From billions of calls")
cs_plain, cs_loop, cs_two, cs_line = (at(C, "over three and a half billion"), at(C, "forty four additions"), at(C, "just two numbers"),
                                      at(C, "straight line"))
loop_adds = 44


def bar_w(v):
    return max(3, round(328 * v / CALLS_45))


cs = [txt(180, 26, "work for 45 stairs, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{CALLS_45:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the loop", 13, MUT, anchor="start", cls="fade", d=cs_loop - 0.3),
      f'<rect class="grow" style="--d:{cs_loop:.2f}s" x="16" y="154" width="{bar_w(loop_adds)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{loop_adds} additions", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_loop + 0.3),
      txt(16, 208, "memory kept", 13, MUT, anchor="start", cls="fade", d=cs_two - 0.3),
      g("pop", cs_two, cell(16, 216, 56, 30, "before", "on", 13) + cell(80, 216, 56, 30, "latest", "hit", 13)),
      txt(150, 236, "just two numbers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_two + 0.3),
      caption("The work grows in a straight line.", cs_line, y=282)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: one loop too many ----------
C = card("Run the loop one time")
ob_every, ob_two, ob_one = at(C, "looping once for every"), at(C, "that gives two ways"), at(C, "only one")
ob_filled, ob_later = at(C, "already filled"), at(C, "later stairs need")
PW, PH = 160, 258


def pair(cx, y, a, b, d, hot=False):
    body = (cell(cx - 44, y, 40, 34, a, "on", 17) + cell(cx + 4, y, 40, 34, b, "bad" if hot else "on", 17)
            + txt(cx - 24, y - 6, "before", 12, MUT) + txt(cx + 24, y - 6, "latest", 12, MUT))
    return g("fade", d, body)


ob = []
for px, label, col in [(12, "range(n)", CORAL), (188, "range(n - 1)", LIME)]:
    ob.append(f'<rect x="{px}" y="14" width="{PW}" height="{PH}" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>')
    ob.append(bold(px + PW / 2, 40, label, 15, col, code=True, cls="fade", d=0.3))
    ob.append(txt(px + PW / 2, 62, "one stair, n = 1", 13, MUT, cls="fade", d=0.3))
lx, rx = 12 + PW / 2, 188 + PW / 2
ob.append(pair(lx, 98, 1, 1, ob_every))
ob.append(g("fade", ob_every + 0.3, arrow(lx, 140, lx, 168, CORAL, 2.4, 6) + txt(lx + 14, 160, "one pass", 13, CORAL, anchor="start")))
ob.append(pair(lx, 184, 1, 2, ob_two, hot=True))
ob.append(g("pop", ob_two + 0.2, g("shake", ob_two + 0.5, bold(lx, 264, "returns 2 ✗", 17, CORAL, code=True))))
ob.append(pair(rx, 98, 1, 1, ob_filled))
ob.append(g("fade", ob_filled + 0.3, txt(rx, 166, "n - 1 = 0 passes", 14, LW, extra=' font-weight="600"')))
ob.append(g("fade", ob_later, txt(rx, 190, "already filled", 13, MUT)))
ob.append(g("pop", ob_later + 0.2, bold(rx, 264, "returns 1 ✓", 17, LIME, code=True)))
ob.append(g("fade", ob_one, txt(lx, 241, "only one way exists", 13, CORAL)))
figs["OffByOne"] = "\n".join(ob)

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
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; walk ends", round(WALK_END, 2))
