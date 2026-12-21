"""Generate the lc-group-anagrams short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-group-anagrams/figures.py src/components/shorts/figures/lc-group-anagrams
Walk timings come from the narration's word timings (public/shorts/lc-group-anagrams/audio/manifest.json).
Set STRICT=1 in the environment to fail when a timing cue cannot be read from the manifest.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_compare, trace_counts, trace_map  # noqa: E402

OUT = sys.argv[1]
STRICT = os.environ.get("STRICT") == "1"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

WORDS = ["tops", "cat", "pots", "act", "dog", "stop"]
GROUPS = [["tops", "pots", "stop"], ["cat", "act"], ["dog"]]
TAG = lambda w: "".join(sorted(w))

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-group-anagrams", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def _card(title):
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) == len(c["words"]):
                return c, toks
    return None, None

def _sents(toks):
    out, cur = [], []
    for i, t in enumerate(toks):
        cur.append(i)
        if re.search(r"[.?!][\"')]*$", t):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out

def _miss(key, default):
    if STRICT or default is None:
        raise KeyError(key)
    return default

def S(title, k, default=None):
    """Start time of sentence k (0 is the title)."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][0]][0]
    return _miss((title, k), default)

def E(title, k, default=None):
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][-1]][1]
    return _miss((title, k), default)

