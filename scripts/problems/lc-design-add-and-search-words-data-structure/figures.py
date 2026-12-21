"""Generate the lc-design-add-and-search-words-data-structure short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-design-add-and-search-words-data-structure/figures.py src/components/shorts/figures/lc-design-add-and-search-words-data-structure
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (ALPHABET, DOTS, LETTERS, STORED, WordDictionary, WordList, count_nodes, ends,  # noqa: E402
                      insert_trace, list_worst, run, scan_trace, starts, trie_bound, trie_worst, walk_trace)

OUT = sys.argv[1]
SLUG = "lc-design-add-and-search-words-data-structure"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example, checked against the tested code ----------
WORDS = ["map", "mop", "tap", "tip"]
for _cls in (WordList, WordDictionary):
    assert run(_cls, [("addWord", w) for w in WORDS] + [("search", p) for p in ["tap", "top", ".ip", "m.p", ".ot", "..t", "t."]]) == [
        True, False, True, True, False, False, False]

FINAL = WordDictionary()
INS = [insert_trace(FINAL, w) for w in WORDS]
ALL = starts(FINAL)
ENDS = set(ends(FINAL))
assert ALL == ["", "m", "ma", "map", "mo", "mop", "t", "ta", "tap", "ti", "tip"] and count_nodes(FINAL) == 10
assert ENDS == set(WORDS) and sum(len(w) for w in WORDS) == 12
assert [sum(1 for _, k in s if k == "new") for s in INS] == [3, 2, 3, 2]

SCAN = scan_trace(WORDS, ".ip")
assert [w for w, _, _ in SCAN] == WORDS and [ok for _, _, ok in SCAN] == [False, False, False, True]
EV1, ANS1 = walk_trace(FINAL, ".ip")
EV2, ANS2 = walk_trace(FINAL, "..t")
EV3, ANS3 = walk_trace(FINAL, "t.")
assert ANS1 is True and ANS2 is False and ANS3 is False
assert [e for e in EV1 if e[0] == "dead"] == [("dead", "m", 1)] and EV1[-1] == ("found", "tip", 3)
assert [e[1] for e in EV2 if e[0] == "dead"] == ["ma", "mo", "ta", "ti"]
assert [e[1] for e in EV3 if e[0] == "nomark"] == ["ta", "ti"]

LIST_WORST = list_worst()
TRIE_BOUND = trie_bound()
TRIE_WORST = trie_worst()
assert LIST_WORST == 125_000 == STORED * LETTERS and TRIE_WORST <= TRIE_BOUND == 16_251 and (DOTS, ALPHABET, LETTERS) == (2, 26, 25)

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
            assert times[k + 1] - t >= 0.5, ("shown too briefly", v, times)
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def dot_cell(x, y, w, h, state="off", cls="", d=None):
    """A cell for a dot: a small lime dot sitting on the baseline."""
    fill = {"off": MID, "hit": LIME, "bad": CORAL}[state]
    ink = {"off": LIME, "hit": G, "bad": INK}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<circle cx="{x + w / 2:g}" cy="{y + h / 2 + 5:g}" r="3.6" fill="{ink}"/></g>')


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


def call_text(x, y, name, arg, fs=14, anchor="start", d=None, cls=""):
    """search(".ip") with the name in lime and the argument in lime-white."""
    a = f' class="{cls} code" style="--d:{d:.2f}s"' if cls else ' class="code"'
    return (f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{LW}">'
            f'<tspan fill="{LIME}">{name}</tspan>(&quot;{esc(arg)}&quot;)</text>')


def word_cells(x, y, w, cw=30, gap=4, h=30, fs=16, states=None, dotpos=None, cls="", d=None):
    """The letters of a word as cells; states[i] picks each cell's colour."""
    out = []
    for i, ch in enumerate(w):
        st = states[i] if states else "on"
        if ch == ".":
            out.append(dot_cell(x + i * (cw + gap), y, cw, h, st if st in ("off", "hit", "bad") else "off"))
        else:
            out.append(cell(x + i * (cw + gap), y, cw, h, ch, st, fs))
    body = "".join(out)
    return g(cls, d, body) if cls else body


