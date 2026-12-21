"""Generate the lc-alien-dictionary short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-alien-dictionary/figures.py src/components/shorts/figures/lc-alien-dictionary
Walk timings come from public/shorts/lc-alien-dictionary/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (alien_order, alien_order_brute, brute_trace, in_order, kahn_trace,  # noqa: E402
                      pair_trace, read_rules)

OUT = sys.argv[1]
SLUG = "lc-alien-dictionary"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example, checked against the tested module ----------
WORDS = ["stet", "to", "tore", "toe", "ore", "rot", "roe"]
ANSWER = "store"
assert alien_order(WORDS) == alien_order_brute(WORDS) == ANSWER
PAIRS = pair_trace(WORDS)
RULES = [(x, y) for _, k, _, x, y in PAIRS if k == "rule"]
assert RULES == [("s", "t"), ("r", "e"), ("t", "o"), ("o", "r"), ("t", "e")]
assert [k for _, k, _, _, _ in PAIRS] == ["rule", "prefix", "rule", "rule", "rule", "rule"]
AFTER, NEED = read_rules(WORDS)
EV = kahn_trace(AFTER, NEED)
assert [e[1] for e in EV[1:]] == list(ANSWER)
BT = brute_trace(WORDS)
assert len(BT) == 94 and BT[-1] == (ANSWER, None) and BT[0] == ("eorst", 2) and BT[1] == ("eorts", 0) and BT[2] == ("eosrt", 2)
assert math.factorial(5) == 120 and math.factorial(10) == 3_628_800
F26 = math.factorial(26)
assert F26 == 403_291_461_126_605_635_584_000_000 and len(str(F26)) == 27
LOOP_WORDS = ["toe", "ore", "rot", "tee"]
assert alien_order(LOOP_WORDS) == alien_order_brute(LOOP_WORDS) == ""
LOOP_RULES = [(x, y) for _, k, _, x, y in pair_trace(LOOP_WORDS) if k == "rule"]
assert LOOP_RULES == [("t", "o"), ("o", "r"), ("r", "t")]
LOOP_EV = kahn_trace(*read_rules(LOOP_WORDS))
assert LOOP_EV == [("start", {"t": 1, "o": 1, "e": 0, "r": 1}, ["e"]), ("take", "e", [], [])]
assert alien_order(["tore", "to"]) == "" and read_rules(["tore", "to"]) is None
assert alien_order(["to", "toe"]) == "toe" and all(v == [] for v in read_rules(["to", "toe"])[0].values())
assert pair_trace(["ten", "toe"]) == [(0, "rule", 1, "e", "o")] and pair_trace(["to", "toe"])[0][1] == "prefix"
assert pair_trace(["tore", "toe"]) == [(0, "rule", 2, "r", "e")]
assert 99 * (100 + 100) < 20_000      # 99 pairs: a start check and a letter scan, each at most 100 looks

# ---------- narration timings ----------
_y = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(_y):
    _y = f"/tmp/claude-1000/problems-{SLUG}/{SLUG}.yaml"      # the draft, before the figures exist
SHORT = yaml.safe_load(open(_y))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
TLEN = {}     # card number -> words in the title (phrases are looked up in the body only)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]
        TLEN[n] = len(c["title"].split())


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out


WORDS_T = load_words()
if WORDS_T:
    stale = [n for n in DISPLAY if n not in WORDS_T]
    assert not stale, f"narration timings missing or stale for cards {stale}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS_T.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(TLEN[c], len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def flash(body, t_in, t_out=None, cls="fade"):
    el = g(cls, t_in, body)
    return el if t_out is None else g("out", t_out, el)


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


def swap_text(x, y, values, times, fs=15, fill=LW, anchor="middle", code=True):
    """values[k] shows from times[k] until times[k+1]."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(v)}</text>'
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each goes before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.3, el)
        out.append(el)
    return "\n".join(out)


def line_arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=7):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


# ---------- letter cells (words) ----------
STATES = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}


def cell(x, y, w, h, v, state="on", fs=15):
    fill, ink = STATES[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(v)}</text>')


def ghost(x, y, w, h, color=MID):
    return f'<rect x="{x + 1:g}" y="{y + 1:g}" width="{w - 2:g}" height="{h - 2:g}" rx="5" fill="none" stroke="{color}" stroke-width="1.5" stroke-dasharray="4 3"/>'


def word(x, y, w, cw=22, ch=24, gap=2, states=None, fs=14):
    states = states or {}
    return "".join(cell(x + i * (cw + gap), y, cw, ch, c, states.get(i, "on"), fs) for i, c in enumerate(w))


def ring(x, y, w, h, color=LIME, sw=2.5, rx=7):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def chip(x, y, s, state="on", w=None, h=26, fs=14):
    w = w or (16 + 8.4 * len(s))
    return cell(x, y, w, h, s, state, fs)


