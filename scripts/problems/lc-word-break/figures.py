"""Generate the lc-word-break short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-word-break/figures.py src/components/shorts/figures/lc-word-break [yaml path]
Walk timings come from public/shorts/lc-word-break/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (count_calls_xs, greedy_path, memo_calls, plain_calls, table_trace,  # noqa: E402
                      word_break, word_break_greedy, word_break_memo, word_break_plain)

OUT = sys.argv[1]
SLUG = "lc-word-break"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

S, WORDS = "carpets", ["carpet", "car", "pet", "pets"]
N = len(S)
CAN, STEPS = table_trace(S, WORDS)
assert CAN == [True, False, False, True, False, False, False, True]
assert word_break(S, WORDS) and word_break_plain(S, WORDS) and word_break_memo(S, WORDS)
S2 = "carpetc"
CAN2, STEPS2 = table_trace(S2, WORDS)
assert CAN2 == [False] * 7 + [True] and not word_break(S2, WORDS)
assert not word_break_greedy(S, WORDS) and greedy_path(S, WORDS) == (["carpet"], 6)
COUNT, TREE = plain_calls(S, WORDS)
assert TREE == [(0, None, 0, True), (1, 0, 6, False), (2, 0, 3, True), (3, 2, 6, False), (4, 2, 7, True)]
XS = ["x", "xx"]
X_PLAIN, X_ASKED = count_calls_xs(5)
assert (X_PLAIN, X_ASKED) == (20, [1, 1, 2, 3, 5, 8, 0])
X_MEMO, _ = memo_calls("xxxxxz", XS)
assert X_MEMO == [1, 1, 2, 2, 2, 2, 0] and sum(X_MEMO) == 10
CALLS_30, CALLS_40 = count_calls_xs(30)[0], count_calls_xs(40)[0]
assert (CALLS_30, CALLS_40) == (3_524_577, 433_494_436)
MEMO_40 = sum(memo_calls("x" * 40 + "z", XS)[0])
assert MEMO_40 == 80
ROW_40 = 41 * 2
LIMITS = 300 * 1000


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n_, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n_
        DISPLAY[n_] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "") for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n_, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n_ not in DISPLAY or c["text"] != DISPLAY[n_]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n_] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS_T, NARRATED = load_words()
if NARRATED:
    missing = [n_ for n_ in DISPLAY if n_ not in WORDS_T]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n_ for t, n_ in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def _ws(c):
    return WORDS_T.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = _ws(c)
    p = [re.sub(r"[^a-z0-9]", "", w) for w in phrase.lower().split()]
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [re.sub(r"[^a-z0-9]", "", w) for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return _ws(c)[-1][1]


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


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "break"}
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


# ---------- the string row and the row of cut places ----------
LX0, LPITCH, LBOX = 28, 44, 40


def lx(i):
    return LX0 + i * LPITCH


def cutx(i):
    """x of cut place i (the gap before letter i), the centre of cell i."""
    return LX0 + i * LPITCH - 2


def letters(s, y, h=34, states=None, d=None, cls="fade", fs=18, pitch=None, x0=None):
    """The letters of s as boxes. states: letter index -> on / dim / hit / bad."""
    states = states or {}
    pitch = pitch or LPITCH
    x0 = LX0 if x0 is None else x0
    box = pitch - 4
    out = []
    for i, ch in enumerate(s):
        st = states.get(i, "on")
        fill, ink = {"on": (LW, G), "dim": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}[st]
        out.append(f'<rect x="{x0 + i * pitch}" y="{y}" width="{box}" height="{h}" rx="6" fill="{fill}"/>'
                   f'<text x="{x0 + i * pitch + box / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(ch)}</text>')
    body = "".join(out)
    return g(cls, d, body) if d is not None else body


def chip(x, y, word, state="on", h=26, fs=14, w=None, cls=None, d=None, anchor="start"):
    w = w or round(len(word) * fs * 0.6 + 18)
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT), "panel": (P, LW)}[state]
    x0 = x if anchor == "start" else x - w / 2
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    body = (f'<rect x="{x0:g}" y="{y}" width="{w}" height="{h}" rx="{h / 2:g}" fill="{fill}"{stroke}/>'
            f'<text x="{x0 + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(word)}</text>')
    return g(cls, d, body) if cls else body


def bracket(x1, x2, y, color=LIME, w=2.5, up=False):
    dy = -6 if up else 6
    return f'<path d="M{x1:g} {y + dy} L{x1:g} {y} L{x2:g} {y} L{x2:g} {y + dy}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


CW = 32  # width and height of a cell at a cut place


def ccell(i, y, v, state=None, cls="", d=None):
    """Cell i at cut place i. v is 'T', 'F' or '' (empty)."""
    st = state or {"T": "hit", "F": "off", "": "panel"}[v]
    return cell(cutx(i) - CW / 2, y, CW, CW, v, st, 15, cls, d)


def index_row(y, n=N + 1, d=None):
    body = "".join(txt(cutx(i), y, str(i), 13, MUT, extra=' font-weight="600"') for i in range(n))
    return g("fade", d, body) if d is not None else body


ARC_H = {(3, 6): 20, (3, 7): 40, (0, 6): 40, (0, 3): 20}


def word_arc(src, dst, word, y, color, badge=True, h=None):
    h = h or ARC_H[(src, dst)]
    x1, x2 = cutx(src) + 3, cutx(dst) - 3
    out = arc(x1, x2, y, h, color, 2.4)
    if badge:
        state = "hit" if color == LIME else "bad" if color == CORAL else "off"
        w = round(len(word) * 7.4 + 14)
        out += chip((x1 + x2) / 2, y - h - 9, word, state, h=18, fs=12, w=w, anchor="middle")
    return out


figs = {}

# ---------- Cover ----------
cv = []
cx = 50
for k, w in enumerate(WORDS):
    wd = round(len(w) * 9 + 18)
    cv.append(chip(cx, 16, w, "panel", h=26, fs=15, w=wd))
    cx += wd + 8
cv.append(txt(180, 64, "the words you may use", 13, MUT))
cv.append(letters(S, 84))
cv.append(f'<line x1="{cutx(3):g}" y1="76" x2="{cutx(3):g}" y2="128" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>')
cv.append(bracket(lx(0), lx(2) + LBOX, 138, LIME))
cv.append(bracket(lx(3), lx(6) + LBOX, 138, LIME))
cv.append(bold((lx(0) + lx(2) + LBOX) / 2, 168, "car", 16, LIME, code=True))
cv.append(bold((lx(3) + lx(6) + LBOX) / 2, 168, "pets", 16, LIME, code=True))
cv.append(g("pop", 0.4, f'<rect x="100" y="204" width="160" height="44" rx="12" fill="{LIME}"/>' + bold(180, 233, "true", 20, G, code=True)))
cv.append(caption("Can it be cut into words?", 0.3, y=282, fs=16))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: cut carpets ----------
C = card("Cut the string into")
t_list, t_str, t_cut = at(C, "a list of words"), at(C, "get a string"), at(C, "cut the string so")
t_carpets, t_car, t_pets, t_tf = at(C, "the string carpets"), at(C, "into car"), at(C, "and pets"), at(C, "only true or false")
q = [txt(180, 22, "the list of words", 13, MUT, cls="fade", d=t_list)]
cx = 50
for k, w in enumerate(WORDS):
    wd = round(len(w) * 9 + 18)
    q.append(chip(cx, 32, w, "panel", h=26, fs=15, w=wd, cls="pop", d=t_list + 0.15 * k))
    cx += wd + 8
q.append(letters(S, 100, d=t_str))
q.append(txt(16, 92, "the string", 13, MUT, anchor="start", cls="fade", d=t_str))
q.append(g("fade", t_carpets + 0.4, f'<line x1="{cutx(3):g}" y1="92" x2="{cutx(3):g}" y2="146" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>'))
q.append(g("fade", t_car, bracket(lx(0), lx(2) + LBOX, 156, LIME) + bold((lx(0) + lx(2) + LBOX) / 2, 186, "car", 16, LIME, code=True)))
q.append(g("fade", t_pets, bracket(lx(3), lx(6) + LBOX, 156, LIME) + bold((lx(3) + lx(6) + LBOX) / 2, 186, "pets", 16, LIME, code=True)))
q.append(g("pop", t_tf, f'<rect x="100" y="222" width="160" height="44" rx="12" fill="{LIME}"/>' + bold(180, 251, "true", 20, G, code=True)))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: reuse and leftovers ----------
C = card("Words can repeat")
t_rep, t_cc = at(C, "two cars in a row"), at(C, "car and car")
t_every, t_stray, t_nc = at(C, "every letter must"), at(C, "stray letter"), at(C, "no cut works")
r1y, r2y = 36, 150
ru = [txt(16, 24, "a word can be used again", 13, MUT, anchor="start", cls="fade", d=t_rep)]
ru.append(letters("carcar", r1y, d=t_rep))
ru.append(g("fade", t_cc, f'<line x1="{cutx(3):g}" y1="{r1y - 4}" x2="{cutx(3):g}" y2="{r1y + 50}" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>'))
ru.append(g("fade", t_cc, bracket(lx(0), lx(2) + LBOX, r1y + 46, LIME) + bold((lx(0) + lx(2) + LBOX) / 2, r1y + 72, "car", 15, LIME, code=True)
            + bracket(lx(3), lx(5) + LBOX, r1y + 46, LIME) + bold((lx(3) + lx(5) + LBOX) / 2, r1y + 72, "car", 15, LIME, code=True)))
ru.append(g("pop", t_cc + 0.3, bold(lx(5) + LBOX + 22, r1y + 24, "✓", 20, LIME)))
ru.append(txt(16, r2y - 12, "every letter must belong to a word", 13, MUT, anchor="start", cls="fade", d=t_every))
ru.append(letters("carpetc", r2y, states={6: "on"}, d=t_every))
ru.append(g("fade", t_every + 0.5, bracket(lx(0), lx(5) + LBOX, r2y + 46, LIME) + bold((lx(0) + lx(5) + LBOX) / 2, r2y + 72, "carpet", 15, LIME, code=True)))
ru.append(g("fade", t_stray, f'<rect x="{lx(6) - 3}" y="{r2y - 3}" width="{LBOX + 6}" height="{40}" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/>'
            + bracket(lx(6), lx(6) + LBOX, r2y + 46, CORAL) + bold(lx(6) + LBOX / 2, r2y + 72, "c ?", 15, CORAL, code=True)))
ru.append(g("pop", t_nc, g("shake", t_nc + 0.3, bold(lx(6) + LBOX + 14, r2y + 24, "✗", 20, CORAL))))
ru.append(caption("A stray letter breaks it: no cut works.", t_nc + 0.3, y=282, color=CORAL))
figs["ReuseAndLeftovers"] = "\n".join(ru)

# ---------- The rules ----------
C = card("Three hundred letters")
rule_t = [at(C, "up to three hundred"), at(C, "up to a thousand"), at(C, "every gap"), at(C, "far too many")]
rules = [("1 to 300 letters in the string", "299 gaps between letters"),
         ("up to 1,000 words in the list", "each word has 1 to 20 letters"),
         ("every gap is cut, or not", "cut choices multiply: 2 × 2 × 2 ..."),
         ("far too many cuts to try", "so look for something smarter")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    last = k == 3
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"' + (f' stroke="{CORAL}" stroke-width="2"' if last else "") + "/>"
                + bold(24, y + 25, a, 15, CORAL if last else LW, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME if not last else LW, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: the first word ----------
C = card("What could the first")
t_start, t_match = at(C, "with a first word"), at(C, "match the front")
t_cutoff, t_short, t_same = at(C, "cut one off"), at(C, "a shorter string"), at(C, "the same question")
fw = [txt(16, 22, "the string", 13, MUT, anchor="start", cls="fade", d=0.2), letters(S, 30, d=0.3)]
rows = [("carpet", 84, True), ("car", 126, True), ("pet", 168, False), ("pets", 210, False)]
for k, (w, y, fits) in enumerate(rows):
    wd = len(w) * LPITCH - 4
    state = "hit" if fits else "bad"
    ch = chip(lx(0), y, w, state, h=32, fs=16, w=wd)
    fw.append(g("up", t_start + 0.2 * k, chip(lx(0), y, w, "panel", h=32, fs=16, w=wd)))
    if fits:
        fw.append(g("fade", t_match + 0.25 * k, ch))
        left = S[len(w):]
        fw.append(g("fade", t_cutoff + 0.3 * k, letters(left, y - 2, h=36, states={i: "dim" for i in range(len(left))}, x0=lx(len(w)), pitch=LPITCH, fs=17)))
    else:
        fw.append(g("fade", t_match + 0.25 * k, ch))
        fw.append(g("pop", t_match + 0.5 + 0.25 * (k - 2), bold(lx(0) + wd + 18, y + 22, "✗", 18, CORAL)))
fw.append(caption("What is left is the same question.", t_same + 0.2, y=282))
figs["FirstWord"] = "\n".join(fw)

# ---------- The obvious way: plain recursion ----------
C = card("Try every first")
t_try, t_ask = at(C, "try each word"), at(C, "ask the same question")
t_carpet, t_nofit = at(C, "carpet leaves"), at(C, "no word fits")
t_car, t_pet, t_again = at(C, "car leaves pets"), at(C, "pet leaves"), at(C, "again and fails")
t_pets, t_true = at(C, "pets leaves nothing"), at(C, "answer is true")
LEFT = {0: "carpets", 6: "s", 3: "pets", 7: "nothing"}


def tnode(x, y, label, w, result=None, t_in=0.3, t_res=None, root=False):
    body = f'<rect x="{x - w / 2:g}" y="{y - 15}" width="{w}" height="30" rx="15" fill="{LW}"/>' + bold(x, y + 5, label, 15, G, code=True)
    out = g("pop", t_in, body)
    if result is not None:
        col, ink, mark = (LIME, G, "✓") if result else (CORAL, INK, "✗")
        out += g("fade", t_res, f'<rect x="{x - w / 2:g}" y="{y - 15}" width="{w}" height="30" rx="15" fill="{col}"/>' + bold(x, y + 5, label, 15, ink, code=True))
        out += g("pop", t_res, bold(x + w / 2 + 12, y + 6, mark, 17, LIME if result else CORAL))
    return out


def tedge(x1, y1, x2, y2, word, t, color=MUT):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    wd = round(len(word) * 7.4 + 14)
    return g("fade", t, f'<line x1="{x1}" y1="{y1 + 15}" x2="{x2}" y2="{y2 - 15}" stroke="{color}" stroke-width="2"/>'
             + chip(mx, my - 9, word, "panel", h=18, fs=12, w=wd, anchor="middle"))


pr = [txt(16, 22, "the leftover string at each call", 13, MUT, anchor="start", cls="fade", d=0.2),
      tnode(180, 52, "carpets", 100, True, 0.3, t_true)]
n1, n2, n3, n4 = (72, 118), (246, 118), (160, 188), (304, 188)
pr += [tedge(180, 52, n1[0], n1[1], "carpet", t_carpet), tnode(*n1, "s", 36, False, t_carpet + 0.3, t_nofit + 0.5),
       tedge(180, 52, n2[0], n2[1], "car", t_car), tnode(*n2, "pets", 70, True, t_car + 0.3, t_true),
       tedge(n2[0], n2[1], n3[0], n3[1], "pet", t_pet), tnode(*n3, "s", 36, False, t_pet + 0.3, t_again + 0.2),
       tedge(n2[0], n2[1], n4[0], n4[1], "pets", t_pets), tnode(*n4, "nothing", 84, True, t_pets + 0.3, t_pets + 0.9)]
pr.append(readout_box(0.4, y=214, h=44))
pr.append(swap_text(180, 242, ["", "try every word that fits", "carpet: s is left, no word fits", "car: pets is left, ask again",
                               "pet: s is left again, fails", "pets: nothing left, always fine", "the answer is true"],
                    [0.4, t_try, t_carpet, t_car, t_pet, t_pets, t_true], fs=14, final_fill=LIME))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: repeated leftovers ----------
C = card("The same leftover is")
t_str, t_wd, t_keep = at(C, "a string of five"), at(C, "two words"), at(C, "keeps trying")
t_eight, t_30, t_40 = at(C, "asked eight times"), at(C, "thirty xs"), at(C, "forty take")
XS_NODES = [(0, 180, 24, None), (1, 105, 70, 0), (2, 255, 70, 0), (2, 65, 116, 1), (3, 145, 116, 1), (3, 215, 116, 2), (4, 295, 116, 2)]
TRR = 13
rc = [letters("xxxxxz", 10, h=24, fs=14, pitch=27, x0=16, d=t_str, states={5: "bad"}),
      chip(214, 10, "x", "panel", h=24, fs=14, w=34, cls="pop", d=t_wd), chip(256, 10, "xx", "panel", h=24, fs=14, w=44, cls="pop", d=t_wd + 0.2)]
XS_NODES = [(0, 180, 62, None), (1, 105, 104, 0), (2, 255, 104, 0), (2, 65, 146, 1), (3, 145, 146, 1), (3, 215, 146, 2), (4, 295, 146, 2)]
appear = {0: t_str + 0.3, 1: t_wd, 2: t_wd + 0.3, 3: t_keep, 4: t_keep + 0.25, 5: t_keep + 0.5, 6: t_keep + 0.75}
for i, (a, x, y, par) in enumerate(XS_NODES):
    if i == 0:
        continue
    px, py = XS_NODES[par][1], XS_NODES[par][2]
    ang = math.atan2(y - py, x - px)
    rc.append(g("fade", appear[i], f'<line x1="{px + TRR * math.cos(ang):.1f}" y1="{py + TRR * math.sin(ang):.1f}" '
                                   f'x2="{x - TRR * math.cos(ang):.1f}" y2="{y - TRR * math.sin(ang):.1f}" stroke="{MUT}" stroke-width="1.6"/>'))
for i, (a, x, y, par) in enumerate(XS_NODES):
    rc.append(g("pop", appear[i], f'<circle cx="{x}" cy="{y}" r="{TRR}" fill="{LW}"/>' + bold(x, y + 5, str(a), 14, G, code=True)))
    if y == 146:
        rc.append(g("fade", appear[i] + 0.2, "".join(f'<line x1="{x}" y1="{y + 15}" x2="{x + dx}" y2="{y + 25}" stroke="{MUT}" stroke-width="1.4" stroke-dasharray="2 3"/>' for dx in (-7, 0, 7))))
        if a in (2, 3):
            rc.append(g("pop", t_keep + 0.9, f'<circle cx="{x}" cy="{y}" r="{TRR + 4}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
rc.append(txt(344, 190, "times each start is asked", 13, MUT, anchor="end", cls="fade", d=t_eight - 0.6))
BX, BS, BB = 40, 56, 254
for a in range(6):
    h = X_ASKED[a] * 5
    col = CORAL if a == 5 else MUT
    rc.append(f'<rect class="grow" style="--d:{t_eight - 0.5 + 0.08 * a:.2f}s" x="{BX + a * BS - 13}" y="{BB - h}" width="26" height="{h}" rx="3" fill="{col}"/>')
    rc.append(bold(BX + a * BS, BB - h - 5, str(X_ASKED[a]), 13, CORAL if a == 5 else LW, cls="fade", d=(t_eight if a == 5 else t_eight - 0.3) + 0.3, code=True))
    rc.append(txt(BX + a * BS, BB + 14, "z" if a == 5 else str(a), 13, MUT, extra=' font-weight="600"', cls="fade", d=t_eight - 0.6))
rc.append(swap_text(180, 290, ["", "5 x's: 20 calls", "30 x's: 3,524,577 calls", "40 x's: 433,494,436 calls"],
                    [0.3, t_eight + 0.5, t_30, t_40], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["RepeatCost"] = "\n".join(rc)

# ---------- The key idea: save it ----------
C = card("Each leftover has one")
t_place, t_never, t_once = at(C, "just a place"), at(C, "never changes"), at(C, "work it out once")
t_20, t_40 = at(C, "twenty calls"), at(C, "for forty xs")
t_dp, t_part = at(C, "this is dynamic"), at(C, "part twenty four")
sv = [txt(16, 24, "the z, asked eight times", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k in range(3):
    y = 36 + k * 40
    col = LW if k == 0 else LIME
    sv.append(g("up", 0.3 + 0.15 * k, f'<rect x="14" y="{y}" width="132" height="32" rx="9" fill="{P}" stroke="{col}" stroke-width="2"/>'
                + bold(80, y + 21, "ask the z", 14, col, code=True)))
sv.append(txt(80, 172, "... five more asks", 13, MUT, cls="fade", d=0.7))
sv.append(g("up", t_never - 0.6, f'<rect x="216" y="40" width="130" height="112" rx="10" fill="{LW}"/>' + bold(281, 64, "saved", 15, G)
            + f'<line x1="230" y1="74" x2="332" y2="74" stroke="{MUT}" stroke-width="1.5"/>'))
sv.append(bold(281, 108, "z → no cut", 15, G, cls="pop", d=t_once + 0.6, code=True))
sv.append(g("fade", t_once, arrow(150, 52, 212, 92, LW)))
sv.append(txt(168, 48, "solve", 13, LW, cls="fade", d=t_once))
for k in (1, 2):
    sv.append(g("fade", t_once + 1.0 + 0.3 * (k - 1), arrow(212, 108 + 8 * k, 150, 36 + k * 40 + 16, LIME)))
sv.append(txt(181, 152, "look up", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_once + 1.0))
sv.append(g("fade", t_20, f'<rect x="8" y="182" width="344" height="46" rx="12" fill="{P}"/>'
            + bold(24, 202, "20 calls  →  10 calls", 15, LW, anchor="start", code=True) + bold(24, 220, "x x x x x z", 13, MUT, anchor="start", code=True)))
sv.append(g("fade", t_40, bold(336, 211, f"40 x's: {MEMO_40} calls", 14, LIME, anchor="end", code=True)))
sv.append(g("up", t_dp, f'<rect x="8" y="238" width="344" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(24, 266, "dynamic programming, Part 24", 14, LIME, anchor="start", code=False)))
figs["SaveIt"] = "\n".join(sv)

# ---------- Bottom up: look ahead ----------
C = card("Fill the answers in order")
t_after, t_back, t_loop = at(C, "leftovers after it"), at(C, "from the end of the"), at(C, "a plain loop")
t_cells, t_end, t_fine = at(C, "one cell for every"), at(C, "very end is true"), at(C, "nothing left is fine")
t_fits, t_past = at(C, "a word fits there"), at(C, "just past that word")
LY, CY = 18, 120
la = [letters(S, LY, d=0.2)]
for i in range(N + 1):
    la.append(ccell(i, CY, "", cls="fade", d=t_cells + 0.1 * i))
la.append(index_row(CY + CW + 15, d=t_cells))
la.append(txt(16, CY + CW + 36, "cell i: can the rest from place i be built?", 12.5, MUT, anchor="start", cls="fade", d=t_cells))
la.append(g("fade", t_back, arrow(cutx(7) - 4, 199, cutx(0) + 4, 199, LIME, 3, 8)))
la.append(ccell(7, CY, "T", cls="pop", d=t_end + 0.3))
la.append(g("pop", t_end + 0.3, ring(cutx(7) - CW / 2, CY, CW, CW, LIME)))
la.append(g("fade", t_fits, word_arc(3, 7, "pets", CY - 2, LIME)))
la.append(g("fade", t_fits, ring(cutx(3) - CW / 2, CY, CW, CW, LW)))
la.append(ccell(3, CY, "T", cls="pop", d=t_past + 0.5))
la.append(readout_box(0.4, y=212, h=56))
la.append(swap_text(180, 236, ["", "fill from the end, backwards", "cell 7: nothing left, so true", "cell 3 = true if a word fits there"],
                    [0.4, t_back, t_end, t_fits], fs=14))
la.append(swap_text(180, 258, ["", "and the cell past the word is true"], [0.4, t_past - 0.2], fs=14, fill=LIME))
la.append(caption("A loop, no calls.", t_loop + 0.5, y=288, fs=14))
figs["LookAhead"] = "\n".join(la)


def hl(i, w, color=LIME):
    """A ring around the letters of word w placed at cell i."""
    return f'<rect x="{lx(i) - 3}" y="{LY - 3}" width="{len(w) * LPITCH - 4 + 6}" height="40" rx="8" fill="none" stroke="{color}" stroke-width="3"/>'


# ---------- The walk: carpets ----------
C = card("Fill the row from the right")
w7 = at(C, "cell seven starts")
w6, w5, w4 = at(C, "cells six five and four", 1), at(C, "cells six five and four", 2), at(C, "cells six five and four", 4)
w_no = at(C, "have no word")
w3, w_pet, w_pets = at(C, "at cell three"), at(C, "pet leads"), at(C, "pets leads")
w3t = at(C, "so cell three is true", 3)
w2, w1 = at(C, "cells two and one", 1), at(C, "cells two and one", 3)
w0, w_carpet, w_car, w_ans = at(C, "at cell zero"), at(C, "carpet leads"), at(C, "car leads"), at(C, "so the answer")
for a_, b_ in [(w7, w6), (w6, w5), (w5, w4), (w4, w3), (w3, w_pet), (w_pet, w_pets), (w_pets, w3t), (w3t, w2), (w2, w1), (w1, w0), (w0, w_carpet), (w_carpet, w_car), (w_car, w_ans)]:
    assert b_ > a_, (a_, b_)
rw = [letters(S, LY, d=0.2)]
rw += [ccell(i, CY, "", cls="fade", d=0.3) for i in range(N + 1)]
rw.append(index_row(CY + CW + 15, d=0.3))
rw.append(txt(16, CY + CW + 36, "cell i: can the rest from place i be built?  T true, F false", 12.5, MUT, anchor="start", cls="fade", d=0.4))
rw.append(ccell(7, CY, "T", cls="pop", d=w7 + 0.3))
for i, t in ((6, w6), (5, w5), (4, w4)):
    rw.append(flash(ring(cutx(i) - CW / 2, CY, CW, CW, LW), t, t + 0.9))
    rw.append(ccell(i, CY, "F", cls="pop", d=t + 0.25))
# cell three: pet reads six, pets reads seven
rw.append(flash(ring(cutx(3) - CW / 2, CY, CW, CW, LW), w3, w3t + 0.2))
rw.append(flash(word_arc(3, 6, "pet", CY - 2, CORAL) + hl(3, "pet", CORAL), w_pet, w3t + 0.2))
rw.append(flash(word_arc(3, 7, "pets", CY - 2, LIME) + hl(3, "pets", LIME), w_pets, w3t + 0.2))
rw.append(ccell(3, CY, "T", cls="pop", d=w3t + 0.3))
rw.append(ccell(2, CY, "F", cls="pop", d=w2 + 0.2))
rw.append(ccell(1, CY, "F", cls="pop", d=w1 + 0.2))
# cell zero: carpet reads six, car reads three
rw.append(flash(ring(cutx(0) - CW / 2, CY, CW, CW, LW), w0, w_ans + 0.2))
rw.append(flash(word_arc(0, 6, "carpet", CY - 2, CORAL) + hl(0, "carpet", CORAL), w_carpet, w_ans))
rw.append(flash(word_arc(0, 3, "car", CY - 2, LIME) + hl(0, "car", LIME), w_car, w_ans))
rw.append(ccell(0, CY, "T", "hit", cls="pop", d=w_ans + 0.3))
rw.append(readout_box(0.4, y=198, h=62))
l1 = ["", "cell 7: nothing left, true", "cells 6, 5, 4: no word fits", "cell 3: pet reads cell 6, false", "cell 3: pets reads cell 7, true",
      "cell 3 is true", "cells 2, 1: no word fits", "cell 0: carpet reads cell 6, false", "cell 0: car reads cell 3, true", "cell 0 is true, so the answer is true"]
t1 = [0.4, w7, w6, w_pet, w_pets, w3t, w2, w_carpet, w_car, w_ans]
rw.append(swap_text(180, 234, l1, t1, fs=14, final_fill=LIME))
rw.append(caption("The string can be cut: car and pets.", w_ans + 1.0, y=288, fs=14))
WALK_END = w_ans
figs["RowWalk"] = "\n".join(rw)

# ---------- Edge case: a stray letter ----------
C = card("A stray letter leaves")
e_put = at(C, "stray letter")
e6, e_nofit = at(C, "cell six is that"), at(C, "no word fits it")
e3, e_only = at(C, "cell three can"), at(C, "so it is false too")
e_c, e_cp, e_car, e_both, e_ans = at(C, "at cell zero"), at(C, "carpet leads"), at(C, "car leads"), at(C, "both are false"), at(C, "answer is false")
for a_, b_ in [(e6, e3), (e3, e_c), (e_c, e_cp), (e_cp, e_car), (e_car, e_both), (e_both, e_ans)]:
    assert b_ > a_, (a_, b_)
sl = [letters(S2, LY, states={6: "bad"}, d=0.2)]
sl += [ccell(i, CY, "", cls="fade", d=0.3) for i in range(N + 1)]
sl.append(index_row(CY + CW + 15, d=0.3))
sl.append(g("pop", e_put, ring(lx(6), LY, LBOX, 34, CORAL)))
sl.append(ccell(7, CY, "T", cls="pop", d=0.5))
for k, i in enumerate((5, 4, 2, 1)):
    sl.append(ccell(i, CY, "F", cls="fade", d=0.7 + 0.1 * k))
sl.append(flash(ring(cutx(6) - CW / 2, CY, CW, CW, LW), e6, e3))
sl.append(ccell(6, CY, "F", cls="pop", d=e_nofit + 0.3))
assert STEPS2[0][1] == [] and STEPS2[1][1] == [] and STEPS2[2][1] == []  # nothing fits at 6, 5, 4
for i in (6, 5, 4, 2, 1):
    rd = [r for st in STEPS2 if st[0] == i for r in st[1]]
    assert not rd, i
by2 = {st[0]: st for st in STEPS2}
assert by2[3][1] == [("pet", 6, False)] and by2[0][1] == [("carpet", 6, False), ("car", 3, False)]
sl.append(flash(ring(cutx(3) - CW / 2, CY, CW, CW, LW) + word_arc(3, 6, "pet", CY - 2, CORAL) + hl(3, "pet", CORAL), e3, e_c))
sl.append(ccell(3, CY, "F", cls="pop", d=e_only + 0.3))
sl.append(flash(ring(cutx(0) - CW / 2, CY, CW, CW, LW), e_c, e_both + 0.2))
sl.append(flash(word_arc(0, 6, "carpet", CY - 2, CORAL) + hl(0, "carpet", CORAL), e_cp, e_ans))
sl.append(flash(word_arc(0, 3, "car", CY - 2, CORAL) + hl(0, "car", CORAL), e_car, e_ans))
sl.append(g("pop", e_both, g("shake", e_both + 0.3, ccell(0, CY, "F", "bad"))))
sl.append(readout_box(0.4, y=198, h=62))
sl.append(swap_text(180, 226, ["", "cell 6: the letter c, no word fits", "cell 3: pet reads cell 6, false", "cell 0: carpet reads 6, car reads 3"],
                    [0.4, e6, e3, e_cp], fs=14))
sl.append(swap_text(180, 250, ["", "both false"], [0.4, e_both], fs=14, fill=CORAL))
sl.append(g("pop", e_ans, f'<rect x="110" y="266" width="140" height="26" rx="9" fill="{CORAL}"/>' + bold(180, 284, "answer: false", 14, INK, code=True)))
figs["StrayLetter"] = "\n".join(sl)

# ---------- The code ----------
code_lines = source_lines("word_break")
figs["Code"] = code_window(code_lines, y0=8, hl=(2, 6)) + "\n" + caption('word_break("carpets", words) is True', 2.2, y=284, color=MUT, fs=14)

# ---------- The cost ----------
C = card("From millions of calls")
cs_plain, cs_row, cs_lim = at(C, "plain recursion makes"), at(C, "the row needs"), at(C, "at the limits")


def bar_w(v):
    return max(3, round(328 * v / CALLS_40))


cs = [txt(180, 26, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion, forty x's then z", 13, MUT, anchor="start", cls="fade", d=cs_plain),
      f'<rect class="grow" style="--d:{cs_plain + 0.1:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{CALLS_40:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the row, same string, 2 words", 13, MUT, anchor="start", cls="fade", d=cs_row),
      f'<rect class="grow" style="--d:{cs_row + 0.1:.2f}s" x="16" y="154" width="{bar_w(ROW_40)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{ROW_40} checks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_row + 0.3),
      txt(16, 210, "the row at the limits: 300 × 1,000", 13, MUT, anchor="start", cls="fade", d=cs_lim),
      f'<rect class="grow" style="--d:{cs_lim + 0.1:.2f}s" x="16" y="218" width="{bar_w(LIMITS)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 236, f"{LIMITS:,} checks, 20 letters each", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_lim + 0.3),
      caption("Tiny bars are drawn at least 3 px wide.", cs_lim + 1.5, y=278, color=MUT, fs=13)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: matching is not enough ----------
C = card("Matching a word")
m_first, m_carpet, m_leaves = at(C, "first word that fits"), at(C, "carpet fits first"), at(C, "leaves the letter")
m_gives, m_works, m_check, m_next = at(C, "gives up"), at(C, "car and pets"), at(C, "check the cell"), at(C, "try the next")
my1, my2 = 52, 168
mt = [bold(16, 26, "the shortcut: take the first word that fits", 13.5, CORAL, anchor="start", cls="fade", d=m_first, code=False),
      letters(S, my1, d=0.3)]
mt.append(g("pop", m_carpet, chip(lx(0), my1 + 46, "carpet", "on", h=30, fs=15, w=6 * LPITCH - 4)))
mt.append(g("pop", m_leaves, ring(lx(6), my1, LBOX, 34, CORAL)))
mt.append(g("pop", m_gives, g("shake", m_gives + 0.3, bold(346, my1 + 70, "stuck ✗", 14, CORAL, anchor="end", code=True))))
mt.append(f'<line class="fade" style="--d:{m_works - 0.2:.2f}s" x1="14" y1="136" x2="346" y2="136" stroke="{MID}" stroke-width="2"/>')
mt.append(bold(16, 158, "check the cell past the word", 13.5, LIME, anchor="start", cls="fade", d=m_works, code=False))
mt.append(letters(S, my2 + 10, d=m_works))
mt.append(g("fade", m_works + 0.2, chip(lx(0), my2 + 56, "car", "hit", h=30, fs=15, w=3 * LPITCH - 4)))
mt.append(g("fade", m_works + 0.5, chip(lx(3), my2 + 56, "pets", "hit", h=30, fs=15, w=4 * LPITCH - 4)))
mt.append(g("pop", m_check, bold(346, my2 + 100, "true ✓", 16, LIME, anchor="end", code=True)))
mt.append(caption("A match that leaves a dead end must move on.", m_next, y=288, fs=14))
figs["MatchingTrap"] = "\n".join(mt)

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
print(len(figs), "figures;", "narration timings" if NARRATED else "estimated timings", "; walk ends", round(WALK_END, 2))