# ---------- the tree drawing (every node is keyed by its start) ----------
POS = {"": (170, 24), "m": (95, 76), "t": (245, 76), "ma": (62, 128), "mo": (128, 128), "ta": (212, 128), "ti": (278, 128),
       "map": (62, 180), "mop": (128, 180), "tap": (212, 180), "tip": (278, 180)}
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


def ring_at(x, y, color=LW, r=21, sw=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def ring(p, color=LW, r=21, sw=3, pos=POS):
    return ring_at(*pos[p], color, r, sw)


def base_tree(ends_lime=True, label=True):
    out = [edge(p) for p in ALL if p]
    out += [node(p, "end" if (ends_lime and p in ENDS) else "on") for p in ALL]
    if label:
        out.append(txt(POS[""][0] + 16, POS[""][1] + 5, "top", 13, MUT, anchor="start"))
    return "\n".join(out)


def dead_mark(p, t, side="right", pos=POS):
    """A coral node on top of the tree, and a cross beside it."""
    x, y = pos[p]
    tx, anc = (x + 21, "start") if side == "right" else (x - 21, "end")
    return g("fade", t, node(p, "bad", pos) + txt(tx, y + 6, "\u2717", 17, CORAL, anchor=anc, extra=' font-weight="600"'))


def pattern_row(pattern, y=204, w=36, gap=6, h=34):
    """The pattern as cells, centred; returns the elements and the centre x of each cell."""
    total = len(pattern) * w + (len(pattern) - 1) * gap
    x0 = 180 - total / 2 + 24
    cells, cx = [], []
    for i, ch in enumerate(pattern):
        x = x0 + i * (w + gap)
        cx.append(x + w / 2)
        cells.append(dot_cell(x, y, w, h) if ch == "." else cell(x, y, w, h, ch, "on", 18))
    cells.append(txt(x0 - 12, y + h / 2 + 5, "pattern", 13, MUT, anchor="end"))
    return "\n".join(cells), cx


def frame_path(cx, y, w, h, path, color=LIME):
    """A frame that walks over the pattern cells; path: [(None, idx), (t, idx), ...]."""
    pts = [(t, (cx[i], y)) for t, i in path]
    return walk_path(lambda x, yy: frame_box(x - w / 2 - 3, yy - 3, w + 6, h + 6, color, 3, 8), pts)


# ---------- code ----------
def code_window(lines, y0=6, fs=13, lh=20, gap=7, d0=0.2, hls=(), head=34):
    """lines: (indent, parts) or None for a small gap. hls: (line index, t_in, t_out or None) highlights."""
    n = sum(1 for l in lines if l is not None)
    gaps = sum(1 for l in lines if l is None)
    h = head + (n - 1) * lh + gaps * gap + 12
    assert y0 + h <= 292, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 13}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 13}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 13}" r="4" fill="{LIME}"/>']
    ys, y, i = {}, y0 + head, 0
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
CODE_SHOWN = []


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
    """`count` lines of solution.py from the first line equal to `start` (or from line i), as (indent, coloured parts)."""
    i = SRC.index(start) if i is None else i
    out = []
    for l in SRC[i:i + count]:
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0 and l.strip(), l
        out.append((n // 4 - base, colour(l.strip())))
        CODE_SHOWN.append(l)
    return out


def body_len(start, i=None):
    """How many lines run from the line `start` (or line i) to the next blank line."""
    i = SRC.index(start) if i is None else i
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return j - i


def method(name):
    """The lines of one WordDictionary method, from `    def name(` to its last line."""
    ci = SRC.index("class WordDictionary:")
    i = next(k for k in range(ci, len(SRC)) if SRC[k].startswith(f"    def {name}("))
    return block(SRC[i], body_len(SRC[i], i), 1, i)


figs = {}

# ---------- Cover: the calls and their answers ----------
cv = []
cv.append(row_panel(14, 46, 0.2, body=txt(20, 43, "stored", 13, MUT, anchor="start")
                    + "".join(cell(84 + 64 * k, 21, 56, 32, w, "on", 16) for k, w in enumerate(WORDS))))
for k, (arg, ans) in enumerate([("tap", True), (".ip", True), ("m.p", True), (".ot", False)]):
    y = 72 + 46 * k
    body = call_text(22, y + 25, "search", arg) + answer(316, y + 6, ans, 0, "")
    cv.append(row_panel(y, 38, 0.5 + 0.3 * k, body=body))
cv.append(caption("A dot matches any letter.", 2.0, y=278))
figs["Cover"] = "\n".join(cv)

# ---------- The problem 1: add words, then ask ----------
C = card("Add words, then ask")
t_chip = [at(C, "add map mop tap and tip", word=w) for w in (1, 2, 3, 5)]
t_s1, t_y1 = at(C, "now search for tap"), at(C, "yes")
t_s2, t_n2 = at(C, "search for top"), at(C, "no it was")
t_addc, t_sc = at(C, "add word saves"), at(C, "search asks")
aa = [row_panel(10, 34, t_addc - 0.2, body=call_text(22, 32, "addWord", "word") + txt(176, 32, "saves a word", 14, MUT, anchor="start")),
      row_panel(50, 34, t_sc - 0.2, body=call_text(22, 72, "search", "word") + txt(176, 72, "was it saved?", 14, MUT, anchor="start")),
      row_panel(98, 52, 0.2, "fade", txt(20, 130, "stored", 13, MUT, anchor="start"))]
for k, w in enumerate(WORDS):
    aa.append(cell(84 + 64 * k, 108, 56, 32, w, "on", 16, "pop", t_chip[k]))
aa.append(row_panel(164, 42, t_s1 - 0.2, body=call_text(22, 190, "search", "tap") + answer(316, 171, True, t_y1, "pop")))
aa.append(row_panel(214, 42, t_s2 - 0.2, body=call_text(22, 240, "search", "top") + answer(316, 221, False, t_n2, "pop")))
aa.append(life(frame_box(78, 104, 68, 40, LIME, 3, 9), t_y1 - 0.9, t_y1 + 0.6))
aa.append(caption("So far, only exact words match.", t_n2 + 1.2, y=282))
figs["AddAndAsk"] = "\n".join(aa)

# ---------- The problem 2: a dot ----------
C = card("A dot stands for")
t_r = [at(C, "dot i p asks"), at(C, "m dot p fits"), at(C, "dot o t fits")]
t_w = [at(C, "tip fits"), at(C, "both map and mop", word=1)]
t_a = [at(C, "tip fits so yes", word=3), at(C, "so yes", nth=2, word=1), at(C, "so no", word=1)]
t_one = at(C, "exactly one letter")
ROWS = [(".ip", [("tip", [0])], True), ("m.p", [("map", [1]), ("mop", [1])], True), (".ot", [], False)]
ad = []
for k, (pat, ws, ok) in enumerate(ROWS):
    y0 = 6 + 88 * k
    ad.append(g("up", t_r[k] - 0.2, f'<rect x="8" y="{y0}" width="344" height="84" rx="10" fill="{P}"/>' + word_cells(18, y0 + 8, pat, 34, 4, 34, 18)))
    for j, (w, hit) in enumerate(ws):
        states = ["hit" if i in hit else "on" for i in range(len(w))]
        ad.append(g("pop", t_w[0] if k == 0 else t_w[1] + 0.6 * j, word_cells(18 + j * 112, y0 + 50, w, 30, 4, 28, 16, states)))
    if not ws:
        ad.append(g("fade", t_a[2] - 0.6, txt(18, y0 + 70, "no word fits", 14, CORAL, anchor="start", extra=' font-weight="600"')))
    ad.append(answer(316, y0 + 12, ok, t_a[k], "pop"))
ad.append(caption("A dot is exactly one letter.", t_one, y=286))
figs["DotMatchesOne"] = "\n".join(ad)

# ---------- The rules ----------
C = card("Up to twenty five")
t1, t2, t3, t4 = at(C, "one to twenty five"), at(C, "at most two dots"), at(C, "ten thousand calls"), at(C, "so searches run")
rl = []
for k, (big, small, t) in enumerate([("1 to 25", "lowercase letters in a word", t1), ("2 dots", "at most, each one of 26 letters", t2),
                                     ("10,000", "calls in all, in any order", t3)]):
    y = 14 + 84 * k
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="72" rx="12" fill="{P}"/>'
                         + bold(24, y + 36, big, 26, LIME, "start", code=True)
                         + txt(24, y + 59, small, 14, LW, anchor="start")))