# ---------- the letter graph ----------
NR = 17


def pentagon(cx, cy, R, letters=ANSWER):
    """Letters around a circle, the first on the left and the rest clockwise from the top."""
    angles = [198, 270, 342, 54, 126]
    return {c: (cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for c, a in zip(letters, angles)}


def node(c, pos, state="on"):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "done": (P, MUT, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "ghost": (P, LW, MID)}[state]
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{NR}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:.1f}" y="{y + 6:.1f}" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{ink}">{c}</text>')


def edge(a, b, pos, color=LW, w=2.4, cls="", d=None):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * (NR + 3), y1 + uy * (NR + 3)
    ex, ey = x2 - ux * (NR + 4), y2 - uy * (NR + 4)
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    line = f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.4:.2f}s" d="{head}" fill="{color}"/>')
    body = f'<path d="{line}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/><path d="{head}" fill="{color}"/>'
    return g(cls, d, body) if cls else body


def badge(c, pos, v, state=None):
    x, y = pos[c]
    bx, by = x + 15, y - 13
    state = state or ("zero" if v == 0 else "wait")
    fill, ink, stroke = {"zero": (LIME, G, LIME), "wait": (G, LW, LW), "done": (MID, MUT, MID), "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="9.5" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{bx:.1f}" y="{by + 4.5:.1f}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')


def node_ring(c, pos, color=LIME):
    x, y = pos[c]
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{NR + 5}" fill="none" stroke="{color}" stroke-width="2.5"/>'


figs = {}

# ---------- the word list used on several cards ----------
LX, LY0, LDY, LCW, LCH = 30, 16, 36, 22, 24


def list_y(i, y0=LY0, dy=LDY):
    return y0 + i * dy


def word_list(x=LX, y0=LY0, dy=LDY, cw=LCW, ch=LCH, fs=14):
    return "\n".join(word(x, list_y(i, y0, dy), w, cw, ch, fs=fs) for i, w in enumerate(WORDS))


# ---------- Cover ----------
cv = [f'<rect x="8" y="8" width="150" height="262" rx="12" fill="{P}"/>']
cv.append(word_list(x=30, y0=20, dy=35, cw=22, ch=24))
cv.append(line_arrow(170, 140, 206, 140, LIME, 3, 9))
for i, c in enumerate(ANSWER):
    cv.append(g("pop", 0.4 + 0.15 * i, cell(222, 50 + i * 37, 40, 32, c, "hit", 19)))
cv.append(txt(300, 140, "the", 13, MUT) + txt(300, 158, "hidden", 13, MUT) + txt(300, 176, "order", 13, MUT))
cv.append(bold(180, 290, "Sorted words reveal the alphabet.", 15, LIME))
figs["Cover"] = "\n".join(cv)

# ---------- Card: the first different letter decides ----------
C = card("The first different")
t_dict = at(C, "In our dictionary")
t_both = at(C, "Both start")
t_next = at(C, "The next letters")
t_ten = at(C, "so ten goes")
t_to = at(C, "And to comes")
t_because = at(C, "because")
BW, BH, BG = 34, 32, 4
fx = 30
fd = [txt(fx, 22, "ten before toe?", 13, MUT, anchor="start", cls="fade", d=t_dict - 0.2)]
fd.append(g("up", t_dict, word(fx, 32, "ten", BW, BH, BG, fs=18) + word(fx, 72, "toe", BW, BH, BG, fs=18)))
fd.append(flash(word(fx, 32, "t", BW, BH, BG, {0: "off"}, 18) + word(fx, 72, "t", BW, BH, BG, {0: "off"}, 18)
                + txt(fx + BW / 2, 124, "same", 13, MUT), t_both))
fd.append(flash(cell(fx + BW + BG, 32, BW, BH, "e", "hit", 18) + cell(fx + BW + BG, 72, BW, BH, "o", "hit", 18)
                + ring(fx + BW + BG, 32, BW, 72, LIME), t_next))
fd.append(flash(bold(166, 62, "e before o", 16, LIME, anchor="start"), t_next + 0.5))
fd.append(flash(bold(166, 92, "✓ ten goes first", 15, LW, anchor="start"), t_ten))
fd.append(f'<line class="fade" style="--d:{t_to - 0.3:.2f}s" x1="20" y1="140" x2="340" y2="140" stroke="{MID}" stroke-width="1.5"/>')
fd.append(txt(fx, 166, "to before toe?", 13, MUT, anchor="start", cls="fade", d=t_to - 0.2))
fd.append(g("up", t_to, word(fx, 176, "to", BW, BH, BG, fs=18) + word(fx, 216, "toe", BW, BH, BG, fs=18)))
fd.append(flash(word(fx, 176, "to", BW, BH, BG, {0: "off", 1: "off"}, 18) + word(fx, 216, "to", BW, BH, BG, {0: "off", 1: "off"}, 18),
                t_to + 0.6))
fd.append(flash(ghost(fx + 2 * (BW + BG), 176, BW, BH, LIME) + ring(fx + 2 * (BW + BG), 176, BW, 72, LIME), t_because))
fd.append(flash(bold(166, 206, "to runs out first", 15, LIME, anchor="start"), t_because + 0.3))
fd.append(flash(bold(166, 236, "✓ shorter word first", 15, LW, anchor="start"), t_because + 1.2))
figs["FirstDifference"] = "\n".join(fd)

# ---------- Card: read the alien alphabet ----------
C = card("Read the alien")
t_these = at(C, "These seven")
t_five = at(C, "They use five")
t_ret = at(C, "Return the letters")
t_here = at(C, "Here the only")
t_no = at(C, "If no order")
tl = [g("up", t_these - 0.2, f'<rect x="8" y="8" width="128" height="266" rx="12" fill="{P}"/>' + word_list(x=20, y0=24, dy=35))]
seen = list(dict.fromkeys("".join(WORDS)))
assert seen == ["s", "t", "e", "o", "r"]
tl.append(txt(250, 34, "five letters", 13, MUT, cls="fade", d=t_five))
for i, c in enumerate(seen):
    tl.append(g("pop", t_five + 0.12 * i, cell(164 + i * 38, 44, 32, 30, c, "panel", 17)))
tl.append(txt(250, 112, "in alien order", 13, MUT, cls="fade", d=t_ret))
for i in range(5):
    tl.append(g("fade", t_ret + 0.1 * i, ghost(164 + i * 38, 122, 32, 30)))
for i, c in enumerate(ANSWER):
    tl.append(g("pop", t_here + 0.4 + 0.25 * i, cell(164 + i * 38, 122, 32, 30, c, "hit", 17)))
tl.append(bold(250, 176, "the only order that works", 13, LIME, cls="fade", d=t_here + 1.8))
tl.append(g("up", t_no, f'<rect x="152" y="200" width="196" height="64" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
            + txt(250, 224, "no order fits?", 13, MUT) + bold(250, 250, 'return ""', 16, CORAL, code=True)))
figs["TheList"] = "\n".join(tl)

# ---------- Card: the rules ----------
C = card("At most a hundred")
t_w = at(C, "There are up")
t_l = at(C, "and each has")
t_26 = at(C, "So there are")
t_any = at(C, "When several")
rows = [("words", "1 to 100", t_w, LW), ("letters in a word", "1 to 100", t_l, LW),
        ("lowercase only", "at most 26 letters", t_26, LIME), ("several orders work?", "any one is fine", t_any, LIME)]
ru = []
for k, (lab, val, t, col) in enumerate(rows):
    y = 12 + k * 66
    ru.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="56" rx="12" fill="{P}"/>'
                + txt(24, y + 34, lab, 14, MUT, anchor="start") + bold(336, y + 35, val, 17, col, anchor="end")))