def Wd(title, k, word, n=1, default=None):
    """Start time of the n-th occurrence of word inside sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            hits = [i for i in ss[k] if norm(toks[i]) == norm(word)]
            if len(hits) >= n:
                return c["words"][hits[n - 1]][0]
    return _miss((title, k, word, n), default)

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None, anchor="middle"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def arrow_path(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]

# ---------- shared pieces ----------
TW, TG, TH = 32, 4, 34          # letter tile width, gap, height

def tx(x0, i, w=TW, gap=TG):
    return x0 + i * (w + gap)

def tiles(x0, y, word, state="on", w=TW, gap=TG, h=TH, fs=18, cls="", d=None, ds=None):
    """One tile per letter. ds gives each tile its own delay."""
    out = []
    for i, ch in enumerate(word):
        out.append(cell(tx(x0, i, w, gap), y, w, h, ch, state, fs, cls, ds[i] if ds else d))
    return "\n".join(out)

def run_w(n, w=TW, gap=TG):
    return n * w + (n - 1) * gap

COLX = [12, 128, 244]           # the three group boxes
BW, CHW, CHH, CHP = 104, 88, 28, 34

def chip_pos(word, y0):
    gi = next(i for i, g in enumerate(GROUPS) if word in g)
    ri = GROUPS[gi].index(word)
    return COLX[gi] + 8, y0 + 12 + ri * CHP

def list_chips(y0, w=90, h=30, gap=20, fs=16, d=0.2, cls="up"):
    """The six input words as a 3 by 2 grid."""
    x0 = (360 - (3 * w + 2 * gap)) / 2
    out = []
    pos = {}
    for i, wd in enumerate(WORDS):
        x, y = x0 + (i % 3) * (w + gap), y0 + (i // 3) * (h + 6)
        pos[wd] = (x, y)
        out.append(cell(x, y, w, h, wd, "on", fs))
    return f'<g class="{cls}" style="--d:{d:.2f}s">' + "\n".join(out) + "</g>", pos

figs = {}
assert trace_compare(WORDS)[1] == GROUPS and trace_map(WORDS)[1] == GROUPS
assert TAG("tops") == TAG("pots") == TAG("stop") == "opst" and TAG("cat") == TAG("act") == "act" and TAG("dog") == "dgo"

# ---------- Cover: the list and its three groups ----------
lst, _ = list_chips(10, d=0.1)
cv = [lst, arrow_path("M180 90 V114 M171 105 L180 114 L189 105", 0.6, LIME, 3)]
for gi, g in enumerate(GROUPS):
    cv.append(f'<g class="up" style="--d:{0.9 + gi * 0.2:.2f}s"><rect x="{COLX[gi]}" y="124" width="{BW}" height="120" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
    for wd in g:
        x, y = chip_pos(wd, 124)
        cv.append(cell(x, y, CHW, CHH, wd, "on", 16))
    cv.append("</g>")
cv.append(caption("Same letters, same group.", 1.8, y=278))
figs["Cover"] = "\n".join(cv)

# ---------- Card 1: what an anagram is ----------
T1 = "Anagrams are words made of the same letters."
t_def, t_tp, t_ca, t_dog = S(T1, 1, 2.0), S(T1, 2, 8.0), S(T1, 3, 13.5), S(T1, 4, 17.0)
B1X, B2X = 14, 212
Y_TOP, Y_BOT = 14, 76
def pair_block(x0, a, b, t, t_up, color=LIME):
    """Word a above word b, with a line from each letter to its twin."""
    out = [f'<g class="up" style="--d:{t_up:.2f}s">{tiles(x0, Y_TOP, a, "on")}{tiles(x0, Y_BOT, b, "on")}</g>']
    for i, ch in enumerate(a):
        j = b.index(ch)
        x1, x2 = tx(x0, i) + TW / 2, tx(x0, j) + TW / 2
        out.append(arrow_path(f"M{x1:g} {Y_TOP + TH + 2} L{x2:g} {Y_BOT - 2}", t + 0.5 + 0.35 * i, color, 2.5))
    return out
an = pair_block(B1X, "tops", "pots", t_tp, t_def + 0.6) + pair_block(B2X, "cat", "act", t_ca, t_ca - 0.2)
an.append(txt(B1X + run_w(4) / 2, 130, "anagrams ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_tp + 2.2))
an.append(txt(B2X + run_w(3) / 2, 130, "anagrams ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_ca + 1.8))
DX = 128
an.append(f'<g class="up" style="--d:{t_dog - 0.1:.2f}s">{tiles(DX + 3, 186, "dog", "off")}</g>')
for (x1, y1, x2, y2, mx, my) in [(160, 182, 100, 142, 130, 160), (200, 182, 256, 142, 228, 160)]:
    an.append(arrow_path(f"M{x1} {y1} L{x2} {y2}", t_dog + 0.4, CORAL, 2.5))
    an.append(f'<text class="pop" style="--d:{t_dog + 0.9:.2f}s" x="{mx}" y="{my + 6}" text-anchor="middle" font-size="18" font-weight="600" fill="{CORAL}">✗</text>')
an.append(caption("Dog shares no letters with them.", t_dog + 1.4, y=262, color=CORAL))
figs["Anagrams"] = "\n".join(an)

# ---------- Card 2: the task, solved by hand ----------
T2 = "Put the anagrams in groups."
lst2, pos2 = list_chips(10, d=0.1)
t_box = S(T2, 2, 4.0)
word_t = {"tops": Wd(T2, 3, "tops", default=8.0), "pots": Wd(T2, 3, "pots", default=9.0), "stop": Wd(T2, 3, "stop", default=10.0),
          "cat": Wd(T2, 4, "cat", default=12.0), "act": Wd(T2, 4, "act", default=12.8), "dog": Wd(T2, 5, "dog", default=15.0)}
BY = 108
tk = [lst2]
for gi, g in enumerate(GROUPS):
    tk.append(f'<g class="fade" style="--d:{t_box:.2f}s"><rect x="{COLX[gi]}" y="{BY}" width="{BW}" height="120" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/></g>')
for wd in WORDS:
    t = word_t[wd]
    px, py = pos2[wd]
    tk.append(cell(px, py, 90, 30, wd, "off", 16, "fade", t))          # the word in the list is used up
    x, y = chip_pos(wd, BY)
    tk.append(cell(x, y, CHW, CHH, wd, "on", 16, "pop", t))
tk.append(caption("Any order is fine, in the groups and inside them.", S(T2, 6, 18.0) + 0.3, y=262, color=MUT))
figs["TheTask"] = "\n".join(tk)

# ---------- The rules ----------
T3 = "Ten thousand words, twenty-six letters."
rules = [("up to 10,000 words", "every pair is about 50 million checks", S(T3, 1, 2.5)),
         ("up to 100 letters each", "one word is quick to read in full", S(T3, 2, 9.5)),
         ("only a to z", "just 26 different letters", S(T3, 3, 12.0)),
         ("empty and repeated words", "empty ones group together, copies stay", S(T3, 4, 14.5))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 64
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 45}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Every word goes in exactly one group.", S(T3, 5, 20.0) + 1.2, y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first 1: what stays the same ----------
T4 = "What stays the same when letters are shuffled?"
SB_X0 = (360 - run_w(4, 40, 6)) / 2
STP = 46
t_pots = S(T4, 1, 2.0)
t_shuf = S(T4, 2, 5.5)
t_same = S(T4, 4, 12.0)
t_ask = S(T4, 5, 16.0)
sb = [f'<g class="up" style="--d:{t_pots - 0.6:.2f}s">{tiles(SB_X0, 20, "tops", "on", w=40, gap=6, h=40, fs=22)}</g>',
      f'<g class="up" style="--d:{t_pots:.2f}s">{tiles(SB_X0, 116, "pots", "hit", w=40, gap=6, h=40, fs=22)}</g>']
for i, ch in enumerate("tops"):
    j = "pots".index(ch)
    sb.append(arrow_path(f"M{SB_X0 + i * STP + 20:g} 64 L{SB_X0 + j * STP + 20:g} 112", t_shuf + 0.3 * i, LIME, 2.5))
sb.append(txt(52, 94, "shuffled", 13, MUT, cls="fade", d=t_shuf + 1.4))
sb.append(f'<g class="up" style="--d:{t_same - 0.1:.2f}s"><rect x="40" y="170" width="280" height="88" rx="14" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="180" y="191" text-anchor="middle" font-size="13" fill="{MUT}">the same letters, the same number of times</text></g>')
for i, (ch, dy) in enumerate(zip("tops", [0, 8, -4, 6])):
    sb.append(cell(SB_X0 + i * STP, 208 + dy, 40, 34, ch, "on", 20, "pop", t_same + 0.2 + 0.2 * i))
sb.append(caption("What ignores the order?", t_ask, y=284))
figs["SameBag"] = "\n".join(sb)

# ---------- Think first 2: a tag for each word ----------
T5 = "Could every word carry a tag for its group?"
t_img = S(T5, 1, 2.0)
t_a, t_b = S(T5, 2, 6.5), S(T5, 3, 10.5)
t_cmp = S(T5, 4, 14.0)
t_q = S(T5, 5, 19.0)
rows5 = [("tops", 14), ("pots", 46), ("stop", 78), ("cat", 124), ("act", 156), ("dog", 202)]
tg = []
for k, (wd, y) in enumerate(rows5):
    tg.append(cell(36, y, 76, 28, wd, "on", 16, "up", t_img + 0.15 * k))
for wd, y in rows5[:3]:
    tg.append(cell(128, y, 40, 28, "?", "hit", 18, "pop", t_a + 0.1 * (y // 32)))
for wd, y in rows5[3:5]:
    tg.append(cell(128, y, 40, 28, "?", "hit", 18, "pop", t_b + 0.1 * (y // 78)))
tg.append(cell(128, 202, 40, 28, "?", "hit", 18, "pop", t_b + 1.5))
tg.append(arrow_path("M184 28 H192 V92 H184", t_a + 0.4, LIME, 2.5))
tg.append(txt(204, 64, "the same tag", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_a + 0.8))
tg.append(arrow_path("M184 138 H192 V170 H184", t_b + 0.4, LIME, 2.5))
tg.append(txt(204, 158, "another tag", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_b + 0.8))
tg.append(txt(204, 221, "its own tag", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_b + 1.7))
tg.append(txt(180, 258, "no word compared with another", 13, MUT, cls="fade", d=t_cmp))
tg.append(caption("What could the tag be made from?", t_q, y=286))
figs["Tags"] = "\n".join(tg)

# ---------- The obvious way 1: compare two words by their letters in order ----------
T6 = "To compare two words, put their letters in order."
t_rule = S(T6, 1, 2.0)
t_res = t_rule + 3.6
t_same6 = S(T6, 2, 7.5)
t_tp6 = S(T6, 3, 11.0)
t_cat6 = S(T6, 4, 15.0)
LX, RX = 10, 198
rows6 = [("tops", 20), ("pots", 68)]
ct = []
for k, (wd, y) in enumerate(rows6):
    ct.append(f'<g class="up" style="--d:{t_rule + 0.4 * k:.2f}s">{tiles(LX, y, wd, "on", w=30, h=34)}</g>')
    ct.append(arrow_path(f"M152 {y + 17} H188 M180 {y + 10} L188 {y + 17} L180 {y + 24}", t_rule + 1.4 + 0.4 * k, LIME, 2.5))
    ct.append(f'<g class="pop" style="--d:{t_res + 0.4 * k:.2f}s">{tiles(RX, y, TAG(wd), "hit", w=30, h=34)}</g>')
ct.append(txt(170, 22, "in order", 12, MUT, cls="fade", d=t_rule + 1.4))
ct.append(arrow_path("M338 37 h8 V85 h-8", t_same6, LIME, 2.5))
ct.append(txt(250, 122, "the same result ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_tp6))
ct.append(f'<g class="up" style="--d:{t_cat6:.2f}s">{tiles(LX, 150, "cat", "on", w=30, h=34)}</g>')
ct.append(arrow_path("M152 167 H188 M180 160 L188 167 L180 174", t_cat6 + 0.5, LIME, 2.5))
ct.append(f'<g class="pop" style="--d:{t_cat6 + 1.4:.2f}s">{tiles(RX, 150, TAG("cat"), "off", w=30, h=34)}</g>')
ct.append(f'<text class="pop" style="--d:{t_cat6 + 2.0:.2f}s" x="330" y="174" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">✗</text>')
ct.append(txt(180, 214, "act is not opst", 15, CORAL, extra=' font-weight="600"', cls="fade code", d=t_cat6 + 2.0))
ct.append(caption("Equal results mean anagrams.", t_cat6 + 3.0, y=268))
figs["CompareTwo"] = "\n".join(ct)

# ---------- The obvious way 2: each word against every group ----------
T7 = "Compare each word with every group so far."
ev_c, grp_c = trace_compare(WORDS)
assert [len(e[1]) for e in ev_c] == [0, 1, 1, 2, 2, 1] and sum(len(e[1]) for e in ev_c) == 7
WX = [14 + i * 56 for i in range(6)]
WYC = 12
GY0 = 130
t_w = [S(T7, 4 + k, 8.0 + 3.0 * k) for k in range(6)]
cmp_times = {  # (word index, comparison index) -> time
    (1, 0): t_w[1],
    (2, 0): t_w[2],
    (3, 0): t_w[3], (3, 1): Wd(T7, 7, "matches", default=t_w[3] + 1.8),
    (4, 0): t_w[4], (4, 1): Wd(T7, 8, "twice", default=t_w[4] + 1.0),
    (5, 0): t_w[5],
}
place_t = {0: Wd(T7, 4, "starts", default=t_w[0] + 1.5), 1: Wd(T7, 5, "starts", default=t_w[1] + 2.0),
           2: E(T7, 6, t_w[2] + 1.6) - 0.3, 3: E(T7, 7, t_w[3] + 3.0) - 0.4,
           4: Wd(T7, 8, "starts", default=t_w[4] + 2.0), 5: E(T7, 9, t_w[5] + 1.6) - 0.3}
cw = [f'<g class="up" style="--d:.2s">' + "\n".join(cell(WX[i], WYC, 52, 30, wd, "on", 15) for i, wd in enumerate(WORDS)) + "</g>"]
for k in range(6):  # ring on the word being placed, then the word is used up
    ring = (f'<rect class="fade" style="--d:{t_w[k] - 0.1:.2f}s" x="{WX[k] - 4}" y="{WYC - 4}" width="60" height="38" rx="9" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 5:
        ring = f'<g class="out" style="--d:{t_w[k + 1] - 0.15:.2f}s">{ring}</g>'
    cw.append(ring)
for k in range(5):
    cw.append(cell(WX[k], WYC, 52, 30, WORDS[k], "off", 15, "fade", place_t[k] + 0.35))
cw.append(f'<rect x="20" y="56" width="320" height="34" rx="10" fill="{P}"/>')
cw.append(f'<g class="fade" style="--d:{S(T7, 1, 3.0):.2f}s"><rect x="8" y="100" width="344" height="164" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="22" y="120" font-size="13" fill="{MUT}">groups so far</text></g>')
for gi in range(3):
    cw.append(f'<rect class="fade" style="--d:{S(T7, 1, 3.0) + 0.2 * gi:.2f}s" x="{COLX[gi]}" y="{GY0 - 2}" width="{BW}" height="124" rx="10" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
# where each word lands
land = {0: (0, 0), 1: (1, 0), 2: (0, 1), 3: (1, 1), 4: (2, 0), 5: (0, 2)}
for k, wd in enumerate(WORDS):
    gi, ri = land[k]
    assert GROUPS[gi][ri] == wd
    cw.append(cell(COLX[gi] + 8, GY0 + 4 + ri * CHP, CHW, CHH, wd, "on", 16, "pop", place_t[k]))
# status line and counter
st_v = ["each word against the first word of every group", "a match joins that group", "no match starts a new group"]
st_t = [S(T7, 1, 3.0), S(T7, 2, 6.5), S(T7, 3, 8.0)]
st_f = [MUT, LIME, LW]
cnt_v, cnt_t = ["comparisons: 0"], [S(T7, 1, 3.0)]
n = 0
for k, (wd, looked, joined) in enumerate(ev_c):
    if not looked:
        st_v.append(f"{wd}: no groups yet")
        st_t.append(t_w[k])
        st_f.append(LW)
    for j, (first, ok) in enumerate(looked):
        st_v.append(f"{wd} against {first}: " + ("match ✓" if ok else "no match"))
        st_t.append(cmp_times[(k, j)])
        st_f.append(LIME if ok else LW)
        n += 1
        cnt_v.append(f"comparisons: {n}")
        cnt_t.append(cmp_times[(k, j)] + 0.1)
assert n == 7 and len(st_v) == 11
cw.append(swap_text(180, 79, st_v, st_t, fs=14, fills=st_f, code=False))
cw.append(swap_text(340, 120, cnt_v, cnt_t, fs=13, fill=MUT, code=False, anchor="end", fills=[MUT] * 7 + [LIME]))
cw.append(caption("Seven comparisons for six words.", S(T7, 10, 30.0) + 0.3, y=288))
figs["CompareWalk"] = "\n".join(cw)

# ---------- The cost of comparing: the same work, again ----------
T8 = "Every word meets every group."
t_each, t_both, t_again, t_big = S(T8, 2, 5.0), S(T8, 3, 9.0), S(T8, 4, 12.5), S(T8, 5, 16.0)
CR = [("pots", 12), ("act", 54), ("dog", 96), ("stop", 138)]
cc = []
for k, (wd, y) in enumerate(CR):
    t = t_each + 0.5 * k
    cc.append(f'<g class="up" style="--d:{t:.2f}s">{cell(14, y, 62, 30, wd, "on", 16)}'
              f'<text x="88" y="{y + 21}" text-anchor="middle" font-size="14" fill="{MUT}">vs</text>'
              f'{cell(100, y, 62, 30, "tops", "on", 16)}'
              f'</g>')
    cc.append(f'<text class="fade" style="--d:{t_both + 0.3 * k:.2f}s" x="176" y="{y + 20}" font-size="13" fill="{MUT}">both in order</text>')
    cc.append(cell(100, y, 62, 30, "tops", "bad", 16, "fade", t_again + 0.4 * k))
    cc.append(f'<g class="pop" style="--d:{t_again + 0.4 * k + 0.2:.2f}s"><rect x="278" y="{y}" width="68" height="30" rx="8" fill="{CORAL}"/>'
              f'<text x="312" y="{y + 20}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">again</text></g>')
cc += [txt(16, 214, "comparisons for 10,000 words", 13, MUT, anchor="start", cls="fade", d=t_big - 0.2),
       f'<rect class="grow" style="--d:{t_big:.2f}s" x="16" y="220" width="328" height="18" rx="4" fill="{CORAL}"/>',
       txt(344, 258, "about 50,000,000", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_big + 0.8),
       txt(16, 258, "worst case", 13, MUT, anchor="start", cls="fade", d=t_big + 1.0)]
figs["CompareCost"] = "\n".join(cc)

# ---------- The key idea: a tag for each word, and a map from tag to group ----------
T9 = "Give each word a tag, and file it by tag."
t_tag, t_all, t_map, t_drop, t_never, t_two = S(T9, 1, 2.0), S(T9, 2, 6.0), S(T9, 3, 9.0), S(T9, 4, 14.0), S(T9, 5, 20.0), S(T9, 6, 23.0)
ki = []
for k, wd in enumerate(["tops", "pots", "stop"]):
    y = 22 + k * 38
    t = t_tag if k == 0 else t_all + 0.4 * (k - 1)
    ki.append(f'<g class="up" style="--d:{t - 0.3:.2f}s">{cell(40, y, 76, 30, wd, "on", 16)}</g>')
    ki.append(arrow_path(f"M126 {y + 15} H182 M174 {y + 8} L182 {y + 15} L174 {y + 22}", t, LIME, 2.5))
    ki.append(cell(194, y, 76, 30, TAG(wd), "hit", 16, "pop", t + 0.5))
ki.append(txt(154, 16, "letters in order", 12, MUT, cls="fade", d=t_tag))
ki.append(txt(282, 42, "the tag", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_tag + 0.8))
ki.append(f'<g class="fade" style="--d:{t_map:.2f}s"><rect x="8" y="140" width="344" height="94" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="22" y="159" font-size="13" font-weight="600" fill="{LIME}">hash map</text>'
          f'<text x="340" y="159" text-anchor="end" font-size="13" fill="{MUT}">tag → group</text></g>')
drop_t = spread(t_drop, t_drop + 3.0, 5)
rows_k = [("opst", ["tops", "pots", "stop"], 168), ("act", ["cat", "act"], 200)]
di = 0
for tag, ws, y in rows_k:
    ki.append(cell(20, y, 62, 28, tag, "hit", 15, "pop", drop_t[di]))
    ki.append(f'<text class="fade" style="--d:{drop_t[di]:.2f}s" x="92" y="{y + 20}" font-size="16" fill="{MUT}">→</text>')
    for j, wd in enumerate(ws):
        ki.append(cell(110 + j * 70, y, 64, 28, wd, "on", 15, "pop", drop_t[di + j] + (0.3 if j else 0.2)))
    di += len(ws) if tag == "opst" else 0
ki.append(txt(180, 254, "no word is compared with another", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_never))
ki.append(f'<g class="up" style="--d:{t_two:.2f}s"><rect x="24" y="262" width="312" height="28" rx="9" fill="{P}"/>'
          f'<text x="180" y="281" text-anchor="middle" font-size="14" fill="{LW}">Two Sum used a map the same way</text></g>')
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: the order goes, nothing else does ----------
T10 = "Anagrams share a tag, and only anagrams do."
t_order, t_lists, t_same10, t_diff, t_cart = S(T10, 1, 2.0), S(T10, 2, 6.0), S(T10, 3, 10.0), S(T10, 4, 12.5), S(T10, 5, 18.0)
def slide_tiles(x_from, x_to, y, word, t, state="hit"):
    out = []
    tag = TAG(word)
    for i, ch in enumerate(word):
        j = tag.index(ch) if word.count(ch) == 1 else None
        out.append(f'<g class="move" style="--d:{t:.2f}s;--dx:{tx(x_from, i) - tx(x_to, j):g}px">{cell(tx(x_to, j), y, TW, TH, ch, state, 18)}</g>')
    return "\n".join(out)
wi = []
for wd, y, t, t_up in [("tops", 12, t_order, 0.2), ("pots", 58, t_same10, t_same10 - 0.4), ("cat", 150, t_cart, t_diff + 0.2), ("cart", 196, t_cart + 1.0, t_diff + 0.6)]:
    wi.append(f'<g class="up" style="--d:{t_up:.2f}s">{tiles(14, y, wd, "on")}</g>')
    wi.append(f'<g class="fade" style="--d:{max(t - 0.1, 0.3):.2f}s">{slide_tiles(14, 198, y, wd, t + 0.3, "hit" if wd in ("tops", "pots") else "off")}</g>')
    wi.append(f'<text class="fade" style="--d:{t + 0.9:.2f}s" x="172" y="{y + 22}" text-anchor="middle" font-size="18" fill="{MUT}">→</text>')
wi.append(txt(270, 116, "the same tag ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_same10 + 1.2))
wi.append(txt(180, 142, "every letter stays, as often as it occurs", 12, MUT, cls="fade", d=t_lists))
wi.append(txt(270, 248, "different tags ✗", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_cart + 2.4))
wi.append(txt(180, 276, "one extra letter changes the tag", 13, MUT, cls="fade", d=t_cart + 2.8))
figs["WhyItWorks"] = "\n".join(wi)

# ---------- The walk: the map fills ----------
T11 = "The map fills as we go."
ev_m, _ = trace_map(WORDS)
assert [e[2] for e in ev_m] == [False, False, True, True, False, True]
sent = {0: (1, 2), 1: (3, 3), 2: (4, 4), 3: (5, 5), 4: (6, 6), 5: (7, 7)}  # word -> (sentence of the sort, sentence of the result)
t_sort = {k: S(T11, sent[k][0], 3.0 + 3.0 * k) for k in range(6)}
t_res11 = {0: S(T11, 2, 5.0)}
for k, trig in [(1, "so"), (2, "so"), (3, "so"), (4, "so"), (5, "and")]:
    t_res11[k] = Wd(T11, sent[k][1], trig, default=t_sort[k] + 2.0)
t_done = S(T11, 8, 26.0)
KROW = {"opst": 0, "act": 1, "dgo": 2}
MY0 = 130
wk = ['<g class="up" style="--d:.2s">' + "\n".join(cell(WX[i], WYC, 52, 30, wd, "on", 15) for i, wd in enumerate(WORDS)) + "</g>"]
for k in range(6):
    ring = (f'<rect class="fade" style="--d:{t_sort[k] - 0.1:.2f}s" x="{WX[k] - 4}" y="{WYC - 4}" width="60" height="38" rx="9" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 5:
        ring = f'<g class="out" style="--d:{t_sort[k + 1] - 0.15:.2f}s">{ring}</g>'
    wk.append(ring)
for k in range(5):
    wk.append(cell(WX[k], WYC, 52, 30, WORDS[k], "off", 15, "fade", t_res11[k] + 0.7))
wk.append(f'<rect x="20" y="56" width="320" height="34" rx="10" fill="{P}"/>')
wk.append(f'<rect x="8" y="100" width="344" height="168" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
wk.append(txt(22, 120, "map: tag → group", 13, MUT, anchor="start"))
for r in range(3):
    wk.append(f'<rect x="14" y="{MY0 + r * 44 - 2}" width="332" height="38" rx="8" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
seen_rows = {}
st_v, st_t, st_f = [], [], []
for k, (wd, tag, existed, _) in enumerate(ev_m):
    row = KROW[tag]
    y = MY0 + row * 44
    if not existed:
        wk.append(cell(20, y + 2, 66, 30, tag, "hit", 16, "pop", t_res11[k] + 0.3))
        wk.append(f'<text class="fade" style="--d:{t_res11[k] + 0.3:.2f}s" x="98" y="{y + 24}" font-size="16" fill="{MUT}">→</text>')
    col = seen_rows.get(row, 0)
    seen_rows[row] = col + 1
    wk.append(cell(114 + col * 74, y + 2, 66, 30, wd, "on", 15, "pop", t_res11[k] + 0.5))
    st_v += [f"{wd} in order: {tag}", ("new tag: start a group" if not existed else f"{tag} is in the map: join ✓")]
    st_t += [t_sort[k], t_res11[k]]
    st_f += [LW, MUT if not existed else LIME]
assert len(st_v) == 12
wk.append(swap_text(180, 79, st_v, st_t, fs=15, fills=st_f, code=False))
wk.append(caption("Three groups. No two words compared.", t_done + 0.3, y=288))
figs["Walk"] = "\n".join(wk)

# ---------- A faster tag: twenty-six counters ----------
T12 = "Count the letters instead of sorting."
ev_k = trace_counts("tops")
assert [i for _, i, _ in ev_k] == [19, 14, 15, 18]
t_cheap, t_26, t_read, t_four, t_eq = S(T12, 2, 5.0), S(T12, 3, 9.0), S(T12, 4, 13.0), S(T12, 5, 19.0), S(T12, 6, 24.0)
read_t = spread(Wd(T12, 4, "Read", default=t_read), E(T12, 4, t_read + 6.0) - 1.0, 4)
CW26, CG26, CX0 = 24, 2, 12
def cx26(i):
    return CX0 + (i % 13) * (CW26 + CG26)
def cy26(i):
    return 118 + (i // 13) * 58
wd_x0 = (360 - run_w(4)) / 2
cn = [f'<g class="up" style="--d:.2s">{tiles(wd_x0, 14, "tops", "on")}</g>']
for k in range(4):
    ring = (f'<rect class="fade" style="--d:{read_t[k] - 0.1:.2f}s" x="{tx(wd_x0, k) - 3}" y="11" width="{TW + 6}" height="{TH + 6}" rx="8" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 3:
        ring = f'<g class="out" style="--d:{read_t[k + 1] - 0.1:.2f}s">{ring}</g>'
    cn.append(ring)
for i in range(26):
    ch = chr(97 + i)
    cn.append(f'<g class="fade" style="--d:{t_26 + 0.05 * i:.2f}s">'
              f'<text x="{cx26(i) + CW26 / 2:g}" y="{cy26(i) - 6}" text-anchor="middle" font-size="12" fill="{MUT}">{ch}</text>'
              f'{cell(cx26(i), cy26(i), CW26, 28, 0, "off", 13)}</g>')
for k, (ch, idx, _) in enumerate(ev_k):
    cn.append(cell(cx26(idx), cy26(idx), CW26, 28, 1, "hit", 14, "pop", read_t[k] + 0.2))
cn.append(swap_text(180, 82, ["letters in order is extra work", "a cheaper tag: a count of each letter", "26 counters, one for each letter"],
                    [S(T12, 1, 3.0), t_cheap, t_26], fs=14, fills=[MUT, LIME, MUT], code=False))
cn.append(txt(180, 236, "four counters at 1, all the rest at 0", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_four))
cn.append(txt(180, 264, "pots and stop end the same way", 14, LW, cls="fade", d=t_eq))
cn.append(caption("The counters are the tag.", t_eq + 1.6, y=288))
figs["Counters"] = "\n".join(cn)

# ---------- The code: must match solution.group_anagrams line for line ----------
CODE = [
    (0, [("from ", K), ("collections ", W), ("import ", K), ("defaultdict", W)]),
    (0, [("def ", K), ("group_anagrams(strs):", W)]),
    (1, [("groups = defaultdict(list)", W)]),
    (1, [("for ", K), ("word ", W), ("in ", K), ("strs:", W)]),
    (2, [("count = [0] * 26", W)]),
    (2, [("for ", K), ("ch ", W), ("in ", K), ("word:", W)]),
    (3, [('count[ord(ch) - ord("a")] += 1', W)]),
    (2, [("groups[tuple(count)].append(word)", LIME)]),
    (1, [("return ", K), ("list(groups.values())", W)]),
]
T13 = "One loop, one map."
cues13 = [((2, 2), S(T13, 1, 2.0)), ((3, 4), S(T13, 2, 5.0)), ((5, 6), S(T13, 3, 9.0)), ((7, 7), S(T13, 4, 12.0)), ((8, 8), S(T13, 5, 17.0))]
Y0, LH = 8, 23
bars = []
for k, ((a, b), t) in enumerate(cues13):
    y = Y0 + 44 + a * LH - 17
    hgt = (b - a + 1) * LH - 3
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="5" fill="{MID}" opacity=".9"/>'
    rect = f'<g class="out" style="--d:{(cues13[k + 1][1] if k < len(cues13) - 1 else E(T13, 5, 19.0) + 1.0) - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = "\n".join([code_window(CODE, y0=Y0, lh=LH, fs=14, h=len(CODE) * LH + 38, under=bars),
                          txt(180, 270, "or the key can be the letters in order:", 13, MUT, cls="fade", d=S(T13, 6, 20.0)),
                          f'<text class="fade code" style="--d:{S(T13, 6, 20.0) + 0.3:.2f}s" x="180" y="284" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">"".join(sorted(word))</text>'])

# ---------- The cost: old against new ----------
T14 = "From fifty million comparisons to one pass."
c_cmp, c_srt, c_cnt, c_mem = S(T14, 2, 6.0), S(T14, 3, 11.0), S(T14, 4, 15.0), S(T14, 6, 22.0)
figs["Cost"] = "\n".join([
    txt(180, 24, "10,000 words, 100 letters each", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 54, "comparing words", 13, MUT, anchor="start", cls="fade", d=c_cmp),
    f'<rect class="grow" style="--d:{c_cmp + 0.1:.2f}s" x="16" y="60" width="328" height="20" rx="5" fill="{CORAL}"/>',
    txt(344, 98, "about 50,000,000 comparisons", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_cmp + 0.9),
    txt(16, 126, "letters in order, once per word", 13, MUT, anchor="start", cls="fade", d=c_srt),
    f'<rect class="grow" style="--d:{c_srt + 0.1:.2f}s" x="16" y="132" width="46" height="20" rx="5" fill="{LW}"/>',
    txt(72, 148, "about 7,000,000 steps", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=c_srt + 0.6),
    txt(16, 178, "counting letters", 13, MUT, anchor="start", cls="fade", d=c_cnt),
    f'<rect class="grow" style="--d:{c_cnt + 0.1:.2f}s" x="16" y="184" width="7" height="20" rx="3" fill="{LIME}"/>',
    txt(34, 200, "about 1,000,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_cnt + 0.6),
    f'<g class="up" style="--d:{c_mem:.2f}s"><rect x="8" y="216" width="344" height="46" rx="10" fill="{P}"/>'
    f'<text x="24" y="236" font-size="13" fill="{MUT}">extra memory</text>'
    f'<text x="24" y="254" font-size="14" fill="{LW}">the map holds every word, and a tag per group</text></g>',
    caption("Rough step counts, drawn to scale.", E(T14, 6, 26.0) + 0.3, y=286, color=MUT),
])

# ---------- Watch out: a list cannot be a key ----------
T15 = "A list cannot be a map key."
t_l1, t_l2, t_l3, t_l4 = S(T15, 1, 2.0), S(T15, 2, 6.0), S(T15, 3, 10.5), S(T15, 4, 13.0)
lk = [f'<g class="up" style="--d:{t_l1:.2f}s"><rect x="8" y="8" width="344" height="112" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
      f'<text x="22" y="30" font-size="14" font-weight="600" fill="{CORAL}">the counters as a list</text>'
      f'<text class="code" x="22" y="62" font-size="14" font-weight="600" fill="{LW}">groups[count].append(word)</text></g>',
      f'<g class="pop" style="--d:{t_l2:.2f}s"><rect x="22" y="76" width="316" height="32" rx="8" fill="{CORAL}"/>'
      f'<text class="code" x="180" y="97" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">TypeError: unhashable type: &#39;list&#39;</text></g>',
      f'<g class="up" style="--d:{t_l3:.2f}s"><rect x="8" y="134" width="344" height="112" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      f'<text x="22" y="156" font-size="14" font-weight="600" fill="{LIME}">the counters as a tuple</text>'
      f'<text class="code" x="22" y="188" font-size="14" font-weight="600" fill="{LW}">groups[tuple(count)].append(word)</text></g>',
      f'<g class="pop" style="--d:{t_l4:.2f}s"><rect x="22" y="202" width="316" height="32" rx="8" fill="{LIME}"/>'
      f'<text class="code" x="180" y="223" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">works ✓</text></g>',
      caption("A key must never change.", t_l4 + 1.2, y=280)]
figs["ListKey"] = "\n".join(lk)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