rl.append(caption("So every search must be cheap.", t4, y=282))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: what does a pattern settle? ----------
C = card("What does a pattern settle")
t_take, t_first, t_out, t_left, t_more = (at(C, "take t dot p"), at(C, "first letter must be t"), at(C, "map and mop are out"),
                                          at(C, "only tap and tip"), at(C, "the more words drop out"))
bd = [g("fade", t_take, "".join([word_cells(112, 14, "t.p", 40, 6, 36, 18)]) + txt(100, 38, "pattern", 13, MUT, anchor="end"))]
for k, w in enumerate(WORDS):
    y = 68 + 46 * k
    out_ = w in ("map", "mop")
    bd.append(g("up", t_take + 0.4 + 0.25 * k, word_cells(112, y, w, 40, 6, 36, 18)))
    if out_:
        bd.append(g("fade", t_out + 0.35 * (k), word_cells(112, y, w, 40, 6, 36, 18, ["bad", "off", "off"])))
        bd.append(g("pop", t_out + 0.35 * k + 0.2, bold(262, y + 25, "out", 15, CORAL, "start")))
    else:
        bd.append(g("fade", t_first, word_cells(112, y, w, 40, 6, 36, 18, ["hit", "on", "on"])))
bd.append(life(frame_box(106, 62, 138, 92, CORAL, 3, 10, dash=True), t_out + 0.9, t_left))
bd.append(life(frame_box(106, 154, 138, 94, LIME, 3, 10), t_left))
bd.append(caption("Settled letters rule words out.", t_more, y=276))
figs["BeforeTheDot"] = "\n".join(bd)