figs["Rules"] = "\n".join(ru)

# ---------- Card: one pair of words ----------
C = card("What does one pair")
t_tore = at(C, "Tore comes")
t_match = at(C, "The t and")
t_meets = at(C, "Then r meets")
t_must = at(C, "so r must")
t_one = at(C, "That is one")
t_after = at(C, "And what about")
BW2 = 40
ox = 50
op = [g("up", t_tore, word(ox, 40, "tore", BW2, 36, 6, fs=20) + word(ox, 90, "toe", BW2, 36, 6, fs=20))]
op.append(txt(ox - 10, 64, "1", 13, MUT, anchor="end", cls="fade", d=t_tore) + txt(ox - 10, 114, "2", 13, MUT, anchor="end", cls="fade", d=t_tore))
op.append(flash(word(ox, 40, "to", BW2, 36, 6, {0: "off", 1: "off"}, 20) + word(ox, 90, "to", BW2, 36, 6, {0: "off", 1: "off"}, 20)
                + txt(ox + BW2 + 3, 150, "match: no rule", 13, MUT), t_match))
fx2 = ox + 2 * (BW2 + 6)
op.append(flash(cell(fx2, 40, BW2, 36, "r", "hit", 20) + cell(fx2, 90, BW2, 36, "e", "hit", 20) + ring(fx2, 40, BW2, 86, LIME), t_meets))
op.append(g("pop", t_must, chip(110, 172, "r before e", "hit", w=140, h=34, fs=17)))
op.append(txt(180, 228, "one rule about two letters", 13, LW, cls="fade", d=t_one))
fx3 = ox + 3 * (BW2 + 6)
op.append(flash(ring(fx3, 40, BW2, 86, LW, 2) + bold(fx3 + BW2 / 2 + 46, 112, "?", 26, LIME), t_after))
op.append(caption("And the letters after it?", t_after + 0.6, y=268))
figs["OnePair"] = "\n".join(op)

