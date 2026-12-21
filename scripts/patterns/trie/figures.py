"""Generate the trie short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/trie/figures.py src/components/shorts/figures/trie

The traces and the code on the code cards come from the tested module trie.py. The walk timings
come from the narration's word timings (public/shorts/trie/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from trie import Node, WORDS, build, prefixes, ends, insert_trace, walk_trace, collect_trace, longest_common_prefix  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "trie", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []

def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        missing.append(phrase)
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]

def speech_end(card, default=12.0):
    if not MAN:
        return default
    return MAN["cards"][card - 1]["words"][-1][1]

def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out

def spread(t0, t1, n):
    """n times from t0 to t1, evenly."""
    if n == 1:
        return [t0]
    return [t0 + k * (t1 - t0) / (n - 1) for k in range(n)]

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def life(body, t_in, t_out=None, cls="fade"):
    inner = g(cls, t_in, body)
    return g("out", t_out, inner) if t_out is not None else inner

def walk(inner, hops):
    """Nested move layers: hops is a list of (delay, dx, dy), each the offset removed at that time."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out

def path_hops(points, times):
    """points: positions p0..pk (inner drawn at pk); times[j] is when it moves from p[j] to p[j+1]."""
    return [(t, a[0] - b[0], a[1] - b[1]) for t, a, b in zip(times, points, points[1:])]

def swap_list(x, y, items, fs=15, anchor="middle", code=False, gap=0.3):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    cls = "fade code" if code else "fade"
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            assert items[k + 1][0] - t >= 0.5, ("message shown too briefly", s)
            el = g("out", items[k + 1][0] - gap, el)
        parts.append(el)
    return "\n".join(parts)

# ---------- the trie drawing (every node is keyed by its prefix) ----------
TRIE = build()
ALL = prefixes(TRIE)                  # "", c, ca, car, card, care, cart, cat, d, do, dog, dot
ENDS = set(ends(TRIE))
assert ENDS == set(WORDS)
XS = {"card": 47, "care": 93, "cart": 139, "car": 93, "cat": 185, "ca": 139, "c": 139,
      "dog": 253, "dot": 313, "do": 283, "d": 283, "": 211}
assert set(XS) == set(ALL)

def layout(top=26, dy=48):
    return {p: (XS[p], top + dy * len(p)) for p in ALL}

POS = layout()
R = 15
NODE_STYLE = {"on": (LW, G), "end": (LIME, G), "off": (MID, MUT), "bad": (CORAL, INK)}

def node(p, state=None, pos=POS, r=R, fs=15):
    x, y = pos[p]
    if p == "":
        return f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="{LW}"/>'
    state = state or ("end" if p in ENDS else "on")
    fill, ink = NODE_STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(p[-1])}</text>')

def edge(p, color=MUT, w=2, cls="", d=None, pos=POS):
    (x1, y1), (x2, y2) = pos[p[:-1]], pos[p]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'

def tree(marks=True, only=None, pos=POS):
    only = only or ALL
    out = [edge(p, pos=pos) for p in only if p]
    out += [node(p, None if marks else "on", pos=pos) for p in only]
    return "\n".join(out)

def on_top(ps, cls="", d=None):
    """Draw the path's nodes again, so lit edges stay under them."""
    body = "".join(node(p) for p in ps)
    return g(cls, d, body) if cls else body

def ring(p, color=LW, r=21, pos=POS):
    x, y = pos[p]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="3"/>'

def root_label(d=None):
    x, y = POS[""]
    return txt(x + 16, y + 5, "root", 13, MUT, anchor="start", cls="fade" if d is not None else "", d=d)

def ghost(x, y, letter, d, from_p):
    (x1, y1) = POS[from_p]
    return g("pop", d, f'<path d="M{x1:g} {y1:g} L{x:g} {y:g}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>'
                       f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
                       f'<text x="{x:g}" y="{y + 5.4:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">{letter}</text>')

def mark_legend(d=None, x=16, y=30):
    body = (f'<circle cx="{x + 7}" cy="{y - 5}" r="7" fill="{LIME}"/>'
            f'<text x="{x + 20}" y="{y}" font-size="13" fill="{MUT}">= a word ends here</text>')
    return g("fade", d, body) if d is not None else body

STATUS_Y = 262

def status_panel(y=240, h=34):
    return f'<rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'