# ---------- The obvious way: a list ----------
C = card("Keep a list")
t_ins, t_q = at(C, "adding a word"), at(C, "search for dot i p")
t_cmp = [at(C, "map fails"), at(C, "mop fails"), at(C, "tap fails"), at(C, "tip matches")]
t_yes = at(C, "every letter yes", word=2)
QRY = ".ip"
lw = [g("fade", t_q, call_text(16, 30, "search", QRY, fs=15))]
for k, (w, cmp, ok) in enumerate(SCAN):
    y = 48 + 46 * k
    lw.append(g("up", t_ins + 0.3 * k, word_cells(70, y, w, 34, 6, 34, 18)))
    states = ["hit" if good else "bad" for _, _, _, good in cmp]
    over = "".join(cell(70 + i * 40, y, 34, 34, a, "hit" if good else "bad", 18) for i, a, b, good in cmp)
    lw.append(g("fade", t_cmp[k] + 0.3, over))
    lw.append(g("pop", t_cmp[k] + 0.5, bold(262, y + 24, "yes" if ok else "no", 15, LIME if ok else CORAL, "start")))
pp = [(None, (40, 48 + 17))] + [(t_cmp[k], (40, 48 + 46 * k + 17)) for k in range(1, 4)]
lw.append(life(walk_path(lambda x, y: f'<path d="M{x - 8:g} {y - 9:g} L{x + 8:g} {y:g} L{x - 8:g} {y + 9:g} Z" fill="{LIME}"/>', pp),
               t_cmp[0] - 0.2, t_yes + 0.6))
lw.append(answer(316, 10, True, t_yes, "pop"))
lw.append(caption("Every word, one by one.", t_yes + 0.5, y=262))
figs["ListWay"] = "\n".join(lw)

# ---------- The cost of the list ----------
C = card("Every search reads")
t_l1, t_l2, t_l3 = at(C, "twenty five letters"), at(C, "five thousand words"), at(C, "a hundred and twenty five thousand")
t_rep, t_m, t_again, t_never = at(C, "map and mop"), at(C, "start with m"), at(C, "reads that m again", word=3), at(C, "never notices")
lc = [g("fade", t_l1, bold(20, 32, f"up to {LETTERS} letters a check", 16, LW, "start")),
      g("fade", t_l2, bold(20, 62, f"\u00d7 {STORED:,} words stored", 16, LW, "start")),
      g("fade", t_l3, bold(20, 100, f"= {LIST_WORST:,} letter checks", 20, CORAL, "start")),
      g("fade", t_l3 + 0.4, txt(20, 122, "for one search", 14, MUT, anchor="start")),
      f'<path d="M16 142 H344" stroke="{MID}" stroke-width="2"/>']