# ---------- Card: try every order ----------
C = card("Try every order")
t_start = at(C, "Start with")
t_wrong = at(C, "Now tore")
t_next = at(C, "so try the next")
t_keep = at(C, "Keep going")
t_94 = at(C, "The ninety fourth")
t_works = at(C, "finally works")
EX, EY0, EDY = 20, 20, 36
eo = [f'<rect x="8" y="8" width="128" height="262" rx="12" fill="{P}"/>', word_list(x=EX, y0=EY0, dy=EDY)]


def pair_box(i, color, x=EX - 6, w=114, y0=EY0, dy=EDY):
    y = list_y(i, y0, dy) - 4
    return f'<rect x="{x}" y="{y}" width="{w}" height="{dy + LCH + 8}" rx="8" fill="none" stroke="{color}" stroke-width="2.5"/>'


tries = [(1, BT[0], t_start), (2, BT[1], t_next + 0.2), (3, BT[2], t_next + 0.9)]
fast = [10, 30, 60, 90]
t_fast = [t_keep + 0.6 + 0.4 * k for k in range(len(fast))]
assert t_fast[-1] + 0.4 < t_94
counter_vals = [f"try {n}" for n, _, _ in tries] + [f"try {n}" for n in fast] + ["try 94"]
counter_t = [t for _, _, t in tries] + t_fast + [t_94]
eo.append(txt(244, 30, "letter order", 13, MUT, cls="fade", d=t_start))
eo.append(swap_text(244, 120, counter_vals, counter_t, 15, LW))
orders = [o for _, (o, _), _ in tries] + [BT[n - 1][0] for n in fast] + [ANSWER]
for k, (o, t) in enumerate(zip(orders, counter_t)):
    last = k == len(orders) - 1
    body = "".join(cell(158 + i * 38, 42, 32, 32, c, "hit" if last else "on", 17) for i, c in enumerate(o))
    el = g("fade", t, body)
    if not last:
        el = g("out", counter_t[k + 1] - 0.05, el)
    eo.append(el)
# the broken pair of each early try, in coral
broke_t = [t_wrong, t_next + 0.45, t_next + 1.15]
for (n, (o, bad), t), tb in zip(tries, broke_t):
    nxt = counter_t[n]
    assert t < tb < nxt - 0.4, (n, t, tb, nxt)
    eo.append(flash(pair_box(bad, CORAL) + bold(244, 160, f"✗ {WORDS[bad]} after {WORDS[bad + 1]}", 14, CORAL), tb, nxt - 0.05))
assert t_wrong > t_start + 0.6
for n in fast:
    assert BT[n - 1][1] is not None
eo.append(flash(txt(244, 160, "keep trying ...", 13, MUT), t_fast[0] + 0.1, t_94 - 0.05))
for i in range(6):
    eo.append(g("pop", t_works + 0.12 * i, bold(EX + 100, list_y(i) + LCH + 12, "✓", 13, LIME)))
eo.append(bold(244, 160, "every word stays in place", 13, LIME, cls="fade", d=t_works))
eo.append(caption("94 tries to find it", t_works + 0.8, y=284))
figs["EveryOrder"] = "\n".join(eo)

# ---------- Card: the cost of trying every order ----------
C = card("Twenty six letters have")
t_five = at(C, "Five letters")
t_26 = at(C, "Twenty six letters have")
t_same = at(C, "And every try")
bc = []
bc.append(g("up", t_five, f'<rect x="8" y="8" width="344" height="48" rx="10" fill="{P}"/>' + txt(22, 37, "5 letters", 14, MUT, anchor="start")
            + bold(338, 38, "120 orders", 17, LW, anchor="end")))
bc.append(g("up", t_five + 0.9, f'<rect x="8" y="64" width="344" height="48" rx="10" fill="{P}"/>' + txt(22, 93, "10 letters", 14, MUT, anchor="start")
            + bold(338, 94, "3,628,800 orders", 17, LW, anchor="end")))
bc.append(g("up", t_26, f'<rect x="8" y="120" width="344" height="66" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
            + txt(22, 144, "26 letters: 27 digits", 14, MUT, anchor="start")
            + bold(180, 172, f"{F26:,}", 13, CORAL, code=True)))
assert len(f"{F26:,}") * 7.85 < 330
bc.append(txt(14, 210, "every try re-checks the same pairs", 13, MUT, anchor="start", cls="fade", d=t_same))
pairs_lbl = ["stet, to", "to, tore", "tore, toe"]
for k, s in enumerate(pairs_lbl):
    bc.append(g("pop", t_same + 0.3 + 0.1 * k, chip(14 + k * 112, 220, s, "panel", w=104, h=26, fs=13)))