# ---------- code ----------
def code_window(lines, y0=10, fs=13, lh=21, gap=8, d0=0.2, hl=(), hl_d=None):
    """lines: (indent, parts) or None for a small gap between functions."""
    n = sum(1 for l in lines if l is not None)
    gaps = sum(1 for l in lines if l is None)
    h = 44 + (n - 1) * lh + gaps * gap + 14
    assert y0 + h <= 292, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * n + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    y, i = y0 + 44, 0
    for line in lines:
        if line is None:
            y += gap
            continue
        ind, parts = line
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
        y += lh
        i += 1
    return "\n".join(out)

# Code cards are read from trie.py itself, so they match the tested code line for line.
SRC = open(os.path.join(HERE, "trie.py")).read().splitlines()
KEYWORDS = {"def", "class", "if", "not", "return", "while", "and", "or", "else", "for", "in", "is", "None", "True", "False"}

def source_of(name):
    i = SRC.index(next(l for l in SRC if l.startswith((f"def {name}(", f"class {name}:"))))
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return SRC[i:j]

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

def code_lines(*names):
    out = []
    for k, name in enumerate(names):
        if k:
            out.append(None)
        for l in source_of(name):
            n = len(l) - len(l.lstrip(" "))
            assert n % 4 == 0, l
            out.append((n // 4, colour(l.strip())))
    return out

figs = {}

# ---------- Cover ----------
cov = [tree()]
for k, p in enumerate(("c", "ca", "car")):
    cov.append(edge(p, LIME, 4, "draw", 0.3 + 0.3 * k))
cov.append(on_top(("", "c", "ca", "car")))
cov.append(root_label())
for k, p in enumerate(("card", "care", "cart")):
    cov.append(g("pop", 1.3 + 0.2 * k, ring(p, LIME, 19)))
cov.append(caption("Words that start the same share a path.", 1.9, y=272))
figs["Cover"] = "\n".join(cov)

# ---------- The problem: someone types car ----------
c = 2
t_words = [at(c, w, default=2.0 + 0.5 * k) for k, w in enumerate(("card", "care", "cart", "cat", "dog", "dot"))]
t_types = at(c, "someone types", default=5.5)
t_suggest = at(c, "which words should", default=7.0)
t_itself = at(c, "and is car", default=9.0)
pq = [f'<rect x="40" y="16" width="280" height="46" rx="23" fill="{P}" stroke="{LW}" stroke-width="2"/>',
      txt(64, 45, "⌕", 18, MUT, anchor="start")]
typed = [(t_types, "c", LW), (t_types + 0.5, "ca", LW), (t_types + 1.0, "car", LW)]
pq.append(swap_list(92, 46, typed, fs=20, anchor="start", code=True, gap=0.05))
pq.append(g("fade", t_types + 1.0, f'<rect x="133" y="30" width="2" height="22" fill="{LIME}"/>'))
for k, w in enumerate(WORDS):
    x, y = 28 + (k % 3) * 104, 86 + (k // 3) * 46
    pq.append(g("pop", t_words[k], f'<rect x="{x}" y="{y}" width="96" height="36" rx="8" fill="{LW}"/>'
                                   f'<text x="{x + 48}" y="{y + 24}" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{G}">{w}</text>'))
pq.append(g("up", t_suggest, f'<rect x="28" y="190" width="304" height="40" rx="10" fill="{P}"/>'
                             f'<text x="44" y="215" font-size="15" fill="{LW}">suggest:</text>'
                             f'<text x="200" y="216" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME}">?   ?   ?</text>'))
pq.append(g("up", t_itself, f'<rect x="28" y="238" width="304" height="40" rx="10" fill="{P}"/>'
                            f'<text x="44" y="263" font-size="15" fill="{LW}">is <tspan class="code" font-weight="600">car</tspan> on the list?</text>'
                            f'<text x="300" y="264" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME}">?</text>'))
figs["TheQuestion"] = "\n".join(pq)

# ---------- The obvious way: ask every word ----------
c = 3
t_ask = at(c, "ask each word", default=2.6)
t_six = at(c, "six words take", default=4.6)
t_big = at(c, "with a hundred thousand", default=6.6)
check_t = spread(t_ask + 0.3, t_six + 0.6, len(WORDS))
ew = [txt(16, 26, "typed:", 13, MUT, anchor="start"),
      txt(62, 26, "car", 15, LW, anchor="start", extra=' font-weight="600" class="code"')]
for k, w in enumerate(WORDS):
    y = 40 + k * 32
    ok = w.startswith("car")
    ew.append(f'<rect x="8" y="{y}" width="344" height="28" rx="7" fill="{P}"/>')
    ew.append(txt(20, y + 19, f'"{w}".startswith("car")', 14, LW, anchor="start", extra=' class="code"'))
    ew.append(txt(330, y + 20, "✓" if ok else "✗", 17, LIME if ok else CORAL, extra=' font-weight="600"', cls="pop", d=check_t[k]))
ew.append(swap_list(344, 26, [(t, f"{k + 1} check" + ("s" if k else ""), MUT) for k, t in enumerate(check_t)], fs=13, anchor="end", gap=0.05))
ew.append(g("up", t_big, f'<rect x="8" y="240" width="344" height="48" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                         f'<text x="180" y="260" text-anchor="middle" font-size="13" fill="{MUT}">100,000 words</text>'
                         f'<text x="180" y="280" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">100,000 checks for every letter typed</text>'))
figs["EveryWord"] = "\n".join(ew)

# ---------- Think first: shared starts ----------
c = 4
t_three = at(c, "the same three letters", default=3.6)
t_cat = at(c, "cat shares", default=5.0)
t_dog = at(c, "dog and dot", default=6.6)
t_what = at(c, "what if", default=8.2)
groups = {"card": (3, t_three), "care": (3, t_three), "cart": (3, t_three), "cat": (2, t_cat), "dog": (2, t_dog), "dot": (2, t_dog)}
ss = []
CW, X0 = 34, 112
for k, w in enumerate(WORDS):
    y = 18 + k * 36
    for i, ch in enumerate(w):
        x = X0 + i * (CW + 4)
        ss.append(f'<rect x="{x}" y="{y}" width="{CW}" height="30" rx="6" fill="{LW}"/>')
        n, t = groups[w]
        if i < n:
            ss.append(g("fade", t, f'<rect x="{x}" y="{y}" width="{CW}" height="30" rx="6" fill="{LIME}"/>'))
        ss.append(txt(x + CW / 2, y + 21, ch, 16, G, extra=' font-weight="600" class="code"'))
# brackets on the left
def bracket(y0, y1, label, t, right=False):
    if right:
        x = X0 + 4 * (CW + 4) + 6
        return g("fade", t, f'<path d="M{x} {y0} h8 V{y1} h-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
                            f'<text x="{x + 16}" y="{(y0 + y1) / 2 + 5:g}" class="code" font-size="15" font-weight="600" fill="{LIME}">{label}</text>')
    return g("fade", t, f'<path d="M{X0 - 10} {y0} h-8 V{y1} h8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
                        f'<text x="{X0 - 26}" y="{(y0 + y1) / 2 + 5:g}" text-anchor="end" class="code" font-size="15" font-weight="600" fill="{LIME}">{label}</text>')
ss.append(bracket(20, 118, "car", t_three, right=True))
ss.append(bracket(20, 154, "ca", t_cat))
ss.append(bracket(164, 226, "do", t_dog))
ss.append(caption("Store each shared start once?", t_what, y=276))
figs["SharedStarts"] = "\n".join(ss)

# ---------- The idea: a tree of letters ----------
c = 6
t_root = at(c, "start with an empty root", default=2.2)
t_step = at(c, "each step down", default=4.0)
t_spell = at(c, "a path from the root", default=6.0)
t_split = at(c, "and split where", default=10.0)
lt = [g("pop", t_root, node("")), root_label(t_root + 0.2)]
level_t = spread(t_step, t_step + 1.6, 4)
for lv in range(1, 5):
    ps = [p for p in ALL if len(p) == lv]
    lt.insert(0, g("fade", level_t[lv - 1], "".join(edge(p) for p in ps)))
    lt.append(g("up", level_t[lv - 1], "".join(node(p, "on") for p in ps)))
path_t = spread(t_spell, t_spell + 1.2, 3)
for k, p in enumerate(("c", "ca", "car")):
    lt.append(edge(p, LIME, 4, "draw", path_t[k]))
lt.append(g("fade", t_root, node("")))
for k, p in enumerate(("c", "ca", "car")):
    lt.append(g("fade", path_t[k], node(p, "on")))
for k, p in enumerate(("card", "care", "cart")):
    lt.append(g("pop", t_split + 0.25 * k, ring(p, LIME, 18)))
lt.append(status_panel())
lt.append(swap_list(180, STATUS_Y, [(path_t[0], "c", LW), (path_t[1], "ca", LW), (path_t[2], "car", LIME),
                                    (t_split, "car splits into card, care, cart", LIME)], fs=16, code=True, gap=0.05))
lt.append(caption("Shared starts share one path.", t_split + 1.4, y=290))
figs["LetterTree"] = "\n".join(lt)

# ---------- The end mark ----------
c = 7
t_path = at(c, "car is a path", default=2.4)
t_not = at(c, "but car is not", default=4.4)
t_mark = at(c, "so each node keeps", default=6.2)
t_six = at(c, "six words six marks", default=9.4)
em = [tree(marks=False), root_label()]
em.append(g("fade", t_path, "".join(edge(p, LIME, 4) for p in ("c", "ca", "car")) + "".join(node(p, "on") for p in ("", "c", "ca", "car"))))
em.append(g("pop", t_path, ring("car")))
mark_t = spread(t_mark + 0.6, t_six, len(WORDS))
for k, w in enumerate(sorted(WORDS)):
    em.append(g("pop", mark_t[k], node(w, "end")))
em.append(mark_legend(t_mark + 0.4))
em.append(status_panel())
em.append(swap_list(180, STATUS_Y, [(t_path, "car: a path on the way to card", LW), (t_not, "car: not on our list, no mark", CORAL),
                                    (t_mark, "a mark: a word ends here", LIME), (t_six, "6 words, 6 marks", LIME)], fs=15))
figs["EndMark"] = "\n".join(em)

# ---------- The walk: insert every word, letter by letter ----------
c = 8
anchors = [at(c, "card makes", default=7.0), at(c, "care reuses", default=9.0), at(c, "cart does", default=11.5),
           at(c, "cat reuses", default=13.0), at(c, "dog makes", default=15.0), at(c, "dot reuses", default=17.5)]
t_end = speech_end(c, default=20.0)
t_intro = at(c, "walk down from the root", default=2.6)
t_mark_word = at(c, "then mark the last node", default=5.8)
fresh = Node()
traces = [insert_trace(fresh, w) for w in WORDS]
bounds = anchors + [t_end + 0.4]
iw = [root_label(0.2)]
edges_l, nodes_l, rings_l, msgs = [], [], [], []
count = 0
counts = [(0.2, "nodes: 0", MUT)]
for k, (w, steps) in enumerate(zip(WORDS, traces)):
    t0, t1 = bounds[k], bounds[k + 1]
    hop = min(0.42, (t1 - t0 - 0.6) / len(steps))
    hop_t = [t0 + 0.25 + hop * j for j in range(len(steps))]
    pts = [POS[""]] + [POS[p] for p, _ in steps]
    rings_l.append(life(walk(ring(w), path_hops(pts, hop_t)), t0, t1 - 0.05))
    made = 0
    for (p, kind), t in zip(steps, hop_t):
        if kind == "new":
            made += 1
            count += 1
            edges_l.append(edge(p, MUT, 2, "draw", t))
            nodes_l.append(g("pop", t + 0.1, node(p, "on")))
            counts.append((t + 0.1, f"nodes: {count}", MUT))
    nodes_l.append(g("pop", hop_t[-1] + 0.35, node(w, "end")))
    reused = len(steps) - made
    msg = f"insert {w}: " + (f"reuse {reused}, " if reused else "") + f"{made} new"
    msgs.append((t0, msg, LW))
# counter swaps can be fast; keep each visible at least a moment
counts2 = [counts[0]]
for t, s, col in counts[1:]:
    counts2.append((max(t, counts2[-1][0] + 0.5), s, col))
assert count == len(ALL) - 1 == 11
iw += edges_l + [g("fade", 0.2, node(""))] + nodes_l + rings_l
iw.append(swap_list(16, 30, counts2, fs=14, anchor="start", gap=0.05))
iw.append(mark_legend(t_mark_word, x=16, y=52))
iw.append(status_panel())
iw.append(swap_list(180, STATUS_Y, [(t_intro, "one letter at a time", MUT)] + msgs, fs=15, code=False))
iw.append(caption(f"{sum(len(w) for w in WORDS)} letters, {count} nodes.", t_end + 0.6, y=290))
figs["InsertWalk"] = "\n".join(iw)

# ---------- The walk: search card, then cow ----------
c = 9
t_find = at(c, "to find card", default=2.4)
t_every = at(c, "every node is there", default=4.6)
t_marked = at(c, "the last one is marked", default=5.8)
t_found = at(c, "found", default=7.0)
t_cow = at(c, "now search for cow", default=7.8)
t_none = at(c, "there is no node", default=9.4)
t_noword = at(c, "no word starts", default=12.0)
seen, how = walk_trace(TRIE, "card")
assert how == "word" and seen[-1] == "card"
sw = [tree(), root_label(), mark_legend()]
hop_t = spread(t_find + 0.6, t_every, len(seen) - 1)
pts = [POS[p] for p in seen]
lit = "".join(edge(p, LIME, 4, "draw", t) for p, t in zip(seen[1:], hop_t))
sw.append(g("out", t_cow - 0.1, lit))
sw.append(on_top(seen))
sw.append(life(walk(ring("card"), path_hops(pts, hop_t)), t_find, t_cow - 0.1))
x, y = POS["card"]
sw.append(life(txt(x - 30, y + 6, "✓", 18, LIME, extra=' font-weight="600"'), t_marked, t_cow - 0.1, "pop"))
seen2, how2 = walk_trace(TRIE, "cow")
assert how2 == "missing" and seen2 == ["", "c"]
sw.append(g("fade", t_cow + 0.5, edge("c", LIME, 4)))
sw.append(on_top(("", "c")))
sw.append(g("fade", t_cow, walk(ring("c"), path_hops([POS[""], POS["c"]], [t_cow + 0.5]))))
sw.append(ghost(78, POS["ca"][1], "o", t_none, "c"))
sw.append(txt(50, POS["ca"][1] + 6, "✗", 18, CORAL, extra=' font-weight="600"', cls="pop", d=t_none + 0.2))
sw.append(status_panel())
sw.append(swap_list(180, STATUS_Y, [(t_find, "search card", LW), (t_marked, "card: every node, and a mark ✓", LIME),
                                    (t_cow, "search cow", LW), (t_none, "cow: no node for o ✗", CORAL),
                                    (t_noword, "no word starts with co", CORAL)], fs=15))
figs["SearchWalk"] = "\n".join(sw)

# ---------- Starts with: car has no mark ----------
c = 10
t_car = at(c, "search for car", default=2.4)
t_last = at(c, "reaches its last letter", default=3.6)
t_nomark = at(c, "has no mark", default=4.6)
t_notword = at(c, "so car is not", default=5.8)
t_asks = at(c, "starts with only asks", default=7.4)
t_did = at(c, "it did", default=9.6)
seen, how = walk_trace(TRIE, "car")
assert how == "no mark" and seen == ["", "c", "ca", "car"]
st = [tree(), root_label(), mark_legend()]
hop_t = spread(t_car + 0.5, t_last + 0.3, 3)
st.append("".join(edge(p, LIME, 4, "draw", t) for p, t in zip(seen[1:], hop_t)))
st.append(on_top(seen))
st.append(walk(g("fade", t_car, ring("car")), path_hops([POS[p] for p in seen], hop_t)))
x, y = POS["car"]
st.append(txt(x - 26, y - 6, "no", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_nomark))
st.append(txt(x - 26, y + 10, "mark", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_nomark))
for k, p in enumerate(("card", "care", "cart")):
    st.append(edge(p, LIME, 4, "draw", t_did + 0.1 * k))
    st.append(g("fade", t_did + 0.1 * k, node(p)))
st.append(on_top(("car",)))
st.append(f'<rect x="8" y="240" width="344" height="50" rx="10" fill="{P}"/>')
st.append(g("fade", t_notword, txt(22, 260, 'search("car")', 14, LW, anchor="start", extra=' class="code"') +
            txt(338, 260, "False", 14, CORAL, anchor="end", extra=' font-weight="600" class="code"')))
st.append(g("fade", t_did, txt(22, 281, 'starts_with("car")', 14, LW, anchor="start", extra=' class="code"') +
            txt(338, 281, "True", 14, LIME, anchor="end", extra=' font-weight="600" class="code"')))
figs["StartsWith"] = "\n".join(st)

# ---------- Why it works: one node, one start ----------
c = 11
t_below = at(c, "every word below", default=2.4)
t_group = at(c, "so reaching a node", default=5.6)
t_missing = at(c, "and a missing node", default=8.6)
os_ = [g("fade", t_below, f'<rect x="24" y="100" width="186" height="140" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2" stroke-dasharray="6 5"/>'),
       tree(), root_label(), mark_legend()]
os_.append(g("pop", t_below, ring("ca", LIME)))
for k, p in enumerate(("cat", "card", "care", "cart")):
    os_.append(g("pop", t_group + 0.25 * k, ring(p, LIME, 19)))
os_.append(ghost(334, POS["do"][1], "i", t_missing, "d"))
os_.append(txt(334, POS["do"][1] + 34, "✗", 18, CORAL, extra=' font-weight="600"', cls="pop", d=t_missing + 0.2))
os_.append(swap_list(180, 270, [(t_below, "every word below ca starts with ca", LIME),
                                (t_group, "reach ca: 4 words found at once", LIME),
                                (t_missing, "no node for di: every di word ruled out", CORAL)], fs=15))
figs["OneStart"] = "\n".join(os_)

# ---------- The cost: bars to scale ----------
c = 12
t_one = at(c, "car takes three steps", default=4.0)
t_scan = at(c, "scanning the list", default=8.0)
t_build = at(c, "building the tree", default=11.0)
t_mem = at(c, "the price is memory", default=15.0)
co = [txt(180, 24, "is there a word starting with car?", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      txt(180, 42, "word list of 100,000 words", 13, MUT, cls="fade", d=0.2)]
rows = [("walk the trie", "3 steps", 3, LIME, t_one), ("scan every word", "100,000 checks", 328, CORAL, t_scan)]
for k, (lab, val, wd, col, d) in enumerate(rows):
    y = 70 + k * 62
    co.append(txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=d - 0.2))
    co.append(f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y + 8}" width="{wd}" height="22" rx="{min(5, wd / 2):g}" fill="{col}"/>')
    co.append(txt(344 if wd > 100 else 28, y + 46 if wd > 100 else y + 25, val, 14, col, anchor="end" if wd > 100 else "start",
                  extra=' font-weight="600"', cls="fade", d=d + 0.5))
co.append(g("up", t_build, f'<rect x="8" y="196" width="344" height="32" rx="8" fill="{P}"/>'
                           f'<text x="20" y="217" font-size="14" fill="{LW}">build once: 1 step per letter of every word</text>'))
co.append(g("up", t_mem, f'<rect x="8" y="234" width="344" height="32" rx="8" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
                         f'<text x="20" y="255" font-size="14" fill="{LW}">memory: 1 node per different start</text>'))
co.append(caption("Bars drawn to scale.", t_mem + 1.0, y=288, color=MUT))
figs["Cost"] = "\n".join(co)

# ---------- Code ----------
figs["CodeInsert"] = code_window(code_lines("Node", "insert"), y0=8, hl=(7, 8))
figs["CodeSearch"] = code_window(code_lines("walk", "search", "starts_with"), y0=6, lh=19, gap=6, hl=(9, 11))
figs["CodeComplete"] = code_window(code_lines("complete", "collect"), y0=6, lh=20, gap=6, hl=(7, 8, 9, 11))

# ---------- A second shape: autocomplete ----------
c = 15
t_walk = at(c, "walk down to the car node", default=3.6)
t_visit = at(c, "then visit everything", default=5.6)
t_each = at(c, "each marked node", default=8.4)
t_out = at(c, "card care and cart come out", default=10.2)
t_end15 = speech_end(c, default=13.0)
visits, found = collect_trace(TRIE, "car")
assert visits == ["car", "card", "care", "cart"] and found == ["card", "care", "cart"]
tour = ["", "c", "ca", "car", "card", "car", "care", "car", "cart"]
down_t = spread(t_walk + 0.4, t_walk + 1.6, 3)
dfs_t = spread(t_visit + 0.8, t_out + 0.4, 6)
hop_t = increasing(down_t + dfs_t, 0.3)
ac = [tree(), root_label(), mark_legend()]
ac.append("".join(edge(p, LIME, 4, "draw", t) for p, t in zip(("c", "ca", "car"), down_t)))
ac.append(on_top(("", "c", "ca", "car")))
others = [p for p in ALL if p and not p.startswith("car") and p not in ("c", "ca")]
ac.append(g("fade", t_visit, "".join(node(p, "off") for p in others)))
ac.append(walk(g("fade", t_walk, ring("cart")), path_hops([POS[p] for p in tour], hop_t)))
ac.append(status_panel(243, 36))
ac.append(txt(20, 266, "suggest:", 14, MUT, anchor="start"))
arrive = {tour[j + 1]: hop_t[j] for j in range(len(tour) - 1)}
for k, w in enumerate(found):
    t = arrive[w] + 0.2
    x = 96 + k * 84
    ac.append(g("pop", t, f'<rect x="{x}" y="247" width="76" height="28" rx="7" fill="{LIME}"/>'
                          f'<text x="{x + 38}" y="266" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">{w}</text>'))
ac.append(caption("Already in letter order.", t_end15 + 0.3, y=294))
figs["Autocomplete"] = "\n".join(ac)

# ---------- Where it shows up ----------
c = 17
t_lcp = at(c, "for the longest start", default=2.4)
t_grid = at(c, "to find words in a letter grid", default=7.6)
t_spell = at(c, "spell checkers", default=14.6)

def panel(y, h, title, body, d):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
                      f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}')

assert longest_common_prefix(["card", "care", "cart"]) == "car"
# panel 1: a mini chain c-a-r that forks into d, e, t
mini = []
chain = [(40, 70), (76, 70), (112, 70)]
for (x1, y1), (x2, y2) in zip(chain, chain[1:]):
    mini.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{LIME}" stroke-width="3"/>')
for (x, y), (lx, ly) in zip([(152, 46), (152, 70), (152, 94)], [chain[-1]] * 3):
    mini.append(f'<path d="M{lx} {ly} L{x} {y}" stroke="{MUT}" stroke-width="1.5"/>')
for (x, y), ch in zip(chain, "car"):
    mini.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{LIME}"/><text x="{x}" y="{y + 4.5}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{ch}</text>')
for (x, y), ch in zip([(152, 46), (152, 94), (152, 70)], "dte"):
    mini.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{LW}"/><text x="{x}" y="{y + 4}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">{ch}</text>')
mini.append(txt(180, 66, "one child, no mark: go on", 13, MUT, anchor="start"))
mini.append(txt(180, 86, "card, care, cart → car", 13, LW, anchor="start", extra=' font-weight="600"'))
# panel 2: a letter grid with a word lit up
GRID = ["cax", "mrd", "zot"]
lit_cells = [(0, 0), (0, 1), (1, 1), (1, 2)]   # c a r d
gb = []
for r_, row in enumerate(GRID):
    for c_, ch in enumerate(row):
        x, y = 26 + c_ * 30, 136 + r_ * 24
        on = (r_, c_) in lit_cells
        gb.append(f'<rect x="{x}" y="{y}" width="26" height="22" rx="4" fill="{LIME if on else LW}"/>'
                  f'<text x="{x + 13}" y="{y + 16}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{ch}</text>')
gb.append(txt(130, 152, "grid and trie move together", 13, MUT, anchor="start"))
gb.append(txt(130, 172, "no word starts that way: stop", 13, MUT, anchor="start"))
gb.append(txt(130, 192, "found: card", 13, LW, anchor="start", extra=' font-weight="600"'))
# panel 3: other uses
p3 = (txt(22, 260, "spell check: is the word on the list?", 13, LW, anchor="start") +
      txt(22, 280, "internet routing: longest matching prefix", 13, LW, anchor="start"))
figs["Variants"] = "\n".join([
    panel(4, 96, "Longest shared start", "".join(mini), t_lcp),
    panel(104, 108, "Words in a letter grid", "".join(gb), t_grid),
    panel(216, 74, "Spell checkers and routers", p3, t_spell),
])

# ---------- Spot it ----------
c = 18
items = ["Many words, many prefix questions", "Autocomplete or starts with", "A word list checked again and again"]
t_items = [at(c, "look for many words", default=2.4), at(c, "autocomplete starts with", default=5.4), at(c, "or a word list", default=7.0)]
t_ask = at(c, "then ask", default=9.4)
sp = []
for k, it in enumerate(items):
    y = 14 + k * 52
    sp.append(g("up", t_items[k], f'<rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
                                  f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
                                  f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text>'))
sp.append(g("pop", t_ask, f'<rect x="8" y="186" width="344" height="80" rx="12" fill="{LIME}"/>'
                          f'<text x="180" y="214" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
                          f'<text x="180" y="244" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">Which words share this start?</text>'))
figs["SpotIt"] = "\n".join(sp)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'="[^"]*None', body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
