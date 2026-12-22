"""Generate the lc-word-ladder short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-word-ladder/figures.py src/components/shorts/figures/lc-word-ladder
Walk timings come from public/shorts/lc-word-ladder/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (END, START, WORDS, all_ladders, both_ends_trace, count_ladders, file_words, grid_words,  # noqa: E402
                      ladder_length, one_apart, patterns, walk_trace)

OUT = sys.argv[1]
SLUG = "lc-word-ladder"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"
FAINT = MUT + '" stroke-opacity="0.36'      # the map's resting lines: Muted, turned down

# ---------- the example and everything the figures claim about it ----------
SHORTEST = ["lake", "lane", "land", "band", "bond", "pond"]
assert ladder_length(START, END, WORDS) == 6 == len(SHORTEST)
assert ladder_length(START, END, [w for w in WORDS if w != "bond"]) == 0
TRACE, COUNT = walk_trace(START, END, WORDS)
LADDERS, LANDS = all_ladders(START, END, WORDS)
assert len(LADDERS) == 14 and min(map(len, LADDERS)) == 6 and max(map(len, LADDERS)) == 10
NINE, SIXTEEN = 130, 948310          # checked in test_growth
assert count_ladders("aa", "cc", grid_words("abc")) == NINE
CHECKS, STEPS_NEW = 25_000_000, 150_000      # measured in the two cost tests
ONE_SIDE, TWO_SIDES = 5001, 308              # measured in test_both_ends_cost

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


TIMED, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in TIMED]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = TIMED.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = TIMED.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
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


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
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
    return body, [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


# ---------- words, tiles and the map ----------
PW, PH = 44, 28
COLX = [32 + 59.2 * k for k in range(6)]
PLACE = {"lake": (0, "m"), "bake": (1, "t"), "lane": (1, "b"), "bane": (2, "t"), "land": (2, "b"), "band": (3, "t"),
         "lend": (3, "b"), "bond": (4, "t"), "bend": (4, "b"), "pond": (5, "m")}
ALL = [START] + WORDS
EDGES = [(a, b) for i, a in enumerate(ALL) for b in ALL[i + 1:] if one_apart(a, b)]
assert len(EDGES) == 13 and all(COUNT[w] == PLACE[w][0] + 1 for w in ALL)
INKS = {"off": (P, LW, MID), "wait": (LIME, G, LIME), "done": (LW, G, LW), "bad": (CORAL, INK, CORAL), "white": (WHITE, G, WHITE),
        "ghost": (G, MUT, MID)}


def pill(word, cx, cy, state="off", w=PW, h=PH, fs=14):
    fill, ink, stroke = INKS[state]
    dash = ' stroke-dasharray="4 4"' if state == "ghost" else ""
    return (f'<rect x="{cx - w / 2:g}" y="{cy - h / 2:g}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'
            + bold(cx, cy + fs * 0.34, word, fs, ink, code=True))


def places(top, bottom):
    ys = {"t": top, "b": bottom, "m": (top + bottom) / 2}
    return {w: (COLX[c], ys[r]) for w, (c, r) in PLACE.items()}


def line(p1, p2, color=MID, w=3, cls="", d=None, dash=False):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    a += ' pathLength="1"' if cls == "draw" else ""
    a += ' stroke-dasharray="5 5"' if dash else ""
    return f'<path{a} d="M{p1[0]:g} {p1[1]:g} L{p2[0]:g} {p2[1]:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def edges(pos, color=FAINT, w=3):
    return "".join(line(pos[a], pos[b], color, w) for a, b in EDGES)


def pills(pos, state="off", only=ALL):
    return "".join(pill(w, *pos[w], state) for w in only)


def badge_at(word, pos):
    x, y = pos[word]
    return (x, y + 27) if PLACE[word][1] == "b" else (x, y - 27)


def badge(word, n, pos, color=LIME, fs=15):
    x, y = badge_at(word, pos)
    return bold(x, y + 5, str(n), fs, color, code=True)


def halo(cx, cy, color=LW, w=PW, h=PH, sw=3):
    return f'<rect x="{cx - w / 2 - 5:g}" y="{cy - h / 2 - 5:g}" width="{w + 10}" height="{h + 10}" rx="11" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def cursor(points, times, color=LW):
    """A halo that starts on points[0] and arrives at points[k] at times[k-1]."""
    return walk(halo(*points[-1], color), [(times[k - 1], points[k - 1][0] - points[k][0], points[k - 1][1] - points[k][1])
                                          for k in range(1, len(points))])


def tiles(word, x0, y0, s=34, pitch=38, lit=(), ink=G, base=LW, hot=LIME, fs=20):
    out = []
    for i, ch in enumerate(word):
        out.append(f'<rect x="{x0 + i * pitch:g}" y="{y0:g}" width="{s}" height="{s}" rx="7" fill="{hot if i in lit else base}"/>'
                   + bold(x0 + i * pitch + s / 2, y0 + s / 2 + fs * 0.35, ch, fs, ink, code=True))
    return "".join(out)


def box(x, y, w, h, stroke=None, fill=P):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="12" fill="{fill}"{s}/>'


def changed(a, b):
    return [i for i in range(len(a)) if a[i] != b[i]]


figs = {}

# ============================================================ Cover
cov = [line((56, 12), (56, 288), MID, 7), line((224, 12), (224, 288), MID, 7)]
for k, w in enumerate(SHORTEST):
    y = 16 + 47 * k
    row = line((56, y + 17), (224, y + 17), MID, 7) + tiles(w, 66, y, lit=changed(SHORTEST[k - 1], w) if k else ())
    cov.append(g("up", 0.15 + 0.25 * k, row))
cov.append(txt(240, 38, "start", 15, MUT, anchor="start", cls="fade", d=0.3) + txt(240, 273, "end", 15, MUT, anchor="start", cls="fade", d=1.6))
cov.append(g("pop", 2.0, bold(296, 148, "6", 54, LIME) + bold(296, 176, "words", 18, LIME)))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card: change one letter at a time
C = card("Change one letter")
t_start, t_each, t_list = at(C, "start at lake"), at(C, "each step"), at(C, "from the list")
T = [t_start] + [at(C, "lane land band"), at(C, "lane land band", 1), at(C, "lane land band", 2), at(C, "bond and then"), at(C, "then pond", 1)]
assert T == sorted(T)
o = [g("fade", 0.1, line((22, 10), (22, 290), MID, 6) + line((190, 10), (190, 290), MID, 6))]
for k, w in enumerate(SHORTEST):
    y = 14 + 47 * k
    prev = SHORTEST[k - 1] if k else None
    o.append(g("fade", T[k], line((22, y + 17), (190, y + 17), MID, 6)))
    if not k:
        o.append(g("up", T[k], tiles(w, 32, y)))
        continue
    i = changed(prev, w)[0]
    # the old word slides down a rung, then its changed letter turns
    o.append(g("fade", T[k], f'<g class="move" style="--d:{T[k]:.2f}s;--dx:0px;--dy:-47px">{tiles(prev, 32, y)}</g>'))
    x = 32 + 38 * i
    o.append(g("pop", T[k] + 0.35, f'<rect x="{x}" y="{y}" width="34" height="34" rx="7" fill="{LIME}"/>' + bold(x + 17, y + 24, w[i], 20, G, code=True)))
o.append(g("fade", t_each, box(208, 10, 144, 206)) + txt(280, 32, "the list", 14, MUT, cls="fade", d=t_each))
for i, w in enumerate(WORDS):
    cx, cy = 246 + 68 * (i % 2), 56 + 34 * (i // 2)
    o.append(g("fade", t_each + 0.08 * i, pill(w, cx, cy, "off", 56, 26)))
    if w in SHORTEST:
        o.append(g("pop", T[SHORTEST.index(w)] + 0.2, pill(w, cx, cy, "wait", 56, 26)))
o.append(g("pop", T[5] + 0.9, bold(280, 256, "at pond", 20, LIME)))
figs["OneLetter"] = "\n".join(o)

# ============================================================ Card: count the words, or answer zero
C = card("Count the words")
t_ret, t_five, t_six, t_take, t_no, t_zero, t_also = (at(C, "return the number"), at(C, "five changes"), at(C, "six words"), at(C, "now take bond"),
                                                     at(C, "no other word"), at(C, "answer is zero"), at(C, "it is also zero"))
o = []
Y = 54
for k in range(5):
    o.append(g("pop", t_five + 0.18 * k, arrow(COLX[k] + 6, Y - 22, COLX[k + 1] - 6, Y - 22, CORAL, 2.2, 7)))
for k, w in enumerate(SHORTEST):
    o.append(g("up", 0.15 + 0.12 * k, pill(w, COLX[k], Y, "done")))
    o.append(g("pop", t_six + 0.14 * k, bold(COLX[k], Y + 34, str(k + 1), 17, LIME, code=True)))
t_both = at(C, "lake and pond both")
o.append(flash(halo(COLX[0], Y, LIME) + halo(COLX[5], Y, LIME), t_both, t_five - 0.3))
o.append(txt(180, 18, "5 changes", 14, CORAL, cls="fade", d=t_five))
o.append(bold(180, 114, "6 words, so the answer is 6", 16, LIME, cls="fade", d=t_six + 0.9))
o.append(g("fade", t_take - 0.3, box(8, 130, 344, 92)))
Y = 164
row = ["lake", "lane", "land", "band"]
xs = [38 + 56 * k for k in range(6)]
for k in range(3):
    o.append(g("fade", t_take - 0.2, line((xs[k] + 20, Y), (xs[k + 1] - 20, Y), LW, 3)))
o.append(g("out", t_take + 0.7, g("fade", t_take - 0.2, line((xs[3], Y), (xs[4], Y), LW, 3) + line((xs[4], Y), (xs[5], Y), LW, 3))))
for k, w in enumerate(row):
    o.append(g("fade", t_take - 0.2, pill(w, xs[k], Y, "done")))
o.append(g("fade", t_take - 0.2, pill("pond", xs[5], Y, "off")))
o.append(g("out", t_take + 0.7, g("fade", t_take - 0.2, pill("bond", xs[4], Y, "done"))))
o.append(g("fade", t_take + 0.9, pill("bond", xs[4], Y, "ghost")) + cross(xs[4], Y - 18, 8, t_take + 0.9))
o.append(txt(38, 206, "no way to reach pond", 14, MUT, anchor="start", cls="fade", d=t_no) + bold(336, 207, "0", 24, CORAL, anchor="end", cls="fade", d=t_zero, code=True))
o.append(g("up", t_also, box(8, 234, 344, 52) + txt(38, 266, "pond itself is not on the list", 14, MUT, anchor="start") + bold(336, 269, "0", 24, CORAL, anchor="end", code=True)))
figs["CountWords"] = "\n".join(o)

# ============================================================ Card: the rules
C = card("Up to five thousand")
t_len, t_ten, t_startw, t_chk, t_mil = at(C, "all words have"), at(C, "ten letters"), at(C, "the start word"), at(C, "checking every word"), at(C, "twenty five million")
o = [g("up", 0.2, box(8, 8, 344, 66) + bold(92, 52, "5,000", 32, LIME) + txt(168, 48, "words at most, no repeats", 14, LW, anchor="start")),
     g("up", t_len, box(8, 82, 344, 58) + "".join(f'<rect x="{20 + 15 * i}" y="102" width="12" height="18" rx="3" fill="{LW}"/>' for i in range(10))
       + txt(184, 116, "up to 10 letters each", 14, LW, anchor="start"))]
gx, gy, n, cell = 24, 162, 12, 10
o.append(g("fade", t_chk, box(8, 148, 344, 144)))
o.append(g("fade", t_chk, f'<rect x="{gx}" y="{gy}" width="{n * cell}" height="{n * cell}" rx="4" fill="{MID}"/>'))
span = max(1.6, t_mil + 0.6 - t_chk)
for r in range(n):
    o.append(f'<rect class="grow" style="--d:{t_chk + 0.2 + span * r / n:.2f}s" x="{gx}" y="{gy + r * cell}" width="{n * cell}" height="{cell - 1.5}" fill="{CORAL}"/>')
o.append(f'<path d="{"".join(f"M{gx + c * cell - 0.75:g} {gy} v{n * cell} " for c in range(1, n))}" stroke="{P}" stroke-width="1.5"/>')
o.append(txt(gx + n * cell + 12, 180, "every word", 14, MUT, anchor="start", cls="fade", d=t_chk + 0.3)
         + txt(gx + n * cell + 12, 198, "against every word", 14, MUT, anchor="start", cls="fade", d=t_chk + 0.3)
         + bold(gx + n * cell + 12, 238, "25,000,000", 28, CORAL, anchor="start", cls="fade", d=t_mil)
         + txt(gx + n * cell + 12, 262, "checks", 15, MUT, anchor="start", cls="fade", d=t_mil))
figs["Rules"] = "\n".join(o)

# ============================================================ Card: can you just swap in the right letters?
C = card("Can you just swap")
t_no, t_3, t_last, t_1, t_2, t_nei, t_could = (at(C, "pond shares"), at(C, "swap in its third"), at(C, "then its last"), at(C, "now try its first"),
                                              at(C, "or its second"), at(C, "neither makes"), at(C, "could a step"))
X0, S5, PT = 104, 44, 50
o = [txt(88, 38, "goal", 14, MUT, anchor="end"), txt(88, 122, "now", 14, MUT, anchor="end"),
     g("up", 0.15, tiles(END, X0, 10, S5, PT, fs=24)), g("up", 0.3, tiles(START, X0, 94, S5, PT, base=MID, ink=LW, fs=24))]
for i in range(4):
    o.append(g("out", t_3, g("fade", t_no + 0.2 * i, line((X0 + 22 + PT * i, 60), (X0 + 22 + PT * i, 88), CORAL, 3, dash=True))))
for i, t in ((2, t_3 + 0.5), (3, t_last + 0.3)):
    x = X0 + PT * i
    letter = f'<rect x="{x}" y="94" width="{S5}" height="{S5}" rx="7" fill="{LIME}"/>' + bold(x + 22, 94 + 22 + 8.4, END[i], 24, G, code=True)
    o.append(f'<g class="fade" style="--d:{t:.2f}s"><g class="move" style="--d:{t:.2f}s;--dx:0px;--dy:-84px">{letter}</g></g>')
o.append(swap_text(X0 + 4 * PT + 6, 122, ["lane ✓", "land ✓"], [t_3 + 1.0, t_last + 0.8], fs=14, fill=LIME, anchor="start"))
for bad, i, cx, t in (("pand", 0, 92, t_1), ("lond", 1, 268, t_2)):
    assert bad not in WORDS and one_apart("land", bad) and bad[i] == END[i]
    o.append(g("fade", t, arrow(X0 + 22 + PT * i if i == 0 else 230, 144, cx, 174, MUT, 2.5, 8)))
    o.append(g("up", t + 0.2, tiles(bad, cx - 70, 180, 32, 36, lit=(), base=CORAL, ink=INK, fs=19)))
    o.append(cross(cx + 72, 180, 9, t_nei))
    o.append(txt(cx, 232, "not on the list", 13, CORAL, cls="fade", d=t_nei))
o.append(caption("Every right letter is blocked.", t_could, y=274))
figs["RightLetters"] = "\n".join(o)

# ============================================================ Card: two ladders reach band
C = card("Two ladders reach")
t_lines, t_first, t_4, t_sec, t_lend, t_6, t_is = (at(C, "lines join"), at(C, "the first ladder"), at(C, "fourth word"), at(C, "the second wanders"),
                                                  at(C, "through lend"), at(C, "as its sixth"), at(C, "is the second"))
pos = places(30, 92)
o = ["".join(line(pos[a], pos[b], FAINT, 3, "draw", t_lines + 0.08 * i) for i, (a, b) in enumerate(EDGES)), pills(pos)]
P1, P2 = ["lake", "lane", "land", "band"], ["lake", "lane", "land", "lend", "bend", "band"]
assert P2 + ["bond", "pond"] in LADDERS and P1 + ["bond", "pond"] in LADDERS
for path, t0, t1, col, st, y, lab in ((P1, t_first + 0.3, t_4, LIME, "wait", 164, "first"), (P2, t_sec, t_6, WHITE, "white", 234, "second")):
    n = len(path)
    ts = [t0 + (t1 - t0) * k / (n - 1) for k in range(n)]
    mark = cursor([pos[w] for w in path], ts[1:], col)
    end_t = t_sec - 0.4 if path is P1 else None
    o.append(flash(mark, t0, end_t))
    o.append(txt(10, y - 22, f"{lab} ladder", 13, MUT, anchor="start", cls="fade", d=t0))
    for k, w in enumerate(path):
        if k:
            o.append(g("fade", ts[k], line((COLX[k - 1] + 20, y), (COLX[k] - 20, y), col, 3)))
        o.append(g("pop", ts[k], pill(w, COLX[k], y, st) + bold(COLX[k], y + 31, str(k + 1), 14, LIME if w == "band" else MUT, code=True)))
o.append(txt(COLX[3] + 34, 169, "word 4", 15, LIME, anchor="start", cls="fade", d=t_4 + 0.3, extra=' font-weight="600"'))
o.append(caption("Keep climbing from the second?", t_is, y=290))
figs["TwoLadders"] = "\n".join(o)

# ============================================================ Card: follow every ladder
C = card("Follow every ladder")
t_from, t_write, t_back, t_this, t_short, t_long = (at(C, "from each word"), at(C, "at pond"), at(C, "then step back"), at(C, "this list holds"),
                                                   at(C, "the shortest"), at(C, "the longest"))
pos = places(38, 104)
o = [edges(pos), pills(pos)]


def ladder_svg(path):
    pts = " L".join(f"{pos[w][0]:g} {pos[w][1]:g}" for w in path)
    return f'<path d="M{pts}" fill="none" stroke="{LW}" stroke-width="5" stroke-linejoin="round"/>' + pills(pos, "done", path)


first = LADDERS[0]
ts = [t_from + (t_write - 0.2 - t_from) * k / (len(first) - 1) for k in range(len(first))]
grown = []
for k in range(1, len(first)):
    grown.append(g("fade", ts[k], line(pos[first[k - 1]], pos[first[k]], LW, 5)))
for k, w in enumerate(first):
    grown.append(g("fade", ts[k], pill(w, *pos[w], "done")))
shows = [t_write]
rest = len(LADDERS) - 1
t0, t1 = t_back + 0.5, t_short - 0.6
gap = (t1 - t0) / (rest - 1)
shows += [t0 + gap * k for k in range(rest)]
o.append(g("out", shows[1] - 0.25, "".join(grown)))
for k in range(1, len(LADDERS)):
    el = g("fade", shows[k], ladder_svg(LADDERS[k]))
    o.append(g("out", (shows[k + 1] if k < rest else t_short) - 0.2, el))
o.append(g("fade", t_short, ladder_svg(SHORTEST).replace(LW, LIME)))
o.append(txt(10, 166, "words in each finished ladder", 13, MUT, anchor="start", cls="fade", d=t_write - 0.4))
for k, p in enumerate(LADDERS):
    x, y = 10 + 49 * (k % 7), 176 + 38 * (k // 7)
    n = len(p)
    o.append(f'<rect x="{x}" y="{y}" width="44" height="32" rx="7" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
    o.append(g("pop", shows[k] + 0.1, bold(x + 22, y + 22, str(n), 17, LW, code=True)))
    if n in (6, 10):
        col, ink = (LIME, G) if n == 6 else (CORAL, INK)
        o.append(g("fade", t_short if n == 6 else t_long, f'<rect x="{x}" y="{y}" width="44" height="32" rx="7" fill="{col}"/>' + bold(x + 22, y + 22, str(n), 17, ink, code=True)))
o.append(caption("14 ladders, shortest 6 words", t_short + 0.4, y=280))
figs["EveryLadder"] = "\n".join(o)

# ============================================================ Card: the same words again and again
C = card("The same words")
t_land, t_grow, t_nine, t_130, t_add, t_900 = (at(C, "the search landed"), at(C, "and it grows"), at(C, "the nine pairs"), at(C, "one hundred and thirty"),
                                              at(C, "add d"), at(C, "over nine hundred"))
pos = places(44, 104)
o = [edges(pos), pills(pos)]
for k, w in enumerate(ALL):
    hot = LANDS[w] == 14
    o.append(g("pop", t_land + 0.12 * PLACE[w][0], badge(w, LANDS[w], pos, CORAL if hot else MUT, 17 if hot else 15)))
o.append(g("pop", t_land + 0.8, pill("bond", *pos["bond"], "bad")))
o.append(txt(180, 156, "how often the search lands on each word", 13, MUT, cls="fade", d=t_land))
o.append(g("fade", t_grow, box(8, 170, 344, 122)))
BW = 320
o.append(txt(20, 192, "9 words, aa to cc", 14, LW, anchor="start", cls="fade", d=t_nine) + bold(340, 192, "130 ladders", 15, LW, anchor="end", cls="fade", d=t_130))
o.append(f'<rect class="grow" style="--d:{t_130:.2f}s" x="20" y="200" width="{max(1, BW * NINE / SIXTEEN):.1f}" height="18" fill="{LW}"/>')
o.append(txt(20, 246, "16 words, aa to dd", 14, LW, anchor="start", cls="fade", d=t_add) + bold(340, 246, f"{SIXTEEN:,} ladders", 15, CORAL, anchor="end", cls="fade", d=t_900))
o.append(f'<rect class="grow" style="--d:{t_900:.2f}s" x="20" y="256" width="{BW}" height="18" rx="4" fill="{CORAL}"/>')
figs["LadderCost"] = "\n".join(o)

# ============================================================ Card: the key idea
C = card("Grow all the ladders")
t_dont, t_first, t_then, t_stop, t_bfs = (at(C, "do not finish"), at(C, "first reach"), at(C, "then every new"), at(C, "stop when"), at(C, "breadth first search"))
pos = places(96, 176)
TW = [t_dont + 0.5, t_first + 0.6, t_then + 0.4]
TW += [t_then + 0.4 + (t_stop + 0.5 - t_then - 0.4) * k / 3 for k in (1, 2, 3)]
o = []
for k in range(6):
    o.append(g("fade", TW[k], f'<rect x="{COLX[k] - 27:g}" y="24" width="54" height="198" rx="12" fill="{P}"/>' + bold(COLX[k], 48, str(k + 1), 20, LIME, code=True)))
o.append(edges(pos))
for a, b in EDGES:
    if COUNT[a] > COUNT[b]:
        a, b = b, a
    if COUNT[a] != COUNT[b]:
        o.append(line(pos[a], pos[b], LIME, 4, "draw", TW[COUNT[b] - 1] - 0.45))
o.append(pills(pos))
for w in ALL:
    o.append(g("pop", TW[COUNT[w] - 1], pill(w, *pos[w], "wait")))
o.append(txt(180, 246, "one change further each time", 14, MUT, cls="fade", d=t_then))
o.append(caption("Breadth first search", t_bfs, y=278, fs=20))
figs["KeyIdea"] = "\n".join(o)

# ============================================================ Card: the first number is the smallest
C = card("The first number")
t_give, t_threes, t_fours, t_band, t_later, t_six, t_keeps = (at(C, "give each word"), at(C, "all the threes"), at(C, "and all the fours"), at(C, "so band gets"),
                                                             at(C, "later bend"), at(C, "offer it six"), at(C, "a word keeps"))
pos = places(60, 136)
o = [edges(pos), pills(pos)]
for w in ALL:
    n = COUNT[w]
    if n <= 3:
        o.append(g("fade", t_give + 0.25 * n, pill(w, *pos[w], "done") + badge(w, n, pos, LIME, 17)))
for k, w in enumerate(("bane", "land")):
    o.append(flash(halo(*pos[w], LIME), t_threes + 0.2 * k, t_later - 0.4))
o.append(g("fade", t_band, line((pos["bane"][0] + 24, pos["bane"][1]), (pos["band"][0] - 24, pos["band"][1]), LIME, 5)))
o.append(g("pop", t_band + 0.2, pill("band", *pos["band"], "wait")) + g("pop", t_band + 0.4, badge("band", 4, pos, LIME, 20)))
o.append(g("fade", t_later - 0.3, pill("bend", *pos["bend"], "done") + badge("bend", 5, pos, LIME, 17)))
bx, by = pos["bend"]
ax, ay = pos["band"]
off = f'<circle cx="{(ax + bx) / 2:g}" cy="{(ay + by) / 2:g}" r="13" fill="{CORAL}"/>' + bold((ax + bx) / 2, (ay + by) / 2 + 6, "6", 17, INK, code=True)
o.append(g("fade", t_later, line((bx - 14, by - 16), (ax + 14, ay + 16), CORAL, 4)))
o.append(f'<g class="fade" style="--d:{t_six - 0.3:.2f}s"><g class="move" style="--d:{t_six - 0.3:.2f}s;--dx:{(bx - ax) / 2 - 8:g}px;--dy:{(by - ay) / 2 - 8:g}px"><g class="shake" style="--d:{t_six + 0.5:.2f}s">{off}</g></g></g>')
o.append(status_panel(196, ["words 1, 2 and 3 have numbers", "every 3 goes before any 4", "then every 4 before any 5", "band is reached from a 3: 4", "bend is a 5: it offers 6", "4 is smaller, so band keeps 4"],
                      [t_give + 0.4, t_threes, t_fours, t_band, t_later, t_keeps], h=44))
o.append(g("pop", t_keeps, halo(*pos["band"], LIME)))
o.append(caption("First come, smallest number.", t_keeps + 0.8, y=274))
figs["FirstNumber"] = "\n".join(o)

# ============================================================ The walk, over two cards
NOWX, QX, QY, QP = 34, 118, 212, 52
ORDER = [w for w, _, _ in TRACE]
NEWBY = {w: [x for _, _, inside in looks for x, is_new in inside if is_new] for w, _, looks in TRACE}
FROM = {x: w for w, xs_ in NEWBY.items() for x in xs_}


def slots():
    """For each word: the slot it joins at, and the takes (indices into ORDER) that move it up."""
    q, join = [START], {START: 0}
    for w in ORDER:
        q.pop(0)
        for x in NEWBY[w]:
            join[x] = len(q)
            q.append(x)
    return join


JOIN = slots()


def walk_scene(take, join, lo, hi, statuses, stat_t, skips=()):
    """Words ORDER[lo:hi] are taken on this card, at take[w]; new words join at join[w].
    Everything taken or joined before the card starts is drawn as already there."""
    pos = places(44, 110)
    out = [edges(pos)]
    before, now = ORDER[:lo], ORDER[lo:hi]
    old = {START} | {x for w in before for x in NEWBY[w]} if lo else set()
    if not lo:
        old = {START}
    for x in old - {START}:
        out.append(line(pos[FROM[x]], pos[x], LIME, 4))
    for w in now:
        for x in NEWBY[w]:
            out.append(line(pos[w], pos[x], LIME, 4, "draw", join[x] - 0.45))
    for a, b, t in skips:
        out.append(flash(line(pos[a], pos[b], CORAL, 4), t - 0.4, t + 1.3))
    out.append(pills(pos))
    for w in ORDER:
        n = COUNT[w]
        if w in before:
            out.append(pill(w, *pos[w], "done") + badge(w, n, pos, MUT, 16))
            continue
        if w in old:
            out.append(pill(w, *pos[w], "wait") + badge(w, n, pos, LIME, 16))
        elif w in join:
            out.append(g("pop", join[w], pill(w, *pos[w], "wait") + badge(w, n, pos, LIME, 16)))
        if w in now:
            out.append(g("fade", take[w], pill(w, *pos[w], "done")))
    for a, b, t in skips:
        out.append(flash(halo(*pos[b], CORAL), t, t + 1.3))
    pts = [pos[w] for w in now]
    out.append(g("fade", take[now[0]], cursor(pts, [take[w] for w in now[1:]], LW)))
    # the queue: a box for the word in hand, then slots
    out.append(txt(NOWX, QY - 24, "taken", 13, MUT) + txt(QX - 24, QY - 24, "queue, front on the left", 13, MUT, anchor="start"))
    out.append(f'<rect x="{NOWX - 26}" y="{QY - 18}" width="52" height="36" rx="9" fill="{P}" stroke="{LW}" stroke-width="1.5"/>')
    for s in range(4):
        out.append(f'<rect x="{QX + QP * s - 24}" y="{QY - 16}" width="48" height="32" rx="8" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    for w in ORDER:
        if w in before or not (w in old or w in join):
            continue
        j = ORDER.index(w)
        slot0 = JOIN[w]
        # takes that happen after it joins and move it up
        first = ORDER.index(FROM[w]) + 1 if w in FROM else 0
        moves = [ORDER[k] for k in range(first, j + 1)]
        assert len(moves) == slot0 + 1, (w, moves, slot0)
        xs_ = [QX + QP * s for s in range(slot0, -1, -1)] + [NOWX]
        done = [m for m in moves if m in before]
        xs_ = xs_[len(done):]
        moves = [m for m in moves[len(done):] if m in take]
        xs_ = xs_[:len(moves) + 1]
        el = pill(w, xs_[-1], QY, "wait")
        if w in take:
            el += g("fade", take[w] + 0.55, pill(w, xs_[-1], QY, "done"))
        el = walk(el, [(take[m], xs_[k] - xs_[k + 1], 0) for k, m in enumerate(moves)])
        if w in now and w != now[-1]:
            el = g("out", take[now[now.index(w) + 1]] - 0.3, el)
        out.append(el if w in old else g("pop", join[w] + 0.1, el))
    if lo and before:
        out.append(g("out", take[now[0]] - 0.3, pill(before[-1], NOWX, QY, "done")))
    out.append(status_panel(242, statuses, stat_t, h=42))
    return out, pos


C = card("Take from the front")
take = {"lake": at(C, "take it from"), "bake": at(C, "take bake", 0), "lane": at(C, "take lane", 0)}
join = {"bake": at(C, "bake and lane"), "lane": at(C, "bake and lane", 2), "bane": at(C, "bane is new"), "land": at(C, "land is new")}
t_skip = at(C, "bane already has")
o, _ = walk_scene(take, join, 0, 3, ["lake is number 1", "lake: bake and lane get 2", "bake: bane is new, it gets 3", "lane: bane already has 3, skip", "lane: land is new, it gets 3"],
                  [0.3, join["bake"], join["bane"], t_skip, join["land"]], skips=[("lane", "bane", t_skip)])
figs["WalkStart"] = "\n".join(o)

C = card("Pond gets number six")
take = {w: at(C, f"take {w}") for w in ("bane", "land", "band", "lend", "bond", "bend", "pond")}
join = {"band": at(C, "band gets four"), "lend": at(C, "lend gets four"), "bond": at(C, "both bond and bend", 1), "bend": at(C, "both bond and bend", 3),
        "pond": at(C, "pond gets six")}
t_done, t_n1, t_n2, t_ans = at(C, "band is done"), at(C, "nothing is new"), at(C, "nothing is new", nth=2), at(C, "answer is six")
o, pos = walk_scene(take, join, 3, 10, ["bane: band gets 4", "land: band already has 4", "land: lend is new, it gets 4", "band: bond and bend get 5", "lend: nothing new",
                                       "bond: pond gets 6", "bend: nothing new", "pond is the end word", "the answer is 6"],
                    [take["bane"], t_done, join["lend"], join["bond"], t_n1, join["pond"], t_n2, take["pond"], t_ans], skips=[("land", "band", t_done)])
win = [END]
while win[0] in FROM:
    win.insert(0, FROM[win[0]])
assert len(win) == 6
o.append(g("fade", t_ans, "".join(line((pos[a][0], pos[a][1]), (pos[b][0], pos[b][1]), LIME, 7) for a, b in zip(win, win[1:])) + pills(pos, "wait", win)))
figs["WalkEnd"] = "\n".join(o)

# ============================================================ Card: who is one letter away?
C = card("But who is one")
t_nb, t_plain, t_forl, t_find, t_five, t_mil = at(C, "finding its"), at(C, "the plain way"), at(C, "for land"), at(C, "to find lane"), at(C, "with five thousand"), at(C, "twenty five million")
o = [g("up", 0.2, tiles("land", 14, 72, 30, 33, fs=18)), txt(78, 60, "taken", 13, MUT, cls="fade", d=0.2), g("fade", t_plain, arrow(150, 87, 176, 87, LW, 3, 8)),
     g("fade", t_nb, box(184, 8, 168, 160))]
cells = [(212 + 56 * (i % 3), 40 + 48 * (i // 3)) for i in range(9)]
ts = [t_forl + (t_find + 1.6 - t_forl) * k / 8 for k in range(9)]
for i, w in enumerate(WORDS):
    hit = one_apart("land", w)
    o.append(g("fade", t_nb + 0.2 + 0.08 * i, pill(w, *cells[i])))
    o.append(g("fade", ts[i] + 0.2, pill(w, *cells[i], "wait" if hit else "ghost")))
o.append(g("out", ts[8] + 0.6, g("fade", ts[0], cursor(cells, ts[1:], LW))))
o.append(txt(78, 128, "checks", 13, MUT, cls="fade", d=ts[0]) + swap_text(78, 160, ["3", "6", "9"], [ts[k] + 0.2 for k in (2, 5, 8)], fs=28, code=True, final_fill=LW))
o.append(g("up", t_five, box(8, 182, 344, 104, CORAL) + txt(180, 208, "5,000 words, each against the whole list", 14, LW)))
o.append(bold(180, 246, "25,000,000 checks", 28, CORAL, cls="fade", d=t_mil))
o.append(txt(180, 272, "of up to 10 letters each", 14, MUT, cls="fade", d=t_mil + 1.0))
figs["CheckAll"] = "\n".join(o)

# ============================================================ Cards: buckets
BKT = file_words(WORDS)
PATS = patterns("land")
BX = [10 + 87 * k for k in range(4)]
BWID = 79


def bucket(k, y, h, label, color=LW, d=None):
    x = BX[k]
    body = (f'<path d="M{x} {y} L{x} {y + h - 10} Q{x} {y + h} {x + 10} {y + h} L{x + BWID - 10} {y + h} Q{x + BWID} {y + h} {x + BWID} {y + h - 10} L{x + BWID} {y}" '
            f'fill="{P}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
    return body + (bold(x + BWID / 2, y - 10, label, 17, LIME, code=True) if label else "")


C = card("File each word")
t_blank, t_four, t_keep, t_put, t_same, t_now = (at(C, "blank out one"), at(C, "gives four patterns"), at(C, "keep a bucket"), at(C, "and put land"), at(C, "do the same"),
                                                at(C, "now two words"))
o = [g("up", 0.15, tiles("land", 106, 8, 34, 38))]
YB, HB = 116, 84
for k, p in enumerate(PATS):
    tk = t_blank + 0.4 + (t_four - t_blank) * k / 4
    x = 106 + 38 * k
    o.append(flash(f'<rect x="{x}" y="8" width="34" height="34" rx="7" fill="{MID}"/>' + bold(x + 17, 34, "*", 22, LIME, code=True), tk, tk + max(0.5, (t_four - t_blank) / 4) - 0.2))
    cx = BX[k] + BWID / 2
    o.append(g("fade", tk, f'<g class="move" style="--d:{tk:.2f}s;--dx:{180 - cx:g}px;--dy:-76px">{bold(cx, YB - 10, p, 17, LIME, code=True)}</g>'))
    o.append(g("fade", t_keep + 0.12 * k, bucket(k, YB, HB, "")))
    o.append(g("fade", t_put + 0.18 * k, f'<g class="move" style="--d:{t_put + 0.18 * k:.2f}s;--dx:{180 - cx:g}px;--dy:{25 - (YB + 62):g}px">{pill("land", cx, YB + 62, "done", 54, 28)}</g>'))
    mates = [w for w in BKT[p] if w != "land"]
    for w in mates:
        o.append(g("fade", t_same + 0.4 * k, f'<g class="drop" style="--d:{t_same + 0.4 * k:.2f}s">{pill(w, cx, YB + 26, "wait", 54, 28)}</g>'))
o.append(g("fade", t_same + 1.6, txt(180, 220, "the other words fill other buckets too", 13, MUT)))
o.append(g("up", t_now, box(8, 234, 344, 54, LIME) + bold(180, 256, "same bucket", 16, LIME) + txt(180, 276, "means just one letter apart", 14, LW)))
figs["Buckets"] = "\n".join(o)

C = card("Open the buckets")
t_take, t_1, t_num, t_2, t_new, t_3, t_4, t_lane, t_one = (at(C, "take land from"), at(C, "its first bucket"), at(C, "which has a number"), at(C, "the second holds"),
                                                          at(C, "so it gets four"), at(C, "the third holds"), at(C, "the last is empty"), at(C, "because lane"), at(C, "one opening"))
looks = next(l for w, _, l in TRACE if w == "land")
assert [s for _, s, _ in looks] == ["open", "open", "open", "empty"] and [n for _, _, i in looks for _, n in i] == [False, False, True, False, False]
YB, HB = 100, 84
o = [g("up", t_take, pill("land", 180, 30, "done", 62, 34, 17) + bold(224, 37, "3", 20, LIME, code=True)), txt(138, 35, "taken", 13, MUT, anchor="end", cls="fade", d=t_take)]
opened = [t_1, t_2, t_3, t_4]
for k, (p, state, inside) in enumerate(looks):
    cx = BX[k] + BWID / 2
    o.append(g("fade", 0.2, bucket(k, YB, HB, p, MID if state == "empty" else LW)))
    o.append(g("fade", opened[k], arrow(180 + (cx - 180) * 0.25, 52, cx, YB - 30, MID if state == "empty" else LIME, 3, 8)))
    o.append(g("fade", opened[k], bucket(k, YB, HB, "", CORAL if state == "empty" else LIME)))
    leave = (opened[k + 1] if k < 3 else t_one) - 0.1
    if k == 1:
        leave = t_new + 0.9
    for m, (w, is_new) in enumerate(inside):
        body = pill(w, cx, YB + (26 if len(inside) == 2 and m == 0 else 62), "wait" if w != "land" else "done", 54, 28)
        o.append(f'<g class="gone" style="--d:{leave:.2f}s">{body}</g>')
o.append(txt(BX[3] + BWID / 2, YB + 40, "emptied", 13, MUT, cls="fade", d=t_4) + txt(BX[3] + BWID / 2, YB + 58, "by lane", 13, MUT, cls="fade", d=t_lane))
o.append(bold(BX[0] + BWID / 2, YB + HB + 20, "has 4: skip", 13, MUT, cls="fade", d=t_num) + bold(BX[1] + BWID / 2, YB + HB + 20, "new: gets 4", 13, LIME, cls="fade", d=t_new)
         + bold(BX[2] + BWID / 2, YB + HB + 20, "only land", 13, MUT, cls="fade", d=t_3 + 0.3))
o.append(txt(12, 243, "queue", 13, MUT, anchor="start") + pill("band", 92, 238, "wait", 54, 28))
cx = BX[1] + BWID / 2
o.append(g("fade", t_new + 0.3, f'<g class="move" style="--d:{t_new + 0.3:.2f}s;--dx:{cx - 154:g}px;--dy:{YB + 26 - 238:g}px">{pill("lend", 154, 238, "wait", 54, 28)}</g>'))
o.append(caption("Each bucket is opened only once.", t_one, y=284))
figs["OpenBuckets"] = "\n".join(o)

# ============================================================ The code
C = card("One key for each")
_, L1 = source_lines("patterns")
_, L2 = source_lines("file_words")
t_f, t_star, t_s, t_adds = at(C, "the first function"), at(C, "with a star"), at(C, "the second goes"), at(C, "and adds each")
o = [code_window(L1 + [(0, [])] + L2, y0=8, lh=21, hl=(1, 6, 8), hl_d=[t_star, t_s + 0.4, t_adds])]
o.append(txt(180, 284, "land: *and, l*nd, la*d, lan*", 14, LIME, extra=' class="code"', cls="fade", d=t_star + 0.5))
figs["CodeFile"] = "\n".join(o)

C = card("Numbers live in")
_, L3 = source_lines("ladder_length")
t_s, t_tk, t_if, t_op, t_ea, t_dry = at(C, "the start gets"), at(C, "take a word"), at(C, "if it is"), at(C, "if not open"), at(C, "each word without"), at(C, "if the queue")
figs["CodeSearch"] = code_window(L3, y0=4, lh=18, hl=(2, 5, 7, 9, 11, 13), hl_d=[t_s, t_tk, t_if, t_op, t_ea, t_dry])

# ============================================================ Card: the cost
C = card("Far fewer steps")
t_cmp, t_mil, t_file, t_ask, t_read, t_all = (at(C, "comparing with"), at(C, "twenty five million"), at(C, "filing the words"), at(C, "asking for buckets"), at(C, "and reading them"),
                                             at(C, "in all that is"))
o = [txt(8, 24, "compare with the whole list", 14, MUT, anchor="start", cls="fade", d=t_cmp),
     f'<rect class="grow" style="--d:{t_mil:.2f}s" x="8" y="34" width="344" height="30" rx="5" fill="{CORAL}"/>',
     bold(342, 55, f"{CHECKS:,} checks", 16, INK, anchor="end", cls="fade", d=t_mil + 0.6)]
for k, (lab, t) in enumerate((("file", t_file), ("ask", t_ask), ("read", t_read))):
    x = 8 + 118 * k
    o.append(g("up", t, box(x, 86, 108, 70) + txt(x + 54, 110, lab, 14, MUT) + bold(x + 54, 140, "50,000", 21, LW)))
    if k:
        o.append(bold(x - 5, 128, "+", 16, MUT, cls="fade", d=t))
o.append(txt(8, 186, "open buckets instead", 14, MUT, anchor="start", cls="fade", d=t_all))
o.append(f'<rect class="grow" style="--d:{t_all + 0.3:.2f}s" x="8" y="196" width="{344 * STEPS_NEW / CHECKS:.2f}" height="30" fill="{LIME}"/>')
o.append(bold(20, 217, f"{STEPS_NEW:,} steps", 16, LIME, anchor="start", cls="fade", d=t_all + 0.7))
assert round(CHECKS / STEPS_NEW) == 167
o.append(caption("Over 160 times fewer", t_all + 1.6, y=270, fs=20))
figs["Cost"] = "\n".join(o)

# ============================================================ Card: both ends
C = card("Or search from both")
t_l, t_p, t_small, t_touch, t_test, t_one, t_two = (at(C, "from lake"), at(C, "from pond"), at(C, "always grow"), at(C, "when they touch"), at(C, "in a test"), at(C, "one search had"),
                                                   at(C, "two searches met"))
ans, rounds = both_ends_trace(START, END, WORDS)
assert ans == 6 and [r[0] for r in rounds] == [0, 1, 1, 0, 0] and rounds[-1][2] == ("bane", "band")
pos = places(28, 92)
o = [edges(pos)]
tr = [t_l + 0.7, t_p + 0.7, t_small, t_small + (t_touch - t_small) * 0.55]
late = []
grown = {START: 0, END: 1}
late.append(g("pop", t_l, pill(START, *pos[START], "wait")) + g("pop", t_p, pill(END, *pos[END], "white")))
for (side, new, _), t in zip(rounds, tr):
    for w in new:
        for a in list(grown):
            if grown[a] == side and one_apart(a, w) and a not in new:
                o.append(line(pos[a], pos[w], LIME if side == 0 else WHITE, 4, "draw", t - 0.3))
        late.append(g("pop", t, pill(w, *pos[w], "wait" if side == 0 else "white")))
    for w in new:
        grown[w] = side
o.append(g("fade", t_touch, line(pos["bane"], pos["band"], CORAL, 7)))
o.append(pills(pos))
o += late
o.append(g("pop", t_touch, halo(*pos["bane"], CORAL) + halo(*pos["band"], CORAL)))
o.append(txt(180, 134, "they touch: 3 words + 3 words = 6", 14, LW, cls="fade", d=t_touch + 0.4))
o.append(g("fade", t_test, box(8, 148, 344, 142) + txt(180, 172, "words numbered, list of 5,000", 13, MUT)))
o.append(txt(20, 196, "one search", 14, LW, anchor="start", cls="fade", d=t_one) + bold(340, 196, "all 5,000", 16, CORAL, anchor="end", cls="fade", d=t_one + 0.4))
o.append(f'<rect class="grow" style="--d:{t_one + 0.2:.2f}s" x="20" y="204" width="320" height="20" rx="4" fill="{CORAL}"/>')
o.append(txt(20, 250, "two searches", 14, LW, anchor="start", cls="fade", d=t_two) + bold(340, 250, f"{TWO_SIDES}", 16, LIME, anchor="end", cls="fade", d=t_two + 0.6))
o.append(f'<rect class="grow" style="--d:{t_two + 0.4:.2f}s" x="20" y="258" width="{320 * TWO_SIDES / ONE_SIDE:.1f}" height="20" rx="4" fill="{LIME}"/>')
figs["BothEnds"] = "\n".join(o)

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
    assert {h.lower() for h in re.findall(r'(?<!&)#[0-9a-fA-F]{3,6}\b', body)} <= {G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE}, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if TIMED else "estimated timings")
