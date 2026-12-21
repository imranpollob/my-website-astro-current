"""Generate the lc-longest-common-subsequence short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-longest-common-subsequence/figures.py src/components/shorts/figures/lc-longest-common-subsequence
Walk timings come from public/shorts/lc-longest-common-subsequence/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (all_subsequences, is_subsequence, lcs_brute, lcs_memo, lcs_plain, lcs_rows,  # noqa: E402
                      longest_common_subsequence, memo_order, mismatch_calls, plain_calls, table)

OUT = sys.argv[1]
SLUG = "lc-longest-common-subsequence"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A, B = "ruble", "bluer"
DP = table(A, B)
assert DP == [[0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1], [0, 0, 0, 1, 1, 1], [0, 1, 1, 1, 1, 1], [0, 1, 2, 2, 2, 2], [0, 1, 2, 2, 3, 3]]
assert all(f(A, B) == 3 for f in (lcs_brute, lcs_plain, lcs_memo, longest_common_subsequence, lcs_rows))
CALLS = plain_calls(A, B)
assert sum(map(sum, CALLS)) == 150 and CALLS[4][3] == 2
MEMO_ORDER, MEMO_CALLS, _ = memo_order(A, B)
assert MEMO_CALLS == 38
assert len(all_subsequences(A)) == 32
assert len(str(mismatch_calls(1000, 1000))) == 601 and len(str(2 ** 1000)) == 302

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = os.environ.get("LCS_DRAFT", "/tmp/claude-1000/problems-lc-longest-common-subsequence/draft.yaml")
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


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers, knapsack and coin change templates) ----------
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


def line(x1, y1, x2, y2, color=LIME, w=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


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
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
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


# ---------- words as a row of letter cells ----------
LW_, LG, LH = 36, 4, 34          # letter cell width, gap, height
WX0 = (360 - (5 * (LW_ + LG) - LG)) / 2   # 82: five letters centred


def lx(k, x0=WX0, w=LW_, gap=LG):
    return x0 + k * (w + gap)


def lcx(k, x0=WX0, w=LW_, gap=LG):
    return lx(k, x0, w, gap) + w / 2


def word(w, y, states=None, x0=WX0, cw=LW_, gap=LG, h=LH, fs=17, cls="", d=None, first=0):
    """Letter cells for a word. states: dict index -> state (default 'on'). `first` shifts the start column."""
    states = states or {}
    return "".join(cell(lx(first + k, x0, cw, gap), y, cw, h, ch, states.get(k, "on"), fs, cls, None if d is None else d + 0.06 * k)
                   for k, ch in enumerate(w))


figs = {}

# ---------- Cover ----------
cv = [txt(180, 28, "two words", 13, MUT),
      word(A, 38, {2: "hit", 3: "hit", 4: "hit", 0: "off", 1: "off"}),
      word(B, 140, {0: "hit", 1: "hit", 3: "hit", 2: "off", 4: "off"})]
for k, (sa, sb) in enumerate([(2, 0), (3, 1), (4, 3)]):
    cv.append(g("fade", 0.4 + 0.25 * k, line(lcx(sa), 76, lcx(sb), 138, LIME, 3)))
cv.append(g("pop", 1.3, f'<rect x="104" y="188" width="152" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 215, "b  l  e", 20, LW, code=True)))
cv.append(caption("Longest shared: 3 letters", 1.5, y=262, fs=18))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: a subsequence skips letters ----------
C = card("A subsequence skips")
t_cross, t_keep, t_hold = at(C, "cross out"), at(C, "keep r b and e"), at(C, "the order holds")
t_bat, t_before = at(C, "but b u r"), at(C, "the u comes before")
sr = [word(A, 30, {}, d=0.1)]
# the crossed-out letters (u and l) turn dim
for k in (1, 3):
    sr.append(g("out", t_cross + 0.4 * (k > 1), cell(lx(k), 30, LW_, LH, A[k], "on", 17)))
    sr.append(g("fade", t_cross + 0.4 * (k > 1), cell(lx(k), 30, LW_, LH, A[k], "off", 17)
                + line(lx(k) + 4, 36, lx(k) + LW_ - 4, 58, CORAL, 2.5)))
sr.append(txt(16, 24, "ruble", 13, MUT, anchor="start", cls="fade", d=0.1))
for k, ch in zip((0, 2, 4), "rbe"):
    sr.append(g("fade", t_keep + 0.25 * (k // 2), line(lcx(k), 66, lcx(k), 90, LIME, 2.5)))
    sr.append(g("pop", t_keep + 0.25 * (k // 2), cell(lx(k), 92, LW_, 30, ch, "hit", 16)))
sr.append(bold(180, 146, "r b e: the order holds ✓", 15, LIME, cls="fade", d=t_hold, code=False))
sr.append(f'<line x1="14" y1="160" x2="346" y2="160" stroke="{MID}" stroke-width="2"/>')
sr.append(word(A, 172, {}, cls="fade", d=t_bat - 0.2))
for k, ch in zip((0, 1, 2), "bur"):
    src_k = A.index(ch)
    sr.append(g("fade", t_bat + 0.3 * k, line(lcx(k), 232, lcx(src_k), 208, CORAL, 2.5)))
    sr.append(g("pop", t_bat + 0.3 * k, cell(lx(k), 234, LW_, 30, ch, "bad", 16)))
sr.append(g("shake", t_before, bold(180, 286, "✗ the u comes before the b", 15, CORAL, cls="fade", d=t_before, code=False)))
figs["SubsequenceRule"] = "\n".join(sr)

# ---------- The problem: the shared run ----------
C = card("Find the longest subsequence")
t_two, t_ble, t_three = at(C, "take two words"), at(C, "b l and e appear"), at(C, "that is three")
t_at, t_first, t_ans = at(C, "r and u are in both"), at(C, "has the r first"), at(C, "the answer is three")
sh = [word(A, 30, {2: "hit", 3: "hit", 4: "hit"}, cls="fade", d=0.2), word(B, 150, {0: "hit", 1: "hit", 3: "hit"}, cls="fade", d=0.3)]
sh.append(txt(16, 24, "ruble", 13, MUT, anchor="start", cls="fade", d=0.2))
sh.append(txt(16, 204, "bluer", 13, MUT, anchor="start", cls="fade", d=0.3))
for k, (sa, sb) in enumerate([(2, 0), (3, 1), (4, 3)]):
    sh.append(g("fade", t_ble + 0.3 * k, line(lcx(sa), 66, lcx(sb), 148, LIME, 3)))
sh.append(g("pop", t_three, f'<rect x="262" y="96" width="78" height="30" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + bold(301, 117, "3 letters", 14, LIME)))
for ch in "ru":
    sa, sb = A.index(ch), B.index(ch)
    sh.append(g("fade", t_at + 0.3 * "ru".index(ch), line(lcx(sa), 66, lcx(sb), 148, CORAL, 2, "5 4")))
sh.append(g("shake", t_first, bold(180, 232, "✗ r then u in ruble, u then r in bluer", 13, CORAL, cls="fade", d=t_first, code=False)))
sh.append(caption("The answer is 3.", t_ans, y=274, fs=17))
figs["SharedRun"] = "\n".join(sh)

# ---------- The rules ----------
C = card("Up to a thousand")
rule_t = [at(C, "each word has"), at(C, "if the words share"), at(C, "each letter is kept"), at(C, "that number has")]
rules = [("1 to 1,000 letters in each word", "only lowercase a to z"),
         ("the words share nothing?", "the answer is 0"),
         ("each letter: kept or dropped", "so 2^1000 subsequences"),
         ("a number with over 300 digits", "far too many to try one by one")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, LW, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, CORAL if k == 3 else LIME, anchor="start", code=False)))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: both end in the same letter ----------
C = card("What if both words end")
lm_both, lm_cut, lm_share = at(C, "both end in e"), at(C, "cut that e"), at(C, "shares b and l")
lm_small, lm_add = at(C, "a smaller question"), at(C, "what does the e")
SHORT_W = "blue"
lmx = [txt(16, 24, "ruble", 13, MUT, anchor="start", cls="fade", d=0.1), txt(16, 104, "blue", 13, MUT, anchor="start", cls="fade", d=0.1),
       word(A[:4], 34, {}, cls="fade", d=0.1), word(SHORT_W[:3], 114, {}, x0=WX0, first=1, cls="fade", d=0.2)]
# the two e cells: lime while they match, gone after the cut
e_top, e_bot = cell(lx(4), 34, LW_, LH, "e", "hit", 17), cell(lx(4), 114, LW_, LH, "e", "hit", 17)
lmx.append(g("out", lm_cut, g("fade", 0.3, e_top + e_bot)))
lmx.append(g("out", lm_cut, g("fade", lm_both, line(lcx(4), 70, lcx(4), 112, LIME, 3))))
for k, (sa, sb) in enumerate([(2, 1), (3, 2)]):
    lmx.append(g("fade", lm_share + 0.3 * k, line(lcx(sa), 70, lcx(sb), 112, LIME, 3)))
ghost = "".join(f'<rect x="{lx(4)}" y="{y}" width="{LW_}" height="{LH}" rx="5" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>'
                + bold(lx(4) + LW_ / 2, y + 23, "?", 17, LIME, code=True) for y in (34, 114))
lmx.append(g("fade", lm_add, ghost + line(lcx(4), 70, lcx(4), 112, LIME, 2.5, "4 4")))
lmx.append(readout_box(0.3, y=176, h=82))
lmx.append(swap_text(180, 204, ["", "both end in e", "cut it: rubl and blu", "they share b and l"], [0.3, lm_both, lm_cut, lm_share], fs=15))
lmx.append(swap_text(180, 232, ["", "a smaller question: 2", "what does the e add back?"], [0.3, lm_small, lm_add], fs=15, fill=LIME))
lmx.append(caption("Same kind of question, smaller.", lm_add + 0.8, y=284))
figs["LastMatch"] = "\n".join(lmx)
assert longest_common_subsequence("rubl", "blu") == 2 and longest_common_subsequence(A, SHORT_W) == 3

# ---------- Think first: the last letters differ ----------
C = card("What if the last letters differ")
ld_last, ld_no, ld_one = at(C, "the last letters are"), at(C, "cannot be matched"), at(C, "at least one")
ld_e, ld_t, ld_each = at(C, "cut the e"), at(C, "cut the r"), at(C, "each cut")
ldx = [word(A, 22, {4: "bad"}, cls="fade", d=0.1), word(B, 66, {4: "bad"}, cls="fade", d=0.2)]
ldx.append(txt(16, 16, "ruble", 13, MUT, anchor="start", cls="fade", d=0.1))
ldx.append(g("pop", ld_last, ring(lx(4), 22, LW_, LH, CORAL) + ring(lx(4), 66, LW_, LH, CORAL)))
ldx.append(g("shake", ld_no, g("fade", ld_no, bold(lcx(4) + 36, 60, "≠", 22, CORAL))))
ldx.append(g("fade", ld_one, bold(180, 117, "one of them goes unused", 13, CORAL, code=False)))


def mini(w, x0, y, cw=26):
    return "".join(cell(x0 + k * (cw + 3), y, cw, 28, ch, "on", 15) for k, ch in enumerate(w))


for side, (t, title, wa, wb) in enumerate([(ld_e, "cut the e from ruble", A[:4], B), (ld_t, "cut the r from bluer", A, B[:4])]):
    x = 8 + 176 * side
    ldx.append(g("up", t, f'<rect x="{x}" y="128" width="168" height="120" rx="12" fill="{P}"/>'
                 + bold(x + 84, 152, title, 13, LIME, code=False) + mini(wa, x + 14, 164) + mini(wb, x + 14, 200)))
ldx.append(caption("Each cut is a smaller question.", ld_each, y=276))
figs["LastDiffer"] = "\n".join(ldx)
assert longest_common_subsequence("rubl", "bluer") == 2 and longest_common_subsequence("ruble", "blue") == 3

# ---------- The obvious way: try every subsequence ----------
C = card("Try every subsequence")
te_32, te_check = at(C, "thirty two"), at(C, "check each one")
te_t, te_ta, te_ble, te_none = at(C, "the letter r fits"), at(C, "the pair r and u"), at(C, "the letters b l e fit"), at(C, "nothing longer")
ROWS = [("r", te_t), ("ru", te_ta), ("ble", te_ble), ("rble", te_none), ("uble", te_none + 0.35), ("ruble", te_none + 0.7)]
tx = [bold(16, 26, "ruble has 32 subsequences", 14, LW, anchor="start", cls="fade", d=te_32 - 0.3, code=False),
      txt(16, 48, "does each fit inside bluer?", 13, MUT, anchor="start", cls="fade", d=te_check)]
best = 0
bests, btimes = ["0"], [0.3]
for k, (s_, t) in enumerate(ROWS):
    y = 62 + k * 30
    fits = is_subsequence(s_, B)
    col = LIME if fits else CORAL
    chips = "".join(cell(24 + i * 22, y, 20, 24, ch, "hit" if fits else "bad", 14) for i, ch in enumerate(s_))
    tx.append(g("up", t, chips + bold(176, y + 18, "fits ✓" if fits else "no ✗", 15, col, anchor="start", code=False)))
    if fits and len(s_) > best:
        best = len(s_)
        bests.append(str(best))
        btimes.append(t + 0.3)
assert best == 3 and [s_ for s_, _ in ROWS if is_subsequence(s_, B)] == ["r", "ble"]
tx.append(f'<rect class="fade" style="--d:.3s" x="250" y="62" width="96" height="86" rx="12" fill="{P}"/>')
tx.append(txt(298, 84, "longest so far", 12, MUT, cls="fade", d=0.3))
tx.append(swap_text(298, 128, bests, btimes, fs=36, fill=LW, final_fill=LIME))
tx.append(caption("Works, but 2 to the n is hopeless.", te_none + 1.4, y=274, color=CORAL))
figs["TryEvery"] = "\n".join(tx)

# ---------- The obvious way: compare the last letters, then shrink ----------
C = card("Compare the last letters")
pr_look, pr_match, pr_diff = at(C, "look at the last letter"), at(C, "if they match"), at(C, "if not solve")
pr_better, pr_empty = at(C, "keep the better"), at(C, "when a word is empty")
pr = [g("up", pr_match - 0.3, f'<rect x="8" y="10" width="344" height="76" rx="12" fill="{P}"/>'
        + bold(24, 34, "last letters match", 15, LIME, anchor="start", code=False)
        + bold(24, 58, "best(ruble, blue)", 14, LW, anchor="start", code=True)
        + bold(24, 78, "= 1 + best(rubl, blu)", 14, LIME, anchor="start", code=True))]
pr.append(g("fade", pr_match + 0.6, bold(344, 58, "cut both", 13, MUT, anchor="end", code=False)))
pr.append(g("up", pr_diff - 0.3, f'<rect x="8" y="96" width="344" height="100" rx="12" fill="{P}"/>'
            + bold(24, 120, "last letters differ", 15, CORAL, anchor="start", code=False)
            + bold(24, 144, "best(ruble, bluer)", 14, LW, anchor="start", code=True)))
pr.append(g("fade", pr_diff + 0.8, bold(24, 166, "= larger of best(rubl, bluer)", 14, LIME, anchor="start", code=True)
            + bold(24, 186, "     and best(ruble, blue)", 14, LIME, anchor="start", code=True)))
pr.append(g("fade", pr_better, ring(16, 152, 328, 40, LIME, 2)))
pr.append(g("up", pr_empty - 0.3, f'<rect x="8" y="206" width="344" height="52" rx="12" fill="{P}"/>'
            + bold(24, 238, "a word is empty: 0", 15, LW, anchor="start", code=False)))
pr.append(g("fade", pr_empty + 0.5, bold(344, 238, "nothing to share", 13, MUT, anchor="end", code=False)))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same questions again ----------
C = card("Worse, the same questions")
ct_a, ct_b = at(C, "ruble and bluer ask"), at(C, "or the r from bluer")
ct_both, ct_twice = at(C, "both lead to"), at(C, "that pair is asked twice")
ct_226, ct_thou = at(C, "five letters by five"), at(C, "with a thousand letters")
NODES = [((5, 5), 180, 34, None), ((4, 5), 100, 92, 0), ((5, 4), 260, 92, 0),
         ((3, 5), 40, 150, 1), ((4, 4), 120, 150, 1), ((4, 3), 280, 150, 2),
         ((3, 4), 90, 200, 4), ((4, 3), 160, 200, 4)]


def kids_of(i, j):
    return [(i - 1, j - 1)] if A[i - 1] == B[j - 1] else [(i - 1, j), (i, j - 1)]


for idx, (pair, x, y, par) in enumerate(NODES):
    ks = [n[0] for n in NODES if n[3] == idx]
    if ks:
        assert ks == kids_of(*pair), (pair, ks)
appear = {0: 0.3, 1: ct_a, 2: ct_b, 3: ct_a + 0.4, 4: ct_a + 0.7, 5: ct_b + 0.4, 6: ct_a + 1.1, 7: ct_a + 1.4}
ctr = [txt(344, 13, "(letters of ruble, letters of bluer)", 12, MUT, anchor="end", cls="fade", d=0.2)]
NW_, NH_ = 46, 26
for idx, (pair, x, y, par) in enumerate(NODES):
    if par is not None:
        px, py = NODES[par][1], NODES[par][2]
        ctr.append(g("fade", appear[idx], line(px, py + NH_ / 2, x, y - NH_ / 2, MUT, 1.8)))
    ctr.append(g("pop", appear[idx], f'<rect x="{x - NW_ / 2}" y="{y - NH_ / 2}" width="{NW_}" height="{NH_}" rx="10" fill="{LW}"/>'
                 + bold(x, y + 5, f"{pair[0]},{pair[1]}", 14, G, code=True)))
for k, (x, y) in enumerate([(280, 150), (160, 200)]):
    ctr.append(g("pop", ct_twice + 0.3 * k, f'<rect x="{x - NW_ / 2 - 3}" y="{y - NH_ / 2 - 3}" width="{NW_ + 6}" height="{NH_ + 6}" rx="12" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
ctr.append(readout_box(0.3, y=222, h=60))
ctr.append(swap_text(180, 246, ["", "4,3: rubl and blu, asked twice", "5 × 5 letters: 150 calls"], [0.3, ct_twice, ct_226], fs=15, fill=LW))
ctr.append(swap_text(180, 270, ["", "1000 × 1000, no matches: 600+ digits"], [0.3, ct_thou], fs=14, fill=CORAL))
figs["CallTree"] = "\n".join(ctr)

# ---------- The key idea: save each pair ----------
C = card("Save each pair")
ki_q, ki_36, ki_save, ki_cell, ki_dp = at(C, "a question is just"), at(C, "thirty six pairs"), at(C, "solve each pair once"), at(C, "one cell per pair"), at(C, "this is dynamic programming")
GW, GH, GG = 38, 28, 3
GX0, GY0 = 78, 58


def gx(j):
    return GX0 + j * (GW + GG)


def gy(i):
    return GY0 + i * (GH + GG)


def gcell(i, j, v="", state="panel", cls="", d=None, fs=15):
    return cell(gx(j), gy(i), GW, GH, v, state, fs, cls, d)


def headers(d=0.2, hot_i=None, hot_j=None, row_d=None):
    out = [txt(gx(j) + GW / 2, GY0 - 8, " " if j == 0 else B[j - 1], 15, LW, extra=' font-weight="600" class="code"', cls="fade", d=d) for j in range(6)]
    out += [txt(GX0 - 12, gy(i) + GH / 2 + 5, " " if i == 0 else A[i - 1], 15, LW, extra=' font-weight="600" class="code"', cls="fade", d=d) for i in range(6)]
    return out


sv = [bold(180, 18, "cell i, j: the best for the first i letters", 13, MUT, cls="fade", d=ki_q, code=False),
      bold(180, 36, "of ruble and the first j letters of bluer", 13, MUT, cls="fade", d=ki_q + 0.1, code=False)]
sv += headers(0.2)
sv += [gcell(i, j, "", "panel", "fade", 0.3 + 0.03 * (i + j)) for i in range(6) for j in range(6)]
sv.append(g("pop", ki_36, f'<rect x="{gx(0)}" y="{gy(0)}" width="{6 * (GW + GG) - GG}" height="{6 * (GH + GG) - GG}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
sv.append(g("pop", ki_cell, ring(gx(2), gy(3), GW, GH, LIME) + cell(gx(2), gy(3), GW, GH, "?", "hit", 15)))
sv.append(swap_text(180, 272, ["", "6 × 6 = 36 pairs, counting zero", "rub and bl: one cell, solved once"], [0.3, ki_36, ki_cell], fs=14))
sv.append(g("fade", ki_dp, f'<rect x="40" y="252" width="280" height="38" rx="10" fill="{G}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 276, "dynamic programming, Part 24", 14, LIME, code=False)))
figs["SaveIt"] = "\n".join(sv)

# ---------- A faster try: the memo, and why it goes too deep ----------
C = card("Asking from the corner")
cd_ask, cd_cut, cd_38 = at(C, "ask the full question"), at(C, "that cuts"), at(C, "thirty eight")
cd_deep, cd_limit, cd_crash, cd_loop = at(C, "two thousand deep"), at(C, "python's default limit"), at(C, "so it crashes"), at(C, "a loop that fills")
BAR1, BAR2 = 100, round(100 * 38 / 150)
cdp = [txt(16, 24, "calls for 5 × 5 letters", 13, MUT, anchor="start", cls="fade", d=cd_cut - 0.2),
       f'<rect class="grow" style="--d:{cd_cut:.2f}s" x="16" y="34" width="{BAR1}" height="22" rx="4" fill="{CORAL}"/>',
       bold(22, 51, "150", 14, INK, anchor="start", cls="fade", d=cd_cut + 0.5, code=True),
       f'<rect class="grow" style="--d:{cd_38:.2f}s" x="16" y="64" width="{BAR2}" height="22" rx="4" fill="{LIME}"/>',
       bold(16 + BAR2 + 6, 81, "38 when saved", 13, LIME, anchor="start", cls="fade", d=cd_38 + 0.4, code=False)]
FRAMES = 11
LIMIT_Y = 120
labels = ["best(1000,1000)", "best(999,1000)", "best(998,1000)", "best(997,1000)"] + ["..."] * (FRAMES - 4)
for k in range(FRAMES):
    y = 252 - 16 - k * 18
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = cd_deep + (cd_limit - cd_deep) * k / FRAMES
    body = (f'<rect x="196" y="{y}" width="148" height="16" rx="3" fill="{fill}"/>'
            + txt(270, y + 12.5, labels[k], 12, ink, extra=' font-weight="600" class="code"'))
    cdp.append(g("up", t, body))
cdp.append(g("fade", cd_limit, line(186, LIMIT_Y, 352, LIMIT_Y, CORAL, 2.5, "6 4")))
cdp.append(bold(182, LIMIT_Y - 6, "limit 1,000", 13, CORAL, anchor="end", cls="fade", d=cd_limit, code=False))
cdp.append(txt(16, 150, "a thousand letters", 13, MUT, anchor="start", cls="fade", d=cd_deep))
cdp.append(txt(16, 168, "each: the calls chain", 13, MUT, anchor="start", cls="fade", d=cd_deep))
cdp.append(bold(16, 194, "2,000 deep", 16, CORAL, anchor="start", cls="fade", d=cd_deep + 0.4, code=False))
cdp.append(g("pop", cd_crash, g("shake", cd_crash + 0.3, f'<rect x="30" y="258" width="150" height="30" rx="9" fill="{CORAL}"/>' + bold(105, 278, "RecursionError", 14, INK, code=True))))
cdp.append(g("fade", cd_loop, bold(16, 226, "fill with a loop", 14, LIME, anchor="start", code=False)))
cdp.append(g("fade", cd_loop + 0.3, bold(16, 244, "instead ✓", 14, LIME, anchor="start", code=False)))
figs["CornerDeep"] = "\n".join(cdp)

# ---------- Bottom up: three neighbours ----------
C = card("Each cell reads")
tn_zero, tn_every, tn_match = at(C, "the first row"), at(C, "every other cell"), at(C, "if they match")
tn_plus, tn_not, tn_larger = at(C, "plus one"), at(C, "if not take"), at(C, "the larger of")
BW, BH = 50, 38


def block(x0, y0, diag, up, left, cur, cur_state="hit", d=None):
    cs = [cell(x0, y0, BW, BH, diag, "on", 18), cell(x0 + BW + 4, y0, BW, BH, up, "on", 18),
          cell(x0, y0 + BH + 4, BW, BH, left, "on", 18), cell(x0 + BW + 4, y0 + BH + 4, BW, BH, cur, cur_state, 18)]
    return cs


nb = []
nb.append(g("fade", tn_zero, bold(180, 27, "first row and column: 0, an empty word", 13, MUT, code=False)))
# match case: cell (e, e) = (5, 3): diag 2, up 2, left 2, cur 3
mx0, my0 = 22, 68
nb.append(g("fade", tn_match, bold(mx0 + BW + 2, 56, "e matches e", 14, LIME, code=False)))
nb.append(g("up", tn_match + 0.2, "".join(block(mx0, my0, DP[4][3], DP[4][4], DP[5][3], "", "panel"))))
nb.append(g("fade", tn_plus - 0.4, arrow(mx0 + BW - 6, my0 + BH - 4, mx0 + BW + 12, my0 + BH + 14, LIME, 3, 7)))
nb.append(g("pop", tn_plus, cell(mx0 + BW + 4, my0 + BH + 4, BW, BH, DP[5][4], "hit", 18)))
nb.append(g("fade", tn_plus, ring(mx0, my0, BW, BH, LIME, 2.5)))
nb.append(g("fade", tn_plus, bold(mx0 - 4, my0 + BH * 2 + 26, "diagonal + 1", 14, LIME, anchor="start", code=False)))
# mismatch case: cell (e, a) = (5, 4): diag 2, up 2, left 3, cur 3
dx0, dy0 = 202, 68
nb.append(g("fade", tn_not, bold(dx0 + BW + 2, 56, "e differs from r", 14, CORAL, code=False)))
nb.append(g("up", tn_not + 0.2, "".join(block(dx0, dy0, DP[4][4], DP[4][5], DP[5][4], "", "panel"))))
nb.append(g("fade", tn_larger, ring(dx0 + BW + 4, dy0, BW, BH, MUT, 2.5) + ring(dx0, dy0 + BH + 4, BW, BH, LIME, 2.5)))
nb.append(g("fade", tn_larger, arrow(dx0 + BW - 4, dy0 + BH + 4 + BH / 2, dx0 + BW + 8, dy0 + BH + 4 + BH / 2 + 4, LIME, 3, 7)))
nb.append(g("pop", tn_larger + 0.5, cell(dx0 + BW + 4, dy0 + BH + 4, BW, BH, DP[5][5], "hit", 18)))
nb.append(g("fade", tn_larger + 0.2, bold(dx0 - 4, dy0 + BH * 2 + 26, "larger of up, left", 14, LIME, anchor="start", code=False)))
nb.append(readout_box(0.3, y=214, h=58))
nb.append(swap_text(180, 240, ["", "empty word shares nothing: 0", "compare one letter from each word", "2 + 1 = 3", "up 2, left 3: take 3"],
                    [0.3, tn_zero, tn_every, tn_plus, tn_larger + 0.5], fs=14))
figs["ThreeNeighbours"] = "\n".join(nb)

# ---------- The walk: fill the grid row by row ----------
C = card("Fill the grid row")
w_zero = at(C, "zeros fill")
w_start = [at(C, "in row r"), at(C, "in row u"), at(C, "row b matches"), at(C, "row l matches"), at(C, "row e matches")]
w_match_t = [at(C, "so it holds one"), at(C, "also one"), at(C, "at the first cell"), at(C, "one plus one makes two"), at(C, "two plus one makes three")]
w_corner = at(C, "the corner holds three")
MATCH_COL = [B.index(A[i]) + 1 for i in range(5)]
assert MATCH_COL == [5, 3, 1, 2, 4]
gw = [txt(GX0 + 3 * (GW + GG) - GG / 2, 20, "bluer", 13, MUT, cls="fade", d=0.2),
      txt(26, 156, "ruble", 13, MUT, cls="fade", d=0.2)]
gw += headers(0.2)
gw += [gcell(i, j, "", "panel", "fade", 0.25) for i in range(6) for j in range(6)]
for k in range(6):
    gw.append(g("pop", w_zero + 0.1 * k, gcell(0, k, 0, "off")))
    if k:
        gw.append(g("pop", w_zero + 0.1 * k, gcell(k, 0, 0, "off")))
read_vals, read_times = ["", "first row and column: 0"], [0.3, w_zero]
for i in range(1, 6):
    jm = MATCH_COL[i - 1]
    s0 = w_start[i - 1]
    s1 = w_start[i] if i < 5 else w_corner
    m = w_match_t[i - 1]
    before = list(range(1, jm))
    after = list(range(jm + 1, 6))
    for n, j in enumerate(before):
        t = s0 + 0.35 + (m - s0 - 0.5) * (n + 1) / (len(before) + 1) if len(before) else s0
        gw.append(g("pop", t, gcell(i, j, DP[i][j], "on")))
    gw.append(g("pop", m, gcell(i, jm, DP[i][jm], "hit")))
    gw.append(g("fade", m - 0.3, arrow(gx(jm - 1) + GW / 2 + 5, gy(i - 1) + GH / 2 + 4, gx(jm) + 8, gy(i) + 6, LIME, 2.5, 6)))
    gw[-1] = g("out", m + 1.1, gw[-1])
    for n, j in enumerate(after):
        t = m + 0.45 + (s1 - m - 0.9) * n / max(1, len(after) - 1) if len(after) > 1 else m + 0.5
        gw.append(g("pop", t, gcell(i, j, DP[i][j], "on")))
    gw.append(flash(f'<rect x="{GX0 - 24}" y="{gy(i) + 2}" width="20" height="{GH - 4}" rx="5" fill="none" stroke="{LIME}" stroke-width="2.5"/>', s0, s1 - 0.1))
    read_vals += [f"row {A[i - 1]}: compare with each letter", f"{A[i - 1]} = {A[i - 1]}: {DP[i - 1][jm - 1]} + 1 = {DP[i][jm]}"]
    read_times += [s0, m]
read_vals.append("the corner holds 3")
read_times.append(w_corner)
gw.append(swap_text(180, 276, read_vals, read_times, fs=15, final_fill=LIME))
gw.append(g("pop", w_corner, ring(gx(5), gy(5), GW, GH, LIME, 3)))
figs["GridWalk"] = "\n".join(gw)

# ---------- Why it works ----------
C = card("A matching last letter")
sf_say, sf_stop, sf_add = at(C, "say both words"), at(C, "an answer that stops"), at(C, "can add them")
sf_long, sf_take, sf_diff, sf_better = at(C, "so a longest answer"), at(C, "taking the match"), at(C, "when the last letters differ"), at(C, "the better smaller")
sfx = [txt(16, 18, "ruble", 13, MUT, anchor="start", cls="fade", d=sf_say), txt(16, 78, "blue", 13, MUT, anchor="start", cls="fade", d=sf_say),
       word(A, 24, {2: "hit", 3: "hit"}, cls="fade", d=sf_say), word("blue", 84, {0: "hit", 1: "hit"}, first=1, cls="fade", d=sf_say + 0.2)]
for k, (sa, sb) in enumerate([(2, 1), (3, 2)]):
    sfx.append(g("fade", sf_stop + 0.3 * k, line(lcx(sa), 60, lcx(sb), 82, LIME, 3)))
sfx.append(g("fade", sf_add, line(lcx(4), 60, lcx(4), 82, LIME, 3) + ring(lx(4), 24, LW_, LH, LIME) + ring(lx(4), 84, LW_, LH, LIME)))
sfx.append(g("pop", sf_add + 0.3, bold(lcx(4) + 24, 76, "+1", 16, LIME, anchor="start", code=True)))
sfx.append(swap_text(180, 148, ["", "an answer that stops early: 2", "add the two e letters: 3", "so taking the match loses nothing"], [0.3, sf_stop, sf_add, sf_take], fs=14, fill=LIME))
sfx.append(f'<line x1="14" y1="160" x2="346" y2="160" stroke="{MID}" stroke-width="2"/>')
sfx.append(g("up", sf_diff, f'<rect x="8" y="172" width="344" height="100" rx="12" fill="{P}"/>'
             + bold(180, 196, "last letters differ: one is unused", 14, CORAL, code=False)))
for k, (lab, v) in enumerate([("cut one word", 2), ("cut the other", 3)]):
    x = 24 + k * 164
    sfx.append(g("up", sf_diff + 0.4 + 0.25 * k, f'<rect x="{x}" y="212" width="140" height="48" rx="10" fill="{G}"/>'
                 + bold(x + 70, 232, lab, 13, MUT, code=False) + bold(x + 70, 252, f"best: {v}", 15, LW, code=True)))
sfx.append(g("pop", sf_better, ring(188, 212, 140, 48, LIME, 3)))
figs["SafeToTake"] = "\n".join(sfx)

# ---------- The code ----------
code_lines = source_lines("longest_common_subsequence")
figs["Code"] = code_window(code_lines, y0=8, fs=12, lh=21, hl=(7, 9)) + "\n" + caption("ruble and bluer: returns 3", 2.6, y=288, color=MUT, fs=14)
assert longest_common_subsequence(A, B) == 3

# ---------- Watch out: off by one ----------
C = card("Cell i looks")
ob_grid, ob_cell, ob_b, ob_l, ob_use = at(C, "the grid has"), at(C, "so cell i and j"), at(C, "b from ruble"), at(C, "l from bluer"), at(C, "use i and j")
OW, OG = 36, 4
OX0 = 104


def ox(i):
    return OX0 + i * (OW + OG)


def strip(w, y0, name, hot_i, d):
    out = [txt(16, y0 + 18, name, 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=d),
           txt(16, y0 + 78, "letter index", 12, MUT, anchor="start", cls="fade", d=d)]
    for i in range(6):
        out.append(cell(ox(i), y0, OW, 26, i, "panel", 15, "fade", d + 0.05 * i))
    out.append(f'<rect class="fade" style="--d:{d + 0.1:.2f}s" x="{ox(0)}" y="{y0 + 32}" width="{OW}" height="26" rx="5" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 3"/>')
    out.append(txt(ox(0) + OW / 2, y0 + 49, "empty", 12, MUT, cls="fade", d=d + 0.1))
    for k, ch in enumerate(w):
        out.append(cell(ox(k + 1), y0 + 32, OW, 26, ch, "on", 15, "fade", d + 0.1 + 0.05 * k))
        out.append(txt(ox(k + 1) + OW / 2, y0 + 78, str(k), 13, MUT, extra=' font-weight="600" class="code"', cls="fade", d=d + 0.1))
    return out


ob = strip(A, 18, "ruble", 3, ob_grid) + strip(B, 118, "bluer", 2, ob_grid + 0.2)
ob.append(g("pop", ob_cell, ring(ox(3), 18, OW, 26, LIME) + ring(ox(2), 118, OW, 26, LIME)))
ob.append(g("pop", ob_b, cell(ox(3), 50, OW, 26, "b", "hit", 15)))
ob.append(g("pop", ob_l, cell(ox(2), 150, OW, 26, "l", "hit", 15)))
ob.append(g("pop", ob_use, ring(ox(4), 50, OW, 26, CORAL) + ring(ox(3), 150, OW, 26, CORAL)))
ob.append(readout_box(0.3, y=212, h=66))
ob.append(swap_text(180, 238, ["", "cell 3, 2: b from ruble, l from bluer", "wrong: cell 3, 2 reads l and u"], [0.3, ob_cell, ob_use], fs=14, fill=LW, final_fill=CORAL))
ob.append(swap_text(180, 262, ["", "letter 3 - 1 = 2, letter 2 - 1 = 1", "off by one: a slipped letter"], [0.3, ob_b, ob_use], fs=14, fill=LIME, final_fill=CORAL))
figs["OffByOne"] = "\n".join(ob)

# ---------- The cost ----------
C = card("From a number")
cs_try, cs_plain, cs_grid = at(C, "trying every subsequence"), at(C, "plain recursion makes"), at(C, "the grid fills")
cs_lim, cs_row = at(C, "at a thousand letters"), at(C, "keeping only the row")
bars = [("try every subsequence", 32, "32 checks", CORAL, cs_try), ("plain recursion", 150, "150 calls", CORAL, cs_plain), ("the grid", 25, "25 cells", LIME, cs_grid)]
cst = [txt(180, 20, "work for ruble and bluer, drawn to scale", 13, MUT, cls="fade", d=0.2)]
for k, (lab, v, val, col, t) in enumerate(bars):
    y = 34 + k * 46
    w = max(3, round(220 * v / 150))
    cst.append(txt(16, y + 12, lab, 13, MUT, anchor="start", cls="fade", d=t))
    cst.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 18}" width="{w}" height="18" rx="3" fill="{col}"/>')
    cst.append(bold(16 + w + 8, y + 32, val, 14, col, anchor="start", cls="fade", d=t + 0.5, code=False))
cst.append(g("up", cs_lim, f'<rect x="8" y="176" width="344" height="94" rx="12" fill="{P}"/>'
             + bold(24, 198, "at 1,000 letters each:", 14, LW, anchor="start", code=False)
             + bold(24, 220, "every subsequence: 300+ digits", 14, CORAL, anchor="start", code=False)
             + bold(24, 240, "plain recursion: 600+ digits", 14, CORAL, anchor="start", code=False)
             + bold(24, 260, "the grid: 1,000,000 cells ✓", 14, LIME, anchor="start", code=False)))
cst.append(caption("Keep one row: two rows of 1,001 cells.", cs_row, y=288, fs=14))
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
