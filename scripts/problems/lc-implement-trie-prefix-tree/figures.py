"""Generate the lc-implement-trie-prefix-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-implement-trie-prefix-tree/figures.py src/components/shorts/figures/lc-implement-trie-prefix-tree
Walk timings come from public/shorts/lc-implement-trie-prefix-tree/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (CALLS, LETTERS, Trie, TrieList, TrieSets, count_nodes, ends, insert_trace,  # noqa: E402
                      list_cost, list_scan, prefixes, run, sets_cost, starts_of, trie_cost, walk_trace)

OUT = sys.argv[1]
SLUG = "lc-implement-trie-prefix-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example, checked against the tested code ----------
WORDS = ["seat", "sell", "sea", "tea"]            # insert order of the walk
CALLS_EX = [("insert", "seat"), ("search", "sea"), ("startsWith", "sea"),
            ("insert", "sea"), ("search", "sea"), ("search", "seats"), ("startsWith", "sit")]
ANS_EX = [False, True, True, False, False]
for _cls in (TrieList, TrieSets, Trie):
    assert run(_cls, CALLS_EX) == ANS_EX

FINAL = Trie()
INS = []
for _w in WORDS:
    INS.append(insert_trace(FINAL, _w))
ALL = prefixes(FINAL)
ENDS = set(ends(FINAL))
assert ALL == ["", "s", "se", "sea", "seat", "sel", "sell", "t", "te", "tea"] and count_nodes(FINAL) == 9
assert ENDS == {"sea", "seat", "sell", "tea"} and sum(len(w) for w in WORDS) == 14
assert [sum(1 for _, k in s if k == "new") for s, _ in INS] == [4, 2, 0, 3]

LIST_CHECKS, LIST_LETTERS = list_cost()
SETS_PER_WORD, SETS_LETTERS = sets_cost()
TRIE_STEPS = trie_cost()
assert (LIST_CHECKS, LIST_LETTERS) == (225_000_000, 450_000_000_000)
assert (SETS_PER_WORD, SETS_LETTERS) == (2_001_000, 60_030_000_000) and TRIE_STEPS == 60_000_000

# ---------- narration timings ----------
YAML_PATH = os.environ.get("YAML_PATH") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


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
        out[n] = list(zip(t, [s for s, _ in c["words"]], [e for _, e in c["words"]]))
    return out


WORDS_T = load_words()
if WORDS_T:
    missing = [n for n in DISPLAY if n not in WORDS_T]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def _ws(c):
    return WORDS_T.get(c) or [(w, 0.4 + 0.36 * i, 0.4 + 0.36 * i + 0.3) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1, end=False):
    """Start (or end) time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = _ws(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][2 if end else 1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def speech_end(c):
    return _ws(c)[-1][2]


def spread(t0, t1, n):
    if n == 1:
        return [t0]
    return [t0 + k * (t1 - t0) / (n - 1) for k in range(n)]


# ---------- helpers (from the two-pointers, trie and median shorts) ----------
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


def life(body, t_in, t_out=None, cls="fade"):
    inner = g(cls, t_in, body)
    return g("out", t_out, inner) if t_out is not None else inner


def move(d, dx, dy, body):
    if not dx and not dy:
        return body
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def walk_path(draw, path):
    """path: [(None, (x, y)), (t1, (x1, y1)), ...]; draw(x, y) at the final place, nested moves back."""
    fx, fy = path[-1][1]
    el = draw(fx, fy)
    for k in range(len(path) - 1, 0, -1):
        (px, py), (t, (qx, qy)) = path[k - 1][1], path[k]
        el = move(t, px - qx, py - qy, el)
    return el


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle", code=False, colors=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = (colors[k] if colors else (final_fill if (last and final_fill) else fill))
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            assert times[k + 1] - t >= 0.5, ("shown too briefly", v)
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def frame_box(x, y, w, h, color=LIME, sw=2, rx=8, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{da}/>'


def pill(x, y, w, h, s, fill=LIME, ink=G, fs=14, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{h / 2:g}" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(s)}</text></g>')


def answer(x, y, ok, d, cls="pop"):
    """A yes (lime) or no (coral) pill, centred on x."""
    return pill(x - 26, y, 52, 26, "yes" if ok else "no", LIME if ok else CORAL, G if ok else INK, 14, cls, d)


def row_panel(y, h=38, d=None, cls="up", body=""):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if d is not None else ""
    return f'<g{a}><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>{body}</g>'


# ---------- the tree drawing (every node is keyed by its start) ----------
POS = {"": (175, 26), "s": (110, 74), "se": (110, 122), "sea": (72, 170), "seat": (72, 218),
       "sel": (148, 170), "sell": (148, 218), "t": (262, 74), "te": (262, 122), "tea": (262, 170)}
assert set(POS) == set(ALL)
R = 15
NODE_STYLE = {"on": (LW, G), "end": (LIME, G), "off": (MID, MUT), "bad": (CORAL, INK)}


def node(p, state="on", pos=POS, r=R, fs=15):
    x, y = pos[p]
    if p == "":
        return f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="{LW}"/>'
    fill, ink = NODE_STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(p[-1])}</text>')


def edge(p, color=MUT, w=2, cls="", d=None, pos=POS):
    (x1, y1), (x2, y2) = pos[p[:-1]], pos[p]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def ring(p, color=LW, r=21, sw=3, pos=POS):
    x, y = pos[p]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def mark_dot(p, pos=POS):
    """A node drawn lime: a word ends here."""
    return node(p, "end", pos)


def ghost(parent, letter, pos=POS, dy=48):
    px, py = pos[parent]
    x, y = px, py + dy
    return (f'<path d="M{px:g} {py:g} L{x:g} {y:g}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<text x="{x:g}" y="{y + 5.4:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">{esc(letter)}</text>')


def root_label(d=None, x=None, y=None):
    px, py = POS[""]
    return txt(x if x is not None else px + 16, y if y is not None else py + 5, "root", 13, MUT, anchor="start",
               cls="fade" if d is not None else "", d=d)


# ---------- code ----------
def code_window(lines, y0=10, fs=13, lh=21, gap=8, d0=0.2, hls=(), head=None):
    """lines: (indent, parts) or None for a small gap. hls: (line index, t_in, t_out or None) highlights."""
    n = sum(1 for l in lines if l is not None)
    gaps = sum(1 for l in lines if l is None)
    h = 44 + (n - 1) * lh + gaps * gap + 14
    assert y0 + h <= 292, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    ys, y, i = {}, y0 + 44, 0
    for line in lines:
        if line is None:
            y += gap
            continue
        ys[i] = y
        y += lh
        i += 1
    for li, t_in, t_out in hls:
        r = f'<rect x="14" y="{ys[li] - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
        out.append(life(r, t_in, t_out))
    i = 0
    for line in lines:
        if line is None:
            continue
        ind, parts = line
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{ys[i]}" font-size="{fs}" fill="{LW}">{spans}</text>')
        i += 1
    return "\n".join(out), ys, h


SRC = open(os.path.join(HERE, "solution.py")).read().splitlines()
KEYWORDS = {"def", "class", "if", "not", "return", "while", "and", "or", "else", "for", "in", "is", "None", "True", "False"}


def colour(line):
    parts = []
    for tok in re.split(r"(\W+)", line):
        if not tok:
            continue
        c = LIME if tok in KEYWORDS else LW
        if parts and (parts[-1][1] == c or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, c))
    return parts


def block(start, count, base=0, i=None):
    """`count` lines of solution.py from line `i` (or the first line equal to `start`), as (indent, coloured parts)."""
    i = SRC.index(start) if i is None else i
    out = []
    for l in SRC[i:i + count]:
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0 and l.strip(), l
        out.append((n // 4 - base, colour(l.strip())))
    return out


def method(name):
    """The lines of one Trie method, from `    def name(` to its last line (indent counted inside the class)."""
    ci = SRC.index("class Trie:")
    i = next(k for k in range(ci, len(SRC)) if SRC[k].startswith(f"    def {name}("))
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return block(SRC[i], j - i, i=i)


figs = {}


def call_text(x, y, name, arg, fs=14, anchor="start", d=None, cls="", extra_fill=LW):
    """search("sea") with the name in lime and the argument in lime-white."""
    a = f' class="{cls} code" style="--d:{d:.2f}s"' if cls else ' class="code"'
    return (f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{extra_fill}">'
            f'<tspan fill="{LIME}">{name}</tspan>(&quot;{esc(arg)}&quot;)</text>')


# ---------- Cover: the calls and their answers ----------
cv = []
ROWS = [("insert", "seat", None), ("search", "sea", False), ("startsWith", "sea", True), ("insert", "sea", None),
        ("search", "sea", True)]
for k, (nm, arg, ans) in enumerate(ROWS):
    y = 22 + k * 44
    d = 0.3 + 0.3 * k
    body = f'<rect x="8" y="{y}" width="344" height="38" rx="10" fill="{P}"/>' + call_text(22, y + 25, nm, arg)
    if ans is None:
        body += txt(336, y + 24, "stored", 13, MUT, anchor="end")
    else:
        body += answer(316, y + 6, ans, 0)
    cv.append(g("up", d, body))
cv.append(caption("A start is not always a word.", 2.2, y=270))
figs["Cover"] = "\n".join(cv)

# ---------- The problem 1: three calls ----------
C = card("Three calls on a word store.")
t_a, t_b, t_c = at(C, "Insert adds"), at(C, "Search asks"), at(C, "Starts with asks")
t_seat, t_r1, t_no = at(C, "Insert seat"), at(C, "Search sea says no"), at(C, "says no")
t_r2, t_yes = at(C, "Starts with sea says yes"), at(C, "says yes")
tc = []
for k, (nm, ds, t) in enumerate([("insert(word)", "add a word", t_a), ("search(word)", "was this whole word added?", t_b),
                                 ("startsWith(prefix)", "does an added word begin with it?", t_c)]):
    y = 30 + 42 * k
    tc.append(g("fade", t, bold(16, y, nm, 15, LIME, "start", code=True) + txt(16, y + 17, ds, 13, MUT, anchor="start")))
tc.append(f'<rect x="8" y="148" width="344" height="40" rx="10" fill="{P}"/>')
tc.append(txt(20, 173, "store", 13, MUT, anchor="start"))
tc.append(cell(96, 154, 72, 28, "seat", "on", 16, "pop", t_seat + 0.3))
tc.append(row_panel(198, 38, t_r1 - 0.2, body=call_text(22, 24 + 198, "search", "sea") + answer(316, 204, False, t_no, "pop")))
tc.append(row_panel(244, 38, t_r2 - 0.2, body=call_text(22, 24 + 244, "startsWith", "sea") + answer(316, 250, True, t_yes, "pop")))
figs["ThreeCalls"] = "\n".join(tc)

# ---------- The problem 2: a start is not a word ----------
C = card("A word is a start")
t_now, t_s1, t_s2 = at(C, "Now insert sea"), at(C, "Search sea says yes"), at(C, "starts with sea still")
t_y1, t_y2 = at(C, "says yes"), at(C, "still says yes", word=2)
t_q3, t_n3 = at(C, "Search seats says no"), at(C, "says no")
t_q4, t_n4 = at(C, "Starts with sit says no"), at(C, "says no", nth=2)
sw = [f'<rect x="8" y="12" width="344" height="44" rx="10" fill="{P}"/>', txt(20, 40, "store", 13, MUT, anchor="start"),
      cell(96, 19, 72, 30, "seat", "on", 16), cell(182, 19, 62, 30, "sea", "hit", 16, "pop", t_now + 0.3)]
for k, (nm, arg, ok, tq, ta) in enumerate([("search", "sea", True, t_s1, t_y1), ("startsWith", "sea", True, t_s2, t_y2),
                                           ("search", "seats", False, t_q3, t_n3), ("startsWith", "sit", False, t_q4, t_n4)]):
    y = 70 + 48 * k
    sw.append(row_panel(y, 40, tq - 0.2, body=call_text(22, y + 26, nm, arg) + answer(316, y + 7, ok, ta, "pop")))
sw.append(life(frame_box(178, 15, 70, 38, LIME, 3, 9), t_s1, t_s2 - 0.1))
sw.append(caption("A start is not always a word.", t_n4 + 0.5, y=280))
figs["StartOrWord"] = "\n".join(sw)

# ---------- The rules ----------
C = card("Long words, many calls")
t1, t2, t3, t4 = at(C, "Every word and start"), at(C, "lowercase only", nth=2), at(C, "At most thirty thousand"), at(C, "So each call")
rl = []
for k, (big, small, t) in enumerate([("1 to 2,000", "letters in a word or a start", t1), ("a to z", "lowercase only, 26 letters", t2),
                                     ("30,000", "calls in total, in any order", t3)]):
    y = 14 + 84 * k
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="72" rx="12" fill="{P}"/>'
                         + bold(24, y + 36, big, 26, LIME, "start", code=True)
                         + txt(24, y + 59, small, 14, LW, anchor="start")))
rl.append(caption("So every call must stay fast.", t4, y=282))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: what do the words share? ----------
C = card("What do sea, seat and sell share?")
t_row = at(C, "Sea and seat begin")
t_three, t_two, t_none, t_hold = at(C, "the same three letters"), at(C, "Sell shares two"), at(C, "Tea shares none"), at(C, "how much of it")
X0, CW, CG = 70, 40, 6
sh = []
for k, w in enumerate(["sea", "seat", "sell", "tea"]):
    y = 24 + 50 * k
    sh.append(g("up", 0.3 + 0.3 * k, "".join(cell(X0 + i * (CW + CG), y, CW, 38, ch, "on", 20) for i, ch in enumerate(w))))
sh.append(life(frame_box(X0 - 8, 20, 3 * CW + 2 * CG + 16, 96, LIME, 3, 10), t_three))
sh.append(life(frame_box(X0 - 4, 16, 2 * CW + CG + 8, 150, LW, 3, 10, dash=True), t_two))
sh.append(txt(X0 + 4 * CW + 3 * CG + 12, 24 + 150 + 25, "shares none", 14, MUT, anchor="start", cls="fade", d=t_none))
sh.append(caption("How much do we already hold?", t_hold, y=262))
figs["SharedStarts"] = "\n".join(sh)

# ---------- The obvious way: a list ----------
C = card("Keep a list, and check every word.")
t_ins = at(C, "Insert adds")
t_q = at(C, "Starts with checks")
t_w = [at(C, "checks seat", word=1), at(C, "sell"), at(C, "sea and tea"), at(C, "sea and tea", word=2)]
t_none = at(C, "none of them")
LW_ROWS = ["seat", "sell", "sea", "tea"]
QRY = "ten"
scan = list_scan(LW_ROWS, QRY)
assert [w for w, _ in scan] == LW_ROWS and not any(ok for _, ok in scan)
lw = [g("fade", t_q, call_text(16, 30, "startsWith", QRY, fs=15))]
for k, w in enumerate(LW_ROWS):
    y = 48 + 48 * k
    base = "".join(cell(70 + i * 40, y, 34, 36, ch, "on", 18) for i, ch in enumerate(w))
    lw.append(g("up", t_ins + 0.3 * k, base))
    over = ""
    for i, ch in enumerate(w[:len(QRY)]):
        over += cell(70 + i * 40, y, 34, 36, ch, "hit" if ch == QRY[i] else "bad", 18)
        if ch != QRY[i]:
            break
    lw.append(g("fade", t_w[k] + 0.25, over))
    lw.append(g("pop", t_w[k] + 0.35, bold(272, y + 25, "no", 15, CORAL)))
# the pointer walks down the list
ptr_path = [(None, (40, 48 + 18))] + [(t_w[k], (40, 48 + 48 * k + 18)) for k in range(1, 4)]
lw.append(life(walk_path(lambda x, y: f'<path d="M{x - 8:g} {y - 9:g} L{x + 8:g} {y:g} L{x - 8:g} {y + 9:g} Z" fill="{LIME}"/>', ptr_path),
               t_w[0] - 0.2, t_none + 0.4))
lw.append(g("pop", t_none, answer(316, 14, False, 0, "")))
lw.append(caption("Every word, one by one.", t_none + 0.4, y=270))
figs["ListWay"] = "\n".join(lw)

# ---------- The cost of the list ----------
C = card("Every call checks every word.")
t_l1, t_l2, t_l3 = at(C, "Fifteen thousand words"), at(C, "fifteen thousand more"), at(C, "two hundred and twenty five")
t_l4, t_l5, t_rep = at(C, "A check can read"), at(C, "four hundred and fifty"), at(C, "the shared start")
t_again = at(C, "compared again")
lc = [g("fade", t_l1, bold(20, 30, "15,000 words stored", 16, LW, "start")),
      g("fade", t_l2, bold(20, 58, "× 15,000 more calls", 16, LW, "start")),
      g("fade", t_l3, bold(20, 92, f"= {LIST_CHECKS:,} word checks", 18, CORAL, "start")),
      g("fade", t_l4, bold(20, 124, "× up to 2,000 letters each", 16, LW, "start")),
      g("fade", t_l5, bold(20, 160, f"= {LIST_LETTERS:,} letters", 19, CORAL, "start")),
      f'<path d="M16 178 H344" stroke="{MID}" stroke-width="2"/>']
for k, w in enumerate(["seat", "sea"]):
    y = 192 + 42 * k
    lc.append(g("fade", t_rep - 0.2, "".join(cell(24 + i * 36, y, 32, 32, ch, "on", 17) for i, ch in enumerate(w))))
    lc.append(life(frame_box(20, y - 4, 3 * 36 + 4, 40, CORAL, 3, 8), t_rep + 0.8 * k))
lc.append(txt(176, 214, "the same start,", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_again))
lc.append(txt(176, 234, "read again", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_again + 0.3))
figs["ListCost"] = "\n".join(lc)

# ---------- A better way: a set of words and a set of every start ----------
C = card("Remember every start in a set.")
t_w1, t_s1, t_in = at(C, "Keep one set"), at(C, "one set of every start"), at(C, "Insert seat adds")
t_four, t_now, t_each, t_scan = at(C, "its four starts"), at(C, "Now search and"), at(C, "are each one lookup"), at(C, "nothing is scanned")
t_look1, t_look2 = at(C, "Now search and", word=2), at(C, "starts with are", word=0)
S_STARTS = starts_of("seat")
assert S_STARTS == ["s", "se", "sea", "seat"]
st = [g("fade", t_w1, f'<rect x="8" y="14" width="344" height="58" rx="10" fill="{P}"/>' + txt(20, 48, "words", 14, MUT, anchor="start")),
      g("fade", t_s1, f'<rect x="8" y="84" width="344" height="58" rx="10" fill="{P}"/>' + txt(20, 118, "starts", 14, MUT, anchor="start")),
      cell(96, 29, 72, 30, "seat", "on", 16, "pop", t_in + 0.3)]
cx, cw = 96, [34, 44, 54, 66]
chip_x = []
for k, s in enumerate(S_STARTS):
    chip_x.append(cx)
    st.append(cell(cx, 99, cw[k], 30, s, "hit", 16, "pop", t_in + 0.9 + (t_four - t_in - 0.9) * k / 3 if t_four > t_in + 1.2 else t_in + 0.9 + 0.4 * k))
    cx += cw[k] + 8
st.append(life(frame_box(chip_x[2] - 4, 95, cw[2] + 8, 38, LIME, 3, 9), t_now + 0.2))
st.append(row_panel(158, 40, t_now, body=call_text(22, 184, "startsWith", "sea") + txt(176, 183, "found in starts", 13, MUT, anchor="start")
                    + answer(316, 165, True, t_now + 1.0, "pop")))
st.append(row_panel(206, 40, t_each, body=call_text(22, 232, "search", "sea") + txt(176, 231, "not in words", 13, MUT, anchor="start")
                    + answer(316, 213, False, t_each + 0.8, "pop")))
st.append(caption("Each one is a single lookup.", t_scan, y=278))
figs["SetWay"] = "\n".join(st)

# ---------- The cost of the sets ----------
C = card("Asking is fast, but every insert copies a lot.")
t_sl, t_2k, t_30k, t_again = at(C, "Insert slices out"), at(C, "A word of two thousand"), at(C, "Thirty thousand inserts"), at(C, "Seat and sea make")
sc = []
for k, (w, tt) in enumerate([("seat", t_sl), ("sea", t_again)]):
    y = 18 + 44 * k
    cx = 76
    sc.append(g("fade", tt, bold(16, y + 22, w, 15, LIME, "start", code=True)))
    for i, s in enumerate(starts_of(w)):
        wd = 30 + 10 * (len(s) - 1)
        if k == 0:
            sc.append(cell(cx, y, wd, 30, s, "hit", 15, "pop", tt + 0.3 + 0.35 * i))
        else:
            sc.append(g("pop", tt + 0.3 + 0.3 * i, f'<rect x="{cx}" y="{y}" width="{wd}" height="30" rx="6" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
                        f'<text x="{cx + wd / 2:g}" y="{y + 20}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">{s}</text>'))
        cx += wd + 8
    if k == 1:
        sc.append(txt(cx + 4, y + 21, "all there already", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=tt + 1.4))
sc += [g("fade", t_2k, txt(16, 142, "one word of 2,000 letters:", 14, LW, anchor="start") + bold(16, 170, f"{SETS_PER_WORD:,} letters copied", 20, CORAL, "start")),
       g("fade", t_30k, txt(16, 206, "30,000 inserts like that:", 14, LW, anchor="start") + bold(16, 234, f"{SETS_LETTERS:,} letters", 20, CORAL, "start")),
       caption("Fast to ask, slow to build.", t_again + 2.5, y=275)]
figs["SetCost"] = "\n".join(sc)

# ---------- The key idea: share the path ----------
VPOS = {"": (110, 26), "s": (110, 74), "se": (110, 122), "sea": (110, 170), "seat": (110, 218)}
C = card("Store each shared start once")
t_sea, t_path, t_node, t_start = at(C, "Sea and seat begin"), at(C, "share one path"), at(C, "Each letter is a node"), at(C, "a path from the top spells")
t_pat = at(C, "This is the trie pattern")
tms = spread(t_path, t_node - 0.2, 4)
ki = []
for k, p in enumerate(["s", "se", "sea", "seat"]):
    ki.append(edge(p, MUT, 2, "draw", tms[k], pos=VPOS))
for k, p in enumerate(["s", "se", "sea", "seat"]):
    ki.append(edge(p, LIME, 4, "draw", t_start + 0.3 * k, pos=VPOS))
for k, p in enumerate(["", "s", "se", "sea", "seat"]):
    ki.append(g("pop", (t_path if k == 0 else tms[k - 1] + 0.15), node(p, "on", VPOS)))
ki.append(txt(126, 36, "root", 13, MUT, anchor="start", cls="fade", d=t_path))
for k, p in enumerate(["sea", "seat"]):
    x, y = VPOS[p]
    ki.append(g("fade", t_sea + 0.45 * k, txt(x + 40, y + 6, p, 17, LIME, anchor="start", extra=' font-weight="600" class="code"') + f'<path d="M{x + 22:g} {y:g} H{x + 36:g}" stroke="{LIME}" stroke-width="2"/>'))
ki.append(g("fade", t_node, txt(190, 78, "each letter is a node", 14, LW, anchor="start")))
ki.append(g("fade", t_start, txt(190, 106, "a path from the top", 14, LW, anchor="start") + txt(190, 126, "spells a start", 14, LW, anchor="start")))
ki.append(pill(30, 252, 300, 32, "Coding Patterns, part 17: Trie", LIME, G, 15, "up", t_pat))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: a path is a start, a mark makes it a word ----------
MPOS = {"": (60, 26), "s": (60, 74), "se": (60, 122), "sea": (60, 170), "seat": (60, 218)}
C = card("A path is a start.")
t_ins, t_four, t_sea, t_never = at(C, "Insert seat, and"), at(C, "the path has four nodes"), at(C, "Sea is on that path"), at(C, "it was never added")
t_mark, t_s, t_no = at(C, "So each node keeps a mark"), at(C, "Search sea finds no mark"), at(C, "so no")
t_sw, t_yes = at(C, "Starts with sea only needs"), at(C, "so yes")
assert walk_trace(FINAL, "sea")[1] == "marked"
tm_seat = Trie()
tm_seat.insert("seat")
assert walk_trace(tm_seat, "sea") == (["", "s", "se", "sea"], "no mark")
tms = spread(t_ins + 0.2, t_four, 4)
mk = []
for k, p in enumerate(["s", "se", "sea", "seat"]):
    mk.append(edge(p, MUT, 2, "draw", tms[k], pos=MPOS))
for k, p in enumerate(["", "s", "se", "sea", "seat"]):
    mk.append(g("pop", (t_ins if k == 0 else tms[k - 1] + 0.15), node(p, "on", MPOS)))
mk.append(txt(76, 36, "root", 13, MUT, anchor="start", cls="fade", d=t_ins))
mk.append(life(ring("sea", LW, 21, 3, MPOS), t_sea, t_s - 0.1))
mk.append(life(txt(88, 176, "never added", 13, MUT, anchor="start"), t_never, t_s - 0.1))
mk.append(g("fade", t_mark, node("seat", "end", MPOS)))
mk.append(g("fade", t_mark, f'<circle cx="124" cy="224" r="7" fill="{LIME}"/>' + txt(136, 229, "a word ends here", 13, MUT, anchor="start")))
mk.append(life(ring("sea", CORAL, 21, 3, MPOS) + txt(88, 176, "no mark", 13, CORAL, anchor="start", extra=' font-weight="600"'), t_s, t_sw - 0.1))
mk.append(life(ring("sea", LIME, 21, 3, MPOS) + txt(88, 176, "walk finished", 13, LIME, anchor="start", extra=' font-weight="600"'), t_sw))
mk.append(g("up", t_s - 0.2, f'<rect x="150" y="30" width="202" height="40" rx="10" fill="{P}"/>' + call_text(160, 56, "search", "sea", fs=13) + answer(322, 37, False, t_no, "pop")))
mk.append(g("up", t_sw - 0.2, f'<rect x="150" y="80" width="202" height="40" rx="10" fill="{P}"/>' + call_text(160, 106, "startsWith", "sea", fs=13) + answer(322, 87, True, t_yes, "pop")))
figs["TheMark"] = "\n".join(mk)

# ---------- The walk: insert ----------
C = card("Insert reuses nodes")
t0 = [at(C, "Insert seat"), at(C, "Sell reuses"), at(C, "Sea reuses"), at(C, "Tea shares nothing")]
t_end = [at(C, "appear", end=True), at(C, "adds two", end=True), at(C, "gets a mark", end=True), at(C, "adds three", end=True)]
t_nine = at(C, "Nine nodes")
edges_d, nodes_d, marks_d, rings_d = [], [], [], []
status_t, status_v, status_c = [], [], []
for k, w in enumerate(WORDS):
    steps, marked = INS[k]
    assert not marked
    news = [p for p, kind in steps if kind == "new"]
    olds = [p for p, kind in steps if kind == "reuse"]
    ts = spread(t0[k] + 0.5, max(t_end[k] - 0.4, t0[k] + 0.5 + 0.3 * (len(news) - 1)), len(news)) if news else []
    for p, t in zip(news, ts):
        edges_d.append(edge(p, MUT, 2, "draw", t))
        nodes_d.append(g("pop", t + 0.15, node(p, "on")))
    if olds:
        tr = spread(t0[k] + 0.4, t0[k] + 1.1 if len(olds) > 1 else t0[k] + 0.4, len(olds)) if k != 2 else spread(t0[k] + 0.4, t0[k] + 1.6, len(olds))
        for p, t in zip(olds, tr):
            rings_d.append(life(ring(p, LW, 21, 3), t, t + 0.9))
    t_mk = (ts[-1] + 0.5) if ts else t_end[k] - 0.3
    marks_d.append(g("fade", t_mk, node(w, "end")))
    n_new = len(news)
    status_t.append(t0[k])
    status_v.append({0: f"insert {w}: 4 new", 1: f"insert {w}: 2 reused, 2 new", 2: f"insert {w}: 3 reused, only a mark", 3: f"insert {w}: 3 new"}[k])
    status_c.append(LW)
status_t.append(t_nine)
status_v.append("9 nodes hold 14 letters")
status_c.append(LIME)
iw = ([f'<circle cx="{POS[""][0]}" cy="{POS[""][1]}" r="9" fill="{LW}"/>'] + edges_d + nodes_d + marks_d + rings_d)
iw.append(g("fade", 0.3, f'<circle cx="26" cy="26" r="7" fill="{LIME}"/>' + txt(38, 31, "a word ends here", 13, MUT, anchor="start")))
iw.append(swap_text(180, 272, status_v, status_t, fs=16, colors=status_c))
figs["InsertWalk"] = "\n".join(iw)

# ---------- The walk: queries ----------
C = card("A query follows its letters down.")
q_t0 = [at(C, "Search sea follows"), at(C, "Search seats follows"), at(C, "Starts with tex follows")]
v_t = [at(C, "so yes"), at(C, "so no", nth=1), at(C, "So no", nth=2)]
t_mark_found, t_then, t_x = at(C, "finds a mark"), at(C, "then needs a node"), at(C, "finds no x")
QUERIES = [("search", "sea"), ("search", "seats"), ("startsWith", "tex")]
TRACES = [walk_trace(FINAL, "sea"), walk_trace(FINAL, "seats"), walk_trace(FINAL, "tex")]
assert TRACES[0] == (["", "s", "se", "sea"], "marked")
assert TRACES[1] == (["", "s", "se", "sea", "seat"], "missing")
assert TRACES[2] == (["", "t", "te"], "missing")
qw = [f'<circle cx="{POS[""][0]}" cy="{POS[""][1]}" r="9" fill="{LW}"/>']
qw += [edge(p) for p in ALL if p] + [node(p, "end" if p in ENDS else "on") for p in ALL if p]
ENDS_T = [t_mark_found, t_then, t_x]
GH = [None, ("seat", "s", (72, 262)), ("te", "x", (306, 170))]
for k, ((nm, arg), (seen, how)) in enumerate(zip(QUERIES, TRACES)):
    pts = [POS[p] for p in seen]
    hop_ts = spread(q_t0[k] + 0.5, max(ENDS_T[k] - 0.2, q_t0[k] + 0.5 + 0.45 * (len(pts) - 2)), len(pts) - 1)
    path = [(None, pts[0])] + [(t, p) for t, p in zip(hop_ts, pts[1:])]
    out_t = (v_t[k] + 0.9) if k < 2 else None
    tok = f'<circle cx="0" cy="0" r="8" fill="{LIME}" stroke="{G}" stroke-width="2"/>'
    qw.append(life(walk_path(lambda x, y: f'<g transform="translate({x:g} {y:g})">{tok}</g>', path), q_t0[k] + 0.3, out_t))
    if how == "marked":
        qw.append(life(ring(seen[-1], LIME, 21, 4), ENDS_T[k] + 0.1, v_t[k] + 0.9))
    if GH[k]:
        parent, letter, (gx, gy) = GH[k]
        px, py = POS[parent]
        body = (f'<path d="M{px:g} {py:g} L{gx:g} {gy:g}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
                f'<circle cx="{gx:g}" cy="{gy:g}" r="{R}" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
                f'<text x="{gx:g}" y="{gy + 5.4:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">{letter}</text>')
        qw.append(life(body, ENDS_T[k] + 0.1, (v_t[k] + 0.9) if k < 2 else None, "pop"))
sv = [f'search("sea")', 'search("sea") → yes', 'search("seats")', 'search("seats") → no', 'startsWith("tex")', 'startsWith("tex") → no']
st_t = [q_t0[0] + 0.2, v_t[0] + 0.1, q_t0[1] + 0.2, v_t[1] + 0.1, q_t0[2] + 0.2, v_t[2] + 0.1]
qw.append(swap_text(180, 290, sv, st_t, fs=15, code=True, colors=[LW, LIME, LW, CORAL, LW, CORAL]))
figs["QueryWalk"] = "\n".join(qw)

# ---------- The code ----------
NODE_LINES = block("class Node:", 4) + [None] + block("class Trie:", 3)
CODE_NODE_SHOWN = [l for l in NODE_LINES if l]
C = card("A node holds its children")
t_ch, t_mk, t_rt = at(C, "children, by letter"), at(C, "a mark that starts off"), at(C, "one empty node")
win, ys, _ = code_window(NODE_LINES, y0=12, lh=22, hls=[(2, t_ch, t_mk - 0.1), (3, t_mk, t_rt - 0.1), (6, t_rt, None)])
figs["CodeNode"] = "\n".join([win,
    g("fade", t_rt, f'<circle cx="34" cy="236" r="9" fill="{LW}"/>' + txt(54, 241, "root: no children yet, mark off", 14, MUT, anchor="start"))])

INSERT_LINES = method("insert")
C = card("Insert makes a node only where")
t_walk, t_if, t_make, t_down, t_set = (at(C, "Walk the word"), at(C, "If a letter has no child"), at(C, "make one"),
                                       at(C, "Then move down"), at(C, "set the mark"))
win, ys, h = code_window(INSERT_LINES, y0=24, lh=24, hls=[(1, t_walk, t_if - 0.1), (2, t_walk + 0.6, t_if - 0.1), (3, t_if, t_make - 0.1),
                                                          (4, t_make, t_down - 0.1), (5, t_down, t_set - 0.1), (6, t_set, None)])
figs["CodeInsert"] = "\n".join([txt(16, 17, "class Trie:", 13, MUT, anchor="start", extra=' class="code"'), win,
    g("fade", t_if, txt(180, 250, "no child yet: make a node", 14, LIME, extra=' font-weight="600"')),
    g("fade", t_down, txt(180, 276, "then step down to it", 14, LW))])

FIND_LINES = method("find") + [None] + method("search") + [None] + method("startsWith")
C = card("One walk serves both questions.")
t_f, t_gu, t_s, t_sw = at(C, "Find follows"), at(C, "gives up"), at(C, "Search also needs"), at(C, "Starts with only needs")
win, ys, _ = code_window(FIND_LINES, y0=8, lh=19, hls=[(3, t_gu, t_s - 0.1), (4, t_gu, t_s - 0.1), (9, t_s, t_sw - 0.1), (11, t_sw, None)])
figs["CodeFind"] = win

# ---------- The cost ----------
C = card("Every call takes one step per letter.")
t_tr, t_li, t_se, t_pr = at(C, "Thirty thousand calls"), at(C, "The list needed"), at(C, "and the sets"), at(C, "The price is memory")
X_LO = 16
PX = (344 - X_LO) / 6          # pixels per factor of ten, from one million to one trillion


def bx(v):
    return PX * (math.log10(v) - 6)


cs = [bold(180, 22, "30,000 calls of 2,000 letters, worst case", 13, LW, cls="fade", d=0.2)]
for xv, lab, anc in [(1e6, "1 million", "start"), (1e9, "1 billion", "middle"), (1e12, "1 trillion", "end")]:
    x = X_LO + bx(xv)
    cs.append(f'<path d="M{x:g} 36 V214" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 4"/>')
    cs.append(txt(x, 234, lab, 13, MUT, anchor=anc))
for k, (lab, val, v, col, tt) in enumerate([("list", f"{LIST_LETTERS // 10 ** 9} billion letters", LIST_LETTERS, CORAL, t_li),
                                            ("sets", f"{SETS_LETTERS // 10 ** 9} billion letters", SETS_LETTERS, CORAL, t_se),
                                            ("one step per letter", f"{TRIE_STEPS // 10 ** 6} million steps", TRIE_STEPS, LIME, t_tr)]):
    y = 70 + 48 * k
    cs.append(g("fade", tt, txt(16, y - 6, lab, 14, MUT, anchor="start") + bold(344, y - 6, val, 14, col, "end")))
    cs.append(f'<rect class="grow" style="--d:{tt + 0.15:.2f}s" x="{X_LO}" y="{y}" width="{bx(v):.0f}" height="24" rx="5" fill="{col}"/>')
cs.append(caption("Each mark is a thousand times more.", t_pr, y=270, fs=14, color=MUT))
figs["Cost"] = "\n".join(cs)

# ---------- Watch out ----------
BUG_LINES = [(1, colour("def search(self, word):")), (2, colour("node = self.find(word)")), (2, colour("return node is not None"))]
SRC_BUG = SRC[SRC.index("class TrieBuggy(Trie):"):]
assert [l.strip() for l in SRC_BUG if l.strip()][-3:] == ["def search(self, word):", "node = self.find(word)", "return node is not None"]
FIX_LINES = method("search")
C = card("Search must check the mark.")
t_bug, t_ret, t_say, t_fix = at(C, "A common bug"), at(C, "returns true whenever"), at(C, "search sea says yes"), at(C, "Search needs the walk")
w1, ys1, h1 = code_window(BUG_LINES, y0=8, lh=24, d0=0.2)
w2, ys2, h2 = code_window(FIX_LINES, y0=156, lh=24, d0=0.2)
wo = [w1, txt(344, 26, "the bug", 13, CORAL, anchor="end", extra=' font-weight="600"'),
      life(frame_box(14, ys1[2] - 17, 332, 22, CORAL, 3, 5), t_ret),
      g("up", t_say - 0.2, f'<rect x="8" y="118" width="344" height="30" rx="10" fill="{P}"/>' + call_text(20, 138, "search", "sea", fs=13)
        + txt(150, 138, "only seat was added", 13, MUT, anchor="start") + pill(300, 121, 44, 24, "yes", CORAL, INK, 13, "pop", t_say + 0.6)),
      w2, txt(344, 174, "the fix", 13, LIME, anchor="end", extra=' font-weight="600"'),
      life(frame_box(14, ys2[2] - 17, 332, 22, LIME, 3, 5), t_fix)]
figs["WatchOut"] = "\n".join(wo)

# ---------- write the files ----------
yaml_figs = [SHORT["cover"]["figure"]] + [c["figure"] for c in SHORT["cards"] if "figure" in c]


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
src_stripped = [l.strip() for l in SRC]
for lines in (NODE_LINES, INSERT_LINES, FIND_LINES, FIX_LINES):
    for l in lines:
        if l:
            ind, parts = l
            assert "".join(t for t, _ in parts) in src_stripped
print(len(figs), "figures;", "narration timings" if WORDS_T else "estimated timings")
