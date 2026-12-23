"""Generate the db-btree-vs-lsm short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/db-btree-vs-lsm/figures.py src/components/shorts/figures/db-btree-vs-lsm
Every count comes from sims/compare.out. Animation timings come from the
narration's word timings in public/shorts/db-btree-vs-lsm/audio/manifest.json; without it, placeholders
are used.
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-btree-vs-lsm"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sim ----------
OUTPUT = open(os.path.join(HERE, "sims", "compare.out")).read()


def num(label):
    return float(re.search(re.escape(label) + r" ([\d.]+)", OUTPUT).group(1))


def n(label):
    return int(num(label))


ACCOUNTS, BLOCK, PER_PAGE, HEIGHT = n("accounts"), n("changes per block"), n("entries per page"), n("tree height")
LEAVES, LEAF_W, COW, ONE_COW = n("leaf pages"), n("btree leaf pages rewritten per block"), n("copy on write pages per block"), n("one change copies pages")
LSM_W, LSM_AMP = n("lsm pages written per block"), num("lsm entries written per change")
HIT_PLAIN, HIT_FILTER = num("lsm pages per lookup, no filters"), num("lsm pages per lookup, with filters")
ALICE_FILES = n("files that could hold Alice")
B_RANGE, L_RANGE = num("range of 100 keys, btree pages"), num("range of 100 keys, lsm pages")
B_FULL, B_SPACE, L_SPACE = n("btree leaf pages full percent"), num("btree disk per byte of data"), num("lsm disk per byte of data")
NEAR = n("neighbouring keys, leaf pages rewritten")
assert (ALICE_FILES, HEIGHT, ONE_COW) == (4, 3, 3)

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
        if words[: len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i : i + len(ph)] == ph:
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


def up(d, inner):
    return g("up", d, inner)


def out(d, inner):
    return g("out", d, inner)


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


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


def path(d, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, color, way="r"):
    d = dict(r="l-9 -6 v12 z", l="l9 -6 v12 z", d="l-6 -9 h12 z", u="l-6 9 h12 z")[way]
    return f'<path d="M{x:g} {y:g} {d}" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def bolt(x, y, s=1.0):
    """A lightning bolt whose top is near (x, y)."""
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})"><path d="M4 0 L-16 30 L-3 30 L-10 56 L18 20 L4 20 L14 0 Z" '
            f'fill="{CORAL}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def tick(x, y, color=LIME):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -12", color, 3.5)


def cross(x, y, color=CORAL):
    return path(f"M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12", color, 3.5)


# ---------- shared pictures ----------
def veil(x, y, w, h):
    """A half clear cover, for something that is no longer looked at."""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{G}" fill-opacity="0.68"/>'


def box(x, y, w, h, label, fill=P, ink=LW, stroke=None, fs=13, rx=7, dash=False, sub=None, subfill=MUT):
    s = rect(x, y, w, h, fill, rx, stroke, 2, dash)
    if sub:
        return s + txt(x + w / 2, y + h / 2 - 2, label, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, subfill)
    return s + txt(x + w / 2, y + h / 2 + 5, label, fs, ink, weight=600)


def title(x, y, s, fill=LW, fs=15, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def mini_tree(cx, y, color=LW):
    """A small three level tree centred on cx: root, two signposts, four leaves."""
    s = path(f"M{cx} {y + 16} L{cx - 36} {y + 36} M{cx} {y + 16} L{cx + 36} {y + 36}", MID, 2)
    for dx in (-36, 36):
        s += path(f"M{cx + dx} {y + 52} l-18 20 M{cx + dx} {y + 52} l18 20", MID, 2)
    s += rect(cx - 20, y, 40, 16, color, 4)
    for dx in (-36, 36):
        s += rect(cx + dx - 16, y + 36, 32, 16, color, 4)
    for dx in (-54, -18, 18, 54):
        s += rect(cx + dx - 14, y + 72, 28, 16, color, 4)
    return s


def mini_stack(cx, y, color=LW, top=LIME):
    """Memtable on top, then files that grow downwards, as in part six."""
    s = rect(cx - 34, y, 68, 16, top, 4)
    s += path(f"M{cx - 66} {y + 26} H{cx + 66}", MID, 2, True)
    for i, w in enumerate((60, 92, 128)):
        s += rect(cx - w / 2, y + 36 + 22 * i, w, 16, color, 4)
    return s


figs = {}

# 1 Cover.
figs["Cover"] = "\n".join([
    title(94, 44, "B-tree", LW, 19),
    title(266, 44, "LSM tree", LW, 19),
    up(0.2, mini_tree(94, 72)),
    up(0.6, mini_stack(266, 66)),
    pop(1.2, f'<circle cx="180" cy="116" r="20" fill="{LIME}"/>' + txt(180, 121, "or", 16, G, weight=600)),
    up(1.6, box(60, 204, 240, 46, "one node, hashed keys", LW, G, fs=15)),
    caption("which should it use?", 2.1, y=280, fs=15),
])

# 2 The puzzle: one node, two engineers.
t_node, t_reads, t_b, t_bf, t_l, t_lr, t_who = (T(2, "saves a thousand", 0.5), T(2, "answers reads", 3.0), T(2, "B tree of part two", 5.0),
                                               T(2, "few reads", 7.0), T(2, "LSM tree of part six", 8.5), T(2, "one straight run", 10.5), T(2, "Who is right", 12.0))
figs["TwoAnswers"] = "\n".join([
    box(132, 22, 96, 50, "node", LW, G, fs=17),
    fade(t_node, txt(12, 36, f"{BLOCK:,} changes", 13, LIME, "start", weight=600) + txt(12, 54, "every block", 13, MUT, "start")
         + drawn("M106 47 H126", t_node, LIME, 3) + head(130, 47, LIME)),
    fade(t_reads, txt(348, 36, "reads", 13, LW, "end", weight=600) + txt(348, 54, "all day", 13, MUT, "end")
         + path("M232 47 H290", LW, 3) + head(232, 47, LW, "l")),
    path("M180 90 V250", MID, 2, True),
    up(t_b, title(90, 108, "B-tree") + mini_tree(90, 122)),
    fade(t_bf, txt(90, 236, "a few reads", 13, LIME, weight=600)),
    up(t_l, title(270, 108, "LSM tree") + mini_stack(270, 122)),
    fade(t_lr, txt(270, 236, "one straight run", 13, LIME, weight=600)),
    pop(t_who, rect(104, 252, 152, 34, P, 10, LW) + txt(180, 274, "who is right?", 15, LW, weight=600)),
])

# 4 Update in place, or add a copy.
t_shelf, t_bob, t_btree, t_rewrite, t_home, t_lsm, t_leave, t_copy, t_places = (
    T(4, "shelf of pages", 0.5), T(4, "balance changes", 2.5), T(4, "classic B tree", 4.0), T(4, "rewrites it", 6.0), T(4, "one home", 7.5),
    T(4, "LSM tree", 9.0), T(4, "leaves old pages", 10.0), T(4, "newer copy", 11.5), T(4, "several places", 13.0))


def shelf(y, bob):
    s = ""
    for i, lab in enumerate(("Alice 7", bob, "Carol 4", "Dave 2")):
        x = 16 + 84 * i
        s += box(x, y, 76, 40, lab or "", P, LW, MID)
    return s


figs["UpdateOrCopy"] = "\n".join([
    title(16, 26, "B-tree: rewrite", LW, 15, "start"),
    shelf(38, ""),
    out(t_rewrite, txt(138, 63, "Bob 8", 13, LW, weight=600)),
    fade(t_rewrite + 0.3, box(100, 38, 76, 40, "Bob 3", LIME, G)),
    fade(t_btree, out(t_rewrite, rect(98, 36, 80, 44, "none", 9, LW, 3))),
    fade(t_home, txt(138, 100, "one home", 14, LIME, weight=600)),
    path("M12 118 H348", MID, 2, True),
    title(16, 144, "LSM tree: add a copy", LW, 15, "start"),
    shelf(216, "Bob 8"),
    fade(t_leave, rect(98, 214, 80, 44, "none", 9, MUT, 2, True) + txt(138, 276, "old page stays", 13, MUT)),
    fade(t_copy, drawn("M138 214 V198", t_copy, LIME, 3) + head(138, 193, LIME, "u")),
    pop(t_copy + 0.3, box(100, 152, 76, 40, "Bob 3", LIME, G) + txt(90, 177, "newer copy", 13, LIME, "end", weight=600)),
    fade(t_places, box(268, 158, 76, 34, "read Bob", P, CORAL, CORAL, 13)
         + drawn("M266 172 H182", t_places, CORAL, 2.5) + head(178, 172, CORAL, "l")
         + drawn("M306 194 C306 214 230 204 180 228", t_places + 0.4, CORAL, 2.5)
         + txt(306, 150, "two places", 13, CORAL, weight=600)),
])

# 5 The three bills.
t_bills, t_read, t_write, t_space, t_rum, t_push, t_floor, t_conj, t_b, t_l = (
    T(5, "three bills", 0.8), T(5, "Extra reading", 2.0), T(5, "extra writing", 3.0), T(5, "extra space", 4.0), T(5, "RUM conjecture", 6.0),
    T(5, "Push two", 8.0), T(5, "has a floor", 10.0), T(5, "not a proof", 12.0), T(5, "B tree leans", 13.5), T(5, "LSM tree leans", 16.0))
R, W, S, C = (180, 66), (62, 222), (298, 222), (180, 170)


def corner(p, name, sub, fill=P, ink=LW, stroke=LW):
    return rect(p[0] - 46, p[1] - 22, 92, 44, fill, 10, stroke, 2) + txt(p[0], p[1] - 2, name, 14, ink, weight=600) + txt(p[0], p[1] + 15, sub, 12, ink)


def dot(x, y, name, fill):
    return f'<circle cx="{x}" cy="{y}" r="9" fill="{fill}" stroke="{G}" stroke-width="2"/>' + txt(x, y + 24, name, 13, fill, weight=600)


figs["ThreeBills"] = "\n".join([
    path(f"M{R[0]} {R[1]} L{W[0]} {W[1]} L{S[0]} {S[1]} Z", MID, 3),
    fade(t_bills, txt(180, 24, "three bills", 15, MUT, weight=600)),
    up(t_read, corner(R, "read", "extra reading")),
    up(t_write, corner(W, "update", "extra writing")),
    up(t_space, corner(S, "memory", "extra space")),
    fade(t_rum, txt(322, 36, "R U M", 16, LIME, weight=600) + txt(322, 54, "conjecture", 12, LIME)),
    fade(t_push, out(t_b, corner(R, "read", "pushed down", LIME, G, LIME) + corner(W, "update", "pushed down", LIME, G, LIME))),
    fade(t_floor, out(t_b, corner(S, "memory", "has a floor", CORAL, INK, CORAL))),
    fade(t_conj, txt(180, 266, "a conjecture, not a proof", 13, MUT)),
    fade(t_b, move(t_b, C[0] - 180, C[1] - 120, dot(180, 120, "B-tree", LW))),
    fade(t_l, move(t_l, C[0] - 124, C[1] - 192, dot(124, 192, "LSM", LIME))),
])

# 6 Hashed keys.
t_tree, t_hash, t_bob, t_far, t_block = (T(6, "files every account", 1.0), T(6, "hash of its address", 2.5), T(6, "Alice and Bob", 6.0),
                                         T(6, "land far apart", 8.0), T(6, "changes arrive", 9.5))
t_flat = T(6, "flat copy", 17.0)
PEOPLE = (("Alice", "e4", 290), ("Bob", "17", 62), ("Carol", "8b", 178))
list_items, hashed = [], []
for i, (name, h, x) in enumerate(PEOPLE):
    y = 24 + 34 * i
    list_items.append(box(22, y, 80, 28, name, LW, G))
    hashed.append(fade(t_hash + 0.25 * i, drawn(f"M108 {y + 14} H190", t_hash + 0.25 * i, MUT, 2) + txt(148, y + 10, "hash", 12, MUT)
                       + box(196, y, 46, 28, h, P, LIME, MID)))
    hashed.append(fade(t_far - 0.3 + 0.3 * i, move(t_far + 0.3 * i, 196 - (x - 27), y - 172, box(x - 27, 172, 54, 30, name, LIME, G) + path(f"M{x} 204 V212", LIME, 3))))
rng = random.Random(7)
drops = [2 + int(3.75 * i + rng.random() * 3) for i in range(16)]    # spread over the whole store
rng.shuffle(drops)
ticks = "".join(pop(t_block + 0.12 * i, rect(16 + 5.2 * c, 214, 5, 22, CORAL, 2)) for i, c in enumerate(drops))
figs["HashedKeys"] = "\n".join([
    "".join(list_items),
    pop(t_flat, rect(252, 82, 100, 52, P, 9, LW) + txt(302, 104, "flat copy", 13, LW, weight=600) + txt(302, 122, "for reads", 12, MUT)),
    fade(t_tree, txt(300, 44, "neighbours", 13, MUT) + txt(300, 60, "in a list", 13, MUT)),
    "".join(hashed),
    rect(16, 214, 328, 22, P, 6, MID),
    txt(180, 256, "the whole store, in key order", 13, MUT),
    ticks,
    caption("a block's changes scatter", t_block + 1.5, y=284),
])

# 7 The B tree rewrites many pages. 96 of the leaf pages, lit in the sim's proportion.
t_toy, t_blk, t_re, t_single, t_disk = (T(7, "two hundred thousand", 0.5), T(7, "One block changes", 4.0), T(7, "has to rewrite", 6.0),
                                       T(7, "single change", 10.0), T(7, "all over the disk", 12.0))
LIT = round(96 * LEAF_W / LEAVES)
assert LIT == 28
lit = random.Random(7).sample(range(96), LIT)


def cell_xy(i):
    return 20 + 20 * (i % 16), 56 + 24 * (i // 16)


def grid():
    return "".join(rect(*cell_xy(i), 17, 20, P, 3, MID, 1.5) for i in range(96))


def lights(cells, start, step, fill=CORAL):
    return "".join(pop(start + step * k, rect(*cell_xy(i), 17, 20, fill, 3)) for k, i in enumerate(cells))


figs["PageRewrites"] = "\n".join([
    fade(t_toy, txt(180, 24, f"{ACCOUNTS:,} accounts, {PER_PAGE} to a page (toy)", 14, LW, weight=600)),
    fade(t_toy + 0.5, txt(180, 44, f"a slice: 96 of its {LEAVES:,} leaf pages", 12, MUT)),
    grid(),
    fade(t_blk, txt(180, 220, f"one block: {BLOCK:,} changes", 14, LW, weight=600)),
    lights(lit, t_re, 0.1),
    pop(t_re + 1.2, rect(46, 234, 268, 36, P, 10, CORAL) + txt(180, 257, f"{LEAF_W} pages rewritten", 17, CORAL, weight=600)),
    fade(t_single, txt(180, 290, "most for one changed balance", 13, LIME, weight=600)),
])

# 8 The LSM tree writes far less.
t_log, t_mem, t_file, t_merge, t_again, t_count, t_seventh, t_dwarf = (
    T(8, "in a log", 1.5), T(8, "in memory", 2.5), T(8, "sorted file", 4.5), T(8, "Merging", 6.0), T(8, "again later", 7.0),
    T(8, "Count it all", 9.0), T(8, "a seventh", 12.0), T(8, "dwarfs", 14.0))
BAR = 230 / LEAF_W
figs["SortedWrites"] = "\n".join([
    box(108, 10, 144, 30, f"{BLOCK:,} changes", LW, G),
    fade(t_log, drawn("M140 42 L96 58", t_log, LW, 2.5) + box(32, 60, 128, 32, "log, on disk", P, LW, MID)),
    fade(t_mem, drawn("M220 42 L264 58", t_mem, LW, 2.5) + box(200, 60, 128, 32, "memtable", P, LW, LW)),
    fade(t_file, drawn("M264 94 V106", t_file, LIME, 3) + head(264, 112, LIME, "d") + box(200, 114, 128, 26, "sorted file", LIME, G)),
    fade(t_merge, drawn("M200 127 H180 V150", t_merge, LIME, 3) + head(180, 156, LIME, "d") + box(72, 158, 216, 26, "merged into a level", MID, LW)),
    fade(t_again, txt(321, 164, "rewritten", 12, CORAL, weight=600) + txt(321, 179, "again", 12, CORAL, weight=600)
         + drawn("M330 187 A11 11 0 1 1 317 186", t_again, CORAL, 2.5) + head(321, 185, CORAL)),
    fade(t_count, txt(12, 208, "pages written per block, toy", 13, MUT, "start")),
    fade(t_count + 0.3, txt(12, 233, "B-tree", 13, LW, "start", weight=600) + g("grow", t_count + 0.3, rect(72, 220, LEAF_W * BAR, 18, CORAL, 5))
         + txt(72 + LEAF_W * BAR + 6, 234, str(LEAF_W), 13, CORAL, "start", weight=600)),
    fade(t_count + 1.0, txt(12, 263, "LSM", 13, LW, "start", weight=600) + g("grow", t_count + 1.0, rect(72, 250, LSM_W * BAR, 18, LIME, 5))
         + txt(72 + LSM_W * BAR + 6, 264, str(LSM_W), 13, LIME, "start", weight=600)),
    pop(t_seventh, txt(228, 264, "about a seventh", 14, LIME, weight=600)),
    caption("when the store dwarfs a block", t_dwarf, y=290, fs=13),
])

# 9 and 10: Alice's read. The same four files on both cards.
FILES = ("newest file", "level one", "level two", "level three")
WIDTHS = (96, 130, 170, 214)


def file_y(i):
    return 116 + 40 * i


def files(dim=()):
    s = ""
    for i, (nm, w) in enumerate(zip(FILES, WIDTHS)):
        s += box(72, file_y(i), w, 32, nm, P, LW, MID)
    return s


t_sign, t_one, t_disk, t_four, t_help, t_order, t_all, t_avg = (
    T(9, "signposts in memory", 1.0), T(9, "to one page", 4.0), T(9, "from disk", 6.0), T(9, "four files", 8.0),
    T(9, "no help", 10.5), T(9, "newest first", 11.5), T(9, "all four", 13.0), T(9, "averages", 15.0))
checks = [t_order + i * (t_all - t_order) / 3 for i in range(4)]
btree_walk = (box(16, 34, 76, 30, "root", MID, LW) + box(124, 34, 76, 30, "signpost", MID, LW) + box(248, 34, 92, 30, "leaf page", P, LW, MID)
              + path("M94 49 H120 M202 49 H244", MID, 2.5))
figs["FindAlice"] = "\n".join([
    title(16, 22, "B-tree", LW, 14, "start"),
    btree_walk,
    fade(t_sign, txt(108, 82, "in memory", 12, MUT)),
    drawn("M94 49 H120", t_one - 0.6, LIME, 3.5), drawn("M202 49 H244", t_one, LIME, 3.5),
    fade(t_disk, box(248, 34, 92, 30, "Alice", LIME, G)),
    pop(t_disk + 0.3, txt(294, 82, "1 page read", 13, LIME, weight=600)),
    path("M12 92 H348", MID, 2, True),
    title(16, 108, "LSM tree", LW, 14, "start"),
    fade(t_four, files()),
    "".join(fade(checks[i], rect(70, file_y(i) - 2, WIDTHS[i] + 4, 36, "none", 9, CORAL if i < 3 else LIME, 3)) for i in range(4)),
    "".join(pop(checks[i] + 0.3, cross(46, file_y(i) + 16)) for i in range(3)),
    pop(checks[3] + 0.3, tick(46, file_y(3) + 16)),
    "".join(fade(checks[i], txt(20, file_y(i) + 21, str(i + 1), 14, MUT, weight=600)) for i in range(4)),
    fade(t_all + 0.4, txt(348, 137, f"{ALICE_FILES} pages", 15, CORAL, "end", weight=600) + txt(348, 155, "read", 13, CORAL, "end")),
    fade(t_avg, txt(348, 188, "average", 12, MUT, "end") + txt(348, 206, f"{HIT_PLAIN:g}", 17, LW, "end", weight=600)),
])

t_part, t_ask, t_three, t_maybe, t_open, t_one_pg, t_mem, t_bill = (
    T(10, "Bloom filter", 1.5), T(10, "Ask the filter", 3.5), T(10, "definitely not", 5.5), T(10, "says maybe", 7.5),
    T(10, "is opened", 9.0), T(10, "about one page", 11.0), T(10, "live in memory", 13.0), T(10, "read bill", 15.0))


def flt(i, fill=P, ink=LW, lab="filter"):
    return box(14, file_y(i) - 34, 50, 28, lab, fill, ink, None if fill != P else LIME, 12)


def fy(i):
    return 72 + 46 * i


figs["FilterWalk"] = "\n".join([
    title(16, 30, "filters: in memory", LW, 13, "start"),
    title(348, 30, "files: on disk", LW, 13, "end"),
    path("M84 40 V250", MID, 2, True),
    "".join(box(96, fy(i), WIDTHS[i], 34, FILES[i], P, LW, MID) for i in range(4)),
    "".join(fade(t_part + 0.15 * i, out(t_three + 0.35 * i if i < 3 else t_maybe, box(14, fy(i), 58, 34, "filter", P, LW, LIME))) for i in range(4)),
    "".join(fade(t_ask + 0.3 * i, path(f"M72 {fy(i) + 17} H96", LW, 2)) for i in range(4)),
    "".join(fade(t_three + 0.35 * i + 0.3, box(14, fy(i), 58, 34, "no", CORAL, INK)) for i in range(3)),
    "".join(fade(t_three + 0.35 * i + 0.2, veil(96, fy(i), WIDTHS[i], 34)) for i in range(3)),
    fade(t_maybe + 0.3, box(14, fy(3), 58, 34, "maybe", LIME, G)),
    fade(t_open, box(96, fy(3), WIDTHS[3], 34, "open: Alice", LIME, G)),
    pop(t_one_pg, txt(316, 89, "1 page", 15, LIME, weight=600)),
    fade(t_one_pg + 0.3, txt(316, 108, f"average {HIT_FILTER:g}", 12, MUT)),
    fade(t_mem, rect(10, 68, 66, 176, "none", 10, CORAL, 3)),
    pop(t_bill, rect(36, 256, 288, 32, P, 10, CORAL) + txt(180, 277, "read bill → space bill", 15, CORAL, weight=600)),
])

# 11 Ranges.
t_exact, t_range, t_hundred, t_walk, t_side, t_lsm, t_merge, t_five = (
    T(11, "one exact key", 0.8), T(11, "with a range", 2.5), T(11, "hundred keys", 4.5), T(11, "walks two", 6.0),
    T(11, "side by side", 7.5), T(11, "LSM tree reads", 9.0), T(11, "merges them", 11.0), T(11, "five pages", 12.5))
RX, RW = 184, 70  # the asked range, the same stretch of key order everywhere
leaves_ = "".join(box(20 + 66 * i, 62, 60, 30, "leaf", P, MUT, MID, 12) for i in range(5))
arrows_ = "".join(path(f"M{80 + 66 * i} 77 h6", MUT, 2) for i in range(4))
rows_ = "".join(rect(20, 150 + 30 * i, 320, 22, P, 6, MID) + txt(24, 166 + 30 * i, nm, 12, MUT, "start") for i, nm in enumerate(FILES))
figs["RangeRead"] = "\n".join([
    fade(t_exact, txt(180, 20, "a filter answers for one exact key", 13, MUT)),
    fade(t_hundred, rect(RX, 34, RW, 16, LW, 4) + txt(RX + RW / 2, 46, "100 keys", 12, G, weight=600)),
    title(20, 46, "B-tree", LW, 14, "start"),
    leaves_, arrows_,
    fade(t_walk, box(152, 62, 60, 30, "leaf", LIME, G, fs=12)),
    fade(t_side, box(218, 62, 60, 30, "leaf", LIME, G, fs=12) + drawn("M212 77 h6", t_side, LIME, 3)),
    fade(t_side + 0.5, txt(348, 112, f"{B_RANGE:g} pages", 14, LIME, "end", weight=600)),
    title(20, 138, "LSM tree", LW, 14, "start"),
    rows_,
    "".join(pop(t_lsm + 0.35 * i, rect(RX, 150 + 30 * i, RW, 22, CORAL, 5)) for i in range(4)),
    fade(t_merge, "".join(path(f"M{RX + RW + 2} {161 + 30 * i} L272 206", CORAL, 2) for i in range(4))
         + box(272, 190, 68, 32, "merge", CORAL, INK)),
    fade(t_five, txt(180, 286, f"{L_RANGE:g} pages against {B_RANGE:g}, average, toy", 14, CORAL, weight=600)),
])

# 12 Space.
t_split, t_full, t_bytes, t_lsm, t_fb, t_other = (T(12, "Random inserts split", 0.5), T(12, "sixty nine percent", 3.0), T(12, "one point four four", 5.5),
                                                 T(12, "leveled LSM", 8.0), T(12, "Facebook engineers", 11.0), T(12, "Other ways", 14.0))
pages_ = ""
for i, frac in enumerate((0.62, 0.78, 0.55, 0.86, B_FULL / 100)):
    x = 24 + 64 * i
    pages_ += rect(x, 36, 54, 70, P, 6, MID) + up(t_split + 0.2 * i, rect(x + 4, 102 - 62 * frac, 46, 62 * frac, LW, 4))
UNIT = 130


def disk_bar(y, name, val, fill, t):
    return (txt(12, y + 15, name, 13, LW, "start", weight=600) + g("grow", t, rect(100, y, val * UNIT, 20, fill, 5))
            + fade(t + 0.4, txt(100 + val * UNIT + 8, y + 15, f"{val:.2f}".rstrip("0").rstrip(".") if val == 1 else f"{val:.2f}", 14, fill, "start", weight=600)))


figs["SpaceWaste"] = "\n".join([
    txt(180, 24, "B-tree leaf pages", 13, MUT),
    pages_,
    fade(t_full, txt(180, 126, f"{B_FULL}% full on average, toy", 14, CORAL, weight=600)),
    txt(12, 150, "disk per byte of data", 13, MUT, "start"),
    fade(t_bytes - 0.8, disk_bar(160, "the data", 1.0, MUT, t_bytes - 0.8)),
    fade(t_bytes, disk_bar(188, "B-tree", B_SPACE, CORAL, t_bytes)),
    fade(t_lsm, disk_bar(216, "leveled LSM", L_SPACE, LIME, t_lsm)),
    pop(t_fb, rect(30, 244, 300, 26, P, 8, MID) + txt(180, 262, "Facebook: 1/2 to 2/3 full", 13, LW, weight=600)),
    fade(t_other, txt(180, 290, "tiered merging keeps more copies", 13, MUT)),
])

# 13 Real clients.
t_time, t_geth, t_peb, t_erigon, t_mdbx, t_none, t_reth, t_state, t_hist, t_rocks = (
    T(13, "time of writing", 0.3), T(13, "Geth uses", 2.0), T(13, "Pebble", 2.5), T(13, "Erigon keeps", 5.5), T(13, "MDBX", 7.0),
    T(13, "no background", 9.0), T(13, "reth keeps", 11.0), T(13, "state in MDBX", 12.0), T(13, "history indexes", 14.0), T(13, "RocksDB", 16.0))


def client(y, name):
    return box(14, y, 70, 44, name, LW, G, fs=15)


figs["ClientStores"] = "\n".join([
    fade(t_time, txt(180, 22, "at the time of writing", 13, MUT)),
    up(t_geth, client(40, "Geth")),
    pop(t_peb, box(100, 40, 246, 44, "Pebble", P, LW, LIME, 14, sub="LSM tree")),
    up(t_erigon, client(106, "Erigon")),
    pop(t_mdbx, box(100, 106, 246, 44, "MDBX: newest data", P, LW, LW, 14, sub="B+ tree")),
    fade(t_none, txt(223, 166, "no background merging", 12, LIME, weight=600)),
    up(t_reth, client(178, "reth")),
    pop(t_state, box(100, 178, 100, 56, "MDBX", P, LW, LW, 14, sub="state")),
    pop(t_hist, box(208, 178, 138, 56, "RocksDB", P, LW, LIME, 14, sub="LSM tree")),
    fade(t_hist + 0.4, txt(277, 252, "history indexes", 12, LW)),
    fade(t_rocks - 0.8, txt(277, 268, "tx hash lookups", 12, LW)),
    caption("no one tree for everything", t_rocks + 0.8, y=292, fs=13),
])

# 14 Old history gets its own files.
t_split, t_geth, t_eri, t_reth, t_once, t_need = (T(14, "splits its data", 1.0), T(14, "Geth moves", 2.5), T(14, "Erigon keeps", 5.0),
                                                 T(14, "reth writes", 8.0), T(14, "written once", 11.0), T(14, "no tree built", 13.5))


def hist_row(y, name, what, t):
    s = box(14, y, 62, 40, name, LW, G) + fade(t_split, box(86, y, 70, 40, "live", P, LW, LW, 13, sub="changes"))
    for i in range(3):
        s += pop(t + 0.3 * i, rect(168 + 36 * i, y + 4, 32, 32, MID, 5, MUT, 1.5))
    s += fade(t + 0.9, txt(284, y + 25, what, 13, LIME, "start", weight=600))
    s += fade(t + 1.2, drawn(f"M156 {y + 20} H164", t + 1.2, LIME, 3))
    return s


figs["OldHistory"] = "\n".join([
    fade(t_split, txt(121, 26, "updated", 13, MUT) + txt(220, 26, "history, added only", 13, MUT)),
    hist_row(40, "Geth", "freezer", t_geth),
    hist_row(100, "Erigon", "files", t_eri),
    hist_row(160, "reth", "static", t_reth),
    fade(t_once, rect(164, 36, 112, 168, "none", 10, LIME, 3) + txt(180, 232, "written once, never updated", 14, LW, weight=600)),
    pop(t_need, rect(52, 250, 256, 34, P, 10, LIME) + txt(180, 272, "no tree built for updates", 15, LIME, weight=600)),
])

# 15 Copy on write.
t_leave, t_leaf, t_above, t_root, t_three, t_long, t_reuse, t_grow = (
    T(15, "leaves the old page", 1.0), T(15, "copy of the leaf", 3.0), T(15, "every page above", 5.0), T(15, "up to the root", 6.0),
    T(15, "copies three pages", 8.0), T(15, "long running read", 10.0), T(15, "cannot be reused", 12.5), T(15, "database grows", 14.0))
OLD = ((110, 44, "root"), (64, 110, "page"), (30, 176, "leaf"))
NEW = ((262, 44, "new root", t_root), (216, 110, "new page", t_above), (182, 176, "new leaf", t_leaf))
old_tree = path("M140 74 L104 108 M94 140 L66 174", MID, 2.5) + "".join(box(x, y, 66, 30, lab, P, LW, LW) for x, y, lab in OLD) \
    + path("M162 74 L186 100 M112 140 L134 168", MID, 2.5) + rect(160, 102, 42, 20, P, 4, MID) + rect(116, 170, 42, 20, P, 4, MID)
new_tree = "".join(up(t, box(x, y, 78, 30, lab, LIME, G)) for x, y, lab, t in NEW)
links = (drawn("M258 182 L250 144", t_above + 0.3, LIME, 2.5) + drawn("M290 108 L300 78", t_root + 0.3, LIME, 2.5))
figs["CopyPath"] = "\n".join([
    fade(t_leave, txt(63, 28, "old pages, untouched", 12, MUT)),
    old_tree,
    fade(t_root + 0.6, path("M262 66 L202 106 M216 134 L158 174", MUT, 1.5, True)),
    new_tree, links,
    fade(t_three, txt(264, 232, f"{ONE_COW} pages copied", 14, LIME, weight=600)),
    fade(t_long, box(10, 232, 130, 30, "a long read", LW, G) + drawn("M16 232 C0 190 0 80 106 58", t_long + 0.3, LW, 2.5) + head(110, 58, LW)),
    fade(t_reuse, "".join(rect(x - 3, y - 3, 72, 36, "none", 9, CORAL, 3) for x, y, _ in OLD)),
    pop(t_grow, rect(150, 248, 196, 34, P, 10, CORAL) + txt(248, 270, "database grows", 15, CORAL, weight=600)),
])

# 16 Key order.
t_same, t_near, t_fif, t_not, t_test, t_hard = (T(16, "neighbouring keys", 1.0), T(16, "rewrites just", 3.5), T(16, "fifteen", 4.0),
                                               T(16, "not eight hundred", 6.0), T(16, "A test", 8.0), T(16, "hard case", 11.0))
NEAR_CELLS = list(range(32, 32 + NEAR))    # one row, so the run does not wrap
assert NEAR == 15


def small(i, y):
    return 20 + 20 * (i % 16), y + 14 * (i // 16)


def strip(y, cells, fill, start, step):
    s = "".join(rect(*small(i, y), 17, 11, P, 2, MID, 1) for i in range(96))
    return s + "".join(pop(start + step * k, rect(*small(i, y), 17, 11, fill, 2)) for k, i in enumerate(cells))


figs["KeyOrder"] = "\n".join([
    txt(180, 259, f"each slice: 96 of {LEAVES:,} leaf pages", 12, MUT),
    title(20, 28, "neighbouring keys", LW, 14, "start"),
    strip(38, NEAR_CELLS, LIME, t_near - 0.6, 0.07),
    pop(t_fif, txt(340, 28, f"{NEAR} pages", 17, LIME, "end", weight=600)),
    title(20, 152, "hashed keys", LW, 14, "start"),
    strip(162, lit, CORAL, t_not - 0.6, 0.05),
    pop(t_not + 0.3, txt(340, 152, f"{LEAF_W} pages", 17, CORAL, "end", weight=600)),
    fade(t_test, rect(44, 267, 272, 28, P, 10, LW)),
    out(t_hard, fade(t_test + 0.3, txt(180, 286, "ordered test keys flatter it", 14, LW, weight=600))),
    fade(t_hard + 0.3, txt(180, 286, "test with hashed keys", 15, LIME, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures; timings from", "manifest" if CARDS else "placeholders")
