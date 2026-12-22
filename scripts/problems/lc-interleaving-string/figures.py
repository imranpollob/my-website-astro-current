"""Generate the lc-interleaving-string short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-interleaving-string/figures.py src/components/shorts/figures/lc-interleaving-string
Walk timings come from public/shorts/lc-interleaving-string/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys
from itertools import combinations

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (interleave_brute, interleave_plain, is_interleave, plain_calls, plain_trace,  # noqa: E402
                      reach_table, row_history, same_letter_calls)

OUT = sys.argv[1]
SLUG = "lc-interleaving-string"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A, B, T = "dog", "door", "dodorog"
BAD = "dgodoor"
SRC_OF = [1, 1, 0, 1, 1, 0, 0]     # which word gave each target letter on the found route: 0 dog, 1 door
YES = reach_table(A, B, T)
assert interleave_brute(A, B, T) and interleave_plain(A, B, T) and is_interleave(A, B, T)
assert not is_interleave(A, B, BAD) and not interleave_brute(A, B, BAD)
assert plain_calls(A, B, T) == 13 and (len(A) + 1) * (len(B) + 1) == 20
assert same_letter_calls(3) == 49
assert len(str(same_letter_calls(100))) == 60 and len(str(math.comb(200, 100))) == 59
_got = ["", ""]
for ch, s in zip(T, SRC_OF):
    _got[s] += ch
assert _got == [A, B]

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = f"/tmp/claude-1000/problems-{SLUG}/draft.yaml"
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


# ---------- helpers (from the two-pointers and LCS templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def attr(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    """state: a = a letter of the first word, b = a letter of the second word, and the rest."""
    fill, ink, stroke = {"a": (LW, G, None), "b": (P, LIME, LIME), "on": (LW, G, None), "off": (MID, MUT, None),
                         "hit": (LIME, G, None), "bad": (CORAL, INK, None), "panel": (P, LW, MID),
                         "want": (P, MUT, MID)}[state]
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    dash = ' stroke-dasharray="4 3"' if state == "want" else ""
    return (f'<g{attr(cls, d)}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{s}{dash}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    w = len(s) * fs * 0.55
    left = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
    assert left >= 2 and left + w <= 358, (s, x, fs)
    return f'<text{attr(cls, d)} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def caption(text, d, y=284, color=LIME, fs=15):
    return bold(180, y, text, fs, color, cls="fade", d=d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def span(body, t_in, t_out=None):
    """Show body from t_in (fading in) until t_out."""
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=False):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        assert last or times[k + 1] > t, (values, times)
        f = final_fill if (last and final_fill) else fill
        el = bold(x, y, v, fs, f, anchor, "fade", t, code)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def line(x1, y1, x2, y2, color=LIME, w=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="8" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def panel(x, y, w, h, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="12" fill="{P}"{s}/>'


# ---------- words and target as rows of letter cells ----------
CW, CG, CH = 38, 4, 34


def rowx(n, k, w=CW, gap=CG, cx=180):
    """Left edge of cell k in a centred row of n cells."""
    return cx - (n * (w + gap) - gap) / 2 + k * (w + gap)


def word(s, y, state, x0, w=CW, gap=CG, h=CH, fs=17, cls="", d=None):
    return "".join(cell(x0 + k * (w + gap), y, w, h, ch, state, fs, cls, None if d is None else d + 0.05 * k)
                   for k, ch in enumerate(s))


def target(y, srcs, w=CW, gap=CG, h=CH, fs=17, cls="", d=None, s=T):
    """The target string; srcs[k] is 0, 1 or None (not coloured)."""
    out = []
    for k, ch in enumerate(s):
        st = "want" if srcs is None or srcs[k] is None else "ab"[srcs[k]]
        out.append(cell(rowx(len(s), k, w, gap), y, w, h, ch, st, fs, cls, None if d is None else d + 0.05 * k))
    return "".join(out)


figs = {}

# ---------- Cover ----------
cv = [bold(40, 40, "dog", 16, LW, anchor="start", code=True), word(A, 18, "a", 108),
      bold(40, 92, "door", 16, LIME, anchor="start", code=True), word(B, 70, "b", 108)]
cv.append(g("fade", 0.5, arrow(180, 114, 180, 150, LIME, 3, 9)))
for k, ch in enumerate(T):
    cv.append(g("pop", 0.7 + 0.12 * k, cell(rowx(7, k), 160, CW, CH, ch, "ab"[SRC_OF[k]], 17)))
cv.append(g("pop", 1.7, f'<rect x="78" y="218" width="204" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 244, "a weave: yes ✓", 18, LIME)))
figs["Cover"] = "\n".join(cv)


# ---------- The walk layout shared by the problem card and the two search cards ----------
WY = {0: 24, 1: 78}          # y of the dog row and the door row
TY = 168                     # y of the target row
WX = 100                     # left edge of both word rows


def cx_word(i):
    return WX + i * (CW + CG)


def base_rows(d=0.1):
    return [bold(30, WY[0] + 22, "dog", 16, LW, anchor="start", cls="fade", d=d, code=True),
            word(A, WY[0], "a", WX, cls="fade", d=d),
            bold(30, WY[1] + 22, "door", 16, LIME, anchor="start", cls="fade", d=d, code=True),
            word(B, WY[1], "b", WX, cls="fade", d=d),
            bold(16, TY - 10, "target", 13, MUT, anchor="start", cls="fade", d=d)]


def fly(src, i, k, t, t_out=None):
    """Letter i of word src flies down into target place k at time t."""
    x, y = rowx(7, k), TY
    dx, dy = cx_word(i) - x, WY[src] - y
    body = (f'<g class="move" style="--d:{t:.2f}s;--dx:{dx:.0f}px;--dy:{dy:.0f}px">'
            + cell(x, y, CW, CH, T[k], "ab"[src], 17) + "</g>")
    return span(body, t, t_out)


def used(src, i, t, t_out=None):
    """Dim letter i of word src while it is used."""
    ch = (A, B)[src][i]
    return span(cell(cx_word(i), WY[src], CW, CH, ch, "off", 17), t, t_out)


# ---------- The problem: weave two words ----------
C = card("Weave two words")
t_take, t_pick, t_until, t_order, t_turns = (at(C, "take the words"), at(C, "keep picking"), at(C, "until both"),
                                             at(C, "each word keeps"), at(C, "take turns"))
wv = base_rows(0.1) + [target(TY, None, cls="fade", d=0.2)]
seen = [0, 0]
step = max(0.45, (t_until + 1.0 - t_pick) / 7)
for k, src in enumerate(SRC_OF):
    t = t_pick + step * k
    wv.append(used(src, seen[src], t))
    wv.append(fly(src, seen[src], k, t))
    seen[src] += 1
wv.append(g("fade", t_order, bold(180, 232, "dog stays in order: d, o, g", 14, LW)
            + bold(180, 252, "door stays in order: d, o, o, r", 14, LIME)))
wv.append(caption("They take turns as they like.", t_turns))
figs["WeaveWords"] = "\n".join(wv)

# ---------- The problem: yes or no ----------
C = card("Is this string")
t_two, t_first, t_second, t_g, t_dog, t_no = (at(C, "you get"), at(C, "the first target"), at(C, "in the second"),
                                              at(C, "the g arrives"), at(C, "dog needs"), at(C, "answer is no"))
yn = [word(A, 10, "a", 30, 32, 4, 30, 15, "fade", 0.1), word(B, 10, "b", 182, 32, 4, 30, 15, "fade", 0.2)]
yn.append(g("fade", 0.3, bold(16, 68, "a weave of both", 14, MUT, anchor="start")))
yn.append(target(76, [None] * 7, cls="fade", d=t_two))
for k, ch in enumerate(T):
    yn.append(g("pop", t_first + 0.08 * k, cell(rowx(7, k), 76, CW, CH, ch, "ab"[SRC_OF[k]], 17)))
yn.append(g("pop", t_first + 0.9, bold(344, 68, "yes ✓", 16, LIME, anchor="end")))
yn.append(g("fade", t_second, bold(16, 152, "same letters, moved around", 14, MUT, anchor="start")))
yn.append(g("fade", t_second, "".join(cell(rowx(7, k), 160, CW, CH, ch, "want", 17) for k, ch in enumerate(BAD))))
yn.append(g("pop", t_g, ring(rowx(7, 1), 160, CW, CH, CORAL) + cell(rowx(7, 1), 160, CW, CH, "g", "bad", 17)))
yn.append(g("fade", t_g + 0.4, line(rowx(7, 1) + 19, 198, rowx(7, 1) + 19, 212, CORAL)
            + bold(rowx(7, 1) + 19, 228, "no o before it", 13, CORAL)))
yn.append(g("fade", t_dog, bold(180, 254, "dog needs d, then o, then g", 14, LW)))
yn.append(g("pop", t_no, bold(344, 152, "no ✗", 16, CORAL, anchor="end")))
assert BAD.index("g") < BAD.index("o")
figs["YesOrNo"] = "\n".join(yn)

# ---------- The rules ----------
C = card("Up to a hundred")
rule_t = [at(C, "each word holds"), at(C, "if the lengths"), at(C, "a word can even"), at(C, "with a hundred")]
rules = [("words: up to 100 letters each", "target: up to 200, lowercase", LIME),
         ("lengths must add up: 3 + 4 = 7", "if not, the answer is no", LIME),
         ("a word can be empty", "then the other must match alone", LIME),
         ("100 + 100 letters: share outs?", "a number with 59 digits", CORAL)]
rl = []
for k, ((a, b, col), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, panel(8, y, 344, 60) + bold(24, y + 25, a, 15, LW, anchor="start")
                + bold(24, y + 47, "→ " + b, 14, col, anchor="start")))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: which d ----------
C = card("Both words start with d")
t_starts, t_both, t_which, t_guess, t_wrong = (at(C, "the target starts"), at(C, "both words offer"),
                                               at(C, "nothing tells you"), at(C, "if you guess"), at(C, "guessed wrong"))
wd = [bold(70, 24, "dog", 16, LW, code=True), bold(270, 24, "door", 16, LIME, code=True),
      word(A, 34, "a", 70 - 61, cls="fade", d=0.1), word(B, 34, "b", 270 - 82, cls="fade", d=0.2)]
tx0 = rowx(7, 0)
wd.append(target(188, None, cls="fade", d=0.3))
wd.append(g("pop", t_starts, ring(tx0, 188, CW, CH, LIME)))
wd.append(g("pop", t_both, ring(9, 34, CW, CH, LIME) + ring(188, 34, CW, CH, LIME)))
wd.append(g("fade", t_both + 0.3, arrow(28, 74, tx0 + 14, 182, LW, 2.5, 8)))
wd.append(g("fade", t_both + 0.6, arrow(207, 74, tx0 + 26, 182, LIME, 2.5, 8)))
wd.append(g("pop", t_which, f'<circle cx="112" cy="126" r="22" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + bold(112, 135, "?", 26, LIME)))
wd.append(g("fade", t_guess, bold(180, 252, "guess, and go on ...", 15, LW)))
wd.append(g("shake", t_wrong, bold(180, 278, "how would you know it was wrong?", 15, CORAL, cls="fade", d=t_wrong)))
figs["WhichD"] = "\n".join(wd)

# ---------- Think first: halfway ----------
C = card("Halfway through")
t_say, t_built, t_need, t_story, t_little = (at(C, "say the first"), at(C, "are already built"), at(C, "to carry on"),
                                             at(C, "the whole story"), at(C, "only a little"))
hw = [bold(30, 46, "dog", 16, LW, anchor="start", code=True), word(A, 24, "a", WX, cls="fade", d=0.1),
      bold(30, 100, "door", 16, LIME, anchor="start", code=True), word(B, 78, "b", WX, cls="fade", d=0.2)]
hw.append(target(132, None, cls="fade", d=0.3))
for k in range(3):
    hw.append(g("pop", t_say + 0.35 * k, cell(rowx(7, k), 132, CW, CH, T[k], "on", 17)))
hw.append(g("fade", t_built, line(rowx(7, 0), 174, rowx(7, 2) + CW, 174, LW)
            + bold(rowx(7, 1) + 19, 192, "built", 13, LW)))
hw.append(g("fade", t_need, line(rowx(7, 3), 174, rowx(7, 6) + CW, 174, LIME, 2.5, "6 5")
            + bold(rowx(7, 4) + 40, 192, "still to build", 13, LIME)))
hw.append(g("up", t_story, panel(8, 210, 168, 76) + bold(92, 240, "the whole story:", 13, LW)
            + bold(92, 262, "who gave each one?", 13, MUT)))
hw.append(g("up", t_little, panel(184, 210, 168, 76, LIME) + bold(268, 240, "or only a little", 13, LIME)
            + bold(268, 262, "of it?", 13, LIME)))
figs["Halfway"] = "\n".join(hw)

# ---------- The obvious way: every share out ----------
C = card("Try every way")
t_seven, t_three, t_pick, t_ways, t_only, t_which = (at(C, "seven places"), at(C, "three of them"), at(C, "pick three"),
                                                     at(C, "thirty five ways"), at(C, "only one works"),
                                                     at(C, "the third sixth"))
assert len(list(combinations(range(7), 3))) == 35
SW, SG = 26, 3
sx = lambda k: 12 + k * (SW + SG)
ev = ["".join(cell(sx(k), 10, SW, 28, ch, "want", 15, "fade", t_seven + 0.06 * k) for k, ch in enumerate(T)),
      g("fade", t_seven, bold(226, 29, "the target", 13, MUT, anchor="start"))]
TRIES = [(0, 1, 2), (0, 1, 3), (0, 1, 6), (0, 5, 6), (2, 5, 6)]
tstart = t_pick
tt = [tstart, tstart + (t_ways - tstart) * 0.33, tstart + (t_ways - tstart) * 0.66, t_ways, t_only]
for n, (places, t) in enumerate(zip(TRIES, tt)):
    y = 56 + n * 36
    mine = "".join(T[k] for k in places)
    rest = "".join(c for k, c in enumerate(T) if k not in places)
    ok = mine == A and rest == B
    assert ok == (places == (2, 5, 6))
    body = "".join(cell(sx(k), y, SW, 28, ch, "a" if k in places else "b", 15) for k, ch in enumerate(T))
    body += bold(226, y + 13, mine + " / " + rest, 13, LW, anchor="start", code=True)
    body += bold(226, y + 28, "✓ yes" if ok else "✗ no", 13, LIME if ok else CORAL, anchor="start")
    ev.append(g("up", t, body))
ev.append(g("pop", t_which, "".join(ring(sx(k), 56 + 4 * 36, SW, 28, LIME) for k in (2, 5, 6))))
ev.append(caption("35 ways to pick, 1 works", t_which + 0.6, y=278, fs=16))
figs["EveryShare"] = "\n".join(ev)


# ---------- The obvious way: only take a letter that fits ----------
def want_ring(k, t_in, t_out=None, color=LIME):
    return span(ring(rowx(7, k), TY, CW, CH, color), t_in, t_out)


C = card("Better, only take")
t_d, t_o = at(C, "dog gives d"), at(C, "then o")
t_wd, t_atg, t_doorit = at(C, "wants d again"), at(C, "dog is at g"), at(C, "door gives it")
t_dooro, t_r, t_offg, t_offo, t_stuck = (at(C, "door gives the o"), at(C, "wants r"), at(C, "dog offers g"),
                                         at(C, "door offers o"), at(C, "stuck"))
ft = base_rows() + [target(TY, None, cls="fade", d=0.2)]
steps = [(0, 0, 0, t_d), (0, 1, 1, t_o), (1, 0, 2, t_doorit), (1, 1, 3, t_dooro)]
for src, i, k, t in steps:
    ft += [used(src, i, t), fly(src, i, k, t)]
assert [e[1:] for e in plain_trace(A, B, T) if e[0] == "at"][:5] == [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
starts = [at(C, "build the target"), t_d + 0.3, t_wd, t_doorit + 0.4, t_r]
for k, t in enumerate(starts):
    ft.append(want_ring(k, t, starts[k + 1] if k < 4 else None, CORAL if k == 4 else LIME))
ft.append(span(ring(cx_word(2), WY[0], CW, CH, CORAL), t_atg, t_doorit + 0.3))
ft.append(g("pop", t_offg, ring(cx_word(2), WY[0], CW, CH, CORAL)))
ft.append(g("pop", t_offo, ring(cx_word(2), WY[1], CW, CH, CORAL)))
ft.append(swap_text(180, 240, ["", "dog gives d, then o", "next d: dog is at g", "so door gives d, then o", "next r: g or o?"],
                    [0.3, t_d, t_atg, t_doorit, t_offg], fs=15))
ft.append(g("shake", t_stuck + 0.3, g("pop", t_stuck, f'<rect x="84" y="254" width="192" height="34" rx="10" fill="{CORAL}"/>'
                                         + bold(180, 277, "✗ stuck, go back", 16, INK))))
figs["FirstTry"] = "\n".join(ft)

# ---------- The obvious way: back up ----------
C = card("Back up, and let")
t_back, t_letd, t_leto = at(C, "back up to"), at(C, "give the first d"), at(C, "then the o")
t_dogd, t_dogo, t_failed = (at(C, "dog gives the next"), at(C, "taking dog's o"), at(C, "already failed"))
t_door, t_dogog, t_yes = at(C, "then door gives"), at(C, "and dog gives"), at(C, "yes")
bu = base_rows() + [target(TY, None, cls="fade", d=0.2)]
# the failed first route, taken back at "back up to the start"
for src, i, k, t in [(0, 0, 0, 0.3), (0, 1, 1, 0.4), (1, 0, 2, 0.5), (1, 1, 3, 0.6)]:
    bu.append(g("out", t_back + 0.15 * (3 - k), g("fade", t, cell(rowx(7, k), TY, CW, CH, T[k], "ab"[src], 17)
                                                 + cell(cx_word(i), WY[src], CW, CH, (A, B)[src][i], "off", 17))))
second = [(1, 0, 0, t_letd), (1, 1, 1, t_leto), (0, 0, 2, t_dogd)]
for src, i, k, t in second:
    bu += [used(src, i, t), fly(src, i, k, t)]
# dog's o is tried, fails, and is taken back
t_leave = t_door - 0.1
bu += [used(0, 1, t_dogo, t_leave), fly(0, 1, 3, t_dogo, t_leave)]
bu.append(span(ring(rowx(7, 3), TY, CW, CH, CORAL), t_failed, t_leave))
rest = [(1, 2, 3, t_door), (1, 3, 4, t_door + 0.7), (0, 1, 5, t_dogog), (0, 2, 6, t_dogog + 0.7)]
for src, i, k, t in rest:
    bu += [used(src, i, t), fly(src, i, k, t)]
bu.append(swap_text(180, 240, ["", "back to the start", "door first this time", "dog gives the next d",
                               "2 of dog, 2 of door ...", "failed before, checked again",
                               "door o and r, dog o and g"],
                    [0.3, t_back, t_letd, t_dogd, t_dogo, t_failed, t_door], fs=15))
bu.append(g("pop", t_yes, f'<rect x="100" y="254" width="160" height="34" rx="10" fill="{LIME}"/>' + bold(180, 277, "✓ yes", 17, G)))
figs["BackUp"] = "\n".join(bu)


# ---------- The cost: the same spot twice ----------
def chips(srcs, x0, y):
    return "".join(cell(x0 + k * 31, y, 28, 30, T[k], "ab"[s], 15) for k, s in enumerate(srcs))


C = card("The same spot")
t_both, t_same, t_extra, t_repeat, t_pile, t_hundred, t_sixty = (
    at(C, "both routes"), at(C, "the same work"), at(C, "one extra call"), at(C, "when letters repeat"),
    at(C, "the routes pile"), at(C, "at a hundred"), at(C, "sixty digits"))
ss = [g("up", t_both, bold(16, 24, "first route", 13, MUT, anchor="start") + chips([0, 0, 1, 1], 16, 32)),
      g("up", t_both + 0.6, bold(222, 24, "second route", 13, MUT, anchor="start") + chips([1, 1, 0, 0], 222, 32))]
ss.append(g("fade", t_same, arrow(76, 68, 150, 100, LW, 2.5, 8) + arrow(284, 68, 210, 100, LW, 2.5, 8)))
ss.append(g("pop", t_same + 0.3, panel(40, 104, 280, 62, CORAL) + bold(180, 128, "2 of dog used, 2 of door used", 14, LW)
            + bold(180, 153, "left: g and or, for r o g", 14, CORAL)))
ss.append(g("pop", t_extra, bold(180, 190, "same question, asked twice", 14, CORAL)))
for n in range(1, 6):
    v = same_letter_calls(n)
    h = max(2, round(58 * v / same_letter_calls(5)))
    x = 22 + (n - 1) * 40
    ss.append(g("fade", t_repeat + 0.3 * (n - 1), f'<rect x="{x}" y="{270 - h}" width="28" height="{h}" rx="3" fill="{CORAL}"/>'
                + bold(x + 14, 270 - h - 5, str(v), 12, LW) + txt(x + 14, 286, str(n), 12, MUT)))
ss.append(g("fade", t_repeat, bold(228, 232, "calls, when all", 12, MUT, anchor="start")
            + bold(228, 248, "letters are alike", 12, MUT, anchor="start")
            + bold(228, 286, "letters each", 12, MUT, anchor="start")))
ss.append(g("pop", t_sixty, bold(228, 270, "100: 60 digits", 13, CORAL, anchor="start")))
figs["SameSpot"] = "\n".join(ss)

# ---------- The grid ----------
GW, GH, GG = 46, 32, 3


class Grid:
    """The 4 by 5 grid: dog down the side, door across the top."""

    def __init__(self, x0, y0, w=GW, h=GH, gap=GG):
        self.x0, self.y0, self.w, self.h, self.gap = x0, y0, w, h, gap

    def x(self, j):
        return self.x0 + j * (self.w + self.gap)

    def y(self, i):
        return self.y0 + i * (self.h + self.gap)

    def cx(self, j):
        return self.x(j) + self.w / 2

    def cy(self, i):
        return self.y(i) + self.h / 2

    def cell(self, i, j, v="", state="panel", cls="", d=None, fs=14):
        return cell(self.x(j), self.y(i), self.w, self.h, v, state, fs, cls, d)

    def value(self, i, j, t):
        yes = YES[i][j]
        return g("pop", t, self.cell(i, j, "yes" if yes else "no", "hit" if yes else "off"))

    def blank(self, d=0.2):
        return [self.cell(i, j, "", "panel", "fade", d + 0.02 * (i + j)) for i in range(4) for j in range(5)]

    def heads(self, d=0.2):
        out = [bold(self.cx(j), self.y0 - 7, "–" if j == 0 else B[j - 1], 15, LIME, cls="fade", d=d, code=True) for j in range(5)]
        out += [bold(self.x0 - 14, self.cy(i) + 5, "–" if i == 0 else A[i - 1], 15, LW, cls="fade", d=d, code=True) for i in range(4)]
        return out


# ---------- The key idea: two counts ----------
C = card("Only the two counts")
t_how, t_left, t_spot, t_two, t_mark, t_twenty, t_dp = (
    at(C, "how you shared"), at(C, "what is left"), at(C, "so a spot"), at(C, "two numbers"),
    at(C, "mark each spot"), at(C, "only twenty"), at(C, "this is dynamic"))
tc = [g("fade", t_how, chips([0, 0, 1, 1], 16, 10) + chips([1, 1, 0, 0], 222, 10))]
tc.append(g("fade", t_left, bold(180, 30, "=", 22, LIME)))
tc.append(swap_text(180, 62, ["", "same letters left over", "a spot: (2 of dog, 2 of door)"], [0.3, t_left, t_two], fs=14))
grid = Grid(70, 104)
tc.append(g("fade", t_spot, "".join(grid.heads(t_spot) + grid.blank(t_spot))))
tc.append(g("pop", t_two + 0.3, grid.cell(2, 2, "2,2", "hit")))
tc.append(g("pop", t_mark, ring(grid.x(0), grid.y(0), 5 * (GW + GG) - GG, 4 * (GH + GG) - GG, LIME)))
tc.append(g("fade", t_twenty, bold(180, 262, "4 × 5 = 20 spots, each once", 14, LW)))
tc.append(g("pop", t_dp, f'<rect x="40" y="268" width="280" height="28" rx="9" fill="{G}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 287, "dynamic programming, Part 24", 14, LIME)))
figs["TwoCounts"] = "\n".join(tc)

# ---------- The grid: what a cell means ----------
C = card("Each cell answers")
t_count, t_top, t_cell, t_weave, t_topleft, t_yes = (at(C, "count dog's"), at(C, "across the top"), at(C, "a cell says"),
                                                     at(C, "can weave"), at(C, "the top left"), at(C, "says yes", nth=2))
grid = Grid(70, 34, 46, 30, 3)
cm = [bold(16, 16, "door →", 13, LIME, anchor="start", cls="fade", d=t_top),
      bold(16, 34, "dog ↓", 13, LW, anchor="start", cls="fade", d=t_count)]
cm += grid.heads(0.2) + grid.blank(0.3)
cm.append(g("pop", t_cell, ring(grid.x(1), grid.y(2), grid.w, grid.h, LIME) + grid.cell(2, 1, "?", "hit")))
assert YES[2][1] and A[:2] + B[:1] == T[:3]
cm.append(g("fade", t_cell, panel(8, 176, 344, 78) + bold(24, 199, "do", 16, LW, anchor="start", code=True)
            + bold(52, 199, "of dog", 13, MUT, anchor="start") + bold(130, 199, "+", 16, MUT)
            + bold(148, 199, "d", 16, LIME, anchor="start", code=True) + bold(166, 199, "of door", 13, MUT, anchor="start")))
for k, ch in enumerate(T[:3]):
    cm.append(g("pop", t_weave + 0.3 * k, cell(24 + k * 34, 212, 30, 32, ch, "ab"[[0, 0, 1][k]], 16)))
cm.append(g("fade", t_weave + 1.0, bold(136, 233, "= first 3 of target ✓", 13, LIME, anchor="start")))
cm.append(g("pop", t_weave + 1.3, grid.cell(2, 1, "yes", "hit")))
cm.append(g("pop", t_topleft, ring(grid.x(0), grid.y(0), grid.w, grid.h, LW)))
cm.append(g("pop", t_yes, grid.cell(0, 0, "yes", "hit")))
cm.append(caption("Nothing used: yes, nothing to build.", t_yes + 0.4, y=278, fs=14))
figs["CellMeaning"] = "\n".join(cm)

# ---------- The rule: up or left ----------
C = card("The last letter came")
t_two, t_above, t_dogm, t_left, t_doorm, t_else = (at(C, "two cases"), at(C, "cell above says"), at(C, "dog's new letter"),
                                                   at(C, "cell to the left"), at(C, "door's new letter"),
                                                   at(C, "otherwise"))
assert YES[0][2] and A[0] == T[2] and YES[1][2] and B[2] == T[3]
assert not YES[1][1] and YES[0][1] and YES[1][0] and A[0] != T[1] and B[0] != T[1]
ul = []
# from above: cell (1, 2)
ul.append(g("up", 0.5, panel(8, 24, 166, 174) + bold(91, 47, "from above", 14, LW)
            + cell(66, 132, 50, 36, "?", "panel", 14)))
ul.append(g("pop", t_above, cell(66, 58, 50, 36, "yes", "hit", 14)))
ul.append(g("fade", t_dogm, arrow(91, 98, 91, 128, LW, 3, 8) + bold(100, 118, "+ d", 14, LW, anchor="start", code=True)))
ul.append(g("pop", t_dogm + 0.5, cell(66, 132, 50, 36, "yes", "hit", 14)))
ul.append(g("fade", t_dogm + 0.3, bold(91, 188, "dog's d = d ✓", 13, LIME)))
# from the left: cell (1, 3)
ul.append(g("up", 0.9, panel(186, 24, 166, 174) + bold(269, 47, "from the left", 14, LIME)
            + cell(292, 96, 50, 36, "?", "panel", 14)))
ul.append(g("pop", t_left, cell(196, 96, 50, 36, "yes", "hit", 14)))
ul.append(g("fade", t_doorm, arrow(250, 114, 288, 114, LIME, 3, 8) + bold(269, 105, "+ o", 14, LIME, code=True)))
ul.append(g("pop", t_doorm + 0.5, cell(292, 96, 50, 36, "yes", "hit", 14)))
ul.append(g("fade", t_doorm + 0.3, bold(269, 188, "door's o = o ✓", 13, LIME)))
ul.append(g("up", t_else, panel(8, 210, 344, 78, CORAL) + bold(180, 234, "otherwise: no", 15, CORAL)
            + bold(180, 256, "target wants o after one letter,", 13, MUT)
            + bold(180, 276, "but dog and door both offer d", 13, MUT)))
figs["UpOrLeft"] = "\n".join(ul)

# ---------- The walk ----------
WG = Grid(62, 72, 48, 30, 3)
TW = 34


def tx_(k):
    return rowx(7, k, TW, 4)


def strip_target(d=0.2):
    return ["".join(cell(tx_(k), 8, TW, 28, ch, "want", 15, "fade", d + 0.03 * k) for k, ch in enumerate(T))]


def letter_ring(i, j, t_in, t_out):
    """Ring the target letter that cell (i, j) has to end with."""
    k = i + j - 1
    return span(ring(tx_(k), 8, TW, 28, LIME), t_in, t_out)


def source_arrow(i, j, t_in, t_out):
    """Arrows from the cells that make (i, j) say yes."""
    k = i + j - 1
    out = ""
    if i and YES[i - 1][j] and A[i - 1] == T[k]:
        out += arrow(WG.cx(j) + 16, WG.y(i - 1) + WG.h - 9, WG.cx(j) + 16, WG.y(i) + 9, LW, 3, 7)
    if j and YES[i][j - 1] and B[j - 1] == T[k]:
        out += arrow(WG.x(j - 1) + WG.w - 10, WG.cy(i) + 9, WG.x(j) + 10, WG.cy(i) + 9, LW, 3, 7)
    assert bool(out) == bool(YES[i][j]) or (i == 0 and j == 0)
    return span(out, t_in, t_out) if out else ""


def fill(seq):
    """seq: list of (i, j, time, readout). Cells appear with their source arrows and target letter."""
    out = []
    for n, (i, j, t, _) in enumerate(seq):
        t_next = seq[n + 1][2] if n + 1 < len(seq) else t + 1.2
        if i + j:
            out.append(letter_ring(i, j, t, t_next))
        out.append(WG.value(i, j, t))
        if i + j:
            out.append(source_arrow(i, j, t, t_next))
    return out


def spread(t0, t1, n):
    return [t0 + (t1 - t0) * k / max(1, n) for k in range(n)]


C = card("Fill the first two")
t_zero, t_fit, t_three, t_fail = at(C, "row zero"), at(C, "d and o fit"), at(C, "three cells say"), at(C, "last two say")
t_drow, t_first, t_second, t_dogd, t_carry, t_end = (
    at(C, "in the d row"), at(C, "the first cell"), at(C, "the second says"), at(C, "dog's d"),
    at(C, "door's o and r"), at(C, "to the end"))
seq = [(0, 0, t_zero, "start: nothing used, yes"),
       (0, 1, t_fit, "door's d = d: yes"),
       (0, 2, t_fit + 0.6, "door's o = o: yes"),
       (0, 3, t_fail - 0.6, "door's o, target d: no"),
       (0, 4, t_fail, "nothing to the left: no"),
       (1, 0, t_first, "dog's d = d: yes"),
       (1, 1, t_second, "both offer d, target o: no"),
       (1, 2, t_dogd, "from above: dog's d = d: yes"),
       (1, 3, t_carry + 0.2, "from left: door's o = o: yes"),
       (1, 4, max(t_carry + 0.9, t_end - 0.3), "from left: door's r = r: yes")]
assert [YES[0][j] for j in range(5)] == [1, 1, 1, 0, 0] and [YES[1][j] for j in range(5)] == [1, 0, 1, 1, 1]
wt = strip_target() + WG.heads(0.3) + WG.blank(0.35) + fill(seq)
wt.append(swap_text(180, 236, [""] + [s[3] for s in seq], [0.3] + [s[2] for s in seq], fs=15))
wt.append(caption("Ringed letter: what this cell must end with.", t_zero + 0.8, y=276, color=MUT, fs=12))
figs["WalkTop"] = "\n".join(wt)

C = card("Two more rows")
t_orow, t_thrice, t_then, t_above = at(C, "the o row"), at(C, "three times"), at(C, "then no"), at(C, "from above")
t_grow, t_corner, t_abv, t_fits, t_ans, t_follow, t_who = (
    at(C, "the g row"), at(C, "until the corner"), at(C, "the cell above"), at(C, "dog's g fits"),
    at(C, "answer is yes"), at(C, "follow the yes"), at(C, "who gave"))
seq = [(2, 0, t_orow, "from above: dog's o = o: yes"),
       (2, 1, t_orow + 0.6, "from left: door's d = d: yes"),
       (2, 2, t_thrice, "from above: dog's o = o: yes"),
       (2, 3, t_then, "g row? no: neither gives r"),
       (2, 4, t_above, "from above: dog's o = o: yes"),
       (3, 0, t_grow, "dog's g, target d: no"),
       (3, 1, t_grow + 0.35, "nothing fits: no"),
       (3, 2, t_grow + 0.7, "nothing fits: no"),
       (3, 3, t_grow + 1.05, "nothing fits: no"),
       (3, 4, t_fits, "from above: dog's g = g: yes")]
seq[3] = (2, 3, t_then, "target r: not o from dog or door")
assert [YES[2][j] for j in range(5)] == [1, 1, 1, 0, 1] and [YES[3][j] for j in range(5)] == [0, 0, 0, 0, 1]
wb = strip_target(0.1) + WG.heads(0.1) + WG.blank(0.1)
wb += [WG.cell(i, j, "yes" if YES[i][j] else "no", "hit" if YES[i][j] else "off", "fade", 0.3) for i in range(2) for j in range(5)]
wb += fill(seq)
wb.append(swap_text(180, 236, [""] + [s[3] for s in seq] + ["the corner says yes", "follow the yes cells back"],
                    [0.3] + [s[2] for s in seq] + [t_ans, t_follow], fs=15))
# the way back, corner to start: (cell, word that gave the letter, place in target)
PATH = [(3, 4), (2, 4), (1, 4), (1, 3), (1, 2), (0, 2), (0, 1), (0, 0)]
t_each = max(0.3, (t_who + 1.2 - t_follow) / 7)
for n in range(7):
    (i, j), (pi, pj) = PATH[n], PATH[n + 1]
    src = 0 if pi < i else 1
    k = 6 - n
    assert src == SRC_OF[k] and YES[pi][pj]
    t = t_follow + t_each * n
    if src == 0:     # from above: a short link across the gap between the rows
        link = line(WG.cx(j), WG.y(i) - WG.gap - 4, WG.cx(j), WG.y(i) + 4, LW, 5)
    else:            # from the left
        link = line(WG.x(j) - WG.gap - 5, WG.cy(i), WG.x(j) + 5, WG.cy(i), LW, 5)
    wb.append(g("fade", t, ring(WG.x(j) + 1, WG.y(i) + 1, WG.w - 2, WG.h - 2, LW, 2.5) + link
                + ring(WG.x(pj) + 1, WG.y(pi) + 1, WG.w - 2, WG.h - 2, LW, 2.5)))
    wb.append(g("pop", t, cell(tx_(k), 8, TW, 28, T[k], "ab"[src], 15)))
wb.append(g("fade", t_who, cell(70, 252, 26, 26, "", "a") + bold(104, 270, "from dog", 14, LW, anchor="start")
            + cell(200, 252, 26, 26, "", "b") + bold(234, 270, "from door", 14, LIME, anchor="start")))
wb.append(g("pop", t_ans, ring(WG.x(4), WG.y(3), WG.w, WG.h, LW, 3)))
figs["WalkBottom"] = "\n".join(wb)

# ---------- One row is enough ----------
C = card("One row is enough")
t_reads, t_keep, t_longer, t_update, t_old, t_new, t_after, t_answer = (
    at(C, "a cell only"), at(C, "keep a single"), at(C, "one cell longer"), at(C, "update it"),
    at(C, "the old value"), at(C, "the neighbour just"),
    at(C, "after the last pass"), at(C, "last cell is"))
hist = row_history(A, B, T)
assert [list(map(bool, r)) for r in hist] == [list(map(bool, r)) for r in YES]
RW, RG = 52, 6
RY = 112
rx_ = lambda j: rowx(5, j, RW, RG, 204)
orow = [bold(rx_(j) + RW / 2, RY - 10, "–" if j == 0 else B[j - 1], 16, LIME, cls="fade", d=t_keep, code=True) for j in range(5)]
orow += [cell(rx_(j), RY, RW, 40, "", "panel", 15, "fade", t_keep + 0.08 * j) for j in range(5)]
mg = Grid(110, 70, 34, 28, 3)
mini = "".join(mg.cell(i, j, "✓" if YES[i][j] else "", "hit" if YES[i][j] else "off") for i in range(4) for j in range(5))
mini += ring(mg.x(2), mg.y(2), 34, 28, LW) + arrow(mg.cx(2), mg.y(1) + 22, mg.cx(2), mg.y(2) + 6, INK, 3, 7)
mini += arrow(mg.x(1) + 28, mg.cy(2) + 8, mg.x(2) + 8, mg.cy(2) + 8, INK, 3, 7)
mini += bold(180, 218, "one cell reads two others", 14, LW)
orow.append(g("out", t_keep - 0.1, g("fade", 0.3, mini)))
orow.append(g("fade", t_longer, bold(196, 34, "len(door) + 1 = 5 cells", 14, LW)))
# pass times: the start row, then one pass per letter of dog
P0 = t_keep + 0.5
P1 = t_update
P2 = t_old - 0.2
P3 = t_after
passes = [P0, P1, P2, P3]
gap_ = [0.12, 0.3, 0.3, 0.3]
for j in range(5):
    vals = [("yes" if hist[i][j] else "no") for i in range(4)]
    times = [passes[i] + gap_[i] * j for i in range(4)]
    for i in range(4):
        el = g("pop", times[i], cell(rx_(j), RY, RW, 40, vals[i], "hit" if hist[i][j] else "off", 14))
        if i < 3:
            el = g("out", times[i + 1], el)
        orow.append(el)
orow.append(swap_text(34, RY + 26, ["", "start", "d", "o", "g"], [0.3, P0, P1, P2, P3], fs=16, fill=LW, code=True))
orow.append(g("fade", P0, bold(34, RY - 4, "dog's", 12, MUT) + bold(34, RY + 58, "pass", 12, MUT)))
# above and left, while the pass for o is on screen
assert P3 - 0.15 > t_new
notes = (g("fade", t_old, ring(rx_(2), RY, RW, 40, LW) + arrow(rx_(2) + RW / 2, 220, rx_(2) + RW / 2, RY + 48, LW, 2.5, 8)
           + bold(rx_(2) + RW / 2 + 8, 238, "old value = above", 14, LW))
         + g("fade", t_new, ring(rx_(1), RY, RW, 40, LIME) + arrow(rx_(1) + RW / 2 - 6, 80 - 6, rx_(1) + RW / 2 - 6, RY - 30, LIME, 2.5, 7)
             + bold(rx_(1) + 20, 64, "just written = left", 14, LIME)))
orow.append(g("out", P3 - 0.15, notes))
orow.append(g("pop", t_answer, ring(rx_(4), RY, RW, 40, LW)))
orow.append(g("fade", t_answer, bold(196, 196, "last cell of the last pass: yes", 14, LIME)))
orow.append(caption("20 spots, but only 5 cells kept.", t_answer + 0.6, y=278, color=MUT, fs=13))
figs["OneRow"] = "\n".join(orow)

# ---------- The code ----------
KW = {"def", "for", "in", "return", "if", "not", "and", "or"}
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


C = card("Two loops and one row")
t_len, t_start, t_for, t_walk, t_above, t_left, t_vstart, t_ans = (
    at(C, "check the lengths"), at(C, "start a row"), at(C, "for each count"), at(C, "walk along"),
    at(C, "from above"), at(C, "from the left"), at(C, "very start"), at(C, "last cell"))
lines = source_lines("is_interleave")
assert len(lines) == 13, len(lines)
FS, LH = 13, 19
code = [f'<rect x="8" y="6" width="344" height="284" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
        f'<circle cx="26" cy="22" r="4" fill="{CORAL}"/><circle cx="40" cy="22" r="4" fill="{MUT}"/><circle cx="54" cy="22" r="4" fill="{LIME}"/>']


def band(a, b, t_in, t_out=None):
    y = 48 + a * LH - 14
    return span(f'<rect x="14" y="{y}" width="332" height="{(b - a + 1) * LH}" rx="4" fill="{MID}"/>', t_in, t_out)


code += [band(1, 2, t_len, t_start), band(3, 3, t_start, t_for), band(4, 4, t_for, t_walk), band(5, 6, t_walk, t_above),
         band(7, 8, t_above, t_left), band(9, 10, t_left, t_vstart), band(11, 11, t_vstart, t_ans), band(12, 12, t_ans)]
for i, (ind, parts) in enumerate(lines):
    y = 48 + i * LH
    assert 22 + 16 * ind + sum(len(t) for t, _ in parts) * FS * 0.6 <= 348, parts
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    code.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{FS}" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(code)

# ---------- Watch out: lengths first ----------
C = card("Check the lengths before")
t_cov, t_add, t_still, t_never, t_cmp, t_no = (
    at(C, "only covers"), at(C, "add an extra"), at(C, "can still say"), at(C, "never looked"),
    at(C, "compare the lengths"), at(C, "answer no"))
LT = T + "s"
EW, EG = 36, 5
ex = lambda k: rowx(8, k, EW, EG)
lf = [word(A, 10, "a", 30, 32, 4, 30, 15, "fade", 0.1), word(B, 10, "b", 182, 32, 4, 30, 15, "fade", 0.2)]
lf += [cell(ex(k), 82, EW, 34, ch, "want", 17, "fade", t_cov - 0.4 + 0.05 * k) for k, ch in enumerate(T)]
lf.append(g("fade", t_cov, line(ex(0), 126, ex(6) + EW, 126, LIME) + bold(ex(3) + EW / 2, 148, "the row covers 3 + 4 = 7", 14, LIME)))
lf.append(g("pop", t_add, cell(ex(7), 82, EW, 34, "s", "bad", 17) + bold(ex(7) + EW / 2, 72, "extra", 13, CORAL)))
lf.append(g("up", t_still, panel(40, 164, 280, 40, CORAL) + bold(180, 190, "last cell: yes, but wrong ✗", 15, CORAL)))
lf.append(g("shake", t_never, g("fade", t_never, ring(ex(7), 82, EW, 34, CORAL))))
lf.append(g("fade", t_never, bold(180, 228, "nothing ever reads that s", 14, MUT)))
lf.append(g("up", t_cmp, panel(40, 240, 280, 46, LIME) + bold(180, 269, "3 + 4 is not 8: no ✓", 16, LIME)))
figs["LengthFirst"] = "\n".join(lf)
assert LT == T + "s"

# ---------- The cost ----------
C = card("From sixty digits")
t_lucky, t_calls, t_cells, t_now, t_spoil, t_49, t_16, t_hund, t_sixty, t_ten = (
    at(C, "got lucky"), at(C, "thirteen calls"), at(C, "twenty cells"), at(C, "now make"), at(C, "spoil"),
    at(C, "forty nine"), at(C, "sixteen cells"), at(C, "at a hundred"), at(C, "sixty digit number"),
    at(C, "ten thousand"))
BW = 230
ct = [g("fade", t_lucky, bold(16, 22, "dog, door (lucky)", 13, MUT, anchor="start"))]
for y, v, t, col, lab in [(30, 13, t_calls, CORAL, "13 calls"), (54, 20, t_cells, LIME, "20 cells")]:
    w = round(BW * v / 49)
    ct.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y}" width="{w}" height="18" rx="4" fill="{col}"/>')
    ct.append(bold(16 + w + 8, y + 14, lab, 13, col, anchor="start", cls="fade", d=t + 0.3))
ct.append(g("fade", t_now, bold(16, 100, "ooo, ooo, target ooooox", 13, MUT, anchor="start", code=True)))
for y, v, t, col, lab in [(108, 49, t_49, CORAL, "49 calls"), (132, 16, t_16, LIME, "16 cells")]:
    w = round(BW * v / 49)
    ct.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y}" width="{w}" height="18" rx="4" fill="{col}"/>')
    ct.append(bold(16 + w + 8, y + 14, lab, 13, col, anchor="start", cls="fade", d=t + 0.3))
ct.append(g("up", t_hund, panel(8, 166, 344, 124) + bold(24, 189, "100 letters in each word", 14, LW, anchor="start")))
big = str(same_letter_calls(100))
ct.append(g("fade", t_sixty, bold(24, 213, big[:30], 13, CORAL, anchor="start", code=True)
            + bold(24, 231, big[30:], 13, CORAL, anchor="start", code=True)
            + bold(336, 231, "calls", 13, CORAL, anchor="end")))
ct.append(g("pop", t_ten, bold(24, 261, "10,201", 18, LIME, anchor="start", code=True) + bold(104, 261, "cells", 14, LIME, anchor="start")
            + bold(24, 281, "a row of 101 holds them in turn", 13, MUT, anchor="start")))
figs["Cost"] = "\n".join(ct)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, f"{name}.astro"), "w").write(body.strip() + "\n")
print(len(figs), "figures", "(narrated timings)" if NARRATED else "(estimated timings)")
