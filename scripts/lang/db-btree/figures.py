"""Generate the db-btree short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-btree/figures.py \
           src/components/shorts/figures/db-btree
Trees, keys and counts come from sims/. Animation timings come from the narration's word
timings in public/shorts/db-btree/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import reads  # noqa: E402
import scatter  # noqa: E402
import story  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-btree"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
ACC = story.accounts()
ACC_ROOT = ACC.root.keys
ACC_LEAVES = [l.keys for l in ACC.leaves()]
ALICE = story.ALICE
RANGE = (30, 80)
RANGE_HITS, RANGE_PAGES = ACC.scan(*RANGE)

S = story.states()
ST = S["start"]
TARGET = story.TARGET
WALK = [p.keys for p in ST.path(TARGET)]
ROOT_KEYS, MID_KEYS, LEAF_KEYS = WALK

WALKS_UP, MORE_LEAVES, TABLE_PAGES = reads.busy()


# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return fallback
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    start = 0
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{max(d, 0):.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def rise(t, dx, dy, inner):
    """Appear at t, sliding in from (dx, dy) away."""
    return fade(t, g("move", t, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LIME, w=3):
    """A path that draws itself at d and is hidden before it."""
    return fade(d, f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -8 h10 z" fill="{color}"/>'


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-7 -5 v10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


KW = {2: 24, 4: 34}      # width given to one key, by its number of characters


def page(cx, y, keys, w=None, h=28, fill=P, stroke=MID, ink=LW, fs=13, hot=(), hotfill=LIME):
    """A page box centred on cx with its keys inside; keys in hot get a filled chip."""
    keys = [str(k) for k in keys]
    kw = KW[max(len(k) for k in keys)] if keys else 30
    w = w or len(keys) * kw + 10
    out_ = [rect(cx - w / 2, y, w, h, fill, 6, stroke)]
    x0 = cx - len(keys) * kw / 2
    for i, k in enumerate(keys):
        mx = x0 + i * kw + kw / 2
        color = ink
        if k in [str(q) for q in hot]:
            out_.append(rect(mx - kw / 2 + 1.5, y + 4, kw - 3, h - 8, hotfill, 4))
            color = G if hotfill == LIME else INK
        out_.append(txt(mx, y + h / 2 + fs * 0.36, k, fs, color, code=True, weight=600))
    return "".join(out_)


def blank(cx, y, w=26, h=18, fill=MID):
    return rect(cx - w / 2, y, w, h, fill, 4)


figs = {}

# ---------- cover ----------
mids = [44, 112, 180, 248, 316]
lows = [26 + 34.2 * i for i in range(10)]
cov = [txt(180, 24, "1,000,000,000 transfers", 17, LW, weight=600)]
cov += [line(180, 66, x, 112) for x in mids]
cov += [line(mids[i // 2], 134, x, 178) for i, x in enumerate(lows)]
cov += [page(180, 40, ["3000", "5000", "a000", "c800"], w=156)]
cov += [blank(x, 114, 44, 20) for x in mids]
cov += [blank(x, 180, 26, 20) for x in lows]
cov += [drawn("M180 68 L180 112", 0.5), fade(0.8, rect(158, 114, 44, 20, LIME, 4)),
        drawn(f"M180 134 L{lows[5]:g} 178", 1.0), fade(1.3, rect(lows[5] - 13, 180, 26, 20, LIME, 4)),
        drawn(f"M{lows[5]:g} 200 L{lows[5]:g} 222", 1.5),
        pop(1.8, rect(lows[5] - 56, 224, 112, 30, LW, 8) + txt(lows[5], 244, "tx " + TARGET + " ✓", 14, G, code=True, weight=600)),
        caption("one hash, a few page reads", 2.2, y=284)]
figs["Cover"] = "\n".join(cov)

# ---------- 2: the puzzle ----------
tm = T(2, "millions of pages", 5.0)
ts = T(2, "Part one", 6.5)
ty = T(2, "Yet", 9.5)
f = [pop(T(2, "pastes", 1.5), rect(96, 14, 168, 34, LW, 9) + txt(180, 36, "tx " + TARGET + "… ?", 15, G, code=True, weight=600))]
pages = []
for r in range(5):
    for c in range(12):
        pages.append((14 + c * 28, 80 + r * 30))
f.append(fade(0.8, txt(180, 70, "the indexer's transfers", 13, MUT) + "".join(rect(x, y, 22, 24, P, 3, MID, 1.5) for x, y in pages)))
scan_end = max(ty - 0.3, ts + 2.0)
step = (scan_end - ts) / len(pages)
for i, (x, y) in enumerate(pages):
    f.append(fade(ts + i * step, rect(x, y, 22, 24, CORAL, 3)))
f.append(during(ts, ty, txt(180, 252, "reading every page…", 14, CORAL, weight=600)))
f.append(pop(tm, txt(180, 274, "a billion rows, millions of pages", 14, LW, weight=600)))
f.append(pop(ty, rect(72, 126, 216, 58, LIME, 12) + txt(180, 150, "found it", 17, G, weight=600) + txt(180, 172, "at once. How?", 14, G)))
figs["BillionRows"] = "\n".join(f)

# ---------- 4: sorted pages with signposts ----------
LX = [48, 136, 224, 312]
LY, RY = 164, 66
LW_ = 82


def acc_base():
    out_ = [line(180, RY + 30, x, LY) for x in LX]
    out_.append(page(180, RY, ACC_ROOT, w=96))
    out_ += [page(x, LY, ACC_LEAVES[i], w=LW_) for i, x in enumerate(LX)]
    return "".join(out_)


hit_leaf = next(i for i, l in enumerate(ACC_LEAVES) if ALICE in l)
ta = T(4, "Above them", 7.0)
tk = 1.0
tfind = T(4, "To find", 9.0)
tfol = T(4, "follow", 10.5)
tl = T(4, "look in", 12.5)
tb = T(4, "B-tree", 14.0)
f = [fade(tk, "".join(page(x, LY, ACC_LEAVES[i], w=LW_) for i, x in enumerate(LX)) +
          txt(180, 214, "account numbers, sorted, in pages", 13, MUT)),
     fade(ta, "".join(line(180, RY + 30, x, LY) for x in LX) + page(180, RY, ACC_ROOT, w=96) +
          txt(180, RY - 10, "signposts", 13, MUT)),
     pop(tfind, rect(8, 8, 118, 28, LW, 8) + txt(67, 27, f"find {ALICE} (Alice)", 13, G, weight=600)),
     fade(tfol, rect(180 - 48, RY, 96, 28, "none", 6, LIME, 3)),
     drawn(f"M180 {RY + 30} L{LX[hit_leaf]} {LY - 2}", tfol + 0.2),
     fade(tl, page(LX[hit_leaf], LY, ACC_LEAVES[hit_leaf], w=LW_, stroke=LIME, hot=[ALICE])),
     fade(tl + 0.3, txt(LX[hit_leaf], 236, "50 to 74", 13, LIME)),
     pop(tb, txt(180, 272, "This is a B-tree", 17, LIME, weight=600))]
figs["SortedPages"] = "\n".join(f)

# ---------- 5: fan-out ----------
TWO, FULL = reads.TWO, reads.FULL
t1 = T(5, "Each step only halves", 2.0)
t30 = T(5, "thirty steps", 4.5)
th = T(5, "hundreds of keys", 8.0)
tone = T(5, "picks one", 10.5)
tf = T(5, "fan out", 13.0)
f = [fade(0.2, txt(82, 26, "two ways a step", 14, LW, weight=600)),
     fade(th - 0.3, txt(268, 26, "hundreds a step", 14, LW, weight=600))]
for i in range(TWO):
    d = t1 + i * max(t30 + 0.6 - t1, 1.5) / TWO
    f.append(fade(d, rect(58, 40 + i * 6.9, 48, 5, CORAL, 2)))
f.append(pop(t30, txt(82, 268, f"{TWO} page reads", 15, CORAL, weight=600)))
ys = [44, 100, 156, 212]
for j, y in enumerate(ys):
    d = th + j * 0.45
    fan = "".join(line(268, y + 24, 214 + k * 12, y + 46) for k in range(10)) if j < len(ys) - 1 else ""
    f.append(fade(d, fan + rect(214, y, 108, 24, P, 5, MID)))
    f.append(fade(d, "".join(rect(219 + k * 7, y + 6, 4, 12, MUT, 1) for k in range(14))))
    if j:
        f.append(fade(tone + j * 0.35, rect(214, y, 108, 24, "none", 5, LIME, 3)))
f.append(fade(tone, rect(214, ys[0], 108, 24, "none", 5, LIME, 3)))
f.append(pop(tone + 1.3, txt(268, 268, f"{FULL} page reads", 15, LIME, weight=600)))
f.append(caption("fan-out: branches per page", tf, y=292))
figs["FanOut"] = "\n".join(f)

# ---------- 6: reach per level ----------
words = ["One level", "Two reach", "Three reach", "Four reach"]
fbs = [3.0, 4.5, 6.0, 7.5]
times = [T(6, w, fbs[i]) for i, w in enumerate(words)]
f = [fade(0.2, txt(180, 24, f"{reads.FAN} keys a page, toy model", 13, MUT))]
for i, n in enumerate(reads.REACH):
    y = 44 + i * 46
    w = 56 + i * 56
    d = times[i]
    f.append(fade(d, txt(14, y + 22, f"{i + 1}", 16, LW, "start", weight=600) + txt(28, y + 22, "level" + ("s" if i else ""), 13, MUT, "start")))
    f.append(fade(d, g("grow", d, rect(84, y + 5, w, 24, LIME if i == 3 else MID, 5))))
    label = f"{n:,}"
    if i == 3:
        f.append(fade(d + 0.3, txt(84 + w - 8, y + 22, label, 14, G, "end", code=True, weight=600)))
    else:
        f.append(fade(d + 0.3, txt(84 + w + 10, y + 22, label, 14, LW, "start", code=True, weight=600)))
tbill = T(6, "So a billion", 10.0)
thalf = T(6, "half full", 12.5)
f.append(pop(tbill, rect(28, 236, 146, 46, LIME, 10) + txt(101, 256, "full pages", 13, G) + txt(101, 275, f"{reads.FULL} levels", 16, G, weight=600)))
f.append(pop(thalf, rect(186, 236, 146, 46, P, 10, LIME) + txt(259, 256, "half full", 13, MUT) + txt(259, 275, f"{reads.HALF} levels", 16, LW, weight=600)))
figs["ReachLevels"] = "\n".join(f)

# ---------- 7: linked leaves and a range ----------
tb = T(7, "B plus tree", 2.0)
tbot = T(7, "bottom page", 4.0)
tsig = T(7, "signposts above", 6.0)
tch = T(7, "chained", 8.0)
tr = T(7, "for accounts", 9.0)
tw = T(7, "walk down once", 11.0)
tsd = T(7, "step sideways", 12.5)
f = [acc_base()]
f.append(pop(tb, txt(180, 26, "B+ tree", 17, LIME, weight=600)))
f.append(fade(tbot, "".join(rect(x - LW_ / 2 - 2, LY - 3, LW_ + 4, 34, "none", 8, LW) for x in LX) + txt(180, 236, "leaves: every entry", 14, LW, weight=600)))
f.append(during(tsig, tr, txt(180, RY - 10, "signposts only point", 13, MUT)))
for i in range(3):
    x1, x2 = LX[i] + LW_ / 2, LX[i + 1] - LW_ / 2
    f.append(fade(tch + i * 0.2, line(x1 - 2, LY + 14, x2 + 2, LY + 14, LIME, 3) + head_r(x2 + 3, LY + 14, LIME)))
f.append(pop(tr, rect(116, RY - 32, 128, 26, LW, 8) + txt(180, RY - 14, f"{RANGE[0]} to {RANGE[1]}", 14, G, code=True, weight=600)))
first = next(i for i, l in enumerate(ACC_LEAVES) if any(k >= RANGE[0] for k in l))
f.append(drawn(f"M180 {RY + 30} L{LX[first]} {LY - 4}", tw))
for n in range(RANGE_PAGES):
    i = first + n
    d = tw + 0.6 if n == 0 else tsd + (n - 1) * 0.7
    hits = [k for k in ACC_LEAVES[i] if RANGE[0] <= k <= RANGE[1]]
    f.append(fade(d, page(LX[i], LY, ACC_LEAVES[i], w=LW_, stroke=LIME, hot=hits)))
f.append(caption("one walk down, then sideways", tsd + 1.6, y=272))
figs["LinkedLeaves"] = "\n".join(f)

# ---------- 8: the hash index ----------
ENTRIES = [(k, *story.WHERE[k]) for k in LEAF_KEYS]
tidx = T(8, "adds an index", 1.5)
t32 = T(8, "thirty two bytes", 3.5)
tent = T(8, "Each leaf entry", 5.0)
tpg = T(8, "which table page", 7.5)
tsl = T(8, "which slot", 9.0)
tun = T(8, "unsorted", 11.0)
tgo = T(8, "Go short", 13.0)
f = [fade(tidx, rect(10, 30, 150, 168, P, 10, LIME) + txt(85, 22, "index leaf", 13, LIME, weight=600) +
          txt(34, 52, "hash", 13, MUT, "start") + txt(132, 52, "where", 13, MUT))]
for i, (k, pg, slot) in enumerate(ENTRIES):
    y = 62 + i * 33
    hot = k == TARGET
    f.append(fade(tent + i * 0.25, rect(18, y, 134, 27, MID, 5) + txt(30, y + 18, k, 13, LW, "start", code=True, weight=600)))
    f.append(fade(tpg + i * 0.2, txt(144, y + 18, f"{pg} · {slot}", 13, LIME, "end", code=True, weight=600)))
    if hot:
        f.append(fade(tpg + 0.4, rect(18, y, 134, 27, "none", 5, LIME, 2.5)))
f.append(pop(t32, rect(10, 210, 150, 28, LW, 8) + txt(85, 229, "hash: 32 bytes", 13, G, weight=600)))
TP = story.TABLE
for j, (no, rows) in enumerate(TP):
    y = 30 + j * 80
    inner = rect(226, y, 124, 72, P, 8, MID) + txt(344, y + 16, f"page {no}", 12, MUT, "end")
    for s, h in enumerate(rows):
        inner += txt(236, y + 24 + s * 19, str(s + 1), 12, MUT, "start") + txt(256, y + 24 + s * 19, h, 13, LW, "start", code=True)
    f.append(fade(tidx + 0.3 + j * 0.2, inner))
tgt_y = 62 + 2 * 33 + 13
f.append(drawn(f"M152 {tgt_y} C195 {tgt_y} 185 {110 + 62} 224 {110 + 62}", tsl))
f.append(fade(tsl + 0.3, head_r(232, 172, LIME) + rect(252, 159, 46, 19, LIME, 4) + txt(256, 172, TARGET, 13, G, "start", code=True, weight=600)))
f.append(fade(tun, txt(288, 284, "table: unsorted", 13, CORAL, weight=600)))
f.append(fade(tgo, txt(85, 272, "exact lookups", 13, LIME, weight=600)))
figs["HashIndex"] = "\n".join(f)

# ---------- 9: the walk ----------
RX = 180
L2X = [30, 82, 180, 272, 328]
L3X = [44, 108, 202, 320]
tal = T(9, "Alice's hash", 0.5)
troot = T(9, "The root says", 3.5)
tnext = T(9, "The next page", 6.0)
tleaf = T(9, "The leaf holds", 8.0)
tsays = T(9, "table page seven", 10.0)
tread = T(9, "Read that page", 12.0)
tfound = T(9, "row is found", 13.5)
ROOT_W = 156
base = [page(RX, 38, ROOT_KEYS, w=ROOT_W)]
base += [line(RX, 68, x, 102) for x in L2X]
base += [blank(x, 104, 36, 24) for i, x in enumerate(L2X) if i != 2]
base += [line(RX, 134, x, 168) for x in L3X]
base += [page(RX, 104, MID_KEYS, w=112)]
base += [blank(x, 172, 40, 24) for x in (44, 92)]
base += [blank(x, 172, 40, 24) for x in (320,)]
LEAFX = 208
base += [page(LEAFX, 170, LEAF_KEYS, w=146)]
f = ["".join(base)]
f.append(pop(tal, rect(8, 4, 106, 26, LW, 8) + txt(61, 22, "find " + TARGET, 14, G, code=True, weight=600)))
f.append(fade(troot, rect(RX - ROOT_W / 2, 38, ROOT_W, 28, "none", 6, LIME, 3)))
f.append(fade(troot + 0.3, txt(350, 56, "page 1", 12, LIME, "end", weight=600)))
f.append(drawn(f"M{RX} 68 L{RX} 102", troot + 0.8))
f.append(fade(tnext, rect(RX - 56, 104, 112, 28, "none", 6, LIME, 3) + txt(350, 90, "page 2", 12, LIME, "end", weight=600)))
f.append(drawn(f"M{RX} 134 L{LEAFX - 6} 168", tnext + 0.8))
f.append(fade(tleaf, page(LEAFX, 170, LEAF_KEYS, w=146, stroke=LIME, hot=[TARGET]) + txt(350, 160, "page 3", 12, LIME, "end", weight=600)))
f.append(pop(tsays, rect(LEAFX - 64, 208, 128, 24, P, 6, LIME) + txt(LEAFX, 225, "page 7, slot 3", 13, LW, code=True, weight=600)))
f.append(drawn(f"M{LEAFX} 234 L{LEAFX} 248", tread))
f.append(fade(tread + 0.3, rect(96, 250, 224, 34, LW, 8) + txt(108, 272, "page 7", 13, G, "start", weight=600) +
              txt(308, 272, TARGET + "  Alice → Bob", 13, G, "end", code=True, weight=600)))
f.append(pop(tfound, f'<circle cx="340" cy="267" r="13" fill="{LIME}"/>' + txt(340, 272, "✓", 15, G, weight=600)))
f.append(fade(0.2, txt(8, 296, "hashes cut to four characters", 12, MUT, "start")))
figs["WalkDown"] = "\n".join(f)

# ---------- 10: count the reads ----------
tsay = T(10, "forty rows", 1.5)
tbil = T(10, "A billion", 3.5)
tscan = T(10, "a scan may", 5.5)
tfour = T(10, "four index pages", 7.5)
ttab = T(10, "one table page", 9.0)
t8 = T(10, "eight times", 11.0)
tstill = T(10, "still five", 13.0)
f = [fade(tsay, txt(180, 22, f"toy model: {reads.ROWS} rows a table page", 13, MUT))]
f.append(fade(tbil, rect(10, 34, 340, 104, P, 10, MID) + txt(22, 54, "full scan", 14, CORAL, "start", weight=600) +
              txt(338, 54, f"{reads.SCAN:,} pages", 14, LW, "end", code=True, weight=600)))
cells = [(22 + c * 10.6, 66 + r * 16) for r in range(4) for c in range(30)]
f.append(fade(tbil, "".join(rect(x, y, 8, 12, MID, 2) for x, y in cells)))
span = max(tfour - tscan, 1.5)
for i, (x, y) in enumerate(cells):
    f.append(fade(tscan + i * span / len(cells), rect(x, y, 8, 12, CORAL, 2)))
f.append(fade(tfour - 0.2, rect(10, 152, 340, 98, P, 10, LIME) + txt(22, 174, "B-tree", 14, LIME, "start", weight=600)))
for i in range(reads.TREE):
    idx = i < reads.FULL
    x = 26 + i * 64
    d = tfour + i * 0.3 if idx else ttab
    f.append(pop(d, rect(x, 186, 52, 34, LIME if idx else LW, 6) + txt(x + 26, 208, str(i + 1), 16, G, code=True, weight=600)))
f.append(fade(tfour + 0.3, txt(148, 240, f"{reads.FULL} index pages", 13, MUT)))
f.append(fade(ttab + 0.2, txt(308, 240, "1 table page", 13, MUT)))
f.append(pop(t8, rect(60, 260, 240, 32, LW, 8) + txt(180, 281, "8 billion rows? Still 5.", 15, G, weight=600)))
figs["ReadsCount"] = "\n".join(f)

# ---------- 11: a leaf with room ----------
tbl = T(11, "A new block", 0.3)
teach = T(11, "For each transaction", 2.0)
troom = T(11, "has room", 6.0)
tslide = T(11, "slides in", 7.5)
tonly = T(11, "Only that one", 9.0)
NEW = story.ROOM_KEY
AFTER = S["room"].path(NEW)[-1].keys
BEFORE = [k for k in AFTER if k != NEW]
par = S["start"].path(NEW)[-2].keys
f = [page(180, 56, par, w=112), txt(180, 46, "signposts", 12, MUT),
     line(180, 86, 180, 150)]
f.append(fade(tbl, txt(14, 24, "new block", 14, LIME, "start", weight=600)))
f.append(pop(teach, rect(252, 8, 100, 28, LW, 8) + txt(302, 27, "new " + NEW, 14, G, code=True, weight=600)))
f.append(drawn("M180 86 L180 148", teach + 0.6))
W = 4 * KW[4] + 10
slot_x = lambda i: 180 - W / 2 + 5 + i * KW[4] + KW[4] / 2
f.append(rect(180 - W / 2, 150, W, 34, P, 6, MID))


def key_at(i, k, color=LW):
    return txt(slot_x(i), 172, k, 13, color, code=True, weight=600)


f.append(key_at(0, BEFORE[0]))
f.append(out(tslide, key_at(1, BEFORE[1])))
f.append(rise(tslide, slot_x(1) - slot_x(2), 0, key_at(2, AFTER[2])))
f.append(during(troom, tslide, rect(slot_x(2) - 15, 155, 30, 24, "none", 4, LIME, 2, dash=True) + rect(slot_x(3) - 15, 155, 30, 24, "none", 4, LIME, 2, dash=True)))
f.append(rise(tslide + 0.3, slot_x(2) - slot_x(1) + 80, -130, rect(slot_x(1) - 16, 155, 32, 24, LIME, 4) + key_at(1, NEW, G)))
f.append(during(troom, tslide, txt(180, 206, "room for more", 13, LIME)))
f.append(pop(tonly, rect(180 - W / 2 - 4, 146, W + 8, 42, "none", 8, LIME, 2.5) + txt(180, 220, "1 index page changed", 15, LIME, weight=600)))
others = "".join(blank(x, 150, 44, 34) for x in (38, 322))
f.insert(0, line(180, 86, 38, 150) + line(180, 86, 322, 150) + others)
figs["LeafRoom"] = "\n".join(f)

# ---------- 12: the leaf splits ----------
tnext = T(12, "the next hash", 0.8)
tfull = T(12, "it is full", 2.5)
tsplit = T(12, "leaf splits", 4.5)
thalf = T(12, "Half the entries", 5.5)
tcopy = T(12, "A copy", 7.5)
tsign = T(12, "new signpost", 9.0)
tboth = T(12, "Both halves", 11.0)
SK = story.SPLIT_KEY
_, UP, LEFT, RIGHT = S["split_ev"][0]
P_BEFORE = S["room"].path(SK)[-2].keys
P_AFTER = S["split"].path(SK)[-2].keys
f = [out(tsplit, line(180, 82, 180, 164)),
     out(tcopy + 0.4, page(180, 52, P_BEFORE, w=146)),
     txt(180, 40, "parent page", 12, MUT)]
f.append(pop(tnext, rect(252, 8, 100, 28, LW, 8) + txt(302, 27, "new " + SK, 14, G, code=True, weight=600)))
full_keys = [k for k in S["room"].path(SK)[-1].keys]
f.append(out(tsplit, page(180, 166, full_keys, w=146, h=34)))
f.append(during(tfull, tsplit, rect(105, 162, 150, 42, "none", 8, CORAL, 3) + txt(180, 226, "full: four of four", 14, CORAL, weight=600)))
f.append(rise(tsplit, 90, 0, page(92, 166, LEFT, w=92, h=34)))
f.append(rise(tsplit, -92, 0, page(261, 166, RIGHT, w=146, h=34)))
f.append(fade(tsplit + 0.3, line(180, 82, 92, 164) + line(180, 82, 261, 164)))
f.append(fade(tsplit + 0.3, line(140, 183, 184, 183, LIME, 3) + head_r(187, 183, LIME)))
f.append(fade(thalf, txt(261, 222, "new page", 13, LIME, weight=600)))
f.append(fade(tcopy + 0.75, page(180, 52, P_AFTER, w=146, hot=[UP])))
up_i = P_AFTER.index(UP)
px = 180 - len(P_AFTER) * KW[4] / 2 + up_i * KW[4] + KW[4] / 2
sx = 261 - len(RIGHT) * KW[4] / 2 + KW[4] / 2
f.append(during(tcopy, tcopy + 0.75, g("move", tcopy, rect(px - 16, 56, 32, 20, LIME, 4) + txt(px, 71, UP, 13, G, code=True, weight=600), f";--dx:{sx - px:g}px;--dy:117px")))
f.append(fade(tsign, txt(180, 104, "new signpost: a copy", 13, LIME, weight=600)))
f.append(fade(tboth, rect(46, 162, 92, 42, "none", 8, LIME, 2.5) + rect(188, 162, 146, 42, "none", 8, LIME, 2.5)))
f.append(caption("both leaves have room again", tboth + 0.4, y=262))
figs["LeafSplit"] = "\n".join(f)

# ---------- 13: splits climb to the root ----------
ev = S["root_ev"]
(_, up1, l_leaf, r_leaf), (_, up2, l_in, r_in), (_, up3, l_root, r_root) = ev[0], ev[1], ev[2]
later = S["full"].path(story.LATER[1])
leaf_full = later[-1].keys
inner_before, root_before = later[-2].keys, later[-3].keys
leaf_over = sorted(leaf_full + [story.LATER[1]])
inner_over = sorted(inner_before + [up1])
root_over = sorted(root_before + [up2])
assert (l_leaf + r_leaf, l_in + [up2] + r_in, l_root + [up3] + r_root) == (leaf_over, inner_over, root_over)
tlat = T(13, "Later hashes", 0.5)
tsig = T(13, "its signpost", 2.5)
tpar = T(13, "parent splits", 4.5)
tmid = T(13, "middle key", 5.5)
trf = T(13, "The root was full", 7.0)
tnr = T(13, "new root", 9.0)
tonly = T(13, "Only a root split", 11.0)
tdeep = T(13, "equally deep", 13.0)
Y0, Y1_, Y2_, Y3 = 8, 74, 144, 214
LCX, RCX = 92, 268
f = []
# level 1 of the old tree: the root, which later splits in two
f.append(out(trf, page(180, Y1_, root_before, w=146)))
f.append(during(trf, trf + 1.0, page(180, Y1_, root_over, w=180, stroke=CORAL, hot=[up2], hotfill=CORAL)))
f.append(rise(trf + 1.3, 80, 0, page(LCX, Y1_, l_root, w=82)))
f.append(rise(trf + 1.3, -80, 0, page(RCX, Y1_, r_root, w=82)))
# level 2: the parent
f.append(out(tsig + 0.3, line(180, Y1_ + 30, 180, Y2_)))
f.append(out(tsig + 0.3, page(180, Y2_, inner_before, w=146)))
f.append(during(tsig + 0.3, tpar, page(180, Y2_, inner_over, w=180, stroke=CORAL, hot=[up1], hotfill=CORAL)))
f.append(rise(tpar + 0.3, 80, 0, page(LCX, Y2_, l_in, w=82)))
f.append(rise(tpar + 0.3, -80, 0, page(RCX, Y2_, r_in, w=82)))
# level 3: the leaf
f.append(out(tlat + 0.6, page(180, Y3, leaf_full, w=146)))
f.append(during(tlat + 0.6, tlat + 1.2, page(180, Y3, leaf_over, w=180, stroke=CORAL, hot=[story.LATER[1]], hotfill=CORAL)))
# both new leaves hang under [6400 71c8], left of anything under [7f3a 8800]
LL, LR = 49, 151
f.append(rise(tlat + 1.5, 180 - LL, 0, page(LL, Y3, l_leaf, w=82)))
f.append(rise(tlat + 1.5, 180 - LR, 0, page(LR, Y3, r_leaf, w=112)))
f.insert(0, during(tpar + 0.3, trf + 1.0, line(180, Y1_ + 30, LCX, Y2_) + line(180, Y1_ + 30, RCX, Y2_)))
f.insert(0, fade(trf + 1.2, line(LCX, Y1_ + 30, LCX, Y2_) + line(RCX, Y1_ + 30, RCX, Y2_)))
f.insert(0, during(tlat + 1.2, tpar, line(180, Y2_ + 30, LL, Y3) + line(180, Y2_ + 30, LR, Y3)))
f.insert(0, fade(tpar + 0.3, line(LCX, Y2_ + 30, LL, Y3) + line(LCX, Y2_ + 30, LR, Y3)))
for x in (248, 288):
    f.append(fade(tpar + 0.6, line(RCX, Y2_ + 30, x, Y3 + 6) + blank(x, Y3 + 6, 26, 18)))
# other children, not opened, in key order: both left of [6400 71c8], both right of [7f3a 8800]
for x, parent in ((17, LCX), (38, LCX), (322, RCX), (343, RCX)):
    f.insert(0, fade(trf + 1.2, line(parent, Y1_ + 30, x, Y2_ + 6) + blank(x, Y2_ + 6, 18, 18)))
# the middle keys moving up
# it waits between the levels, then lands in the root as the root takes it
f.append(during(tmid, trf + 0.1, g("move", trf - 0.35, rect(163, 77, 34, 22, LIME, 4) + txt(180, 93, up2, 13, G, code=True, weight=600), ";--dx:0px;--dy:30px")))
f.append(rise(tnr, 0, 66, page(180, Y0 + 14, [up3], w=60, stroke=LIME, hot=[up3])))
f.append(fade(tnr + 0.3, line(180, Y0 + 44, LCX, Y1_) + line(180, Y0 + 44, RCX, Y1_) + txt(222, Y0 + 33, "new root", 13, LIME, "start", weight=600)))
f.append(fade(tonly, txt(8, 33, "height 3 → 4", 14, LIME, "start", weight=600)))
f.append(fade(tdeep, txt(180, 270, "every leaf: the same depth", 15, LIME, weight=600)))
figs["RootSplit"] = "\n".join(f)

# ---------- 14: random hashes scatter ----------
th = T(14, "Hashes look random", 0.5)
tnew = T(14, "two hundred new hashes", 3.5)
tn83 = T(14, "one hundred eighty three", 5.5)
tcnt = T(14, "Two hundred numbers", 8.0)
tfive = T(14, "landed on five", 10.0)
tlater = T(14, "A later part", 12.0)
X0, XW = 14, 332


def ticks(y, where, color, d0, span):
    out_ = []
    for n, pos in enumerate(where):
        x = X0 + 4 + pos * (XW - 10)
        out_.append(fade(d0 + n * span / len(where), rect(x, y + 6, 1.6, 32, color, 0)))
    return "".join(out_)


hw, cw = scatter.HASHES, scatter.COUNTER
f = [fade(th, txt(14, 42, "200 random hashes", 14, LW, "start", weight=600) + rect(X0, 52, XW, 44, P, 6, MID))]
f.append(ticks(52, hw[2], CORAL, tnew, max(tn83 - tnew, 1.2)))
f.append(pop(tn83 + 0.3, txt(346, 118, f"{hw[0]} leaf pages", 15, CORAL, "end", weight=600)))
f.append(fade(tcnt - 0.2, txt(14, 160, "200 numbers counting up", 14, LW, "start", weight=600) + rect(X0, 170, XW, 44, P, 6, MID)))
for n, pos in enumerate(sorted(cw[2])):
    f.append(fade(tcnt + 0.4 + n * 0.3, rect(X0 + XW - 6 - (len(cw[2]) - 1 - n) * 3.5, 176, 2.4, 32, LIME, 0)))
f.append(pop(tfive, txt(346, 236, f"{cw[0]} leaf pages", 15, LIME, "end", weight=600)))
f.append(fade(th + 0.5, txt(14, 118, "all leaf pages, left to right", 12, MUT, "start")))
f.append(fade(tlater, rect(46, 254, 268, 32, LW, 8) + txt(180, 275, "which store should a node use?", 14, G, weight=600)))
figs["HashScatter"] = "\n".join(f)

# ---------- 15: a busy address ----------
tw = T(15, "The walk down", 0.3)
tsay = T(15, "a busy exchange", 3.0)
t4 = T(15, "Four pages", 6.5)
t33 = T(15, "thirty three more", 8.5)
ttp = T(15, "nearly ten thousand", 10.5)
tfree = T(15, "free", 14.0)
f = [pop(tsay, rect(40, 6, 280, 28, LW, 8) + txt(180, 25, f"busy address: {reads.BUSY:,} transfers", 14, G, weight=600))]
for i in range(WALKS_UP):
    x = 16 + i * 34
    f.append(pop(tw + i * 0.25, rect(x, 48, 26, 26, LIME, 5) + txt(x + 13, 66, str(i + 1), 13, G, code=True, weight=600)))
f.append(fade(t4, txt(160, 66, f"{WALKS_UP} pages down", 14, LIME, "start", weight=600)))
f.append(fade(t33, txt(16, 100, f"+ {MORE_LEAVES} more leaf pages", 14, LW, "start", weight=600)))
for i in range(MORE_LEAVES):
    f.append(fade(t33 + 0.2 + i * 0.04, rect(16 + i * 10, 108, 8, 22, MUT, 2)))
f.append(fade(ttp, txt(16, 158, f"+ {TABLE_PAGES:,} table pages", 14, CORAL, "start", weight=600)))
dots = [(16 + c * 8.3, 168 + r * 9) for r in range(10) for c in range(40)]
for i, (x, y) in enumerate(dots):
    f.append(fade(ttp + 0.2 + (i // 40) * 0.2 + (i % 40) * 0.004, rect(x, y, 6, 6, CORAL, 1)))
f.append(fade(tfree, txt(180, 286, "found is not the same as free", 15, LIME, weight=600)))
figs["BusyAddress"] = "\n".join(f)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures; narration timings:", bool(CARDS))
