"""Generate the lc-generate-parentheses short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-generate-parentheses/figures.py src/components/shorts/figures/lc-generate-parentheses
Walk timings come from public/shorts/lc-generate-parentheses/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import itertools, json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (calls, generate_parenthesis, generate_parenthesis_brute,  # noqa: E402
                      generate_parenthesis_wrong_rule, is_valid, trace)

OUT = sys.argv[1]
SLUG = "lc-generate-parentheses"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

FIVE = generate_parenthesis(3)
TWO = generate_parenthesis(2)
assert FIVE == ["((()))", "(()())", "(())()", "()(())", "()()()"]
assert TWO == ["(())", "()()"] and sorted(generate_parenthesis_brute(2)) == TWO
COUNTS = [len(generate_parenthesis(n)) for n in range(1, 9)]
assert COUNTS == [1, 2, 5, 14, 42, 132, 429, 1430]
ALL4 = ["".join(p) for p in itertools.product("()", repeat=4)]
ALL6 = ["".join(p) for p in itertools.product("()", repeat=6)]
assert len(ALL4) == 16 and len(ALL6) == 64 and sum(s[0] == ")" for s in ALL6) == 32
assert sum(s[0] == "(" and not is_valid(s) for s in ALL6) == 27    # "27 fail later"
assert sum(s.startswith("())") for s in ALL6) == 8                   # "8 finished strings never built"
BUILT8, VALID8, PARTIAL8 = 2 ** 16, COUNTS[7], calls(8)
assert (BUILT8, VALID8, PARTIAL8) == (65_536, 1_430, 6_917)
WRONG = generate_parenthesis_wrong_rule(3)
assert len(WRONG) == 20 and sum(not is_valid(s) for s in WRONG) == 15
EV = trace(3)
assert calls(3) == 22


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
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and combination-sum templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


STATE = {"on": (LW, G), "close": (MUT, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = STATE[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.34:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def br(x, y, ch, w=30, h=32, fs=19, state=None, cls="", d=None):
    """A bracket tile: openers lime-white, closers muted, unless a state is given."""
    return cell(x, y, w, h, ch, state or ("on" if ch == "(" else "close"), fs, cls, d)


def brow(x0, y, s, w=30, h=32, gap=4, fs=19, state=None, cls="", ts=None):
    return "".join(br(x0 + i * (w + gap), y, ch, w, h, fs, state, cls, ts[i] if ts else None) for i, ch in enumerate(s))


def fill_slot(x, y, ch, w, h, fs, state=None, cls="", d=None):
    """A bracket tile that covers its dashed slot completely."""
    return br(x - 1, y - 1, ch, w + 2, h + 2, fs, state, cls, d)


def dropped(x, y, ch, w, h, fs, state, d):
    """A tile that drops in at d and is hidden before it (drop alone shows from the start)."""
    return g("fade", d, fill_slot(x, y, ch, w, h, fs, state, "drop", d))


def slot(x, y, w, h, label="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    t = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + 6:g}" text-anchor="middle" class="code" font-size="17" fill="{MUT}">{label}</text>'
         if label else "")
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>{t}</g>'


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
    """Shown from t_in (with cls); a negative t_in means already there. Gone at t_out."""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'


def under(x1, x2, y, depth, col=LIME, d=0.0):
    """A link under two tiles that belong together."""
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y:g} Q{(x1 + x2) / 2:g} {y + 2 * depth:g} {x2:g} {y:g}" '
            f'fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>')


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
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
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


def place_lines():
    """The inner place function of generate_parenthesis, as it is in solution.py."""
    src = SRC.split("\n")
    i0 = next(i for i, l in enumerate(src) if l.startswith("def generate_parenthesis("))
    start = next(i for i in range(i0, len(src)) if src[i].strip().startswith("def place("))
    body = [src[start]]
    for l in src[start + 1:]:
        if not l.strip():
            break
        body.append(l)
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip()) - 4) // 4, colour_line(l)) for l in body]


figs = {}

# ---------- Cover ----------
cv = [panel(100, 12, 160, 36, LIME, rx=12), bold(180, 36, "3 pairs", 18, LW)]
for r, s in enumerate(FIVE):
    y = 60 + 38 * r
    cv.append(g("up", 0.2 + 0.18 * r, brow(80, y, s)))
cv.append(caption("Five ways to match them.", 1.4, y=276, fs=17))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: two pairs ----------
C = card("Write every valid string")
p_two = at(C, "two of each")
p_match = at(C, "every pair matches")
p_just = at(C, "just two")
p_in = at(C, "one pair sits inside")
p_side = at(C, "side by side")
tp = [txt(180, 18, "2 pairs: 2 openers, 2 closers", 13, MUT, cls="fade", d=0.2)]
for i, ch in enumerate("(())"):
    tp.append(br(89 + 48 * i, 28, ch, 38, 36, 22, cls="pop", d=(p_two + 0.12 * i)))
tp.append(line(16, 80, 344, 80, MID, 2))
TX = [24 + 46 * i for i in range(4)]
for row_i, (s, t, y, arcs, words) in enumerate([
        ("(())", p_in, 100, [(0, 3, 17), (1, 2, 7)], ["one inside", "the other"]),
        ("()()", p_side, 196, [(0, 1, 11), (2, 3, 11)], ["side", "by side"])]):
    for i, ch in enumerate(s):
        tp.append(br(TX[i], y, ch, 40, 36, 22, cls="pop", d=(t - 0.5 if row_i == 0 else t - 0.6) + 0.1 * i))
    for k, (a, b, depth) in enumerate(arcs):
        tp.append(under(TX[a] + 20, TX[b] + 20, y + 40, depth, LIME, t + 0.25 * k))
    for k, w in enumerate(words):
        tp.append(bold(280, y + 16 + 19 * k, w, 15, LIME, cls="fade", d=t + 0.2))
tp.append(caption("Exactly two strings.", p_side + 0.9, y=282))
figs["TheProblem"] = "\n".join(tp)

# ---------- The problem: the count ----------
C = card("Valid means nothing")
c_read = at(C, "read from left to right")
c_open = at(C, "an opener adds one")
c_close = at(C, "a closing bracket takes one away")
c_never = at(C, "count must never go")
c_below = at(C, "below zero")
c_end = at(C, "and it must end")
tc = []


def count_row(y, s, t_tiles, t_counts, verdict, t_v, good):
    out = [g("fade", t_tiles, panel(10, y - 6, 340, 72, None, P, rx=10))]
    k = 0
    bad_at = None
    for i, ch in enumerate(s):
        out.append(br(22 + 44 * i, y, ch, 38, 32, 20, cls="pop", d=t_tiles + 0.1 * i))
        k += 1 if ch == "(" else -1
        if i < len(t_counts):
            col = CORAL if k < 0 or (not good and i == len(s) - 1 and k != 0) else (LIME if good and i == len(s) - 1 else LW)
            out.append(bold(41 + 44 * i, y + 56, str(k), 17, col, cls="pop", d=t_counts[i], code=True))
    col = LIME if good else CORAL
    body = "".join(bold(273, y + 24 + 20 * j, v, 15, col) for j, v in enumerate(verdict))
    out.append(g("pop", t_v, body))
    return "".join(out)


ta = [c_open, c_open + 0.45, c_close, c_close + 0.55]
tc.append(count_row(16, "(())", c_read, ta, ["✓ valid", "ends at 0"], ta[-1] + 0.45, True))
tb = [c_never, c_never + 0.45, c_below]
tc.append(count_row(106, "())(", c_never - 0.5, tb, ["✗ went", "below 0"], c_below + 0.4, False))
te = [c_end + 0.35 * i for i in range(4)]
tc.append(count_row(196, "(()(", c_end - 0.3, te, ["✗ ends at 1,", "not 0"], te[-1] + 0.4, False))
tc.append(txt(20, 284, "number = openers still waiting", 13, MUT, anchor="start", cls="fade", d=c_open))
figs["TheCount"] = "\n".join(tc)

# ---------- The rules ----------
C = card("Up to eight pairs")
r_range = at(C, "between one and eight")
r_one = at(C, "one pair gives")
r_three = at(C, "three pairs give")
r_eight = at(C, "eight pairs give")
r_grow = at(C, "answer itself grows")
ru = [txt(180, 22, "valid strings for each number of pairs", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
BASE, TALL = 226, 166
when = {0: r_one, 2: r_three, 7: r_eight}
other = {1: r_one + 0.6, 3: r_eight - 0.9, 4: r_eight - 0.7, 5: r_eight - 0.5, 6: r_eight - 0.3}
ru.append(line(12, BASE, 348, BASE, MUT, 1.5))
for i, v in enumerate(COUNTS):
    x = 16 + 42 * i
    h = max(2, TALL * v / COUNTS[-1])
    t = when.get(i, other.get(i))
    col = LIME if i in when else MUT
    ru.append(g("up", t, f'<rect x="{x}" y="{BASE - h:.1f}" width="34" height="{h:.1f}" rx="{min(3, h / 2):g}" fill="{col}"/>'
                + bold(x + 17, BASE - h - 7, f"{v:,}", 13, col)))
    ru.append(bold(x + 17, BASE + 18, str(i + 1), 14, LW, cls="fade", d=r_range + 0.08 * i))
ru.append(txt(180, 262, "pairs", 13, MUT, cls="fade", d=r_range))
ru.append(caption("Every one of them must be returned.", r_grow, y=284, fs=14))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: a bad start ----------
C = card("Can a bad start")
b_three = at(C, "three pairs to place")
b_closer = at(C, "starts with a closing")
b_five = at(C, "five more brackets")
b_any = at(C, "is there any way")
SX = [21 + 54 * i for i in range(6)]
bs = [txt(180, 26, "3 pairs, one bracket written", 13, MUT, cls="fade", d=b_three)]
for i in range(6):
    bs.append(slot(SX[i], 44, 48, 52, "?" if i else "", cls="fade", d=b_three + 0.08 * i))
bs.append(dropped(SX[0], 44, ")", 48, 52, 30, "bad", b_closer))
bs.append(txt(180, 144, "still to place", 14, MUT, cls="fade", d=b_five))
for i, ch in enumerate("((())"):
    bs.append(br(63 + 48 * i, 158, ch, 42, 40, 24, cls="pop", d=b_five + 0.2 + 0.15 * i))
bs.append(g("pop", b_any, panel(48, 226, 264, 46, LIME, rx=12) + bold(180, 255, "can any order fix it?", 17, LIME)))
figs["BadStart"] = "\n".join(bs)

# ---------- The obvious way: all 16 ----------
C = card("Write every string, then")
e_spot = at(C, "each spot holds")
e_four = at(C, "for two pairs")
e_build = at(C, "build them all")
e_check = at(C, "run the counting check")
e_only = at(C, "only two pass")
es = [txt(180, 18, "all 16 strings of 4 brackets", 13, MUT, cls="fade", d=e_spot)]
step_in = max(0.05, (e_build + 0.6 - e_four) / 16)
step_chk = max(0.05, (e_only - 0.1 - e_check) / 16)
for i, s in enumerate(ALL4):
    x, y = 11 + 86 * (i % 4), 30 + 56 * (i // 4)
    es.append(g("pop", e_four + step_in * i, panel(x, y, 80, 46, None, LW, rx=8) + bold(x + 40, y + 29, s, 17, G, code=True)))
    ok = is_valid(s)
    fill, ink, mark = (LIME, G, "✓") if ok else (CORAL, INK, "✗")
    es.append(g("fade", e_check + step_chk * i, panel(x, y, 80, 46, None, fill, rx=8) + bold(x + 40, y + 22, s, 17, ink, code=True)
                + bold(x + 40, y + 40, mark, 13, ink)))
es.append(caption("16 built, 2 kept.", e_only + 0.3, y=278, fs=17))
figs["EveryString"] = "\n".join(es)

# ---------- The cost: waste ----------
C = card("Half of all strings")
w_all = at(C, "sixty four strings")
w_five = at(C, "only five pass")
w_32 = at(C, "thirty two of them")
w_thrown = at(C, "thrown away")
w_eight = at(C, "with eight pairs")
w_keep = at(C, "to keep")
ws_ = []
starts_open = [s for s in ALL6 if s[0] == "("]
starts_close = [s for s in ALL6 if s[0] == ")"]
ordered = starts_open + starts_close
assert len(starts_open) == len(starts_close) == 32
for i, s in enumerate(ordered):
    x, y = 14 + 22 * (i % 8), 12 + 22 * (i // 8)
    ws_.append(g("fade", w_all + 0.012 * i, f'<rect x="{x}" y="{y}" width="19" height="19" rx="4" fill="{LW}"/>'))
    if is_valid(s):
        ws_.append(g("pop", w_five + 0.06 * FIVE.index(s), f'<rect x="{x}" y="{y}" width="19" height="19" rx="4" fill="{LIME}"/>' + bold(x + 9.5, y + 14.5, "✓", 13, G)))
    elif s[0] == ")":
        ws_.append(g("fade", w_32 + 0.02 * (i - 32), f'<rect x="{x}" y="{y}" width="19" height="19" rx="4" fill="{CORAL}"/>'))
    else:
        ws_.append(g("fade", w_thrown, f'<rect x="{x}" y="{y}" width="19" height="19" rx="4" fill="{MID}" stroke="{MUT}" stroke-width="1"/>'))
ws_.append(bold(206, 30, "3 pairs: 64", 16, LW, anchor="start", cls="fade", d=w_all))
for y, col, t, l1, l2, stroke in [(52, LIME, w_five, "5 pass", "", ""), (138, CORAL, w_32, "32 start with )", "doomed at once", ""),
                                  (86, MID, w_thrown, "27 fail later", "", f' stroke="{MUT}" stroke-width="1"')]:
    body = f'<rect x="206" y="{y}" width="16" height="16" rx="4" fill="{col}"{stroke}/>' + bold(230, y + 13, l1, 14, LW, anchor="start")
    if l2:
        body += txt(230, y + 31, l2, 13, CORAL, anchor="start")
    ws_.append(g("fade", t, body))
ws_.append(txt(16, 210, "8 pairs, strings built", 13, MUT, anchor="start", cls="fade", d=w_eight))
ws_.append(f'<rect class="grow" style="--d:{w_eight + 0.2:.2f}s" x="16" y="216" width="328" height="20" rx="5" fill="{CORAL}"/>')
ws_.append(bold(180, 231, f"{BUILT8:,}", 14, INK, cls="fade", d=w_eight + 1.0))
ws_.append(txt(16, 260, "strings kept", 13, MUT, anchor="start", cls="fade", d=w_keep))
ws_.append(f'<rect class="grow" style="--d:{w_keep + 0.1:.2f}s" x="16" y="266" width="{328 * VALID8 / BUILT8:.1f}" height="20" rx="2" fill="{LIME}"/>')
ws_.append(bold(34, 281, f"{VALID8:,}", 14, LIME, anchor="start", cls="fade", d=w_keep + 0.5))
figs["Waste"] = "\n".join(ws_)

# ---------- The key idea: check early ----------
C = card("Check while you write")
k_one = at(C, "add one bracket at a time")
k_break = at(C, "if a bracket would break")
k_not = at(C, "do not write it")
k_follow = at(C, "nothing that would follow")
k_pat = at(C, "this is the backtracking pattern")
CX = [16 + 39 * i for i in range(6)]
ce = [txt(16, 20, "before: check the finished string", 13, MUT, anchor="start", cls="fade", d=0.3)]
ce.append(g("fade", 0.4, brow(16, 30, "())(()", w=34, gap=5)))
ce.append(g("pop", 1.0, bold(302, 52, "✗ at end", 16, CORAL)))
ce.append(txt(16, 92, "now: check each bracket", 13, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=k_one - 0.2))
for i in range(6):
    ce.append(slot(CX[i], 102, 34, 36, cls="fade", d=k_one - 0.2))
ce.append(fill_slot(CX[0], 102, "(", 34, 36, 19, cls="pop", d=k_one))
ce.append(fill_slot(CX[1], 102, ")", 34, 36, 19, cls="pop", d=k_one + 0.7))
ce.append(life(g("shake", k_break + 0.7, fill_slot(CX[2], 102, ")", 34, 36, 19, state="bad")), k_break, k_not + 0.4, "pop"))
ce.append(g("pop", k_not, bold(302, 126, "✗ at once", 16, CORAL)))
for i in range(3, 6):
    ce.append(g("fade", k_follow + 0.12 * (i - 3), f'<rect x="{CX[i]}" y="102" width="34" height="36" rx="5" fill="{MID}"/>'
                + bold(CX[i] + 17, 126, "✗", 15, MUT)))
ce.append(bold(16, 164, "8 finished strings never built", 14, CORAL, anchor="start", cls="fade", d=k_follow + 0.5))
ce.append(g("pop", k_pat, panel(40, 190, 280, 78, LIME, rx=14) + bold(180, 224, "backtracking", 22, LIME)
           + bold(180, 250, "Coding Patterns, part 18", 14, LW)))
figs["CheckEarly"] = "\n".join(ce)

# ---------- The key idea: two counts ----------
C = card("Two counts decide")
t_count = at(C, "count the openers and closers")
t_op = at(C, "you may add an opener")
t_left = at(C, "while you have one left")
t_cl = at(C, "you may add a closing")
t_wait = at(C, "is still waiting")
t_few = at(C, "that means fewer closers")
QX = [48 + 45 * i for i in range(6)]
tr = [txt(180, 20, "3 pairs, written so far", 13, MUT, cls="fade", d=0.2)]
for i in range(6):
    tr.append(slot(QX[i], 30, 39, 40))
tr.append(fill_slot(QX[0], 30, "(", 39, 40, 22))
tr.append(life(fill_slot(QX[1], 30, "(", 39, 40, 22), -1, t_few - 0.05))
tr.append(life(fill_slot(QX[2], 30, ")", 39, 40, 22), -1, t_few - 0.05))
tr.append(g("fade", t_few + 0.25, fill_slot(QX[1], 30, ")", 39, 40, 22)))
for x, label, a, b in [(96, "openers", "2 of 3", "1 of 3"), (264, "closers", "1 of 3", "1 of 3")]:
    tr.append(txt(x, 94, label + " written", 13, MUT, cls="fade", d=t_count))
    tr.append(life(bold(x, 118, a, 20, LW), t_count + 0.2, t_few - 0.05))
    tr.append(g("fade", t_few + 0.25, bold(x, 118, b, 20, LW)))


def button(x, label):
    return f'<rect x="{x}" y="134" width="146" height="44" rx="10" fill="{MID}"/>' + bold(x + 73, 162, label, 17, MUT, code=True)


def lit(x, label, fill, ink):
    return f'<rect x="{x}" y="134" width="146" height="44" rx="10" fill="{fill}"/>' + bold(x + 73, 162, label, 17, ink, code=True)


tr.append(button(23, "add ("))
tr.append(button(191, "add )"))
tr.append(g("pop", t_left, lit(23, "add (  ✓", LIME, G)))
tr.append(life(lit(191, "add )  ✓", LIME, G), t_wait, t_few - 0.05, "pop"))
tr.append(g("pop", t_few + 0.6, lit(191, "add )  ✗", CORAL, INK)))
tr.append(life(bold(264, 198, "1 opener waiting", 13, LIME), t_wait, t_few - 0.05))
tr.append(g("fade", t_few + 0.6, bold(264, 198, "none waiting", 13, CORAL)))
tr.append(life(bold(96, 198, "1 opener left", 13, LIME), t_left, t_few - 0.05))
tr.append(g("fade", t_few + 0.6, bold(96, 198, "2 openers left", 13, LIME)))
tr.append(panel(12, 214, 336, 72, None, P, rx=12, cls="fade", d=t_op))
tr.append(bold(28, 242, "add (  if opened < n", 15, LIME, anchor="start", cls="fade", d=t_op, code=True))
tr.append(bold(28, 270, "add )  if closed < opened", 15, LIME, anchor="start", cls="fade", d=t_cl, code=True))
figs["TwoRules"] = "\n".join(tr)

# ---------- Why it works ----------
C = card("Every allowed string")
n_add = at(C, "openers left over")
n_wait = at(C, "each waiting opener")
n_never = at(C, "never reach a dead end")
n_every = at(C, "every valid string obeys")
n_missed = at(C, "none is missed")
NX = [48 + 45 * i for i in range(6)]
nd = [txt(180, 18, "allowed so far", 13, MUT, cls="fade", d=0.2)]
for i in range(6):
    nd.append(slot(NX[i], 28, 39, 38))
for i, ch in enumerate("()("):
    nd.append(fill_slot(NX[i], 28, ch, 39, 38, 22))
nd.append(dropped(NX[3], 28, "(", 39, 38, 22, "hit", n_add + 0.4))
nd.append(dropped(NX[4], 28, ")", 39, 38, 22, "hit", n_wait + 0.2))
nd.append(under(NX[3] + 19, NX[4] + 19, 70, 8, LIME, n_wait + 0.5))
nd.append(dropped(NX[5], 28, ")", 39, 38, 22, "hit", n_wait + 0.9))
nd.append(under(NX[2] + 19, NX[5] + 19, 70, 20, LIME, n_wait + 1.2))
nd.append(g("pop", n_never, bold(180, 122, "✓ always a way to finish", 17, LIME)))
nd.append(line(16, 140, 344, 140, MID, 2))
nd.append(txt(180, 164, "any valid string, read left to right", 13, MUT, cls="fade", d=n_every))
op = cl = 0
for i, ch in enumerate("(())()"):
    op += ch == "("
    cl += ch == ")"
    assert cl <= op <= 3
    nd.append(br(NX[i] + 34, 174, ch, 36, 32, 19, cls="pop", d=n_every + 0.18 * i))
    nd.append(bold(NX[i] + 52, 228, str(op), 15, LW, cls="fade", d=n_every + 0.18 * i + 0.15, code=True))
    nd.append(bold(NX[i] + 52, 250, str(cl), 15, MUT, cls="fade", d=n_every + 0.18 * i + 0.15, code=True))
nd.append(txt(12, 228, "opened", 13, LW, anchor="start", cls="fade", d=n_every))
nd.append(txt(12, 250, "closed", 13, MUT, anchor="start", cls="fade", d=n_every))
nd.append(caption("So the rules can build it.", n_missed, y=282))
figs["NoDeadEnd"] = "\n".join(nd)

# ---------- The walk: the tree of partial strings ----------
NODES = [""] + [p for k, p, _, _ in EV if k == "place"]
assert len(NODES) == 22 and len(set(NODES)) == 22
XPOS = {}


def xpos(p):
    if p not in XPOS:
        kids = [q for q in NODES if len(q) == len(p) + 1 and q.startswith(p)]
        XPOS[p] = 36 + 72 * FIVE.index(p) if not kids else sum(map(xpos, kids)) / len(kids)
    return XPOS[p]


def pos(p):
    return xpos(p), 14 + 27 * len(p)


def node(p, fill=None):
    x, y = pos(p)
    fill = fill or (LW if p[-1] == "(" else MUT)
    return (f'<circle cx="{x:g}" cy="{y}" r="11" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 5}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">{p[-1]}</text>')


def walk_card(card_evs, times, before=(), caps=()):
    """card_evs happen at `times`; `before` are the events of earlier walk cards."""
    evs = [(e, -1) for e in before] + list(zip(card_evs, times))
    born, lit_in, lit_out, found = {}, {}, {}, {}
    path, changes = "", []
    for (kind, p, o, c), t in evs:
        if kind == "place":
            born[p], lit_in[p] = t, t
            path = p
        elif kind == "undo":
            lit_out[path] = t
            path = p
        else:
            found[p] = t
        changes.append((t, path, o, c))
    out = []
    for p, t in born.items():
        (px, py), (x, y) = pos(p[:-1]), pos(p)
        out.append(life(line(px, py, x, y, MID, 3), t))
        out.append(life(line(px, py, x, y, MUT, 1.5), t))
    for p, t in born.items():
        (px, py), (x, y) = pos(p[:-1]), pos(p)
        if p in lit_out and lit_out[p] < 0:
            continue
        on = line(px, py, x, y, LIME, 5, "draw", t) if t >= 0 else line(px, py, x, y, LIME, 5)
        out.append(on if p not in lit_out else g("out", lit_out[p], on))
    rx, ry = pos("")
    out.append(f'<rect x="{rx - 22:g}" y="{ry - 10}" width="44" height="21" rx="10" fill="{LW}"/>' + bold(rx, ry + 5, "start", 12, G))
    for p, t in born.items():
        out.append(life(node(p), t, None, "pop"))
    for p, t in found.items():
        x, y = pos(p)
        out.append(life(node(p, LIME), t, None, "pop"))
        out.append(life(bold(x, 204, p, 13, LIME, code=True), t, None, "pop"))
    # the string being built, and its two counts
    out.append(panel(8, 214, 344, 46, None, P, rx=10))
    start = [c for c in changes if c[0] < 0]
    now = start[-1] if start else (-1, "", 0, 0)
    later = [c for c in changes if c[0] >= 0]
    for i in range(6):
        x = 18 + 30 * i
        out.append(slot(x, 223, 26, 28))
        shown, since = (now[1][i] if len(now[1]) > i else ""), -1
        for t, s, _, _ in later:
            ch = s[i] if len(s) > i else ""
            if ch != shown:
                if shown:
                    out.append(life(fill_slot(x, 223, shown, 26, 28, 17), since, t))
                shown, since = ch, t
        if shown:
            out.append(life(fill_slot(x, 223, shown, 26, 28, 17), since))
    for x, label, k in [(232, "opened", 2), (306, "closed", 3)]:
        out.append(txt(x, 232, label, 12, MUT))
        shown, since = str(now[k]), -1
        for c in later:
            if str(c[k]) != shown:
                out.append(life(bold(x, 253, shown, 18, LW, code=True), since, c[0]))
                shown, since = str(c[k]), c[0] + 0.05
        out.append(life(bold(x, 253, shown, 18, LW, code=True), since))
    for k, (t, s, col) in enumerate(caps):
        el = caption(s, t, y=282, color=col)
        if k + 1 < len(caps):
            el = g("out", caps[k + 1][0] - 0.3, el)
        out.append(el)
    return "\n".join(out)


def spread(t0, t1, n):
    """n times from t0 to t1, at least 0.18 s apart."""
    step = max(0.18, (t1 - t0) / max(1, n - 1))
    return [t0 + step * i for i in range(n)]


def upto(found_string):
    return next(i for i, e in enumerate(EV) if e[0] == "found" and e[1] == found_string) + 1


E1, E2, E3 = EV[:upto("((()))")], EV[upto("((()))"):upto("(())()")], EV[upto("(())()"):]


def check_times(evs, times):
    assert len(evs) == len(times), (len(evs), len(times), [e[:2] for e in evs], times)
    for a, b, e in zip(times, times[1:], evs[1:]):
        assert b - a >= 0.15, (e[:2], a, b)
    return times


C = card("First, open as far")
f_open = [at(C, "add an opener", 2), at(C, "a second", 1), at(C, "a third", 1)]
f_none = at(C, "no openers are left")
f_close = [at(C, "add them one two three", w) for w in (2, 3, 4)]
f_found = at(C, "first answer")
T1 = check_times(E1, f_open + f_close + [f_found])
figs["WalkFirst"] = walk_card(E1, T1, caps=[(f_none, "no openers left: only close", MUT), (f_found, "answer 1 saved", LIME)])

C = card("Then step back")
s_undo = spread(at(C, "take brackets back"), at(C, "openers remain"), 4)
s_a = [at(C, "try a closing", 2), at(C, "add the last opener", 3), at(C, "then two closers", 1), at(C, "then two closers", 2), at(C, "second answer")]
s_undo2 = spread(at(C, "step back to three"), at(C, "three brackets", 1), 3)
s_b = [at(C, "closing bracket again"), at(C, "then an opener", 2), at(C, "one more closing", 2), at(C, "the third", 1)]
s_b[-1] = max(s_b[-1], s_b[-2] + 0.3)
T2 = check_times(E2, s_undo + s_a + s_undo2 + s_b)
figs["WalkInside"] = walk_card(E2, T2, before=E1, caps=[(s_undo[0], "undo, back to two openers", MUT), (s_a[0], "now try a closer", LW), (s_a[-1], "answer 2 saved", LIME),
                                                        (s_undo2[0], "undo again", MUT), (s_b[0], "a closer instead", LW), (s_b[-1], "answer 3 saved", LIME)])

C = card("Last, try closing")
l_undo = spread(at(C, "keep only the first"), at(C, "only the first opener", 3), 5)
l_a = [at(C, "close it"), at(C, "open again"), at(C, "one more opener", 2), at(C, "two closers", 0), at(C, "two closers", 1), at(C, "fourth answer")]
l_undo2 = spread(at(C, "step back"), at(C, "step back", 1) + 0.2, 3)
l_b = [at(C, "a closing bracket instead", 1), at(C, "then one last pair"), at(C, "one last pair", 2), at(C, "the fifth", 1)]
l_b[-1] = max(l_b[-1], l_b[-2] + 0.3)
l_end = spread(at(C, "nothing is left"), at(C, "left to try", 2), 6)
T3 = check_times(E3, l_undo + l_a + l_undo2 + l_b + l_end)
figs["WalkSide"] = walk_card(E3, T3, before=E1 + E2, caps=[(l_undo[0], "undo, back to one opener", MUT), (l_a[0], "close right away", LW), (l_a[-1], "answer 4 saved", LIME),
                                                           (l_undo2[0], "undo again", MUT), (l_b[0], "a closer instead", LW), (l_b[-1], "answer 5 saved", LIME),
                                                           (l_end[-1], "done: all 5 strings", LIME)])

# ---------- The code ----------
C = card("Choose, explore")
PL = place_lines()
assert len(PL) == 12, len(PL)
c_full = at(C, "when all closers")
c_op = at(C, "if an opener is left")
c_cl = at(C, "if closers are behind")
LH, Y0 = 19, 8
cd = [code_window(PL, y0=Y0, lh=LH, d0=0.2)]


def hl(i0, i1, t, t_out=None):
    y = Y0 + 44 + i0 * LH - 14
    body = f'<rect x="14" y="{y}" width="332" height="{(i1 - i0 + 1) * LH - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(body, t, t_out)


cd.append(hl(1, 3, c_full, c_op - 0.1))
cd.append(hl(4, 7, c_op, c_cl - 0.1))
cd.append(hl(8, 11, c_cl))
cd.append(caption("start with place(0, 0)", 1.6, y=287, color=MUT, fs=14))
figs["Code"] = "\n".join(cd)

# ---------- Watch out ----------
C = card("Compare closers")
v_only = at(C, "if you only check")
v_before = at(C, "close before it opens")
v_twenty = at(C, "twenty strings")
v_15 = at(C, "fifteen are wrong")
v_need = at(C, "a closing bracket needs")
wr = [panel(8, 8, 344, 34, CORAL, rx=10, cls="fade", d=v_only - 0.2),
      bold(180, 30, "if closed < n:", 15, CORAL, cls="fade", d=v_only, code=True)]
for i, s in enumerate(WRONG):
    x, y = 11 + 86 * (i % 4), 50 + 36 * (i // 4)
    wr.append(g("pop", v_before + 0.05 * i, panel(x, y, 80, 30, None, LW, rx=6) + bold(x + 40, y + 21, s, 14, G, code=True)))
    if is_valid(s):
        wr.append(g("fade", v_15, panel(x, y, 80, 30, None, LIME, rx=6) + bold(x + 40, y + 21, s, 14, G, code=True)))
    else:
        wr.append(g("fade", v_15 + 0.05 * i, panel(x, y, 80, 30, None, CORAL, rx=6) + bold(x + 40, y + 21, s, 14, INK, code=True)))
wr.append(bold(180, 246, "20 returned, only 5 valid", 15, LW, cls="fade", d=v_15 + 0.9))
wr.append(g("up", v_need, panel(8, 256, 344, 34, LIME, rx=10) + bold(180, 278, "if closed < opened:", 15, LIME, code=True)))
figs["WrongRule"] = "\n".join(wr)

# ---------- The cost ----------
C = card("No finished string")
z_first = at(C, "the first way builds")
z_new = at(C, "the new way finishes")
z_part = at(C, "passes through")


def bw(v):
    return round(328 * v / BUILT8, 1)


cs = [txt(180, 22, "eight pairs, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 56, "first way: finished strings", 13, LW, anchor="start", cls="fade", d=z_first),
      f'<rect class="grow" style="--d:{z_first + 0.1:.2f}s" x="16" y="64" width="328" height="28" rx="5" fill="{CORAL}"/>',
      bold(180, 84, f"{BUILT8:,}", 16, INK, cls="fade", d=z_first + 0.8),
      txt(16, 128, "new way: finished strings", 13, LW, anchor="start", cls="fade", d=z_new),
      f'<rect class="grow" style="--d:{z_new + 0.1:.2f}s" x="16" y="136" width="{bw(VALID8)}" height="28" rx="2" fill="{LIME}"/>',
      bold(34, 156, f"{VALID8:,}, all valid", 16, LIME, anchor="start", cls="fade", d=z_new + 0.5),
      txt(16, 200, "new way: partial strings on the way", 13, MUT, anchor="start", cls="fade", d=z_part),
      f'<rect class="grow" style="--d:{z_part + 0.1:.2f}s" x="16" y="208" width="{bw(PARTIAL8)}" height="28" rx="4" fill="{MUT}"/>',
      bold(62, 228, f"{PARTIAL8:,}", 16, LW, anchor="start", cls="fade", d=z_part + 0.5),
      caption("No finished string is thrown away.", z_part + 1.4, y=274)]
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
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
for s_ in ("if closed < n:", "if closed < opened:", "if opened < n:", "place(0, 0)"):
    assert s_ in SRC, s_
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
