"""Generate the lc-daily-temperatures short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-daily-temperatures/figures.py src/components/shorts/figures/lc-daily-temperatures
Walk timings come from public/shorts/lc-daily-temperatures/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (daily_temperatures, daily_temperatures_jumps, daily_temperatures_scan,  # noqa: E402
                      jump_visits, scan_visits, stack_events)

OUT = sys.argv[1]
SLUG = "lc-daily-temperatures"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

TEMPS = [66, 61, 61, 58, 63, 62, 65]
WAIT = [0, 3, 2, 1, 2, 1, 0]
N = len(TEMPS)
assert daily_temperatures(TEMPS) == daily_temperatures_scan(TEMPS) == daily_temperatures_jumps(TEMPS) == WAIT
VISITS = scan_visits(TEMPS)
JUMPS = jump_visits(TEMPS)
EVENTS = stack_events(TEMPS)
assert [len(v) for v in VISITS] == [6, 3, 2, 1, 2, 1, 0]
assert JUMPS == [[1, 4, 6], [2, 4], [3, 4], [4], [5, 6], [6], []]
WORST = 100_000 * 99_999 // 2
assert WORST == 4_999_950_000


# ---------- narration timings ----------
_path = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(_path):
    _path = f"/tmp/claude-1000/problems-{SLUG}/{SLUG}.yaml"
SHORT = yaml.safe_load(open(_path))
TITLES = {}   # title -> card number (the cover is 1)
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


# ---------- helpers (from the two-pointers and monotonic-stack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def show(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """Nest one move layer per hop. hops: (delay, dx) in time order; inner is drawn at its final place."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def fly(inner, d, dx, dy):
    """Fade in while sliding from an offset (dx, dy) to the drawn place."""
    return f'<g class="fade" style="--d:{d:.2f}s"><g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g></g>'


def swap_text(x, y, values, times, fs=15, fills=None, anchor="middle"):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        if not v:
            continue
        el = txt(x, y, v, fs, fills[k] if fills else LW, anchor, cls="fade", d=t, bold=True, code=True)
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def curve(x1, y1, x2, y2, top, d=None, color=LIME, w=2.5, head=7):
    """An arc from (x1, y1) to (x2, y2) that bends up to about `top`, with an arrow head."""
    mx = (x1 + x2) / 2
    cy = 2 * top - (y1 + y2) / 2
    a = math.atan2(y2 - cy, x2 - mx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    line = f'M{x1:.1f} {y1:.1f} Q{mx:.1f} {cy:.1f} {bx:.1f} {by:.1f}'
    tip = f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>'
    if d is None:
        return f'<path d="{line}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>' + tip
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            + g("fade", d + 0.45, tip))


def ring(x, y, w, h, color=LIME, sw=3, dash=""):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"{ds}/>'


# ---------- the week: seven days ----------
BW, GAP, X0 = 42, 6, 15
STEP = BW + GAP


def bx(i):
    return X0 + i * STEP


def cx(i):
    return bx(i) + BW / 2


def bh(t, u):
    return (t - 52) * u


def top(i, base, u):
    return base - bh(TEMPS[i], u)


def bar(i, base, u, state="on", fs=15):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    h = bh(TEMPS[i], u)
    return (f'<rect x="{bx(i):g}" y="{base - h:g}" width="{BW}" height="{h:g}" rx="5" fill="{fill}"/>'
            + txt(cx(i), base - h + fs + 3, str(TEMPS[i]), fs, ink, bold=True, code=True))


def bars(base, u, states=None, days=True, fs=15):
    states = states or ["on"] * N
    out = [bar(i, base, u, s, fs) for i, s in enumerate(states)]
    if days:
        out += [txt(cx(i), base + 15, f"day {i}", 12, MUT) for i in range(N)]
    return "".join(out)


def ans(i, y, v, state="hit", cls="", d=None, h=28):
    return cell(bx(i), y, BW, h, v, state, 15, cls, d)


def panel(x, y, w, h, d=0.1):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


KW = {"def", "for", "in", "return", "if", "while", "and", "not"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\b(?:%s)\b)" % "|".join(KW), l.strip()):
        if tok:
            parts.append((tok, LIME if tok in KW else LW))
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


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    h = len(lines) * lh + 34
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


figs = {}

# ---------- Cover: the week and its answers ----------
cv = [txt(180, 22, "temperature each day", 13, MUT), bars(150, 7.6)]
cv.append(txt(180, 200, "days until a warmer one", 13, MUT, cls="fade", d=0.5))
cv += [ans(i, 210, v, "hit" if v else "off", "pop", 0.7 + 0.15 * i, h=36) for i, v in enumerate(WAIT)]
cv.append(caption("0 means: it never gets warmer", 2.0, y=276, color=MUT, fs=14))
figs["Cover"] = "\n".join(cv)