for r in range(4):
    tr_ = t_same + 0.6 + 0.6 * r
    bc.append(flash("".join(chip(14 + k * 112, 220, s, "hit", w=104, h=26, fs=13) for k, s in enumerate(pairs_lbl)), tr_, tr_ + 0.4))
bc.append(swap_text(340, 262, ["try 1", "try 2", "try 3", "try 4"], [t_same + 0.6, t_same + 1.2, t_same + 1.8, t_same + 2.4], 13, MUT))
bc.append(bold(14, 262, "same rules learned again", 14, CORAL, anchor="start", cls="fade", d=t_same + 1.4))
figs["BruteCost"] = "\n".join(bc)

# ---------- Card: the key idea ----------
C = card("Each pair of neighbours")
t_cmp = at(C, "Compare each")
t_arrow = at(C, "write its rule")
t_fwd = at(C, "Then find")
t_pat = at(C, "This is")
GP = pentagon(258, 112, 72)
ki = [g("fade", t_cmp - 0.2, "".join(node(c, GP) for c in ANSWER))]
ki.append(txt(64, 22, "rules", 13, MUT, cls="fade", d=t_cmp))
for k, (x, y) in enumerate(RULES):
    tk = t_arrow + 0.45 * k
    ki.append(g("up", t_cmp + 0.2 * k, chip(16, 34 + k * 36, f"{x} before {y}", "panel", w=98, h=28, fs=14)))
    ki.append(flash(chip(16, 34 + k * 36, f"{x} before {y}", "hit", w=98, h=28, fs=14), tk, tk + 0.6))
    ki.append(edge(x, y, GP, LW, cls="draw", d=tk))
