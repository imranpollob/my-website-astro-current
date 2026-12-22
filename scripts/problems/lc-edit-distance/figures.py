"""Generate the lc-edit-distance short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-edit-distance/figures.py src/components/shorts/figures/lc-edit-distance
Walk timings come from public/shorts/lc-edit-distance/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (apply_path, edit_path, memo_calls, min_distance, min_distance_memo,  # noqa: E402
                      min_distance_plain, min_distance_rows, min_distance_search, mismatch_calls,
                      one_edit_away, plain_calls, table)

OUT = sys.argv[1]
SLUG = "lc-edit-distance"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A, B = "store", "tones"
DP = table(A, B)
assert DP == [[0, 1, 2, 3, 4, 5], [1, 1, 2, 3, 4, 4], [2, 1, 2, 3, 4, 5], [3, 2, 1, 2, 3, 4], [4, 3, 2, 2, 3, 4], [5, 4, 3, 3, 2, 3]]
assert all(f(A, B) == 3 for f in (min_distance_search, min_distance_plain, min_distance_memo, min_distance, min_distance_rows))
PATH = edit_path(A, B)
assert [p[2] for p in PATH] == ["delete", "keep", "keep", "replace", "keep", "insert"]
STEPS = apply_path(A, B, PATH)
assert STEPS == ["tore", "tone", "tones"]
CALLS = sum(map(sum, plain_calls(A, B)))
assert CALLS == 1003 and memo_calls(A, B) == 59
DIGITS = len(str(mismatch_calls(500, 500)))
assert DIGITS == 382

# the search rounds, as min_distance_search makes them
_seen, _front, ROUNDS = {A}, [A], []
for _ in range(3):
    _new = []
    for w in _front:
        for x in one_edit_away(w, sorted(set(B))):
            if x not in _seen:
                _seen.add(x)
                _new.append(x)
    ROUNDS.append(_new)
    _front = _new
assert [len(r) for r in ROUNDS] == [52, 1144, 14968]
assert {"tore", "stone", "stores"} <= set(ROUNDS[0]) and {"tone", "stones"} <= set(ROUNDS[1]) and B in ROUNDS[2]

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = "/tmp/claude-1000/problems-lc-edit-distance/draft.yaml"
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


# ---------- helpers (from the two-pointers and longest common subsequence templates) ----------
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


def slide_from(d, dx, dy, body):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{body}</g>'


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
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def line(x1, y1, x2, y2, color=LIME, w=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def panel(x, y, w, h, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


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
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return out


KW = {"def", "for", "in", "return", "if", "not", "else:", "and"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    code, _, comment = l.strip().partition("#")
    parts = []
    for tok in re.split(r"(\s+)", " ".join(code.split())):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    if comment:
        parts.append((" #" + comment, MUT))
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


# ---------- words as letter cells ----------
CW, CG, CH = 36, 4, 34


def cx(col, x0):
    return x0 + col * (CW + CG)


def mid(col, x0):
    return cx(col, x0) + CW / 2


def letter(col, y, ch, state="on", x0=82, cls="", d=None):
    return cell(cx(col, x0), y, CW, CH, ch, state, 17, cls, d)


def letters(w, y, states=None, x0=82, cls="", d=None, first=0):
    states = states or {}
    return "".join(letter(first + k, y, ch, states.get(k, "on"), x0, cls, None if d is None else d + 0.05 * k)
                   for k, ch in enumerate(w))


figs = {}

# ---------- Cover ----------
cv = [txt(180, 26, "change one word into the other", 13, MUT),
      letters(A, 42, {}, x0=82, cls="fade", d=0.1),
      g("fade", 0.6, arrow(180, 86, 180, 118, LIME, 4, 11)),
      letters(B, 128, {}, x0=82, cls="fade", d=0.7)]
cv.append(g("pop", 1.3, f'<rect x="70" y="188" width="220" height="62" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 228, "3 edits", 28, LIME)))
cv.append(caption("add, remove or change a letter", 1.6, y=280, color=MUT, fs=14))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: three edits ----------
C = card("Turn store into tones")
t_ins, t_cost = at(C, "you may insert"), at(C, "each edit costs")
t_del, t_tore = at(C, "delete the s"), at(C, "you have tore")
t_chg, t_tone = at(C, "change the r"), at(C, "you have tone")
t_add, t_tones = at(C, "add an s"), at(C, "there is tones")
X = 84                        # six columns of letter cells, room for labels on the left
YS = [14, 76, 138, 200]
te = [letters("store", YS[0], {}, x0=X, cls="fade", d=0.2),
      bold(16, YS[0] + 22, "start", 13, MUT, anchor="start", cls="fade", d=0.2),
      g("pop", t_del, ring(cx(0, X), YS[0], CW, CH, CORAL, 3))]
rows = [("delete s", "tore", 1, {}, t_del, t_tore),
        ("r → n", "tone", 1, {2: "hit"}, t_chg, t_tone),
        ("insert s", "tones", 1, {4: "hit"}, t_add, t_tones)]
for k, (lab, w, first, st, t_lab, t_row) in enumerate(rows):
    y = YS[k + 1]
    te.append(bold(16, y + 22, lab, 14, CORAL if k == 0 else LIME, anchor="start", cls="fade", d=t_lab))
    te.append(slide_from(t_row - 0.2, 0, -62, g("fade", t_row - 0.2, letters(w, y, st, x0=X, first=first))))
    te.append(g("pop", t_row + 0.3, bold(350, y + 22, "+1", 15, LIME, anchor="end", code=True)))
te.append(caption("Three edits, each costing one.", t_tones + 0.8, y=272, fs=16))
figs["ThreeEdits"] = "\n".join(te)

# ---------- The problem: letter for letter is not cheapest ----------
C = card("Swapping letter for letter")
s_line, s_none, s_five = at(C, "line the words up"), at(C, "not one letter"), at(C, "five replacements")
s_del, s_left, s_free, s_beat = at(C, "but delete the first"), at(C, "slide left"), at(C, "now t o and e"), at(C, "three edits beat")
so = [panel(8, 6, 344, 122), letters(A, 16, {}, x0=82, cls="fade", d=s_line - 0.2),
      letters(B, 62, {}, x0=82, cls="fade", d=s_line)]
assert all(x != y for x, y in zip(A, B))
for k in range(5):
    so.append(g("pop", s_none + 0.12 * k, bold(mid(k, 82), 112, "✗", 14, CORAL)))
so.append(g("pop", s_five, bold(344, 40, "5", 24, CORAL, anchor="end", code=True)))
# bottom: delete s, the rest slides one column left under "tones"
so.append(panel(8, 138, 344, 114))
so.append(g("out", s_del + 0.3, g("fade", s_line, letter(0, 148, "s", "on", 82))))
so.append(flash(letter(0, 148, "s", "bad", 82), s_del, s_del + 0.3 + 0.6))
slid = "".join(letter(k, 148, ch, "on", 82) for k, ch in enumerate("tore"))
so.append(slide_from(s_left - 0.1, CW + CG, 0, g("fade", s_line, slid)))
so.append(letters(B, 204, {}, x0=82, cls="fade", d=s_line))
for k, (a_, b_) in enumerate(zip("tore", B)):
    if a_ == b_:
        so.append(g("fade", s_free + 0.15 * k, line(mid(k, 82), 184, mid(k, 82), 202, LIME, 4)))
so.append(g("fade", s_free + 0.6, bold(mid(2, 82), 200, "≠", 18, CORAL)))
so.append(g("pop", s_beat, bold(344, 190, "3", 24, LIME, anchor="end", code=True)))
so.append(caption("Keep the letters that already line up.", s_beat + 0.4, y=280, fs=15))
figs["SlideOver"] = "\n".join(so)

# ---------- The rules ----------
C = card("Up to five hundred")
rule_t = [at(C, "both words use"), at(C, "then the answer is"), at(C, "you want only"), at(C, "with five hundred letters")]
rules = [("0 to 500 letters in each word", "only lowercase a to z"),
         ("one word is empty?", "answer: the other word's length"),
         ("only the count is asked", "not the list of edits"),
         ("500 letters each", "the count can reach 500")]
rl = []
for k, ((a_, b_), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, panel(8, y, 344, 60)
                + bold(24, y + 25, a_, 15, LW, anchor="start")
                + bold(24, y + 47, "→ " + b_, 14, LIME, anchor="start")))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: same last letter ----------
C = card("What if both words end")
m_take, m_end, m_touch = at(C, "take store and tone"), at(C, "both end in e"), at(C, "do you need")
m_aside, m_left, m_small = at(C, "set it aside"), at(C, "what is left"), at(C, "only smaller")
se = [txt(16, 20, "store", 13, MUT, anchor="start", cls="fade", d=m_take), txt(16, 118, "tone", 13, MUT, anchor="start", cls="fade", d=m_take + 0.2),
      letters("stor", 30, {}, x0=82, cls="fade", d=m_take), letters("ton", 128, {}, x0=82, first=1, cls="fade", d=m_take + 0.2)]
ee = letter(4, 30, "e", "on", 82) + letter(4, 128, "e", "on", 82)
lime_e = letter(4, 30, "e", "hit", 82) + letter(4, 128, "e", "hit", 82) + line(mid(4, 82), 66, mid(4, 82), 126, LIME, 3)
dim_e = letter(4, 30, "e", "off", 82) + letter(4, 128, "e", "off", 82)
se.append(g("out", m_end, g("fade", m_take, ee)))
se.append(g("out", m_aside, g("fade", m_end, lime_e)))
se.append(g("fade", m_aside, dim_e))
se.append(g("pop", m_touch, bold(mid(4, 82) + 34, 103, "?", 24, LIME, code=True)))
se.append(g("fade", m_left, f'<rect x="{cx(0, 82) - 6}" y="22" width="{4 * (CW + CG) + 6}" height="148" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 5"/>'))
se.append(readout_box(0.3, y=188, h=60))
se.append(swap_text(180, 214, ["", "both end in e", "set the e aside", "left over: stor → ton"], [0.3, m_end, m_aside, m_left], fs=15))
se.append(swap_text(180, 238, ["", "the same question, smaller"], [0.3, m_small], fs=14, fill=LIME))
se.append(caption("Does the last e cost anything?", m_small + 0.5, y=280))
figs["SameEnd"] = "\n".join(se)

# ---------- Think first: the last letters differ ----------
C = card("What if the last letters differ")
f_take, f_end, f_fix = at(C, "now take store"), at(C, "they end in e"), at(C, "must be fixed")
f_add, f_drop, f_turn = at(C, "add an s"), at(C, "drop the e"), at(C, "turn the e")
f_one, f_small = at(C, "each move costs"), at(C, "each leaves")
fx = [letters(A, 14, {}, x0=82, cls="fade", d=f_take), letters(B, 56, {}, x0=82, cls="fade", d=f_take + 0.2),
      g("pop", f_end, ring(cx(4, 82), 14, CW, CH, CORAL) + ring(cx(4, 82), 56, CW, CH, CORAL)),
      g("shake", f_fix, g("fade", f_fix, bold(mid(4, 82) + 38, 58, "≠", 22, CORAL)))]
moves = [("add an s", "then: store → tone", f_add), ("drop the e", "then: stor → tones", f_drop), ("e → s", "then: stor → tone", f_turn)]
for k, (lab, rest, t) in enumerate(moves):
    y = 104 + k * 52
    fx.append(g("up", t, panel(8, y, 344, 44)
                + bold(22, y + 28, lab, 15, LIME, anchor="start")
                + bold(152, y + 28, rest, 13, LW, anchor="start", code=True)))
    fx.append(g("pop", f_one + 0.2 * k, bold(344, y + 28, "+1", 14, LIME, anchor="end", code=True)))
fx.append(caption("Which smaller question is cheapest?", f_small + 0.3, y=282, fs=14))
assert (min_distance("store", "tone"), min_distance("stor", "tones"), min_distance("stor", "tone")) == (2, 4, 3)
figs["FixEnding"] = "\n".join(fx)

# ---------- The obvious way: rounds ----------
C = card("Try every edit")
r_only, r_52, r_not = at(C, "only the letters"), at(C, "fifty two"), at(C, "tones is not there")
r_two, r_still = at(C, "two edits add"), at(C, "still with no")
r_three, r_finds, r_mult = at(C, "the third round"), at(C, "and finds it"), at(C, "each extra edit")
ro = [bold(16, 22, "every word this many edits from store", 14, LW, anchor="start", cls="fade", d=r_only)]
ROUND_T = [r_52, r_two, r_three]
samples = [(["tore", "stone", "stores"], "no tones ✗", r_not), (["tone", "stones"], "no tones ✗", r_still), ([B], "found ✓", r_finds)]
for k, t in enumerate(ROUND_T):
    y = 38 + k * 76
    n = len(ROUNDS[k])
    w = max(3, round(324 * n / len(ROUNDS[2])))
    ro.append(txt(16, y + 12, f"{k + 1} edit{'s' if k else ''}: {n:,} new words", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t))
    ro.append(f'<rect class="grow" style="--d:{t + 0.15:.2f}s" x="16" y="{y + 19}" width="{w}" height="14" rx="3" fill="{LIME if k == 2 else CORAL}"/>')
    chips, x = [], 16
    words, verdict, tv = samples[k]
    for i, s_ in enumerate(words):
        wd = 12 + 8.4 * len(s_)
        chips.append(g("pop", t + 0.3 + 0.2 * i, cell(x, y + 40, round(wd), 22, s_, "hit" if s_ == B else "panel", 13)))
        x += round(wd) + 8
    ro.extend(chips)
    ro.append(bold(344, y + 56, verdict, 13, LIME if k == 2 else CORAL, anchor="end", cls="fade", d=tv))
ro.append(caption("The pile grows with every edit.", r_mult, y=284, color=CORAL, fs=15))
figs["Rounds"] = "\n".join(ro)

# ---------- The obvious way: recursion on the last letters ----------
C = card("Work from the last letters")
p_match, p_free = at(C, "if the last letters match"), at(C, "pay nothing")
p_not, p_ins, p_del, p_rep = at(C, "if not try"), at(C, "an insert"), at(C, "a delete"), at(C, "a replace")
p_one, p_keep, p_empty = at(C, "each one costs"), at(C, "keep the cheapest"), at(C, "when one word is empty")
pr = [g("up", p_match, panel(8, 6, 344, 66)
        + bold(22, 30, "last letters match", 15, LIME, anchor="start")
        + bold(22, 56, "store, tone → stor, ton", 14, LW, anchor="start", code=True)),
      g("pop", p_free, bold(340, 30, "free", 15, LIME, anchor="end")),
      g("up", p_not, panel(8, 80, 344, 136)
        + bold(22, 104, "differ: store, tones", 15, CORAL, anchor="start"))]
opts = [("insert", "store, tone", p_ins), ("delete", "stor, tones", p_del), ("replace", "stor, tone", p_rep)]
for k, (lab, q, t) in enumerate(opts):
    y = 132 + k * 30
    pr.append(g("fade", t, bold(30, y, lab, 14, LW, anchor="start") + bold(130, y, q, 14, LIME, anchor="start", code=True)))
    pr.append(g("pop", p_one + 0.15 * k, bold(340, y, "+1", 14, LW, anchor="end", code=True)))
pr.append(g("fade", p_keep, bold(340, 104, "keep the smallest", 13, LIME, anchor="end")))
pr.append(g("up", p_empty, panel(8, 224, 344, 62)
            + bold(22, 249, "one word is empty", 15, LW, anchor="start")
            + bold(22, 273, "“”, ton → 3 inserts", 14, LIME, anchor="start", code=True)))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same questions again ----------
C = card("The same questions")
c_split, c_stor, c_again = at(C, "split into three"), at(C, "cuts a letter from both"), at(C, "then again")
c_all, c_diff, c_five, c_digits = at(C, "in all"), at(C, "no more than"), at(C, "at five hundred letters"), at(C, "over three hundred")


def pill(x, y, label, t, ringed=None):
    out = g("pop", t, f'<rect x="{x - 48}" y="{y - 15}" width="96" height="30" rx="10" fill="{LW}"/>' + bold(x, y + 5, label, 13, G, code=True))
    if ringed is not None:
        out += g("pop", ringed, f'<rect x="{x - 51}" y="{y - 18}" width="102" height="36" rx="13" fill="none" stroke="{CORAL}" stroke-width="3"/>')
    return out


ct = [txt(180, 14, "letters in play: from store, from tones", 12, MUT, cls="fade", d=0.3)]
kids = [(60, "store,tone"), (180, "stor,tones"), (300, "stor,tone")]
for k, (x, lab) in enumerate(kids):
    ct.append(g("fade", c_split + 0.2 * k, line(180, 51, x, 89, MUT, 1.8)))
for x in (72, 180, 288):
    ct.append(g("fade", c_again - 0.4, line(180, 119, x, 157, MUT, 1.8)))
ct.append(pill(180, 36, "store,tones", 0.4))
for k, (x, lab) in enumerate(kids):
    ct.append(pill(x, 104, lab, c_split + 0.2 * k + 0.1, c_stor if lab == "stor,tone" else None))
for k, (x, lab) in enumerate([(72, "stor,tone"), (180, "sto,tones"), (288, "sto,tone")]):
    ct.append(pill(x, 172, lab, c_again - 0.3 + 0.2 * k, c_again if lab == "stor,tone" else None))
ct.append(readout_box(0.3, y=198, h=90))
ct.append(swap_text(180, 222, ["", f"asked again and again", f"{CALLS:,} calls in all"], [0.3, c_again, c_all], fs=15))
ct.append(swap_text(180, 247, ["", "at most 36 different questions"], [0.3, c_diff], fs=15, fill=LIME))
ct.append(swap_text(180, 274, ["", "500 letters, no matches:", f"calls have {DIGITS} digits"], [0.3, c_five, c_digits], fs=15, fill=CORAL))
figs["CallTree"] = "\n".join(ct)

# ---------- The grid (shared geometry) ----------
GW, GH, GG = 38, 28, 3
GX0, GY0 = 78, 50


def gx(j):
    return GX0 + j * (GW + GG)


def gy(i):
    return GY0 + i * (GH + GG)


def gcell(i, j, v="", state="panel", cls="", d=None, fs=15):
    return cell(gx(j), gy(i), GW, GH, v, state, fs, cls, d)


def headers(d=0.2):
    out = [txt(gx(j) + GW / 2, GY0 - 9, "“”" if j == 0 else B[j - 1], 15, LW, extra=' font-weight="600" class="code"', cls="fade", d=d) for j in range(6)]
    out += [txt(GX0 - 16, gy(i) + GH / 2 + 5, "“”" if i == 0 else A[i - 1], 15, LW, extra=' font-weight="600" class="code"', cls="fade", d=d) for i in range(6)]
    out.append(bold(gx(2) + GW + GG / 2, 16, "to: tones", 13, MUT, cls="fade", d=d))
    out.append(bold(22, gy(2) + GH + 6, "store", 13, MUT, cls="fade", d=d))
    return out


def blank_grid(d=0.25):
    return [gcell(i, j, "", "panel", "fade", d) for i in range(6) for j in range(6)]


# ---------- The key idea ----------
C = card("Solve each pair once")
k_q, k_zero, k_36, k_cell, k_dp = at(C, "a question is just"), at(C, "counting zero"), at(C, "thirty six pairs"), at(C, "give each pair"), at(C, "this is dynamic programming")
sv = headers(0.2) + blank_grid(k_q)
sv.append(g("pop", k_36, f'<rect x="{gx(0)}" y="{gy(0)}" width="{6 * (GW + GG) - GG}" height="{6 * (GH + GG) - GG}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
sv.append(g("pop", k_cell, ring(gx(3), gy(4), GW, GH, LIME) + cell(gx(3), gy(4), GW, GH, "?", "hit", 15)))
sv.append(swap_text(180, 256, ["", "a question = two counts", "6 × 6 = 36 pairs, counting zero", "this cell: stor → ton, solved once"],
                    [0.3, k_q, k_zero, k_cell], fs=14))
sv.append(g("fade", k_dp, f'<rect x="40" y="266" width="280" height="28" rx="9" fill="{G}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 285, "dynamic programming, Part 24", 14, LIME)))
figs["SaveIt"] = "\n".join(sv)

# ---------- A faster try: the memo ----------
C = card("Saving helps")
d_keep, d_drop, d_59 = at(C, "keep the same recursion"), at(C, "drop from over"), at(C, "fifty nine")
d_chain, d_limit, d_crash, d_loop = at(C, "the calls chain"), at(C, "python's default limit"), at(C, "and it crashes"), at(C, "a loop over the")
BAR1, BAR2 = 160, round(160 * 59 / CALLS)
md = [txt(16, 18, "calls for store → tones", 13, MUT, anchor="start", cls="fade", d=d_keep),
      f'<rect class="grow" style="--d:{d_drop:.2f}s" x="16" y="28" width="{BAR1}" height="20" rx="4" fill="{CORAL}"/>',
      bold(16 + BAR1 + 8, 43, f"{CALLS:,} plain", 14, CORAL, anchor="start", cls="fade", d=d_drop + 0.5),
      f'<rect class="grow" style="--d:{d_59:.2f}s" x="16" y="56" width="{BAR2}" height="20" rx="4" fill="{LIME}"/>',
      bold(16 + BAR2 + 8, 71, "59 saved", 14, LIME, anchor="start", cls="fade", d=d_59 + 0.4)]
FRAMES = 10
LIMIT_Y = 122
labels = ["edits(500,500)", "edits(500,499)", "edits(500,498)", "edits(500,497)"] + ["..."] * (FRAMES - 4)
for k in range(FRAMES):
    y = 268 - k * 18
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = d_chain + (d_limit - d_chain) * k / FRAMES
    md.append(g("up", t, f'<rect x="196" y="{y}" width="148" height="16" rx="3" fill="{fill}"/>'
                + txt(270, y + 12.5, labels[k], 12, ink, extra=' font-weight="600" class="code"')))
md.append(g("fade", d_limit, line(188, LIMIT_Y, 352, LIMIT_Y, CORAL, 2.5, "6 4")))
md.append(bold(182, LIMIT_Y - 6, "limit 1,000", 13, CORAL, anchor="end", cls="fade", d=d_limit))
md.append(txt(16, 150, "500 letters each,", 13, MUT, anchor="start", cls="fade", d=d_chain))
md.append(txt(16, 168, "nothing in common:", 13, MUT, anchor="start", cls="fade", d=d_chain))
md.append(bold(16, 194, "1,000 deep", 16, CORAL, anchor="start", cls="fade", d=d_chain + 0.5))
md.append(g("pop", d_crash, g("shake", d_crash + 0.3, f'<rect x="16" y="210" width="150" height="30" rx="9" fill="{CORAL}"/>' + bold(91, 230, "RecursionError", 14, INK, code=True))))
md.append(g("fade", d_loop, bold(16, 264, "a loop over a grid", 14, LIME, anchor="start")))
md.append(g("fade", d_loop + 0.3, bold(16, 283, "never goes deep ✓", 14, LIME, anchor="start")))
figs["MemoDeep"] = "\n".join(md)

# ---------- Bottom up: three neighbours ----------
C = card("Each cell looks")
n_up, n_left, n_diag = at(C, "the cell above"), at(C, "the cell to the left"), at(C, "the diagonal means")
n_keep, n_copy, n_else = at(C, "keep it free"), at(C, "so a match copies"), at(C, "anything else")
BW, BH = 70, 46
BX, BY = 126, 74


def block(vals_cur=None):
    return [cell(BX, BY, BW, BH, 1, "on", 20), cell(BX + BW + 6, BY, BW, BH, 2, "on", 20),
            cell(BX, BY + BH + 6, BW, BH, 2, "on", 20), cell(BX + BW + 6, BY + BH + 6, BW, BH, "?" if vals_cur is None else vals_cur, "panel", 20)]


assert (DP[2][1], DP[2][2], DP[3][1], DP[3][2]) == (1, 2, 2, 1)
assert (DP[3][2], DP[3][3], DP[4][2], DP[4][3]) == (1, 2, 2, 2)
CUR = (BX + BW + 6, BY + BH + 6)
nb = block()
nb.append(g("fade", n_up, ring(BX + BW + 6, BY, BW, BH, LIME)
            + bold(BX + BW + 6 + BW / 2, BY - 26, "delete", 15, LIME) + arrow(CUR[0] + BW / 2, BY + BH - 8, CUR[0] + BW / 2, CUR[1] + 8, LIME, 3, 7)))
nb.append(g("fade", n_left, ring(BX, BY + BH + 6, BW, BH, LIME)
            + bold(BX - 14, CUR[1] + BH / 2 + 5, "insert", 15, LIME, anchor="end") + arrow(CUR[0] - 14, CUR[1] + BH / 2 + 12, CUR[0] + 10, CUR[1] + BH / 2 + 12, LIME, 3, 7)))
nb.append(g("fade", n_diag, ring(BX, BY, BW, BH, LIME)
            + bold(BX - 14, BY + BH / 2 - 2, "replace", 15, LIME, anchor="end")
            + arrow(BX + BW - 8, BY + BH - 8, CUR[0] + 12, CUR[1] + 12, LIME, 3, 7)))
nb.append(g("fade", n_keep, bold(BX - 14, BY + BH / 2 + 18, "or keep", 15, LIME, anchor="end")))
nb.append(g("pop", n_copy + 0.5, cell(CUR[0], CUR[1], BW, BH, 1, "hit", 20)))
nb.append(g("out", n_else, g("fade", n_copy, ring(BX, BY, BW, BH, LW, 4))))
nb.append(g("fade", n_else + 0.3, cell(CUR[0], CUR[1], BW, BH, 2, "bad", 20)))
nb.append(txt(180, 20, "one cell and its three neighbours", 13, MUT, cls="fade", d=0.2))
nb.append(readout_box(0.3, y=194, h=90))
nb.append(swap_text(180, 218, ["", "the two letters match: o = o", "they differ: r ≠ n"], [0.3, n_copy, n_else], fs=15))
nb.append(swap_text(180, 242, ["", "copy the diagonal: 1", "1 + smallest of 1, 2, 2"], [0.3, n_copy + 0.4, n_else + 0.3], fs=15, fill=LIME))
nb.append(swap_text(180, 266, ["", "nothing to pay", "= 2"], [0.3, n_copy + 0.8, n_else + 0.8], fs=15, fill=LIME, final_fill=CORAL))
figs["ThreeNeighbours"] = "\n".join(nb)

# ---------- Why it works: the free keep ----------
C = card("A matching last letter")
w_why, w_routes, w_one = at(C, "why not delete"), at(C, "those routes cost"), at(C, "one extra letter")
w_so, w_never = at(C, "so that neighbour"), at(C, "can never beat")
fk = [bold(180, 18, "match: o = o", 14, LIME, cls="fade", d=0.2)]
fw, fh, fx0, fy0 = 56, 38, 121, 32
fk += [cell(fx0, fy0, fw, fh, "D", "hit", 18), cell(fx0 + fw + 6, fy0, fw, fh, "U", "on", 18),
       cell(fx0, fy0 + fh + 6, fw, fh, "L", "on", 18), cell(fx0 + fw + 6, fy0 + fh + 6, fw, fh, "?", "panel", 18)]
fk.append(g("fade", w_why, bold(fx0 + 2 * fw + 16, fy0 + 24, "U = up", 13, MUT, anchor="start") + bold(fx0 - 10, fy0 + fh + 30, "L = left", 13, MUT, anchor="end")
            + bold(fx0 - 10, fy0 + 24, "D = diagonal", 13, MUT, anchor="end")))
routes = [("copy: D", "1", LIME, 0.3), ("delete: U + 1", "3", CORAL, w_routes), ("insert: L + 1", "3", CORAL, w_routes + 0.4)]
for k, (lab, v, col, t) in enumerate(routes):
    y = 132 + k * 30
    fk.append(g("up", t, f'<rect x="60" y="{y}" width="240" height="26" rx="8" fill="{P}"/>'
                + bold(74, y + 18, lab, 14, LW, anchor="start", code=True) + bold(286, y + 18, v, 16, col, anchor="end", code=True)))
assert (DP[2][1], DP[2][2] + 1, DP[3][1] + 1) == (1, 3, 3)
fk.append(g("fade", w_one, bold(180, 244, "one extra letter moves a cell by at most 1", 13, MUT)))
fk.append(g("fade", w_so, bold(180, 266, "U, L ≥ D − 1, so U + 1, L + 1 ≥ D", 14, LW, code=True)))
fk.append(g("pop", w_never, ring(60, 132, 240, 26, LIME, 3)))
fk.append(caption("Keeping the letter always wins.", w_never + 0.3, y=288))
figs["FreeKeep"] = "\n".join(fk)


# ---------- The walk ----------
def diag_arrow(i, j):
    """Small arrow from the diagonal cell into cell (i, j)."""
    return arrow(gx(j) - 12, gy(i) - 9, gx(j) + 8, gy(i) + 7, LW, 2.5, 6)


def row_mark(i, t0, t1):
    return flash(f'<rect x="{GX0 - 27}" y="{gy(i) + 2}" width="22" height="{GH - 4}" rx="5" fill="none" stroke="{LIME}" stroke-width="2.5"/>', t0, t1)


C = card("Edges first")
g_top, g_left = at(C, "the top row"), at(C, "the left column")
g_s, g_smatch, g_t, g_tmatch = at(C, "in row s"), at(C, "copies the diagonal"), at(C, "row t matches"), at(C, "copies a one")
g_o, g_omatch, g_every = at(C, "row o matches"), at(C, "another one"), at(C, "every other cell")
MATCHES = [(i, j) for i in range(1, 6) for j in range(1, 6) if A[i - 1] == B[j - 1]]
assert MATCHES == [(1, 5), (2, 1), (3, 2), (5, 4)]
gs = headers(0.2) + blank_grid()
for j in range(6):
    gs.append(g("pop", g_top + 0.3 + 0.22 * j, gcell(0, j, j, "on")))
for i in range(1, 6):
    gs.append(g("pop", g_left + 0.2 + 0.25 * i, gcell(i, 0, i, "on")))
# row s: four ordinary cells, then the match in the last one
for n, j in enumerate((1, 2, 3, 4)):
    gs.append(g("pop", g_s + 0.3 + (g_smatch - g_s - 0.6) * n / 4, gcell(1, j, DP[1][j], "on")))
gs.append(flash(diag_arrow(1, 5), g_smatch - 0.1, g_smatch + 1.2))
gs.append(g("pop", g_smatch + 0.2, gcell(1, 5, DP[1][5], "hit")))
# row t: the match comes first
gs.append(flash(diag_arrow(2, 1), g_t + 0.3, g_tmatch + 0.9))
gs.append(g("pop", g_tmatch, gcell(2, 1, DP[2][1], "hit")))
for n, j in enumerate((2, 3, 4, 5)):
    gs.append(g("pop", g_tmatch + 0.35 + (g_o - g_tmatch - 0.6) * n / 4, gcell(2, j, DP[2][j], "on")))
# row o: match in the second cell
gs.append(g("pop", g_o + 0.3, gcell(3, 1, DP[3][1], "on")))
gs.append(flash(diag_arrow(3, 2), g_o + 0.6, g_omatch + 0.9))
gs.append(g("pop", g_omatch, gcell(3, 2, DP[3][2], "hit")))
for n, j in enumerate((3, 4, 5)):
    gs.append(g("pop", g_omatch + 0.35 + (g_every - g_omatch - 0.3) * n / 3, gcell(3, j, DP[3][j], "on")))
gs += [row_mark(1, g_s, g_t - 0.1), row_mark(2, g_t, g_o - 0.1), row_mark(3, g_o, g_every)]
gs.append(swap_text(180, 262, ["", "top row: one insert per letter", "left column: one delete per letter", "row s: s = s copies 4", "row t: t = t copies 1", "row o: o = o copies 1", "others: 1 + smallest neighbour"],
                    [0.3, g_top, g_left, g_s, g_t, g_o, g_every], fs=14, final_fill=LIME))
figs["GridStart"] = "\n".join(gs)

C = card("The last two rows")
h_r, h_n, h_two = at(C, "row r has"), at(C, "under the n"), at(C, "two row e", 0)
h_e, h_copy, h_last = at(C, "row e matches"), at(C, "copies that two"), at(C, "in the last cell")
h_small, h_ans = at(C, "the smallest neighbour is"), at(C, "the answer is three")
gf = headers(0.2) + blank_grid()
for i in range(4):
    for j in range(6):
        gf.append(gcell(i, j, DP[i][j], "hit" if (i, j) in MATCHES else "on", "fade", 0.25))
gf.append(gcell(4, 0, 4, "on", "fade", 0.25))
gf.append(gcell(5, 0, 5, "on", "fade", 0.25))
gf.append(g("pop", h_r + 0.5, gcell(4, 1, DP[4][1], "on")))
gf.append(g("pop", h_r + 1.3, gcell(4, 2, DP[4][2], "on")))
around = ring(gx(2), gy(3), GW, GH, LIME) + ring(gx(3), gy(3), GW, GH, MUT) + ring(gx(2), gy(4), GW, GH, MUT)
gf.append(flash(around, h_n, h_two + 0.3))
gf.append(flash(diag_arrow(4, 3), h_n + 0.3, h_two + 0.3))
gf.append(g("pop", h_two - 0.2, gcell(4, 3, DP[4][3], "on")))
gf.append(g("pop", h_two + 0.35, gcell(4, 4, DP[4][4], "on")))
gf.append(g("pop", h_two + 0.55, gcell(4, 5, DP[4][5], "on")))
for n, j in enumerate((1, 2, 3)):
    gf.append(g("pop", h_e + 0.2 + (h_copy - h_e - 0.5) * n / 3, gcell(5, j, DP[5][j], "on")))
gf.append(flash(diag_arrow(5, 4), h_copy - 0.1, h_last))
gf.append(g("pop", h_copy + 0.2, gcell(5, 4, DP[5][4], "hit")))
gf.append(flash(ring(gx(5), gy(5), GW, GH, LW, 3), h_last, h_ans))
gf.append(flash(ring(gx(4), gy(5), GW, GH, LIME, 3) + arrow(gx(4) + GW - 6, gy(5) + GH / 2, gx(5) + 9, gy(5) + GH / 2, LW, 2.5, 6), h_small))
gf.append(g("pop", h_ans, gcell(5, 5, DP[5][5], "hit") + ring(gx(5), gy(5), GW, GH, LIME, 3)))
gf += [row_mark(4, h_r, h_e - 0.1), row_mark(5, h_e, h_ans + 1.5)]
gf.append(swap_text(180, 262, ["", "row r: no letter matches", "r ≠ n: 1 + smallest = 2", "row e: e = e copies 2", "e ≠ s: left neighbour 2, plus 1", "store → tones: 3 edits"],
                    [0.3, h_r, h_n, h_e, h_small, h_ans], fs=14, final_fill=LIME))
figs["GridFinish"] = "\n".join(gf)

# ---------- Read it back ----------
C = card("Walk back from the corner")
b_three, b_ins, b_e = at(C, "the corner three"), at(C, "insert s"), at(C, "a free e")
b_rn, b_ot, b_top = at(C, "then r became"), at(C, "the o and the t"), at(C, "at the top")
b_del, b_end = at(C, "deleting the first"), at(C, "those are the three")
wb = headers(0.2)
for i in range(6):
    for j in range(6):
        wb.append(gcell(i, j, DP[i][j], "panel", "fade", 0.25))
# the cells on the way back: (i, j) before and after each step
BACK = [((5, 5), (5, 4), "insert", b_ins), ((5, 4), (4, 3), "keep", b_e), ((4, 3), (3, 2), "replace", b_rn),
        ((3, 2), (2, 1), "keep", b_ot + 0.2), ((2, 1), (1, 0), "keep", b_ot + 0.9), ((1, 0), (0, 0), "delete", b_del)]
assert [op for _, _, op, _ in BACK] == [p[2] for p in PATH][::-1]
assert [c for c, _, _, _ in BACK] == [(p[0], p[1]) for p in PATH][::-1]
STYLE = {"insert": "bad", "replace": "bad", "delete": "bad", "keep": "hit"}
wb.append(g("pop", b_three, gcell(5, 5, DP[5][5], "on") + ring(gx(5), gy(5), GW, GH, LIME, 3)))
for (i, j), (pi, pj), op, t in BACK:
    wb.append(g("pop", t, gcell(i, j, DP[i][j], STYLE[op])))
    wb.append(g("pop", t + 0.3, gcell(pi, pj, DP[pi][pj], "on")))
    x1, y1 = gx(j) + GW / 2 + (-13 if pj < j else 0), gy(i) + GH / 2 + (-9 if pi < i else 0)
    x2, y2 = gx(pj) + GW / 2 + (13 if pj < j else 0), gy(pi) + GH / 2 + (9 if pi < i else 0)
    if pi == i:
        y1 = y2 = gy(i) + GH - 4
        x1, x2 = gx(j) + 7, gx(pj) + GW - 7
    if pj == j:
        x1 = x2 = gx(j) + GW - 6
        y1, y2 = gy(i) + 7, gy(pi) + GH - 7
    wb.append(g("fade", t + 0.1, arrow(x1, y1, x2, y2, LIME, 3, 7)))
chips = [("delete s", b_del + 0.2), ("r → n", b_rn + 0.3), ("insert s", b_ins + 0.3)]
for k, (lab, t) in enumerate(chips):
    x = 16 + k * 112
    wb.append(g("pop", t, f'<rect x="{x}" y="262" width="104" height="28" rx="9" fill="{CORAL}"/>' + bold(x + 52, 281, lab, 14, INK, code=True)))
wb.append(swap_text(180, 253, ["", "lime: free, coral: one edit", "3 edits, in order:"], [0.3, b_e, b_end], fs=13, fill=MUT, final_fill=LIME))
figs["WalkBack"] = "\n".join(wb)

# ---------- The code ----------
C = card("Two loops fill")
q_top, q_left, q_go = at(C, "the top row counts"), at(C, "the left column counts"), at(C, "then go row")
q_copy, q_else, q_last = at(C, "a match copies"), at(C, "otherwise take"), at(C, "the last cell")
code_lines = source_lines("min_distance")
LH, Y0 = 17, 3


def hl(first, last, t0, t1=None):
    y = Y0 + 44 + first * LH - 13
    return flash(f'<rect x="14" y="{y}" width="332" height="{(last - first + 1) * LH}" rx="4" fill="{MID}"/>', t0, t1)


def line_of(text):
    hits = [i for i, l in enumerate(CODE_SHOWN) if text in l]
    assert len(hits) == 1, (text, hits)
    return hits[0]


win = code_window(code_lines, y0=Y0, fs=12, lh=LH)
marks = [hl(line_of("dp[0] ="), line_of("dp[0] ="), q_top, q_left - 0.05),
         hl(line_of("dp[i][0] = i"), line_of("dp[i][0] = i"), q_left, q_go - 0.05),
         hl(line_of("for i in"), line_of("for i in"), q_go, q_copy - 0.05),
         hl(line_of("for j in range(1"), line_of("for j in range(1"), q_go, q_copy - 0.05),
         hl(line_of("if word1"), line_of("= dp[i - 1][j - 1]"), q_copy, q_else - 0.05),
         hl(line_of("1 + min("), line_of("# insert"), q_else, q_last - 0.05),
         hl(line_of("return"), line_of("return"), q_last)]
figs["Code"] = "\n".join(win[:2] + marks + win[2:])
assert min_distance(A, B) == 3

# ---------- Watch out: the edges ----------
C = card("The edges are not zeros")
e_lcs, e_here, e_leave = at(C, "in the longest"), at(C, "here they count"), at(C, "leave them at zero")
e_two, e_empty, e_three = at(C, "comes out as two"), at(C, "turning an empty"), at(C, "three inserts")
ZERO = [[0] * 6 for _ in range(6)]
for i in range(1, 6):
    for j in range(1, 6):
        ZERO[i][j] = ZERO[i - 1][j - 1] if A[i - 1] == B[j - 1] else 1 + min(ZERO[i - 1][j - 1], ZERO[i - 1][j], ZERO[i][j - 1])
assert ZERO[5][5] == 2
SW, SH, SG = 24, 22, 2


def small(x0, tab, t_edge, t_in, t_corner, edge_state, corner_state):
    out = []
    for i in range(6):
        for j in range(6):
            x, y = x0 + j * (SW + SG), 34 + i * (SH + SG)
            if i == 0 or j == 0:
                out.append(cell(x, y, SW, SH, tab[i][j], edge_state, 13, "fade", t_edge + 0.04 * (i + j)))
            elif (i, j) != (5, 5):
                out.append(cell(x, y, SW, SH, tab[i][j], "panel", 13, "fade", t_in + 0.04 * (i + j)))
    x, y = x0 + 5 * (SW + SG), 34 + 5 * (SH + SG)
    out.append(cell(x, y, SW, SH, "", "panel", 13, "fade", t_in))
    out.append(g("pop", t_corner, cell(x, y, SW, SH, tab[5][5], corner_state, 14) + ring(x, y, SW, SH, CORAL if corner_state == "bad" else LIME)))
    return out


eb = [g("fade", e_here, bold(93, 22, "edges count", 14, LIME)), g("fade", e_leave, bold(267, 22, "edges zero", 14, CORAL))]
eb += small(16, DP, e_here, e_here + 0.5, e_two + 0.6, "on", "hit")
eb += small(190, ZERO, e_leave, e_leave + 0.5, e_two, "bad", "bad")
eb.append(g("fade", e_two + 0.6, bold(93, 196, "3 edits ✓", 16, LIME)))
eb.append(g("fade", e_two, bold(267, 196, "2 edits ✗", 16, CORAL)))
eb.append(g("up", e_empty, panel(8, 214, 344, 74)
            + bold(180, 240, "empty → “ton”", 15, LW, code=True)))
eb.append(g("fade", e_three, bold(180, 268, "insert t, insert o, insert n: 3, not 0", 14, LIME)))
assert min_distance("", "ton") == 3
figs["EdgeBug"] = "\n".join(eb)

# ---------- The cost ----------
C = card("From hundreds of digits")
s_plain, s_grid, s_five = at(C, "plain recursion makes"), at(C, "the grid has thirty"), at(C, "at five hundred")
s_quarter, s_rows = at(C, "a quarter of a million"), at(C, "keeping two rows")
cst = [txt(180, 20, "work for store → tones, drawn to scale", 13, MUT, cls="fade", d=0.2)]
for k, (lab, val, shown, col, t) in enumerate([("plain recursion", CALLS, f"{CALLS:,} calls", CORAL, s_plain), ("the grid", 36, "36 cells", LIME, s_grid)]):
    y = 34 + k * 56
    w = max(3, round(240 * val / CALLS))
    cst.append(txt(16, y + 12, lab, 14, MUT, anchor="start", cls="fade", d=t))
    cst.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 20}" width="{w}" height="22" rx="3" fill="{col}"/>')
    cst.append(bold(16 + w + 8, y + 36, shown, 14, col, anchor="start", cls="fade", d=t + 0.5))
cst.append(g("up", s_five, panel(8, 156, 344, 88)
             + bold(24, 182, "at 500 letters each:", 14, LW, anchor="start")
             + bold(24, 207, f"plain recursion: {DIGITS} digits of calls", 14, CORAL, anchor="start")))
cst.append(g("fade", s_quarter, bold(24, 232, "the grid: 251,001 cells ✓", 14, LIME, anchor="start")))
cst.append(g("up", s_rows, panel(8, 252, 344, 38, LIME) + bold(180, 276, "only the count? keep two rows of 501", 14, LIME)))
figs["Cost"] = "\n".join(cst)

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
