"""Generate the lc-palindrome-partitioning short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-palindrome-partitioning/figures.py src/components/shorts/figures/lc-palindrome-partitioning
Walk timings come from public/shorts/lc-palindrome-partitioning/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (first_pieces, partition, partition_every_way, partition_short_loop,  # noqa: E402
                      partition_table, table_order, walk_trace, work)

OUT = sys.argv[1]
SLUG = "lc-palindrome-partitioning"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

WORD, MIXED = "level", "racecarannakayak"
N = len(WORD)
WAYS = partition(WORD)
assert WAYS == partition_table(WORD) == [["l", "e", "v", "e", "l"], ["l", "eve", "l"], ["level"]]
assert sorted(partition_every_way(WORD)) == sorted(WAYS)
FIRST = first_pieces(WORD)
assert FIRST == dict(l=8, le=4, lev=2, leve=1, level=1)
SMALL = work(WORD)
assert (SMALL["patterns"], SMALL["tests"], SMALL["answers"]) == (16, 16, 3)
BIG = work(MIXED)
assert (BIG["patterns"], BIG["looked"], BIG["tests"], BIG["stretches"], BIG["answers"]) == (32768, 70228, 648, 136, 60)
assert len(partition_every_way(MIXED)) == 60 and partition_short_loop(WORD) == []
EV = walk_trace(WORD)
assert sum(k == "place" for k, _ in EV) == 8 and sum(k == "reject" for k, _ in EV) == 8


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


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                title = next(t for t, n in TITLES.items() if n == c)
                assert i >= len(title.split()), (c, phrase, "matched in the title")
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def chip(cx, y, v, state="on", w=40, h=36, fs=18, cls="", d=None):
    return cell(cx - w / 2, y, w, h, v, state, fs, cls, d)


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


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls); a negative t_in means already there. Gone at t_out (negative: not drawn)."""
    if t_out is not None and t_out < 0:
        return ""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)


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


def swap_list(x, y, items, fs=15, anchor="middle"):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'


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


def panel(x, y, w, h, stroke=None, fill=P, rx=10, cls="", d=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'
    return g(cls, d, r) if cls else r


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "or"}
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


def cut_lines():
    """The inner cut function of partition, as it is in solution.py."""
    src = SRC.split("\n")
    i0 = next(i for i, l in enumerate(src) if l.startswith("def partition("))
    start = next(i for i in range(i0, len(src)) if src[i].strip().startswith("def cut("))
    body = [src[start]]
    for l in src[start + 1:]:
        if not l.strip():
            break
        body.append(l)
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip()) - 4) // 4, colour_line(l)) for l in body]


def tiles(x0, y, s, w=30, h=30, state="on", fs=17, gap=2, cls="", d=None):
    """One cell per letter."""
    return "".join(cell(x0 + w * i, y, w - gap, h, ch, state, fs, cls, None if d is None else d) for i, ch in enumerate(s))


def pieces(cx, y, parts, cw=22, h=32, gap=8, fs=17, states=None, ts=None, cls="pop", pad=8):
    """A way of cutting: one box per piece, centred on cx. Returns (svg, [(x, width)])."""
    ws = [cw * len(p) + pad for p in parts]
    x = cx - (sum(ws) + gap * (len(ws) - 1)) / 2
    out, spots = [], []
    for k, (p, w) in enumerate(zip(parts, ws)):
        st = states[k] if states else "on"
        out.append(cell(x, y, round(w), h, p, st, fs, cls if ts else "", ts[k] if ts else None))
        spots.append((x, w))
        x += w + gap
    return "".join(out), spots


figs = {}

# ---------- Cover ----------
cv = [tiles(105, 14, WORD, fs=18, h=34), txt(180, 70, "cut it into palindromes", 13, MUT)]
for r, way in enumerate(WAYS):
    y = 86 + 52 * r
    cv.append(pieces(180, y, way, cw=24, h=38, gap=8, fs=19, states=["hit"] * len(way))[0])
cv.append(caption("Three ways to cut level", 0.3, y=270, fs=17))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: pieces that read the same ----------
C = card("Cut a word so every piece")
q_def = at(C, "reads the same forwards")
q_word = at(C, "cut the word level")
q_l1, q_eve, q_l2 = at(C, "into l eve and l", 1), at(C, "into l eve and l", 2), at(C, "into l eve and l", 4)
q_ok = at(C, "every piece is one")
q_lev = at(C, "cut it into l e v", 3)
q_el = at(C, "v and e l", 2)
q_no = at(C, "neither piece is")
q = [tiles(105, 8, WORD, fs=18, h=34, cls="pop", d=q_word)]
q.append(txt(180, 62, "palindrome: same forwards and backwards", 13, MUT, cls="fade", d=q_def))
body_, spots = pieces(180, 80, ["l", "eve", "l"], cw=24, h=36, gap=14, fs=19, states=["hit"] * 3, ts=[q_l1, q_eve, q_l2])
q.append(body_)
for k, (x, w) in enumerate(spots):
    q.append(bold(x + w / 2, 138, "✓", 18, LIME, cls="pop", d=q_ok + 0.2 * k))
