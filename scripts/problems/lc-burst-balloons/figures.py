"""Generate the lc-burst-balloons short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-burst-balloons/figures.py src/components/shorts/figures/lc-burst-balloons [draft.yaml]
The YAML defaults to the published one; pass a draft to draw the figures before the YAML goes live.
Walk timings come from public/shorts/lc-burst-balloons/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import itertools, json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (gap_trace, gap_tries, leftover_tries, max_coins, max_coins_orders,  # noqa: E402
                      max_coins_smallest_first, next_door_bug, order_calls, play, pop_pay, real_order,
                      smallest_first_order)

OUT = sys.argv[1]
SLUG = "lc-burst-balloons"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
ROW = [1, 7, 3, 2]
V = [1] + ROW + [1]
BEST, STEPS = gap_trace(ROW)
OPTS = {gap: o for gap, o, _, _ in STEPS}
PICK = {gap: ks[0] for gap, _, _, ks in STEPS}
assert all(len(ks) == 1 for *_, ks in STEPS)
assert max_coins(ROW) == max_coins_orders(ROW) == BEST[0, 5] == 70 and PICK[0, 5] == 2

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(YAML))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "") for w in s.split()]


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
    p = toks(phrase)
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


# ---------- helpers (from the two-pointers, island and knapsack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order, each the offset before that hop; inner is drawn at the last position."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=False):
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
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def status_panel(y, texts, times, final_fill=LIME, d0=0.2, h=44, fs=15):
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="16" y="{y}" width="328" height="{h}" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def tri(cx, cy, direction, color=LIME, r=6):
    pts = {"up": [(cx, cy - r), (cx - r, cy + r * 0.6), (cx + r, cy + r * 0.6)],
           "down": [(cx, cy + r), (cx - r, cy - r * 0.6), (cx + r, cy - r * 0.6)],
           "left": [(cx - r, cy), (cx + r * 0.6, cy - r), (cx + r * 0.6, cy + r)],
           "right": [(cx + r, cy), (cx - r * 0.6, cy - r), (cx - r * 0.6, cy + r)]}[direction]
    return f'<path d="M{pts[0][0]:g} {pts[0][1]:g} L{pts[1][0]:g} {pts[1][1]:g} L{pts[2][0]:g} {pts[2][1]:g} Z" fill="{color}"/>'


def cross(cx, cy, r=9, d=0.0, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    hl_d = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * 7.85 <= 346, (ind, parts)
        if i in hl:
            t_hl = hl_d[hl.index(i)] if isinstance(hl_d, (list, tuple)) else hl_d
            out.append(f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while", "continue"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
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
    CODE_SHOWN.extend(l for l in body if l.strip())
    return body, [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


def line_of(body, piece):
    hits = [i for i, l in enumerate(body) if piece in l]
    assert len(hits) == 1, (piece, hits)
    return hits[0]


figs = {}

# ---------- balloons, walls and pops ----------
PITCH = 60


def px(i, x0=30, pitch=PITCH):
    """Centre of post i: 0 is the left wall, 1 to 4 are the balloons, 5 is the right wall."""
    return x0 + i * pitch


def bal(x, y, v, state="on", r=20, fs=None, string=True):
    fs = fs or (19 if r >= 18 else 15)
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    b = y + r * 1.12
    s = f'<path d="M{x:g} {b + 5:g} q4 5 0 10 q-4 5 0 9" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-linecap="round"/>' if string else ""
    return (s + f'<path d="M{x:g} {b - 2:g} l-5 8 h10 Z" fill="{fill}"/>'
            f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r}" ry="{r * 1.12:g}" fill="{fill}"/>'
            f'<text class="code" x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def ghost(x, y, v, r=20, fs=None):
    """What is left to see of a popped balloon: a dashed outline and its number."""
    fs = fs or (17 if r >= 18 else 14)
    return (f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r - 2}" ry="{(r - 2) * 1.12:g}" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4" opacity=".7"/>'
            f'<text class="code" x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{MUT}" opacity=".75">{v}</text>')


def wall(x, y, h=50, w=26, fill=MID, ink=LW, edge=MUT):
    t = y - h / 2
    bricks = "".join(f'<path d="M{x - w / 2:g} {t + h * k / 4:g} H{x + w / 2:g}" stroke="{edge}" stroke-width="1" opacity=".5"/>' for k in (1, 3))
    bricks += "".join(f'<path d="M{x + dx:g} {t + h * a / 4:g} V{t + h * (a + 1) / 4:g}" stroke="{edge}" stroke-width="1" opacity=".5"/>' for dx, a in ((-4, 0), (4, 3)))
    return (f'<rect x="{x - w / 2:g}" y="{t:g}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>' + bricks
            + f'<text class="code" x="{x:g}" y="{y + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">1</text>')


def walls(y, x0=30, pitch=PITCH):
    return wall(px(0, x0, pitch), y) + wall(px(5, x0, pitch), y)


def burst(x, y, t, r=20, color=LIME):
    rays = ""
    for k in range(8):
        a = math.pi * k / 4 + 0.2
        rays += f'<line x1="{x + math.cos(a) * r * 0.65:.1f}" y1="{y + math.sin(a) * r * 0.65:.1f}" x2="{x + math.cos(a) * r * 1.25:.1f}" y2="{y + math.sin(a) * r * 1.25:.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
    return g("out", t + 0.4, g("pop", t, rays))


def popping(x, y, v, t, r=20, state="on", string=True, leave=True):
    """A balloon that pops at time t and leaves its dashed outline."""
    out = g("out", t, bal(x, y, v, state, r, string=string)) + burst(x, y, t, r)
    return out + (g("fade", t + 0.3, ghost(x, y, v, r)) if leave else "")


def halo(x, y, r=20, color=LIME, w=3):
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r + 5}" ry="{r * 1.12 + 5:g}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def wall_halo(x, y, color=LIME, w=3, h=50):
    return f'<rect x="{x - 18:g}" y="{y - h / 2 - 5:g}" width="36" height="{h + 10}" rx="7" fill="none" stroke="{color}" stroke-width="{w}"/>'


def post_halo(i, y, color=LIME, x0=30, pitch=PITCH):
    return wall_halo(px(i, x0, pitch), y, color) if i in (0, 5) else halo(px(i, x0, pitch), y, 20, color)


def box(x, y, w, h, stroke=None, rx=10, fill=P, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def coin(x, y, v, d, color=LIME, fs=15):
    """A price tag."""
    w = 14 + 9.2 * len(str(v))
    return g("pop", d, f'<rect x="{x - w / 2:g}" y="{y - 12:g}" width="{w:g}" height="24" rx="12" fill="{color}"/>'
             f'<text class="code" x="{x:g}" y="{y + 5.4:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{G}">{v}</text>')


def under(x1, x2, y, color=LIME, w=2.5):
    """A bracket below a stretch of balloons."""
    return f'<path d="M{x1:g} {y - 7:g} V{y:g} H{x2:g} V{y - 7:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def mul(a, b, c):
    return f"{a} × {b} × {c}"


# ---------- Cover ----------
figs["Cover"] = "\n".join([
    bold(180, 34, "pop them all, one at a time", 15, MUT),
    walls(104), *[bal(px(i), 104, V[i], "on", 23, 21) for i in range(1, 5)],
    box(76, 182, 208, 62, LIME, 14),
    txt(180, 205, "most coins you can earn", 14, MUT),
    bold(180, 234, "70", 24, LIME, code=True)])

# ---------- The problem: one pop ----------
C = card("A pop pays three")
t_pop, t_nb = at(C, "pop the three"), at(C, "seven and two")
t_mul, t_coins = at(C, "seven times three"), at(C, "pays forty two")
t_close, t_wall = at(C, "row closes up"), at(C, "there is a wall")
t_one = at(C, "counts as one")
y = 74
op = [bold(180, 24, "each pop: left × itself × right", 15, MUT, cls="fade", d=0.2)]
# after the pop the row closes up: 1 and 7 move right, 2 moves left (final places are drawn, move brings them there)
for i, dx in ((1, 30), (2, 30), (4, -30)):
    op.append(f'<g class="move" style="--d:{t_close:.2f}s;--dx:{-dx}px">{bal(px(i) + dx, y, V[i])}</g>')
op.append(g("out", t_close - 0.2, g("pop", t_nb, halo(px(2), y)) + g("pop", t_nb + 0.45, halo(px(4), y))))
op.append(g("out", t_coins, g("fade", t_pop, halo(px(3), y, 20, CORAL))))
op.append(popping(px(3), y, 3, t_coins, leave=False))
op.append(g("fade", t_wall, wall(px(0) + 30, y)) + g("fade", t_wall + 0.2, wall(px(5) - 30, y)))
op.append(g("pop", t_one, wall_halo(px(0) + 30, y)) + g("pop", t_one + 0.15, wall_halo(px(5) - 30, y)))
op.append(box(40, 140, 280, 82))
for k, (v, name, t) in enumerate([(7, "left", t_mul), (3, "itself", t_mul + 0.75), (2, "right", t_mul + 1.5)]):
    x = 76 + 60 * k
    op.append(bold(x, 178, str(v), 24, LW, cls="pop", d=t, code=True))
    op.append(txt(x, 204, name, 13, MUT, cls="fade", d=t))
    if k < 2:
        op.append(bold(x + 30, 177, "×", 18, MUT, cls="fade", d=t + 0.4))
op.append(bold(228, 178, "=", 20, MUT, cls="fade", d=t_coins))
op.append(bold(272, 179, "42", 28, LIME, cls="pop", d=t_coins + 0.1, code=True))
op.append(txt(272, 204, "coins", 13, LIME, cls="fade", d=t_coins + 0.1))
op.append(swap_text(180, 262, ["", "7 now sits next to 2", "a wall counts as 1"], [0.1, t_close + 0.2, t_wall + 0.2], fs=16, final_fill=LIME))
assert 7 * 3 * 2 == 42
figs["OnePop"] = "\n".join(op)


# ---------- a row that pops in an order, with a price under each balloon ----------
def played_row(order, times, y, pay_y, x0=30, badge_nums=True, start=0.2):
    out = [walls(y)]
    pays = play(ROW, order)
    for n, (i, t, p) in enumerate(zip(order, times, pays), 1):
        x = px(i + 1)
        out.append(popping(x, y, ROW[i], t))
        out.append(coin(x, pay_y, p, t + 0.25))
        if badge_nums:
            out.append(g("fade", t + 0.25, f'<circle cx="{x + 19}" cy="{y - 21}" r="9" fill="{LW}"/>'
                         f'<text class="code" x="{x + 19}" y="{y - 16.6:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{n}</text>'))
    return out, pays


# ---------- The problem: two orders ----------
C = card("The order changes")
ta = [at(C, "seven twenty one six and two", w) for w in (0, 1, 3, 5)]
ta_sum = at(C, "that is thirty six")
tb = [at(C, "with the three", 2), at(C, "then the two", 2), at(C, "the one and the seven", 1), at(C, "the one and the seven", 4)]
tb_pay = at(C, "that earns forty two")
tb_sum = at(C, "seventy coins is")
ORDER_B = [2, 3, 0, 1]
ra, pa = played_row([0, 1, 2, 3], ta, 58, 104)
rb, pb = played_row(ORDER_B, tb, 188, 234)
assert pa == [7, 21, 6, 2] and sum(pa) == 36 and pb == [42, 14, 7, 7] and sum(pb) == 70
figs["TwoOrders"] = "\n".join(
    [bold(16, 20, "left to right", 14, MUT, anchor="start", cls="fade", d=0.2)] + ra
    + [bold(344, 20, "36 coins", 16, CORAL, anchor="end", cls="pop", d=ta_sum)]
    + [f'<line x1="14" y1="130" x2="346" y2="130" stroke="{MID}" stroke-width="2"/>',
       bold(16, 150, "3, then 2, 1 and 7", 14, MUT, anchor="start", cls="fade", d=tb[0] - 0.5)] + rb
    + [bold(344, 150, "70 coins", 16, LIME, anchor="end", cls="pop", d=tb_sum),
       caption("Same balloons, almost twice the coins.", tb_sum + 1.0, y=278)])

# ---------- The rules ----------
C = card("Up to three hundred")
tr1, tr2 = at(C, "three hundred balloons have"), at(C, "the numbers run")
tr3, tr4 = at(C, "the two walls"), at(C, "a zero pays")
tr4b = at(C, "popping it lets")
rl = []
for k, (t, a, b) in enumerate([(tr1, "1 to 300 balloons", "far too many orders to try"),
                               (tr2, "numbers from 0 to 100", "a pop never costs you coins"),
                               (tr3, "the two walls count as 1", "and they never pop")]):
    yy = 8 + 58 * k
    rl.append(g("up", t, box(8, yy, 344, 50) + bold(24, yy + 21, a, 15, LW, anchor="start") + bold(24, yy + 41, "→ " + b, 14, LIME, anchor="start")))
rl.append(g("up", tr4, box(8, 182, 344, 106)))
yy = 226
assert play([4, 0, 6], [1, 0, 2]) == [0, 24, 6]
rl.append(f'<g class="fade" style="--d:{tr4 + 0.1:.2f}s"><g class="move" style="--d:{tr4b + 0.4:.2f}s;--dx:-24px">{bal(84, yy, 4)}</g>'
          f'<g class="move" style="--d:{tr4b + 0.4:.2f}s;--dx:24px">{bal(132, yy, 6)}</g>{popping(108, yy, 0, tr4b, leave=False)}</g>')
rl.append(bold(196, 214, "0 pays nothing", 15, LW, anchor="start", cls="fade", d=tr4 + 0.2))
rl.append(bold(196, 238, "then 4 meets 6", 15, LIME, anchor="start", cls="fade", d=tr4b + 0.7))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: tangled sides ----------
C = card("What happens to the two")
t7, t_touch = at(C, "seven goes first"), at(C, "now the one")
t_dep, t_sides, t_apart = at(C, "the one pays three"), at(C, "the left side"), at(C, "keep them apart")
y = 80
tg = [walls(y), bal(px(1), y, 1), popping(px(2), y, 7, t7 + 0.3), bal(px(3), y, 3), bal(px(4), y, 2)]
tg.append(g("fade", t_touch, f'<path d="M{px(1) + 14} {y - 24} Q{px(2)} {y - 66} {px(3) - 14} {y - 24}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 4"/>'
            + bold(px(2), 24, "now they touch", 14, CORAL)))
tg.append(g("fade", t_sides, under(px(1) - 22, px(1) + 22, 136, LW) + bold(px(1), 156, "left side", 14, LW)
            + under(px(3) - 22, px(4) + 22, 136, LW) + bold((px(3) + px(4)) / 2, 156, "right side", 14, LW)))
tg.append(g("fade", t_dep, box(30, 176, 300, 66)))
t_two = at(C, "but only two")
assert pop_pay([1, 3, 2], 0) == 3 and pop_pay([1, 2], 0) == 2
tg += [txt(48, 200, "the price of 1 needs its right neighbour", 14, MUT, anchor="start", cls="fade", d=t_dep),
                      bold(48, 226, "1 × 1 × ?", 18, CORAL, anchor="start", cls="pop", d=t_dep + 0.3, code=True)]
tg.append(bold(238, 226, "3 coins", 14, LW, anchor="end", cls="fade", d=t_dep + 0.6))
tg.append(bold(312, 226, "or 2 coins", 14, CORAL, anchor="end", cls="fade", d=t_two + 0.2))
tg.append(caption("Could anything keep them apart?", t_apart - 0.5, y=276))
figs["Tangled"] = "\n".join(tg)

# ---------- Think first: prices move ----------
C = card("Which pop can you price")
tm1, tm42 = at(C, "pop the three now"), at(C, "pays forty two")
tm7, tm6 = at(C, "pop the seven first"), at(C, "pays only six")
tm_four, tm_which = at(C, "one of the four pops"), at(C, "which one", 0, 1)
y = 96
mv = [walls(y), bal(px(1), y, 1), popping(px(2), y, 7, tm7 + 0.4), bal(px(3), y, 3), bal(px(4), y, 2)]
mv.append(g("fade", tm1, halo(px(3), y)))
mv.append(g("out", tm7 + 0.2, coin(px(3), 44, 42, tm42 + 0.2, fs=17)))
mv.append(coin(px(3), 44, 6, tm6 + 0.3, CORAL, fs=17))
mv.append(swap_text(180, 22, ["", "7 × 3 × 2", "1 × 3 × 2"], [0.1, tm1 + 0.4, tm7 + 0.9], fs=16, code=True, final_fill=CORAL))
mv.append(bold(180, 168, "any order has four pops", 14, MUT, cls="fade", d=tm_four))
for k, name in enumerate(["1st", "2nd", "3rd", "4th"]):
    x = 60 + 80 * k
    mv.append(g("up", tm_four + 0.15 * k, box(x - 33, 182, 66, 62, MID) + txt(x, 202, name, 14, MUT)))
    mv.append(bold(x, 232, "?", 22, LIME, cls="pop", d=tm_four + 0.5 + 0.15 * k))
mv.append(caption("One of them has a price you already know.", at(C, "price you already know"), y=278))
figs["MovingPrice"] = "\n".join(mv)

# ---------- The obvious way: small ones first ----------
C = card("Popping the small")
SMALL = smallest_first_order(ROW)
assert SMALL == [0, 3, 2, 1] and max_coins_smallest_first(ROW) == 41
ts = [at(C, "pop the one", 2), at(C, "the two for six", 1), at(C, "the three for", 1), at(C, "and the seven for", 2)]
ts_sum, ts_far = at(C, "that is forty one"), at(C, "far below")
rs, ps = played_row(SMALL, ts, 70, 118)
assert ps == [7, 6, 21, 7]
sf = [bold(180, 22, "smallest number first", 15, CORAL, cls="fade", d=0.2)] + rs
sf += [txt(16, 164, "smallest first", 13, MUT, anchor="start", cls="fade", d=ts_sum),
       f'<rect class="grow" style="--d:{ts_sum:.2f}s" x="16" y="172" width="{280 * 41 / 70:.0f}" height="26" rx="5" fill="{CORAL}"/>',
       bold(16 + 280 * 41 / 70 + 10, 191, "41", 17, CORAL, anchor="start", cls="fade", d=ts_sum + 0.4, code=True),
       txt(16, 222, "best order", 13, MUT, anchor="start", cls="fade", d=ts_far),
       f'<rect class="grow" style="--d:{ts_far:.2f}s" x="16" y="230" width="280" height="26" rx="5" fill="{LIME}"/>',
       bold(306, 249, "70", 17, LIME, anchor="start", cls="fade", d=ts_far + 0.4, code=True)]
figs["SmallFirst"] = "\n".join(sf)


# ---------- The obvious way: every next pop ----------
def chip(x, y, vals, state="on", w=None, h=30, fs=15, step=17):
    """A short row of numbers as one chip."""
    w = w or (len(vals) * step + 12)
    fill, ink, st = {"on": (LW, G, None), "hit": (LIME, G, None), "panel": (P, LW, MID), "bad": (CORAL, INK, None)}[state]
    s = f' stroke="{st}" stroke-width="1.5"' if st else ""
    out = f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w:g}" height="{h}" rx="8" fill="{fill}"{s}/>'
    for k, v in enumerate(vals):
        out += f'<text class="code" x="{x + (k - (len(vals) - 1) / 2) * step:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>'
    return out


C = card("Try every balloon as the next")
tn_c = [at(C, "the one the seven the three or the two", w) for w in (1, 3, 5, 8)]
tn_ask, tn_add, tn_best = at(C, "ask the same question"), at(C, "add what the pop"), at(C, "keep the best total")
FIRST = [(ROW[i], pop_pay(ROW, i), ROW[:i] + ROW[i + 1:]) for i in range(4)]
RESTS = [max_coins_orders(rest) for *_, rest in FIRST]
assert [p + r for (_, p, _), r in zip(FIRST, RESTS)] == [70, 33, 70, 41]
np_ = [chip(180, 28, ROW, "on", h=34, fs=18, step=24)]
for k, ((v, pay, rest), best) in enumerate(zip(FIRST, RESTS)):
    x = 48 + 88 * k
    np_.append(g("fade", tn_c[k], f'<line x1="{180 + (x - 180) * 0.2:.1f}" y1="47" x2="{x:g}" y2="136" stroke="{MUT}" stroke-width="2"/>'))
    np_.append(g("pop", tn_c[k], bal(180 + (x - 180) * 0.78, 100, v, "hit", 15, string=False)))
    np_.append(g("up", tn_c[k] + 0.2, chip(x, 152, rest, "on", w=70)))
    np_.append(g("fade", tn_ask + 0.1 * k, "".join(f'<line x1="{x}" y1="168" x2="{x + dx}" y2="180" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="2 3"/>' for dx in (-16, 0, 16))))
    np_.append(bold(x, 197, f"best {best}", 14, LW, cls="fade", d=tn_ask + 0.3 + 0.1 * k))
    np_.append(bold(x, 222, f"+ {pay} paid", 14, MUT, cls="fade", d=tn_add + 0.1 * k))
    win = pay + best == 70
    np_.append(g("pop" if win else "fade", tn_best + 0.1 * k, box(x - 28, 234, 56, 30, None, 8, LIME if win else MID)
                 + bold(x, 255, str(pay + best), 17, G if win else MUT, code=True)))
np_.append(bold(180, 286, "keep the best total: 70", 15, LIME, cls="fade", d=tn_best + 0.6))
figs["NextPop"] = "\n".join(np_)

# ---------- The cost: orders explode, rows return ----------
C = card("The orders explode")
tc = [at(C, "four balloons have"), at(C, "ten have over"), at(C, "twenty have over")]
tc_a, tc_b, tc_both = at(C, "pop the one and then"), at(C, "or the three and then"), at(C, "both leave")
sr = [box(8, 8, 344, 100)]
for k, n in enumerate((4, 10, 20)):
    yy = 34 + 28 * k
    sr.append(bold(22, yy, f"{n} balloons", 14, MUT, anchor="start", cls="fade", d=tc[k]))
    sr.append(bold(340, yy, f"{math.factorial(n):,}", 15, [LW, LW, CORAL][k], anchor="end", cls="fade", d=tc[k] + 0.4, code=True))
assert 3_000_000 < math.factorial(10) < 4_000_000 and math.factorial(20) > 2 * 10 ** 18
sr.append(chip(52, 196, ROW, "on", w=84, step=18))
for yy, t, first, second, mid_ in ((150, tc_a, 1, 3, [7, 3, 2]), (242, tc_b, 3, 1, [1, 7, 2])):
    up = yy < 196
    sr.append(g("fade", t, arrow(80, 178 if up else 214, 128, yy + (8 if up else -8), MUT, 2.2) + chip(166, yy, mid_, "on", w=66)))
    sr.append(g("pop", t, bal(98, yy + (4 if up else -4), first, "hit", 13, 14, string=False)))
    sr.append(g("fade", t + 0.9, arrow(203, yy + (6 if up else -6), 266, 180 if up else 212, MUT, 2.2)))
    sr.append(g("pop", t + 0.9, bal(246, yy + (2 if up else -2), second, "hit", 13, 14, string=False)))
sr.append(g("pop", tc_both, chip(306, 196, [7, 2], "bad", w=64, h=36, fs=18, step=22)))
sr.append(caption("The same row, solved again and again.", tc_both + 1.0, y=284, color=CORAL))
figs["SameRows"] = "\n".join(sr)

# ---------- Better rung: every leftover row once ----------
C = card("Solve each leftover row")
tl0, tl16, tl65 = at(C, "save the best total"), at(C, "sixteen rows"), at(C, "asks sixty five")
tl2, tl20, tl300 = at(C, "each new balloon"), at(C, "twenty balloons leave"), at(C, "for three hundred")
LEV = [list(itertools.combinations(range(4), k)) for k in (4, 3, 2, 1, 0)]
assert sum(map(len, LEV)) == 16 and order_calls(4) == 65
POS = {}
for lv, rows in enumerate(LEV):
    gapx = {1: 0, 4: 80, 6: 58}[len(rows)]
    for k, s_ in enumerate(rows):
        POS[s_] = (180 + (k - (len(rows) - 1) / 2) * gapx, 24 + lv * 44)
lr = []
for lv, rows in enumerate(LEV[:-1]):
    t = tl0 + 0.45 * (lv + 1)
    seg = ""
    for s_ in rows:
        for j in s_:
            (x1, y1), (x2, y2) = POS[s_], POS[tuple(i for i in s_ if i != j)]
            seg += f'<line x1="{x1:g}" y1="{y1 + 13}" x2="{x2:g}" y2="{y2 - 13}" stroke="{MUT}" stroke-width="1.2" opacity=".55"/>'
    lr.append(g("fade", t, seg))
for lv, rows in enumerate(LEV):
    t = tl0 + 0.45 * lv
    for k, s_ in enumerate(rows):
        x, yy = POS[s_]
        body_ = chip(x, yy, [ROW[i] for i in s_], "hit" if lv == 0 else "on", h=26, fs=14, step=15) if s_ else (
            f'<rect x="{x - 28}" y="{yy - 13}" width="56" height="26" rx="8" fill="{MID}"/>' + txt(x, yy + 5, "empty", 13, LW))
        lr.append(g("pop", t + 0.05 * k, body_))
lr.append(box(16, 224, 328, 62))
lr.append(swap_text(180, 250, ["16 rows, each saved once", "each new balloon doubles the count", "20 balloons: 1,048,576 rows", "20 balloons: 1,048,576 rows"],
                    [tl16, tl2, tl20, tl300], fs=15))
lr.append(swap_text(180, 274, ["the plain way asks 65 times", "4 → 16,  5 → 32,  6 → 64", "", "300 balloons: a number with 91 digits"],
                    [tl65, tl2 + 0.5, tl20, tl300], fs=15, fill=MUT, final_fill=CORAL))
assert 2 ** 20 == 1_048_576 and len(str(2 ** 300)) == 91
figs["LeftoverRows"] = "\n".join(lr)

# ---------- The key idea: the last pop ----------
C = card("Choose the last pop")
tk_last, tk_walls = at(C, "the last balloon always"), at(C, "they are the two walls")
tk_hang, tk_apart = at(C, "while it hangs"), at(C, "two sides apart")
tk_own, tk_dp = at(C, "each side is a smaller"), at(C, "this is dynamic")
y = 74
lp = [bold(180, 22, "keep the 7 for last", 15, MUT, cls="fade", d=0.3), walls(y)]
for i in (1, 3, 4):                                    # gone while we price the last pop, back when we look at the sides
    lp.append(g("out", tk_last, bal(px(i), y, V[i])) + burst(px(i), y, tk_last + 0.05 * i))
    lp.append(g("out", tk_walls - 0.2, g("fade", tk_last + 0.3, ghost(px(i), y, V[i]))))
    lp.append(g("fade", tk_hang + 0.2, bal(px(i), y, V[i])))
lp.append(bal(px(2), y, 7, "hit"))
lp.append(g("out", tk_hang, g("fade", tk_walls, wall_halo(px(0), y) + wall_halo(px(5), y)
            + arrow(px(2) - 24, y, px(0) + 20, y) + arrow(px(2) + 24, y, px(5) - 20, y))))
lp.append(g("fade", tk_apart, f'<line x1="{px(2)}" y1="36" x2="{px(2)}" y2="{y - 25}" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>'
            f'<line x1="{px(2)}" y1="{y + 50}" x2="{px(2)}" y2="156" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>'))
lp.append(g("fade", tk_own, under(px(1) - 22, px(1) + 22, 134) + bold(px(1) - 8, 154, "left gap", 14, LIME)
            + under(px(3) - 22, px(4) + 22, 134) + bold((px(3) + px(4)) / 2, 154, "right gap", 14, LIME)))
lp.append(g("fade", tk_walls + 0.2, box(60, 172, 240, 46) + txt(110, 200, "last pop", 14, MUT)
            + bold(212, 201, "1 × 7 × 1 = 7", 17, LIME, code=True)))
lp.append(g("up", tk_dp, box(24, 234, 312, 50, LIME, 12) + bold(180, 255, "dynamic programming", 16, LIME)
            + txt(180, 274, "Coding Patterns, Part 24", 13, MUT)))
figs["LastPop"] = "\n".join(lp)

# ---------- Why it works: the last balloon acts like a wall ----------
C = card("The last balloon acts")
tw_keep, tw_one = at(C, "keep the seven"), at(C, "the one only ever")
tw_32, tw_cross = at(C, "the three and the two"), at(C, "no pop on one side")
tw_every = at(C, "every order has some")
y = 78
R_PAY = {1: 1 * 1 * 7, 3: 7 * 3 * 2, 2: 7 * 2 * 1}
assert R_PAY[1] == 7 and R_PAY[3] + R_PAY[2] == 56 == BEST[2, 5]
t1p, t3p, t2p = tw_one + 1.6, tw_32 + 1.2, tw_32 + 2.6
aw = [walls(y), bal(px(2), y, 7, "hit"),
      popping(px(1), y, 1, t1p), popping(px(3), y, 3, t3p), popping(px(4), y, 2, t2p),
      g("pop", tw_keep, wall_halo(px(2), y, LIME, 3, 56)),
      bold(px(2), 22, "stays to the end", 14, LIME, cls="fade", d=tw_keep + 0.2)]
aw.append(coin(px(1), 128, 7, t1p + 0.2) + coin(px(3), 128, 42, t3p + 0.2) + coin(px(4), 128, 14, t2p + 0.2))
for x1, x2, col, t, lines_ in ((12, 122, LW, tw_one, ("sees the wall", "and the 7")), (184, 348, LW, tw_32, ("see the 7", "and the wall"))):
    aw.append(g("fade", t, box(x1, 148, x2 - x1, 58) + bold((x1 + x2) / 2, 172, lines_[0], 14, col) + bold((x1 + x2) / 2, 193, lines_[1], 14, col)))
aw.append(g("fade", tw_cross, f'<line x1="126" y1="177" x2="180" y2="177" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>'))
aw.append(cross(153, 177, 11, tw_cross + 0.3))
aw.append(swap_text(180, 240, ["", "neither side can change the other's prices", "some balloon must go last, so try them all"],
                    [0.1, tw_cross, tw_every], fs=15, final_fill=LW))
aw.append(caption("Every order is covered.", at(C, "you miss nothing"), y=274))
figs["ActsAsWall"] = "\n".join(aw)

# ---------- The plan: left gap, last pop, right gap ----------
C = card("One saved answer")
tp_gap, tp_wait = at(C, "a gap is"), at(C, "a waiting balloon")
tp_pick = at(C, "pick the last pop")
tp_l, tp_m, tp_r = at(C, "best of the left"), at(C, "the price of the last"), at(C, "best of the right")
tp_n = [at(C, "that is seven plus seven plus fifty six", w) for w in (2, 4, 6)]
y = 66
L7 = OPTS[0, 5][2]
assert L7 == (7, 7, 56, 70)
gs = [walls(y), *[bal(px(i), y, V[i]) for i in (1, 3, 4)], bal(px(2), y, 7)]
gs.append(g("fade", tp_pick, bal(px(2), y, 7, "hit")))
gs.append(g("fade", tp_gap + 0.5, wall_halo(px(0), y) + wall_halo(px(5), y)))
gs.append(g("fade", tp_wait, wall_halo(px(2), y, LIME, 3, 56)))
gs.append(bold(px(2), 20, "last", 14, LIME, cls="fade", d=tp_pick))
for k, (x, w, src, lab, t, tv) in enumerate([(66, 100, px(1), "left gap", tp_l, tp_n[0]), (180, 100, px(2), "last pop", tp_m, tp_n[1]), (294, 100, (px(3) + px(4)) / 2, "right gap", tp_r, tp_n[2])]):
    gs.append(g("fade", t, (under(src - 22, src + 22, 124) if k == 0 else under(px(3) - 22, px(4) + 22, 124) if k == 2 else "")
                + arrow(src, 126 if k != 1 else 118, x + (src - x) * 0.25, 154, LIME if k != 1 else LW, 2.4)))
    gs.append(g("up", t, box(x - w / 2, 158, w, 66, LIME if k != 1 else LW) + txt(x, 180, lab, 14, MUT)))
    gs.append(bold(x, 211, ["7", "7", "56"][k], 24, LW, cls="pop", d=tv, code=True))
    if k:
        gs.append(bold(x - 57, 198, "+", 20, MUT, cls="fade", d=t))
gs.append(bold(180, 266, "7 + 7 + 56 = 70", 20, LIME, cls="pop", d=tp_n[2] + 0.9, code=True))
figs["GapSum"] = "\n".join(gs)

# ---------- the pyramid of gaps, for the walks ----------
RY = 32            # the row
CELL_W, CELL_H = 46, 28
LEVEL_Y = {2: 90, 3: 128, 4: 166, 5: 204}


def cell_xy(gap):
    l, r = gap
    return (px(l) + px(r)) / 2, LEVEL_Y[r - l]


def pcell(gap, state="on", text=None, cls="", d=None):
    x, yy = cell_xy(gap)
    fill, ink, st = {"on": (LW, G, None), "hit": (LIME, G, None), "empty": (P, MUT, MID)}[state]
    s = f' stroke="{st}" stroke-width="1.5"' if st else ""
    body_ = f'<rect x="{x - CELL_W / 2:g}" y="{yy - CELL_H / 2:g}" width="{CELL_W}" height="{CELL_H}" rx="7" fill="{fill}"{s}/>'
    if text is not None:
        body_ += f'<text class="code" x="{x:g}" y="{yy + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">{text}</text>'
    return g(cls, d, body_) if cls else body_


def cell_ring(gap, color=LIME, w=3):
    x, yy = cell_xy(gap)
    return f'<rect x="{x - CELL_W / 2 - 4:g}" y="{yy - CELL_H / 2 - 4:g}" width="{CELL_W + 8}" height="{CELL_H + 8}" rx="10" fill="none" stroke="{color}" stroke-width="{w}"/>'


def small_wall(i, y):
    return wall(px(i), y, 42)


def pyramid(done=()):
    out = [small_wall(0, RY), small_wall(5, RY), *[bal(px(i), RY, V[i], "on", 18, string=False) for i in range(1, 5)]]
    for gap, _, best, _ in STEPS:
        out.append(pcell(gap, "on", best) if gap in done else pcell(gap, "empty"))
    return out


def gap_focus(gap, t_in, t_out=None, last=None):
    """Light the two walls of a gap (rings), and the bracket over the balloons inside."""
    l, r = gap
    body_ = ""
    for i in (l, r):
        body_ += wall_halo(px(i), RY, LIME, 3, 42) if i in (0, 5) else f'<rect x="{px(i) - 23}" y="{RY - 25}" width="46" height="54" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
    body_ += under(px(l + 1) - 18, px(r - 1) + 18, 68, LW, 2) + cell_ring(gap)
    return flash(body_, t_in, t_out)


# ---------- Walk 1: gaps of one ----------
C = card("Start with gaps")
t0 = [at(C, "the one sits"), at(C, "the seven sits"), at(C, "the three pays"), at(C, "the two sits")]
tv = [at(C, "so it pays seven", 2), at(C, "pays twenty one"), at(C, "pays forty two"), at(C, "and pays six", 1)]
w1 = pyramid()
w1.append(txt(16, LEVEL_Y[5] + 5, "wider gaps wait", 13, MUT, anchor="start", cls="fade", d=0.3))
w1.append(box(16, 234, 328, 50))
vals, times = [""], [0.1]
for k, (gap, opts, best, _) in enumerate(STEPS[:4]):
    nxt = t0[k + 1] - 0.05 if k < 3 else None
    w1.append(gap_focus(gap, t0[k], nxt))
    w1.append(pcell(gap, "on", best, "pop", tv[k] + 0.1))
    l, r = gap
    vals.append(f"{V[l]} × {V[l + 1]} × {V[r]} = {best}")
    times.append(t0[k] + 0.4)
assert [b for _, _, b, _ in STEPS[:4]] == [7, 21, 42, 6]
w1.append(swap_text(180, 266, vals, times, fs=20, code=True, final_fill=LW))
figs["WalkOnes"] = "\n".join(w1)

# ---------- Walk 2: gaps of two ----------
C = card("A gap of two")
u0 = at(C, "take the one and")
u_a, u_a2 = at(C, "if the one goes last"), at(C, "that is twenty four")
u_b, u_b2 = at(C, "if the seven goes last"), at(C, "save twenty eight")
u_o = at(C, "the other two gaps")
u_56 = at(C, "fifty six")
w2 = pyramid(done={(0, 2), (1, 3), (2, 4), (3, 5)})
g03 = (0, 3)
assert OPTS[g03] == {1: (0, 3, 21, 24), 2: (7, 21, 0, 28)}
w2.append(gap_focus(g03, u0, u_o - 0.05))
for k, t, tout, rd in ((1, u_a, u_b - 0.05, (1, 3)), (2, u_b, u_o - 0.05, (0, 2))):
    w2.append(flash(bal(px(k), RY, V[k], "hit", 18, string=False) + pcell(rd, "hit", BEST[rd]), t, tout))
w2.append(pcell(g03, "on", 28, "pop", u_b2 + 0.2))
for j, gap in enumerate([(1, 4), (2, 5)]):
    t = u_o + 0.1 + j * max(0.7, (u_56 - u_o) * 0.55)
    w2.append(gap_focus(gap, t, None if j else u_o + max(0.7, (u_56 - u_o) * 0.55)))
    k = PICK[gap]
    rd = (gap[0], k) if k - gap[0] >= 2 else (k, gap[1])
    w2.append(flash(bal(px(k), RY, V[k], "hit", 18, string=False) + pcell(rd, "hit", BEST[rd]), t + 0.15,
                    None if j else u_o + max(0.7, (u_56 - u_o) * 0.55)))
    w2.append(pcell(gap, "on", BEST[gap], "pop", t + 0.4))
    assert BEST[gap] == 56
w2.append(box(16, 226, 328, 62))
w2.append(swap_text(28, 250, ["", "1 last: 21 + 3 = 24", "1 last: 21 + 3 = 24", ""], [0.1, u_a, u_b, u_o], fs=16, code=True, anchor="start"))
w2.append(swap_text(28, 276, ["", "7 last: 7 + 21 = 28", ""], [0.1, u_b, u_o], fs=16, code=True, anchor="start", fill=LIME))
w2.append(g("out", u_o - 0.3, bold(332, 276, "save 28", 15, LIME, anchor="end", cls="pop", d=u_b2)))
o14, o25 = OPTS[1, 4][PICK[1, 4]], OPTS[2, 5][PICK[2, 5]]
assert (PICK[1, 4], o14) == (2, (0, 14, 42, 56)) and (PICK[2, 5], o25) == (4, (42, 14, 0, 56))
w2.append(bold(28, 250, "7 last: 14 + 42 = 56", 16, LW, anchor="start", cls="fade", d=u_o + 0.35, code=True))
w2.append(bold(28, 276, "2 last: 42 + 14 = 56", 16, LW, anchor="start", cls="fade", d=u_o + 0.35 + max(0.7, (u_56 - u_o) * 0.55), code=True))
figs["WalkTwos"] = "\n".join(w2)

# ---------- Walk 3: gaps of three, then the full row ----------
C = card("The full row")
f3, f_row = at(C, "both gaps of three"), at(C, "now the whole row")
f_in = {1: at(C, "with the one last"), 2: at(C, "with the seven last"), 3: at(C, "with the three last"), 4: at(C, "with the two last")}
f_v = {1: at(C, "you get sixty four", 2), 2: at(C, "that is seventy", 2), 3: at(C, "only thirty seven", 1), 4: at(C, "last sixty five", 1)}
f_ans = at(C, "the answer is seventy")
full = (0, 5)
w3 = pyramid(done={gap for gap in BEST if 2 <= gap[1] - gap[0] <= 3})
for j, gap in enumerate([(0, 4), (1, 5)]):
    assert BEST[gap] == 63
    t = f3 + 0.2 + 0.8 * j
    w3.append(gap_focus(gap, t, f3 + 0.95 if j == 0 else f_row - 0.05))
    k = PICK[gap]
    reads_ = [rd for rd in ((gap[0], k), (k, gap[1])) if rd[1] - rd[0] >= 2]
    w3.append(flash(bal(px(k), RY, V[k], "hit", 18, string=False) + "".join(pcell(rd, "hit", BEST[rd]) for rd in reads_),
                    t + 0.1, f3 + 0.95 if j == 0 else f_row - 0.05))
    w3.append(pcell(gap, "on", 63, "pop", t + 0.5))
w3.append(gap_focus(full, f_row))
w3.append(box(16, 226, 328, 62))
assert OPTS[0, 4][2] == (7, 14, 42, 63) and OPTS[1, 5][2] == (0, 7, 56, 63) and PICK[0, 4] == PICK[1, 5] == 2
vals, times = ["", "7 last: 7 + 14 + 42 = 63", "7 last: 7 + 56 = 63", ""], [0.1, f3 + 0.3, f3 + 1.1, f_row]
ks = [1, 2, 3, 4]
for n, k in enumerate(ks):
    a, pay, b, tot = OPTS[full][k]
    tout = f_in[ks[n + 1]] - 0.05 if n < 3 else f_ans - 0.05
    lit_ = bal(px(k), RY, V[k], "hit", 18, string=False)
    for rd in ((0, k), (k, 5)):
        if rd[1] - rd[0] >= 2:
            lit_ += pcell(rd, "hit", BEST[rd])
    w3.append(flash(lit_, f_in[k], tout))
    parts = [str(a)] * (k > 1) + [str(pay)] + [str(b)] * (k < 4)
    vals.append(f"{V[k]} last: " + " + ".join(parts) + f" = {tot}")
    times.append(f_in[k] + 0.1)
    x = 58 + 81 * n
    w3.append(g("fade", f_v[k], txt(x - 6, 279, f"{V[k]}:", 15, MUT, anchor="end", extra=' class="code"')
                + bold(x, 279, str(tot), 17, LIME if k == 2 else LW, anchor="start", code=True)))
assert [OPTS[full][k][3] for k in ks] == [64, 70, 37, 65]
vals.append("best: 7 last")
times.append(f_ans)
w3.append(swap_text(180, 250, vals, times, fs=16, code=True, final_fill=LIME))
w3.append(g("fade", f_ans, bal(px(2), RY, 7, "hit", 18, string=False)))
w3.append(pcell(full, "hit", 70, "pop", f_ans + 0.3))
figs["WalkFull"] = "\n".join(w3)

# ---------- The code ----------
C = card("Short gaps first")
body, lines = source_lines("max_coins")
hl = (line_of(body, "v = [1]"), line_of(body, "for width"), line_of(body, "for k in"), line_of(body, "pay = "), line_of(body, "dp[l][r] = max"))
figs["Code"] = code_window(lines, y0=8, lh=20.3, hl=hl, hl_d=[at(C, "put a wall"), at(C, "by width"), at(C, "try every balloon"), at(C, "its price uses"), at(C, "keep the best")])

# ---------- Check it: a real order ----------
C = card("The saved picks")
q7, q1, q2, q3 = at(C, "the seven went last"), at(C, "on its left"), at(C, "the two went last"), at(C, "after the three")
q_pop = [at(C, "pop the three the two the one and then the seven", w) for w in (2, 4, 6, 10)]
q_sum = end_of(C)
q_pays = [at(C, "pays forty two fourteen seven and seven", w) for w in (1, 3, 4, 6)]
REAL = [2, 3, 0, 1]
assert play(ROW, REAL) == [42, 14, 7, 7] and sorted(real_order(ROW)) == [0, 1, 2, 3]
assert PICK[0, 5] == 2 and PICK[2, 5] == 4 and PICK[2, 4] == 3 and PICK[0, 2] == 1
nd = {2: (px(2), 34), 1: (px(1), 88), 4: (px(4), 88), 3: (px(3), 142)}
ro = [bold(344, 26, "who goes last?", 14, MUT, anchor="end", cls="fade", d=0.3)]
for a, b, t in ((2, 1, q1 + 0.3), (2, 4, q2), (4, 3, q3)):
    (x1, y1), (x2, y2) = nd[a], nd[b]
    ang = math.atan2(y2 - y1, x2 - x1)
    ro.append(g("fade", t, f'<line x1="{x1 + 20 * math.cos(ang):.1f}" y1="{y1 + 20 * math.sin(ang):.1f}" x2="{x2 - 20 * math.cos(ang):.1f}" y2="{y2 - 20 * math.sin(ang):.1f}" stroke="{MUT}" stroke-width="2.2"/>'))
for i, t in ((2, q7), (1, q1 + 0.3), (4, q2), (3, q3)):
    x, yy = nd[i]
    ro.append(g("pop", t, f'<circle cx="{x}" cy="{yy}" r="18" fill="{LIME if i == 2 else LW}"/>' + bold(x, yy + 7, str(V[i]), 18, G, code=True)))
ro.append(f'<line x1="14" y1="172" x2="346" y2="172" stroke="{MID}" stroke-width="2"/>')
ro.append(walls(206))
for n, (i, t, tp, p) in enumerate(zip(REAL, q_pop, q_pays, play(ROW, REAL)), 1):
    x = px(i + 1)
    ro.append(popping(x, 206, ROW[i], t, string=False))
    ro.append(coin(x, 250, p, tp))
    ro.append(g("fade", t + 0.25, f'<circle cx="{x + 19}" cy="185" r="9" fill="{LW}"/>' + f'<text class="code" x="{x + 19}" y="189.4" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{n}</text>'))
ro.append(bold(180, 286, "42 + 14 + 7 + 7 = 70", 16, LIME, cls="pop", d=q_sum, code=True))
figs["RealOrder"] = "\n".join(ro)

# ---------- The cost ----------
C = card("Three hundred now")
z1, z2, z3, z4 = at(C, "saving leftover rows"), at(C, "with gaps"), at(C, "even three hundred"), at(C, "the tries grow")
FULLW = 328
w20, g20, g300 = leftover_tries(20), gap_tries(20), gap_tries(300)
assert (w20, g20, g300) == (10_485_760, 1540, 4_545_100)


def bar(y, v, t, col, label, tries, inside):
    w = max(3, FULLW * v / w20)
    out = [bold(16, y - 7, label, 14, LW, anchor="start", cls="fade", d=t),
           f'<rect class="grow" style="--d:{t + 0.2:.2f}s" x="16" y="{y}" width="{w:.1f}" height="28" rx="{min(5, w / 2):.1f}" fill="{col}"/>']
    x, fill, anchor = (16 + w - 10, INK if col == CORAL else G, "end") if inside else (16 + w + 8, col, "start")
    out.append(bold(x, y + 19, tries, 15, fill, anchor=anchor, cls="fade", d=t + 0.8))
    return out


cs = bar(36, w20, z1, CORAL, "leftover rows, 20 balloons", f"{w20:,} tries", True)
cs += bar(108, g20, z2, LIME, "gaps, 20 balloons", f"{g20:,} tries", False)
cs += bar(180, g300, z3, LIME, "gaps, 300 balloons", f"{g300:,} tries", False)
cs.append(txt(344, 29, "bars drawn to scale", 13, MUT, anchor="end", cls="fade", d=0.2))
cs.append(txt(344, 101, "tiny bar widened to 3 px", 13, MUT, anchor="end", cls="fade", d=z2 + 0.8))
cs.append(g("up", z4, box(16, 228, 328, 56) + bold(98, 262, "time O(n³)", 16, LIME, code=False) + bold(262, 262, "space O(n²)", 16, LIME)))
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: next door ----------
C = card("Multiply by the walls")
x_last, x_gone, x_walls = at(C, "when k goes last"), at(C, "already gone"), at(C, "uses the walls of")
x_bad, x_76, x_no = at(C, "if you multiply"), at(C, "seventy six"), at(C, "no order can")
assert next_door_bug(ROW) == 76
y = 66
nx = [walls(y), bal(px(2), y, 7, "hit"), bold(px(2), 22, "k, the last pop", 14, LIME, cls="fade", d=x_last)]
for i in (1, 3, 4):
    nx.append(popping(px(i), y, V[i], x_last + 0.8 + 0.12 * i, string=False))
nx.append(g("fade", x_walls, wall_halo(px(0), y) + wall_halo(px(5), y)))
nx.append(g("pop", x_bad + 0.4, halo(px(1), y, 18, CORAL) + halo(px(3), y, 18, CORAL)))
good, bad = "pay = v[l] * v[k] * v[r]", "pay = v[k-1] * v[k] * v[k+1]"
assert good in SRC
nx.append(g("fade", x_walls, box(16, 116, 328, 64, LIME) + bold(30, 143, good, 15, LIME, anchor="start", code=True)
            + bold(30, 167, "1 × 7 × 1 = 7", 14, LW, anchor="start", code=True)))
nx.append(bold(332, 167, "row total 70 ✓", 14, LIME, anchor="end", cls="fade", d=x_walls + 0.6))
nx.append(g("fade", x_bad, box(16, 192, 328, 64, CORAL) + bold(30, 219, bad, 15, CORAL, anchor="start", code=True)
            + bold(30, 243, "1 × 7 × 3 = 21", 14, LW, anchor="start", code=True)))
nx.append(bold(332, 243, "row total 76 ✗", 14, CORAL, anchor="end", cls="pop", d=x_76))
nx.append(caption("No order can earn 76.", x_no, y=282, color=CORAL))
figs["NextDoor"] = "\n".join(nx)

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

# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