# ---------- The problem ----------
C = card("How long until a warmer")
t_take = at(C, "take the first")
t_warm = at(C, "the first warmer day")
t_later = at(C, "three days later")
t_a3 = at(C, "answer is three", 2)
t_66 = at(C, "sixty six never")
t_a0 = at(C, "answer is zero", 2)
BASE, U = 196, 7
q = [bars(BASE, U)]
for i in range(N):
    hide = {1: t_a3, 0: t_a0}.get(i)
    el = ans(i, 218, "?", "panel")
    q.append(g("out", hide - 0.05, el) if hide else el)
q.append(show(ring(bx(1), top(1, BASE, U), BW, bh(61, U)), t_take))
q.append(curve(cx(1), top(1, BASE, U) - 6, cx(4), top(4, BASE, U) - 6, 58, d=t_warm))
for k, i in enumerate((2, 3, 4)):
    q.append(g("pop", t_later + 0.3 * k, f'<circle cx="{cx(i):g}" cy="44" r="12" fill="{LIME}"/>' + txt(cx(i), 49, str(k + 1), 14, G, bold=True, code=True)))
q.append(ans(1, 218, 3, "hit", "pop", t_a3))
q.append(show(ring(bx(0), top(0, BASE, U), BW, bh(66, U), CORAL), t_66))
q.append(txt(cx(0) - 18, 72, "no warmer day", 13, CORAL, anchor="start", cls="fade", d=t_66 + 0.3, bold=True))
q.append(ans(0, 218, 0, "off", "pop", t_a0))
q.append(caption("Find all seven answers.", t_a0 + 0.8, y=280))
figs["TheQuestion"] = "\n".join(q)

