"""Generate the lc-letter-combinations-of-a-phone-number short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-letter-combinations-of-a-phone-number/figures.py src/components/shorts/figures/lc-letter-combinations-of-a-phone-number
Walk timings come from the short's audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (KEYS, grow_rounds, letter_combinations, letters_by_formula,  # noqa: E402
                      trace)

OUT = sys.argv[1]
SLUG = "lc-letter-combinations-of-a-phone-number"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

WORDS57 = letter_combinations("57")
assert WORDS57 == ["jp", "jq", "jr", "js", "kp", "kq", "kr", "ks", "lp", "lq", "lr", "ls"]
ROUNDS = grow_rounds("7979")
assert [len(r) for r in ROUNDS] == [1, 4, 16, 64, 256]
HELD = sum(len(w) for w in ROUNDS[-2])
assert HELD == 192
EV = trace("57")
assert len(EV) == 42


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


KW = {"def", "for", "in", "return", "if", "elif", "not", "else"}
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


def tile(x, y, w, h, s, state="on", fs=15, cls="", d=None):
    return cell(x, y, w, h, s, state, fs, cls, d)


def key(x, y, w, h, digit, letters, fill=MID, ink=LW, cls="", d=None):
    """A phone key: the digit on top, its letters under it."""
    body = (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="12" fill="{fill}"/>'
            + bold(x + w / 2, y + h * 0.5, digit, 21, ink))
    if letters:
        body += txt(x + w / 2, y + h - 9, " ".join(letters), 14, ink, extra=' class="code"')
    return g(cls, d, body) if cls else body


def bar(x, y, w, h, col, t, rx=4):
    return f'<rect class="grow" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" width="{w:.1f}" height="{h}" rx="{min(rx, w / 2):g}" fill="{col}"/>'


figs = {}

# ---------- Cover ----------
cv = [key(92, 12, 76, 56, "5", KEYS["5"], LW, G), key(192, 12, 76, 56, "7", KEYS["7"], LW, G),
      txt(180, 90, "every string they could stand for", 13, MUT)]
for i, w in enumerate(WORDS57):
    x, y = 30 + 76 * (i % 4), 100 + 46 * (i // 4)
    cv.append(g("pop", 0.3 + 0.07 * i, tile(x, y, 68, 38, w, "on", 18)))
cv.append(caption("12 strings", 1.4, y=274, fs=17))
figs["Cover"] = "\n".join(cv)

# ---------- The keypad ----------
C = card("Each key holds three")
k_keys = at(C, "keys from two to nine")
k_three = at(C, "most of them hold three")
k_four = at(C, "seven and nine hold four")
k_given = at(C, "you are given")
PAD = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["*", "0", "#"]]
kp = []
for r, row_ in enumerate(PAD):
    for c, dg in enumerate(row_):
        x, y = 36 + 98 * c, 8 + 60 * r
        kp.append(f'<rect x="{x}" y="{y}" width="92" height="54" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
        if dg not in KEYS:
            kp.append(bold(x + 46, y + 34, dg, 19, MUT))
            continue
        kp.append(bold(x + 46, y + 26, dg, 19, MUT))
        kp.append(g("fade", k_keys + 0.08 * (int(dg) - 2), key(x, y, 92, 54, dg, KEYS[dg], MID, LW)))
        if len(KEYS[dg]) == 3:
            kp.append(g("fade", k_three + 0.07 * (int(dg) - 2), key(x, y, 92, 54, dg, KEYS[dg], LW, G)))
        else:
            kp.append(g("pop", k_four, key(x, y, 92, 54, dg, KEYS[dg], LIME, G)))
kp.append(g("fade", k_given, bold(180, 278, "input: digits from 2 to 9", 15, LIME)))
figs["Keypad"] = "\n".join(kp)

# ---------- One letter per key ----------
C = card("Pick one letter")
o_press = at(C, "say you press")
o_five = at(C, "five holds")
o_seven = at(C, "seven holds")
o_take = at(C, "take one letter from each")
o_jp = at(C, "j then p")
o_all = at(C, "return them all")
op = [g("fade", 0.2, key(16, 14, 70, 50, "5", [], MID, LW) + key(16, 76, 70, 50, "7", [], MID, LW)),
      g("pop", o_press + 0.3, key(16, 14, 70, 50, "5", [], LW, G)), g("pop", o_press + 0.8, key(16, 76, 70, 50, "7", [], LW, G))]
FX = [112 + 56 * i for i in range(4)]
for i, ch in enumerate(KEYS["5"]):
    op.append(tile(FX[i], 18, 48, 42, ch, "panel", 20, "pop", o_five + 0.2 + 0.2 * i))
for i, ch in enumerate(KEYS["7"]):
    op.append(tile(FX[i], 80, 48, 42, ch, "panel", 20, "pop", o_seven + 0.2 + 0.2 * i))
op.append(tile(FX[0], 18, 48, 42, "j", "hit", 20, "pop", o_take))
op.append(tile(FX[0], 80, 48, 42, "p", "hit", 20, "pop", o_take + 0.45))
op.append(g("pop", o_jp + 0.3, bold(50, 168, "→", 22, LIME) + tile(80, 140, 72, 42, "jp", "hit", 21)
            + bold(166, 167, "one string", 15, LIME, anchor="start")))
for i, w in enumerate(WORDS57):
    op.append(tile(64 + 58 * (i % 4), 194 + 32 * (i // 4), 52, 27, w, "on", 15, "pop", o_all + 0.07 * i))
figs["OnePerKey"] = "\n".join(op)

# ---------- The rules ----------
C = card("At most four keys")
r_digits = at(C, "one to four digits")
r_four = at(C, "four keys with four")
r_256 = at(C, "two hundred and fifty six")
r_small = at(C, "that is small")
r_every = at(C, "every single one")
ru = [txt(180, 22, "most strings for each number of keys", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
BASE, TALL = 222, 160
whens = [r_four, r_four + 0.45, r_four + 0.9, r_256]
ru.append(line(24, BASE, 336, BASE, MUT, 1.5))
for i, v in enumerate([4, 16, 64, 256]):
    x = 44 + 74 * i
    h = TALL * v / 256
    ru.append(g("up", whens[i], f'<rect x="{x}" y="{BASE - h:.1f}" width="52" height="{h:.1f}" rx="{min(3, h / 2):g}" fill="{LIME if i == 3 else MUT}"/>'
                + bold(x + 26, BASE - h - 8, str(v), 15, LIME if i == 3 else MUT)))
    ru.append(bold(x + 26, BASE + 20, f"{i + 1}", 15, LW, cls="fade", d=r_digits + 0.2 * i))
ru.append(txt(180, 262, "keys pressed, all with four letters", 13, MUT, cls="fade", d=r_digits))
ru.append(caption("All of them must be returned.", r_every, y=286, fs=14))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: the second key ----------
C = card("What happens when a second")
s_three = at(C, "three strings")
s_seven = at(C, "press seven")
s_j = at(C, "look at j")
s_many = at(C, "how many longer")
s_k = at(C, "and from k")
sk = [txt(16, 22, "with key 5 only", 13, MUT, anchor="start", cls="fade", d=0.3)]
SX = [44, 154, 264]
for i, ch in enumerate(KEYS["5"]):
    sk.append(tile(SX[i], 36, 52, 46, ch, "on", 22, "pop", s_three + 0.2 * i))
sk.append(g("up", s_seven, key(244, 116, 100, 56, "7", KEYS["7"], LW, G)))
for x, t_tile, t_box, lab, ch, i in [(24, s_j, s_many, "j", "j", 0), (134, s_k, s_k + 0.3, "k", "k", 1)]:
    sk.append(tile(SX[i], 36, 52, 46, ch, "hit", 22, "pop", t_tile))
    sk.append(line(SX[i] + 26, 82, SX[i] + 26, 184, LIME, 2.5, "draw", t_box - 0.2))
    sk.append(g("pop", t_box, f'<rect x="{x}" y="188" width="92" height="56" rx="12" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 5"/>'
                + bold(x + 46, 224, "?", 26, LIME)))
    sk.append(txt(x + 46, 268, "starting " + lab, 13, MUT, cls="fade", d=t_box))
figs["SecondKey"] = "\n".join(sk)

# ---------- The obvious way: two loops ----------
C = card("Write one loop for each")
w_first = at(C, "the first loop")
w_second = at(C, "a second loop")
w_holds = at(C, "it holds j")
w_in = [at(C, "with p q r and s", 1), at(C, "with p q r and s", 2), at(C, "with p q r and s", 3), at(C, "with p q r and s", 5)]
w_k = at(C, "moves to k", 2)
w_l = at(C, "then l", 1)
w_end = at(C, "twelve strings")
tl = [txt(16, 36, "loop 1", 13, MUT, anchor="start", cls="fade", d=w_first),
      txt(16, 92, "loop 2", 13, MUT, anchor="start", cls="fade", d=w_second)]
LX = [88 + 58 * i for i in range(4)]
for i, ch in enumerate(KEYS["5"]):
    tl.append(tile(LX[i], 14, 48, 38, ch, "panel", 19, "pop", w_first + 0.15 * i))
for i, ch in enumerate(KEYS["7"]):
    tl.append(tile(LX[i], 70, 48, 38, ch, "panel", 19, "pop", w_second + 0.15 * i))


def ring(x, y, t, t_out=None, w=48, h=38):
    return life(f'<rect x="{x - 3}" y="{y - 3}" width="{w + 6}" height="{h + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>', t, t_out, "pop")


row_t = [w_holds, w_k, w_l]
# loop 1 ring: one letter at a time
for i in range(3):
    tl.append(ring(LX[i], 14, row_t[i], row_t[i + 1] if i < 2 else None))
# loop 2 ring steps through the four letters for each first letter
inner = [w_in] + [[t0 + 0.25 + 0.18 * j for j in range(4)] for t0 in (w_k, w_l)]
assert inner[1][-1] < w_l, (inner[1][-1], w_l)
flat = [t for row_ in inner for t in row_]
assert all(b > a for a, b in zip(flat, flat[1:])), flat
for n, t in enumerate(flat):
    j = n % 4
    tl.append(ring(LX[j], 70, t, flat[n + 1] if n + 1 < len(flat) else None))
tl.append(txt(180, 140, "strings made", 13, MUT, cls="fade", d=w_in[0]))
for n, w in enumerate(WORDS57):
    x, y = 64 + 58 * (n % 4), 150 + 36 * (n // 4)
    tl.append(tile(x, y, 52, 30, w, "on", 16, "pop", flat[n] + 0.1))
tl.append(caption("3 times 4 = 12 strings", max(w_end, flat[-1] + 0.3), y=282))
figs["TwoLoops"] = "\n".join(tl)

# ---------- The obvious way: three loops ----------
C = card("Three keys need three")
h_third = at(C, "press a third key")
h_inside = at(C, "third loop inside")
h_fourth = at(C, "a fourth key")
h_deep = at(C, "one level deeper")
src_lines = SRC.split("\n")


def src_block(start_text, n):
    i = next(i for i, l in enumerate(src_lines) if l.strip() == start_text)
    block = src_lines[i:i + n]
    CODE_SHOWN.extend(block)
    base = len(block[0]) - len(block[0].lstrip())
    return [((len(l) - len(l.lstrip()) - base) // 4, colour_line(l)) for l in block]


THREE = src_block("elif len(digits) == 3:", 5)
assert THREE[-1][0] == 4, THREE
th = [code_window(THREE, y0=8, lh=24, d0=0.2)]
th.append(life(f'<rect x="14" y="{8 + 44 + 3 * 24 - 17}" width="332" height="23" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>', h_inside, h_fourth, "pop"))
FOUR = src_block("for d in KEYS[digits[3]]:", 1)
CODE_SHOWN.append(next(l for l in src_lines if l.strip() == "words.append(a + b + c + d)"))
th.append(g("up", h_fourth, f'<rect x="8" y="190" width="344" height="70" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(22, 214, "a fourth key, one more level:", 13, CORAL, anchor="start")
            + txt(22 + 64, 236, "for d in KEYS[digits[3]]:", 13, LW, anchor="start", extra=' class="code"')
            + txt(22 + 80, 254, "words.append(a + b + c + d)", 13, LW, anchor="start", extra=' class="code"')))
th.append(caption("The code grows with the input.", h_deep, y=284, color=CORAL))
figs["ThreeLoops"] = "\n".join(th)

# ---------- The cost: ten loops ----------
C = card("The loops are fixed")
n_only = at(C, "only known when")
n_one = at(C, "one two three and four", 0)
n_each = [at(C, "one two three and four", w) for w in (0, 1, 2, 4)]
n_ten = at(C, "ten loops")
n_fifth = at(C, "a fifth key")
tn = [txt(180, 22, "one block of code per length", 14, LW, extra=' font-weight="600"', cls="fade", d=n_only)]
for n in range(1, 5):
    x = 10 + 70 * (n - 1)
    body = ""
    for lv in range(n):
        body += (f'<rect x="{x + 7 * lv}" y="{62 + 30 * lv}" width="{62 - 7 * lv}" height="24" rx="5" fill="{LW}"/>'
                 + bold(x + 7 * lv + (62 - 7 * lv) / 2, 79 + 30 * lv, "for", 13, G, code=True))
    tn.append(g("up", n_each[n - 1], bold(x + 31, 50, f"{n} key" + ("s" if n > 1 else ""), 13, MUT) + body))
ghost = "".join(f'<rect x="{290 + 5 * lv}" y="{62 + 30 * lv}" width="{62 - 5 * lv}" height="24" rx="5" fill="none" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 4"/>' for lv in range(5))
tn.append(g("fade", n_fifth, bold(321, 50, "5 keys", 13, CORAL) + ghost))
tn.append(g("pop", n_ten, panel(40, 222, 280, 36, LIME, rx=10) + bold(180, 246, "1 + 2 + 3 + 4 = 10 loops", 16, LIME)))
tn.append(caption("A fifth key would need a new block.", n_fifth + 0.4, y=283, color=CORAL, fs=14))
figs["TenLoops"] = "\n".join(tn)

# ---------- A better way: grow a list ----------
C = card("Grow a list, one key")
g_one = at(C, "one loop goes over")
g_empty = at(C, "one empty string")
g_five = at(C, "for five")
g_three = at(C, "giving three strings")
g_seven = at(C, "for seven")
g_each = at(C, "to each of those three")
g_all = at(C, "holds all twelve")
gl = [txt(348, 36, 'input "57"', 14, LIME, anchor="end", extra=' class="code"', cls="fade", d=0.2),
      txt(12, 36, "start", 13, MUT, anchor="start", cls="fade", d=g_empty),
      tile(146, 14, 68, 32, "\"\"", "on", 17, "pop", g_empty)]
CX = [90, 195, 300]
gl.append(txt(12, 108, "key 5", 13, MUT, anchor="start", cls="fade", d=g_five))
for i, ch in enumerate(KEYS["5"]):
    gl.append(line(180, 46, CX[i], 84, MUT, 1.5, "draw", g_five + 0.3 * i))
    gl.append(tile(CX[i] - 28, 86, 56, 32, ch, "on", 17, "pop", g_five + 0.3 * i + 0.25))
gl.append(txt(12, 154, "key 7", 13, MUT, anchor="start", cls="fade", d=g_seven))
for i in range(3):
    t0 = g_each + 0.35 * i
    gl.append(line(CX[i], 118, CX[i], 136, MUT, 1.5, "draw", t0))
    for j in range(4):
        gl.append(tile(CX[i] - 28, 138 + 29 * j, 56, 25, grow_rounds("57")[2][4 * i + j], "hit", 15, "pop", t0 + 0.1 * j))
gl.append(caption("The list holds all 12.", g_all, y=278))
figs["GrowList"] = "\n".join(gl)

# ---------- Its cost: the whole list ----------
C = card("A whole list of unfinished")
m_round = at(C, "each round builds")
m_four = at(C, "grows to four")
m_16 = at(C, "then sixteen")
m_64 = at(C, "then sixty four")
m_256 = at(C, "then two hundred and fifty six")
m_last = at(C, "while the last list")
m_held = at(C, "still held")
lm = [txt(180, 22, "strings in the list, four keys of four", 14, LW, extra=' font-weight="600"', cls="fade", d=m_round)]
rows = [("start", 1, m_round + 0.3), ("key 1", 4, m_four), ("key 2", 16, m_16), ("key 3", 64, m_64), ("key 4", 256, m_256)]
for i, (lab, v, t) in enumerate(rows):
    y = 40 + 36 * i
    w = max(2, 236 * v / 256)
    lm.append(txt(12, y + 18, lab, 13, MUT, anchor="start", cls="fade", d=t))
    lm.append(bar(62, y, w, 26, MUT if v < 64 else LW, t, rx=4))
    if v == 256:
        lm.append(bold(62 + w - 8, y + 18, str(v), 15, G, anchor="end", cls="fade", d=t + 0.7))
    else:
        lm.append(bold(62 + w + 8, y + 18, str(v), 15, LW, anchor="start", cls="fade", d=t + 0.5))
lm.append(bar(62, 148, 236 * 64 / 256, 26, CORAL, m_held - 0.3))
lm.append(g("pop", m_held, bold(62 + 59 + 36, 166, "still held", 14, CORAL, anchor="start")))
lm.append(g("fade", m_last, f'<rect x="56" y="144" width="248" height="70" rx="8" fill="none" stroke="{CORAL}" stroke-width="2"/>'))
lm.append(caption("Old list and new list, together.", m_held + 0.5, y=252, color=CORAL, fs=14))
lm.append(caption("Bars drawn to scale.", m_round + 0.6, y=280, color=MUT, fs=13))
figs["ListMemory"] = "\n".join(lm)

# ---------- The key idea ----------
C = card("One call per key")
i_step = at(C, "write the step")
i_try = at(C, "tries each letter")
i_calls = at(C, "calls itself")
i_keep = at(C, "keep one path")
i_down = at(C, "add a letter going down")
i_back = at(C, "take it off coming back")
i_name = at(C, "this is the backtracking")
ki = []
for lv, (lab, what, t) in enumerate([("place(0)", "key 5: try j k l", i_step), ("place(1)", "key 7: try p q r s", i_calls + 0.2),
                                     ("place(2)", "no key left: save", i_calls + 1.0)]):
    x, y = 12 + 26 * lv, 8 + 46 * lv
    ki.append(g("up", t, f'<rect x="{x}" y="{y}" width="{336 - 52 * lv}" height="36" rx="9" fill="{P}" stroke="{LIME if lv < 2 else MUT}" stroke-width="2"/>'
                + bold(x + 12, y + 23, lab, 14, LIME, anchor="start", code=True)))
    ki.append(txt(x + 92, y + 23, what, 13, LW, anchor="start", cls="fade", d=max(t + 0.2, i_try if lv == 0 else 0)))
ki.append(line(30, 44, 30, 68, LW, 2, "draw", i_calls))
ki.append(line(56, 90, 56, 114, LW, 2, "draw", i_calls + 0.8))
ki.append(txt(92, 172, "path", 13, MUT, anchor="end", cls="fade", d=i_keep))
for i in range(2):
    ki.append(slot(104 + 46 * i, 148, 40, 38, cls="fade", d=i_keep + 0.1 * i))
# drop alone does not hide a tile before its delay, so a fade with the same delay wraps it
ki.append(life(g("drop", i_down, tile(103, 147, 42, 40, "j", "on", 20)), i_down, i_back + 0.9))
ki.append(life(g("drop", i_down + 0.6, tile(149, 147, 42, 40, "p", "on", 20)), i_down + 0.6, i_back))
ki.append(life(bold(206, 172, "going down: add", 13, LIME, anchor="start"), i_down, i_back - 0.1))
ki.append(g("fade", i_back + 0.1, bold(206, 172, "coming back: pop", 13, CORAL, anchor="start")))
ki.append(g("pop", i_name, panel(40, 208, 280, 76, LIME, rx=14) + bold(180, 242, "backtracking", 22, LIME)
            + bold(180, 268, "Coding Patterns, part 18", 14, LW)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- The tree ----------
FIRST = list(KEYS["5"])
LEAF = {w: 22 + 28.7 * i for i, w in enumerate(WORDS57)}


def tpos(p, ys):
    if len(p) == 0:
        return 180, ys[0]
    if len(p) == 1:
        xs = [x for w, x in LEAF.items() if w[0] == p]
        return sum(xs) / len(xs), ys[1]
    return LEAF[p], ys[2]


def node(p, ys, fill=LW, ink=G):
    x, y = tpos(p, ys)
    return (f'<circle cx="{x:g}" cy="{y}" r="12" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 5}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{p[-1]}</text>')


def root(ys):
    x, y = tpos("", ys)
    return f'<rect x="{x - 22:g}" y="{y - 11}" width="44" height="22" rx="11" fill="{LW}"/>' + bold(x, y + 5, "start", 12, G)


ALL_NODES = FIRST + WORDS57

C = card("Every path down the tree")
p_level = at(C, "each key is one level")
p_branch = at(C, "each letter is one branch")
p_path = at(C, "a path from top")
p_answer = at(C, "so it is one answer")
p_every = at(C, "every path is walked")
p_queens = at(C, "unlike the queens")
p_cut = at(C, "no branch is ever cut")
YS = (48, 130, 214)
pt = [txt(12, 22, "row 1: key 5", 13, MUT, anchor="start", cls="fade", d=p_level),
      txt(12, 40, "row 2: key 7", 13, MUT, anchor="start", cls="fade", d=p_level + 0.3)]
for p in ALL_NODES:
    t = (p_branch if len(p) == 1 else p_branch + 0.6) + 0.04 * ALL_NODES.index(p)
    (px, py), (x, y) = tpos(p[:-1], YS), tpos(p, YS)
    pt.append(line(px, py, x, y, MUT, 1.5, "draw", t))
for a, b in [("", "k"), ("k", "kr")]:
    (px, py), (x, y) = tpos(a, YS), tpos(b, YS)
    pt.append(line(px, py, x, y, LIME, 5, "draw", p_path + 0.5 * len(a)))
pt.append(root(YS))
for p in ALL_NODES:
    t = (p_branch + 0.2 if len(p) == 1 else p_branch + 0.8) + 0.04 * ALL_NODES.index(p)
    pt.append(g("pop", t, node(p, YS)))
pt.append(g("pop", p_path + 0.3, node("k", YS, LIME)))
pt.append(g("pop", p_path + 0.9, node("kr", YS, LIME)))
pt.append(g("pop", p_answer, bold(LEAF["kr"], 246, "kr", 15, LIME, code=True)))
for i, w in enumerate(WORDS57):
    if w != "kr":
        pt.append(g("pop", p_every + 0.12 * i, node(w, YS, LIME) + bold(LEAF[w], 246, w, 13, LW, code=True)))
pt.append(caption("All 12 ends are answers.", p_cut, y=282))
figs["PathTree"] = "\n".join(pt)

# ---------- The walk ----------
WY = (24, 88, 154)


def walk_card(card_evs, times, before=(), caps=()):
    """card_evs happen at `times`; `before` are the events of earlier walk cards."""
    evs = [(e, -1) for e in before] + list(zip(card_evs, times))
    born, lit_out, found = {}, {}, {}
    path, changes, saved = "", [], 0
    for (kind, p), t in evs:
        if kind == "place":
            born[p] = t
            path = p
        elif kind == "undo":
            lit_out[path] = t
            path = p
        else:
            found[p] = t
            saved += 1
        changes.append((t, path, saved))
    out = []
    for p in ALL_NODES:
        (px, py), (x, y) = tpos(p[:-1], WY), tpos(p, WY)
        out.append(line(px, py, x, y, MID, 2))
    for p, t in born.items():
        if p in lit_out and lit_out[p] < 0:
            continue
        (px, py), (x, y) = tpos(p[:-1], WY), tpos(p, WY)
        on = line(px, py, x, y, LIME, 5, "draw", t) if t >= 0 else line(px, py, x, y, LIME, 5)
        out.append(on if p not in lit_out else g("out", lit_out[p], on))
    out.append(root(WY))
    for p in ALL_NODES:
        x, y = tpos(p, WY)
        out.append(f'<circle cx="{x:g}" cy="{y}" r="12" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                   + txt(x, y + 5, p[-1], 14, MUT, extra=' class="code"'))
    for p, t in born.items():
        out.append(life(node(p, WY), t, None, "pop"))
    for p, t in found.items():
        x, y = tpos(p, WY)
        out.append(life(node(p, WY, LIME), t, None, "pop"))
        out.append(life(bold(x, 184, p, 13, LIME, code=True), t, None, "pop"))
    # the one path, and how many strings are saved
    out.append(panel(8, 198, 344, 56, None, P, rx=10))
    out.append(txt(62, 231, "path", 14, MUT, anchor="end"))
    out.append(txt(268, 231, "saved", 14, MUT, anchor="end"))
    start = [c for c in changes if c[0] < 0]
    now = start[-1] if start else (-1, "", 0)
    later = [c for c in changes if c[0] >= 0]
    for i in range(2):
        x = 76 + 46 * i
        out.append(slot(x, 207, 40, 38))
        shown, since = (now[1][i] if len(now[1]) > i else ""), -1
        for t, s, _ in later:
            ch = s[i] if len(s) > i else ""
            if ch != shown:
                if shown:
                    out.append(life(tile(x - 1, 206, 42, 40, shown, "on", 20), since, t))
                shown, since = ch, t
        if shown:
            out.append(life(tile(x - 1, 206, 42, 40, shown, "on", 20), since))
    shown, since = str(now[2]), -1
    for c in later:
        if str(c[2]) != shown:
            out.append(life(bold(300, 234, shown, 22, LW, code=True), since, c[0]))
            shown, since = str(c[2]), c[0] + 0.05
    out.append(life(bold(300, 234, shown, 22, LW, code=True), since))
    for k, (t, s, col) in enumerate(caps):
        el = caption(s, t, y=282, color=col)
        if k + 1 < len(caps):
            el = g("out", caps[k + 1][0] - 0.3, el)
        out.append(el)
    return "\n".join(out)


def check_times(evs, times):
    assert len(evs) == len(times), (len(evs), len(times))
    for a, b, e in zip(times, times[1:], evs[1:]):
        assert b - a >= 0.15, (e, a, b, times)
    return times


def spread(t0, t1, n):
    step = max(0.2, (t1 - t0) / max(1, n - 1))
    return [t0 + step * i for i in range(n)]


E1, E2, E3 = EV[:13], EV[13:27], EV[27:]
assert E1[-2] == ("found", "js") and E2[0] == ("undo", "") and E2[-2] == ("found", "ks") and E3[0] == ("undo", "")

C = card("Hold j, and try")
v_start = at(C, "start with an empty")
v_j = at(C, "add j", 1)
v_p = at(C, "now add p", 2)
v_save = at(C, "save it", 0, 1)
v_off = at(C, "take p off")
v_q = at(C, "add q", 1)
v_qsave = at(C, "save it", 0, 2)
v_qoff = at(C, "take it off")
v_r = at(C, "then r", 1)
v_s = at(C, "then s", 1)
v_four = at(C, "four strings begin")
gap = min(0.45, (v_s - v_r) / 3)
T1 = check_times(E1, [v_j, v_p, v_save, v_off, v_q, v_qsave, v_qoff,
                      v_r, v_r + gap, v_r + 2 * gap, v_s, v_s + 0.4, v_s + 0.8])
figs["WalkFirst"] = walk_card(E1, T1, caps=[(at(C, "both keys"), "no key left: save the path", LIME), (v_off, "pop, try the next letter", MUT),
                                            (max(v_four, T1[-1] + 0.2), "jp, jq, jr, js saved", LIME)])

C = card("Take j off")
u_off = at(C, "j comes off")
u_k = at(C, "add k", 1)
u_try = at(C, "then try p", 2)
u_end = at(C, "last letter comes off", 2)
T2 = check_times(E2, [u_off, u_k] + spread(u_try, max(u_end + 0.3, u_try + 12 * 0.3), 12))
figs["WalkSecond"] = walk_card(E2, T2, before=E1, caps=[(u_off, "j is done: pop it", MUT), (u_k, "now k, then all of key 7", MUT),
                                                        (T2[-1] + 0.3, "8 saved so far", LIME)])

C = card("Last, the third letter")
z_off = at(C, "take k off")
z_l = at(C, "add l", 1)
z_more = at(C, "four more strings")
z_loff = at(C, "l comes off")
z_all = at(C, "all twelve")
z_empty = at(C, "empty again")
T3 = check_times(E3, [z_off, z_l] + spread(z_more, z_loff - 0.4, 12) + [z_loff + 0.2])
figs["WalkThird"] = walk_card(E3, T3, before=E1 + E2, caps=[(z_off, "pop k, take l", MUT), (max(z_all, T3[-1] + 0.2), "done: 12 saved, path empty", LIME)])

# ---------- The code ----------
C = card("One loop and one call")
c_place = at(C, "the function place")
c_past = at(C, "past the last key")
c_other = at(C, "it takes each letter")
c_add = at(C, "it adds the letter")
c_call = at(C, "calls itself")
c_pop = at(C, "pops the letter off")
i0 = next(i for i, l in enumerate(src_lines) if l.startswith("def letter_combinations("))
i1 = next(i for i in range(i0, len(src_lines)) if src_lines[i].strip() == 'words, path = [], []')
end = next(i for i in range(i1, len(src_lines)) if src_lines[i].strip() == "return words")
body = [l for l in src_lines[i1:end + 1] if l.strip()]
CODE_SHOWN.extend(body)
PL = [((len(l) - len(l.lstrip()) - 4) // 4, colour_line(l)) for l in body]
assert len(PL) == 11, len(PL)
LH, Y0 = 21, 6
cd = [code_window(PL, y0=Y0, lh=LH, d0=0.2)]


def hl(a, b, t, t_out=None):
    y = Y0 + 44 + a * LH - 15
    r = f'<rect x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(r, t, t_out)


cd.append(hl(1, 1, c_place, c_past - 0.05))
cd.append(hl(2, 4, c_past, c_other - 0.05))
cd.append(hl(5, 5, c_other, c_add - 0.05))
cd.append(hl(6, 6, c_add, c_call - 0.05))
cd.append(hl(7, 7, c_call, c_pop - 0.05))
cd.append(hl(8, 8, c_pop))
cd.append(txt(180, 290, 'KEYS holds the table: "7" gives "pqrs"', 13, MUT, extra=' class="code"', cls="fade", d=1.4))
figs["Code"] = "\n".join(cd)

# ---------- Watch out ----------
C = card("Not every key has three")
f_work = at(C, "work the letters out")
f_six = at(C, "works up to six")
f_seven = at(C, "seven loses")
f_eight = at(C, "eight gets")
f_wrong = at(C, "which is wrong")
f_table = at(C, "keep a table")
formula = next(l for l in src_lines if l.strip().startswith('first = ord("a")')).strip()
CODE_SHOWN.append(formula)
wf = [panel(8, 8, 344, 36, CORAL, rx=10, cls="fade", d=f_work),
      bold(180, 31, formula, 13, CORAL, cls="fade", d=f_work, code=True),
      txt(36, 70, "key", 13, MUT, cls="fade", d=f_work), txt(150, 70, "formula gives", 13, MUT, cls="fade", d=f_work),
      txt(280, 70, "key really has", 13, MUT, cls="fade", d=f_work)]
for i, (dg, t) in enumerate([("5", f_six), ("6", f_six + 0.35), ("7", f_seven), ("8", f_eight), ("9", f_wrong + 0.3)]):
    y = 80 + 32 * i
    got, real = letters_by_formula(dg), KEYS[dg]
    ok = got == real
    assert ok == (dg in "56")
    wf.append(g("fade", t, tile(18, y, 36, 27, dg, "on", 16) + tile(100, y, 100, 27, " ".join(got), "hit" if ok else "bad", 16)
                + bold(222, y + 20, "✓" if ok else "✗", 17, LIME if ok else CORAL) + tile(240, y, 92, 27, " ".join(real), "panel", 16)))
wf.append(g("up", f_table, panel(8, 248, 344, 38, LIME, rx=10) + bold(180, 272, 'table: "7" → "pqrs", "8" → "tuv"', 14, LIME, code=True)))
figs["WrongFormula"] = "\n".join(wf)

# ---------- The cost ----------
C = card("Same answers, far less")
q_all = at(C, "every way must write")
q_time = at(C, "time is about the same")
q_diff = at(C, "the difference is what")
q_list = at(C, "the growing list holds")
q_path = at(C, "the path holds four")
sm = [txt(180, 20, "four keys of four letters, to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 50, "strings returned by either way", 13, MUT, anchor="start", cls="fade", d=q_all),
      bar(16, 58, 328, 26, MUT, q_all + 0.1), bold(180, 76, "256 strings, both ways", 14, G, cls="fade", d=q_all + 0.8),
      g("pop", q_time, bold(180, 106, "so time is about the same", 14, LW)),
      line(16, 124, 344, 124, MID, 2),
      txt(16, 150, "letters held on the side", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=q_diff),
      txt(16, 176, "growing list", 13, MUT, anchor="start", cls="fade", d=q_list),
      bar(16, 184, 328, 28, CORAL, q_list + 0.1), bold(180, 203, f"{HELD} letters", 15, INK, cls="fade", d=q_list + 0.8),
      txt(16, 238, "one path", 13, MUT, anchor="start", cls="fade", d=q_path),
      bar(16, 246, 328 * 4 / HELD, 28, LIME, q_path + 0.1, rx=2), bold(34, 265, "4 letters", 15, LIME, anchor="start", cls="fade", d=q_path + 0.4)]
figs["SideMemory"] = "\n".join(sm)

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
SRC_LINES = [s.strip() for s in SRC.split("\n")]
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC_LINES, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