q.append(line(30, 156, 330, 156, MID, 2))
body_, spots = pieces(180, 170, ["lev", "el"], cw=24, h=36, gap=76, fs=19, states=["bad"] * 2, ts=[q_lev, q_el])
q.append(body_)
for k, ((x, w), back) in enumerate(zip(spots, ["vel", "le"])):
    q.append(txt(x + w / 2, 228, f"backwards: {back}", 13, CORAL, cls="fade", d=q_no + 0.3 * k))
    q.append(bold(x + w / 2, 250, "✗", 18, CORAL, cls="pop", d=q_no + 0.3 * k + 0.1))
q.append(caption("Every piece must pass.", q_no + 1.2, y=282))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: every answer ----------
C = card("List every way")
a3 = at(C, "three ways")
a5 = at(C, "five single letters")
a_eve = at(C, "l eve and l")
a_whole = at(C, "the whole word")
a_order = at(C, "pieces stay in word order")
a_use = at(C, "use every letter once")
ev_ = [txt(180, 26, "answer: a list of ways", 14, MUT, cls="fade", d=a3)]
for r, (way, t) in enumerate(zip(WAYS, [a5, a_eve, a_whole])):
    y = 46 + 56 * r
    ev_.append(panel(12, y - 4, 336, 46, None, P, rx=10, cls="fade", d=t - 0.15))
    ev_.append(bold(30, y + 26, str(r + 1), 16, LIME, cls="fade", d=t - 0.1))
    ev_.append(pieces(190, y, way, cw=22, h=38, gap=8, fs=18, ts=[t + 0.15 * k for k in range(len(way))])[0])
ev_.append(g("fade", a_order, arrow(70, 224, 290, 224, LIME, 3, 8) + bold(180, 244, "word order", 14, LIME)))
ev_.append(caption("Each way uses every letter once.", a_use, y=278))
figs["EveryAnswer"] = "\n".join(ev_)

# ---------- The rules ----------
C = card("At most sixteen letters")
r_16 = at(C, "one to sixteen")
r_one = at(C, "a single letter")
r_ans = at(C, "always an answer")
r_gaps = at(C, "fifteen gaps")
r_ways = at(C, "thirty two thousand")
r_fine = at(C, "trying many cuts")
ru = [txt(16, 22, "1 to 16 lowercase letters", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=r_16)]
for k in range(16):
    ru.append(cell(16 + 20.5 * k, 32, 17, 28, "?", "panel", 13, "pop", r_16 + 0.05 * k))
for k in range(15):
    x = 16 + 20.5 * k + 18.75
    ru.append(g("fade", r_gaps + 0.05 * k, line(x, 66, x, 80, LIME, 2.5)))
ru.append(bold(180, 100, "15 gaps", 15, LIME, cls="fade", d=r_gaps + 0.3))
ru.append(g("up", r_one, panel(16, 116, 328, 46, None, P, rx=10) + cell(28, 123, 32, 32, "z", "hit", 18)
            + bold(74, 145, "one letter always passes", 14, LW, anchor="start")))
ru.append(g("fade", r_ans, bold(322, 146, "✓", 20, LIME)))
ru.append(g("pop", r_ways, panel(40, 178, 280, 62, LIME, rx=12) + bold(180, 210, "at most 32,768 ways", 20, LW)
            + txt(180, 230, "2 × 2 × ... × 2, fifteen times", 13, MUT)))
ru.append(caption("Small enough to try many cuts.", r_fine, y=274))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: what is left ----------
C = card("What is left after the first cut")
w_cut = at(C, "cut off the first letter")
w_l = at(C, "letter l", 1)
w_rest = at(C, "what remains")
w_must = at(C, "its pieces must")
w_same = at(C, "same question")
WX = 80
wl = [tiles(WX, 24, WORD, w=40, h=42, fs=22)]
wl.append(g("fade", w_l, cell(WX - 8, 24, 38, 42, "l", "hit", 22)))
wl.append(g("draw", 0, ""))
wl.append(g("fade", w_cut, line(WX + 36, 14, WX + 36, 78, LIME, 3.5)))
wl.append(bold(WX + 11, 90, "cut", 14, LIME, cls="fade", d=w_l))
wl.append(g("fade", w_rest, f'<rect x="{WX + 40}" y="20" width="162" height="50" rx="8" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>'
            + bold(WX + 121, 90, "still to cut", 14, LW)))
wl.append(g("slide2", w_must, arrow(WX + 121, 100, WX + 121, 134, MUT, 2.5, 7)))
wl.append(g("up", w_must + 0.2, tiles(121, 144, "evel", w=30, h=32, fs=17)))
wl.append(txt(180, 200, "pieces that read the same backwards", 13, MUT, cls="fade", d=w_must + 0.5))
wl.append(g("pop", w_same, panel(60, 218, 240, 40, LIME, rx=12) + bold(180, 244, "a shorter word", 17, LW)))
wl.append(caption("Same question, shorter word.", w_same + 0.5, y=282))
figs["WhatsLeft"] = "\n".join(x for x in wl if x != '<g class="draw" style="--d:0.00s"></g>')

