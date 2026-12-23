"""Generate the db-buffer-pool short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-buffer-pool/figures.py \
           src/components/shorts/figures/db-buffer-pool
Page traces come from sims/story.py and every number from sims/stats.py. Animation timings come from
the narration's word timings in public/shorts/db-buffer-pool/audio/manifest.json; without it,
placeholders are used.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import stats  # noqa: E402
import story  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-buffer-pool"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
S = story.run()
STEPS, VICTIM, COUNTS_LEFT = story.clock()
RUN, _ = stats.cold(30)
SHARE = [round(s * 100) for s, _ in RUN]
MS = [m for _, m in RUN]
WARM_SHARE, WARM_MS = stats.steady(stats.POOL)
HOT_HIT, OLD_HIT = stats.hot_and_old()
SWEEP = stats.sweep()
SCAN = stats.scan_effect()
FIRST, RELOAD_MS = stats.prewarm()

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
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.25, new)


def fly(d, dx, dy, inner):
    """inner (drawn at its final place) appears at time d offset by dx, dy, then slides home."""
    return fade(d, g("move", d + 0.1, inner, f";--dx:{dx:.0f}px;--dy:{dy:.0f}px"))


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


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -8 h10 z" fill="{color}"/>'


def head_u(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 8 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- the desk and the shelf ----------
SHELF_PAGES = sorted(set(story.FILL + [story.NEW_PAGE, story.LAST_PAGE]))
SW, SG = 29, 4.6
SX0 = (360 - (len(SHELF_PAGES) * SW + (len(SHELF_PAGES) - 1) * SG)) / 2
DW, DH, DG = 38, 46, 4
DX0 = (360 - (8 * DW + 7 * DG)) / 2


def sx(page):
    return SX0 + SHELF_PAGES.index(page) * (SW + SG)


def dx(slot):
    return DX0 + slot * (DW + DG)


def sheet(x, y, w, h, n, fill=LW, ink=G, stroke=None, fs=14):
    return rect(x, y, w, h, fill, 5, stroke, 2.5) + txt(x + w / 2, y + h / 2 + fs * 0.36, n, fs, ink, code=True, weight=600)


def shelf(y=22, label="shelf: disk, many pages", lit=()):
    """A row of numbered pages standing on a plank."""
    out_ = [txt(SX0, y - 6, label, 12, MUT, "start")]
    for p in SHELF_PAGES:
        out_.append(sheet(sx(p), y + 2, SW, 36, p, P, LW, MID, 12))
    out_.append(rect(SX0 - 4, y + 40, 360 - 2 * SX0 + 8, 4, MID, 2))
    return "".join(out_)


def desk_base(y, label="desk: memory, few places", slots=8):
    out_ = [txt(DX0, y - 8, label, 12, MUT, "start")]
    for i in range(slots):
        out_.append(rect(dx(i), y, DW, DH, "none", 5, MID, 2, True))
    out_.append(rect(DX0 - 4, y + DH + 4, 360 - 2 * DX0 + 8, 6, MID, 3))
    return "".join(out_)


def desk_page(slot, y, n, fill=LW, ink=G, stroke=None):
    return sheet(dx(slot), y, DW, DH, n, fill, ink, stroke, 14)


def from_shelf(t, page, slot, y, sy=24, fill=LW):
    """A page copied from the shelf down onto desk slot."""
    return fly(t, sx(page) - dx(slot), sy - y, desk_page(slot, y, page, fill))


figs = {}

# ---------- cover ----------
c = []
for row_ in range(3):
    for col in range(14):
        c.append(rect(16 + col * 24, 24 + row_ * 28, 18, 22, P, 3, MID, 1.5))
for col, row_ in ((2, 0), (7, 1), (11, 2)):
    c.append(rect(16 + col * 24, 24 + row_ * 28, 18, 22, LIME, 3))
for i, col in enumerate((2, 7, 11)):
    x1, y1 = 25 + col * 24, 24 + [0, 1, 2][i] * 28 + 22
    tx = dx([1, 3, 5][i]) + DW / 2
    c.append(drawn(f"M{x1} {y1 + 2} C{x1} 140 {tx} 130 {tx} 168", 0.4 + 0.2 * i, LIME, 2.5))
    c.append(fade(0.9 + 0.2 * i, head_d(tx, 178, LIME)))
c.append(desk_base(188, "", 8))
for i, n in enumerate(S["slot_order"]):
    c.append(pop(0.6 + 0.08 * i, desk_page(i, 188, n, LIME if i in (1, 3, 5) else LW)))
c.append(txt(180, 274, "busy pages stay close", 18, LIME, weight=600, cls="h"))
figs["Cover"] = "".join(c)

# ---------- 2: slow after reboot ----------
t_reboot = T(2, "reboots", 0.6)
t_slow = T(2, "far longer", 3.0)
t_fast = T(2, "fast again", 5.0)
t_where = T(2, "Where", 6.5)
base, scale = 222, 8.6
c = [txt(16, 26, "N1: time spent reading, per block (toy)", 13, MUT, "start"),
     line(16, base, 344, base, MID)]
for i in range(4):
    h = WARM_MS * scale
    c.append(pop(0.2 + 0.12 * i, rect(20 + i * 20, base - h, 14, h, LIME, 3)))
c.append(fade(t_reboot, line(104, 56, 104, base + 10, CORAL, 2.5, True) + txt(104, 48, "reboot", 13, CORAL, weight=600)))
shown = [0, 1, 2, 3, 4, 6, 8, 10, 14, 19]
for k, b in enumerate(shown):
    x = 116 + k * 23
    h = MS[b] * scale
    d = t_slow if k == 0 else (t_slow + 0.25 * k if k < 3 else t_fast + 0.12 * (k - 3))
    c.append(fade(d, rect(x, base - h, 17, h, CORAL if MS[b] > 3 else LIME, 3)))
c.append(fade(t_slow + 0.2, txt(126, base - MS[0] * scale - 8, f"{MS[0]:.0f} ms", 13, CORAL, "start", weight=600)))
c.append(fade(0.6, txt(56, base - WARM_MS * scale - 8, f"{WARM_MS:.0f} ms", 13, LIME, weight=600)))
c.append(fade(t_reboot, txt(228, base + 20, "block after block", 12, MUT)))
c.append(caption("Same code. Same disk. Slower.", t_where, CORAL, 280))
figs["SlowAfterReboot"] = "".join(c)

# ---------- 4: desk and shelf ----------
t_shelf = 0.4
t_desk = T(4, "desk beside", 3.0)
t_copies = T(4, "keeps copies", 5.5)
t_pool = T(4, "buffer pool", 7.5)
c = [fade(t_shelf, shelf()),
     fade(t_shelf + 0.4, txt(344, 84, "slow to fetch", 13, CORAL, "end", weight=600)),
     fade(t_desk, desk_base(196)),
     fade(t_desk + 0.4, txt(344, 272, "quick to read", 13, LIME, "end", weight=600))]
for i, n in enumerate(story.FILL[:1] + story.FILL[2:5]):
    c.append(from_shelf(t_copies + 0.45 * i, n, i, 196))
c.append(pop(t_pool, pill(108, 126, 144, 32, "buffer pool", LIME, LIME, G, 16)))
c.append(drawn("M180 160 V178", t_pool + 0.3, LIME, 2.5) + fade(t_pool + 0.7, head_d(180, 186, LIME)))
figs["DeskShelf"] = "".join(c)


# ---------- 5: hit and miss ----------
def rows_box(x, y, w, alice, bob, title=f"page {story.ALICE_PAGE}", stroke=LW, fill=P, a_col=LW, b_col=LW):
    return (rect(x, y, w, 74, fill, 8, stroke, 2)
            + txt(x + w / 2, y + 18, title, 12, MUT)
            + txt(x + 14, y + 42, "Alice", 14, a_col, "start") + txt(x + w - 14, y + 42, alice, 15, a_col, "end", True, 600)
            + txt(x + 14, y + 64, "Bob", 14, b_col, "start") + txt(x + w - 14, y + 64, bob, 15, b_col, "end", True, 600))


t_alice = T(5, "Alice's", 0.5)
t_nothold = T(5, "does not hold", 2.2)
t_fetch = T(5, "fetches", 3.0)
t_miss = T(5, "miss", 4.5)
t_bob = T(5, "Bob's", 6.0)
t_hit = T(5, "hit", 8.5)
y = 204
c = [shelf(), fade(t_alice, rect(sx(12), 24, SW, 36, "none", 5, LIME, 3)), desk_base(y)]
c.append(during(t_alice, t_bob, pill(12, 92, 108, 30, "read Alice", P, LW, LW, 13)))
c.append(from_shelf(t_fetch, 12, 0, y))
c.append(fade(t_fetch + 0.5, rows_box(124, 82, 112, S["disk_before"]["alice"], S["disk_before"]["bob"])))
c.append(during(t_nothold, t_bob, pill(250, 92, 98, 30, "miss", CORAL, CORAL, INK, 15)))
c.append(fade(t_bob, pill(12, 128, 108, 30, "read Bob", P, LW, LW, 13)))
c.append(fade(t_bob + 0.3, rect(127, 129, 106, 24, "none", 5, LIME, 2.5)))
c.append(pop(t_hit, pill(250, 128, 98, 30, "hit", LIME, LIME, G, 15)))
c.append(fade(t_hit + 0.2, rect(dx(0) - 3, y - 3, DW + 6, DH + 6, "none", 7, LIME, 3)))
c.append(caption("One fetched page serves both reads.", t_hit + 0.5, LIME, 284))
figs["HitMiss"] = "".join(c)

# ---------- 6: evict the least recently used ----------
t_full = T(6, "eight places", 1.2)
t_need = T(6, "Page thirty one", 3.0)
t_rule = T(6, "textbook rule", 5.0)
t_oldest = T(6, "page forty one", 8.0)
t_drop = T(6, "dropped", 10.5)
slots = S["slot_order"]
full = S["full"]
vslot = slots.index(S["evicted"])
y = 176
c = [desk_base(y, "desk: all eight places taken")]
for i, n in enumerate(slots):
    if i == vslot:
        c.append(out(t_drop, desk_page(i, y, n)))
    else:
        c.append(desk_page(i, y, n))
c.append(during(t_oldest, t_drop, rect(dx(vslot) - 3, y - 3, DW + 6, DH + 6, "none", 7, CORAL, 3)))
c.append(during(t_need, t_drop + 0.6, pill(132, 16, 96, 34, f"need {story.NEW_PAGE}", P, CORAL, LW, 15)))
c.append(from_shelf(t_drop + 0.6, story.NEW_PAGE, vslot, y, 16, LIME))
# order of use, oldest first
c.append(fade(t_rule, txt(DX0, 82, "order of last use", 12, MUT, "start")
              + txt(DX0, 132, "oldest", 12, CORAL, "start", weight=600) + txt(360 - DX0, 132, "newest", 12, LIME, "end", weight=600)))
for i, n in enumerate(full):
    chip = sheet(dx(i), 90, DW, 26, n, P, LW, MID, 13)
    if i == 0:
        c.append(fade(t_rule + 0.1, out(t_drop, chip)))
        c.append(during(t_oldest, t_drop, sheet(dx(0), 90, DW, 26, n, CORAL, INK, None, 13)))
    else:
        c.append(fade(t_rule + 0.1 * i, g("move", t_drop + 0.5, sheet(dx(i - 1), 90, DW, 26, n, P, LW, MID, 13), f";--dx:{DW + DG}px")))
c.append(fade(t_drop + 1.0, sheet(dx(7), 90, DW, 26, story.NEW_PAGE, LIME, G, None, 13)))
c.append(caption("Unchanged page: just drop it.", t_drop, LIME, 274))
figs["EvictOldest"] = "".join(c)

# ---------- 7: the desk starts bare ----------
t_reads = T(7, "reads state", 1.0)
t_before = T(7, "Before the reboot", 3.5)
t_empty = T(7, "Now most", 6.0)
t_walk = T(7, "walk to the shelf", 7.5)
t_toy = T(7, "bigger toy", 9.0)
t_17 = T(7, "seventeen", 13.0)
y = 122
c = [shelf(22, f"shelf: {stats.PAGES:,} pages (toy)"), desk_base(y, f"desk: {stats.POOL:,} places ({story.SLOTS} drawn)")]
c.append(fade(t_reads, txt(344, y - 8, "N1 runs a block", 12, LW, "end", weight=600)))
for i, n in enumerate(slots):
    c.append(during(t_before, t_empty, desk_page(i, y, n)))
for i, n in enumerate(story.FILL[:1] + story.FILL[2:6]):
    c.append(from_shelf(t_walk + 0.35 * i, n, i, y, 24, CORAL))
BAR = 11
c.append(fade(t_17, txt(16, 210, "first block", 13, MUT, "start")
              + rect(100, 198, MS[0] * BAR, 18, CORAL, 4) + txt(106 + MS[0] * BAR, 212, f"{MS[0]:.0f} ms", 13, CORAL, "start", weight=600)))
c.append(fade(t_17 + 1.0, txt(16, 238, "warm block", 13, MUT, "start")
              + rect(100, 226, WARM_MS * BAR, 18, LIME, 4) + txt(106 + WARM_MS * BAR, 240, f"{WARM_MS:.0f} ms", 13, LIME, "start", weight=600)))
c.append(fade(t_toy, txt(180, 272, f"made up: a disk read costs {stats.MISS_US // stats.HIT_US} memory reads", 12, MUT)))
figs["BareDesk"] = "".join(c)

# ---------- 8: hot and cold ----------
t_hot = T(8, "five hundred", 2.0)
t_nine = T(8, "nine reads", 4.0)
t_almost = T(8, "almost every", 6.0)
t_old = T(8, "old account", 8.0)
t_five = T(8, "five times", 9.5)
t_tree = T(8, "top pages", 13.0)
c = [fade(t_hot, rect(12, 30, 150, 84, P, 10, LIME, 2) + txt(87, 52, f"{stats.HOT} hot pages", 14, LIME, weight=600)
          + txt(87, 72, "popular contracts", 12, MUT)),
     fade(t_hot + 0.4, rect(198, 30, 150, 84, P, 10, MID, 2) + txt(273, 52, f"{stats.PAGES - stats.HOT:,} others", 14, LW, weight=600)
          + txt(273, 72, "old accounts", 12, MUT)),
     fade(t_nine, txt(87, 100, f"{round(stats.HOT_SHARE * 10)} reads in 10", 14, LW, weight=600)),
     fade(t_nine + 0.3, txt(273, 100, f"{10 - round(stats.HOT_SHARE * 10)} read in 10", 14, MUT))]


def meter(x, y, share, color, d):
    w = 150
    return (fade(d, rect(x, y, w, 20, P, 5, MID, 1.5) + g("grow", d, rect(x, y, w * share, 20, color, 5))
                 + txt(x + w / 2, y + 44, f"hit share {share * 100:.0f}%", 14, color, weight=600)))


c.append(meter(12, 132, HOT_HIT, LIME, t_almost))
c.append(meter(198, 132, OLD_HIT, CORAL, t_five))
# the top of the B-tree
c.append(fade(t_tree, pill(152, 208, 56, 24, "root", LIME, LIME, G, 12)
              + line(164, 236, 122, 249, MUT) + line(196, 236, 238, 249, MUT)
              + pill(82, 250, 56, 22, "inner", LIME, LIME, G, 12) + pill(222, 250, 56, 22, "inner", LIME, LIME, G, 12)
              + txt(60, 224, "B-tree top:", 12, MUT) + txt(304, 224, "stays hot", 12, LIME, weight=600)))
figs["HotPages"] = "".join(c)

# ---------- 9: warm-up walk ----------
t1 = T(9, "Block one", 0.5)
t1b = T(9, "seventeen milliseconds", 3.0)
t5 = T(9, "By block five", 6.0)
t20 = T(9, "By block twenty", 9.0)
t_nobody = T(9, "Nobody", 12.0)
c = [txt(80, 30, "hit share", 13, MUT, "start"), txt(346, 30, "read time", 13, MUT, "end")]
for i, (blk, d) in enumerate(((1, t1), (5, t5), (20, t20))):
    y = 46 + i * 58
    share, ms = RUN[blk - 1]
    col = CORAL if share < 0.5 else LIME
    c.append(fade(d, txt(14, y + 22, f"block {blk}", 14, LW, "start", weight=600)
                  + rect(80, y + 6, 190, 24, P, 5, MID, 1.5)
                  + g("grow", d + 0.2, rect(80, y + 6, 190 * share, 24, col, 5))
                  + txt(80 + max(190 * share, 30) + 6 if share < 0.6 else 80 + 190 * share - 6, y + 23,
                        f"{share * 100:.0f}%", 13, LW if share < 0.6 else G, "start" if share < 0.6 else "end", weight=600)))
    c.append(fade(d if i else t1b, txt(346, y + 23, f"{ms:.0f} ms" if ms >= 4 else f"{ms:.1f} ms", 15, col, "end", True, 600)))
# the desk filling: the share of its places holding a page after each of those blocks
filled = [round(16 * stats.fill_after(n)) for n in (1, 5, 20)]
for i in range(16):
    c.append(rect(20 + i * 20, 232, 16, 24, "none", 3, MID, 1.5, True))
    if i < filled[-1]:
        step = 0 if i < filled[0] else (1 if i < filled[1] else 2)
        d = (t1 + 0.5, t5 + 0.2, t20 + 0.2)[step] + 0.06 * (i - ([0] + filled)[step])
        c.append(pop(d, rect(20 + i * 20, 232, 16, 24, LIME, 3)))
c.append(txt(180, 224, "desk places filled", 12, MUT))
c.append(caption("No code changed. The desk filled.", t_nobody, LIME, 284))
figs["WarmWalk"] = "".join(c)

# ---------- 10: dirty page written back ----------
t_pay = T(10, "Alice pays", 0.4)
t_change = T(10, "changes page", 2.0)
t_dirty = T(10, "dirty", 5.0)
t_later = T(10, "becomes the oldest", 8.0)
t_write = T(10, "written to the shelf", 10.5)
t_reuse = T(10, "reused", 9.8)
t_log = T(10, "log", 14.0)
a0, b0 = S["disk_before"]["alice"], S["disk_before"]["bob"]
a1, b1 = S["desk_after"]["alice"], S["desk_after"]["bob"]
BX, BW_ = 100, 140
PAID = a0 - a1
t_reuse = max(t_write + 1.4, t_reuse)
c = [txt(14, 28, "shelf: disk", 12, MUT, "start"), txt(14, 164, "desk: memory", 12, MUT, "start")]
c.append(out(t_write + 0.5, rows_box(BX, 30, BW_, a0, b0, f"page {story.ALICE_PAGE}", MID)))
c.append(fade(t_write + 0.7, rows_box(BX, 30, BW_, a1, b1, f"page {story.ALICE_PAGE}", LIME, P, LIME, LIME)))
desk_old = rows_box(BX, 166, BW_, a0, b0)
desk_new = rows_box(BX, 166, BW_, a1, b1, f"page {story.ALICE_PAGE}", CORAL, P, CORAL, CORAL)
desk_clean = rows_box(BX, 166, BW_, a1, b1, f"page {story.ALICE_PAGE}", LIME, P, LIME, LIME)
c.append(out(t_change, desk_old))
c.append(during(t_change + 0.25, t_write + 0.7, desk_new))
c.append(during(t_write + 0.95, t_reuse, desk_clean))
c.append(during(t_pay, t_write, txt(58, 210, "Alice pays", 13, LW) + txt(58, 228, f"Bob {PAID}", 13, LW)))
c.append(during(t_dirty, t_write + 0.7, pill(252, 188, 86, 30, "dirty", CORAL, CORAL, INK, 14)))
c.append(during(t_dirty + 0.3, t_write, txt(296, 66, "old copy", 13, CORAL, weight=600)))
c.append(during(t_later, t_reuse, txt(296, 240, "oldest now", 13, CORAL, weight=600)))
c.append(during(t_write, t_reuse + 0.3, drawn("M250 164 V110", t_write, LIME, 3) + fade(t_write + 0.4, head_u(250, 102, LIME))
                + fade(t_write + 0.2, txt(296, 138, "write first", 13, LIME, weight=600))))
c.append(fade(t_reuse + 0.25, rect(BX, 166, BW_, 74, P, 8, LIME, 2) + txt(180, 200, f"page {story.LAST_PAGE}", 17, LW, weight=600)
              + txt(180, 222, "slot reused", 12, MUT)))
c.append(caption("A dirty page goes to disk first.", t_write + 0.6, LIME, 276))
figs["DirtyWrite"] = "".join(c)

# ---------- 11: the clock hand ----------
t_count = T(11, "use count", 3.0)
t_hand = T(11, "clock hand", 5.0)
t_lower = T(11, "lowering", 7.0)
t_takes = T(11, "takes the first", 9.0)
t_pebble = T(11, "Pebble", 12.0)
CX, CY, R = 180, 130, 92


def spot(i, r=R):
    a = -math.pi / 2 + i * math.pi / 4
    return CX + r * math.cos(a), CY + r * math.sin(a)


counts0 = story.CLOCK_COUNTS
step_at = [t_lower + 0.75 * k for k in range(len(STEPS))]
victim_at = max(t_takes + 0.3, step_at[-1] + 0.9)
c = []
for i in range(8):
    x, y = spot(i)
    c.append(rect(x - 17, y - 20, 34, 40, LW, 5))
    before = txt(x, y + 6, counts0[i], 18, G, code=True, weight=600)
    if i in [h for h, _, _ in STEPS]:
        k = [h for h, _, _ in STEPS].index(i)
        c.append(fade(t_count + 0.06 * i, swap(step_at[k], before, txt(x, y + 6, STEPS[k][2], 18, G, code=True, weight=600))))
    else:
        c.append(fade(t_count + 0.06 * i, before))
    if i == VICTIM:
        c.append(pop(victim_at, rect(x - 17, y - 20, 34, 40, CORAL, 5) + txt(x, y + 6, "0", 18, INK, code=True, weight=600)))


def hand(i):
    x, y = spot(i, R - 30)
    ex, ey = spot(i, R - 24)
    a = -math.pi / 2 + i * math.pi / 4
    tip = f"M{ex:.1f} {ey:.1f} L{ex - 11 * math.cos(a - 0.5):.1f} {ey - 11 * math.sin(a - 0.5):.1f} L{ex - 11 * math.cos(a + 0.5):.1f} {ey - 11 * math.sin(a + 0.5):.1f} Z"
    return line(CX, CY, x, y, LIME, 4) + f'<path d="{tip}" fill="{LIME}"/>'


c.append(f'<circle cx="{CX}" cy="{CY}" r="6" fill="{LIME}"/>')
times = [t_hand] + step_at[1:] + [victim_at - 0.1]
for k, i in enumerate([h for h, _, _ in STEPS] + [VICTIM]):
    start = times[0] if k == 0 else step_at[k - 1] + 0.45
    if k < len(STEPS):
        c.append(during(start, step_at[k] + 0.45, hand(i)))
    else:
        c.append(fade(start, hand(i)))
c.append(fade(t_count, txt(14, 28, "use count", 13, MUT, "start")))
c.append(fade(victim_at + 0.2, txt(346, 232, "evict", 14, CORAL, "end", weight=600)))
c.append(fade(t_pebble, pill(70, 250, 220, 28, "Pebble: Clock-Pro", P, LW, LW, 13)))
figs["ClockHand"] = "".join(c)

# ---------- 12: desk size ----------
t_250 = T(12, "two hundred fifty", 3.0)
t_500 = T(12, "five hundred", 5.5)
t_1000 = T(12, "a thousand", 7.0)
t_2000 = T(12, "two thousand", 9.0)
t_once = T(12, "Once the hot", 12.0)
base = 228
c = [txt(16, 24, "hit share by desk size (toy)", 13, MUT, "start"), line(20, base, 340, base, MID)]
for i, (size, d) in enumerate(zip(stats.SIZES, (t_250, t_500, t_1000, t_2000))):
    share = SWEEP[size][0]
    x = 36 + i * 80
    h = 170 * share
    col = LIME if share > 0.85 else CORAL
    c.append(fade(d, rect(x, base - h, 48, h, col, 5) + txt(x + 24, base - h - 8, f"{share * 100:.0f}%", 15, col, weight=600)))
    c.append(txt(x + 24, base + 18, f"{size:,}", 13, LW, code=True))
c.append(txt(180, base + 36, "places on the desk", 12, MUT))
c.append(caption(f"Hot set: {stats.HOT} pages. Then it flattens.", t_once, LIME, 290))
figs["DeskSize"] = "".join(c)

# ---------- 13: two caches ----------
t_linux = T(13, "Linux keeps", 0.5)
t_twice = T(13, "twice", 4.5)
t_docs = T(13, "docs doubt", 7.0)
t_mdbx = T(13, "MDBX", 10.0)
t_restart = T(13, "database restart", 13.0)
LY = (24, 108, 204)


def layer(y, title, col, sub=""):
    return (rect(12, y, 336, 62, P, 10, col, 2) + txt(24, y + 20, title, 13, col, "start", weight=600)
            + (txt(336, y + 20, sub, 12, MUT, "end") if sub else ""))


c = [layer(LY[0], "database: buffer pool", LW), fade(t_linux, layer(LY[1], "Linux: page cache", LIME)),
     layer(LY[2], "disk", MUT)]
c.append(sheet(156, LY[2] + 22, 48, 32, story.ALICE_PAGE, P, LW, MID))
c.append(fade(t_linux + 0.5, fly(t_linux + 0.5, 0, LY[2] - LY[1], sheet(156, LY[1] + 26, 48, 30, story.ALICE_PAGE, LIME, G))))
c.append(out(t_restart + 0.3, fade(t_twice, fly(t_twice, 0, LY[1] - LY[0], sheet(156, LY[0] + 26, 48, 30, story.ALICE_PAGE)))))
c.append(during(t_twice, t_mdbx, txt(276, LY[1] - 8, f"page {story.ALICE_PAGE}, twice", 13, CORAL, weight=600)))
c.append(during(t_docs, t_mdbx, txt(336, LY[0] + 40, "above 40% of RAM:", 12, MUT, "end")
                + txt(336, LY[0] + 55, "unlikely to help", 12, MUT, "end")))
c.append(during(t_mdbx, t_restart, pill(216, LY[0] + 28, 122, 28, "MDBX skips this", P, CORAL, LW, 12)
                + drawn(f"M238 {LY[0] + 62} V{LY[1] + 24}", t_mdbx + 0.3, LIME, 3) + fade(t_mdbx + 0.7, head_d(238, LY[1] + 32, LIME))
                + fade(t_mdbx + 0.4, txt(250, LY[1] + 46, "mapped file", 12, LW, "start"))))
c.append(fade(t_restart, txt(24, LY[0] + 46, "database restarts: empty", 13, CORAL, "start", weight=600)))
c.append(fade(t_restart + 0.6, txt(336, LY[1] + 46, "may stay warm", 13, LIME, "end", weight=600)))
figs["TwoCaches"] = "".join(c)

# ---------- 14: warm before serving ----------
t_record = T(14, "records which pages", 1.5)
t_reload = T(14, "reloads them", 4.0)
t_tenth = T(14, "a tenth of a second", 7.0)
t_block = T(14, "block one is", 9.0)
y = 118
saved = S["slot_order"]
c = [txt(14, 24, "saved list of pages", 12, MUT, "start")]
for i, n in enumerate(saved):
    c.append(fade(t_record + 0.12 * i, sheet(dx(i), 32, DW, 26, n, P, LIME, LIME, 13)))
c.append(desk_base(y, "desk after a restart"))
for i, n in enumerate(saved):
    d = t_reload + 0.22 * i
    c.append(fly(d, 0, 32 - y, desk_page(i, y, n, LIME)))
BAR = 10
c.append(fade(t_tenth, txt(344, y - 8, f"reload: {RELOAD_MS / 1000:.1f} s first", 12, LW, "end", weight=600)))
c.append(fade(t_block, txt(16, 208, "cold block 1", 13, MUT, "start")
              + rect(120, 196, MS[0] * BAR, 18, CORAL, 4) + txt(126 + MS[0] * BAR, 210, f"{MS[0]:.0f} ms", 13, CORAL, "start", weight=600)))
c.append(fade(t_block + 0.8, txt(16, 236, "after reload", 13, MUT, "start")
              + rect(120, 224, FIRST[1] * BAR, 18, LIME, 4) + txt(126 + FIRST[1] * BAR, 238, f"{FIRST[1]:.1f} ms", 13, LIME, "start", weight=600)))
c.append(caption("Pay for the reads before serving.", t_block + 1.3, LIME, 278))
figs["Prewarm"] = "".join(c)

# ---------- 15 and 16: the big scan ----------
HOT6 = sorted(story.slot_order(story.FILL))[:6]
COLD2 = stats.ring_victims(2)                       # what a warm pool would give up first
DESK8 = HOT6 + COLD2
SCAN_PAGES = [stats.HOT + 1 + i for i in range(8)]  # pages outside the hot set


def old_page(slot, y, n):
    """A desk page nobody has used for a while: pale, unlike the hot ones."""
    return desk_page(slot, y, n, P, LW, MUT)


def scan_bar(y, before, after, t_before, t_after, col):
    w = 200
    return (fade(t_before, txt(14, y + 14, "next block hits", 13, MUT, "start"))
            + fade(t_before, rect(130, y, w, 20, P, 5, MID, 1.5))
            + during(t_before, t_after, rect(130, y, w * before, 20, LIME, 5) + txt(124 + w * before, y + 15, f"{before * 100:.0f}%", 13, G, "end", weight=600))
            + fade(t_after, rect(130, y, w * after, 20, col, 5)
                   + txt(136 + w * after if after < 0.5 else 124 + w * after, y + 15, f"{after * 100:.0f}%", 13,
                         col if after < 0.5 else G, "start" if after < 0.5 else "end", weight=600)))


t_report = T(15, "report reads", 0.5)
t_push = T(15, "pushes", 4.5)
t_fall = T(15, "fall from", 8.0)
t_sixteen = T(15, "sixteen", 9.5)
y = 122
c = [shelf(22, "report: read every page once")]
c.append(drawn(f"M{SX0} 74 H{360 - SX0}", t_report, CORAL, 4))
c.append(desk_base(y, "desk, plain least recently used"))
for i, n in enumerate(DESK8):
    d = t_push + 0.32 * i
    c.append(out(d, desk_page(i, y, n, LIME) if i < len(HOT6) else old_page(i, y, n)))
    c.append(fade(d + 0.2, fly(d + 0.2, 0, -50, desk_page(i, y, SCAN_PAGES[i], MID, LW))))
c.append(scan_bar(212, SCAN["before"][0], SCAN["plain"][0], t_fall, t_sixteen, CORAL))
c.append(caption("The hot pages are gone.", t_sixteen + 0.4, CORAL, 272))
figs["ScanFlood"] = "".join(c)

t_ring = T(16, "small ring", 2.0)
t_toy = T(16, "thirty two", 5.0)
t_stay = T(16, "stay on the desk", 7.5)
t_next = T(16, "next block", 9.0)
RING_SLOTS = (6, 7)
c = [shelf(22, "report: read every page once")]
c.append(drawn(f"M{SX0} 74 H{360 - SX0}", 0.6, CORAL, 4))
c.append(desk_base(y, "desk, scan kept to a ring"))
for i, n in enumerate(HOT6):
    c.append(desk_page(i, y, n, LIME))
for i in RING_SLOTS:
    c.append(during(0.1, t_ring, old_page(i, y, DESK8[i])))
    c.append(fade(t_ring, rect(dx(i) - 3, y - 3, DW + 6, DH + 6, "none", 7, CORAL, 3)))
for k, n in enumerate(SCAN_PAGES):
    slot = RING_SLOTS[k % 2]
    start = t_ring + 0.3 + 0.55 * k
    page = desk_page(slot, y, n, MID, LW)
    c.append(during(start, start + 1.1, page) if k < len(SCAN_PAGES) - 2 else fade(start, page))
c.append(fade(t_ring + 0.4, txt(dx(6) + DW + 2, y + DH + 26, "ring", 13, CORAL, weight=600)))
c.append(fade(t_toy, txt(DX0, y + DH + 26, f"toy: ring of {stats.RING} of {stats.POOL:,} places", 12, MUT, "start")))
c.append(fade(t_stay, txt(DX0, y + DH + 46, f"all {SCAN['hot_after']} hot pages stay", 13, LIME, "start", weight=600)))
c.append(scan_bar(228, SCAN["before"][0], SCAN["ring"][0], t_stay + 0.3, t_next, LIME))
c.append(caption("A scan gets a corner, not the desk.", t_next + 0.4, LIME, 280))
figs["RingScan"] = "".join(c)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures")