# ---------- The rules ----------
C = card("Up to a hundred thousand")
rule_t = [at(C, "that is too many"), at(C, "temperatures run from"), at(C, "warmer means strictly"), at(C, "an equal day")]
rules = [("up to 100,000 days", "too many to compare every pair"),
         ("temperatures 30 to 100", "only 71 values, so many repeats"),
         ("warmer means strictly higher", "61 then 62 counts"),
         ("an equal day does not count", "61 then 61 does not")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + txt(24, y + 25, a, 15, LW, anchor="start", bold=True)
                + txt(24, y + 47, b, 14, CORAL if k == 3 else LIME, anchor="start", bold=True)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: three searches ----------
C = card("Where do these three")
tl = [at(C, "sixty one sixty one", 0), at(C, "sixty one sixty one", 2), at(C, "and fifty eight", 1)]
t_walk = at(C, "walk right")
t_q = at(C, "where does each")
BASE, U = 236, 8
se = [bars(BASE, U)]
for k, i in enumerate((1, 2, 3)):
    se.append(g("fade", tl[k], bar(i, BASE, U, "hit")))
heights = [62, 82, 104]
for k, i in enumerate((1, 2, 3)):
    y = heights[2 - k]
    se.append(show(f'<line x1="{cx(i):g}" y1="{top(i, BASE, U) - 4:g}" x2="{cx(i):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4"/>', t_walk + 0.5 * k))
    end = cx(4) - 14
    se.append(f'<path class="draw" style="--d:{t_walk + 0.5 * k:.2f}s" pathLength="1" d="M{cx(i):g} {y} H{end:g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
    se.append(g("fade", t_walk + 0.5 * k + 0.45, f'<path d="M{end + 8:g} {y} l-9 -6 v12 z" fill="{LIME}"/>'))
se.append(show(f'<line x1="{cx(4):g}" y1="{heights[0] - 4}" x2="{cx(4):g}" y2="{top(4, BASE, U) - 4:g}" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>', t_walk + 1.5))
se.append(show(ring(bx(4), top(4, BASE, U), BW, bh(63, U)), t_walk + 1.6))
se.append(txt(cx(4) + 4, 60, "warmer", 14, LIME, anchor="start", cls="fade", d=t_walk + 1.8, bold=True))
se.append(caption("Three searches. Where do they stop?", t_q, y=284, color=LW))
figs["SameEnd"] = "\n".join(se)

# ---------- The obvious way: look ahead ----------
C = card("Look ahead from every")
starts = [at(C, "sixty six reads"), at(C, "the first sixty"), at(C, "the next reads"), at(C, "fifty eight reads")]
BASE, U = 122, 6.5
sc = [bars(BASE, U, fs=14)]
for k in range(4):
    i, seen, t = k, VISITS[k], starts[k]
    y = (166, 208, 238, 268)[k]
    step = 0.28
    sc.append(g("fade", t, f'<circle cx="{cx(i):g}" cy="{y}" r="10" fill="{LW}"/>' + txt(cx(i), y + 5, str(TEMPS[i]), 12, G, bold=True, code=True)))
    prev = cx(i) + 10
    for m, j in enumerate(seen):
        found = TEMPS[j] > TEMPS[i]
        tj = t + 0.3 + step * m
        sc.append(g("fade", tj, f'<line x1="{prev:g}" y1="{y}" x2="{cx(j) - 10:g}" y2="{y}" stroke="{MUT}" stroke-width="2"/>'))
        col = LIME if found else CORAL
        sc.append(g("pop", tj + 0.1, f'<circle cx="{cx(j):g}" cy="{y}" r="10" fill="{col}"/>' + txt(cx(j), y + 5, "✓" if found else "✗", 13, G if found else INK, bold=True)))
        prev = cx(j) + 10
    n_t = t + 0.3 + step * len(seen)
    label = f"{len(seen)} read" + ("s" if len(seen) > 1 else "")
    if i == 0:
        sc.append(txt(bx(0), y + 24, "6 reads, nothing found", 12, CORAL, anchor="start", cls="fade", d=n_t, bold=True))
    else:
        sc.append(txt(cx(seen[-1]) + 18, y + 5, label, 13, LW, anchor="start", cls="fade", d=n_t, bold=True))
figs["ScanAhead"] = "\n".join(sc)

# ---------- The obvious way: its cost ----------
C = card("The same days are read")
t_three = at(C, "three searches")
t_worst = at(C, "in the worst case")
t_end = at(C, "runs to the end")
t_hund = at(C, "for one hundred thousand")
t_bil = at(C, "about five billion")
co = [cell(bx(i), 12, BW, 28, t, "hit" if i == 4 else "on", 14) for i, t in enumerate(TEMPS)]
for k, i in enumerate((1, 2, 3)):
    y = 52 + k * 14
    co.append(f'<path class="draw" style="--d:{t_three + 0.35 * k:.2f}s" pathLength="1" d="M{cx(i):g} {y} H{cx(4):g}" fill="none" stroke="{[LW, MUT, LIME][k]}" stroke-width="4" stroke-linecap="round"/>')
co.append(txt(cx(4) + 16, 70, "day 4 read", 13, CORAL, anchor="start", cls="fade", d=t_three + 1.3, bold=True))
co.append(txt(cx(4) + 16, 86, "again and again", 13, CORAL, anchor="start", cls="fade", d=t_three + 1.3, bold=True))
co.append(f'<line class="fade" style="--d:{t_worst - 0.2:.2f}s" x1="14" y1="100" x2="346" y2="100" stroke="{MID}" stroke-width="2"/>')
co.append(txt(16, 120, "never warmer", 13, MUT, anchor="start", cls="fade", d=t_worst, bold=True))
FLAT = [70, 70, 69, 68, 68, 67, 66]
co += [show(cell(bx(i), 128, BW, 28, t, "off", 14), t_worst + 0.08 * i) for i, t in enumerate(FLAT)]
for i in range(6):
    y = 166 + i * 9
    co.append(f'<path class="draw" style="--d:{t_worst + 0.5 + (t_end - t_worst - 0.3) * i / 6:.2f}s" pathLength="1" d="M{cx(i):g} {y} H{cx(6):g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')
co.append(txt(180, 244, "100,000 days", 14, LW, cls="fade", d=t_hund, bold=True))
co.append(txt(180, 276, "about 5,000,000,000 checks", 18, CORAL, cls="fade", d=t_bil, bold=True))
figs["ScanCost"] = "\n".join(co)

# ---------- The key idea ----------
C = card("Keep the waiting days")
t_once = at(C, "read each day once")
t_keep = at(C, "keep the unanswered")
t_warm = at(C, "a warmer day answers")
t_pat = at(C, "this is the monotonic")
ki = [txt(16, 22, "read once, left to right", 13, MUT, anchor="start", cls="fade", d=t_once)]
ki += [show(cell(bx(i), 32, BW, 28, t, "on", 14), t_once + 0.05 * i) for i, t in enumerate(TEMPS)]
ki.append(g("fade", t_once, walk(f'<path d="M{cx(6):g} 66 l-8 12 h16 z" fill="{LIME}"/>', [(t_once + 0.3 + 0.25 * i, -STEP) for i in range(6)])))
SL = [(204, "older day"), (168, "newer day"), (132, "newest day")]
ki.append(f'<path class="fade" style="--d:{t_keep - 0.2:.2f}s" d="M24 120 V242 H180 V120" fill="none" stroke="{MID}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
ki.append(txt(102, 260, "stack: waiting days", 13, MUT, cls="fade", d=t_keep, bold=True))
pops = {132: t_warm + 0.5, 168: t_warm + 1.1}
for k, (y, label) in enumerate(SL):
    item = f'<rect x="34" y="{y}" width="136" height="32" rx="6" fill="{LW}"/>' + txt(102, y + 21, label, 14, G, bold=True)
    if y not in pops:
        ki.append(fly(item, t_keep + 0.4 * k, 0, -44))
        continue
    ki.append(g("out", pops[y], fly(item, t_keep + 0.4 * k, 0, -44)))
    ki.append(g("pop", pops[y] + 0.1, f'<rect x="34" y="{y}" width="136" height="32" rx="6" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>' + txt(102, y + 21, "answered ✓", 14, LIME, bold=True)))
ki.append(g("pop", t_warm, f'<rect x="220" y="128" width="128" height="40" rx="10" fill="{LIME}"/>' + txt(284, 153, "a warmer day", 14, G, bold=True)))
ki.append(show(f'<path d="M216 148 H180 m10 -7 l-10 7 l10 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>', t_warm + 0.3))
ki.append(txt(284, 190, "answers from", 13, MUT, cls="fade", d=t_warm + 0.5, bold=True))
ki.append(txt(284, 208, "the top", 13, MUT, cls="fade", d=t_warm + 0.5, bold=True))
ki.append(txt(284, 232, "a warmer one stays", 13, LW, cls="fade", d=t_warm + 1.7, bold=True))
ki.append(caption("Monotonic stack", t_pat, y=286))
figs["KeyIdea"] = "\n".join(ki)


# ---------- stack items ----------
def item(day, y, x=14, w=132, h=28, state="on"):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "off": (MID, MUT)}[state]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            + txt(x + w / 2, y + h / 2 + 5, f"day {day} · {TEMPS[day]}", 14, ink, bold=True, code=True))


def box(x1, x2, ytop, ybot, d=0.1):
    return f'<path class="fade" style="--d:{d:.2f}s" d="M{x1} {ytop} V{ybot} H{x2} V{ytop}" fill="none" stroke="{MID}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


# ---------- Why it works: only the top ----------
C = card("Only the top needs")
t_goes = at(C, "a day goes on top")
t_never = at(C, "temperatures never rise")
t_today = at(C, "if today is not")
t_below = at(C, "anything below")
t_stop = at(C, "stop right there")
tp = [txt(16, 24, "waiting days", 13, MUT, anchor="start", cls="fade", d=0.2, bold=True), box(20, 164, 118, 260)]
ys = [224, 190, 156]
for k, (day, y) in enumerate(zip((0, 1, 2), ys)):
    tp.append(g("up", 0.3 + 0.3 * k, item(day, y, 26)))
tp.append(f'<path class="draw" style="--d:{t_never:.2f}s" pathLength="1" d="M180 250 V164 m-7 9 l7 -9 l7 9" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
tp.append(txt(194, 204, "going up,", 14, MUT, anchor="start", cls="fade", d=t_never, bold=True))
tp.append(txt(194, 222, "never warmer", 14, MUT, anchor="start", cls="fade", d=t_never, bold=True))
# today's day (58) hovers, then joins the top
hover = f'<g class="move" style="--d:{t_stop + 0.6:.2f}s;--dy:{48 - 122}px">{item(3, 122, 26, state="hit")}</g>'
tp.append(show(hover, t_today - 0.5))
tp.append(g("out", t_stop + 0.5, txt(92, 40, "today", 13, LIME, cls="fade", d=t_today - 0.4, bold=True)))
tp.append(panel(186, 40, 166, 52, t_today - 0.2))
tp.append(swap_text(269, 72, ["58 < 61: stop", "push day 3"], [t_today, t_stop + 0.6], fs=15, fills=[CORAL, LIME]))
tp.append(show(f'<path d="M168 190 h6 V252 h-6" fill="none" stroke="{LIME}" stroke-width="2.5"/>', t_below))
tp.append(txt(194, 244, "all 61 or more", 13, LIME, anchor="start", cls="fade", d=t_below + 0.2, bold=True))
tp.append(caption("Nothing below can be answered.", t_stop, y=286))
figs["TopOnly"] = "\n".join(tp)

# ---------- The walk: three cards with one layout ----------
BASE, U = 104, 5
AY = 124                         # answer row
SX, SW = 14, 136                 # stack items
SY = lambda k: 264 - 31 * k      # slot k


def walk_base(done):
    out = [bars(BASE, U, days=False, fs=13)]
    out += [txt(cx(i), BASE + 14, f"day {i}", 12, MUT) for i in range(N)]
    out.append(box(8, 156, 170, 296))
    out.append(txt(82, 167, "stack", 12, MUT, bold=True))
    for i in range(N):
        if i in done:
            out.append(ans(i, AY, done[i], "hit" if done[i] else "off", h=26))
    return out


def q_cell(i, t_hide):
    el = ans(i, AY, "?", "panel", h=26)
    return g("out", t_hide, el) if t_hide is not None else el


def today_ring(days_times):
    """A ring around today's bar that hops along the days."""
    last = days_times[-1][0]
    ring_ = ring(bx(last), 36, BW, BASE - 36, LIME, 2.5)
    hops = [(t - 0.2, -STEP * (d - p)) for (p, _), (d, t) in zip(days_times, days_times[1:])]
    return g("fade", days_times[0][1] - 0.3, walk(ring_, hops))


def span(day, today, t_in, t_out):
    """A bracket over the bars from the popped day to today, with the subtraction."""
    x1, x2 = cx(day), cx(today)
    body = (f'<path d="M{x1:g} 32 V24 H{x2:g} V32" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linejoin="round"/>'
            + txt((x1 + x2) / 2, 16, f"{today} − {day} = {today - day}", 14, LIME, bold=True, code=True))
    return show(body, t_in, t_out)


def stack_layers(stack0, pushes, pops):
    """stack0: days already there; pushes: (day, slot, time); pops: (day, time)."""
    out = []
    pop_t = dict(pops)
    slots = {d: k for k, d in enumerate(stack0)}
    for d, k in slots.items():
        el = item(d, SY(k), SX, SW)
        out.append(g("out", pop_t[d], el) if d in pop_t else el)
    for d, k, t in pushes:
        el = fly(item(d, SY(k), SX, SW), t, cx(d) - (SX + SW / 2), (BASE - 20) - (SY(k) + 14))
        out.append(g("out", pop_t[d], el) if d in pop_t else el)
    return out


def step_panel(msgs, times, fills, subs=None):
    out = [panel(170, 180, 182, 78, times[0] - 0.3)]
    out.append(swap_text(261, 214, [m[0] for m in msgs], times, fs=16, fills=fills))
    out.append(swap_text(261, 242, [m[1] for m in msgs], times, fs=13, fills=[MUT] * len(msgs)))
    return out


assert EVENTS[:4] == [("push", 0), ("push", 1), ("push", 2), ("push", 3)]
C = card("Cool days just pile")
tw = [at(C, "day zero is"), at(C, "sixty one is cooler"), at(C, "the second sixty"), at(C, "then fifty eight")]
t_none = at(C, "nothing is answered")
w = walk_base({})
w += [q_cell(i, None) for i in range(N)]
w.append(today_ring([(0, tw[0]), (1, tw[1]), (2, tw[2]), (3, tw[3])]))
w += stack_layers([], [(d, d, tw[d] + 0.3) for d in range(4)], [])
w += step_panel([("push day 0", "nothing to compare"), ("61 < 66", "cooler: push day 1"),
                 ("61 = 61", "not warmer: push"), ("58 < 61", "cooler: push day 3")],
                [tw[0], tw[1], tw[2], tw[3]], [LW, LW, CORAL, LW])
w.append(txt(261, 286, "4 days waiting", 14, LIME, cls="fade", d=t_none, bold=True))
figs["WalkPile"] = "\n".join(w)

assert EVENTS[4:8] == [("pop", 3, 4), ("pop", 2, 4), ("pop", 1, 4), ("push", 4)]
C = card("Sixty three answers")
t_d4 = at(C, "day four is")
t_p3 = at(C, "it beats fifty")
t_a3 = at(C, "waited one day", 1)
t_p2 = at(C, "it beats sixty")
t_a2 = at(C, "waited two", 1)
t_p1 = at(C, "the other sixty")
t_a1 = at(C, "waited three", 1)
t_stop = at(C, "sixty six is warmer")
t_push = at(C, "push day four")
w = walk_base({})
ansT = {3: t_a3, 2: t_a2, 1: t_a1}
w += [q_cell(i, ansT[i] - 0.05 if i in ansT else None) for i in range(N)]
w += [ans(i, AY, WAIT[i], "hit", "pop", t, h=26) for i, t in ansT.items()]
w.append(today_ring([(3, 0.3), (4, t_d4)]))
w += stack_layers([0, 1, 2, 3], [(4, 1, t_push)], [(3, t_a3 + 0.2), (2, t_a2 + 0.2), (1, t_a1 + 0.2)])
w.append(span(3, 4, t_a3 - 0.3, t_p2 - 0.1))
w.append(span(2, 4, t_a2 - 0.3, t_p1 - 0.1))
w.append(span(1, 4, t_a1 - 0.3, t_stop - 0.1))
w += step_panel([("today: 63", "look at the top"), ("63 > 58: pop", "day 3 waited 1"), ("63 > 61: pop", "day 2 waited 2"),
                 ("63 > 61: pop", "day 1 waited 3"), ("63 < 66: stop", "day 0 keeps waiting"), ("push day 4", "")],
                [t_d4, t_p3, t_p2, t_p1, t_stop, t_push], [LW, LIME, LIME, LIME, CORAL, LW])
figs["WalkBurst"] = "\n".join(w)

assert EVENTS[8:] == [("push", 5), ("pop", 5, 6), ("pop", 4, 6), ("push", 6)]
C = card("The days left over")
t_d5 = at(C, "sixty two is cooler")
t_d6 = at(C, "then sixty five")
t_p5 = at(C, "day five with one")
t_p4 = at(C, "day four with two")
t_wait = at(C, "are still waiting")
t_zero = at(C, "both stay zero")
t_push6 = t_p4 + 1.0
w = walk_base({1: 3, 2: 2, 3: 1})
ansT = {5: t_p5 + 0.3, 4: t_p4 + 0.3}
w += [q_cell(i, (ansT[i] - 0.05) if i in ansT else t_zero - 0.05) for i in (0, 4, 5, 6)]
w += [ans(i, AY, WAIT[i], "hit", "pop", t, h=26) for i, t in ansT.items()]
w += [ans(i, AY, 0, "off", "pop", t_zero, h=26) for i in (0, 6)]
w.append(today_ring([(4, 0.3), (5, t_d5), (6, t_d6)]))
w += stack_layers([0, 4], [(5, 2, t_d5 + 0.4), (6, 1, t_push6)], [(5, t_p5 + 0.5), (4, t_p4 + 0.5)])
w.append(span(5, 6, t_p5, t_p4 - 0.1))
w.append(span(4, 6, t_p4, t_wait - 0.2))
w += step_panel([("62 < 63", "cooler: push day 5"), ("today: 65", "look at the top"), ("65 > 62: pop", "day 5 waited 1"),
                 ("65 > 63: pop", "day 4 waited 2"), ("push day 6", "65 < 66: stop"), ("end of week", "leftovers get 0")],
                [t_d5, t_d6, t_p5, t_p4, t_push6, t_wait], [LW, LW, LIME, LIME, LW, CORAL])
w.append(show(ring(SX, SY(0), SW, 28, CORAL, 2.5) + ring(SX, SY(1), SW, 28, CORAL, 2.5), t_wait))
figs["WalkRest"] = "\n".join(w)

# ---------- The cost of the stack ----------
C = card("Each day goes on once")
t_push = at(C, "is pushed once")
t_pop = at(C, "popped at most once")
t_hund = at(C, "so one hundred thousand")
t_two = at(C, "two hundred thousand moves", 0)
t_not = at(C, "not five billion")
t_price = at(C, "the price is")
ct = [cell(84 + i * 38, 10, 32, 26, t, "on", 13) for i, t in enumerate(TEMPS)]
pushed = [e[1] for e in EVENTS if e[0] == "push"]
popped = [e[1] for e in EVENTS if e[0] == "pop"]
assert len(pushed) == 7 and len(popped) == 5
ct.append(txt(16, 62, "in", 14, LIME, anchor="start", cls="fade", d=t_push, bold=True))
ct.append(txt(16, 92, "out", 14, LW, anchor="start", cls="fade", d=t_pop, bold=True))
for k, i in enumerate(pushed):
    ct.append(g("pop", t_push + 0.1 * k, f'<circle cx="{100 + i * 38}" cy="57" r="8" fill="{LIME}"/>'))
for k, i in enumerate(popped):
    ct.append(g("pop", t_pop + 0.14 * k, f'<circle cx="{100 + i * 38}" cy="87" r="8" fill="{LW}"/>'))
for i in (0, 6):
    ct.append(txt(100 + i * 38, 92, "–", 15, MUT, cls="fade", d=t_pop + 0.8, bold=True))
ct.append(txt(16, 132, "reading ahead, worst case", 13, MUT, anchor="start", cls="fade", d=t_not, bold=True))
ct.append(f'<rect class="grow" style="--d:{t_not + 0.1:.2f}s" x="16" y="140" width="328" height="22" rx="5" fill="{CORAL}"/>')
ct.append(txt(344, 180, "about 5,000,000,000", 14, CORAL, anchor="end", cls="fade", d=t_not + 0.8, bold=True))
ct.append(txt(16, 204, "stack, 100,000 days", 13, MUT, anchor="start", cls="fade", d=t_hund, bold=True))
ct.append(f'<rect class="grow" style="--d:{t_two:.2f}s" x="16" y="212" width="3" height="22" rx="1.5" fill="{LIME}"/>')
ct.append(txt(28, 229, "at most 200,000 moves", 14, LIME, anchor="start", cls="fade", d=t_two + 0.2, bold=True))
ct.append(g("up", t_price, f'<rect x="8" y="250" width="344" height="42" rx="10" fill="{P}"/>'
            + txt(180, 276, "extra memory: the stack, up to n days", 14, LW, bold=True)))
figs["Cost"] = "\n".join(ct)

# ---------- The code: stack ----------
C = card("Pop the cooler days")
L = source_lines("daily_temperatures")
assert L[4][1][0][0] == "while"
figs["CodeStack"] = (code_window(L, y0=16, hl=(4, 5, 6), hl_d=at(C, "while the day on"))
                     + "\n" + caption("stack holds positions of days", at(C, "the stack holds"), y=282, color=MUT, fs=14))

# ---------- Watch out: equal ----------
C = card("Equal is not warmer")
t_strict = at(C, "pop only when")
t_eq = at(C, "if you also pop")
t_after = at(C, "after one day")
t_right = at(C, "the right answer")
t_from = at(C, "comes from sixty")
DAYS4 = [1, 2, 3, 4]


def row4(y, hi):
    return "".join(cell(84 + k * 62, y, 50, 30, TEMPS[i], hi.get(i, "on"), 15) for k, i in enumerate(DAYS4))


cx4 = lambda i: 84 + (i - 1) * 62 + 25
wo = [g("up", t_eq, txt(16, 34, "pop on <=", 14, CORAL, anchor="start", bold=True, code=True) + row4(56, {})),
      curve(cx4(1), 52, cx4(2), 52, 34, d=t_eq + 0.6, color=CORAL),
      txt(cx4(1) - 6, 106, "answer 1 ✗", 15, CORAL, cls="fade", d=t_after, bold=True, code=True),
      f'<line class="fade" style="--d:{t_right - 0.2:.2f}s" x1="14" y1="128" x2="346" y2="128" stroke="{MID}" stroke-width="2"/>',
      g("up", t_right, txt(16, 154, "pop on <", 14, LIME, anchor="start", bold=True, code=True) + row4(196, {})),
      curve(cx4(1), 192, cx4(4), 192, 162, d=t_from),
      show(ring(cx4(4) - 25, 196, 50, 30), t_from),
      txt(cx4(1) - 6, 246, "answer 3 ✓", 15, LIME, cls="fade", d=t_from + 0.5, bold=True, code=True),
      show(cell(20, 260, 320, 30, "temps[stack[-1]] < t", "panel", 15), t_strict)]
figs["WatchOut"] = "\n".join(wo)

# ---------- Less memory: the jump ----------
C = card("Can we drop the stack")
t_fill = at(C, "fill the answers")
t_later = at(C, "if a later day")
t_says = at(C, "its own answer")
t_jump = at(C, "how far to jump", 3)
t_skip = at(C, "the days you skip")
t_cannot = at(C, "cannot be warmer")
BASE, U = 162, 7
j = [bars(BASE, U)]
j += [show(ans(i, 184, WAIT[i], "hit" if WAIT[i] else "off"), t_fill + 0.15 * (6 - i)) for i in range(2, N)]
j.append(g("out", t_jump + 0.6, show(ans(1, 184, "?", "panel"), t_fill + 0.9)))
j.append(ans(1, 184, 3, "hit", "pop", t_jump + 0.65))
j.append(show(ring(bx(1), top(1, BASE, U), BW, bh(61, U)), t_later - 0.4))
j.append(txt(cx(1), top(1, BASE, U) - 12, "today", 13, LIME, cls="fade", d=t_later - 0.4, bold=True))
j.append(curve(cx(1) + 6, top(1, BASE, U) - 28, cx(2), top(2, BASE, U) - 6, 58, d=t_later, color=CORAL))
j.append(show(ring(bx(2), 184, BW, 28, LW, 2.5), t_says))
j.append(curve(cx(2) + 4, top(2, BASE, U) - 6, cx(4), top(4, BASE, U) - 6, 40, d=t_jump))
j.append(txt(cx(3), 30, "jump 2", 14, LIME, cls="fade", d=t_jump, bold=True, code=True))
j.append(show(f'<path d="M{bx(3) + 4} {BASE + 2} l{BW - 8} -46 M{bx(3) + BW - 4} {BASE + 2} l-{BW - 8} -46" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>', t_skip))
j.append(panel(8, 226, 344, 68, t_later))
j.append(swap_text(180, 252, ["61 is not warmer than 61", "day 2 already says: 2 days", "skip 58: it is not above 61"],
                   [t_later + 0.3, t_says, t_skip], fs=15, fills=[CORAL, LW, LW]))
j.append(txt(180, 280, "63 is warmer: 4 − 1 = 3", 15, LIME, cls="fade", d=t_cannot, bold=True, code=True))
figs["JumpIdea"] = "\n".join(j)

# ---------- The walk: fill from the back ----------
C = card("Fill the answers from the back")
T = {6: at(C, "the last day"), 5: at(C, "sixty two sees"), 4: at(C, "sixty three jumps"),
     3: at(C, "fifty eight gets"), 2: at(C, "the two sixty"), 1: at(C, "then three")}
BASE, U = 156, 7
AY2 = 180
jw = [bars(BASE, U)]
for i in range(6, 0, -1):
    t_ans = T[i] + {6: 0.5, 5: 0.9, 4: 1.3, 3: 0.7, 2: 1.2, 1: 0.3}[i]
    if i == 1:
        T[1] = max(T[2] + 1.9, T[1] - 1.0)
        t_ans = T[1] + 0.9
    jw.append(g("out", t_ans - 0.05, ans(i, AY2, "?", "panel")))
    jw.append(ans(i, AY2, WAIT[i], "hit" if WAIT[i] else "off", "pop", t_ans))
jw.append(ans(0, AY2, "?", "panel"))
order = [6, 5, 4, 3, 2, 1]
for n_, i in enumerate(order):
    t = T[i]
    t_next = T[order[n_ + 1]] - 0.1 if n_ + 1 < len(order) else None
    hops, prev = [], i
    for m, k in enumerate(JUMPS[i]):
        col = LIME if TEMPS[k] > TEMPS[i] else CORAL
        hops.append(show(curve(cx(prev) + 4, top(prev, BASE, U) - 6, cx(k), top(k, BASE, U) - 6, 34, color=col), t + 0.25 + 0.5 * m, t_next))
        prev = k
    jw += hops
    jw.append(show(ring(bx(i), top(i, BASE, U), BW, bh(TEMPS[i], U), LW, 2.5), t, t_next))
jw.append(panel(8, 222, 344, 66, T[6] - 0.2))
msgs = [("day 6: no later day", "answer 0"),
        ("day 5: 65 is warmer", "answer 1"),
        ("day 4: 62 no, jump 1, 65 yes", "answer 2"),
        ("day 3: 63 is warmer", "answer 1"),
        ("day 2: 58 no, jump 1, 63 yes", "answer 2"),
        ("day 1: 61 no, jump 2, 63 yes", "answer 3")]
times = [T[i] for i in order]
jw.append(swap_text(180, 247, [m[0] for m in msgs], times, fs=14))
jw.append(swap_text(180, 275, [m[1] for m in msgs], times, fs=15, fills=[MUT] + [LIME] * 5))
figs["JumpWalk"] = "\n".join(jw)

# ---------- The walk: day zero ----------
C = card("Sixty six runs out")
t_look = at(C, "looks at sixty one")
t_j3 = at(C, "jumps three days")
t_no = at(C, "still not warmer")
t_j2 = at(C, "jump two days")
t_zero = at(C, "answer is zero", 2)
t_gets = at(C, "gets zero after")
t_six = at(C, "not six")
BASE, U = 156, 7
jd = [bars(BASE, U)]
jd += [ans(i, AY2, WAIT[i], "hit" if WAIT[i] else "off") for i in range(1, N)]
jd.append(g("out", t_gets + 0.2, ans(0, AY2, "?", "panel")))
jd.append(ans(0, AY2, 0, "off", "pop", t_gets + 0.25))
jd.append(ring(bx(0), top(0, BASE, U), BW, bh(66, U), LW, 2.5))


def mark(i, t):
    return g("pop", t, f'<circle cx="{cx(i):g}" cy="{top(i, BASE, U) - 14:g}" r="10" fill="{CORAL}"/>' + txt(cx(i), top(i, BASE, U) - 9, "✗", 13, INK, bold=True))


jd.append(curve(cx(0) + 6, top(0, BASE, U) - 6, cx(1), top(1, BASE, U) - 28, 30, d=t_look, color=CORAL))
jd.append(mark(1, t_look + 0.5))
jd.append(curve(cx(1) + 8, top(1, BASE, U) - 22, cx(4), top(4, BASE, U) - 28, 16, d=t_j3, color=CORAL))
jd.append(mark(4, t_no))
jd.append(curve(cx(4) + 8, top(4, BASE, U) - 22, cx(6), top(6, BASE, U) - 28, 16, d=t_j2, color=CORAL))
jd.append(mark(6, t_j2 + 0.6))
jd.append(show(ring(bx(6), AY2, BW, 28, CORAL, 2.5), t_zero))
jd.append(show("".join(f'<rect x="{bx(i)}" y="{top(i, BASE, U):g}" width="{BW}" height="{bh(TEMPS[i], U):g}" rx="5" fill="{G}" opacity=".65"/>' for i in (2, 3, 5)), t_j2 + 0.8))
jd.append(panel(8, 222, 344, 66, t_look - 0.2))
jd.append(swap_text(180, 247, ["check 1: day 1 is 61", "check 2: day 4 is 63", "check 3: day 6 is 65", "day 6 says 0: stop"],
                    [t_look, t_j3 + 0.3, t_j2 + 0.3, t_zero], fs=15, fills=[LW, LW, LW, CORAL]))
jd.append(txt(180, 275, "3 checks, not 6", 16, LIME, cls="fade", d=t_six, bold=True, code=True))
figs["JumpDeadEnd"] = "\n".join(jd)

# ---------- The code: jumps ----------
C = card("Jump ahead using")
L = source_lines("daily_temperatures_jumps")
assert L[5][1][0][0] == "while"
figs["CodeJumps"] = (code_window(L, y0=8, hl=(5, 6), hl_d=at(C, "while it is not"))
                     + "\n" + caption("no stack: the answers are the links", at(C, "while it is not") + 1.0, y=284, color=MUT, fs=14))

# ---------- Three ways ----------
C = card("Three ways, side by side")
tc = [at(C, "looking ahead takes"), at(C, "the stack takes"), at(C, "jumping is also")]
t_skip = at(C, "a day you jump from")
rows = [("look ahead", "time O(n²)", "extra space O(1)", "5,000,000,000 checks", 328, CORAL),
        ("stack", "time O(n)", "extra space O(n)", "200,000 moves", 3, LIME),
        ("jumps", "time O(n)", "extra space O(1)", "200,000 checks", 3, LIME)]
cm = []
for k, (name, tm, sp, work, w_, col) in enumerate(rows):
    y = 8 + k * 88
    cm.append(g("up", tc[k], f'<rect x="8" y="{y}" width="344" height="80" rx="10" fill="{P}"/>'
                + txt(20, y + 24, name, 16, LW, anchor="start", bold=True)
                + txt(340, y + 24, tm, 14, col, anchor="end", bold=True, code=True)
                + txt(340, y + 46, sp, 14, MUT, anchor="end", code=True)
                + f'<rect x="20" y="{y + 56}" width="{120 if w_ > 3 else 3}" height="14" rx="1.5" fill="{col}"/>'
                + txt(150 if w_ > 3 else 32, y + 68, work, 13, col, anchor="start", bold=True)))
cm.append(txt(20, 8 + 2 * 88 + 46, "jumped from only once", 13, LIME, anchor="start", cls="fade", d=t_skip, bold=True))
cm.append(txt(180, 288, "worst case at n = 100,000", 12, MUT, cls="fade", d=tc[0] + 0.5))
figs["Compare"] = "\n".join(cm)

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
    assert l.strip() and l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