# ---------- The obvious way: a switch in every gap ----------
C = card("At every gap")
s_four = at(C, "four gaps")
s_each = at(C, "at each gap")
s_not = at(C, "or you do not")
s_two = [at(C, "two times two times two times two", w) for w in (0, 2, 4, 6)]
s_16 = at(C, "sixteen ways")
s_build = at(C, "build every one")
s_check = at(C, "check all of its pieces")
TX, TW = 40, 64
gs = []
for i, ch in enumerate(WORD):
    gs.append(cell(TX + TW * i, 24, 26, 34, ch, "on", 19))
GX = [TX + TW * i + 45 for i in range(N - 1)]
for k, x in enumerate(GX):
    gs.append(g("pop", s_four + 0.15 * k, f'<circle cx="{x}" cy="41" r="13" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + bold(x, 46, "?", 14, LIME)))
    gs.append(g("fade", s_each + 0.15 * k, bold(x, 80, "cut", 13, LIME)))
    gs.append(g("fade", s_not + 0.15 * k, bold(x, 98, "or not", 13, MUT)))
for k, x in enumerate(GX):
    gs.append(g("pop", s_two[k], bold(x, 136, "2", 24, LW)))
    if k:
        gs.append(g("fade", s_two[k], bold((GX[k - 1] + x) / 2, 134, "×", 18, MUT)))
gs.append(g("pop", s_16, panel(100, 150, 160, 36, LIME, rx=12) + bold(180, 175, "= 16 ways", 18, LW)))
# one of the sixteen, built and checked
gs.append(txt(180, 208, "one of them: cut gap 1 and gap 4", 13, MUT, cls="fade", d=s_build))
body_, spots = pieces(180, 218, ["l", "eve", "l"], cw=22, h=32, gap=12, fs=17, ts=[s_build + 0.2 + 0.15 * k for k in range(3)])
gs.append(body_)
for k, (x, w) in enumerate(spots):
    gs.append(bold(x + w / 2, 272, "✓", 17, LIME, cls="pop", d=s_check + 0.3 * k))
figs["GapSwitches"] = "\n".join(gs)

# ---------- The obvious way: all sixteen ----------
C = card("Only three of the sixteen")
o_all = at(C, "all sixteen ways")
o_most = at(C, "most have a piece")
o_three = at(C, "only three pass")
o_good = [at(C, "every letter alone"), at(C, "then l eve and l", 1), at(C, "the whole word")]


def way_of(mask):
    out, start = [], 0
    for i in range(1, N):
        if mask & (1 << (i - 1)):
            out.append(WORD[start:i])
            start = i
    out.append(WORD[start:])
    return out


ALL = [way_of(m) for m in range(2 ** (N - 1))]
assert [w for w in ALL if all(p == p[::-1] for p in w)] == partition_every_way(WORD)
# show them by first piece, longest last
ALL.sort(key=lambda w: (len(w[0]), -len(w), w))
sw = [txt(180, 18, "all 16 ways, | marks a cut", 13, MUT, cls="fade", d=0.1)]
good_i = 0
for n, way in enumerate(ALL):
    col, row = n % 4, n // 4
    x, y = 10 + 86 * col, 28 + 54 * row
    s = "|".join(way)
    box = f'<rect x="{x}" y="{y}" width="82" height="42" rx="8" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
    label = f'<text class="code" x="{x + 41}" y="{y + 26}" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">{s}</text>'
    sw.append(g("pop", o_all + 0.07 * n, box + label))
    bad = next((k for k, p in enumerate(way) if p != p[::-1]), None)
    if bad is None:
        t = o_good[[WAYS.index(way)][0]]
        sw.append(g("pop", t, f'<rect x="{x}" y="{y}" width="82" height="42" rx="8" fill="{LIME}"/>'
                    f'<text class="code" x="{x + 41}" y="{y + 26}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">{s}</text>'))
    else:
        spans = []
        for k, p in enumerate(way):
            if k:
                spans.append(f'<tspan fill="{MUT}">|</tspan>')
            spans.append(f'<tspan fill="{CORAL if p != p[::-1] else MUT}">{p}</tspan>')
        sw.append(g("fade", o_most + 0.05 * n, box + f'<text class="code" x="{x + 41}" y="{y + 26}" text-anchor="middle" font-size="13" font-weight="600">{"".join(spans)}</text>'))
sw.append(caption("3 pass. 13 have a bad piece (coral).", o_three, y=266, fs=15))
figs["SixteenWays"] = "\n".join(sw)

# ---------- The cost: ways grouped by first piece ----------
C = card("A bad first piece")
d_take = at(C, "take l and e")
d_back = at(C, "backwards it reads")
d_four = at(C, "four of the sixteen")
d_built = at(C, "each one is built")
d_two = at(C, "two more start")
d_one = at(C, "one with l e v e")
d_seven = at(C, "seven ways")
rows = [("l", 0.2), ("le", d_take), ("lev", d_two), ("leve", d_one), ("level", 0.5)]
dm = [txt(16, 22, "first piece", 13, MUT, anchor="start"), txt(100, 22, "ways that start with it", 13, MUT, anchor="start")]
for r, (p, t) in enumerate(rows):
    y = 34 + 40 * r
    bad = p != p[::-1]
    dm.append(g("fade", t, bold(16, y + 21, p, 17, CORAL if bad else LW, anchor="start", code=True)))
    for k in range(FIRST[p]):
        tt = t + 0.1 * k
        if p == "le":
            tt = d_four + 0.25 * k
        dm.append(g("pop", tt, f'<rect x="{100 + 27 * k}" y="{y + 4}" width="23" height="23" rx="4" fill="{CORAL if bad else LW}"/>'))
    cnt_t = d_four + 1.0 if p == "le" else t + 0.2
    dm.append(g("fade", cnt_t, bold(100 + 27 * FIRST[p] + 8, y + 21, str(FIRST[p]), 15, CORAL if bad else LW, anchor="start")))
dm.append(g("fade", d_back, txt(344, 82 - 8 + 20, "backwards: el", 13, CORAL, anchor="end")))
dm.append(g("pop", d_seven, panel(30, 238, 300, 42, CORAL, rx=12) + bold(180, 265, "4 + 2 + 1 = 7 doomed of 16", 17, CORAL)))
figs["Doomed"] = "\n".join(dm)

# ---------- The key idea: check first ----------
C = card("Check each piece")
k_cut = at(C, "cut one piece")
k_read = at(C, "if it reads the same")
k_keep = at(C, "keep it")
k_rest = at(C, "cut the rest")
k_not = at(C, "if not")
k_drop = at(C, "drop it")
k_back = at(C, "take it back")
k_long = at(C, "try a longer one")
k_pat = at(C, "this is the backtracking")
kf = [g("pop", k_cut, panel(120, 8, 120, 34, None, LW, rx=10) + bold(180, 31, "cut a piece", 15, G))]
kf.append(g("fade", k_read, arrow(180, 44, 180, 62, MUT, 2.5, 6) + panel(60, 66, 240, 34, MUT) + bold(180, 89, "same backwards?", 15, LW)))
kf.append(g("fade", k_keep, arrow(110, 102, 92, 122, LIME, 3, 7) + bold(72, 117, "yes", 14, LIME)))
kf.append(g("up", k_keep, panel(8, 126, 166, 52, LIME, rx=10) + bold(91, 148, "keep it,", 14, LIME)))
kf.append(g("fade", k_rest, bold(91, 168, "cut the rest", 14, LIME)))
kf.append(g("fade", k_not, arrow(250, 102, 268, 122, CORAL, 3, 7) + bold(290, 117, "no", 14, CORAL)))
kf.append(g("up", k_drop, panel(186, 126, 166, 52, CORAL, rx=10) + bold(269, 158, "drop it", 15, CORAL)))
kf.append(g("fade", k_back, arrow(180, 182, 180, 196, MUT, 2.5, 6) + bold(180, 214, "take it back, try longer", 14, LW)))
kf.append(g("pop", k_pat, panel(40, 228, 280, 58, LIME, rx=14) + bold(180, 254, "backtracking", 20, LIME)
            + bold(180, 276, "Coding Patterns, part 18", 13, LW)))
figs["CheckFirst"] = "\n".join(kf)

# ---------- Why it works: a bad piece stays bad ----------
C = card("A bad piece can never")
n_later = at(C, "later cuts only touch")
n_stays = at(C, "stays l e")
n_skip = at(C, "skipping it loses nothing")
n_one = at(C, "exactly one first piece")
n_try = at(C, "try each good one")
n_all = at(C, "every answer once")
under_le = [w for w in ALL if w[0] == "le"]
assert len(under_le) == 4
nf = [cell(86, 10, 52, 34, "le", "bad", 18), tiles(146, 10, "vel", w=30, h=34, fs=18, state="off")]
nf.append(g("fade", n_stays, bold(112, 62, "stays le", 13, CORAL)))
nf.append(g("fade", n_later, bold(190, 62, "cuts go here", 13, MUT)))
for k, way in enumerate(under_le):
    x, y = 14 + 170 * (k % 2), 74 + 34 * (k // 2)
    nf.append(g("pop", n_later + 0.3 + 0.2 * k, panel(x, y, 162, 28, None, P, rx=8) + bold(x + 81, y + 19, "|".join(way), 14, MUT, code=True)))
    nf.append(g("draw" if False else "fade", n_skip + 0.15 * k, line(x + 40, y + 14, x + 122, y + 14, CORAL, 2.5)))
nf.append(line(16, 150, 344, 150, MID, 2))
nf.append(txt(180, 170, "every answer, by its first piece", 13, MUT, cls="fade", d=n_one))
for k, way in enumerate(WAYS):
    y = 180 + 30 * k
    nf.append(g("fade", n_one + 0.3 * k, pieces(180, y, way, cw=17, h=24, gap=6, fs=14)[0]))
    states = ["hit"] + ["off"] * (len(way) - 1)
    nf.append(g("fade", n_try + 0.4 * k, pieces(180, y, way, cw=17, h=24, gap=6, fs=14, states=states)[0]))
nf.append(caption("None missed, none twice.", n_all, y=286, fs=14))
figs["NeverFixed"] = "\n".join(nf)

# ---------- Why it works: no dead ends ----------
C = card("No path ever gets stuck")
t_one = at(C, "a single letter")
t_after = at(C, "after any good pieces")
t_rest = at(C, "cut the rest into single letters")
t_every = at(C, "every piece you keep")
t_waste = at(C, "the only waste")
ns = [g("pop", t_one, cell(64, 10, 36, 34, "v", "hit", 18) + bold(112, 33, "reads the same backwards", 14, LIME, anchor="start"))]
ns.append(txt(180, 72, "good pieces so far", 13, MUT, cls="fade", d=t_after))
ns.append(g("pop", t_after, cell(75, 84, 34, 36, "l", "hit", 18) + cell(117, 84, 34, 36, "e", "hit", 18)))
ns.append(g("out", t_rest, g("fade", t_after + 0.3, cell(167, 84, 110, 36, "vel", "panel", 18))))
for k, ch in enumerate("vel"):
    ns.append(g("pop", t_rest + 0.2 * k, cell(167 + 40 * k, 84, 34, 36, ch, "on", 18)))
ns.append(g("fade", t_rest + 0.6, bold(230, 140, "always possible", 13, LW)))
ns.append(g("pop", t_every, panel(60, 152, 240, 38, LIME, rx=12) + bold(180, 177, "✓ an answer is reached", 15, LIME)))
ns.append(txt(16, 218, "checks in level: 8 pass, 8 fail", 13, MUT, anchor="start", cls="fade", d=t_waste))
for k in range(16):
    ns.append(g("pop", t_waste + 0.06 * k, f'<rect x="{16 + 20.6 * k:.1f}" y="230" width="17" height="24" rx="4" fill="{LIME if k < 8 else CORAL}"/>'))
ns.append(caption("Only failed checks are wasted.", t_waste + 1.2, y=282))
figs["NeverStuck"] = "\n".join(ns)

# ---------- The walk ----------
ROOT_POS = (206, 52)
POS = {
    ("l",): (100, 84), ("le",): (194, 84), ("lev",): (230, 84), ("leve",): (272, 84), ("level",): (323, 84),
    ("l", "e"): (58, 116), ("l", "ev"): (116, 116), ("l", "eve"): (178, 116), ("l", "evel"): (246, 116),
    ("l", "e", "v"): (30, 148), ("l", "e", "ve"): (78, 148), ("l", "e", "vel"): (128, 148), ("l", "eve", "l"): (178, 148),
    ("l", "e", "v", "e"): (30, 180), ("l", "e", "v", "el"): (80, 180),
    ("l", "e", "v", "e", "l"): (30, 212),
}
ANS = {tuple(w): k for k, w in enumerate(WAYS)}


def pill_w(label):
    return max(22, 8 * len(label) + 10)


def pill(x, y, label, fill, ink, stroke=None):
    w = pill_w(label)
    s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    return (f'<rect x="{x - w / 2:g}" y="{y - 11}" width="{w}" height="22" rx="11" fill="{fill}"{s}/>'
            f'<text class="code" x="{x:g}" y="{y + 4.6}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{label}</text>')


def bar(path, col, fill):
    """Outline the last piece of path on the word."""
    a = sum(len(p) for p in path[:-1])
    b = a + len(path[-1])
    return (f'<rect x="{105 + 30 * a}" y="7" width="{30 * (b - a) - 2}" height="32" rx="7" fill="{fill}" fill-opacity="0.35" stroke="{col}" stroke-width="3"/>')


def walk_card(c, card_evs, times, static_evs=(), cap=None, cap_t=None):
    evs = [(k, p, -1.0) for k, p in static_evs] + [(k, p, t) for (k, p), t in zip(card_evs, times)]
    place_t, rej_t, found_t, undo_t = {}, {}, {}, {}
    for kind, path, t in evs:
        {"place": place_t, "reject": rej_t, "found": found_t, "undo": undo_t}[kind][path] = t
    out = [tiles(105, 8, WORD, fs=17, h=30, gap=2)]
    # outlines on the word: kept pieces stay until taken back, failed ones only until the next event
    for k, (kind, path, t) in enumerate(evs):
        if kind == "place":
            u = undo_t.get(path)
            out.append(life(bar(path, LIME, LIME), t, u))
        elif kind == "reject" and t >= 0:
            nxt = next((e[2] for e in evs[k + 1:]), None)
            out.append(life(bar(path, CORAL, CORAL), t, None if nxt is None else max(nxt, t + 0.5)))
    # edges
    for table, col, dash in ((place_t, MUT, None), (rej_t, CORAL, "4 4")):
        for path, t in table.items():
            px, py = POS[path[:-1]] if path[:-1] else ROOT_POS
            x, y = POS[path]
            out.append(life(line(px, py, x, y, col, 1.6, dash=dash), t))
    for path, t in place_t.items():
        px, py = POS[path[:-1]] if path[:-1] else ROOT_POS
        x, y = POS[path]
        u = undo_t.get(path)
        if t < 0:
            if u is None:
                out.append(line(px, py, x, y, LIME, 4))
            elif u >= 0:
                out.append(g("out", u, line(px, py, x, y, LIME, 4)))
        else:
            out.append(life(line(px, py, x, y, LIME, 4, "draw", t), -1, u))
    out.append(pill(*ROOT_POS, "start", P, LW, MUT))
    for path, t in place_t.items():
        x, y = POS[path]
        out.append(life(pill(x, y, path[-1], LW, G), t, None, "pop"))
        if t >= 0:
            out.append(life(pill(x, y, path[-1], LIME, G), t, undo_t.get(path), "pop"))
    for path, t in rej_t.items():
        x, y = POS[path]
        if t < 0:
            out.append(pill(x, y, path[-1], P, CORAL, CORAL))
        else:
            out.append(g("pop", t, pill(x, y, path[-1], CORAL, INK)))
    # answers
    out.append(txt(180, 238, "saved answers", 12, MUT))
    for way, k in ANS.items():
        x = 8 + 117 * k
        out.append(f'<rect x="{x}" y="244" width="110" height="24" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        t = found_t.get(way)
        if t is not None:
            out.append(life(f'<rect x="{x}" y="244" width="110" height="24" rx="6" fill="{LIME}"/>' + bold(x + 55, 261, "|".join(way), 13, G, code=True), t, None, "pop"))
    # running message
    msgs = []
    for (kind, path), t in zip(card_evs, times):
        if kind == "place":
            msgs.append([t, f"{path[-1]}: same backwards, keep", LIME, 2])
        elif kind == "reject":
            msgs.append([t, f"{path[-1]}: backwards it is {path[-1][::-1]}", CORAL, 3])
        elif kind == "found":
            msgs.append([t, "end of word: save the path", LIME, 4])
        else:
            msgs.append([t, f"take back {path[-1]}", MUT, 1])
    ms = thin(msgs, 0.6)
    out.append(swap_list(180, 288, ms, fs=13))
    return "\n".join(out)


def thin(ms, gap):
    """Drop the less important of two messages that come closer than gap."""
    ms = [m[:] for m in ms]
    while True:
        close = [k for k in range(len(ms) - 1) if ms[k + 1][0] - ms[k][0] < gap]
        if not close:
            return [tuple(m[:3]) for m in ms]
        k = close[0]
        del ms[k if ms[k][3] < ms[k + 1][3] else k + 1]


def stamp(c, evs, marks):
    """marks: one (phrase, word[, nth]) or None per event; None follows the one before."""
    assert len(evs) == len(marks)
    ts = []
    for m in marks:
        ts.append(at(c, m[0], m[1], *m[2:]) if m else ts[-1] + 0.35)
    return increasing(ts, 0.2)


def cut_at(kind, path):
    return EV.index((kind, path))


i1 = cut_at("undo", ("l", "e"))
i2 = cut_at("undo", ("l",))
EV1, EV2, EV3 = EV[:i1 + 1], EV[i1 + 1:i2 + 1], EV[i2 + 1:-1]
assert EV[-1] == ("undo", ("level",)) and len(EV1) == 13 and len(EV2) == 8 and len(EV3) == 5, (len(EV1), len(EV2), len(EV3))

C = card("First, cut off single")
T1 = stamp(C, EV1, [("cut off l", 2), ("then e", 1), ("then v", 1), ("then e", 1, 2), ("then l", 1),
                    ("word is used up", 0), ("take back l and e", 2), ("take back l and e", 4),
                    ("try e l", 1), ("take back v", 0), ("try v e", 1), ("then v e l", 1), ("take back e too", 0)])
figs["WalkSingles"] = walk_card(C, EV1, T1)

C = card("Then try eve")
T2 = stamp(C, EV2, [("try e v", 1), ("try eve", 1, 2), ("only l is left", 1), ("and save l eve l", 1),
                    ("take them back", 0), ("take them back", 2), ("try e v e l", 1), ("everything that starts", 0)])
figs["WalkEve"] = walk_card(C, EV2, T2, static_evs=EV1)

C = card("Last, the whole word")
T3 = stamp(C, EV3, [("l e fails", 0), ("l e v fails", 0), ("l e v e fails", 0), ("then level", 1), ("nothing is left", 0)])
figs["WalkWhole"] = walk_card(C, EV3, T3, static_evs=EV1 + EV2)

# ---------- The code ----------
C = card("Check, cut the rest")
CUT = cut_lines()
assert len(CUT) == 10, len(CUT)
c_start = at(C, "cut from a start")
c_end = at(C, "at the end of the word")
c_every = at(C, "try every end")
c_step = at(C, "a step of minus one")
c_add = at(C, "if it matches")
LH, Y0 = 23, 8
cd = [code_window(CUT, y0=Y0, lh=LH, d0=0.2)]


def hl(i0, i1_, t, t_out=None):
    y = Y0 + 44 + i0 * LH - 16
    body_ = f'<rect x="14" y="{y}" width="332" height="{(i1_ - i0 + 1) * LH - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(body_, t, t_out)


cd.append(hl(1, 3, c_end, c_every - 0.1))
cd.append(hl(4, 4, c_every, c_step - 0.1))
cd.append(hl(5, 6, c_step, c_add - 0.1))
cd.append(hl(7, 9, c_add))
cd.append(caption("n = len(s), then start with cut(0)", c_start, y=288, color=MUT, fs=13))
figs["Code"] = "\n".join(cd)

# ---------- Watch out: the loop stops short ----------
C = card("The end must reach")
e_slice = at(C, "a slice leaves out")
e_past = at(C, "one past the last letter")
e_short = at(C, "stop one short")
e_hold = at(C, "hold the last letter")
e_never = at(C, "never reaches the end")
e_empty = at(C, "answer is empty")
SX = 80
sl = [txt(16, 22, "s[0:4] is leve: 4 is left out", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=e_slice)]
for i, ch in enumerate(WORD):
    sl.append(cell(SX + 40 * i, 34, 38, 36, ch, "on", 19))
for i in range(N + 1):
    sl.append(txt(SX + 40 * i - 1, 90, str(i), 13, MUT, cls="fade", d=e_slice + 0.08 * i))
sl.append(txt(16, 90, "cut at", 13, MUT, anchor="start", cls="fade", d=e_slice))
sl.append(g("fade", e_past, f'<circle cx="{SX + 40 * N - 1}" cy="85" r="11" fill="none" stroke="{LIME}" stroke-width="2"/>'))
sl.append(g("up", e_short, panel(8, 104, 344, 40, CORAL, rx=10) + bold(180, 129, "range(start + 1, n)", 15, CORAL, code=True)))
sl.append(g("fade", e_hold, cell(SX + 160, 34, 38, 36, "l", "bad", 19) + bold(SX + 179, 24, "✗", 16, CORAL)))
sl.append(g("fade", e_never, bold(180, 168, "start never reaches 5", 14, CORAL)))
sl.append(g("pop", e_empty, panel(100, 178, 160, 34, CORAL, rx=10) + bold(180, 201, "answer: [ ]", 15, CORAL, code=True)))
sl.append(g("up", e_empty + 1.0, panel(8, 228, 344, 40, LIME, rx=10) + bold(180, 253, "range(start + 1, n + 1)", 15, LIME, code=True)))
sl.append(caption("The + 1 lets the end reach 5.", e_empty + 1.4, y=288, fs=14))
figs["ShortLoop"] = "\n".join(sl)

# ---------- The faster check: the repeated work ----------
C = card("The same stretch is checked")
p_twice = at(C, "checked twice")
p_take = at(C, "now take racecar")
p_648 = at(C, "six hundred and forty eight")
p_136 = at(C, "one hundred and thirty six")
rp = [txt(16, 20, "two paths, the same piece", 13, MUT, anchor="start", cls="fade", d=0.1)]
for r, way in enumerate(WAYS[:2]):
    y = 30 + 38 * r
    n_ = len(way)
    st = ["on"] * (n_ - 1) + ["panel"]
    body_, spots = pieces(150, y, way, cw=22, h=30, gap=6, fs=16, states=st)
    rp.append(body_)
    x, w = spots[-1]
    rp.append(g("pop", p_twice + 0.4 * r, cell(x, y, round(w), 30, way[-1], "bad", 16)))
    rp.append(g("fade", p_twice + 0.4 * r, bold(x + w + 12, y + 20, f"check {r + 1}", 13, CORAL, anchor="start")))
rp.append(line(16, 114, 344, 114, MID, 2))
words_ = ["racecar", "anna", "kayak"]
assert "".join(words_) == MIXED
rp.append(pieces(180, 128, words_, cw=13, h=32, gap=8, fs=15, ts=[p_take + 0.3 * k for k in range(3)], pad=10)[0])
rp.append(txt(180, 180, "one word of 16 letters", 13, MUT, cls="fade", d=p_take + 0.9))
rp.append(txt(16, 204, "checks made", 13, LW, anchor="start", cls="fade", d=p_648))
rp.append(f'<rect class="grow" style="--d:{p_648:.2f}s" x="16" y="210" width="328" height="22" rx="5" fill="{CORAL}"/>')
rp.append(bold(338, 226, str(BIG["tests"]), 14, INK, anchor="end", cls="fade", d=p_648 + 0.7))
W136 = round(328 * BIG["stretches"] / BIG["tests"])
rp.append(txt(16, 254, "different stretches", 13, LW, anchor="start", cls="fade", d=p_136))
rp.append(f'<rect class="grow" style="--d:{p_136:.2f}s" x="16" y="260" width="{W136}" height="22" rx="5" fill="{LIME}"/>')
rp.append(bold(24 + W136, 276, str(BIG["stretches"]), 14, LIME, anchor="start", cls="fade", d=p_136 + 0.6))
figs["RepeatChecks"] = "\n".join(rp)

# ---------- The faster check: the table ----------
C = card("Remember a yes or no")
b_fill = at(C, "fill a table")
b_short = at(C, "shortest stretches first")
b_match = at(C, "end letters match")
b_inside = at(C, "its inside does too")
b_done = at(C, "already filled")
b_look = at(C, "one look")
GX0, GY0, CW_, CH_ = 92, 32, 44, 28
tb = [txt(GX0 + CW_ * N / 2, 12, "last letter →", 12, MUT), txt(34, 108, "first", 12, MUT), txt(34, 124, "letter ↓", 12, MUT)]
for k, ch in enumerate(WORD):
    tb.append(bold(GX0 + CW_ * k + CW_ / 2, 27, ch, 14, LW, code=True))
    tb.append(bold(GX0 - 12, GY0 + CH_ * k + 19, ch, 14, LW, code=True))
size_t = {1: b_short, 2: b_short + 0.6, 3: b_match - 0.3, 4: b_done, 5: b_done + 0.5}
count = {}
for size, i, j, ok in table_order(WORD):
    x, y = GX0 + CW_ * j, GY0 + CH_ * i
    tb.append(g("fade", b_fill, f'<rect x="{x + 1}" y="{y + 1}" width="{CW_ - 3}" height="{CH_ - 3}" rx="4" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'))
    k = count.get(size, 0)
    count[size] = k + 1
    fill, ink, mark = (LIME, G, "yes") if ok else (MID, MUT, "no")
    tb.append(g("pop", size_t[size] + 0.08 * k, f'<rect x="{x + 1}" y="{y + 1}" width="{CW_ - 3}" height="{CH_ - 3}" rx="4" fill="{fill}"/>' + bold(x + CW_ / 2, y + 18, mark, 12, ink)))
# eve: cell (1, 3), its inside v: cell (2, 2)
tb.append(g("fade", b_match, f'<rect x="{GX0 + CW_ * 3 - 1}" y="{GY0 + CH_ * 1 - 1}" width="{CW_ + 1}" height="{CH_ + 1}" rx="6" fill="none" stroke="{LW}" stroke-width="3"/>'))
tb.append(g("fade", b_inside, f'<rect x="{GX0 + CW_ * 2 - 1}" y="{GY0 + CH_ * 2 - 1}" width="{CW_ + 1}" height="{CH_ + 1}" rx="6" fill="none" stroke="{LW}" stroke-width="3" stroke-dasharray="6 3"/>'
            + arrow(GX0 + CW_ * 3 + 8, GY0 + CH_ * 2 - 4, GX0 + CW_ * 3 - 8, GY0 + CH_ * 2 + 8, LW, 2.5, 6)))
tb.append(g("fade", b_inside + 0.3, bold(36, 150, "eve", 13, LW) + txt(36, 167, "needs v", 13, LW)))
table_lines = [l.strip() for l in SRC.split("\n") if l.strip() in ("ends = s[i] == s[j]", "inner = j - i < 2 or pal[i + 1][j - 1]", "pal[i][j] = ends and inner")]
assert len(table_lines) == 3
CODE_SHOWN.extend(table_lines)
tb.append(panel(8, 180, 344, 82, MID, P, rx=10, cls="fade", d=b_match - 0.4))
for k, (l, t) in enumerate(zip(table_lines, [b_match, b_inside, b_inside + 0.6])):
    spans = "".join(f'<tspan fill="{c}">{esc(s_)}</tspan>' for s_, c in colour_line(l))
    tb.append(f'<text class="fade code" style="--d:{t:.2f}s" x="20" y="{204 + 23 * k}" font-size="13" fill="{LW}">{spans}</text>')
tb.append(caption("Then each check is one look.", b_look, y=286))
figs["Table"] = "\n".join(tb)

# ---------- The cost ----------
C = card("From seventy thousand")
m_70 = at(C, "over seventy thousand")
m_648 = at(C, "six hundred and forty eight")
m_60 = at(C, "same sixty answers")
m_same = at(C, "if all sixteen letters match")
m_skip = at(C, "none can be skipped")
TOP = BIG["looked"]
cs = [txt(180, 20, "racecarannakayak, 16 letters", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 48, "every way: piece checks", 13, MUT, anchor="start", cls="fade", d=0.5),
      f'<rect class="grow" style="--d:{m_70:.2f}s" x="16" y="56" width="328" height="24" rx="5" fill="{CORAL}"/>',
      bold(336, 73, f"{TOP:,}", 14, INK, anchor="end", cls="fade", d=m_70 + 0.8),
      txt(16, 106, "check first: piece checks", 13, MUT, anchor="start", cls="fade", d=0.8),
      f'<rect class="grow" style="--d:{m_648:.2f}s" x="16" y="114" width="{max(3, round(328 * BIG["tests"] / TOP))}" height="24" rx="1.5" fill="{LIME}"/>',
      bold(28, 131, str(BIG["tests"]), 14, LIME, anchor="start", cls="fade", d=m_648 + 0.4),
      g("pop", m_60, panel(92, 150, 176, 34, LIME, rx=10) + bold(180, 173, f"same {BIG['answers']} answers", 15, LIME)),
      g("up", m_same, panel(8, 198, 344, 68, None, P, rx=12) + bold(180, 224, "all 16 letters the same:", 14, LW)
        + bold(180, 250, "32,768 ways, all answers", 17, CORAL)),
      caption("No method can skip an answer.", m_skip, y=288, color=MUT, fs=14)]
assert len(partition("a" * 16)) == 32768
figs["Cost"] = "\n".join(cs)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body_ in figs.items():
    assert "{" not in body_ and "}" not in body_, name
    assert 'id="' not in body_, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body_):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body_):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body_.strip() + "\n")

# the code on the cards must match the tested file line for line
SRC_LINES = SRC.split("\n")
for l in CODE_SHOWN:
    assert l.strip() and any(x.strip() == l.strip() for x in SRC_LINES), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