ki.append(bold(180, 224, "every arrow must point forward", 15, LIME, cls="fade", d=t_fwd))
ki.append(g("pop", t_pat, f'<rect x="40" y="240" width="280" height="40" rx="12" fill="{LIME}"/>'
            + bold(180, 266, "Topological Sort, Part 16", 16, G)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Card: neighbours are enough ----------
C = card("Neighbours are enough")
t_each = at(C, "If each word")
t_whole = at(C, "the whole list")
t_two = at(C, "And two neighbours")
t_so = at(C, "So the arrows")
NX = 36
nb = [word_list(x=NX, y0=12, dy=36)]
for i in range(6):
    y = list_y(i, 12, 36) + LCH + 6
    nb.append(g("pop", t_each + 0.2 * i, bold(NX - 16, y + 4, "✓", 14, LIME)))
# the long arc: first word to last word
y1, y2 = list_y(0, 12, 36) + 12, list_y(6, 12, 36) + 12
nb.append(g("fade", t_whole, f'<path d="M{NX + 96} {y1} C{NX + 150} {y1 + 40} {NX + 150} {y2 - 40} {NX + 104} {y2}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + f'<path d="M{NX + 98} {y2 + 1} l9 -8 l3 9 z" fill="{LIME}"/>'))
px = 196
nb.append(g("up", t_two, f'<rect x="{px - 8}" y="40" width="164" height="160" rx="12" fill="{P}"/>'
            + word(px + 20, 54, "tore", 26, 26, 3, fs=15) + word(px + 20, 86, "toe", 26, 26, 3, fs=15)
            + cell(px + 20 + 2 * 29, 54, 26, 26, "r", "hit", 15) + cell(px + 20 + 2 * 29, 86, 26, 26, "e", "hit", 15)
            + txt(px + 74, 138, "in order exactly when", 13, MUT) + bold(px + 74, 162, "r comes before e", 15, LIME)
            + txt(px + 74, 186, "one arrow says it all", 13, LW)))
nb.append(caption("The arrows hold every rule.", t_so + 0.4, y=286))
figs["Neighbours"] = "\n".join(nb)

# ---------- Card: the walk, reading the arrows ----------
C = card("Seven words give")
RX, RY0, RDY = 22, 14, 36
RP = pentagon(262, 120, 70)
for c, (x, y) in RP.items():
    assert 20 <= y - NR and y + NR <= 200 and x + NR <= 350, (c, x, y)
ra = [f'<rect x="8" y="6" width="124" height="270" rx="12" fill="{P}"/>', word_list(x=RX, y0=RY0, dy=RDY)]
ra.append("".join(node(c, RP) for c in ANSWER))
pair_phr = ["Stet and to", "To is the start", "Tore and toe", "Toe and ore", "Ore and rot", "Rot and roe"]
rule_phr = {("s", "t"): "s before t", ("r", "e"): "r before e", ("t", "o"): "t before o",
            ("o", "r"): "o before r", ("t", "e"): "t before e"}
tp = [at(C, p) for p in pair_phr]
for k in range(1, len(tp)):
    assert tp[k] > tp[k - 1] + 1.2, ("pairs too close", tp)
t_end = tp[-1] + 3.0
for k, (i, kind, pos, x, y) in enumerate(PAIRS):
    t_in, t_out = tp[k] - 0.1, (tp[k + 1] - 0.35 if k + 1 < len(tp) else None)
    a, b = WORDS[i], WORDS[i + 1]
    ya, yb = list_y(i, RY0, RDY), list_y(i + 1, RY0, RDY)
    body = pair_box(i, LW, x=RX - 6, w=112, y0=RY0, dy=RDY)
    same = {j: "off" for j in range(pos)}
    body += word(RX, ya, a[:pos], states=same) + word(RX, yb, b[:pos], states=same)
    if kind == "rule":
        tr = at(C, rule_phr[(x, y)])
        hl = cell(RX + pos * 24, ya, LCW, LCH, x, "hit", 14) + cell(RX + pos * 24, yb, LCW, LCH, y, "hit", 14)
        ra.append(flash(body, t_in, t_out))
        ra.append(flash(hl, tr - 0.2, t_out))
        ra.append(flash(chip(196, 226, f"{x} before {y}", "hit", w=124, h=30, fs=16), tr - 0.1, t_out))
        ra.append(edge(x, y, RP, LIME, 3, cls="draw", d=tr))
        if t_out is not None:
            ra.append(g("fade", t_out, edge(x, y, RP, LW, 2.4)))
    else:
        tn = at(C, "gives nothing")
        ra.append(flash(body + ghost(RX + pos * 24, ya, LCW, LCH, LIME), t_in, t_out))
        ra.append(flash(bold(254, 247, "to starts tore: no rule", 14, MUT), tn - 0.3, t_out))
ra.append(caption("5 arrows, each read once", tp[-1] + 2.4, y=290))
figs["ReadArrows"] = "\n".join(ra)

# ---------- Card: the walk, ordering the letters ----------
C = card("Count, take")
KP = pentagon(180, 102, 68)
for c, (x, y) in KP.items():
    assert y - 13 - 9.5 >= 10 and y + NR <= 178, (c, y)
t_count = at(C, "Count the arrows")
t_none = at(C, "Only s has")
take_t = {"s": at(C, "Take s"), "t": at(C, "Take t"), "o": at(C, "Take o"), "r": at(C, "Take r"), "e": at(C, "Take e")}
drop_t = {("s", "t"): at(C, "t drops"), ("t", "o"): at(C, "o drops"), ("t", "e"): at(C, "e drops to one"),
          ("o", "r"): at(C, "r drops"), ("r", "e"): at(C, "e drops to zero")}
t_order = at(C, "The order is")
QX, QY, OX, OY, OW = 74, 186, 58, 240, 42
ow = [txt(14, QY + 19, "ready", 13, MUT, anchor="start", cls="fade", d=t_none - 0.2),
      txt(14, OY + 21, "order", 13, MUT, anchor="start", cls="fade", d=t_none - 0.2)]
for i in range(5):
    ow.append(g("fade", t_none - 0.2, ghost(OX + i * (OW + 6), OY, OW, 30)))
start = EV[0][1]
counts = {c: [(start[c], t_count + 0.25 * i)] for i, c in enumerate(ANSWER)}
join_t = {"s": t_none}
prev_take = None
for e in EV[1:]:
    _, v, drops, q_after = e
    T = take_t[v]
    for d, cnt, joined in drops:
        td = drop_t[(v, d)]
        assert td > T + 0.3, (v, d)
        counts[d].append((cnt, td))
        if joined:
            join_t[d] = td + 0.4
# arrows fade when their source is taken
for a in ANSWER:
    for b in AFTER[a]:
        ow.append(edge(a, b, KP, LW, cls="gone", d=take_t[a] + 0.3))
for c in ANSWER:
    ow.append(node(c, KP))
    ow.append(g("fade", take_t[c], node(c, KP, "done")))
    seq = counts[c]
    vals = [badge(c, KP, n) for n, _ in seq]
    ow.append(g("pop", seq[0][1], vals[0]) if len(seq) == 1 else
              staged([g("pop", seq[0][1], vals[0])] + vals[1:], [None] + [t for _, t in seq[1:]]))
    ow.append(g("fade", take_t[c], badge(c, KP, 0, "done")))
# the ready queue holds one letter at a time here: it joins, then is taken
for c in ANSWER:
    assert join_t[c] < take_t[c] - 0.3, (c, join_t[c], take_t[c])
    ow.append(flash(cell(QX, QY, 34, 30, c, "on", 17), join_t[c], take_t[c] - 0.05))
ow.append(flash(node_ring("s", KP), t_none, take_t["s"]))
for i, c in enumerate(ANSWER):
    ow.append(g("pop", take_t[c] + 0.1, cell(OX + i * (OW + 6), OY, OW, 30, c, "hit", 17)))
ow.append(txt(QX, QY + 20, "empty", 13, MUT, anchor="start", cls="fade", d=take_t["e"] + 0.2))
ow.append(bold(352, QY + 20, "all 5 placed", 14, LIME, anchor="end", cls="fade", d=t_order))
figs["OrderWalk"] = "\n".join(ow)

# ---------- Card: a word before its own start ----------
C = card("A word before its own")
t_say = at(C, "Say tore")
t_start = at(C, "To is the start")
t_first = at(C, "so it must")
t_fix = at(C, "No order")
t_ret = at(C, "Return an empty")
bx0 = 60
bs = [g("up", t_say, word(bx0, 40, "tore", 40, 36, 6, fs=20) + word(bx0, 90, "to", 40, 36, 6, fs=20))]
bs.append(txt(bx0 - 10, 64, "1", 13, MUT, anchor="end", cls="fade", d=t_say) + txt(bx0 - 10, 114, "2", 13, MUT, anchor="end", cls="fade", d=t_say))
bs.append(flash(word(bx0, 40, "to", 40, 36, 6, {0: "hit", 1: "hit"}, 20) + word(bx0, 90, "to", 40, 36, 6, {0: "hit", 1: "hit"}, 20)
                + ghost(bx0 + 92, 90, 40, 36, LIME) + ghost(bx0 + 138, 90, 40, 36, LIME), t_start))
bs.append(bold(180, 160, "to is the start of tore", 14, LIME, cls="fade", d=t_start + 0.3))
bs.append(g("fade", t_first, bold(180, 186, "so to must come first", 14, LW)))
bs.append(g("pop", t_fix, f'<g class="shake" style="--d:{t_fix + 0.3:.2f}s">' + word(bx0, 90, "to", 40, 36, 6, {0: "bad", 1: "bad"}, 20) + "</g>"))
bs.append(bold(180, 214, "✗ no letter order can fix it", 14, CORAL, cls="fade", d=t_fix + 0.2))
bs.append(g("pop", t_ret, f'<rect x="100" y="232" width="160" height="40" rx="10" fill="{CORAL}"/>'
            + bold(180, 258, 'return ""', 17, INK, code=True)))
figs["BadStart"] = "\n".join(bs)

# ---------- Card: arrows in a loop ----------
C = card("Arrows in a loop")
t_now = at(C, "Now take")
t_they = at(C, "They give")
t_rr = [at(C, "t before o"), at(C, "o before r"), at(C, "r before t")]
t_e = at(C, "Only e has")
t_take = at(C, "so take it")
t_nothing = at(C, "Then nothing")
t_left = at(C, "three letters")
t_loopw = at(C, "in a loop")
t_ret = at(C, "so return")
LP = {"t": (90, 80), "o": (200, 80), "r": (145, 160), "e": (290, 120)}
lo = []
for k, w in enumerate(LOOP_WORDS):
    lo.append(g("up", t_now + 0.25 * k, word(16 + k * 86, 10, w, 22, 24, 2, fs=14)))
for (a, b), t in zip(LOOP_RULES, t_rr):
    lo.append(edge(a, b, LP, LW, cls="draw", d=t))
lo.append("".join(node(c, LP) for c in "tore"))
st = LOOP_EV[0][1]
for c in "tore":
    lo.append(g("pop", t_e - 0.2 if c == "e" else t_rr[-1] + 0.6, badge(c, LP, st[c])))
lo.append(flash(node_ring("e", LP), t_e, t_take + 0.3))
lo.append(g("fade", t_take, node("e", LP, "done") + badge("e", LP, 0, "done")))
lo.append(txt(14, 220, "order", 13, MUT, anchor="start", cls="fade", d=t_take - 0.2))
lo.append(g("pop", t_take + 0.1, cell(66, 202, 34, 28, "e", "hit", 16)))
for i in range(3):
    lo.append(g("fade", t_take - 0.2, ghost(106 + i * 40, 202, 34, 28)))
lo.append(bold(352, 221, "ready: none", 14, MUT, anchor="end", cls="fade", d=t_nothing))
for c in "tor":
    lo.append(g("fade", t_left, node(c, LP, "bad") + badge(c, LP, 1, "bad")))
for a, b in LOOP_RULES:
    lo.append(g("fade", t_loopw, edge(a, b, LP, CORAL, 3)))
lo.append(g("pop", t_ret, f'<rect x="60" y="244" width="240" height="40" rx="10" fill="{CORAL}"/>'
            + bold(180, 270, '1 of 4 placed: return ""', 15, INK)))
figs["Loop"] = "\n".join(lo)

# ---------- Card: watch out, every letter must appear ----------
C = card("Every letter must")
t_none = at(C, "To and toe")
t_bug = at(C, "A common bug")
t_but = at(C, "But t, o")
t_start = at(C, "Start with")
wo = [g("up", t_none - 0.2, word(110, 12, "to", 28, 28, 3, fs=16) + word(110, 46, "toe", 28, 28, 3, fs=16))]
wo.append(bold(250, 50, "no arrows", 14, MUT, cls="fade", d=t_none + 0.6))
wo.append(g("up", t_bug, f'<rect x="8" y="92" width="168" height="150" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
            + txt(92, 116, "letters from arrows", 13, MUT) + bold(92, 146, "none found", 14, LW)
            + bold(92, 186, 'returns ""', 16, CORAL, code=True) + bold(92, 220, "✗ says impossible", 13, CORAL)))
wo.append(g("up", t_but, f'<rect x="184" y="92" width="168" height="150" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(268, 116, "letters from words", 13, MUT)))
for i, c in enumerate("toe"):
    wo.append(g("pop", t_but + 0.3 + 0.2 * i, cell(222 + i * 32, 130, 28, 28, c, "on", 16)))
wo.append(g("fade", t_but + 1.2, bold(268, 186, 'returns "toe"', 16, LIME, code=True) + bold(268, 220, "✓ any order of t, o, e", 13, LIME)))
wo.append(caption("Start with every letter of every word.", t_start + 0.3, y=272))
figs["WatchOut"] = "\n".join(wo)

# ---------- Code cards, built from solution.py itself ----------
KW = {"def", "for", "in", "return", "if", "not", "else", "and", "is", "None"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else (MUT if tok.startswith('"') else LW)
        if parts and (parts[-1][1] == col or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def source_lines(func):
    src = SRC.split("\n")
    s0 = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[s0]]
    for l in src[s0 + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


def code_window(lines, y0=10, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 292, (y0, h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * 7.85 <= 346, ("code line too wide", parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


C = card("First, read one rule")
RL = source_lines("read_rules")
assert len(RL) == 12, len(RL)
t_check = at(C, "check for")
t_find = at(C, "Then find")
figs["CodeRules"] = (code_window(RL, y0=8, lh=18, hl=(4, 5), hl_d=t_check) + "\n"
                     + g("fade", t_find, f'<rect x="14" y="{8 + 44 + 6 * 18 - 15}" width="332" height="{5 * 18 + 2}" rx="5" fill="none" stroke="{LIME}" stroke-width="1.8"/>')
                     + "\n" + caption("Stop at the first difference.", t_find + 0.6, y=276, color=MUT, fs=14))

C = card("Then sort the letters")
AO = source_lines("alien_order")
assert len(AO) == 9, len(AO)
t_topo = at(C, "Otherwise, run")
t_left = at(C, "If some letters")
figs["CodeOrder"] = (code_window(AO, y0=8, lh=20, hl=(5,), hl_d=t_topo) + "\n"
                     + g("fade", t_left, f'<rect x="14" y="{8 + 44 + 6 * 20 - 15}" width="332" height="{2 * 20 + 2}" rx="5" fill="none" stroke="{CORAL}" stroke-width="1.8"/>'))
figs["CodeOrder"] += "\n" + g("up", t_topo + 0.4, f'<rect x="8" y="232" width="344" height="52" rx="12" fill="{LIME}"/>'
                              + bold(180, 254, "topo_order: Kahn's method,", 14, G) + bold(180, 274, "the loop from Coding Patterns, Part 16", 13, G))

# ---------- Card: the cost ----------
C = card("One pass over the words")
t_read = at(C, "Reading the rules")
t_20k = at(C, "under twenty thousand")
t_sort = at(C, "Then the sort")
co = [g("up", 0.3, f'<rect x="8" y="8" width="344" height="74" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
          + txt(22, 32, "try every order", 14, MUT, anchor="start") + bold(338, 32, "26 letters", 14, MUT, anchor="end")
          + bold(180, 64, f"{F26:,}", 13, CORAL, code=True))]
co.append(g("up", t_read, f'<rect x="8" y="94" width="344" height="74" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(22, 118, "read the rules", 14, MUT, anchor="start") + txt(338, 118, "99 pairs", 14, MUT, anchor="end")))
co.append(bold(180, 152, "under 20,000 looks", 18, LIME, cls="fade", d=t_20k))
co.append(g("up", t_sort, f'<rect x="8" y="180" width="344" height="74" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(22, 204, "sort the letters", 14, MUT, anchor="start")
            + bold(180, 238, "26 letters + 99 arrows", 18, LIME)))
co.append(caption("From a 27 digit number to thousands.", t_sort + 1.6, y=284))
figs["Cost"] = "\n".join(co)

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

# the code on the cards must match the tested file line for line
src_lines = SRC.split("\n")
for l in CODE_SHOWN:
    assert l in src_lines, l
print(len(figs), "figures;", "narration timings" if WORDS_T else "estimated timings")
