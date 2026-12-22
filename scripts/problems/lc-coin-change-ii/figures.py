"""Generate the lc-coin-change-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-coin-change-ii/figures.py src/components/shorts/figures/lc-coin-change-ii [draft.yaml]
Walk timings come from public/shorts/lc-coin-change-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (change, change_memo, change_plain, change_table, count_calls, count_orders,  # noqa: E402
                      mixes, plain_calls, table_rows)

OUT = sys.argv[1]
SLUG = "lc-coin-change-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

COINS, AMOUNT = [1, 3, 4], 7
ROWS = table_rows(AMOUNT, COINS)
assert ROWS == [[1, 0, 0, 0, 0, 0, 0, 0], [1] * 8, [1, 1, 1, 2, 2, 2, 3, 3], [1, 1, 1, 2, 3, 3, 4, 5]]
WAYS = 5
assert change(AMOUNT, COINS) == change_memo(AMOUNT, COINS) == change_plain(AMOUNT, COINS) == change_table(AMOUNT, COINS) == WAYS
ORDERS = count_orders(AMOUNT, COINS)
assert ORDERS == 15
MIXES = [sorted(m, reverse=True) for m in mixes(AMOUNT, COINS)]
assert len(MIXES) == WAYS
CALLS = plain_calls(AMOUNT, COINS)
assert len(CALLS) == 41 and CALLS.count((1, 1)) == 4
BIG = 5000
BIG_CALLS = count_calls(BIG, COINS)
assert BIG_CALLS == 3_481_605_557
ROW_STEPS = sum(BIG - c + 1 for c in COINS)
assert ROW_STEPS == 14_995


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


# ---------- helpers (from the two-pointers and knapsack templates) ----------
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


def coin(x, y, v, state="on", r=None, fs=None):
    r = r or coin_r(v)
    fs = fs or (14 if r < 16 else 16)
    fill, ink, stroke = {"on": (LW, G, MUT), "hit": (LIME, G, G), "bad": (CORAL, INK, INK), "off": (MID, MUT, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{stroke}" stroke-width="1" opacity=".5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def coin_r(v):
    return {1: 13, 3: 15, 4: 17}.get(v, 16)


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



def mix_row(vals, x, y, t=0.0, state="on", r=None, gap=4, dt=0.08, cls="pop"):
    """A row of coins starting at x. Returns the elements and the right edge."""
    out = []
    for k, v in enumerate(vals):
        rr = r or coin_r(v)
        x += rr
        el = coin(x, y, v, state, r=rr, fs=(12 if rr < 12 else None))
        out.append(g(cls, t + dt * k, el) if t is not None else el)
        x += rr + gap
    return "".join(out), x - gap


def box(x, y, w, h, fill=P, stroke=None, sw=2, rx=10):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def line(x1, y1, x2, y2, color=MUT, w=1.6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>'


figs = {}

# ---------- Cover ----------
cv = [txt(180, 26, "pay exactly 7 with coins", 14, MUT),
      coin(140, 58, 1), coin(178, 58, 3), coin(220, 58, 4)]
for k, m in enumerate(MIXES):
    y = 104 + k * 33
    els, _ = mix_row(m, 0, y, None, "on", r=12, gap=4)
    w = len(m) * 28 - 4
    cv.append(box(60, y - 16, 240, 30, P))
    cv.append(f'<g transform="translate({180 - w / 2:g} 0)">{mix_row(m, 0, y - 1, None, "hit" if len(m) == 2 else "on", r=12, gap=4)[0]}</g>')
cv.append(caption("5 different ways", 0.3, y=284, fs=18))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: five ways ----------
C = card("Count the ways to pay seven")
t_43, t_331, t_how, t_five = at(C, "four plus three"), at(C, "three plus three"), at(C, "how many"), at(C, "there are five")
q = [txt(16, 30, "coins", 13, MUT, anchor="start", cls="fade", d=0.1)]
q += [g("pop", 0.2 + 0.1 * k, coin(x, 26, v)) for k, (x, v) in enumerate([(74, 1), (110, 3), (148, 4)])]
q.append(g("pop", 0.6, box(222, 8, 130, 36, P, LIME) + bold(287, 31, "pay 7", 16, LW)))
order = [[4, 3], [3, 3, 1], [4, 1, 1, 1], [3, 1, 1, 1, 1], [1] * 7]
assert order == MIXES
rt = [t_43, t_331, t_five, t_five + 0.45, t_five + 0.9]
for k, (m, t) in enumerate(zip(order, rt)):
    y = 74 + k * 40
    q.append(g("fade", t, txt(24, y + 5, str(k + 1), 14, MUT, extra=' font-weight="600"')))
    q.append(mix_row(m, 44, y, t, "on", r=14, gap=4)[0])
    q.append(bold(346, y + 5, ["4 + 3", "3 + 3 + 1", "4 + 1×3", "3 + 1×4", "1×7"][k],
                  13, LIME if k < 2 else LW, anchor="end", cls="fade", d=t + 0.3, code=True))
q.append(caption("5 ways", t_five + 1.4, y=288, fs=17))
q.append(g("out", t_five - 0.1, txt(180, 210, "how many different mixes?", 15, LW, cls="fade", d=t_how)))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: order does not matter ----------
C = card("The order of the coins")
o_same, o_one, o_not2 = at(C, "very same coins"), at(C, "they are one way"), at(C, "not two")
o_many = at(C, "only how many")
om = [g("up", 0.4, box(16, 16, 156, 76, P) + bold(94, 40, "4 then 3", 14, LW) + mix_row([4, 3], 56, 66, None)[0]),
      g("up", 0.6, box(188, 16, 156, 76, P) + bold(266, 40, "3 then 4", 14, LW) + mix_row([3, 4], 230, 66, None)[0])]
om.append(g("fade", o_same, arrow(94, 96, 150, 128, LW) + arrow(266, 96, 210, 128, LW)))
om.append(g("pop", o_one, box(70, 132, 220, 66, P, LIME) + bold(180, 154, "one mix", 14, LIME)
            + mix_row([4, 3], 143, 178, None, "hit")[0]))
om.append(bold(180, 118, "not two", 13, CORAL, cls="fade", d=o_not2))
om.append(g("up", o_many, box(16, 210, 328, 46, P) + bold(180, 238, "1s: 0  ·  3s: 1  ·  4s: 1", 16, LW, code=True)))
om.append(caption("A mix is how many of each coin.", o_many + 0.6, y=282))
figs["SameMix"] = "\n".join(om)

# ---------- The problem: zero and none ----------
C = card("Paying nothing counts")
z_none = at(C, "take no coins")
z_but, z_five, z_ans = at(C, "but with only"), at(C, "nothing makes five"), at(C, "answer is zero")
zw = [g("up", 0.4, box(8, 14, 344, 100, P) + bold(24, 42, "amount 0", 16, LW, anchor="start", code=True)),
      g("pop", z_none, f'<rect x="24" y="58" width="150" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="6 4"/>'
        + txt(99, 83, "no coins", 14, LIME, extra=' font-weight="600"')),
      g("pop", z_none + 0.3, bold(268, 87, "1 way", 22, LIME))]
low = [box(8, 132, 344, 148, P), bold(24, 160, "amount 5", 16, LW, anchor="start", code=True),
       txt(132, 160, "only", 13, MUT), coin(168, 155, 3), coin(206, 155, 4)]
zw.append(g("up", z_but, "".join(low)))
for k, (lbl, t) in enumerate([("3 → 2 left ✗", z_five), ("4 → 1 left ✗", z_five + 0.35), ("3 + 3 = 6, too much ✗", z_five + 0.7)]):
    zw.append(bold(24, 190 + k * 24, lbl, 14, CORAL, anchor="start", cls="fade", d=t, code=True))
zw.append(g("pop", z_ans, bold(286, 224, "0 ways", 22, CORAL)))
assert change(0, [3, 4]) == 1 and change(5, [3, 4]) == 0
figs["ZeroWays"] = "\n".join(zw)

# ---------- The rules ----------
C = card("The answer can be about")
rt = [at(C, "up to three hundred"), at(C, "all different"), at(C, "answer fits"), at(C, "counting mixes one")]
rules = [("up to 300 coin types", "amount from 0 to 5,000", LIME),
         ("all coin values differ", "no value appears twice", LIME),
         ("the answer fits in 32 bits", "it can be about 2,000,000,000", LIME),
         ("counting mixes one by one", "can be far too slow ✗", CORAL)]
rl = []
for k, ((a, b, col), t) in enumerate(zip(rules, rt)):
    y = 10 + k * 70
    rl.append(g("up", t, box(8, y, 344, 60, P) + bold(24, y + 25, a, 15, LW, anchor="start")
                + bold(24, y + 47, "→ " + b, 14, col, anchor="start")))
figs["Rules"] = "\n".join(rl)

# ---------- A first guess: any coin at every step ----------
C = card("Picking any coin")
g_try, g_43, g_34, g_15, g_5 = at(C, "try each coin"), at(C, "four then three"), at(C, "three then four"), at(C, "fifteen paths"), at(C, "only five")
ac = [g("pop", 0.3, f'<circle cx="180" cy="28" r="18" fill="{LW}"/>' + bold(180, 34, "7", 17, G, code=True))]
tops = [(70, 6, 1), (180, 4, 3), (290, 3, 4)]
for k, (x, left, c) in enumerate(tops):
    ac.append(g("fade", g_try + 0.2 * k, line(180 + (x - 180) * 0.14, 42, x + (180 - x) * 0.08, 86)
                + coin((180 + x) / 2, 64, c, "on", r=11, fs=12)))
    ac.append(g("pop", g_try + 0.2 * k + 0.1, f'<circle cx="{x}" cy="102" r="16" fill="{LW}"/>' + bold(x, 108, str(left), 15, G, code=True)))
# under "4 first" take 3 next; under "3 first" take 4 next: both pay 7
for x, c, t, seq in [(290, 3, g_43, "4 then 3"), (180, 4, g_34, "3 then 4")]:
    ac.append(g("fade", t, line(x, 118, x, 160, LIME, 2.4) + coin(x, 139, c, "hit", r=11, fs=12)))
    ac.append(g("pop", t + 0.2, f'<circle cx="{x}" cy="176" r="16" fill="{LIME}"/>' + bold(x, 182, "0", 15, G, code=True)))
    ac.append(bold(x, 212, seq, 14, LIME, cls="fade", d=t + 0.3))
ac.append(g("fade", g_try + 0.8, line(70, 118, 56, 140, MUT, 1.4, "3 3") + line(70, 118, 70, 142, MUT, 1.4, "3 3") + line(70, 118, 84, 140, MUT, 1.4, "3 3")))
ac.append(readout_box(0.3, y=228, h=60))
ac.append(swap_text(110, 266, ["paths: ?", f"{ORDERS} paths"], [0.4, g_15], fs=18, fill=CORAL, code=False))
ac.append(bold(262, 266, f"{WAYS} mixes", 18, LIME, cls="fade", d=g_5))
ac.append(g("pop", g_34 + 0.6, line(198, 176, 272, 176, CORAL, 2.5, "5 4") + bold(235, 169, "same mix", 13, CORAL)))
figs["AnyCoin"] = "\n".join(ac)

# ---------- Think first: two piles ----------
C = card("Which one question")
p_look, p_some, p_never, p_each = at(C, "look at the five"), at(C, "some use a four"), at(C, "some never do"), at(C, "each pile a smaller")
with4 = [m for m in order if 4 in m]
no4 = [m for m in order if 4 not in m]
assert len(with4) == 2 and len(no4) == 3
tp = []
# start: all five in one list, then each slides into its pile
start_y = {k: 34 + k * 34 for k in range(5)}
targets = {}
for i, m in enumerate(with4):
    targets[tuple(m)] = (12, 76 + i * 36, p_some + 0.2 * i)
for i, m in enumerate(no4):
    targets[tuple(m)] = (190, 76 + i * 36, p_never + 0.2 * i)
for k, m in enumerate(order):
    tx, ty, t = targets[tuple(m)]
    r = 10.5
    w = len(m) * (2 * r + 1) - 1
    cx = tx + (158 - w) / 2
    els, _ = mix_row(m, cx, ty, None, "hit" if 4 in m else "on", r=r, gap=1)
    sx = 180 - w / 2
    inner = g("fade", 0.3 + 0.12 * k, els)
    tp.append(f'<g class="move" style="--d:{t:.2f}s;--dx:{sx - cx:.1f}px;--dy:{start_y[k] - ty}px">{inner}</g>')
tp.append(g("fade", p_some, bold(91, 50, "uses a 4", 15, LIME)))
tp.append(g("fade", p_never, bold(269, 50, "never a 4", 15, LW)))
tp.append(g("fade", p_never + 0.3, line(180, 36, 180, 178, MID, 2, "5 4")))
tp.append(g("pop", p_each, box(12, 196, 158, 60, P, LIME) + bold(91, 232, "smaller?", 17, LIME)
            + box(190, 196, 158, 60, P, LW) + bold(269, 232, "smaller?", 17, LW)))
tp.append(caption("Think about each pile on its own.", p_each + 0.5, y=282))
figs["TwoPiles"] = "\n".join(tp)

# ---------- The obvious way: drop a coin or use it again ----------
C = card("Drop a coin for good")
s_four, s_never, s_once = at(C, "start with the four"), at(C, "never use it again"), at(C, "use it once more", 0, 2)
s_each, s_both, s_ones, s_one = at(C, "each choice leaves"), at(C, "no mix lands"), at(C, "only ones are left"), at(C, "exactly one way")


def node(x, y, label, coins_txt, t, leaf=False, w=76):
    fill = P
    body = box(x - w / 2, y - 18, w, 36, fill, LIME if leaf else LW, 2, 8)
    body += bold(x, y - 2, "pay " + label, 13, LW, code=True) + txt(x, y + 13, coins_txt, 12, MUT, extra=' class="code"')
    return g("pop", t, body)


def edge(x1, y1, x2, y2, label, t, use):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    col = LIME if use else MUT
    return g("fade", t, line(x1, y1 + 18, x2, y2 - 18, col, 2) + f'<rect x="{mx - 18:g}" y="{my - 9:g}" width="36" height="18" rx="6" fill="{G}"/>'
             + bold(mx, my + 5, label, 13, col, code=True))


# (x, y): root (3 coins, 7)
t1 = s_each
t2 = s_each + (s_both - s_each) * 0.6
t3 = s_both + 0.5
tr = [node(180, 26, "7", "1, 3, 4", 0.4)]
tr += [edge(180, 26, 92, 90, "no 4", s_never, False), edge(180, 26, 270, 90, "+4", s_once, True)]
tr += [node(92, 90, "7", "1, 3", s_never + 0.2), node(270, 90, "3", "1, 3, 4", s_once + 0.2)]
tr += [edge(92, 90, 44, 154, "no 3", t1, False), edge(92, 90, 136, 154, "+3", t1 + 0.25, True),
       edge(270, 90, 270, 154, "no 4", t1 + 0.5, False)]
tr += [node(44, 154, "7", "only 1s", t1 + 0.15, True), node(136, 154, "4", "1, 3", t1 + 0.4),
       node(270, 154, "3", "1, 3", t1 + 0.65)]
tr += [edge(136, 154, 92, 218, "no 3", t2, False), edge(136, 154, 172, 218, "+3", t2 + 0.25, True),
       edge(270, 154, 252, 218, "no 3", t2 + 0.5, False), edge(270, 154, 320, 218, "+3", t2 + 0.75, True)]
tr += [node(92, 218, "4", "only 1s", t2 + 0.15, True, 68), node(172, 218, "1", "only 1s", t2 + 0.4, True, 68),
       node(252, 218, "3", "only 1s", t2 + 0.65, True, 68), node(320, 218, "0", "done", t2 + 0.9, True, 60)]
leaves = [(44, 154, "1×7"), (92, 218, "3+1111"), (172, 218, "33+1"), (252, 218, "4+111"), (320, 218, "4+3")]
assert [sum(int(ch) for ch in s.replace("+", "")) if "×" not in s else 7 for _, _, s in leaves] == [7] * 5
for k, (x, y, s) in enumerate(leaves):
    lab = {"3+1111": "3+1×4", "33+1": "3+3+1", "4+111": "4+1×3"}.get(s, s)
    tr.append(bold(x, y + 36, lab, 13, LIME, cls="pop", d=s_ones + 0.3 * k, code=True))
tr.append(caption("5 leaves, 5 mixes, none repeated.", s_one + 1.2, y=286))
figs["SplitTree"] = "\n".join(tr)

# ---------- The cost: repeated chains ----------
C = card("The same small questions")
r_41, r_ones, r_one, r_four, r_bn = at(C, "forty one calls"), at(C, "only ones left"), at(C, "paying one with"), at(C, "four times"), at(C, "three billion")
starts = [a for (n, a), prev in zip(CALLS[1:], CALLS) if n == 1 and prev == (2, a)]
assert starts == [7, 4, 1, 3]
rp = [swap_text(16, 24, ["paying 7 ...", f"paying 7: {len(CALLS)} calls"], [0.2, r_41], fs=15, anchor="start", code=False),
      txt(16, 46, "chains with only 1s left:", 13, MUT, anchor="start", cls="fade", d=r_ones)]
CX = lambda a: 34 + (7 - a) * 41
for k, a in enumerate(starts):
    y = 72 + k * 34
    t = r_ones + 0.35 * k
    body = []
    for v in range(a, -1, -1):
        dt = (a - v) * 0.06
        if v < a:
            body.append(g("fade", t + dt, line(CX(v + 1) + 13, y, CX(v) - 13, y)))
        body.append(g("pop", t + dt, f'<circle cx="{CX(v)}" cy="{y}" r="13" fill="{LW}"/>' + bold(CX(v), y + 5, str(v), 13, G, code=True)))
    rp += body
assert sum(1 for a in starts if a >= 1) == 4
rp.append(g("fade", r_one, f'<rect x="{CX(1) - 17}" y="55" width="34" height="138" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
rp.append(g("pop", r_four, bold(CX(1), 214, "4 times", 14, CORAL)))
rp.append(readout_box(r_bn - 0.7, y=228, h=60))
rp.append(txt(16, 252, "amount 5,000, same three coins", 13, MUT, anchor="start", cls="fade", d=r_bn - 0.6))
rp.append(bold(16, 276, f"{BIG_CALLS:,} calls", 17, CORAL, anchor="start", cls="fade", d=r_bn, code=True))
figs["Repeats"] = "\n".join(rp)

# ---------- the grid ----------
GX, GW, GG, GH = 78, 31, 3, 30
GY = [58, 92, 126, 160]
RL = ["none", "1", "1, 3", "1, 3, 4"]


def gx(a):
    return GX + a * (GW + GG)


def gcell(n, a, v, state="on", cls="", d=None):
    return cell(gx(a), GY[n], GW, GH, v, state, 15, cls, d)


def grid_frame(d=0.2):
    out = [txt(12, 30, "coins", 13, MUT, anchor="start", cls="fade", d=d),
           txt(gx(0), 30, "amount", 13, MUT, anchor="start", cls="fade", d=d)]
    out += [txt(gx(a) + GW / 2, 50, str(a), 13, MUT, extra=' font-weight="600"', cls="fade", d=d) for a in range(8)]
    out += [bold(68, GY[n] + 20, RL[n], 13, LW, anchor="end", cls="fade", d=d, code=True) for n in range(4)]
    out += [g("fade", d, gcell(n, a, "", "panel")) for n in range(4) for a in range(8)]
    return out


# ---------- The key idea: each question has a cell ----------
C = card("Answer each question once")
k_q, k_coins, k_left = at(C, "a question is"), at(C, "which coins"), at(C, "how much is left")
k_place, k_knap, k_dp = at(C, "a place in a grid"), at(C, "this is the knapsack"), at(C, "solved with dynamic")
k_fill, k_deep = at(C, "fill the grid"), at(C, "no deep calls")
sg = grid_frame(0.2)
sg.append(g("fade", k_coins, f'<rect x="10" y="{GY[2]}" width="62" height="{GH}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
sg.append(g("fade", k_left, ring(gx(4), 37, GW, 18, LIME, 2)))
sg.append(g("pop", k_place, gcell(2, 4, "?", "hit")))
for n in range(4):
    for a in range(8):
        if (n, a) != (2, 4):
            sg.append(g("fade", k_fill + (n * 8 + a) * 0.04, f'<circle cx="{gx(a) + GW / 2}" cy="{GY[n] + GH / 2}" r="3" fill="{MUT}"/>'))
sg.append(g("up", k_knap, box(8, 204, 344, 56, P, LIME) + bold(24, 228, "knapsack, Part 20", 14, LIME, anchor="start")))
sg.append(bold(24, 249, "dynamic programming, Part 24", 14, LW, anchor="start", cls="fade", d=k_dp))
sg.append(caption("Small to big: every cell is ready in time.", k_deep, y=284, fs=14))
figs["SaveGrid"] = "\n".join(sg)

# ---------- Why it works: above plus left ----------
C = card("Each cell adds")
w_take, w_no, w_three, w_with, w_left, w_two, w_sum = (at(C, "take seven"), at(C, "mixes with no four"), at(C, "three of them"),
                                                       at(C, "mixes with a four"), at(C, "leave three"), at(C, "there are two"), at(C, "three plus two"))
al = grid_frame(0.2)
al += [gcell(n, a, ROWS[n][a], "on", "fade", 0.3) for n in (0, 1, 2) for a in range(8)]
al += [gcell(3, a, ROWS[3][a], "on", "fade", 0.3) for a in range(7)]
al.append(g("pop", w_take, gcell(3, 7, "?", "panel") + ring(gx(7), GY[3], GW, GH, LIME)))
al.append(gcell(3, 7, 5, "hit", "pop", w_sum))
al.append(g("pop", w_no, ring(gx(7), GY[2], GW, GH, LW)))
al.append(g("fade", w_no, arrow(gx(7) + GW / 2, GY[2] + 22, gx(7) + GW / 2, GY[3] + 4, LW, 2.5, 6)))
al.append(g("pop", w_left, ring(gx(3), GY[3], GW, GH, LIME)))
al.append(g("fade", w_with, f'<path d="M{gx(3) + GW / 2} {GY[3] + GH + 4} Q{(gx(3) + gx(7)) / 2 + GW / 2} {GY[3] + GH + 36} {gx(7) + GW / 2 - 4} {GY[3] + GH + 6}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + f'<path d="M{gx(7) + GW / 2} {GY[3] + GH + 2} l-9 3 l5 7 Z" fill="{LIME}"/>' + coin((gx(3) + gx(7)) / 2 + GW / 2, GY[3] + GH + 21, 4, "hit", r=10, fs=12)))
al.append(g("up", w_three, box(8, 232, 168, 56, P) + bold(92, 252, "no 4: 3 mixes", 13, LW) + txt(92, 275, "3+3+1, 3+1×4, 1×7", 12, MUT, extra=' class="code"')))
al.append(g("up", w_two, box(184, 232, 168, 56, P, LIME) + bold(268, 252, "with a 4: 2 mixes", 13, LIME) + txt(268, 275, "4+3, 4+1×3", 12, MUT, extra=' class="code"')))
al.append(bold(346, 30, "3 + 2 = 5", 16, LIME, anchor="end", cls="pop", d=w_sum, code=True))
figs["AboveLeft"] = "\n".join(al)

# ---------- The walk: fill the grid ----------
C = card("Fill the grid one coin")
f_none, f_ones = at(C, "with no coins"), at(C, "with ones")
f_three, f_add = at(C, "now threes"), at(C, "adds the one three")
f_345, f_two, f_67, f_get3 = at(C, "three four and five", 0), at(C, "get two ways"), at(C, "six and seven"), at(C, "seven get three")
f_four, f_45, f_6, f_7, f_five = at(C, "now fours"), at(C, "four and five get", 0, 2), at(C, "six gets four"), at(C, "seven gets five"), at(C, "seven gets five", 2)
# time each cell lands
tm = {(0, 0): f_none + 0.2}
for a in range(1, 8):
    tm[0, a] = f_none + 0.5 + a * 0.05
for a in range(8):
    tm[1, a] = f_ones + 0.14 * a
for a in range(3):
    tm[2, a] = f_three + 0.1 * a
tm[2, 3], tm[2, 4], tm[2, 5] = f_345, f_345 + 0.4, f_345 + 0.8
tm[2, 6], tm[2, 7] = f_67 + 0.1, f_67 + 0.7
for a in range(4):
    tm[3, a] = f_four + 0.1 * a
tm[3, 4], tm[3, 5], tm[3, 6], tm[3, 7] = f_45 + 0.2, f_45 + 0.7, f_6 + 0.2, f_five
assert tm[2, 5] < tm[2, 6] and tm[2, 7] < tm[3, 0] and tm[3, 5] < tm[3, 6] < tm[3, 7]
gw = grid_frame(0.2)
for (n, a), t in sorted(tm.items()):
    gw.append(gcell(n, a, ROWS[n][a], "hit" if (n, a) == (3, 7) else "on", "pop", t))
# read arrows: for each cell that adds a left value, show source ring and arc while it lands
adds = [(2, a) for a in range(3, 8)] + [(3, a) for a in range(4, 8)]
for i, (n, a) in enumerate(adds):
    c = COINS[n - 1]
    t = tm[n, a] - 0.1
    nxt = tm[adds[i + 1]] - 0.15 if i + 1 < len(adds) and adds[i + 1][0] == n else t + 1.1
    src = a - c
    assert ROWS[n][a] == ROWS[n - 1][a] + ROWS[n][src]
    y = GY[n] + GH
    x1, x2 = gx(src) + GW / 2, gx(a) + GW / 2
    body = ring(gx(src), GY[n], GW, GH, LIME, 2) + ring(gx(a), GY[n - 1], GW, GH, LW, 2)
    body += f'<path d="M{x1} {y + 3} Q{(x1 + x2) / 2} {y + 27} {x2} {y + 3}" fill="none" stroke="{LIME}" stroke-width="2.2"/>'
    body += f'<circle cx="{x2}" cy="{y + 3}" r="3.5" fill="{LIME}"/>'
    gw.append(flash(body, t, nxt))
gw.append(readout_box(0.3, y=216, h=48))
lines, times = ["no coins: only 0 can be paid"], [f_none]
lines.append("ones: every amount, 1 way"); times.append(f_ones)
lines.append("threes: copy above, add 3 to the left"); times.append(f_three)
for n, a in adds:
    lines.append(f"{a}: {ROWS[n - 1][a]} above + {ROWS[n][a - COINS[n - 1]]} left = {ROWS[n][a]}")
    times.append(tm[n, a] - 0.1)
assert all(x < y for x, y in zip(times, times[1:])), times
gw.append(swap_text(180, 246, lines, times, fs=14, code=False))
gw.append(caption("Seven can be paid in 5 ways.", tm[3, 7] + 0.6, y=286))
figs["GridWalk"] = "\n".join(gw)

# ---------- One row ----------
C = card("One row is enough")
o_copy, o_keep, o_start = at(C, "starts as a copy"), at(C, "keep one row"), at(C, "one way to pay zero")
o_ones, o_threes, o_fours, o_five, o_left = at(C, "ones turn"), at(C, "threes update"), at(C, "fours update"), at(C, "reads five"), at(C, "going left to right")
OW, OG, OY = 37, 5, 128
OX = (360 - (8 * (OW + OG) - OG)) / 2


def ox(a):
    return OX + a * (OW + OG)


orw = [txt(ox(a) + OW / 2, OY + 54, str(a), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2) for a in range(8)]
orw += [g("fade", 0.2, cell(ox(a), OY, OW, 36, "", "panel", 16)) for a in range(8)]
# history of each cell: (time, value)
hist = {a: [(o_start - 0.2 + 0.04 * a, 1 if a == 0 else 0)] for a in range(8)}
passes = [(1, o_ones, o_threes - 0.2), (3, o_threes, o_fours - 0.2), (4, o_fours, o_five + 0.1)]
dp = [1] + [0] * 7
steps = []
for k, (c, t0, t1) in enumerate(passes):
    span = (t1 - t0 - 0.3) / (8 - c)
    for i, a in enumerate(range(c, 8)):
        t = t0 + 0.25 + span * i
        if k == 2 and a == 7:
            t = o_five
        dp[a] += dp[a - c]
        hist[a].append((t, dp[a]))
        steps.append((c, a, t, span))
assert dp == ROWS[3]
for a in range(8):
    h = hist[a]
    vals, tms = [str(v) for _, v in h], [t for t, _ in h]
    assert all(x < y for x, y in zip(tms, tms[1:])), (a, tms)
    orw.append(f'<rect class="pop" style="--d:{tms[0]:.2f}s" x="{ox(a)}" y="{OY}" width="{OW}" height="36" rx="5" fill="{LW}"/>')
    orw.append(swap_text(ox(a) + OW / 2, OY + 24, vals, tms, fs=17, fill=G))
orw.append(g("pop", o_five + 0.2, f'<rect x="{ox(7)}" y="{OY}" width="{OW}" height="36" rx="5" fill="{LIME}"/>' + bold(ox(7) + OW / 2, OY + 24, "5", 17, G, code=True)))
for i, (c, a, t, span) in enumerate(steps):
    x1, x2 = ox(a - c) + OW / 2, ox(a) + OW / 2
    body = arc(x1, x2 - 3, OY - 3, {1: 14, 3: 30, 4: 36}[c], LIME, 2.4) + ring(ox(a), OY, OW, 36, LIME, 2)
    end = steps[i + 1][2] - 0.05 if i + 1 < len(steps) else t + 0.8
    orw.append(flash(body, t - 0.05, end))
for k, (c, t0, _) in enumerate(passes):
    x = 122 + k * 58
    orw.append(g("pop", 0.3 + 0.1 * k, coin(x, 26, c, "off")))
    nxt = passes[k + 1][1] if k < 2 else o_five + 0.9
    orw.append(flash(coin(x, 26, c, "hit"), t0, nxt))
orw.append(txt(16, 31, "pass", 13, MUT, anchor="start", cls="fade", d=0.2))
orw.append(readout_box(0.3, y=200, h=48))
orw.append(swap_text(180, 230, ["copy the row above, change it in place", "start: 1 way to pay 0", "coin 1: add the cell 1 back",
                                "coin 3: add the cell 3 back", "coin 4: add the cell 4 back", "the last cell: 5 ways"],
                     [o_copy, o_start - 0.2, o_ones, o_threes, o_fours, o_five], fs=14, code=False))
orw.append(caption("Left to right: a coin can repeat.", o_left, y=282))
figs["OneRow"] = "\n".join(orw)

# ---------- The code ----------
C = card("Coins on the outside")
code_lines = source_lines("change")
assert len(code_lines) == 6
cw = code_window(code_lines, y0=14, fs=14, lh=28, d0=0.2)
ct = [at(C, "start with one way"), at(C, "coins one at a time"), at(C, "each amount from"), at(C, "add the ways"), at(C, "last cell")]
hl = [(1, 1, ct[0], ct[1]), (2, 1, ct[1], ct[2]), (3, 1, ct[2], ct[3]), (4, 1, ct[3], ct[4]), (5, 1, ct[4], None)]
bars = []
for li, n, t0, t1 in hl:
    y = 14 + 44 + li * 28
    bars.append(flash(f'<rect x="14" y="{y - 19}" width="332" height="27" rx="5" fill="{MID}"/>', t0, t1 - 0.05 if t1 else None))
head, rest = cw.split("<text", 1)
figs["Code"] = head + "\n".join(bars) + "\n<text" + rest + "\n" + caption("change(7, [1, 3, 4]) returns 5", ct[4] + 0.6, y=276, color=MUT, fs=14)

# ---------- Watch out: swapped loops ----------
C = card("Swap the two loops")
x_out, x_each, x_cell, x_9, x_4, x_2, x_15, x_both = (at(C, "amounts outside"), at(C, "each cell tries"), at(C, "cell seven then"),
    at(C, "adds nine four and two", 1), at(C, "adds nine four and two", 2), at(C, "adds nine four and two", 4), at(C, "fifteen"), at(C, "climbing stairs counts"))
ORD = [count_orders(a, COINS) for a in range(8)]
assert ORD == [1, 1, 1, 2, 4, 6, 9, 15] and [ORD[6], ORD[4], ORD[3]] == [9, 4, 2]
sl = [bold(16, 28, "amounts outside, coins inside", 14, CORAL, anchor="start", cls="fade", d=x_out)]
SY = 116
sl += [txt(ox(a) + OW / 2, SY + 54, str(a), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2) for a in range(8)]
for a in range(7):
    sl.append(cell(ox(a), SY, OW, 36, ORD[a], "on", 17, "pop", x_each + 0.18 * a))
sl.append(g("fade", 0.3, cell(ox(7), SY, OW, 36, "?", "panel", 16)))
for k, (c, t) in enumerate(zip([1, 3, 4], [x_9, x_4, x_2])):
    src = 7 - c
    h = {1: 14, 3: 28, 4: 38}[c]
    x1, x2 = ox(src) + OW / 2, ox(7) + OW / 2
    sl.append(g("fade", t, arc(x1, x2 - 4 * k, SY - 2, h, CORAL, 2.2) + coin(x1 + (x2 - x1) * 0.35, SY - 2 - 0.91 * h, c, "bad", r=9, fs=12)))
    sl.append(g("pop", t + 0.05, ring(ox(src), SY, OW, 36, CORAL, 2)))
sl.append(cell(ox(7), SY, OW, 36, 15, "bad", 17, "pop", x_15))
sl.append(bold(180, 200, "9 + 4 + 2 = 15", 18, CORAL, cls="fade", d=x_15, code=True))
sl.append(g("up", x_both, box(8, 214, 344, 44, P) + bold(180, 242, "right for climbing stairs, wrong for coins", 14, LW)))
sl.append(caption("Coins outside counts each mix once: 5.", x_both + 0.9, y=284, fs=14))
figs["SwappedLoops"] = "\n".join(sl)

# ---------- The cost ----------
C = card("From billions of calls")
c_amt, c_plain, c_row, c_lim = at(C, "for an amount"), at(C, "plain recursion makes"), at(C, "the row needs"), at(C, "at the limits")
LIM = 300 * 5000


def bar_w(v):
    return max(3, round(328 * v / BIG_CALLS))


cs = [txt(180, 26, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion, amount 5,000", 13, MUT, anchor="start", cls="fade", d=c_amt),
      f'<rect class="grow" style="--d:{c_plain + 0.1:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{BIG_CALLS:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_plain + 0.9),
      txt(16, 146, "one row, amount 5,000, 3 coins", 13, MUT, anchor="start", cls="fade", d=c_row),
      f'<rect class="grow" style="--d:{c_row + 0.1:.2f}s" x="16" y="154" width="{bar_w(ROW_STEPS)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{ROW_STEPS:,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_row + 0.3),
      txt(16, 210, "at the limits: 300 coins × 5,000", 13, MUT, anchor="start", cls="fade", d=c_lim),
      f'<rect class="grow" style="--d:{c_lim + 0.1:.2f}s" x="16" y="218" width="{bar_w(LIM)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 236, f"at most {LIM:,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_lim + 0.3),
      caption("Tiny bars are drawn at least 3 px wide.", c_lim + 1.5, y=278, color=MUT, fs=13)]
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
assert CODE_SHOWN
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