for k, w in enumerate(["map", "mop"]):
    y = 160 + 42 * k
    lc.append(g("fade", t_rep - 0.1, word_cells(24, y, w, 32, 4, 32, 17)))
    lc.append(life(frame_box(20, y - 4, 40, 40, CORAL, 3, 8), t_m + 0.1 + 0.9 * k))
lc.append(txt(150, 182, "the same m,", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_again - 0.4))
lc.append(txt(150, 202, "read again", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_again))
lc.append(caption("Shared starts are never noticed.", t_never + 0.3, y=270))
figs["ListCost"] = "\n".join(lc)

# ---------- The key idea: share the starts ----------
C = card("Store each shared start")
t_once = at(C, "keep that m once")
t_ins = [at(C, "map makes three nodes"), at(C, "mop reuses the m"), at(C, "tap makes three"), at(C, "tip reuses the t")]
t_end = [t_ins[1], t_ins[2], t_ins[3], at(C, "a lime node is where")]
t_lime, t_share, t_pat = at(C, "a lime node is where"), at(C, "words that begin the same"), at(C, "this is the trie pattern")
CHIP_X = [14 + 86 * k for k in range(4)]
ki = []
# the chips, with a frame that follows the words as they are added
for k, w in enumerate(WORDS):
    ki.append(g("fade", 0.3 + 0.15 * k, word_cells(CHIP_X[k], 208, w, 24, 3, 28, 14)))
for k in (0, 1):                                   # the shared m, in both words
    ki.append(life(frame_box(CHIP_X[k] - 3, 205, 30, 34, LIME, 3, 8), t_once, t_ins[0]))
for k in range(4):                                 # the word being added
    t_out_ = t_ins[k + 1] - 0.1 if k < 3 else t_lime - 0.1
    ki.append(life(frame_box(CHIP_X[k] - 2, 205, 82, 34, LIME, 3, 8), t_ins[k], t_out_))
