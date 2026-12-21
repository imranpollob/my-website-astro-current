"""Generate the lc-house-robber-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-house-robber-ii/figures.py src/components/shorts/figures/lc-house-robber-ii
Walk timings come from public/shorts/lc-house-robber-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (lucas, rob, rob_as_a_line, rob_line, rob_one_house_bug, safe_sets,  # noqa: E402
                      street_plan, table_trace, two_trace)

OUT = sys.argv[1]
SLUG = "lc-house-robber-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

M = [6, 2, 3, 2, 7]               # the circle
ONE, TWO = M[1:], M[:-1]          # street one drops the first house, street two the last
assert rob(M) == 10 and rob_as_a_line(M) == 16
BEST1, STEPS1 = table_trace(ONE)
BEST2, STEPS2 = table_trace(TWO)
assert BEST1 == [0, 2, 3, 4, 10] and BEST2 == [0, 6, 6, 9, 9]
assert [STEPS1[n][2] for n in range(1, 5)] == ["take"] * 4 and [STEPS2[n][2] for n in range(1, 5)] == ["take", "skip", "take", "skip"]
assert two_trace(ONE) == [(0, 0), (0, 2), (2, 3), (3, 4), (4, 10)]
assert street_plan(ONE) == [1, 3] and street_plan(TWO) == [0, 2]
SETS = safe_sets(5)
assert len(SETS) == lucas(5) == 11
LUC = {n: lucas(n) for n in (5, 10, 20, 100)}
assert LUC == {5: 11, 10: 123, 20: 15127, 100: 792070839848372253127}
assert rob_one_house_bug([5]) == 0 and rob([5]) == 5 and rob([3, 9]) == 9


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


# ---------- helpers (from the two-pointers, coin-change and climbing-stairs templates) ----------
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


def readout_box(d=0.2, y=194, h=58, x=14, w=332):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5, bfs=12):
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
        label = str(badge)
        bw = max(18, 8 * len(label) + 8)
        out += (f'<rect x="{mx - bw / 2:.1f}" y="{my - 9:.1f}" width="{bw}" height="18" rx="9" fill="{color}"/>'
                f'<text x="{mx:.1f}" y="{my + 4.3:.1f}" text-anchor="middle" class="code" font-size="{bfs}" font-weight="600" fill="{G}">{esc(label)}</text>')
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


# ---------- houses ----------
def house(cx, cy, w, v, state="on", fs=None, cls="", d=None):
    """A house centred on (cx, cy): a roof over a body that holds the money. w is the body width."""
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    fs = fs or max(12, round(w * 0.38))
    top = cy - 0.51 * w
    rt = top + 0.4 * w
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><path d="M{cx - w / 2 - 3:.1f} {rt:.1f} L{cx:.1f} {top:.1f} L{cx + w / 2 + 3:.1f} {rt:.1f} Z" fill="{fill}"{stroke}/>'
            f'<rect x="{cx - w / 2:.1f}" y="{rt:.1f}" width="{w}" height="{0.62 * w:.1f}" rx="3" fill="{fill}"{stroke}/>'
            f'<text x="{cx:.1f}" y="{rt + 0.31 * w + fs * 0.36:.1f}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def cross(cx, cy, r, color=CORAL, sw=3):
    return (f'<line x1="{cx - r:.1f}" y1="{cy - r:.1f}" x2="{cx + r:.1f}" y2="{cy + r:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
            f'<line x1="{cx - r:.1f}" y1="{cy + r:.1f}" x2="{cx + r:.1f}" y2="{cy - r:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>')


def rpos(cx, cy, R, i, n=5):
    a = math.radians(-90 + 360 / n * i)
    return cx + R * math.cos(a), cy + R * math.sin(a)


def line(p, q, color=MID, w=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def ring_edges(cx, cy, R, skip=(), color=MID, w=2.5, only=None):
    out = []
    for i in range(5):
        j = (i + 1) % 5
        if i in skip or j in skip:
            continue
        if only is not None and (i, j) not in only:
            continue
        out.append(line(rpos(cx, cy, R, i), rpos(cx, cy, R, j), color, w))
    return "".join(out)


def ring_houses(cx, cy, R, w, states, vals=M, skip_mark=(), d0=None, step=0.12, fs=None, cls="pop"):
    out = []
    for i in range(5):
        x, y = rpos(cx, cy, R, i)
        h = house(x, y, w, vals[i], states[i], fs=fs, cls=cls if d0 is not None else "", d=(d0 + step * i) if d0 is not None else None)
        out.append(h)
        if i in skip_mark:
            out.append(cross(x, y, w * 0.38))
    return "".join(out)


figs = {}

# ---------- Cover ----------
CX, CY, R = 180, 150, 80
states = ["on", "on", "hit", "on", "hit"]
cv = [txt(180, 26, "five houses in a circle", 13, MUT),
      g("fade", 0.1, ring_edges(CX, CY, R)),
      ring_houses(CX, CY, R, 40, states, d0=0.2),
      bold(180, CY + 14, "10", 36, LIME, cls="fade", d=1.0, code=True),
      txt(180, CY + 36, "best safe total", 13, MUT, cls="fade", d=1.1),
      caption("rob the 3 and the 7", 1.3, y=284)]
figs["Cover"] = "\n".join(cv)

# ---------- The problem: next door houses set off the alarm ----------
C = card("Robbing next door")
a_money = [at(C, "hold six two three two and seven", k) for k in (1, 2, 3, 4, 6)]
a_alarm, a_safe, a_nine, a_most = (at(C, "six and two are neighbours"), at(C, "six and three are not"),
                                   at(C, "makes nine"), at(C, "you want the most"))
a_cant = at(C, "cannot take both")
HX = [44 + 68 * k for k in range(5)]
HY = 92
al = [g("fade", 0.2, f'<line x1="14" y1="{HY + 38}" x2="346" y2="{HY + 38}" stroke="{MID}" stroke-width="3" stroke-linecap="round"/>'),
      txt(180, 28, "a street of five houses", 13, MUT, cls="fade", d=0.2)]
for k in range(5):
    al.append(house(HX[k], HY, 50, M[k], "on", cls="up", d=a_money[k] - 0.3))
# the alarm: houses one and two turn coral
bad = house(HX[0], HY, 50, M[0], "bad") + house(HX[1], HY, 50, M[1], "bad")
al.append(flash(g("shake", a_alarm + 0.1, bad), a_alarm, a_safe - 0.05))
al.append(flash(hop(HX[0], HY - 34, HX[1], HY - 34, 12, CORAL, w=2.4), a_alarm + 0.2, a_safe - 0.05))
al.append(flash(bold(180, HY - 56, "neighbours", 14, CORAL, code=False), a_cant - 0.3, a_safe - 0.05))
good = house(HX[0], HY, 50, M[0], "hit") + house(HX[2], HY, 50, M[2], "hit")
al.append(flash(good, a_safe))
al.append(flash(hop(HX[0], HY - 34, HX[2], HY - 34, 26, LIME, w=2.4), a_safe + 0.2))
al.append(readout_box(0.3, y=156, h=84))
al.append(flash(bold(180, 188, "6 and 2 are neighbours", 15, CORAL, code=False)
                + bold(180, 218, "alarm ✗", 20, CORAL, code=False), a_alarm, a_safe - 0.05))
al.append(g("fade", a_safe, bold(180, 188, "6 and 3 are not neighbours", 15, LW, code=False)))
al.append(flash(bold(180, 218, "safe ✓", 20, LIME, code=False), a_safe, a_nine - 0.05))
al.append(g("fade", a_nine, bold(180, 218, "6 + 3 = 9  safe ✓", 20, LIME, code=True)))
al.append(caption("the most you can safely take", a_most, y=272))
figs["NextDoorAlarm"] = "\n".join(al)

# ---------- The problem: the street bends into a circle ----------
C = card("But the street is a circle")
b_bend, b_closing, b_plain, b_alarm, b_ten = (at(C, "bend the street"), at(C, "now the last house"), at(C, "a plain street"),
                                              at(C, "here that sets off"), at(C, "the best safe total"))
assert b_bend < b_closing < b_plain < b_alarm < b_ten
RCX, RCY, RR, RW = 180, 108, 68, 40
ROW_Y = RCY
rg = [g("out", b_bend, g("fade", 0.2, f'<line x1="14" y1="{ROW_Y + 36}" x2="346" y2="{ROW_Y + 36}" stroke="{MID}" stroke-width="3" stroke-linecap="round"/>'))]
rg.append(g("fade", b_bend + 0.35, ring_edges(RCX, RCY, RR, only={(0, 1), (1, 2), (2, 3), (3, 4)})))
rg.append(g("fade", b_closing, line(rpos(RCX, RCY, RR, 4), rpos(RCX, RCY, RR, 0), CORAL, 3.5)))
for i in range(5):
    x, y = rpos(RCX, RCY, RR, i)
    rx = HX[i]
    rg.append(g("fade", 0.2 + 0.08 * i, g("move", b_bend, "").replace("></g>", ">" + house(x, y, RW, M[i], "on") + "</g>").replace(
        f'--d:{b_bend:.2f}s"', f'--d:{b_bend:.2f}s;--dx:{rx - x:.1f}px;--dy:{ROW_Y - y:.1f}px"')))
rg.append(flash(bold(88, 30, "neighbours!", 14, CORAL, code=False), b_closing, b_plain - 0.05))
rg.append(flash(ring_houses(RCX, RCY, RR, RW, ["hit", "on", "hit", "on", "hit"]), b_plain, b_alarm - 0.05))
rg.append(flash(ring_houses(RCX, RCY, RR, RW, ["bad", "on", "on", "on", "bad"]), b_alarm, b_ten - 0.05))
rg.append(flash(ring_houses(RCX, RCY, RR, RW, ["on", "on", "hit", "on", "hit"]), b_ten))
rg.append(readout_box(0.3, y=204, h=84))
rg.append(swap_text(180, 236, ["", "6 + 3 + 7 = 16", "6 + 3 + 7 = 16  ✗ alarm"], [0.3, b_plain, b_alarm], fs=16, fill=LW, final_fill=CORAL))
rg.append(g("fade", b_ten, bold(180, 270, "3 + 7 = 10  ✓ safe", 18, LIME, code=True)))
figs["RingCloses"] = "\n".join(rg)

# ---------- The rules ----------
C = card("Up to a hundred houses")
rule_t = [at(C, "between one and one hundred"), at(C, "between nothing and a thousand"), at(C, "with one house"), at(C, "with two or three houses")]
rule_end = at(C, "a hundred houses are too many")
rules = [("1 to 100 houses", "too many sets to try them all", CORAL),
         ("0 to 1000 dollars each", "a house can hold nothing", LIME),
         ("1 house: no neighbour", "so you just rob it", LIME),
         ("2 or 3 houses: all neighbours", "so you take just one", LIME)]
rl = []
for k, ((a, b, col), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, LW, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, col, anchor="start", code=False)))
rl.append(flash(f'<rect x="6" y="8" width="348" height="64" rx="12" fill="none" stroke="{CORAL}" stroke-width="2.5"/>', rule_end))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: can a plan rob both end houses? ----------
C = card("Can a plan rob both")
e_nei, e_first, e_last, e_both, e_left = (at(C, "no they are neighbours"), at(C, "skips the first house"), at(C, "or skips the last"),
                                          at(C, "or skips both"), at(C, "what is left"))
BX, BY, BR, BW = 180, 96, 52, 34
eh = [g("fade", 0.1, ring_edges(BX, BY, BR, only={(0, 1), (1, 2), (2, 3), (3, 4)})),
      g("fade", e_nei, line(rpos(BX, BY, BR, 4), rpos(BX, BY, BR, 0), CORAL, 3.5)),
      ring_houses(BX, BY, BR, BW, ["on"] * 5, d0=0.2, step=0.1, fs=13),
      g("fade", e_nei, bold(150, 30, "ends touch", 13, CORAL, anchor="end", code=False))]
MR, MW = 29, 22
minis = [(66, [0], "skip first", e_first), (180, [4], "skip last", e_last), (294, [0, 4], "skip both", e_both)]
for mx, dropped, label, t in minis:
    body = ring_edges(mx, 214, MR, skip=dropped)
    for i in range(5):
        x, y = rpos(mx, 214, MR, i)
        body += house(x, y, MW, M[i], "off" if i in dropped else "on", fs=12)
        if i in dropped:
            body += cross(x, y, 9, CORAL, 2.5)
    body += txt(mx, 274, label, 13, MUT)
    eh.append(g("up", t, body))
eh.append(g("pop", e_left, ring(66 - 45, 214 - 41, 90, 80, LIME)))
eh.append(bold(66, 220, "?", 20, LIME, cls="fade", d=e_left + 0.2))
figs["EndHouses"] = "\n".join(eh)

# ---------- The obvious way: try every safe set ----------
C = card("Try every set")
s_list, s_keep, s_five, s_best = at(C, "list every set"), at(C, "keep the biggest"), at(C, "for five houses"), at(C, "here the best is ten")
order = sorted(SETS, key=lambda s: (len(s), s))
col1, col2 = [s for s in order if len(s) <= 1], [s for s in order if len(s) == 2]
assert len(col1) == 6 and len(col2) == 5
dt = (s_keep - s_list - 0.2) / 11
RT = [s_list + dt * k for k in range(11)]
ss = [txt(180, 24, "every safe set, and its total", 13, MUT, cls="fade", d=0.2)]
CELLW, CELLG = 19, 3
best_vals, best_times, best = [""], [0.3], 0
row_info = []
for k, s in enumerate(col1 + col2):
    colx = 14 if k < 6 else 190
    y = 38 + (k if k < 6 else k - 6) * 30
    total = sum(M[i] for i in s)
    body = ""
    for i in range(5):
        body += cell(colx + i * (CELLW + CELLG), y, CELLW, 22, M[i], "hit" if i in s else "off", 12)
    body += bold(colx + 5 * (CELLW + CELLG) + 8, y + 17, str(total), 15, LW, anchor="start", code=True)
    ss.append(g("up", RT[k], body))
    row_info.append((s, total, colx, y))
    if total > best:
        best = total
        best_vals.append(f"best so far: {best}")
        best_times.append(RT[k] + 0.3)
assert best == 10 and best_vals[-1] == "best so far: 10"
ss.append(readout_box(0.3, y=232, h=52))
ss.append(swap_text(180, 266, best_vals, best_times, fs=18, fill=LW, final_fill=LIME))
win = next(r for r in row_info if r[0] == (2, 4))
ss.append(g("pop", s_best, ring(win[2], win[3], 5 * (CELLW + CELLG) - CELLG + 36, 22, LIME)))
figs["SafeSets"] = "\n".join(ss)

# ---------- The cost: every extra house multiplies the sets ----------
C = card("Every extra house")
c_rows = [(5, at(C, "five houses have")), (10, at(C, "ten houses have")), (20, at(C, "twenty houses have")), (100, at(C, "a hundred houses have"))]
c_scratch = at(C, "and sets that agree")
digs = {n: len(str(LUC[n])) for n in LUC}
sc = [txt(180, 22, "safe sets for a circle of n houses", 13, MUT, cls="fade", d=0.2)]
for k, (n, t) in enumerate(c_rows):
    y = 42 + k * 54
    w = max(6, round(328 * digs[n] / digs[100]))
    col = CORAL if n == 100 else LIME
    val = f"{LUC[n]:,}"
    sc.append(txt(16, y + 4, f"{n} houses", 13, MUT, anchor="start", cls="fade", d=t - 0.2))
    sc.append(bold(344, y + 4, val, 13 if n == 100 else 15, col if n == 100 else LW, anchor="end", cls="fade", d=t + 0.5, code=True))
    sc.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 12}" width="{w}" height="16" rx="4" fill="{col}"/>')
sc.append(swap_text(180, 268, ["bar length = number of digits", "early houses are added up again and again"], [0.4, c_scratch],
                    fs=13, fill=MUT, final_fill=CORAL, code=False))
figs["SetCount"] = "\n".join(sc)

# ---------- The key idea: cut the circle into two straight streets ----------
C = card("Cut the circle")
k_never, k_one, k_two, k_better, k_dp = (at(C, "never both robbed"), at(C, "street one drops"), at(C, "street two drops"),
                                         at(C, "keep the better answer"), at(C, "dynamic programming"))
KCX, KCY, KR, KW_ = 180, 104, 60, 36
ky = [g("out", k_one - 0.1, ring_houses(KCX, KCY, KR, KW_, ["on"] * 5, d0=0.2, step=0.1, fs=14)
        + g("fade", 0.2, ring_edges(KCX, KCY, KR, only={(0, 1), (1, 2), (2, 3), (3, 4)}))
        + g("fade", 0.3, line(rpos(KCX, KCY, KR, 4), rpos(KCX, KCY, KR, 0), CORAL, 3.5))
        + g("fade", k_never, cross(*[(a + b) / 2 for a, b in zip(rpos(KCX, KCY, KR, 4), rpos(KCX, KCY, KR, 0))], 9, CORAL, 3)))]
SX = [44 + 68 * k for k in range(5)]


def street_row(y, vals, ghost, label, t):
    body = txt(180, y - 34, label, 13, LIME, extra=' font-weight="600"')
    for k in range(5):
        if k == ghost:
            body += house(SX[k], y, 40, vals[k], "off", fs=14) + cross(SX[k], y, 14, CORAL, 3)
        else:
            body += house(SX[k], y, 40, vals[k], "on", fs=14)
    return g("up", t, body)


ky.append(street_row(82, M, 0, "street one: drop the first house", k_one))
ky.append(street_row(160, M, 4, "street two: drop the last house", k_two))
ky.append(g("fade", k_better, bold(180, 214, "the better street gives the answer", 14, LW, code=False)))
ky.append(g("up", k_dp, f'<rect x="8" y="234" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 256, "Coding Patterns, Part 24", 15, LIME, code=False)
            + bold(180, 275, "each street is dynamic programming", 13, LW, code=False)))
figs["CutOpen"] = "\n".join(ky)

# ---------- Why it works: every safe plan fits on a street ----------
C = card("Every safe plan fits")
w_never, w_one, w_two, w_safe, w_better = (at(C, "never robs both ends"), at(C, "fits street one"), at(C, "fits street two"),
                                           at(C, "every plan on a street"), at(C, "so the better street"))
plans = [((0, 4), "robs both ends", "no street ✗", CORAL, w_never),
         ((2, 4), "robs the last house", "street one ✓", LIME, w_one),
         ((0, 2), "robs the first house", "street two ✓", LIME, w_two),
         ((1, 3), "robs neither end", "both streets ✓", LIME, w_safe)]
wy = []
for k, (plan, desc, tag, col, t) in enumerate(plans):
    plan = set(plan)
    on_one, on_two = plan <= {1, 2, 3, 4}, plan <= {0, 1, 2, 3}
    assert (tag.startswith("no") and not on_one and not on_two) or (tag.startswith("street one") and on_one and not on_two) \
        or (tag.startswith("street two") and on_two and not on_one) or (tag.startswith("both") and on_one and on_two)
    y = 10 + k * 66
    body = f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
    body += txt(18, y + 18, desc, 13, MUT, anchor="start")
    for i in range(5):
        body += cell(18 + i * 32, y + 26, 28, 26, M[i], "hit" if i in plan else "off", 14)
    body += bold(342, y + 44, tag, 14, col, anchor="end", code=False)
    wy.append(g("up", t, body))
wy.append(caption("the best street holds the best plan", w_better, y=284))
figs["CoversEveryPlan"] = "\n".join(wy)

# ---------- The line rule (recalled from House Robber) ----------
C = card("Each street is the plain")
l_last, l_skip, l_rob, l_big, l_s5, l_r9 = (at(C, "look at the last house"), at(C, "either skip it"), at(C, "or rob it"), at(C, "keep the bigger"),
                                            at(C, "skipping gives five"), at(C, "robbing gives nine"))
LS = [5, 1, 4]
LX = [100, 180, 260]
lr = [g("fade", 0.1, f'<line x1="40" y1="{82}" x2="320" y2="82" stroke="{MID}" stroke-width="3" stroke-linecap="round"/>'),
      txt(180, 22, "a street of three houses", 13, MUT, cls="fade", d=0.2)]
for k in range(3):
    lr.append(house(LX[k], 52, 44, LS[k], "on", cls="up", d=0.3 + 0.15 * k))
lr.append(g("pop", l_last, ring(LX[2] - 25, 52 - 22, 50, 46, LIME)))
# skip: best of the houses before; rob: money plus best from two back
lr.append(g("fade", l_skip, f'<rect x="14" y="108" width="160" height="104" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
            + bold(94, 132, "skip it", 16, LW, code=False) + txt(94, 152, "best of the houses", 13, MUT) + txt(94, 168, "before it", 13, MUT)))
lr.append(g("fade", l_rob, f'<rect x="186" y="108" width="160" height="104" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
            + bold(266, 132, "rob it", 16, LW, code=False) + txt(266, 152, "its money, plus the", 13, MUT) + txt(266, 168, "best from two back", 13, MUT)))
lr.append(g("fade", l_skip, arrow(150, 98, 94, 106, MUT, 2, 5)))
lr.append(g("fade", l_rob, arrow(214, 98, 266, 106, MUT, 2, 5)))
lr.append(g("pop", l_s5, bold(94, 200, "5", 20, LW, code=True)))
lr.append(g("pop", l_r9, bold(266, 200, "4 + 5 = 9", 20, LIME, code=True)))
lr.append(g("pop", l_big, ring(186, 108, 160, 104, LIME)))
lr.append(caption("keep the bigger one", l_big + 0.2, y=252))
figs["LineRule"] = "\n".join(lr)


# ---------- The walks: a street, a row of best values ----------
def street_walk(c, vals, best, steps, name, label, phr):
    """phr: dict with 'zero', 'houses' (list of 4 times), 'hop' and 'val' (dicts n -> phrase tuples)."""
    X = lambda n: 44 + 66 * n
    t_zero = at(c, *phr["zero"])
    t_h = [at(c, *p) for p in phr["houses"]]
    t_hop = {n: at(c, *phr["hop"][n]) for n in range(1, 5)}
    t_val = {n: at(c, *phr["val"][n]) for n in range(1, 5)}
    assert t_zero < t_hop[1] < t_val[1] < t_hop[2] < t_val[2] < t_hop[3] < t_val[3] < t_hop[4] < t_val[4], (t_zero, t_hop, t_val)
    out = [txt(180, 22, label, 13, MUT, cls="fade", d=0.2)]
    for n in range(1, 5):
        out.append(house(X(n), 62, 44, vals[n - 1], "on", cls="up", d=max(0.2, t_h[n - 1] - 0.3), fs=16))
    CY0, CH, CW = 134, 28, 54
    out.append(g("fade", 0.2, "".join(cell(X(n) - CW / 2, CY0, CW, CH, "", "panel", 15) for n in range(5))))
    out.append(g("pop", t_zero, cell(X(0) - CW / 2, CY0, CW, CH, 0, "on", 17)))
    out.append(txt(180, CY0 + CH + 22, "best money from the first n houses", 13, MUT, cls="fade", d=0.3))
    lines1, times1, lines2, times2 = [""], [0.3], [""], [0.3]
    for n in range(1, 5):
        skip, take, winner = steps[n]
        b2 = best[n - 2] if n >= 2 else 0
        t_in = t_hop[n]
        t_out = t_hop[n + 1] - 0.05 if n < 4 else None
        sc_, tc_ = (LIME, CORAL) if winner == "skip" else (CORAL, LIME)
        body = ring(X(n) - 25, 62 - 23, 50, 46, LIME, 2.2)
        body += hop(X(n - 1) + 6, CY0 - 2, X(n) - 6, CY0 - 2, 14, sc_, w=2.4)
        if n >= 2:
            body += hop(X(n - 2) + 6, CY0 - 2, X(n) + 2, CY0 - 2, 34, tc_, w=2.4, badge=f"+{vals[n - 1]}", u=0.5)
        else:
            body += arrow(X(1), 62 + 24, X(1), CY0 - 3, tc_, 2.4, 6) + (
                f'<rect x="{X(1) + 6}" y="{(62 + 24 + CY0) / 2 - 9:.1f}" width="26" height="18" rx="9" fill="{tc_}"/>'
                f'<text x="{X(1) + 19}" y="{(62 + 24 + CY0) / 2 + 4.3:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">+{vals[0]}</text>')
        out.append(flash(body, t_in, t_out))
        out.append(g("pop", t_val[n], cell(X(n) - CW / 2, CY0, CW, CH, best[n], "hit" if n == 4 else "on", 17)))
        lines1.append(f"skip: {skip}   rob: {b2} + {vals[n - 1]} = {take}")
        times1.append(t_in)
        lines2 += ["", f"best = {best[n]}"]
        times2 += [t_in, t_val[n]]
    out.append(readout_box(0.3, y=214, h=72))
    out.append(swap_text(180, 244, lines1, times1, fs=15))
    out.append(swap_text(180, 272, lines2, times2, fs=20, fill=LIME))
    return "\n".join(out), t_val[4]


C = card("Street one has")
figs["StreetOne"], WALK1_END = street_walk(
    C, ONE, BEST1, STEPS1, "StreetOne", "street one: the street without the first house",
    {"zero": ("with no houses",), "houses": [("street one is two three two seven", k) for k in (3, 4, 5, 6)],
     "hop": {1: ("with the first",), 2: ("the second house",), 3: ("the third house",), 4: ("the fourth house",)},
     "val": {1: ("it is two", 2), 2: ("so three", 1), 3: ("makes four", 1), 4: ("makes ten", 1)}})
C = card("Street two has")
figs["StreetTwo"], WALK2_END = street_walk(
    C, TWO, BEST2, STEPS2, "StreetTwo", "street two: the street without the last house",
    {"zero": ("street two is six", 0), "houses": [("street two is six two three two", k) for k in (3, 4, 5, 6)],
     "hop": {1: ("the first house",), 2: ("the second two",), 3: ("the third three",), 4: ("the fourth two",)},
     "val": {1: ("gives six", 1), 2: ("so six stays", 1), 3: ("makes nine", 1), 4: ("loses to nine", 2)}})

# ---------- The answer: the better street ----------
C = card("The better street is")
r_one, r_plan1, r_two, r_plan2, r_big, r_neither = (at(C, "street one gives ten"), at(C, "robbing three and seven"), at(C, "street two gives nine"),
                                                    at(C, "robbing six and three"), at(C, "ten is bigger"), at(C, "neither plan"))
assert r_one < r_plan1 < r_two < r_plan2 < r_big
BCX, BCY, BRR, BWW = 90, 130, 56, 34
bt = [g("fade", 0.2, ring_edges(BCX, BCY, BRR)), ring_houses(BCX, BCY, BRR, BWW, ["on"] * 5, d0=0.2, step=0.08, fs=13)]
bt.append(flash(ring_houses(BCX, BCY, BRR, BWW, ["on", "on", "hit", "on", "hit"], fs=13), r_plan1, r_two - 0.05))
bt.append(flash(ring_houses(BCX, BCY, BRR, BWW, ["hit", "on", "hit", "on", "on"], fs=13), r_plan2, r_big - 0.05))
bt.append(flash(ring_houses(BCX, BCY, BRR, BWW, ["on", "on", "hit", "on", "hit"], fs=13), r_big))
BARX, BARW = 176, 168
for t, label, v, col, y in [(r_one, "street one", 10, LIME, 74), (r_two, "street two", 9, MUT, 148)]:
    bt.append(txt(BARX, y, label, 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t - 0.2))
    el = f'<rect class="grow" style="--d:{t:.2f}s" x="{BARX}" y="{y + 10}" width="{round(BARW * v / 10)}" height="30" rx="6" fill="{col}"/>'
    el += bold(BARX + 10, y + 31, str(v), 18, G, anchor="start", cls="fade", d=t + 0.7, code=True)
    bt.append(g("gone", r_big, el) if v == 9 else el)
bt.append(g("fade", r_big, bold(180, 262, "answer: 10", 22, LIME, code=False)))
bt.append(g("fade", r_neither, txt(180, 288, "no plan robs both ends", 13, MUT)))
figs["BetterStreet"] = "\n".join(bt)

# ---------- Save space: two numbers per street ----------
C = card("Each street needs only")
p_read, p_keep, p_before, p_latest, p_each = (at(C, "last two cells"), at(C, "so keep two numbers"), at(C, "the best before"),
                                              at(C, "and the latest best"), at(C, "each house the new best"))
PAIR_SAY = ["zero and zero", "zero and two", "two and three", "three and four", "four and ten"]
T = [at(C, s) for s in PAIR_SAY]
assert p_each < T[0] and all(T[k + 1] - T[k] > 0.4 for k in range(4)), T
PX = lambda n: 44 + 66 * n
pr = [txt(180, 18, "street one", 13, MUT, cls="fade", d=0.2)]
for n in range(1, 5):
    pr.append(house(PX(n), 52, 40, ONE[n - 1], "on", cls="up", d=0.2 + 0.1 * n, fs=15))
# phase A: the table, and its last two cells
tab = "".join(cell(PX(n) - 27, 112, 54, 28, BEST1[n], "hit" if n >= 3 else "on", 16) for n in range(5))
pr.append(g("out", p_keep - 0.1, g("fade", 0.3, tab + txt(180, 162, "best money from the first n houses", 13, MUT)
                                  + g("fade", p_read - 0.2, ring(PX(3) - 27, 112, 54 + 66, 28, LIME)))))
# phase B: two boxes, and a ring that walks along the houses
BXs = [(30, "before", [p for p, _ in two_trace(ONE)], p_before), (202, "latest", [c for _, c in two_trace(ONE)], p_latest)]
for bx, label, vals, t_lab in BXs:
    pr.append(g("fade", p_keep, f'<rect x="{bx}" y="110" width="128" height="76" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + txt(bx + 64, 132, label, 14, MUT)))
    pr.append(g("pop", t_lab, f'<rect x="{bx}" y="110" width="128" height="76" rx="12" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
    pr.append(swap_text(bx + 64, 170, [str(v) for v in vals], [p_keep + 0.3] + T[1:], fs=30, fill=LW, final_fill=LIME))
win = ring(PX(4) - 25, 52 - 23, 50, 46, LIME, 2.4)
pr.append(g("fade", T[1], walk2(win, [(T[k], -66, 0) for k in range(2, 5)])))
steps_txt = ["", "max(0, 0 + 2) = 2", "max(2, 0 + 3) = 3", "max(3, 2 + 2) = 4", "max(4, 3 + 7) = 10"]
assert [f"max({p}, {pp} + {m}) = {c}" for (pp, p), m, (_, c) in zip(two_trace(ONE), ONE, two_trace(ONE)[1:])] == steps_txt[1:]
pr.append(readout_box(p_each, y=212, h=70))
pr.append(g("fade", p_each, txt(180, 234, "latest = max(latest, before + money)", 13, MUT, extra=' class="code"')))
pr.append(swap_text(180, 268, steps_txt, [p_each] + T[1:], fs=18, fill=LIME))
figs["TwoNumbers"] = "\n".join(pr)

# ---------- The code ----------
code_lines = source_lines("rob_line") + source_lines("rob")
figs["Code"] = code_window(code_lines, y0=8, fs=13, lh=22, hl=(6, 7))

# ---------- The cost ----------
C = card("From quintillions")
x_sets, x_streets, x_two, x_line = (at(C, "over seven hundred quintillion"), at(C, "the two streets"), at(C, "just two numbers"), at(C, "straight line"))
x_digits = len(str(LUC[100]))
steps_total = 2 * 99
cs = [txt(180, 24, "work for 100 houses", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(180, 42, "bar length = number of digits", 13, MUT, cls="fade", d=0.2),
      txt(16, 76, "try every safe set", 13, MUT, anchor="start", cls="fade", d=x_sets - 0.3),
      f'<rect class="grow" style="--d:{x_sets:.2f}s" x="16" y="84" width="328" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 128, f"{LUC[100]:,} sets", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade code", d=x_sets + 0.9),
      txt(16, 158, "two streets, one loop each", 13, MUT, anchor="start", cls="fade", d=x_streets - 0.3),
      f'<rect class="grow" style="--d:{x_streets:.2f}s" x="16" y="166" width="{round(328 * len(str(steps_total)) / x_digits)}" height="22" rx="4" fill="{LIME}"/>',
      txt(16 + round(328 * len(str(steps_total)) / x_digits) + 10, 183, f"{steps_total} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=x_streets + 0.4),
      txt(16, 220, "memory kept", 13, MUT, anchor="start", cls="fade", d=x_two - 0.3),
      g("pop", x_two, cell(16, 228, 56, 30, "before", "on", 13) + cell(80, 228, 56, 30, "latest", "hit", 13)),
      txt(150, 248, "just two numbers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=x_two + 0.3),
      caption("The work grows in a straight line.", x_line, y=284)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: one house cannot be cut ----------
C = card("One house cannot")
o_empty, o_zero, o_lone, o_check, o_two, o_each = (at(C, "both streets are empty"), at(C, "gives zero"), at(C, "a lone house"),
                                                   at(C, "check for one house"), at(C, "with two houses"), at(C, "each street is one house"))
sh = [txt(16, 22, "one house, worth 5", 13, MUT, anchor="start", cls="fade", d=0.2),
      house(54, 70, 44, 5, "on", cls="up", d=0.3, fs=16)]
for k, lab in enumerate(["street one: empty", "street two: empty"]):
    y = 36 + k * 36
    sh.append(g("fade", o_empty + 0.35 * k, f'<rect x="112" y="{y}" width="142" height="30" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
               + txt(183, y + 20, lab, 13, MUT)))
    sh.append(g("fade", o_empty + 0.35 * k, arrow(82, 70, 108, y + 15, MUT, 1.8, 5)))
sh.append(g("pop", o_zero, bold(304, 80, "0 ✗", 24, CORAL, code=True)))
sh.append(g("fade", o_zero, txt(304, 100, "wrong", 13, CORAL)))
sh.append(g("up", o_lone, f'<rect x="14" y="116" width="332" height="34" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 139, "no neighbour: rob it, return 5 ✓", 15, LIME, code=False)))
sh.append(f'<line x1="14" y1="166" x2="346" y2="166" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>')
sh.append(txt(16, 188, "two houses, worth 3 and 9", 13, MUT, anchor="start", cls="fade", d=o_two - 0.2))
sh.append(house(54, 232, 44, 3, "on", cls="up", d=o_two, fs=16))
sh.append(house(118, 232, 44, 9, "on", cls="up", d=o_two + 0.2, fs=16))
for k, (lab, v, who) in enumerate([("street one: just the 9", 9, "hit"), ("street two: just the 3", 3, "on")]):
    y = 202 + k * 36
    sh.append(g("fade", o_each + 0.35 * k, f'<rect x="170" y="{y}" width="176" height="30" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
               + txt(182, y + 20, lab, 13, MUT, anchor="start") + bold(336, y + 21, str(v), 15, LIME if who == "hit" else MUT, anchor="end", code=True)))
sh.append(g("pop", o_each + 1.0, bold(120, 286, "bigger wins: 9 ✓", 15, LIME, code=False)))
figs["SingleHouse"] = "\n".join(sh)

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
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; walks end", round(WALK1_END, 2), round(WALK2_END, 2))
