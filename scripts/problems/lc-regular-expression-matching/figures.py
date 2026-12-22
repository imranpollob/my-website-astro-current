"""Generate the lc-regular-expression-matching short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-regular-expression-matching/figures.py src/components/shorts/figures/lc-regular-expression-matching
Walk timings come from public/shorts/lc-regular-expression-matching/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (is_match, is_match_by_index, is_match_expand, is_match_greedy, is_match_memo,  # noqa: E402
                      is_match_plain, memo_calls, plain_calls, plain_patterns, plain_trace,
                      split_pieces, table, walk_back)

OUT = sys.argv[1]
SLUG = "lc-regular-expression-matching"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

WORD, PAT = "tree", "x*t.*e"
PIECES = split_pieces(PAT)
assert PIECES == ["x*", "t", ".*", "e"]
assert all(f(WORD, PAT) for f in (is_match_expand, is_match_plain, is_match_memo, is_match, is_match_by_index))
DP = table(WORD, PAT)
Y, N = True, False
assert DP == [[Y, Y, N, N, N], [N, N, Y, Y, N], [N, N, N, Y, N], [N, N, N, Y, Y], [N, N, N, Y, Y]]

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = "/tmp/claude-1000/problems-lc-regular-expression-matching/draft.yaml"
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
            el = g("out", max(times[k + 1] - 0.3, t + 0.3), el)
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


KW = {"def", "for", "in", "return", "if", "or", "and", "else:", "else"}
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


# ---------- word letters and pattern pieces ----------
def piece(x, y, w, h, s, fs=17, dim=False):
    """Starred pieces are outlined in lime, plain pieces are solid."""
    if dim:
        return cell(x, y, w, h, s, "off", fs)
    if s.endswith("*") and len(s) == 2:
        return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{LIME}">{s}</text>')
    return cell(x, y, w, h, s, "on", fs)


def nest_moves(steps, body):
    """steps: (time, dx, dy) in order; body is drawn at its final place, one move layer per step."""
    for t, dx, dy in steps:
        body = slide_from(t, dx, dy, body)
    return body


def tile(x, y, label, fill, ink, w, h=28, fs=14, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="8" fill="{fill}"{s}/>' + bold(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, code=True)


figs = {}

# ---------- Cover ----------
cv = [txt(180, 24, "pattern", 14, MUT)]
PX = [62, 125, 188, 251]
for k, s in enumerate(PIECES):
    cv.append(g("fade", 0.1 + 0.1 * k, piece(PX[k], 34, 47, 44, s, 22)))
cv.append(g("fade", 0.7, bold(180, 114, "covers?", 18, LIME)))
WX = [80, 132, 184, 236]
for k, ch in enumerate(WORD):
    cv.append(g("fade", 0.8 + 0.1 * k, cell(WX[k], 132, 44, 44, ch, "on", 22)))
cv.append(txt(180, 196, "word", 14, MUT))
cv.append(g("pop", 1.5, f'<rect x="90" y="208" width="180" height="52" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 243, "yes ✓", 26, LIME)))
cv.append(caption(". is any letter,  * is zero or more", 1.8, y=284, color=MUT, fs=14))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: three symbols ----------
C = card("Letters, dots and stars")
a_l, a_d, a_s = at(C, "a letter in the pattern"), at(C, "a dot fits"), at(C, "a star means")
a_so, a_tree, a_try, a_left = at(C, "so t dot"), at(C, "fits the word tree"), at(C, "it does not fit"), at(C, "because the y")
th = []
for k, (sym, l1, l2, t) in enumerate([("t", "only", "the letter t", a_l), (".", "any one", "letter", a_d), ("e*", "none, e,", "ee, eee …", a_s)]):
    x = 8 + k * 118
    th.append(g("up", t, panel(x, 6, 108, 98) + piece(x + 32, 14, 44, 34, sym, 18)
                + bold(x + 54, 70, l1, 14, LW) + bold(x + 54, 90, l2, 14, LW)))
# the pattern t . e*, laid over tree, then over try
CX = [96, 142, 188, 234]
for k, (s, x, w) in enumerate([("t", CX[0], 42), (".", CX[1], 42), ("e*", CX[2], 88)]):
    th.append(g("fade", a_so + 0.25 * k, piece(x, 116, w, 34, s, 18)))
th.append(bold(16, 138, "pattern", 13, MUT, anchor="start", cls="fade", d=a_so))
for r, (w, t) in enumerate([("tree", a_tree), ("try", a_try)]):
    y = 164 + r * 46
    th.append(bold(16, y + 23, "word", 13, MUT, anchor="start", cls="fade", d=t))
    for k, ch in enumerate(w):
        th.append(g("fade", t + 0.08 * k, cell(CX[k], y, 42, 34, ch, "on", 18)))
        if not (w == "try" and k == 2):
            th.append(g("fade", t + 0.6 + 0.12 * k, cell(CX[k], y, 42, 34, ch, "hit", 18)))
th.append(g("pop", a_tree + 1.1, bold(318, 188, "✓", 24, LIME)))
th.append(g("fade", a_left, g("shake", a_left + 0.2, cell(CX[2], 210, 42, 34, "y", "bad", 18))))
th.append(g("pop", a_left + 0.3, bold(318, 234, "✗", 24, CORAL)))
th.append(caption("One letter left over means no.", a_left + 0.6, y=280))
assert is_match("tree", "t.e*") and not is_match("try", "t.e*")
figs["ThreeSymbols"] = "\n".join(th)

# ---------- The problem: the pattern covers tree ----------
C = card("This pattern covers")
b_p = [at(C, "x star t dot"), at(C, "x star t dot", 2), at(C, "x star t dot", 3), at(C, "dot star e", 2)]
b_x, b_t, b_dot, b_re = at(C, "the x star takes"), at(C, "the t takes"), at(C, "the dot star takes"), at(C, "r and e")
b_same, b_e, b_yes = at(C, "they do not have"), at(C, "the last e takes"), at(C, "nothing is left over")
XP = [16, 92, 168, 288]
WP = [56, 56, 100, 56]          # tile widths once the pieces have done their work
WCX = [92, 152, 212, 288]       # word cells
ce = [bold(16, 18, "pattern", 13, MUT, anchor="start", cls="fade", d=b_p[0]),
      bold(16, 168, "word", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k, s in enumerate(PIECES):
    ce.append(g("fade", b_p[k], piece(XP[k], 28, WP[k], 40, s, 20)))
for k, ch in enumerate(WORD):
    ce.append(g("fade", 0.3 + 0.08 * k, cell(WCX[k], 124, 56, 40, ch, "on", 20)))
ce.append(g("fade", b_x, line(44, 72, 44, 98, MUT, 2.5, "3 5") + bold(44, 118, "none", 14, MUT)))
for k, (c, t) in enumerate([(0, b_t + 0.3), (1, b_re), (2, b_re + 0.7), (3, b_e + 0.4)]):
    xm = WCX[c] + 28
    ce.append(g("fade", t, arrow(xm, 72, xm, 121, LIME, 3, 9)))
    ce.append(g("pop", t + 0.2, cell(WCX[c], 124, 56, 40, WORD[c], "hit", 20)))
ce.append(readout_box(0.3, y=184, h=62))
ce.append(swap_text(180, 210, ["", "x* takes nothing", "t takes t", ".* takes two letters", ".* can take different letters", "e takes e", "every letter is covered"],
                    [0.3, b_x, b_t, b_dot, b_same, b_e, b_yes], fs=16))
ce.append(swap_text(180, 234, ["", "zero is allowed", "one plain piece, one letter", "", "r, then e", "each copy of the dot is free", "the last one", "answer: yes ✓"],
                    [0.3, b_x + 0.3, b_t + 0.3, b_dot, b_re, b_same + 0.3, b_e + 0.3, b_yes + 0.6], fs=14, fill=MUT, final_fill=LIME))
ce.append(caption("Pattern x*t.*e fits tree.", b_yes + 0.9, y=280))
figs["CoverTree"] = "\n".join(ce)

# ---------- The rules ----------
C = card("The pattern must cover")
rule_t = [at(C, "if even one letter"), at(C, "the word has one"), at(C, "so at most ten"), at(C, "and a star always")]
rules = [("the whole word, not a part", "one letter left over: no"),
         ("word: 1 to 20 letters", "lowercase a to z"),
         ("pattern: 1 to 20 characters", "at most 10 stars"),
         ("a star always follows a character", "it never comes first")]
rl = []
for k, ((a_, b_), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, panel(8, y, 344, 60)
                + bold(24, y + 25, a_, 15, LW, anchor="start")
                + bold(24, y + 47, "→ " + b_, 14, LIME, anchor="start")))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: glue the stars ----------
C = card("What does a star belong to")
s_alone, s_rep, s_glue, s_four = at(C, "a star alone"), at(C, "it only repeats"), at(C, "so glue each"), at(C, "become four")
s_six, s_plain, s_star = at(C, "now six characters"), at(C, "a plain piece"), at(C, "only a starred")
gl = [bold(180, 20, "six characters", 14, MUT, cls="fade", d=0.2)]
SX = [22, 76, 130, 184, 238, 292]
for k, ch in enumerate(PAT):
    gl.append(g("fade", 0.2 + 0.08 * k, cell(SX[k], 32, 46, 40, ch, "on", 20)))
for k in (1, 4):
    gl.append(flash(ring(SX[k], 32, 46, 40, CORAL, 3), s_alone, s_rep))
    xs, xe = SX[k] + 23, SX[k - 1] + 23
    gl.append(g("fade", s_rep, f'<path d="M{xs} 77 C{xs} 98 {xe} 98 {xe} 80" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
                + f'<path d="M{xe} 75 L{xe - 6} 84 L{xe + 6} 84 Z" fill="{LIME}"/>'))
GXS = [34, 110, 186, 262]
SRCI = [0, 2, 3, 5]
for k, s in enumerate(PIECES):
    gl.append(slide_from(s_glue + 0.15 * k, SX[SRCI[k]] - GXS[k], -88, g("fade", s_glue + 0.15 * k, piece(GXS[k], 120, 64, 46, s, 22))))
gl.append(bold(180, 194, "four pieces", 14, MUT, cls="fade", d=s_four))
gl.append(g("up", s_plain, panel(8, 206, 168, 48) + bold(92, 226, "plain: t, e", 14, LW) + bold(92, 245, "exactly one letter", 13, MUT)))
gl.append(g("up", s_star, panel(184, 206, 168, 48, LIME) + bold(268, 226, "starred: x*, .*", 14, LIME) + bold(268, 245, "how many letters?", 13, LW)))
gl.append(caption("The star is never a piece of its own.", s_star + 0.6, y=280))
figs["GlueStars"] = "\n".join(gl)

# ---------- Think first: the greedy trap ----------
C = card("Should a star take all")
q_x, q_t, q_grab, q_r = at(C, "the x star finds"), at(C, "and t takes t"), at(C, "then dot star grabs"), at(C, "r e and e")
q_last, q_no, q_but, q_how = at(C, "now the last e"), at(C, "so this plan says"), at(C, "but the answer"), at(C, "so how many")
gt = [bold(16, 20, "every star takes all it can", 14, MUT, anchor="start", cls="fade", d=0.2)]
for k, s in enumerate(PIECES):
    gt.append(g("fade", 0.2 + 0.08 * k, piece(XP[k], 32, WP[k], 40, s, 20)))
# word letters start on a rail, then drop under the piece that takes them
RAIL = [68, 124, 180, 236]
DEST = [(100, 152), (172, 152), (218, 152), (264, 152)]
TAKE = [q_t + 0.3, q_r, q_r + 0.55, q_r + 1.1]
for k, ch in enumerate(WORD):
    dx, dy = RAIL[k] - DEST[k][0], 94 - DEST[k][1]
    body = cell(DEST[k][0], DEST[k][1], 40, 36, ch, "on", 18) + g("fade", TAKE[k] + 0.3, cell(DEST[k][0], DEST[k][1], 40, 36, ch, "hit", 18))
    gt.append(slide_from(TAKE[k], dx, dy, g("fade", 0.4 + 0.08 * k, body)))
gt.append(g("fade", q_x, bold(44, 176, "none", 14, MUT)))
gt.append(g("fade", q_grab, f'<rect x="166" y="146" width="144" height="48" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
gt.append(bold(238, 212, ".* took all three", 14, LIME, cls="fade", d=TAKE[3] + 0.5))
gt.append(g("fade", q_last, g("shake", q_last + 0.4, cell(XP[3], 32, WP[3], 40, "e", "bad", 20) + bold(XP[3] + 28, 90, "none left", 13, CORAL))))
gt.append(readout_box(0.3, y=224, h=38))
gt.append(swap_text(180, 249, ["", "this plan says no ✗", "but the right answer is yes"], [0.3, q_no, q_but], fs=16, fill=CORAL, final_fill=LIME))
gt.append(caption("So how many should .* take?", q_how, y=284))
assert not is_match_greedy(WORD, PAT)
figs["GreedyTrap"] = "\n".join(gt)

# ---------- The obvious way: every count ----------
C = card("Try every count")
v_pick, v_each, v_25, v_check = at(C, "pick a count"), at(C, "each star can take"), at(C, "twenty five"), at(C, "check them one")
v_only, v_ten, v_tr = at(C, "only t dot"), at(C, "but with ten"), at(C, "over sixteen trillion")
PATS = plain_patterns(WORD, PAT)
assert len(PATS) == 25 and [p for p in PATS if is_match(WORD, p)] == ["t..e"]
ec = [txt(8, 18, "copies of the dot →", 13, MUT, anchor="start", cls="fade", d=v_each),
      txt(8, 38, "x ↓", 13, MUT, anchor="start", cls="fade", d=v_each)]
CWS, CHS = 62, 27
for k in range(5):
    ec.append(bold(48 + k * CWS + 29, 38, str(k), 14, LIME, cls="fade", d=v_each + 0.15 * k, code=True))
    ec.append(bold(22, 62 + k * 30, str(k), 14, LIME, cls="fade", d=v_each + 0.15 * k, code=True))
SCAN = max(0.05, (v_only - v_check - 0.2) / 25)
for n, p in enumerate(PATS):
    i, j = divmod(n, 5)
    x, y = 46 + j * CWS, 44 + i * 30
    shown = p
    t_in = v_pick + (v_25 - v_pick) * n / 25
    fs = 12
    if len(p) * 7.2 > 58:                      # long ones: show the length instead of the string
        shown = f"{len(p)} chars"
    good = p == "t..e"
    ec.append(g("fade", t_in, cell(x, y, 60, CHS, shown, "panel", fs)))
    if good:
        ec.append(g("pop", v_only, cell(x, y, 60, CHS, p, "hit", 14) + ring(x, y, 60, CHS, LIME)))
    else:
        ec.append(g("fade", v_check + SCAN * n, cell(x, y, 60, CHS, shown, "off", fs) + line(x + 5, y + CHS / 2, x + 55, y + CHS / 2, CORAL, 2)))
ec.append(swap_text(180, 218, ["", "5 × 5 = 25 plain patterns", "only t..e fits tree ✓"], [0.3, v_25, v_only], fs=16, final_fill=LIME))
ec.append(g("up", v_ten, panel(8, 230, 344, 60) + bold(180, 254, "10 stars, 0 to 20 copies each: 21¹⁰", 15, LW)))
ec.append(g("fade", v_tr, bold(180, 278, f"{21 ** 10:,} patterns", 16, CORAL)))
assert 21 ** 10 == 16_679_880_978_201
figs["EveryCount"] = "\n".join(ec)

# ---------- The obvious way: rules of the recursion ----------
C = card("Decide from the last piece")
r_plain, r_rem, r_star = at(C, "a plain piece must"), at(C, "remove both"), at(C, "a starred piece has")
r_none, r_drop, r_take, r_keep, r_end = at(C, "take none"), at(C, "and drop"), at(C, "or if the last"), at(C, "and keep the piece"), at(C, "in the end")
lp = [g("up", r_plain, panel(8, 6, 344, 82) + bold(20, 26, "plain piece", 14, LW, anchor="start"))]


def small_row(x, y, items, d, w=30, h=28, out_last=None):
    """A row of small cells; the last one can fade away at out_last."""
    out = []
    for k, s in enumerate(items):
        body = piece(x + k * (w + 4), y, w, h, s, 14)
        if out_last is not None and k == len(items) - 1:
            out.append(g("out", out_last, g("fade", d, body)))
            out.append(g("fade", out_last, f'<rect x="{x + k * (w + 4)}" y="{y}" width="{w}" height="{h}" rx="5" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>'))
        else:
            out.append(g("fade", d, body))
    return "".join(out)


lp.append(small_row(20, 44, list("tree"), r_plain + 0.2, out_last=r_rem))
lp.append(small_row(206, 44, PIECES, r_plain + 0.2, out_last=r_rem))
lp.append(g("fade", r_plain + 0.6, bold(179, 63, "e = e", 13, LIME)))
lp.append(g("up", r_star, panel(8, 96, 344, 136, LIME) + bold(20, 118, "starred piece: two choices", 14, LIME, anchor="start")))
lp.append(g("fade", r_none, bold(20, 142, "take none", 13, LW, anchor="start")))
lp.append(small_row(98, 126, list("tre"), r_none, w=28, h=26))
lp.append(small_row(214, 126, PIECES[:3], r_none, w=28, h=26, out_last=r_drop))
lp.append(g("fade", r_drop, bold(342, 144, "drop", 13, MUT, anchor="end")))
lp.append(g("fade", r_take, bold(20, 192, "take one", 13, LW, anchor="start")))
lp.append(small_row(98, 176, list("tre"), r_take, w=28, h=26, out_last=r_take + 1.2))
lp.append(small_row(214, 176, PIECES[:3], r_take, w=28, h=26))
lp.append(g("pop", r_keep, ring(214 + 2 * 32, 176, 28, 26, LW) + bold(344, 194, "keep", 13, LIME, anchor="end")))
lp.append(g("fade", r_keep + 0.4, bold(180, 222, "so it can take another one next time", 13, MUT)))
lp.append(g("up", r_end, panel(8, 240, 344, 50) + bold(180, 261, "no pieces left?", 14, LW) + bold(180, 281, "yes only if no letters are left", 14, LIME)))
figs["LastPiece"] = "\n".join(lp)

# ---------- The obvious way: the recursion on tree ----------
C = card("If one choice fails")
w_e, w_ch, w_n1, w_f1, w_te = at(C, "the last e fits"), at(C, "now dot star has"), at(C, "take none and t"), at(C, "it fails so"), at(C, "so take the e")
w_n2, w_f2, w_tr = at(C, "take none again"), at(C, "it fails too"), at(C, "so take the r")
w_n3, w_tt, w_emp, w_yes = at(C, "take none now"), at(C, "and t fits t"), at(C, "the word is empty"), at(C, "the answer is yes")
TR = plain_trace(WORD, PAT)
assert TR == [(4, 4, Y), (3, 3, Y), (3, 2, N), (2, 3, Y), (2, 2, N), (1, 3, Y), (1, 2, Y), (0, 1, Y), (0, 0, Y)]


def state(i, j):
    return (WORD[:i] or "“”"), ("".join(PIECES[:j]) or "“”")


def state_box(x, y, i, j, d, w=136, tone="on"):
    a_, b_ = state(i, j)
    fill, ink, st = {"on": (LW, G, None), "bad": (CORAL, INK, None), "hit": (LIME, G, None)}[tone]
    return g("fade", d, f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="7" fill="{fill}"/>'
             + bold(x + 10, y + 18, a_, 13, ink, anchor="start", code=True) + bold(x + w - 10, y + 18, b_, 13, ink, anchor="end", code=True))


MAIN = [((4, 4), 0.3, "", ""), ((3, 3), w_e + 0.6, "e fits e", w_e), ((2, 3), w_te + 0.3, "take e", w_te), ((1, 3), w_tr + 0.3, "take r", w_tr),
        ((1, 2), w_n3 + 0.3, "take none", w_n3), ((0, 1), w_tt + 0.4, "t fits t", w_tt), ((0, 0), w_emp + 0.9, "x* takes none", w_emp)]
tc = [txt(12, 13, "word left", 12, MUT, anchor="start", cls="fade", d=0.2), txt(148, 13, "pattern left", 12, MUT, anchor="end", cls="fade", d=0.2)]
for k, ((i, j), t, lab, tl) in enumerate(MAIN):
    y = 18 + k * 36
    if k:
        tc.append(g("fade", tl, line(80, y - 9, 80, y - 1, LIME, 2.5)))
        # the label of the winning move sits to the right of its row
        tc.append(bold(156, y + 18, lab, 13, LIME, anchor="start", cls="fade", d=tl))
    tc.append(state_box(12, y, i, j, t, 136))
for (i, j), row, t, tf, why in [((3, 2), 1, w_n1, w_f1, "t is not e"), ((2, 2), 2, w_n2, w_f2, "t is not r")]:
    y = 18 + row * 36
    tc.append(g("fade", t, f'<rect x="150" y="{y - 2}" width="204" height="30" fill="{G}"/>' + arrow(150, y + 13, 232, y + 13, MUT, 2, 6)
                + txt(190, y + 7, "take none", 12, MUT)))
    a_, b_ = state(i, j)
    tc.append(g("fade", t, f'<rect x="236" y="{y}" width="92" height="26" rx="7" fill="{LW}"/>' + bold(282, y + 18, f"{a_}  {b_}", 13, G, code=True)))
    tc.append(g("fade", tf - 0.2, f'<rect x="236" y="{y}" width="92" height="26" rx="7" fill="{CORAL}"/>' + bold(282, y + 18, f"{a_}  {b_}", 13, INK, code=True)))
    tc.append(g("pop", tf, bold(342, y + 19, "✗", 16, CORAL)))
    tc.append(txt(190, y + 25, why, 12, CORAL, cls="fade", d=tf - 0.6))
tc.append(g("pop", w_yes, state_box(12, 18 + 6 * 36, 0, 0, w_yes, 136, "hit")))
tc.append(caption("yes: some choice empties both", w_yes + 0.3, y=286))
figs["TwoChoices"] = "\n".join(tc)

# ---------- The cost: repeated questions ----------
C = card("The same question")
c_take, c_d, c_dt, c_t, c_td = at(C, "take the letter o"), at(C, "drop a piece then"), at(C, "then take a letter"), at(C, "or do it"), at(C, "way around")
c_both, c_each, c_fifty, c_only = at(C, "both reach"), at(C, "and each solves"), at(C, "fifty million"), at(C, "two hundred and thirty")
LOG = [(i, j) for i, j, _ in plain_trace("ooo", "xo*o*")]
assert LOG.count((2, 2)) == 2
FIFTY = plain_calls("x" + "o" * 19, "o*" * 10)
assert FIFTY == 50_075_024


def pill(x, y, label, t, ringed=None):
    out = g("pop", t, f'<rect x="{x - 42}" y="{y - 15}" width="84" height="30" rx="10" fill="{LW}"/>' + bold(x, y + 5, label, 13, G, code=True))
    if ringed is not None:
        out += g("pop", ringed, f'<rect x="{x - 45}" y="{y - 18}" width="90" height="36" rx="13" fill="none" stroke="{CORAL}" stroke-width="3"/>')
    return out


def subtree(x, t):
    """The smaller questions under the repeated one, drawn as dots."""
    out = []
    for dx in (-22, 22):
        out.append(line(x, 160, x + dx, 176, MUT, 1.8))
        for ddx in (-10, 10):
            out.append(line(x + dx, 178, x + dx + ddx, 192, MUT, 1.5))
            out.append(f'<circle cx="{x + dx + ddx}" cy="193" r="4" fill="{CORAL}"/>')
        out.append(f'<circle cx="{x + dx}" cy="177" r="5" fill="{CORAL}"/>')
    return g("fade", t, "".join(out))


ct = [txt(352, 14, "word left, pattern left", 12, MUT, anchor="end", cls="fade", d=0.3),
      g("fade", c_d, line(180, 38, 96, 72, MUT, 2) + txt(118, 50, "drop", 13, MUT, anchor="end")),
      g("fade", c_t, line(180, 38, 264, 72, MUT, 2) + txt(242, 50, "take", 13, MUT, anchor="start")),
      g("fade", c_d + 0.6, line(96, 88, 50, 130, MUT, 2)), g("fade", c_dt, line(96, 88, 137, 130, MUT, 2) + txt(124, 112, "take", 13, MUT, anchor="start")),
      g("fade", c_td, line(264, 88, 223, 130, MUT, 2) + txt(236, 112, "drop", 13, MUT, anchor="end")), g("fade", c_t + 0.6, line(264, 88, 310, 130, MUT, 2)),
      pill(180, 26, "ooo xo*o*", c_take), pill(96, 82, "ooo xo*", c_d + 0.2), pill(264, 82, "oo xo*o*", c_t + 0.2),
      pill(50, 144, "ooo x", c_d + 0.8), pill(137, 144, "oo xo*", c_dt + 0.2, c_both),
      pill(223, 144, "oo xo*", c_td + 0.2, c_both), pill(310, 144, "o xo*o*", c_t + 0.8),
      subtree(137, c_each), subtree(223, c_each + 0.4)]
ct.append(readout_box(0.3, y=208, h=80))
ct.append(swap_text(180, 234, ["", "the same question, solved twice", "20 letters, 20 characters:"], [0.3, c_both, c_fifty - 1.2], fs=15))
ct.append(swap_text(180, 256, ["", f"{FIFTY:,} calls"], [0.3, c_fifty], fs=16, fill=CORAL))
ct.append(swap_text(180, 278, ["", "only 21 × 11 = 231 questions"], [0.3, c_only], fs=15, fill=LIME))
figs["CallTree"] = "\n".join(ct)

# ---------- The grid (shared geometry) ----------
GW, GH, GG = 48, 30, 4
GX0, GY0 = 84, 54


def gx(j):
    return GX0 + j * (GW + GG)


def gy(i):
    return GY0 + i * (GH + GG)


def gcell(i, j, cls="", d=None, v=None):
    """v None: a blank cell. True: yes. False: no."""
    lab, st = {None: ("", "panel"), True: ("yes", "hit"), False: ("no", "off")}[v]
    return cell(gx(j), gy(i), GW, GH, lab, st, 14, cls, d)


def headers(d=0.2):
    out = [bold(gx(j) + GW / 2, GY0 - 9, "“”" if j == 0 else PIECES[j - 1], 16, LW, cls="fade", d=d, code=True) for j in range(5)]
    out += [bold(GX0 - 16, gy(i) + GH / 2 + 5, "“”" if i == 0 else WORD[i - 1], 16, LW, cls="fade", d=d, code=True) for i in range(5)]
    out.append(txt(gx(2) + GW / 2, 18, "pieces in play", 13, MUT, cls="fade", d=d))
    out.append(txt(8, gy(2) + 10, "letters", 13, MUT, anchor="start", cls="fade", d=d))
    out.append(txt(8, gy(2) + 26, "in play", 13, MUT, anchor="start", cls="fade", d=d))
    return out


def blank_grid(d=0.25):
    return [gcell(i, j, "fade", d) for i in range(5) for j in range(5)]


def look(i, j, how, colour=LW):
    """Arrow into cell (i, j) from its left, upper or diagonal neighbour."""
    x, y = gx(j), gy(i)
    if how == "left":
        return arrow(x - 13, y + GH - 6, x + 9, y + GH - 6, colour, 3, 7)
    if how == "up":
        return arrow(x + GW - 7, y - 12, x + GW - 7, y + 9, colour, 3, 7)
    return arrow(x - 13, y - 11, x + 8, y + 7, colour, 3, 7)


def row_mark(i, t0, t1):
    return flash(f'<rect x="{GX0 - 28}" y="{gy(i) + 2}" width="24" height="{GH - 4}" rx="5" fill="none" stroke="{LIME}" stroke-width="2.5"/>', t0, t1)


# ---------- The key idea ----------
C = card("Answer each question once")
k_q, k_let, k_pc, k_five, k_cell, k_dp = at(C, "a question is just"), at(C, "how many letters"), at(C, "how many pieces"), at(C, "five by five"), at(C, "give each question"), at(C, "this is dynamic programming")
sv = headers(0.2)
for i in range(5):
    for j in range(5):
        sv.append(gcell(i, j, "fade", k_five + 0.05 * (i + j)))
sv.append(flash(f'<rect x="{GX0 - 28}" y="{gy(0) - 2}" width="24" height="{5 * (GH + GG)}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>', k_let, k_five))
sv.append(flash(f'<rect x="{gx(0) - 2}" y="{GY0 - 28}" width="{5 * (GW + GG)}" height="25" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>', k_pc, k_five))
sv.append(g("pop", k_cell, cell(gx(3), gy(2), GW, GH, "?", "hit", 16) + ring(gx(3), gy(2), GW, GH, LIME)))
sv.append(g("fade", k_cell + 0.2, bold(GX0 - 16, gy(2) + GH / 2 + 5, "r", 16, LIME, code=True) + bold(gx(3) + GW / 2, GY0 - 9, ".*", 16, LIME, code=True)))
sv.append(swap_text(180, 246, ["", "a question = two counts", "5 × 5 = 25 questions", "this cell: does x*t.* cover tr?"], [0.3, k_q, k_five, k_cell], fs=15))
sv.append(g("fade", k_dp, f'<rect x="40" y="260" width="280" height="30" rx="9" fill="{G}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 280, "dynamic programming, Part 24", 14, LIME)))
figs["SaveIt"] = "\n".join(sv)

# ---------- Bottom up: zoomed cells ----------
BW, BH = 70, 44


def big(x, y, v, tone=None):
    lab, st = {None: ("?", "panel"), True: ("yes", "hit"), False: ("no", "off")}[v]
    return cell(x, y, BW, BH, lab, st, 18)


C = card("A plain piece looks")
n_take, n_three, n_fits, n_rem, n_diag, n_yes = at(C, "take the plain e"), at(C, "with three letters"), at(C, "so it fits"), at(C, "remove both"), at(C, "the diagonal cell"), at(C, "so this cell is a yes")
n_two, n_r, n_not, n_no = at(C, "with only two"), at(C, "the last one is r"), at(C, "it does not fit"), at(C, "so the cell is a no")
assert (DP[2][3], DP[3][4], DP[1][3], DP[2][4]) == (Y, Y, Y, N)
pd = []
for k, (i, word, t0, t_l, t_diag, t_res, ok) in enumerate([(3, "tre", n_three, n_fits, n_rem, n_yes, True), (2, "tr", n_two, n_r, n_not, n_no, False)]):
    x0 = 8 + k * 176
    pd.append(g("fade", n_take if k == 0 else t0, panel(x0, 6, 168, 236)))
    pd.append(txt(x0 + 12, 28, "letters", 13, MUT, anchor="start", cls="fade", d=t0))
    for c, ch in enumerate(word):
        pd.append(g("fade", t0 + 0.1 * c, cell(x0 + 66 + c * 32, 12, 28, 26, ch, "on", 15)))
    pd.append(txt(x0 + 12, 62, "piece", 13, MUT, anchor="start", cls="fade", d=n_take if k == 0 else t0))
    pd.append(g("fade", n_take if k == 0 else t0, piece(x0 + 66 + (len(word) - 1) * 32, 46, 28, 26, "e", 15)))
    xl = x0 + 66 + (len(word) - 1) * 32
    pd.append(g("pop", t_l, f'<rect x="{xl - 4}" y="8" width="36" height="68" rx="8" fill="none" stroke="{LIME if ok else CORAL}" stroke-width="2.5"/>'))
    pd.append(g("fade", t_l + 0.2, bold(x0 + 84, 98, "e fits e ✓" if ok else "e is not r ✗", 14, LIME if ok else CORAL)))
    ax, ay = x0 + 12, 112
    cx_, cy_ = ax + BW + 6, ay + BH + 6
    lay = g("fade", t0 + 0.3, big(ax, ay, True) + big(cx_, cy_, None)
            + cell(cx_, ay, BW, BH, "", "panel") + cell(ax, cy_, BW, BH, "", "panel"))
    pd.append(lay)
    if ok:
        DA = (cx_ + 14, cy_ + 12, ax + BW - 12, ay + BH - 8)
        pd.append(g("fade", t_diag, arrow(*DA, G, 3, 8) + line(DA[0], DA[1], cx_ + 2, cy_ + 2, LW, 3)))
        pd.append(g("pop", n_diag, ring(ax, ay, BW, BH, LW, 3)))
    pd.append(g("pop", t_res, big(cx_, cy_, ok) + ring(cx_, cy_, BW, BH, LIME if ok else CORAL, 3)))
    if ok:
        pd.append(g("fade", t_res + 0.2, arrow(*DA, G, 3, 8)))
    pd.append(g("fade", t_res + 0.2, bold(x0 + 84, 230, "fits, and diagonal yes" if ok else "no fit: always no", 13, LIME if ok else CORAL)))
pd.append(caption("Plain: fits, and the diagonal is yes.", n_no + 0.6, y=274))
figs["PlainDiagonal"] = "\n".join(pd)

C = card("A starred piece looks")
z_left, z_none, z_up, z_keep, z_many, z_either, z_but, z_here, z_no = (at(C, "the cell to the left"), at(C, "means take none"), at(C, "the cell above"), at(C, "and keep the piece"),
                                                                 at(C, "that is how"), at(C, "if either one"), at(C, "but looking up"), at(C, "here x does not"), at(C, "so the cell is a no"))
assert (DP[2][2], DP[1][3], DP[2][3]) == (N, Y, Y) and (DP[1][0], DP[0][1], DP[1][1]) == (N, Y, N)
sl = [g("fade", 0.2, panel(8, 6, 344, 128) + bold(20, 28, "letters: tr", 13, MUT, anchor="start") + bold(20, 48, "piece: .*", 13, LIME, anchor="start"))]
ax, ay = 118, 28
cx_, cy_ = ax + BW + 6, ay + BH + 6
sl.append(g("fade", 0.3, big(cx_, ay, True) + big(ax, cy_, False) + big(cx_, cy_, None)))
sl.append(g("fade", z_left, ring(ax, cy_, BW, BH, LW, 3) + arrow(cx_ + 14, cy_ + BH - 9, ax + BW - 12, cy_ + BH - 9, LIME, 3, 8)))
sl.append(g("fade", z_none, bold(ax - 10, cy_ + 20, "take none,", 13, LW, anchor="end") + bold(ax - 10, cy_ + 37, "drop piece", 13, LW, anchor="end")))
sl.append(g("fade", z_up, ring(cx_, ay, BW, BH, LW, 3) + arrow(cx_ + BW - 9, cy_ + 12, cx_ + BW - 9, ay + BH - 9, G, 3, 8) + line(cx_ + BW - 9, cy_ + 12, cx_ + BW - 9, cy_ + 2, LW, 3)))
sl.append(g("fade", z_up + 0.5, bold(cx_ + BW + 8, ay + 18, "take r,", 13, LW, anchor="start")))
sl.append(g("fade", z_keep, bold(cx_ + BW + 8, ay + 36, "keep .*", 13, LIME, anchor="start")))
sl.append(g("pop", z_either + 0.6, big(cx_, cy_, True) + ring(cx_, cy_, BW, BH, LIME, 3)))
sl.append(g("fade", z_either + 0.8, arrow(cx_ + BW - 9, cy_ + 14, cx_ + BW - 9, ay + BH - 9, G, 3, 8)))
sl.append(g("fade", z_either + 0.9, bold(cx_ + BW + 8, cy_ + 28, "one yes", 13, LIME, anchor="start")))
ay2 = 156
cy2 = ay2 + BH + 6
sl.append(g("fade", z_but, panel(8, 142, 344, 120) + bold(20, 164, "letters: t", 13, MUT, anchor="start") + bold(20, 184, "piece: x*", 13, LIME, anchor="start")))
sl.append(g("fade", z_but + 0.2, big(cx_, ay2, True) + big(ax, cy2, False) + big(cx_, cy2, None)))
sl.append(g("fade", z_here, bold(cx_ + BW + 8, ay2 + 18, "x is not t", 13, CORAL, anchor="start") + line(cx_ + 10, ay2 + BH + 3, cx_ + BW - 10, ay2 + BH + 3, CORAL, 5)))
sl.append(g("fade", z_here + 0.4, bold(cx_ + BW + 8, ay2 + 36, "blocked ✗", 13, CORAL, anchor="start")))
sl.append(g("pop", z_no, big(cx_, cy2, False) + ring(cx_, cy2, BW, BH, CORAL, 3)))
sl.append(caption("Left, or above when the letter fits.", z_no + 0.5, y=286))
figs["StarLeftUp"] = "\n".join(sl)

# ---------- The walk ----------
C = card("Start with no letters")
g_no, g_x, g_copy, g_oth = at(C, "no letters and no"), at(C, "the x star can"), at(C, "copies that yes"), at(C, "the rest are no")
g_t, g_xno, g_tt, g_dg, g_dot, g_dcopy, g_last = (at(C, "in row t"), at(C, "x does not fit t"), at(C, "then t fits t"), at(C, "and the diagonal"),
                                                 at(C, "dot star takes none"), at(C, "copies the yes"), at(C, "the last e does"))
gs = headers(0.2) + blank_grid()


def yes_no(i, j, t):
    return g("pop", t, gcell(i, j, v=DP[i][j]))


def look_at(i, j, how, t0, t1):
    return flash(look(i, j, how), t0, t1)


gs.append(yes_no(0, 0, g_no + 0.5))
gs.append(yes_no(0, 1, g_copy + 0.2))
gs.append(look_at(0, 1, "left", g_copy, g_oth))
gs += [yes_no(0, j, g_oth + 0.2 + 0.3 * k) for k, j in enumerate((2, 3, 4))]
gs.append(yes_no(1, 0, g_t))
gs.append(yes_no(1, 1, at(C, "so x star is a no")))
gs.append(flash(line(gx(1) + 6, gy(1) - 2, gx(1) + GW - 6, gy(1) - 2, CORAL, 5), g_xno, g_tt))
gs.append(yes_no(1, 2, g_dg + 0.5))
gs.append(look_at(1, 2, "diag", g_dg, g_dot))
gs.append(yes_no(1, 3, g_dcopy + 0.2))
gs.append(look_at(1, 3, "left", g_dcopy, g_last))
gs.append(yes_no(1, 4, g_last + 0.5))
gs += [row_mark(0, g_no, g_t - 0.1), row_mark(1, g_t, g_last + 2)]
gs.append(readout_box(0.3, y=232, h=54))
gs.append(swap_text(180, 254, ["", "nothing covers nothing", "x* takes none: look left", "t, e need a letter, .* copies a no", "row t, piece x*", "row t, piece t", "row t, piece .*", "row t, piece e"],
                    [0.3, g_no, g_x, g_oth, g_t, g_tt, g_dot, g_last], fs=14))
gs.append(swap_text(180, 275, ["", "yes", "", "yes", "", "no", "", "x is not t, so no", "", "t fits t, diagonal yes: yes", "", "take none, left is yes: yes", "", "e is not t: no"],
                    [0.3, g_no + 0.5, g_x, g_copy + 0.2, g_oth, g_oth + 0.4, g_t, g_xno, g_tt, g_dg, g_dot, g_dcopy, g_last, g_last + 0.4], fs=14, fill=LIME))
figs["GridStart"] = "\n".join(gs)

C = card("The yes moves down")
h_r, h_rt, h_n, h_up, h_e, h_ed, h_last, h_ls, h_lf, h_ld, h_c = (at(C, "in row r"), at(C, "so it takes the r"), at(C, "in the next row"), at(C, "and takes the e"), at(C, "the plain e fits here"),
                                                  at(C, "and its diagonal is"), at(C, "in the last row"), at(C, "dot star is a yes"), at(C, "and the plain e fits"),
                                                  at(C, "fits the last e"), at(C, "so the corner"))
gf = headers(0.2) + blank_grid()
gf += [gcell(i, j, "fade", 0.25, DP[i][j]) for i in range(2) for j in range(5)]


def star_row(i, t_row, t_yes):
    out = [yes_no(i, j, t_row + 0.12 * j) for j in range(3)]
    out.append(yes_no(i, 3, t_yes))
    out.append(look_at(i, 3, "up", t_yes - 0.3, t_yes + 1.3))
    return out


gf += star_row(2, h_r, h_rt) + [yes_no(2, 4, h_rt + 0.9)]
gf += star_row(3, h_n, h_up) + [look_at(3, 4, "diag", h_ed, h_last), yes_no(3, 4, h_ed + 0.4)]
gf += star_row(4, h_last, h_ls + 0.4) + [look_at(4, 4, "diag", h_ld, h_c), yes_no(4, 4, h_ld + 0.5)]
gf.append(g("pop", h_c, ring(gx(4), gy(4), GW, GH, LW, 3.5)))
gf += [row_mark(2, h_r, h_n - 0.1), row_mark(3, h_n, h_last - 0.1), row_mark(4, h_last, h_c + 1)]
gf.append(readout_box(0.3, y=232, h=54))
gf.append(swap_text(180, 254, ["", "row r, piece .*", "row e, piece .*", "row e, piece e", "last row, piece .*", "last row, piece e", "does x*t.*e cover tree?"],
                    [0.3, h_r, h_n, h_e, h_last, h_lf, h_c], fs=14))
gf.append(swap_text(180, 275, ["", "above is yes: take r", "", "above is yes: take e", "", "e fits e, diagonal yes: yes", "", "above is yes: yes", "", "e fits e, diagonal yes: yes", "", "yes ✓"],
                    [0.3, at(C, "and finds a yes"), h_n, at(C, "it looks up again"), h_e, h_ed, h_last, h_ls, h_lf, h_ld, h_c, h_c + 0.3], fs=14, fill=LIME))
figs["GridFinish"] = "\n".join(gf)

# ---------- Read it back ----------
C = card("Walk back to see")
y_c, y_e, y_d, y_took, y_and, y_left, y_t, y_x, y_none = (at(C, "the corner came"), at(C, "so the plain e took"), at(C, "dot star came"), at(C, "so it took e"), at(C, "so it took e", 4),
                                                         at(C, "then it came"), at(C, "the t came"), at(C, "and x star came"), at(C, "so it took nothing"))
BACK = walk_back(WORD, PAT)
assert BACK == [(4, 4, "plain"), (3, 3, "take"), (2, 3, "take"), (1, 3, "none"), (1, 2, "plain"), (0, 1, "none")]
BT = [y_c + 0.8, y_d + 0.8, y_d + 1.6, y_left + 0.4, y_t + 0.5, y_x + 0.6]
wb = headers(0.2)
wb += [g("fade", 0.25, cell(gx(j), gy(i), GW, GH, "yes" if DP[i][j] else "no", "panel" if DP[i][j] else "off", 14)) for i in range(5) for j in range(5)]
wb.append(g("pop", y_c, gcell(4, 4, v=True)))
for (i, j, mv), t in zip(BACK, BT):
    pi, pj = {"plain": (i - 1, j - 1), "take": (i - 1, j), "none": (i, j - 1)}[mv]
    wb.append(g("pop", t + 0.2, gcell(pi, pj, v=True)))
for (i, j, mv), t in zip(BACK, BT):
    pi, pj = {"plain": (i - 1, j - 1), "take": (i - 1, j), "none": (i, j - 1)}[mv]
    if mv == "none":
        a_ = arrow(gx(j) + 9, gy(i) + GH - 6, gx(pj) + GW - 9, gy(pi) + GH - 6, G, 3, 7)
    elif mv == "take":
        a_ = arrow(gx(j) + GW - 6, gy(i) + 9, gx(pj) + GW - 6, gy(pi) + GH - 8, G, 3, 7)
    else:
        a_ = arrow(gx(j) + 10, gy(i) + 8, gx(pj) + GW - 9, gy(pi) + GH - 6, G, 3, 7)
    wb.append(g("fade", t, a_))
TOOK = [("x*", ["none"], [y_none]), ("t", ["t"], [y_t + 0.9]), (".*", ["r", "e"], [y_and + 0.3, y_took + 0.4]), ("e", ["e"], [y_e + 0.4])]
XT = [10, 92, 166, 270]
WT = [76, 68, 98, 72]
for (pc, took, ts), x, w in zip(TOOK, XT, WT):
    wb.append(g("fade", 0.4, f'<rect x="{x}" y="236" width="{w}" height="50" rx="9" fill="{P}"/>' + bold(x + w / 2, 254, pc, 15, LIME if "*" in pc else LW, code=True)))
    n = len(took)
    for q, (v, t) in enumerate(zip(took, ts)):
        if v == "none":
            wb.append(bold(x + w / 2, 277, "nothing", 13, MUT, cls="fade", d=t))
        else:
            wb.append(g("pop", t, cell(x + w / 2 - n * 15 + q * 30 + 2, 259, 26, 23, v, "hit", 15)))
figs["WalkBack"] = "\n".join(wb)

# ---------- The code: pieces ----------
C = card("First, glue each star")
u_read, u_star, u_else, u_safe = at(C, "read the pattern"), at(C, "a star joins"), at(C, "anything else"), at(C, "so there is always")
c1 = source_lines("split_pieces")
LH1, Y1 = 19, 4


def hl(first, last, t0, t1=None, y0=0, lh=17):
    y = y0 + 44 + first * lh - lh * 0.74
    return flash(f'<rect x="14" y="{y:g}" width="332" height="{(last - first + 1) * lh}" rx="4" fill="{MID}"/>', t0, t1)


def line_in(lines, text):
    hits = [i for i, (_, parts) in enumerate(lines) if text in "".join(t for t, _ in parts)]
    assert len(hits) == 1, (text, hits)
    return hits[0]


win = code_window(c1, y0=Y1, fs=14, lh=LH1)
marks = [hl(line_in(c1, "for ch"), line_in(c1, "for ch"), u_read, u_star - 0.05, Y1, LH1),
         hl(line_in(c1, "if ch"), line_in(c1, "+="), u_star, u_else - 0.05, Y1, LH1),
         hl(line_in(c1, "else"), line_in(c1, "append"), u_else, u_safe - 0.05, Y1, LH1)]
cp = win[:2] + marks + win[2:]
# the pattern is read one character at a time, and the pieces build up below
STEP_T = [u_read + 0.3, u_star + 0.2, u_else + 0.2, u_else + 0.9, u_else + 1.6, u_else + 2.3]
IX = [58 + k * 42 for k in range(6)]
cp.append(txt(16, 220, "read", 13, MUT, anchor="start", cls="fade", d=0.4))
cp += [g("fade", 0.4, cell(IX[k], 202, 36, 28, ch, "off", 16)) for k, ch in enumerate(PAT)]
cp += [g("fade", t, cell(IX[k], 202, 36, 28, ch, "on", 16)) for k, (ch, t) in enumerate(zip(PAT, STEP_T))]
cp.append(txt(16, 266, "pieces", 13, MUT, anchor="start", cls="fade", d=0.4))
OX = [70, 134, 198, 262]
n = -1
for ch, t in zip(PAT, STEP_T):
    if ch == "*":
        cp.append(g("fade", t + 0.2, piece(OX[n], 246, 54, 32, PIECES[n], 18)))
    else:
        n += 1
        cp.append(g("pop", t + 0.2, cell(OX[n], 246, 54, 32, ch, "on", 18)))
assert n == 3
figs["CodePieces"] = "\n".join(cp)

# ---------- The code: grid ----------
C = card("Then two loops")
o_one, o_fit, o_star, o_or, o_plain, o_last = at(C, "start with one yes"), at(C, "for each cell"), at(C, "a starred piece takes"), at(C, "or the cell above"), at(C, "a plain piece takes"), at(C, "the last cell")
c2 = source_lines("is_match")
LH2, Y2 = 14.6, 2
win = code_window(c2, y0=Y2, h=290, fs=12, lh=LH2)


def mark(a_, b_, t0, t1=None):
    return hl(line_in(c2, a_), line_in(c2, b_), t0, t1, Y2, LH2)


marks = [mark("dp[0][0]", "dp[0][0]", o_one, o_fit - 0.05), mark("ch = ", "fits = ", o_fit, o_star - 0.05),
         mark("if pieces", "none = ", o_star, o_or - 0.05), mark("more = ", "none or more", o_or, o_plain - 0.05),
         mark("else", "dp[i][j] = fits", o_plain, o_last - 0.05), mark("return", "return", o_last)]
figs["CodeGrid"] = "\n".join(win[:2] + marks + win[2:])

# ---------- Watch out: the top row ----------
C = card("The top row needs")
e_tempt, e_leave, e_but, e_skip, e_then, e_no, e_so = (at(C, "it is tempting"), at(C, "and leave the top"), at(C, "but a starred"), at(C, "skip that"), at(C, "then t has"),
                                                     at(C, "comes out as no"), at(C, "so start the loop"))
BUG = table(WORD, PAT, top_row=False)
assert BUG == [[Y, N, N, N, N]] + [[N] * 5] * 4
SW, SH, SG = 29, 24, 3


def small_grid(x0, tab, title, col, t_title, t_top, t_rest, t_corner):
    out = [bold(x0 + 2.5 * (SW + SG), 20, title, 14, col, cls="fade", d=t_title)]
    for j in range(1, 5):
        out.append(bold(x0 + j * (SW + SG) + SW / 2, 42, PIECES[j - 1], 14, LW, cls="fade", d=t_title, code=True))
    for i in range(5):
        for j in range(5):
            x, y = x0 + j * (SW + SG), 50 + i * (SH + SG)
            v = tab[i][j]
            t = t_top + 0.1 * j if i == 0 else t_corner if (i, j) == (4, 4) else t_rest + 0.12 * (i + j)
            out.append(g("fade", t_title, cell(x, y, SW, SH, "", "panel")))
            out.append(g("pop", t, cell(x, y, SW, SH, "Y" if v else "n", "hit" if v else "off", 14)))
    x, y = x0 + 4 * (SW + SG), 50 + 4 * (SH + SG)
    out.append(g("pop", t_corner + 0.1, ring(x, y, SW, SH, LIME if tab[4][4] else CORAL)))
    return out


tr = small_grid(10, BUG, "top row left as no", CORAL, e_tempt, e_leave, e_then, e_no)
tr += small_grid(192, DP, "top row filled", LIME, e_so, e_so + 0.4, e_so + 0.8, e_so + 1.9)
xb = 10 + (SW + SG)
tr.append(g("pop", e_skip, ring(xb, 50, SW, SH, CORAL, 3)))
tr.append(flash(arrow(xb + SW - 5, 50 + SH - 4, xb + SW + SG + 8, 50 + SH + SG + 8, CORAL, 3, 7), e_then))
tr.append(g("fade", e_no + 0.2, bold(90, 208, "tree: no ✗", 16, CORAL)))
tr.append(g("fade", e_so + 2.1, bold(272, 208, "tree: yes ✓", 16, LIME)))
tr.append(g("up", e_but, panel(8, 224, 344, 62) + bold(180, 248, "x* covers the empty word", 15, LW)))
tr.append(g("fade", e_so + 0.3, bold(180, 272, "for i in range(m + 1), not range(1, m + 1)", 13, LIME, code=True)))
figs["TopRow"] = "\n".join(tr)

# ---------- The cost ----------
C = card("Fifty million calls")
x_take, x_plain, x_save, x_grid, x_quick = at(C, "take twenty letters"), at(C, "plain recursion makes"), at(C, "save each answer"), at(C, "the grid fills"), at(C, "one quick look each")
MEMO = memo_calls("x" + "o" * 19, "o*" * 10)
assert MEMO == 391 and 21 * 11 == 231
cst = [bold(180, 20, "word: x and 19 o's, pattern: o* ten times", 14, LW, cls="fade", d=x_take),
       g("fade", x_take + 0.4, panel(8, 32, 344, 92))]
cst.append(bold(20, 54, "plain recursion", 14, MUT, anchor="start", cls="fade", d=x_plain))
cst.append(bold(340, 54, f"{FIFTY:,} calls", 14, CORAL, anchor="end", cls="fade", d=x_plain + 0.4))
cst.append(f'<rect class="grow" style="--d:{x_plain + 0.1:.2f}s" x="20" y="62" width="320" height="22" rx="3" fill="{CORAL}"/>')
cst.append(bold(20, 111, "the grid, same scale: too thin to see", 13, LIME, anchor="start", cls="fade", d=x_grid))
cst.append(g("fade", x_save, panel(8, 132, 344, 124) + bold(20, 153, "zoomed in, drawn to scale", 13, MUT, anchor="start")))
for lab, val, unit, col, y, t in [("saved answers", MEMO, "calls", LW, 166, x_save), ("the grid", 231, "cells", LIME, 210, x_grid)]:
    w = round(320 * val / MEMO)
    cst.append(bold(20, y + 11, lab, 14, MUT, anchor="start", cls="fade", d=t))
    cst.append(bold(340, y + 11, f"{val} {unit}", 14, col, anchor="end", cls="fade", d=t + 0.4))
    cst.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="20" y="{y + 18}" width="{w}" height="18" rx="3" fill="{col}"/>')
cst.append(caption("letters × pieces, one quick look each", x_quick, y=282))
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