t_nodes_end = [t_ins[1] - 0.2, t_ins[2] - 0.2, t_ins[3] - 0.2, t_lime - 0.2]
edges_, nodes_ = [], [g("pop", 0.2, node("", "on")) + txt(POS[""][0] + 16, POS[""][1] + 5, "top", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k, w in enumerate(WORDS):
    new = [p for p, kind in INS[k] if kind == "new"]
    tms = spread(t_ins[k] + 0.35, max(t_nodes_end[k] - 0.4, t_ins[k] + 0.35 + 0.3 * (len(new) - 1)), len(new))
    for p, tm in zip(new, tms):
        edges_.append(edge(p, MUT, 2, "draw", tm - 0.25))
        nodes_.append(g("pop", tm, node(p, "on")))
    if k in (1, 3):                               # the shared letter lights up for a moment
        shared = INS[k][0][0]
        nodes_.append(life(ring(shared, LIME, 21, 3), t_ins[k] + 0.1, t_ins[k] + 1.0))
ki = edges_ + nodes_ + ki
for k, w in enumerate(WORDS):
    ki.append(g("fade", t_lime + 0.2 + 0.4 * k, node(w, "end")))
ki.append(pill(30, 246, 300, 32, "Coding Patterns, part 17: Trie", LIME, G, 15, "up", t_pat))
figs["KeyIdea"] = "\n".join(ki)

# ---------- the walks: a ring that moves over the tree, and a frame over the pattern ----------
RING_R = 21


def ring_walk(path, color=LW, t_out=None):
    pts = [(t, POS[p]) for t, p in path]
    el = walk_path(lambda x, y: ring_at(x, y, color, RING_R, 3), pts)
    return life(el, 0.0, t_out, "fade") if t_out is not None else el


def lit_edges(starts_, t0, t1):
    tms = spread(t0, t1, len(starts_))
    return ("".join(edge(p, LIME, 4, "draw", tm) for p, tm in zip(starts_, tms))
            + g("fade", t1, node("") + "".join(node(p, "end" if p in ENDS else "on") for p in starts_)))


PAT_Y, PAT_W, PAT_H = 204, 36, 34

# ---------- Walk 1: dot i p ----------
C = card("A dot tries every")
pat_el, cx = pattern_row(".ip", PAT_Y, PAT_W, 6, PAT_H)
t_top, t_dot = at(C, "start at the top"), at(C, "try each child")
t_m, t_dead, t_back = at(C, "first m", word=1), at(C, "no i"), at(C, "back up")
t_t, t_i, t_p = at(C, "now try t", word=2), at(C, "there is an i", word=3), at(C, "then a p", word=2)
t_mark, t_yes = at(C, "has a mark", word=2), at(C, "mark yes", word=1)
w1 = [base_tree(), pat_el]
w1.append(ring_walk([(None, ""), (t_m, "m"), (t_back, ""), (t_t, "t"), (t_i, "ti"), (t_p, "tip")]))
w1.append(life(frame_path(cx, PAT_Y, PAT_W, PAT_H, [(None, 0), (t_m, 1), (t_back, 0), (t_t, 1), (t_i, 2)]), 0.0, t_p))
w1.append(life(frame_box(cx[1] - PAT_W / 2 - 3, PAT_Y - 3, PAT_W + 6, PAT_H + 6, CORAL, 3, 8), t_dead, t_back + 0.1))
w1.append(dead_mark("m", t_dead, "left"))
w1.append(lit_edges(["t", "ti", "tip"], t_mark, t_yes))
w1.append(g("fade", t_p + 0.2, "".join(cell(cx[i] - PAT_W / 2, PAT_Y, PAT_W, PAT_H, ".ip"[i], "hit", 18) if i else dot_cell(cx[0] - PAT_W / 2, PAT_Y, PAT_W, PAT_H, "hit") for i in range(3))))
w1.append(answer(316, 8, True, t_yes, "pop"))
w1.append(swap_text(180, 272, ["A dot tries each child.", "No i below m: a dead end.", "Back up, try the next child.", "Below t: an i, then a p.",
                               "The p node has a mark."],
                    [t_top, t_dead, t_back, t_i - 0.3, t_mark], 15, LIME, colors=[LIME, CORAL, LIME, LIME, LIME]))
figs["WalkDot"] = "\n".join(w1)

# ---------- Walk 2: dot dot t ----------
C = card("Two dots try every")
pat_el, cx = pattern_row("..t", PAT_Y, PAT_W, 6, PAT_H)
t_top = at(C, "both first letters")
t_m, t_a, t_o = at(C, "try m", word=1), at(C, "a and o"), at(C, "a and o", word=2)
t_n, t_back, t_t = at(C, "neither has"), at(C, "back up"), at(C, "try the t side", word=2)
t_ta, t_ti = at(C, "its children a and i", word=2), at(C, "its children a and i", word=4)
t_dead2, t_no, t_small = at(C, "below them either"), at(C, "so the answer is no", word=4), at(C, "two dots can only")
w2 = [base_tree(), pat_el]
w2.append(ring_walk([(None, ""), (t_m, "m"), (t_a, "ma"), (t_o, "mo"), (t_back, ""), (t_t, "t"), (t_ta, "ta"), (t_ti, "ti")]))
w2.append(life(frame_path(cx, PAT_Y, PAT_W, PAT_H, [(None, 0), (t_m, 1), (t_a, 2), (t_back, 0), (t_t, 1), (t_ta, 2)]), 0.0, t_no))
w2.append(dead_mark("ma", t_o + 0.3, "left"))
w2.append(dead_mark("mo", t_n + 0.4, "right"))
w2.append(dead_mark("ta", t_dead2 - 0.3, "left"))
w2.append(dead_mark("ti", t_dead2 + 0.2, "right"))
w2.append(answer(316, 8, False, t_no, "pop"))
w2.append(swap_text(180, 272, ["Each dot tries every child.", "No t below ma or mo.", "Back up, try the t side.", "No t below ta or ti.", "Every branch is dead."],
                    [t_top, t_n, t_back, t_dead2, t_no], 15, LIME, colors=[LIME, CORAL, LIME, CORAL, CORAL]))
figs["WalkTwoDots"] = "\n".join(w2)

# ---------- Why it works: a dot is every letter ----------
C = card("A dot is every letter")
t_means, t_z = at(C, "means a i p", word=1), at(C, "to z i p", word=2)
t_26, t_tree, t_exist, t_mt, t_miss = (at(C, "twenty six plain searches"), at(C, "the tree does them together"), at(C, "only letters that exist"),
                                       at(C, "only m and t exist"), at(C, "a missing child"))
pat_el, _ = pattern_row(".ip", 14, 36, 6, 34)
LET = [chr(97 + k) for k in range(26)]
CW_, CG_ = 22, 3
x0 = (360 - (13 * CW_ + 12 * CG_)) / 2
al = [g("fade", 0.3, pat_el)]
tms = spread(t_means, t_z, 26)
for k, ch in enumerate(LET):
    x, y = x0 + (k % 13) * (CW_ + CG_), 64 + 36 * (k // 13)
    al.append(g("pop", tms[k], cell(x, y, CW_, 30, ch, "on", 14)))
    if ch in "mt":
        al.append(g("fade", t_mt, cell(x, y, CW_, 30, ch, "hit", 14)))
    else:
        al.append(g("fade", t_exist, cell(x, y, CW_, 30, ch, "off", 14)))
MP = {"": (180, 150), "m": (130, 200), "t": (230, 200)}
al.append(g("fade", t_tree, f'<path d="M180 150 L130 200" stroke="{MUT}" stroke-width="2"/><path d="M180 150 L230 200" stroke="{MUT}" stroke-width="2"/>'
            + node("", "on", MP) + node("m", "on", MP) + node("t", "on", MP) + txt(196, 154, "top", 13, MUT, anchor="start")))
al.append(life(f'<path d="M180 150 L130 200" stroke="{LIME}" stroke-width="4"/><path d="M180 150 L230 200" stroke="{LIME}" stroke-width="4"/>' + node("m", "end", MP) + node("t", "end", MP), t_mt + 0.3))
al.append(swap_text(180, 262, ["Twenty six plain searches.", "Only m and t are in the store.", "A missing child leads to no word."],
                    [t_26, t_mt, t_miss], 15, LIME))
figs["AnyLetter"] = "\n".join(al)

# ---------- Watch out: a path is not a word ----------
C = card("A path is not always")
pat_el, cx = pattern_row("t.", PAT_Y, PAT_W, 6, PAT_H)
t_s, t_t = at(C, "search for t dot"), at(C, "search for t dot", word=2)
t_a, t_i = at(C, "a or i"), at(C, "a or i", word=2)
t_nm, t_longer, t_no, t_check = at(C, "neither has a mark"), at(C, "tap and tip are longer"), at(C, "answer is no", word=2), at(C, "check the mark")
pn = [base_tree(), pat_el]
pn.append(ring_walk([(None, ""), (t_t, "t"), (t_a, "ta"), (t_i, "ti")]))
pn.append(life(frame_path(cx, PAT_Y, PAT_W, PAT_H, [(None, 0), (t_t, 1)]), 0.0, t_a))
for p, side in (("ta", "left"), ("ti", "right")):
    pn.append(dead_mark(p, t_nm + (0.5 if p == "ti" else 0.0), side))
pn.append(life(frame_box(POS["tap"][0] - 20, POS["tap"][1] - 20, 40, 40, MUT, 2, 10, dash=True), t_longer, None))
pn.append(life(frame_box(POS["tip"][0] - 20, POS["tip"][1] - 20, 40, 40, MUT, 2, 10, dash=True), t_longer + 0.5, None))
pn.append(answer(316, 8, False, t_no, "pop"))
pn.append(swap_text(180, 272, ["Both nodes are there.", "But neither has a mark.", "Check the mark at the end."],
                    [t_a + 0.2, t_nm, t_check], 15, LIME, colors=[LIME, CORAL, LIME]))
figs["PathNotWord"] = "\n".join(pn)

# ---------- Code: add ----------
C = card("Adding a word builds")
t_each, t_walks, t_makes, t_sets = at(C, "each node holds"), at(C, "add walks the word"), at(C, "if a letter has no child"), at(C, "at the end it sets")
t_same = at(C, "this is the same insert")
node_lines = block("class Node:", body_len("class Node:"), 0)
add_lines = method("addWord")
lines = node_lines + [None] + add_lines
assert len(node_lines) == 4 and len(add_lines) == 7
# indices over non-gap lines: 0..3 are the Node class, 4..10 are addWord
cw, ys, hh = code_window(lines, hls=[(1, t_each, t_walks), (2, t_each, t_walks), (3, t_each, t_walks), (5, t_walks, t_makes), (6, t_walks, t_makes),
                                     (7, t_makes, t_sets), (8, t_makes, t_sets), (10, t_sets, t_same - 0.2)])
figs["CodeAdd"] = cw + "\n" + caption("Same insert as the trie short.", t_same, y=hh + 6 + 24, color=LIME, fs=15)

# ---------- Code: match ----------
C = card("Match tries every")
t_takes, t_none, t_dot, t_any, t_letter, t_miss = (at(C, "match takes a node"), at(C, "when nothing is left"), at(C, "at a dot try every child"),
                                                  at(C, "say yes if any one works"), at(C, "for a letter follow"), at(C, "or say no if it is missing"))
t_end_ = speech_end(C)
match_lines = block("def match(node, word):", body_len("def match(node, word):"), 0)
assert len(match_lines) == 13
cw, ys, hh = code_window(match_lines, hls=[(0, t_takes, t_none - 0.1), (3, t_takes, t_none - 0.1), (1, t_none, t_dot - 0.1), (2, t_none, t_dot - 0.1),
                                           (4, t_dot, t_any - 0.1), (5, t_dot, t_any - 0.1), (6, t_any, t_letter - 0.1), (7, t_any, t_letter - 0.1),
                                           (9, t_letter, t_miss - 0.1), (12, t_letter, t_miss - 0.1), (10, t_miss, None), (11, t_miss, None)])
figs["CodeMatch"] = cw

# ---------- The cost ----------
C = card("One step per letter")
t_list, t_none_, t_two, t_price = (at(C, "a hundred and twenty five thousand"), at(C, "at most twenty five steps"), at(C, "about sixteen thousand"),
                                   at(C, "the price is memory"))
BAR_W = 300


def bar_w(v):
    return max(3.0, BAR_W * v / LIST_WORST)


cs = [g("fade", t_list - 0.4, bold(16, 30, "list, one search", 15, LW, "start")),
      f'<rect class="grow" style="--d:{t_list:.2f}s" x="16" y="38" width="{bar_w(LIST_WORST)}" height="26" rx="2" fill="{CORAL}"/>',
      txt(26, 57, f"{LIST_WORST:,} letter checks", 14, INK, anchor="start", extra=' font-weight="600"', cls="fade", d=t_list + 0.5),
      g("fade", t_none_ - 0.4, bold(16, 104, "tree, no dots", 15, LW, "start")),
      f'<rect class="grow" style="--d:{t_none_:.2f}s" x="16" y="112" width="{bar_w(LETTERS)}" height="26" rx="1.5" fill="{LIME}"/>',
      txt(16 + bar_w(LETTERS) + 10, 131, f"{LETTERS} steps at most", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_none_ + 0.5),
      g("fade", t_two - 0.4, bold(16, 178, "tree, two dots", 15, LW, "start")),
      f'<rect class="grow" style="--d:{t_two:.2f}s" x="16" y="186" width="{bar_w(TRIE_BOUND)}" height="26" rx="2" fill="{LIME}"/>',
      txt(16 + bar_w(TRIE_BOUND) + 10, 205, f"about {round(TRIE_BOUND, -3):,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_two + 0.5),
      caption("5,000 words stored. Tiny bars are 3 px wide.", t_price - 1.0, y=244, color=MUT, fs=12),
      caption("The price is memory for the nodes.", t_price, y=272)]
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
    assert l.strip() and l in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS_T else "estimated timings")
