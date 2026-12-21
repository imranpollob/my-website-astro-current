"""Generate the lc-word-search-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-word-search-ii/figures.py src/components/shorts/figures/lc-word-search-ii
Walk timings come from public/shorts/lc-word-search-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import copy, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (build, count_paths, find_words, find_words_each, find_words_no_clear,  # noqa: E402
                      find_words_trie, grid, prefixes, steps_trie, trace_each, trace_trie)

OUT = sys.argv[1]
SLUG = "lc-word-search-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example, checked against the tested code ----------
BOARD = grid(["rope", "ktns", "anet"])
WORDS = ["rope", "rose", "rot", "net"]
ANSWER = ["rope", "rot", "net"]
for _f in (find_words_each, find_words_trie, find_words):
    assert sorted(_f(copy.deepcopy(BOARD), WORDS)) == sorted(ANSWER)
assert find_words(copy.deepcopy(BOARD), WORDS) == ANSWER
assert find_words_no_clear(copy.deepcopy(BOARD), WORDS) == ["rope", "rot", "net", "net"]
ROWS, COLS = 3, 4
PATHS = {"rope": [(0, 0), (0, 1), (0, 2), (0, 3)], "rot": [(0, 0), (0, 1), (1, 1)],
         "net": [(1, 2), (2, 2), (2, 3)], "net2": [(2, 1), (2, 2), (2, 3)]}
for _w, _p in PATHS.items():
    assert "".join(BOARD[r][c] for r, c in _p) == _w.rstrip("2")

SMALL = grid(["po", "st"])
assert find_words(copy.deepcopy(SMALL), ["stop", "post", "pop"]) == ["stop"]
STOP = [(1, 0), (1, 1), (0, 1), (0, 0)]
assert "".join(SMALL[r][c] for r, c in STOP) == "stop"

EV2, F2 = trace_trie(BOARD, WORDS, trim=False)
assert F2 == ANSWER
I_BACK_R = EV2.index(("back", (0, 0), "r"))
EV_R, EV_REST = EV2[:I_BACK_R + 1], EV2[I_BACK_R + 1:]
EV3, F3 = trace_trie(BOARD, WORDS, trim=True)
assert F3 == ANSWER and [s for k, c, s in EV3 if k == "trim"] == ["rope", "rop", "rot", "net", "ne", "n"]
assert steps_trie(BOARD, WORDS, trim=False) == 11 and steps_trie(BOARD, WORDS, trim=True) == 8
EV_ROSE, OK_ROSE = trace_each(BOARD, "rose")
EV_ROPE, OK_ROPE = trace_each(BOARD, "rope")
assert not OK_ROSE and OK_ROPE

TRIE = build(WORDS)
ALL = prefixes(TRIE)
assert ALL == ["", "n", "ne", "net", "r", "ro", "rop", "rope", "ros", "rose", "rot"]
ENDS = {"rope", "rose", "rot", "net"}

# the costs on the cards (test_cost_numbers_12 and the small-grid formula tests)
PATHS_12 = count_paths(12, 12, 10)
PER_WORD = sum(PATHS_12[:6])
EACH_TOTAL = 30_000 * PER_WORD
NO_TRIM = sum(PATHS_12)
assert (PER_WORD, EACH_TOTAL, NO_TRIM) == (43_824, 1_314_720_000, 1_883_664)
BUILD = 30_000 * 10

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


def schedule(n, anchors, t_last):
    """Times for n events: anchors maps event index -> time; the rest are spaced evenly between anchors."""
    keys = sorted(anchors)
    if keys[-1] != n - 1:
        anchors = dict(anchors)
        anchors[n - 1] = max(t_last, anchors[keys[-1]] + 0.15 * (n - 1 - keys[-1]))
        keys.append(n - 1)
    if keys[0] != 0:
        anchors = dict(anchors)
        anchors[0] = anchors[keys[0]] - 0.15 * keys[0]
        keys.insert(0, 0)
    out = [0.0] * n
    for a, b in zip(keys, keys[1:]):
        ta, tb = anchors[a], anchors[b]
        assert tb >= ta, (a, b, ta, tb)
        for i in range(a, b + 1):
            out[i] = ta + (tb - ta) * (i - a) / (b - a)
    return out


# ---------- helpers (from the two-pointers, island and trie shorts) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    if code:
        a = f' class="{cls} code" style="--d:{d:.2f}s"' if cls else ' class="code"'
        return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def life(body, t_in, t_out=None, cls="fade"):
    inner = g(cls, t_in, body)
    return g("out", t_out, inner) if t_out is not None else inner


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle", code=False, colors=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = (colors[k] if colors else (final_fill if (last and final_fill) else fill))
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            assert times[k + 1] - t >= 0.4, ("shown too briefly", v)
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def pill(x, y, w, h, s, fill=LIME, ink=G, fs=14, cls="", d=None, code=True):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    k = ' class="code"' if code else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{h / 2:g}" fill="{fill}"/>'
            f'<text{k} x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(s)}</text></g>')


def frame_box(x, y, w, h, color=LIME, sw=2, rx=8, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{da}/>'


def tick(cx, cy, d, r=10):
    return g("pop", d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{LIME}"/>'
             f'<path d="M{cx - r * 0.45:g} {cy:g} L{cx - r * 0.1:g} {cy + r * 0.38:g} L{cx + r * 0.48:g} {cy - r * 0.4:g}" '
             f'stroke="{G}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def cross(cx, cy, d, r=10, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def status_panel(y, texts, times, final_fill=LIME, h=40, fs=14):
    return (f'<rect class="fade" style="--d:0.20s" x="8" y="{y}" width="344" height="{h}" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


# ---------- the letter grid ----------
class Grid:
    def __init__(self, board, x0, y0, s, pitch, fs):
        self.b, self.x0, self.y0, self.s, self.p, self.fs = board, x0, y0, s, pitch, fs

    def xy(self, r, c):
        return self.x0 + c * self.p, self.y0 + r * self.p

    def ctr(self, r, c):
        x, y = self.xy(r, c)
        return x + self.s / 2, y + self.s / 2

    def cell(self, r, c, state="on", label=None):
        fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT), "dim": (P, MUT)}[state]
        x, y = self.xy(r, c)
        ch = self.b[r][c] if label is None else label
        return (f'<rect x="{x:g}" y="{y:g}" width="{self.s}" height="{self.s}" rx="6" fill="{fill}"/>'
                f'<text class="code" x="{x + self.s / 2:g}" y="{y + self.s / 2 + self.fs * 0.36:g}" text-anchor="middle" '
                f'font-size="{self.fs}" font-weight="600" fill="{ink}">{esc(ch)}</text>')

    def all(self, state="on"):
        return "".join(self.cell(r, c, state) for r in range(len(self.b)) for c in range(len(self.b[0])))

    def ring(self, r, c, color=LW, w=3, pad=4):
        x, y = self.xy(r, c)
        return f'<rect x="{x - pad:g}" y="{y - pad:g}" width="{self.s + 2 * pad}" height="{self.s + 2 * pad}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>'

    def line(self, cells, color=G, w=4, cls="", d=None, dash=False):
        pts = " L".join(f"{self.ctr(r, c)[0]:g} {self.ctr(r, c)[1]:g}" for r, c in cells)
        a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
        da = ' stroke-dasharray="5 5"' if dash else ""
        glyphs = "".join(f'<text class="code" x="{self.ctr(r, c)[0]:g}" y="{self.ctr(r, c)[1] + self.fs * 0.36:g}" text-anchor="middle" '
                         f'font-size="{self.fs}" font-weight="600" fill="{G}">{esc(self.b[r][c])}</text>' for r, c in cells)
        return f'<path{a} d="M{pts}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{da}/>' + glyphs


# ---------- the trie drawing (every node is keyed by its start) ----------
POS = {"": (285, 24), "r": (240, 64), "ro": (240, 104), "rop": (200, 144), "rope": (200, 184),
       "ros": (240, 144), "rose": (240, 184), "rot": (280, 144), "n": (330, 64), "ne": (330, 104), "net": (330, 144)}
assert set(POS) == set(ALL)
R = 13


def tnode(p, state="on", pos=POS, r=R, fs=14):
    x, y = pos[p]
    if p == "":
        return f'<circle cx="{x:g}" cy="{y:g}" r="8" fill="{LW}"/>'
    fill, ink = {"on": (LW, G), "end": (LIME, G), "off": (MID, MUT), "bad": (CORAL, INK)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(p[-1])}</text>')


def tedge(p, color=MUT, w=2, pos=POS):
    (x1, y1), (x2, y2) = pos[p[:-1]], pos[p]
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def tring(p, color=LW, r=18, sw=3, pos=POS):
    x, y = pos[p]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def wlabel(p, fill=MUT, pos=POS):
    x, y = pos[p]
    return f'<text class="code" x="{x:g}" y="{y + 27:g}" text-anchor="middle" font-size="12" fill="{fill}">{esc(p)}</text>'


def ghost(parent, letter, dx=0, dy=40, pos=POS):
    px, py = pos[parent]
    x, y = px + dx, py + dy
    return (f'<path d="M{px:g} {py + R:g} L{x:g} {y - R:g}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{CORAL}">{esc(letter)}</text>')


def trie_full(labels=True, nodes=None):
    nodes = ALL if nodes is None else nodes
    out = [tedge(p) for p in nodes if p]
    out += [tnode(p, "end" if p in ENDS else "on") for p in nodes]
    if labels:
        out += [wlabel(p) for p in nodes if p in ENDS]
    return "".join(out)


def root_label(d=None):
    x, y = POS[""]
    return txt(x - 14, y + 5, "root", 13, MUT, anchor="end", cls="fade" if d is not None else "", d=d)


# ---------- the walk on the grid and the trie, from a trace ----------
WG = Grid(BOARD, 10, 54, 34, 38, 17)


def replay(events, times, gr=WG, trie=True, miss_len=0.55, found_cb=None, hold=None):
    """Draw a trace: path cells lime while on the path, trie nodes ringed while on the path,
    misses flash a coral ring. Returns the SVG parts."""
    out = []
    open_at = {}
    end_t = times[-1] + 0.6 if hold is None else hold
    for (kind, cell_, s), t in zip(events, times):
        if kind == "enter":
            open_at[(cell_, s)] = t
        elif kind == "back":
            t0 = open_at.pop((cell_, s))
            out.append(life(gr.cell(*cell_, "hit"), t0, t))
            if trie:
                out.append(life(tring(s), t0, t))
        elif kind == "miss":
            out.append(life(gr.ring(*cell_, CORAL, 3), t, t + miss_len))
        elif kind == "found" and found_cb:
            out.append(found_cb(s, t))
    for (cell_, s), t0 in open_at.items():
        out.append(life(gr.cell(*cell_, "hit"), t0, end_t))
        if trie:
            out.append(life(tring(s), t0, end_t))
    return out


def found_row(y, words, times, x0=10, w=42, gap=4, colors=None):
    out = [txt(x0, y + 17, "found", 13, MUT, anchor="start", cls="fade", d=0.2)]
    for k, (wd, t) in enumerate(zip(words, times)):
        fill, ink = (colors[k] if colors else (LIME, G))
        out.append(pill(x0 + 40 + k * (w + gap), y, w, 26, wd, fill, ink, 13, "pop", t))
    return out


figs = {}

# ============================================================ Cover
CG = Grid(BOARD, 14, 34, 44, 50, 22)
cv = [CG.all()]
for k, w in enumerate(["rope", "rot", "net"]):
    cv.append(g("fade", 0.4 + 0.5 * k, "".join(CG.cell(r, c, "hit") for r, c in PATHS[w])))
for k, w in enumerate(WORDS):
    y = 46 + 40 * k
    ok = w in ANSWER
    cv.append(g("up", 0.3 + 0.25 * k, f'<rect x="232" y="{y - 20}" width="116" height="32" rx="10" fill="{P}"/>'
                + bold(248, y + 1, w, 17, LW if ok else MUT, "start", code=True)))
    cv.append((tick if ok else cross)(326, y - 4, 1.6 + 0.15 * k, 9))
cv.append(caption("rope, rot, net", 2.4, y=226, fs=20))
cv.append(txt(180, 256, "rose: no s touches the o", 14, MUT, cls="fade", d=2.6))
figs["Cover"] = "\n".join(cv)

# ============================================================ The problem: the grid
C = card("Spell words by stepping")
t_here, t_rope, t_right = at(C, "here is a grid"), at(C, "rope starts at the r"), at(C, "steps right three times")
t_rot, t_down = at(C, "rot turns down"), at(C, "turns down after the o", word=1)
t_net, t_runs = at(C, "net starts at an n"), at(C, "runs to the bottom corner")
t_rose, t_none = at(C, "rose needs an s"), at(C, "there is none")
t_ans = at(C, "so the answer is")
PG = Grid(BOARD, 14, 40, 44, 50, 22)
tg = [g("fade", 0.2, PG.all())]
for k, w in enumerate(WORDS):
    y = 52 + 40 * k
    tg.append(g("up", t_here + 0.3 + 0.2 * k, f'<rect x="232" y="{y - 20}" width="116" height="32" rx="10" fill="{P}"/>'
                + bold(248, y + 1, w, 17, LW, "start", code=True)))


def trace_word(cells, t0, t1, keep_until=None):
    ts = spread(t0, t1, len(cells))
    out = []
    for (r, c), t in zip(cells, ts):
        out.append(life(PG.cell(r, c, "hit"), t, keep_until))
    out.append(life(PG.line(cells, G, 3), ts[-1] + 0.1, keep_until))
    return out


tg += trace_word(PATHS["rope"], t_rope + 0.2, t_right + 0.5, t_rot - 0.1)
tg.append(tick(326, 48, t_right + 0.5, 9))
tg += trace_word(PATHS["rot"], t_rot - 0.05, t_down + 0.15, t_net - 0.05)
tg.append(tick(326, 128, t_down + 0.15, 9))
tg += trace_word(PATHS["net"], t_net + 0.05, t_runs + 0.3, t_rose - 0.1)
tg.append(tick(326, 168, t_runs + 0.3, 9))
tg.append(life(PG.cell(0, 0, "hit") + PG.cell(0, 1, "hit"), t_rose + 0.1, t_ans - 0.1))
for k, (r, c) in enumerate([(0, 0), (0, 2), (1, 1)]):
    tg.append(life(PG.ring(r, c, CORAL, 3), t_none + 0.1 * k, t_ans - 0.1))
tg.append(life(txt(115, 198, "no s next to the o", 14, CORAL, extra=' font-weight="600"'), t_none + 0.2, t_ans - 0.1))
tg.append(cross(326, 88, t_none + 0.3, 9))
for w in ANSWER:
    tg.append(life("".join(PG.cell(r, c, "hit") for r, c in PATHS[w]), t_ans + 0.2))
tg.append(caption("Answer: rope, rot, net", t_ans + 0.4, y=270, fs=17))
figs["TheGrid"] = "\n".join(tg)

# ============================================================ The problem: small rules
C = card("Step up, down")
t_stop, t_round, t_post, t_corner = at(C, "stop goes all"), at(C, "all the way around"), at(C, "post fails"), at(C, "only touch at a corner")
t_pop, t_twice, t_each = at(C, "pop fails too"), at(C, "needs the p twice"), at(C, "each word found")
SG = Grid(SMALL, 30, 46, 70, 78, 30)
sr = [g("fade", 0.2, SG.all())]
# stop: all the way round
ts = spread(t_stop + 0.3, t_round + 0.8, 4)
for (r, c), t in zip(STOP, ts):
    sr.append(life(SG.cell(r, c, "hit"), t, t_post - 0.1))
sr.append(life(SG.line(STOP, G, 4), ts[-1] + 0.1, t_post - 0.1))
# post: p, o, then a corner step to s
PO = [(0, 0), (0, 1)]
for (r, c), t in zip(PO, spread(t_post + 0.2, t_post + 0.6, 2)):
    sr.append(life(SG.cell(r, c, "hit"), t, t_pop - 0.1))
sr.append(life(SG.line([(0, 1), (1, 0)], CORAL, 4, dash=True) + SG.cell(1, 0, "bad"), t_corner, t_pop - 0.1))
sr.append(life(bold(108, 218, "only a corner touch", 14, CORAL), t_corner + 0.2, t_pop - 0.1))
# pop: p, o, p again
sr.append(life(SG.cell(0, 0, "hit") + SG.cell(0, 1, "hit"), t_pop + 0.2, t_each - 0.1))
x0_, y0_ = SG.ctr(0, 0)
x1_, y1_ = SG.ctr(0, 1)
sr.append(life(f'<path d="M{x1_:g} {y1_ - 18:g} C{x1_ - 20:g} {y0_ - 62:g} {x0_ + 20:g} {y0_ - 62:g} {x0_ + 6:g} {y0_ - 22:g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>'
               + SG.ring(0, 0, CORAL, 4) + bold(108, 218, "the p twice", 14, CORAL), t_twice, t_each - 0.1))
for k, (w, ok, t) in enumerate([("stop", True, t_round + 0.9), ("post", False, t_corner + 0.3), ("pop", False, t_twice + 0.3)]):
    y = 66 + 52 * k
    sr.append(g("fade", t - 0.6, f'<rect x="224" y="{y - 22}" width="124" height="36" rx="10" fill="{P}"/>' + bold(242, y + 2, w, 18, LW, "start", code=True)))
    sr.append((tick if ok else cross)(324, y - 4, t, 10))
sr.append(life("".join(SG.cell(r, c, "hit") for r, c in STOP), t_each))
sr.append(caption("Each word once, in any order.", t_each + 0.2, y=270))
figs["SmallRules"] = "\n".join(sr)

# ============================================================ The rules
C = card("A small grid, but up to")
t_grid, t_144, t_list, t_each, t_path, t_huge = (at(C, "the grid is at most"), at(C, "a hundred and forty four"), at(C, "the list can hold"),
                                                 at(C, "each word has"), at(C, "a path is never"), at(C, "the grid is small", nth=1))
rl = []
for r in range(12):
    for c in range(12):
        rl.append(f'<rect x="{16 + c * 11}" y="{30 + r * 11}" width="9" height="9" rx="2" fill="{LW}"/>')
rl = [g("fade", t_grid, "".join(rl))]
rl.append(bold(81, 180, "12 × 12", 18, LW, cls="fade", d=t_grid + 0.4, code=True))
rl.append(txt(81, 200, "144 cells", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_144))
for k, (big, small, t) in enumerate([("30,000", "different words", t_list), ("1 to 10", "lowercase letters each", t_each),
                                     ("≤ 10", "cells in any path", t_path)]):
    y = 22 + 64 * k
    rl.append(g("up", t, f'<rect x="164" y="{y}" width="188" height="56" rx="12" fill="{P}"/>'
                + bold(178, y + 27, big, 22, LIME, "start", code=True) + txt(178, y + 47, small, 13, LW, anchor="start")))
rl.append(caption("A small grid, a huge list.", t_huge, y=270))
figs["Rules"] = "\n".join(rl)

# ============================================================ Think first: shared start
C = card("What do rope, rose and rot share?")
t_all, t_ro, t_alone, t_three, t_one = (at(C, "all three start"), at(C, "then o"), at(C, "searching for each word alone"),
                                        at(C, "three times"), at(C, "could one walk"))
sh = []
for k, w in enumerate(["rope", "rose", "rot"]):
    y = 26 + 44 * k
    for i, ch in enumerate(w):
        x = 16 + i * 38
        sh.append(g("up", 0.3 + 0.2 * k, f'<rect x="{x}" y="{y}" width="34" height="34" rx="6" fill="{LW}"/>'
                    + bold(x + 17, y + 23, ch, 18, G, code=True)))
sh.append(life(frame_box(10, 20, 80, 128, LIME, 3, 10), t_all))
sh.append(txt(50, 166, "same start", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_ro))
SHG = Grid(BOARD, 184, 30, 36, 40, 17)
sh.append(g("fade", 0.2, SHG.all()))
walks = spread(t_alone + 0.3, t_three + 0.2, 3)
for k, t in enumerate(walks):
    sh.append(life(SHG.cell(0, 0, "hit") + SHG.cell(0, 1, "hit") + SHG.line([(0, 0), (0, 1)], G, 3), t, t + 0.75))
sh.append(txt(262, 172, "r to o, walked", 14, MUT, cls="fade", d=walks[0]))
sh.append(swap_text(262, 200, ["1 time", "2 times", "3 times"], walks, fs=18, fill=LW, final_fill=CORAL))
sh.append(caption("One walk for all three?", t_one, y=262))
figs["SharedStart"] = "\n".join(sh)

# ============================================================ Think first: give up
C = card("When can a path give up?")
t_say, t_n, t_no, t_can = at(C, "say a path has spelled"), at(C, "step on to the n"), at(C, "no word on the list"), at(C, "can any longer path")
GG = Grid(BOARD, 14, 40, 40, 44, 19)
gu = [g("fade", 0.2, GG.all())]
for k, (r, c) in enumerate([(0, 0), (0, 1), (1, 1)]):
    gu.append(g("fade", t_say + 0.4 + 0.3 * k, GG.cell(r, c, "hit")))
gu.append(g("pop", t_n, GG.ring(1, 2, CORAL, 3)))
gu.append(g("fade", t_n + 0.2, bold(180, 200, "path: r o t n", 16, LW, code=True)))
for k, w in enumerate(WORDS):
    y = 40 + 36 * k
    gu.append(g("fade", t_no + 0.25 * k, f'<rect x="210" y="{y - 20}" width="138" height="30" rx="9" fill="{P}"/>'
                + bold(222, y, w, 15, LW, "start", code=True) + txt(280, y, "rotn?", 13, MUT, anchor="start")))
    gu.append(cross(334, y - 5, t_no + 0.25 * k + 0.3, 8))
gu.append(caption("Can a longer path still spell a word?", t_can, y=262, fs=14))
figs["GiveUp"] = "\n".join(gu)

# ============================================================ The obvious way: one word at a time
C = card("Search for one word at a time.")
t_try, t_step, t_dead = at(C, "try every cell"), at(C, "step to a touching cell"), at(C, "at a dead end")
t_rose, t_then_o, t_no_s = at(C, "for rose"), at(C, "then o"), at(C, "finds no s")
t_rope, t_again, t_pe, t_found = at(C, "for rope"), at(C, "r and o again"), at(C, "then p and e"), at(C, "found")
OG = Grid(BOARD, 14, 62, 40, 44, 19)
ow = [g("fade", 0.2, OG.all())]
# the word being searched
ow.append(txt(16, 30, "searching for", 13, MUT, anchor="start", cls="fade", d=0.2))
ow.append(life(bold(110, 31, "rose", 18, LW, "start", code=True), 0.2, t_rope - 0.1))
ow.append(life(bold(110, 31, "rope", 18, LW, "start", code=True), t_rope))
# rose: enter r, enter o, misses around o, back, misses at the other starts
ev = EV_ROSE
first_back = next(i for i, e in enumerate(ev) if e == ("back", (0, 0), 0))
anch = {0: at(C, "the walk goes r", word=3), 1: at(C, "then o", word=1), first_back: t_rope - 0.1}
tm = schedule(first_back + 1, anch, t_rope - 0.1)
ow += replay(ev[:first_back + 1], tm, gr=OG, trie=False, miss_len=0.4)
rest = ev[first_back + 1:]
assert all(k == "miss" for k, _, _ in rest) and len(rest) == 11
# "try every cell as the first letter": a ring sweeps the cells in reading order
sweep = [(r, c) for r in range(ROWS) for c in range(COLS)]
st = spread(t_try + 0.1, at(C, "first letter", word=1, end=True), len(sweep))
for (r, c), t in zip(sweep, st):
    ow.append(life(OG.ring(r, c, LW, 3), t, t + 0.3))
ow.append(g("fade", t_no_s + 0.2, txt(260, 120, "rose", 16, MUT, extra=' font-weight="600"', anchor="middle")))
ow.append(cross(300, 115, t_no_s + 0.3, 9))
# rope: r and o again, then p and e
assert [c_ for k, c_, i in EV_ROPE if k == "enter"] == PATHS["rope"]
rope_t = [at(C, "walks r and o", word=1), at(C, "walks r and o", word=3), at(C, "then p and e", word=1), at(C, "then p and e", word=3)]
for (r, c), t in zip(PATHS["rope"], rope_t):
    ow.append(life(OG.cell(r, c, "hit"), t))
ow.append(g("fade", t_found, txt(260, 160, "rope", 16, LW, extra=' font-weight="600"', anchor="middle")))
ow.append(tick(300, 155, t_found, 9))
ow.append(life(frame_box(OG.x0 - 5, OG.y0 - 5, 2 * 44 - 4 + 10, 50, CORAL, 3, 10, dash=True), t_again, t_pe))
ow.append(txt(110, 214, "r and o walked again", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_again + 0.2))
ow.append(status_panel(240, ["", "try every cell as the first letter", "step only onto the next letter", "dead end: step back",
                             "rose: no s next to the o", "rope: the same start again", "rope found"],
                       [0.2, t_try, t_step, t_dead, t_no_s, t_again, t_found]))
figs["OneWord"] = "\n".join(ow)

# ============================================================ The cost of one word at a time
C = card("Every word walks the same starts")
t_take, t_30k, t_each, t_44k, t_tog, t_13 = (at(C, "take a twelve by twelve"), at(C, "thirty thousand words"), at(C, "each word alone"),
                                             at(C, "about forty four thousand"), at(C, "together that is"), at(C, "one point three billion"))
ec = []
for r in range(12):
    for c in range(12):
        ec.append(f'<rect x="{12 + c * 12}" y="{28 + r * 12}" width="10" height="10" rx="2" fill="{LW}"/>')
ec = [g("fade", t_take, "".join(ec)), txt(83, 20, "all a's", 13, MUT, cls="fade", d=t_take)]
# a few six-cell paths of a's, drawn one after another
DEMO = [[(2, 2), (2, 3), (2, 4), (3, 4), (4, 4), (4, 5)], [(6, 1), (7, 1), (7, 2), (7, 3), (6, 3), (5, 3)],
        [(9, 6), (9, 7), (8, 7), (8, 8), (8, 9), (9, 9)], [(3, 8), (4, 8), (5, 8), (5, 9), (5, 10), (4, 10)]]
pt = spread(t_each + 0.2, t_44k + 0.6, len(DEMO))
for k, path in enumerate(DEMO):
    assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(path, path[1:])) and len(set(path)) == 6
    d = " L".join(f"{12 + c * 12 + 5} {28 + r * 12 + 5}" for r, c in path)
    ec.append(life(f'<path d="M{d}" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>', pt[k], pt[k] + 0.9))
ec.append(txt(83, 194, "paths of up to six a's", 13, LIME, cls="fade", d=t_each + 0.2))
lx = 170
ec += [g("up", t_30k, f'<rect x="{lx}" y="22" width="182" height="52" rx="10" fill="{P}"/>'
         + bold(lx + 12, 46, "30,000 words", 16, LW, "start", code=True) + txt(lx + 12, 65, "six a's, then another letter", 12, MUT, anchor="start")),
       g("up", t_44k, f'<rect x="{lx}" y="84" width="182" height="52" rx="10" fill="{P}"/>'
         + bold(lx + 12, 108, f"{PER_WORD:,} steps", 16, LW, "start", code=True) + txt(lx + 12, 127, "per word, nothing found", 12, MUT, anchor="start")),
       g("up", t_13, f'<rect x="{lx}" y="146" width="182" height="52" rx="10" fill="{P}"/>'
         + bold(lx + 12, 170, f"{EACH_TOTAL:,}", 16, CORAL, "start", code=True) + txt(lx + 12, 189, "steps in all", 12, MUT, anchor="start"))]
ec.append(caption("The same six a's, walked 30,000 times.", t_13 + 0.8, y=262, color=CORAL, fs=14))
figs["EachCost"] = "\n".join(ec)

# ============================================================ The key idea
C = card("Walk the grid and a trie together.")
t_put, t_share, t_step, t_nochild, t_pat, t_bt = (at(C, "put every word into one trie"), at(C, "share a path"), at(C, "each step on the grid"),
                                                  at(C, "if the trie has no child"), at(C, "this is the trie pattern"), at(C, "plus backtracking"))
KG = Grid(BOARD, 12, 30, 30, 34, 15)
ki = [g("fade", 0.2, KG.all()), txt(12, 20, "grid", 13, MUT, anchor="start", cls="fade", d=0.2)]
# insert the words: each new node pops in as its word is added
ins_t = spread(t_put + 0.3, t_share + 0.4, len(WORDS))
made = set()
ki.append(g("fade", t_put, tnode("") + root_label()))
edges, nodes = [], []
for w, t in zip(WORDS, ins_t):
    new = [w[:i] for i in range(1, len(w) + 1) if w[:i] not in made]
    made |= set(new)
    for j, p in enumerate(new):
        edges.append(g("fade", t + 0.12 * j, tedge(p)))
        nodes.append(g("pop", t + 0.12 * j, tnode(p, "end" if p in ENDS else "on")))
    nodes.append(g("fade", t + 0.12 * len(new), wlabel(w)))
ki += edges + nodes
for w, t in zip(WORDS, ins_t):
    ki.append(life(bold(12 + 34 * 2, 150 + 0, w, 15, LW, "middle", code=True), t - 0.1, t + 0.55))
ki.append(life(f'<path d="M240 77 L240 91" stroke="{LIME}" stroke-width="5" stroke-linecap="round"/>' + tring("r", LIME) + tring("ro", LIME), t_share, t_step - 0.1))
# one grid step, one trie step
pairs = [((0, 0), "r"), ((0, 1), "ro"), ((1, 1), "rot")]
pt = spread(t_step + 0.2, t_nochild - 0.3, 3)
for ((r, c), p), t in zip(pairs, pt):
    ki.append(life(KG.cell(r, c, "hit") + tring(p, LIME), t, t_pat))
ki.append(life(KG.ring(1, 2, CORAL, 3) + ghost("rot", "n", dx=24, dy=50), t_nochild + 0.4, t_pat))
ki.append(life(txt(KG.x0, 160, "no child n: step back", 13, CORAL, anchor="start", extra=' font-weight="600"'), t_nochild + 0.6, t_pat))
ki.append(g("up", t_pat, f'<rect x="8" y="228" width="344" height="58" rx="12" fill="{P}"/>'
            + bold(180, 252, "Trie: Coding Patterns, Part 17", 15, LIME)))
ki.append(g("fade", t_bt, bold(180, 274, "plus Backtracking, Part 18", 14, LW)))
figs["KeyIdea"] = "\n".join(ki)

# ============================================================ Why it works
C = card("A missing child rules out")
t_every, t_node, t_nochild, t_skips, t_tries = (at(C, "every word that starts"), at(C, "sits below that node"), at(C, "the node has no child n"),
                                                at(C, "stepping back skips nothing"), at(C, "and the walk tries"))
wy = [g("fade", 0.2, WG.all()), g("fade", 0.2, trie_full() + root_label())]
for k, ((r, c), p) in enumerate(pairs):
    wy.append(g("fade", t_every + 0.3 * k, WG.cell(r, c, "hit") + tring(p, LIME)))
wy.append(g("pop", t_nochild, WG.ring(1, 2, CORAL, 3)))
wy.append(g("fade", t_nochild + 0.3, ghost("rot", "n", dx=24, dy=50)))
wy.append(cross(322, 206, t_nochild + 0.6, 8))
wy.append(txt(WG.x0, 186, "below r o t:", 13, MUT, anchor="start", cls="fade", d=t_node))
wy.append(txt(WG.x0, 206, "only rot", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_node + 0.2))
wy.append(caption("No child: no word continues this way.", t_skips, y=250, fs=14))
wy.append(caption("Every path that is still a start is tried.", t_tries, y=276, fs=14, color=MUT))
figs["WhyItWorks"] = "\n".join(wy)

# ============================================================ The walk from r
C = card("From the r, one walk finds")
t_start, t_on, t_o, t_p, t_e = (at(C, "start at the r"), at(C, "so step on"), at(C, "then the o"), at(C, "the p is a child"),
                                at(C, "and so is the e"))
t_rope, t_back_o, t_down_t, t_rot, t_nothing, t_back_r = (at(C, "rope ends here"), at(C, "step back to the o"), at(C, "down to the t"),
                                                          at(C, "rot ends here"), at(C, "nothing else fits"), at(C, "step back to the r"))
ev = EV_R
idx = {e: i for i, e in enumerate(ev)}
anch = {idx[("enter", (0, 0), "r")]: t_on, idx[("enter", (0, 1), "ro")]: t_o + 0.1, idx[("enter", (0, 2), "rop")]: t_p,
        idx[("enter", (0, 3), "rope")]: at(C, "and so is the e", word=4), idx[("found", (0, 3), "rope")]: t_rope,
        idx[("back", (0, 3), "rope")]: t_back_o, idx[("back", (0, 2), "rop")]: at(C, "step back to the o", word=4),
        idx[("enter", (1, 1), "rot")]: at(C, "down to the t", word=3), idx[("found", (1, 1), "rot")]: t_rot,
        idx[("miss", (1, 0), "rotk")]: at(C, "nothing else fits", word=2), idx[("back", (0, 1), "ro")]: t_back_r,
        idx[("back", (0, 0), "r")]: at(C, "step back to the r", word=4) + 0.3}
tm = schedule(len(ev), anch, 0)
wr = [g("fade", 0.2, WG.all()), g("fade", 0.2, trie_full() + root_label())]
wr.append(txt(WG.x0, 42, "grid", 13, MUT, anchor="start", cls="fade", d=0.2))
found_t = {}


def _found(w, t):
    found_t[w] = t
    return ""


wr += replay(ev, tm, found_cb=_found)
wr += found_row(178, ["rope", "rot"], [found_t["rope"], found_t["rot"]])
for w in ("rope", "rot"):
    wr.append(life(tnode(w, "end") + tring(w, LIME, 19, 4), found_t[w], found_t[w] + 0.9, cls="pop"))
wr.append(status_panel(240, ["", "the trie has an r: step on", "o, then p, then e", "rope ends here: add it", "back to the o, down to the t",
                             "rot ends here: add it", "nothing else fits: step back"],
                       [0.2, t_on, t_o + 0.3, t_rope, t_back_o, t_rot, t_nothing]))
figs["WalkR"] = "\n".join(wr)

# ============================================================ The walk: the other starts
C = card("Most other starts stop")
t_list, t_once, t_first, t_steps, t_then_t = (at(C, "the o, p, e"), at(C, "stops at once"), at(C, "the first n does"),
                                              at(C, "it steps to the e"), at(C, "then the t"))
t_net, t_clear, t_second, t_again, t_nothing, t_rest = (at(C, "net ends here"), at(C, "clear it from its node"), at(C, "the second n walks"),
                                                        at(C, "to net again"), at(C, "adds nothing"), at(C, "the rest stop at once"))
ev = EV_REST
idx = {}
for i, e in enumerate(ev):
    idx.setdefault(e, i)
starts5 = [idx[("miss", c_, s)] for c_, s in [((0, 1), "o"), ((0, 2), "p"), ((0, 3), "e"), ((1, 0), "k"), ((1, 1), "t")]]
letter_t = [at(C, "the o, p, e", word=1), at(C, "the o, p, e", word=2), at(C, "the o, p, e", word=3), at(C, "k and t", word=0),
            at(C, "k and t", word=2)]
i_n2 = idx[("enter", (2, 1), "n")]
anch = dict(zip(starts5, letter_t))
anch.update({idx[("enter", (1, 2), "n")]: at(C, "the first n does", word=3), idx[("enter", (2, 2), "ne")]: at(C, "it steps to the e", word=4),
             idx[("enter", (2, 3), "net")]: at(C, "then the t", word=2), idx[("found", (2, 3), "net")]: t_net,
             idx[("back", (1, 2), "n")]: t_second - 0.5, idx[("miss", (1, 3), "s")]: t_second - 0.3,
             i_n2: at(C, "the second n walks", word=2), i_n2 + 4: at(C, "to net again", word=2),
             idx[("back", (2, 1), "n")]: t_nothing + 0.6, idx[("miss", (2, 2), "e")]: t_rest + 0.3})
tm = schedule(len(ev), anch, t_rest + 0.9)
wk = [g("fade", 0.2, WG.all()), g("fade", 0.2, trie_full() + root_label())]
wk.append(txt(WG.x0, 42, "grid", 13, MUT, anchor="start", cls="fade", d=0.2))
found_t = {}
wk += replay(ev, tm, found_cb=_found)
# a start that stops at once keeps a small coral mark
for (kind, c_, s), t in zip(ev, tm):
    if kind == "miss" and len(s) == 1:
        x, y = WG.xy(*c_)
        wk.append(g("fade", t + 0.3, f'<circle cx="{x + 29:g}" cy="{y + 6:g}" r="4" fill="{CORAL}"/>'))
wk += found_row(178, ["rope", "rot", "net"], [0.2, 0.2, found_t["net"]])
# clear net from its node
wk.append(g("fade", t_clear, tnode("net", "on")))
wk.append(g("out", t_clear, wlabel("net")))
wk.append(g("fade", t_clear + 0.2, wlabel("net", MID) + txt(330, 192, "cleared", 12, LIME, extra=' font-weight="600"')))
wk.append(life(tnode("net", "end") + tring("net", LIME, 19, 4), found_t["net"], t_clear, cls="pop"))
wk.append(status_panel(240, ["", "o, p, e, k, t: no child, stop", "the first n: n, e, t", "net ends here: add it", "clear net from its node",
                             "the second n: net again, nothing to add", "the rest stop at once"],
                       [0.2, t_list, t_first, t_net, t_clear, t_second, t_rest]))
figs["WalkRest"] = "\n".join(wk)

# ============================================================ Watch out: clear the word
C = card("Clear a word once it is found.")
t_either, t_stays, t_twice, t_clear = (at(C, "net can be spelled"), at(C, "if the word stays"), at(C, "lists it twice"),
                                       at(C, "so clear the word"))
XG = Grid(BOARD, 12, 30, 34, 38, 17)
wo = [g("fade", 0.2, XG.all())]
wo.append(life("".join(XG.cell(r, c, "hit") for r, c in PATHS["net"]) + XG.line(PATHS["net"], G, 3), t_either + 0.3, t_either + 1.4))
wo.append(life("".join(XG.cell(r, c, "hit") for r, c in PATHS["net2"]) + XG.line(PATHS["net2"], G, 3), t_either + 1.4, t_clear - 0.1))
wo.append(g("fade", 0.2, f'<rect x="176" y="22" width="176" height="128" rx="12" fill="{P}"/>' + txt(188, 44, "the net node", 13, MUT, anchor="start")))
wo.append(g("fade", 0.2, f'<circle cx="204" cy="84" r="16" fill="{LIME}"/>' + bold(204, 90, "t", 16, G, code=True)))
wo.append(life(bold(232, 90, 'word = "net"', 14, LIME, "start", code=True), 0.2, t_clear))
wo.append(g("fade", t_clear + 0.1, f'<circle cx="204" cy="84" r="16" fill="{LW}"/>' + bold(204, 90, "t", 16, G, code=True)))
wo.append(g("fade", t_clear + 0.1, bold(232, 90, "word = None", 14, LW, "start", code=True)))
wo.append(txt(188, 132, "set when found", 13, MUT, anchor="start", cls="fade", d=t_clear + 0.3))
# the two answers
wo.append(g("up", t_stays, f'<rect x="8" y="160" width="344" height="40" rx="10" fill="{P}"/>' + txt(20, 185, "kept", 13, CORAL, anchor="start", extra=' font-weight="600"')))
for k, (w, t) in enumerate(zip(["rope", "rot", "net", "net"], [t_stays + 0.2, t_stays + 0.3, t_stays + 0.4, t_twice])):
    bad = k == 3
    wo.append(pill(70 + k * 66, 167, 58, 26, w, CORAL if bad else LIME, INK if bad else G, 14, "pop", t))
wo.append(g("up", t_clear + 0.4, f'<rect x="8" y="210" width="344" height="40" rx="10" fill="{P}"/>' + txt(20, 235, "cleared", 13, LIME, anchor="start", extra=' font-weight="600"')))
for k, w in enumerate(ANSWER):
    wo.append(pill(84 + k * 66, 217, 58, 26, w, LIME, G, 14, "pop", t_clear + 0.6 + 0.15 * k))
wo.append(caption("Each word once.", t_clear + 1.2, y=278))
figs["WatchOut"] = "\n".join(wo)

# ============================================================ A better rung: trim
C = card("Trim branches that have nothing left.")
t_after, t_remove, t_second, t_grid, t_drops = (at(C, "after net is found"), at(C, "remove each node"), at(C, "then the second n"),
                                                at(C, "on a grid of all a's"), at(C, "drops from almost"))
TG = Grid(BOARD, 12, 30, 30, 34, 15)


def gone_node(p):
    """A trimmed node: a dashed outline and a dim letter, with a dashed edge."""
    (x1, y1), (x, y) = POS[p[:-1]], POS[p]
    return (f'<path d="M{x1:g} {y1:g} L{x:g} {y:g}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 4" fill="none"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{G}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{MID}">{esc(p[-1])}</text>')


trims = [s for k, c, s in EV3 if k == "trim"]
r_trims, n_trims = trims[:3], trims[3:]
keep = [p for p in ALL if p not in trims]
tt = spread(t_remove + 0.4, t_second - 0.4, len(n_trims))
when = dict(zip(n_trims, tt))
tr = [g("fade", 0.2, TG.all()), txt(TG.x0, 20, "grid", 13, MUT, anchor="start", cls="fade", d=0.2)]
# already trimmed when rope and rot were found
tr.append(g("fade", 0.2, "".join(gone_node(p) for p in r_trims)))
# the edges that stay, then the n branch, then the nodes that stay
tr.append(g("fade", 0.2, "".join(tedge(p) for p in keep if p)))
for p in n_trims:
    tr.append(g("out", when[p], g("fade", 0.2, tedge(p) + tnode(p, "end" if p in ENDS else "on") + (wlabel(p) if p in ENDS else ""))))
    tr.append(g("fade", when[p], gone_node(p)))
tr.append(g("fade", 0.2, "".join(tnode(p, "end" if p in ENDS else "on") for p in keep) + wlabel("rose") + root_label()))
tr.append(txt(270, 232, "rope, rot: trimmed already", 12, MUT, cls="fade", d=0.4))
# net found, then the walk steps back and trims t, e, n
for p in ("n", "ne", "net"):
    tr.append(life(tring(p, LIME), t_after, when[p] - 0.1))
tr.append(life("".join(TG.cell(r, c, "hit") for r, c in PATHS["net"]), t_after, t_remove + 0.3))
# the second n: the root has no child n now
tr.append(g("pop", t_second + 0.3, TG.ring(2, 1, CORAL, 3)))
tr.append(g("fade", t_second + 0.5, ghost("", "n", dx=45, dy=40)))
tr.append(txt(TG.x0, 158, "second n: one check", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_second + 0.5))
tr.append(g("up", t_grid, f'<rect x="8" y="242" width="344" height="46" rx="12" fill="{P}"/>'
            + txt(20, 260, "all a's, one word of ten a's", 13, MUT, anchor="start")))
tr.append(g("fade", t_drops, txt(20, 280, "no trim", 13, MUT, anchor="start") + bold(76, 280, f"{NO_TRIM:,} steps", 14, CORAL, "start", code=True)))
tr.append(g("fade", t_drops + 1.4, txt(236, 280, "trim", 13, MUT, anchor="start") + bold(340, 280, "10 steps", 14, LIME, "end", code=True)))
figs["Trim"] = "\n".join(tr)

# ============================================================ The code
SRC = open(os.path.join(HERE, "solution.py")).read().splitlines()
KEYWORDS = {"def", "class", "if", "not", "return", "while", "and", "or", "else", "for", "in", "is", "None", "True", "False", "del"}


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


def code_window(lines, y0=10, fs=13, lh=21, d0=0.2, hls=()):
    """lines: (indent, parts). hls: (line index, t_in, t_out or None) highlights."""
    n = len(lines)
    h = 44 + (n - 1) * lh + 14
    assert y0 + h <= 292, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    ys = [y0 + 44 + i * lh for i in range(n)]
    for li, t_in, t_out in hls:
        out.append(life(f'<rect x="14" y="{ys[li] - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>', t_in, t_out))
    for i, (ind, parts) in enumerate(lines):
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{ys[i]}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out), ys, h


# the lines of find_words (rung 3), from solution.py
I_FW = SRC.index("def find_words(board, words):")
I_DFS = next(i for i in range(I_FW, len(SRC)) if SRC[i].strip() == "def dfs(r, c, parent):")
I_END = next(i for i in range(I_FW + 1, len(SRC)) if SRC[i].strip() == "return found")
SHOWN = []


def block(i, count, base=1):
    out = []
    for l in SRC[i:i + count]:
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0 and l.strip(), l
        SHOWN.append(l)
        out.append((n // 4 - base, colour(l.strip())))
    return out


CHECK = block(I_DFS, 8)
assert [l for _, l in CHECK][0] and SRC[I_DFS + 7].strip() == "node.word = None"
C = card("Each call checks the trie")
t_off, t_ret, t_word, t_add = at(C, "off the grid"), at(C, "so the call returns"), at(C, "when the node holds a word"), at(C, "and clear it")
cw, ys, h = code_window(CHECK, y0=14, lh=24, hls=[(1, t_off, t_word - 0.1), (2, t_off + 0.4, t_word - 0.1), (3, t_ret - 0.2, t_word - 0.1), (4, t_ret, t_word - 0.1),
                                                  (5, t_word, None), (6, t_word + 0.6, None), (7, t_add, None)])
figs["CodeCheck"] = cw + "\n" + caption("None or # has no child.", t_ret + 0.3, y=14 + h + 22, color=MUT, fs=14)

WALK = block(I_DFS + 8, 6)
TAIL = block(I_END - 2, 3)
assert SRC[I_DFS + 8].strip() == 'letters[r, c] = "#"' and SRC[I_DFS + 13].strip() == "del parent.children[ch]"
assert [SRC[i].strip() for i in range(I_END - 2, I_END + 1)] == ["for r, c in letters:", "dfs(r, c, root)", "return found"]
C = card("Mark the cell, walk on")
t_mark, t_try, t_unmark, t_rm, t_starts = (at(C, "mark the cell as used"), at(C, "try all four"), at(C, "then unmark it"),
                                           at(C, "if the node has no children"), at(C, "the search starts this walk"))
cw1, ys1, h1 = code_window(WALK, y0=8, lh=22, hls=[(0, t_mark, t_try), (1, t_try, t_unmark), (2, t_try, t_unmark), (3, t_unmark, t_rm),
                                                   (4, t_rm, None), (5, t_rm + 0.5, None)])
cw2, ys2, h2 = code_window(TAIL, y0=8 + h1 + 10, lh=22, d0=0.9, hls=[(0, t_starts, None), (1, t_starts + 0.4, None)])
figs["CodeWalk"] = cw1 + "\n" + cw2

# ============================================================ The cost
C = card("The shared start is walked once.")
t_old, t_one, t_build = at(C, "thirty thousand words searched"), at(C, "one trie walk"), at(C, "building the trie")
co = [bold(180, 24, "12 × 12 grid of a's, 30,000 words", 14, LW, cls="fade", d=0.1)]
co += [txt(16, 58, "one word at a time", 13, MUT, anchor="start", cls="fade", d=t_old),
       f'<rect class="grow" style="--d:{t_old + 0.1:.2f}s" x="16" y="66" width="328" height="24" rx="5" fill="{CORAL}"/>',
       bold(344, 112, f"{EACH_TOTAL:,} steps", 15, CORAL, "end", cls="fade", d=t_old + 0.8, code=True),
       txt(16, 148, "one trie walk", 13, MUT, anchor="start", cls="fade", d=t_one),
       f'<rect class="grow" style="--d:{t_one + 0.1:.2f}s" x="16" y="156" width="3" height="24" rx="1.5" fill="{LIME}"/>',
       bold(28, 174, f"{PER_WORD:,} steps", 15, LIME, "start", cls="fade", d=t_one + 0.6, code=True),
       txt(16, 210, f"30,000 times fewer: the six a's are walked once", 13, LW, anchor="start", cls="fade", d=t_one + 1.4),
       txt(16, 236, f"building the trie: at most {BUILD:,} letters", 13, MUT, anchor="start", cls="fade", d=t_build),
       caption("The tiny bar is drawn 3 px wide.", t_build + 1.2, y=278, color=MUT, fs=13)]
assert EACH_TOTAL // PER_WORD == 30_000
figs["Cost"] = "\n".join(co)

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
I_RUNG3 = SRC.index("def find_words(board, words):")
for l in SHOWN:
    assert l in SRC[I_RUNG3:], l
print(len(figs), "figures;", "narration timings" if WORDS_T else "estimated timings")
