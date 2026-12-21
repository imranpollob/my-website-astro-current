"""Generate the lc-house-robber short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-house-robber/figures.py src/components/shorts/figures/lc-house-robber
Walk timings come from public/shorts/lc-house-robber/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set SHORT_YAML to read a draft YAML from another place (used before the YAML is in the repo).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (best_plan, every_other, greedy_biggest, plain_calls, plain_calls_total, rob, rob_wrong,  # noqa: E402
                      safe_plans, table_trace, two_trace)

OUT = sys.argv[1]
SLUG = "lc-house-robber"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

STREET = [6, 8, 7, 1, 2, 9, 4]
N = len(STREET)
BEST, STEPS = table_trace(STREET)
assert BEST == [0, 6, 8, 13, 13, 15, 22, 22] and rob(STREET) == 22
PLAN = best_plan(STREET)
assert PLAN == [0, 2, 5]
PAIRS = two_trace(STREET)
assert PAIRS == [(0, 0), (0, 6), (6, 8), (8, 13), (13, 13), (13, 15), (15, 22), (22, 22)]
GREEDY, GREEDY_PICKS = greedy_biggest(STREET)
assert (GREEDY, GREEDY_PICKS) == (18, [1, 3, 5]) and every_other(STREET) == 19
CALLS = plain_calls(N)
assert CALLS == [8, 13, 8, 5, 3, 2, 1, 1] and sum(CALLS) == plain_calls_total(N) == 41
CALLS_100 = plain_calls_total(100)
assert CALLS_100 == 1_146_295_688_027_634_168_201 and CALLS_100 > 10**21
assert safe_plans(100) // 10**18 == 927
assert rob_wrong(STREET) == 37 == sum(STREET)


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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




# ---------- houses, and the table of bests ----------
TX0, TS, TW = 10, 43, 39   # table columns 0..7: x = 10 + 43 k, 39 wide


def tx(k):
    return TX0 + TS * k


def tcx(k):
    return tx(k) + TW / 2


def sx(i, w=44, step=48):
    return 12 + step * i


def house(x, y, w, v, state="on", fs=15, cls="", d=None):
    """A house: roof and body, with its money inside. y is the top of the roof; 42 tall."""
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><polygon points="{x - 2:g},{y + 14} {x + w / 2:g},{y} {x + w + 2:g},{y + 14}" fill="{fill}"/>'
            f'<rect x="{x:g}" y="{y + 12}" width="{w}" height="30" rx="4" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + 27 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def street(y, states=None, fs=16, cls="", d0=None, w=44, step=48, x0=12):
    """The seven houses of STREET in a row. states maps index -> state; the default is 'on'."""
    states = states or {}
    out = []
    for i, m in enumerate(STREET):
        d = None if d0 is None else d0 + 0.08 * i
        out.append(house(x0 + step * i, y, w, m, states.get(i, "on"), fs, cls, d))
    return "\n".join(out)


def house_numbers(y, x0=12, step=48, w=44, d=None, idx=range(N)):
    body = "".join(txt(x0 + step * i + w / 2, y, str(i + 1), 13, MUT, extra=' font-weight="600"') for i in idx)
    return g("fade", d, body) if d is not None else body


def pill(cx, cy, w, text, fill, ink=G, fs=13, cls="pop", d=0.0, code=False):
    return g(cls, d, f'<rect x="{cx - w / 2:g}" y="{cy - 10}" width="{w}" height="20" rx="10" fill="{fill}"/>'
             + bold(cx, cy + 4.5, text, fs, ink, code=code))


figs = {}

# ---------- Cover ----------
cv = [txt(180, 30, "7 houses, no two neighbours", 14, MUT)]
cv.append(street(64, {i: "hit" for i in PLAN}, 16, "up", 0.2))
cv.append(house_numbers(64 + 58))
cv.append(bold(180, 176, "6 + 7 + 9", 22, LW, code=True, cls="fade", d=1.2))
cv.append(bold(180, 228, "$22", 46, LIME, cls="pop", d=1.5))
cv.append(txt(180, 262, "the most you can take", 15, MUT, cls="fade", d=1.7))
figs["Cover"] = "\n".join(cv)

# ---------- The problem ----------
C = card("Rob the most")
q_hold, q_alarm = at(C, "each house holds"), at(C, "the alarm rings")
q_23, q_13, q_find = at(C, "houses two and three"), at(C, "houses one and three"), at(C, "find the most")
YQ = 70
qs = [txt(180, 30, "money in each house", 14, MUT, cls="fade", d=q_hold), street(YQ, None, 16, "up", 0.2),
      house_numbers(YQ + 58, d=0.6)]
bad = "".join(house(sx(i), YQ, 44, STREET[i], "bad", 16) for i in (1, 2))
qs.append(flash(g("shake", q_23 + 0.2, bad), q_23, q_13 - 0.1))
qs.append(flash(bold(180, 176, "alarm! 8 + 7 = 15", 20, CORAL, code=True), q_23 + 0.2, q_13 - 0.1))
good = "".join(house(sx(i), YQ, 44, STREET[i], "hit", 16) for i in (0, 2))
qs.append(g("pop", q_13, good))
qs.append(g("fade", q_13 + 0.2, bold(180, 176, "6 + 7 = 13  safe", 20, LIME, code=True)))
qs.append(caption("Which safe plan gives the most?", q_find, y=262))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The rules ----------
C = card("A hundred houses")
rule_t = [at(C, "one to a hundred houses"), at(C, "zero to four hundred"), at(C, "about nine hundred twenty seven"), at(C, "one house is easy")]
rules = [("1 to 100 houses", "every house is rob or skip", LW),
         ("0 to 400 dollars each", "never negative, so zero is the floor", LW),
         ("100 houses: 927 quintillion plans", "trying every plan is out", CORAL),
         ("1 house", "rob it", LW)]
rl = []
for k, ((a, b, col), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, col, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: simple rules ----------
C = card("Can a simple rule")
sr_big, sr_next, sr_still = at(C, "grabbing the biggest"), at(C, "then the biggest"), at(C, "still allowed")
sr_18, sr_every, sr_19, sr_22 = at(C, "eighteen dollars"), at(C, "every other house"), at(C, "nineteen at best"), at(C, "twenty two is possible")
assert sr_big < sr_next < sr_still < sr_18 < sr_every < sr_19 < sr_22
CW8, CG8, CX8 = 40, 8, 16
rows = [("biggest first", 26, sr_big - 0.4, [(5, sr_big), (1, sr_next), (3, sr_still)], 18, sr_18, CORAL),
        ("every other house", 110, sr_every - 0.4, [(0, sr_every), (2, sr_every + 0.3), (4, sr_every + 0.6), (6, sr_every + 0.9)], 19, sr_19, CORAL),
        ("the best plan", 194, sr_22 - 0.4, [(0, sr_22), (2, sr_22 + 0.25), (5, sr_22 + 0.5)], 22, sr_22 + 0.9, LIME)]
assert [sum(STREET[i] for i, _ in r[3]) for r in rows] == [18, 19, 22]
sm = []
for label, y0, t_row, picks, total, t_total, col in rows:
    sm.append(txt(CX8, y0, label, 13, MUT, anchor="start", extra=' font-weight="600"', cls="fade", d=t_row))
    for k, m in enumerate(STREET):
        sm.append(cell(CX8 + k * (CW8 + CG8), y0 + 8, CW8, 30, m, "off", 15, "fade", t_row))
    for i, t in picks:
        sm.append(cell(CX8 + i * (CW8 + CG8), y0 + 8, CW8, 30, STREET[i], "hit", 15, "pop", t))
    sm.append(bold(344, y0, f"= {total}", 16, col, anchor="end", code=True, cls="fade", d=t_total))
sm.append(caption("Simple rules miss the best plan.", sr_22 + 1.2, y=270))
figs["SimpleRules"] = "\n".join(sm)

# ---------- Think first: the last house ----------
C = card("What happens at the last")
lh_last, lh_rob, lh_skip = at(C, "house seven"), at(C, "rob it and house six"), at(C, "skip it and houses one to six")
lh_each = at(C, "each choice leaves")
YL = 40
BR = YL + 62


def bracket(k, color, d):
    x1, x2 = sx(0), sx(k - 1) + 44
    return g("fade", d, f'<path d="M{x1} {BR - 6} L{x1} {BR} L{x2} {BR} L{x2} {BR - 6}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')


lh = [street(YL, None, 16, "up", 0.2), house_numbers(YL + 58, d=0.6)]
lh.append(g("pop", lh_last, ring(sx(6), YL, 44, 42, LIME)))
rob_scene = (house(sx(6), YL, 44, STREET[6], "hit", 16) + house(sx(5), YL, 44, STREET[5], "bad", 16)
             + bracket(5, LIME, 0) + txt(sx(5) + 22, BR + 30, "off limits", 13, CORAL, extra=' font-weight="600"')
             + bold(180, 200, "rob house 7", 17, LIME, code=False) + bold(180, 226, "houses 1 to 5 stay open", 15, LW, code=False))
skip_scene = (house(sx(6), YL, 44, STREET[6], "off", 16) + bracket(6, LIME, 0)
              + bold(180, 200, "skip house 7", 17, LIME, code=False) + bold(180, 226, "houses 1 to 6 stay open", 15, LW, code=False))
lh.append(flash(rob_scene, lh_rob, lh_skip - 0.1))
lh.append(g("fade", lh_skip, skip_scene))
lh.append(caption("Each choice leaves a smaller street.", lh_each, y=270))
figs["LastHouse"] = "\n".join(lh)

# ---------- The obvious way: rob or skip at every house ----------
C = card("Try rob or skip")
pr_skip, pr_rob, pr_fan = at(C, "skip the last house"), at(C, "rob it and you add"), at(C, "best of n minus two")
pr_larger, pr_base = at(C, "take the larger"), at(C, "with no houses")
pr = [g("pop", 0.3, f'<circle cx="180" cy="38" r="21" fill="{LW}"/>' + bold(180, 45, "7", 20, G, code=True)),
      txt(212, 43, "first 7 houses", 13, MUT, anchor="start", cls="fade", d=0.4)]
for (x, a, label, col, w, t) in [(92, 6, "skip", LW, 44, pr_skip), (268, 5, "rob + 4", LIME, 66, pr_rob)]:
    pr.append(g("fade", t, arrow(180 + (x - 180) * 0.22, 58, x + (180 - x) * 0.12, 98, col, 2.4, 7)))
    mx, my = (180 + x) / 2 + (x - 180) * 0.12, 78
    pr.append(pill(mx + (-6 if x < 180 else 6), my, w, label, col, cls="pop", d=t))
    pr.append(g("pop", t + 0.2, f'<circle cx="{x}" cy="118" r="19" fill="{LW}"/>' + bold(x, 124, str(a), 18, G, code=True)))
    fan = "".join(f'<line x1="{x}" y1="140" x2="{x + dx}" y2="162" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>' for dx in (-22, 0, 22))
    pr.append(g("fade", pr_fan + (0 if x < 180 else 0.3), fan))
pr.append(txt(180, 176, "the same question, smaller", 13, MUT, cls="fade", d=pr_fan))
pr.append(readout_box(0.3, y=190, h=40))
pr.append(swap_text(180, 216, ["", "best(7) = max(best(6), best(5) + 4)"], [0.3, pr_larger], fs=14))
pr.append(g("up", pr_base, f'<rect x="14" y="240" width="332" height="46" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 260, "no houses: 0.  one house: its money.", 14, LW, code=False)
            + bold(180, 278, "best(0) = 0,  best(1) = house 1", 14, LIME, code=True)))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same small streets are asked again ----------
C = card("The same small streets")
rp_seven, rp_41, rp_100 = at(C, "for seven houses"), at(C, "forty one calls"), at(C, "for a hundred houses")
t_bar = {7: rp_seven, 6: rp_seven + 0.2, 5: at(C, "best of five"), 4: at(C, "best of four"), 3: at(C, "best of three"),
         2: at(C, "best of two"), 1: at(C, "best of one"), 0: rp_41 - 0.9}
BB, BS = 236, 14
rp = [txt(180, 24, "times each best(k) is asked, for 7 houses", 13, MUT, cls="fade", d=0.2)]
for k in range(N + 1):
    h = CALLS[k] * BS
    col = CORAL if CALLS[k] >= 2 else MUT
    t = t_bar[k]
    rp.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{tx(k) + 2}" y="{BB - h}" width="35" height="{h}" rx="3" fill="{col}"/>')
    rp.append(bold(tcx(k), BB - h - 6, str(CALLS[k]), 14, CORAL if CALLS[k] >= 2 else LW, cls="fade", d=t + 0.3, code=True))
    rp.append(txt(tcx(k), BB + 16, str(k), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
rp.append(swap_text(180, 284, ["41 calls for one answer", "100 houses: over a sextillion calls"], [rp_41, rp_100], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: save the best for each length of street ----------
C = card("Save the best")
ke_two, ke_start, ke_grow = at(C, "needs only two"), at(C, "start with no houses"), at(C, "grow the street")
ke_never, ke_pat = at(C, "never ask twice"), at(C, "this is the dynamic")
YT, YH = 100, 10
ke = [street(YH, None, 15, "fade", 0.2, TW, TS, tx(1))]
ke += [cell(tx(k), YT, TW, 30, "?", "panel", 15, "fade", 0.3) for k in range(N + 1)]
ke.append(g("fade", 0.3, "".join(txt(tcx(k), YT + 48, str(k), 13, MUT, extra=' font-weight="600"') for k in range(N + 1))))
ke.append(txt(180, YT + 68, "best total for the first k houses", 13, MUT, cls="fade", d=0.4))
two = (hop(tcx(6), YT - 2, tcx(7), YT - 2, 16, LW) + hop(tcx(5), YT - 2, tcx(7), YT - 2, 34, LIME) + ring(tx(7), YT, TW, 30, LIME))
ke.append(flash(two, ke_two, ke_start - 0.1))
ke.append(g("pop", ke_start, cell(tx(0), YT, TW, 30, 0, "on", 15) + ring(tx(0), YT, TW, 30, LIME)))
for k in range(N):
    ke.append(g("fade", ke_grow + 0.25 * k, hop(tcx(k), YT - 2, tcx(k + 1), YT - 2, 12, LW, w=2, head=5)))
ke.append(g("fade", ke_never, f'<rect x="100" y="186" width="160" height="30" rx="9" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(180, 206, "never ask twice", 14, CORAL, code=False)))
ke.append(g("up", ke_pat, f'<rect x="8" y="236" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 258, "Coding Patterns, Part 24", 15, LIME, code=False)
            + bold(180, 277, "dynamic programming", 13, LW, code=False)))
figs["KeepEachBest"] = "\n".join(ke)

# ---------- Why it works: rob it or skip it ----------
C = card("Every plan robs")
rs_skip, rs_rob, rs_larger = at(C, "skip it and the rest"), at(C, "rob it and house six"), at(C, "the larger of the two")
rs_stairs, rs_take = at(C, "climbing stairs adds"), at(C, "here we take")
HW6, HS6 = 30, 34


def mini(y, states, d):
    return "".join(house(12 + HS6 * i, y, HW6, STREET[i], states.get(i, "on"), 13, "fade", d) for i in range(N))


def mini_bracket(y, k, color, d):
    x1, x2 = 12, 12 + HS6 * (k - 1) + HW6
    return g("fade", d, f'<path d="M{x1} {y - 6} L{x1} {y} L{x2} {y} L{x2} {y - 6}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')


rs = [txt(12, 30, "skip house 7", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=rs_skip - 0.3)]
rs.append(mini(40, {6: "off"}, rs_skip))
rs.append(mini_bracket(92, 6, LIME, rs_skip + 0.4))
rs.append(bold(262, 76, "best 22", 16, LW, anchor="start", code=True, cls="fade", d=rs_skip + 0.6))
rowb = [txt(12, 120, "rob house 7", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=rs_rob - 0.3),
        mini(130, {5: "bad", 6: "hit"}, rs_rob), mini_bracket(182, 5, LIME, rs_rob + 0.4),
        txt(12 + HS6 * 5 + HW6 / 2, 200, "off limits", 12, CORAL, extra=' font-weight="600"', cls="fade", d=rs_rob + 0.4),
        bold(262, 166, "15 + 4 = 19", 15, LW, anchor="start", code=True, cls="fade", d=rs_rob + 0.6)]
rs.append("".join(rowb))
rs.append(g("fade", rs_larger, f'<rect x="8" y="212" width="344" height="76" rx="12" fill="{P}"/>'))
rs.append(g("fade", rs_larger, bold(180, 238, "22 beats 19: the best is 22", 17, LIME, code=False)))
rs.append(g("fade", rs_stairs, bold(180, 261, "climbing stairs: add the two answers", 14, LW, code=False)))
rs.append(g("fade", rs_take, bold(180, 280, "house robber: take the larger one", 14, LIME, code=False)))
figs["RobOrSkip"] = "\n".join(rs)


# ---------- The walk ----------
def walk_card(title_start, first, last, events, t_zero=None, t_end=None):
    """events[s] = (t_in, t_skip, t_rob, t_dec) for house s. Houses before `first` are already in the table."""
    YH, YT = 10, 112
    out = [street(YH, None, 15, "fade", 0.2, TW, TS, tx(1)), house_numbers(YH + 58, x0=tx(1), step=TS, w=TW, d=0.4)]
    out.append(g("fade", 0.3, "".join(txt(tcx(k), YT + 48, str(k), 13, MUT, extra=' font-weight="600"') for k in range(N + 1))))
    out.append(txt(180, YT + 68, "best total for the first k houses", 13, MUT, cls="fade", d=0.4))
    for k in range(N + 1):
        if k < first:
            out.append(cell(tx(k), YT, TW, 30, BEST[k], "on", 15, "fade", 0.3))
        else:
            out.append(cell(tx(k), YT, TW, 30, "", "panel", 15, "fade", 0.3))
    out.append(g("fade", 0.3, f'<rect x="14" y="196" width="332" height="92" rx="12" fill="{P}"/>'))
    if t_zero is not None:
        out.append(g("pop", t_zero, cell(tx(0), YT, TW, 30, 0, "on", 15)))
        out.append(g("out", events[first][0] - 0.05, g("fade", t_zero, bold(180, 252, "no houses: best = 0", 17, LIME, code=False))))
    order = list(range(first, last + 1))
    for n, s in enumerate(order):
        t_in, t_sk, t_rb, t_dec = events[s]
        nxt = events[order[n + 1]][0] - 0.05 if n + 1 < len(order) else (t_end - 0.05 if t_end else None)
        skip, rob_, win = STEPS[s]
        m = STREET[s - 1]
        before = BEST[s - 2] if s >= 2 else 0
        parts = [ring(tx(s), YH, TW, 42, LIME)]
        loser_skip = win == "rob"
        if s >= 2:
            sk = hop(tcx(s - 1), YT - 2, tcx(s), YT - 2, 14, LW)
            rb = hop(tcx(s - 2), YT - 2, tcx(s), YT - 2, 32, LIME)
            parts.append(g("fade", t_sk, g("gone", t_dec, sk) if loser_skip else sk))
            parts.append(g("fade", t_rb, g("gone", t_dec, rb) if not loser_skip else rb))
        else:
            parts.append(g("fade", t_rb, hop(tcx(0), YT - 2, tcx(1), YT - 2, 14, LIME)))
        parts.append(txt(180, 220, f"house {s} holds {m}", 15, LW, extra=' font-weight="600"', cls="fade", d=t_in))
        parts.append(txt(100, 246, f"skip: {skip}", 15, LW, extra=' font-weight="600" class="code"', cls="fade", d=t_sk))
        parts.append(txt(262, 246, f"rob: {before} + {m} = {rob_}", 15, LIME, extra=' font-weight="600" class="code"', cls="fade", d=t_rb))
        parts.append(txt(180, 274, f"{win} wins: best = {BEST[s]}", 17, LIME, extra=' font-weight="600"', cls="fade", d=t_dec))
        body = "".join(parts)
        out.append(flash(body, t_in, nxt))
        out.append(cell(tx(s), YT, TW, 30, BEST[s], "hit" if s == N else "on", 15, "pop", t_dec))
    if t_end is not None:
        plan = "".join(house(tx(i + 1), YH, TW, STREET[i], "hit", 15) for i in PLAN)
        out.append(g("pop", t_end, plan))
        out.append(g("fade", t_end, bold(180, 232, "the most: 22", 20, LIME, code=False)
                     + bold(180, 262, "houses 1, 3 and 6:  6 + 7 + 9", 15, LW, code=True)))
    return "\n".join(out)


C = card("The table fills")
ev = {1: (at(C, "house one holds"), at(C, "so the best"), at(C, "so the best"), at(C, "best is six") + 0.15)}
for s, w, dec in [(2, "house two holds", "so eight"), (3, "house three holds", "so thirteen"), (4, "house four holds", "so stay")]:
    ev[s] = (at(C, w), at(C, "skip gives", 0, s - 1), at(C, "rob gives", 0, s - 1), at(C, dec))
zero_t = at(C, "no houses is zero")
for s in (1, 2, 3, 4):
    t = ev[s]
    assert t[0] <= t[1] <= t[2] < t[3], (s, t)
    if s > 1:
        assert ev[s][0] > ev[s - 1][3] + 0.1, (s, ev[s], ev[s - 1])
assert zero_t < ev[1][0]
figs["WalkStart"] = walk_card("The table fills", 1, 4, ev, t_zero=zero_t)

C = card("The walk ends")
ev2 = {}
for s, w, dec in [(5, "house five holds", "so fifteen"), (6, "house six holds", "so twenty two"), (7, "house seven holds", "so keep")]:
    ev2[s] = (at(C, w), at(C, "skip gives", 0, s - 4), at(C, "rob gives", 0, s - 4), at(C, dec))
for s in (5, 6, 7):
    t = ev2[s]
    assert t[0] < t[1] < t[2] < t[3], (s, t)
    if s > 5:
        assert ev2[s][0] > ev2[s - 1][3] + 0.1, (s, ev2[s], ev2[s - 1])
WALK_END = at(C, "the answer is")
assert WALK_END > ev2[7][3] + 0.1
figs["WalkFinish"] = walk_card("The walk ends", 5, 7, ev2, t_end=WALK_END)

# ---------- Save space: only the last two answers ----------
C = card("Only the last two")
tn_read, tn_never, tn_keep = at(C, "house seven read only"), at(C, "nothing older"), at(C, "so keep two numbers")
tn_before, tn_sofar = at(C, "the best before"), at(C, "the best so far")
PAIR_SAY = ["zero and zero", "zero and six", "six and eight", "eight and thirteen", "thirteen and thirteen",
            "thirteen and fifteen", "fifteen and twenty two", "twenty two and twenty two"]
T = [at(C, say) for say in PAIR_SAY]
assert all(T[k + 1] - T[k] > 0.5 for k in range(len(T) - 1)), T
assert tn_sofar < T[0]
YH, YT = 10, 104
tn = [street(YH, None, 15, "fade", 0.2, TW, TS, tx(1)), house_numbers(YH + 58, x0=tx(1), step=TS, w=TW, d=0.4),
      g("fade", 0.3, "".join(txt(tcx(k), YT + 48, str(k), 13, MUT, extra=' font-weight="600"') for k in range(N + 1)))]
a_out = T[0] - 0.1
for k in range(N + 1):
    el = cell(tx(k), YT, TW, 30, BEST[k], "hit" if k == N else "on", 15)
    if k <= 4:
        el = g("gone", tn_never, el)
    tn.append(g("out", a_out, g("fade", 0.3, el)))
tn.append(g("out", a_out, g("fade", tn_read, hop(tcx(6), YT - 2, tcx(7), YT - 2, 16, LW) + hop(tcx(5), YT - 2, tcx(7), YT - 2, 34, LIME)
                            + ring(tx(7), YT, TW, 30, LIME))))
# phase B: only the two cells under the window are on the table
for k in range(N + 1):
    first = T[k]
    last = T[k + 2] - 0.05 if k + 2 < len(T) else None
    el = g("fade", first, cell(tx(k), YT, TW, 30, BEST[k], "hit" if k == N else "on", 15))
    tn.append(g("out", last, el) if last is not None else el)
for p in range(len(T)):
    t0 = T[p]
    t1 = T[p + 1] - 0.05 if p + 1 < len(T) else None
    lo = max(p - 1, 0)
    wcell = ring(tx(lo), YT, (p - lo + 1) * TW + (p - lo) * (TS - TW), 30, LIME)
    body = wcell + (ring(tx(p), YH, TW, 42, LIME) if p >= 1 else "")
    tn.append(flash(body, t0, t1))
BX1, BX2 = 36, 196
for bx, label, vals, tt in [(BX1, "before", [p for p, _ in PAIRS], tn_before), (BX2, "so far", [c for _, c in PAIRS], tn_sofar)]:
    tn.append(g("fade", tt, f'<rect x="{bx}" y="170" width="128" height="56" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + txt(bx + 64, 188, label, 13, MUT)))
    tn.append(swap_text(bx + 64, 216, [str(v) for v in vals], T, fs=22, fill=LW, final_fill=LIME))
forms = []
for p in range(1, len(T)):
    a, b = PAIRS[p - 1]
    forms.append(f"max({b}, {a} + {STREET[p - 1]}) = {PAIRS[p][1]}")
tn.append(swap_text(180, 252, forms, T[1:], fs=17, fill=LIME))
tn.append(txt(180, 278, "new best = max(so far, before + money)", 13, MUT, cls="fade", d=tn_sofar))
figs["TwoNumbers"] = "\n".join(tn)

# ---------- The code ----------
code_lines = source_lines("rob")
figs["Code"] = (code_window(code_lines, y0=14, fs=15, lh=32, hl=(1, 3)) + "\n"
                + caption("rob([6, 8, 7, 1, 2, 9, 4]) returns 22", 2.4, y=272, color=MUT, fs=14))

# ---------- The cost ----------
C = card("From a sextillion")
cs_plain, cs_loop, cs_two, cs_line = at(C, "over a sextillion"), at(C, "a hundred steps"), at(C, "just two numbers"), at(C, "straight line")
loop_steps = 100


def bar_w(v):
    return max(3, round(328 * v / CALLS_100))


cs = [txt(180, 26, "work for 100 houses, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{CALLS_100:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the loop", 13, MUT, anchor="start", cls="fade", d=cs_loop - 0.3),
      f'<rect class="grow" style="--d:{cs_loop:.2f}s" x="16" y="154" width="{bar_w(loop_steps)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{loop_steps} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_loop + 0.3),
      txt(16, 208, "memory kept", 13, MUT, anchor="start", cls="fade", d=cs_two - 0.3),
      g("pop", cs_two, cell(16, 216, 56, 30, "before", "on", 13) + cell(80, 216, 56, 30, "so far", "hit", 13)),
      txt(150, 236, "just two numbers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_two + 0.3),
      caption("The work grows in a straight line.", cs_line, y=282)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: the money joins the wrong best ----------
C = card("Add the money")
ws_slip, ws_rob, ws_sum, ws_right = at(C, "adding the money"), at(C, "robs the house"), at(C, "adds up every house"), at(C, "the right answer")
PW, PH = 160, 258
ws = []
for px, label, col in [(12, "cur + money", CORAL), (188, "prev + money", LIME)]:
    ws.append(f'<rect x="{px}" y="14" width="{PW}" height="{PH}" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>')
    ws.append(bold(px + PW / 2, 42, label, 16, col, code=True, cls="fade", d=ws_slip))
lx, rx = 12 + PW / 2, 188 + PW / 2
ws.append(txt(lx, 64, "joins the latest best", 12, MUT, cls="fade", d=ws_slip + 0.3))
ws.append(txt(rx, 64, "joins the best before", 12, MUT, cls="fade", d=ws_slip + 0.6))
ws.append(g("fade", ws_rob - 0.3, house(lx - 46, 84, 40, STREET[0], "bad", 16) + house(lx + 6, 84, 40, STREET[1], "bad", 16)))
ws.append(g("fade", ws_rob, txt(lx, 152, "next door!", 14, CORAL, extra=' font-weight="600"')))
ws.append(g("fade", ws_sum - 0.2, txt(lx, 196, "adds up every house", 13, CORAL)))
ws.append(g("pop", ws_sum, g("shake", ws_sum + 0.3, bold(lx, 238, "37 ✗", 30, CORAL, code=True))))
ws.append(g("fade", ws_right - 0.4, house(rx - 64, 84, 40, STREET[0], "hit", 16) + house(rx - 20, 84, 40, STREET[1], "off", 16)
            + house(rx + 24, 84, 40, STREET[2], "hit", 16)))
ws.append(g("fade", ws_right, txt(rx, 152, "skips next door", 14, LIME, extra=' font-weight="600"')))
ws.append(g("fade", ws_right + 0.2, txt(rx, 196, "keeps houses apart", 13, LW)))
ws.append(g("pop", ws_right + 0.4, bold(rx, 238, "22 ✓", 30, LIME, code=True)))
figs["WrongSum"] = "\n".join(ws)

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
