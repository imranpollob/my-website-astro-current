"""Generate the sd-node-storage short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-node-storage/figures.py src/components/shorts/figures/sd-node-storage
Every balance, size and hash comes from sims/*.out, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-node-storage/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-node-storage"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


STORY, EST, RST, SNAP = read("story.out"), read("estimates.out"), read("restart.out"), read("snapcheck.out")
# values[slot][account] as each block's own chain sees it
VAL = {int(s): dict(Alice=int(a), Bob=int(b), Shop=int(c))
       for s, a, b, c in find(STORY, r"slot (\d+) reads Alice=(\d+) Bob=(\d+) Shop=(\d+)")}
VERS = {a: {int(x.split(":")[0]): int(x.split(":")[1]) for x in v.split()} for a, v in find(STORY, r"versions (\w+) (.+)")}
KEPT = {a: int(s) for a, s, v in find(STORY, r"kept (\w+) (\d+):(\d+)")}
ROWS0, ROWS1 = find(STORY, r"rows (\d+) -> (\d+)")[0]
BAD, RIGHT = find(STORY, r"inplace after101 alice 7 after102 (\d+) right (\d+)")[0]
HI_SHOP, OK_SHOP = find(STORY, r"highest-slot shop (\d+) right (\d+)")[0]


def num(lines, key):
    return int(find(lines, key + r" (\d+)")[0][0])


STATE_GB, CHANGED, MB, TB, IDX_GB = (num(EST, k) for k in
                                     ("state_gb", "changed_per_block", "new_versions_mb_per_block", "history_tb_per_year", "index_gb"))
FULL_DAYS, SNAP_MIN = num(RST, "full_replay_days"), num(RST, "snapshot_total_minutes")
ACCOUNTS, ACCOUNT_B, BLOCK_KB, BPS, INDEX_B = (num(EST, k) for k in
                                               ("accounts", "account_bytes", "block_kb", "blocks_per_second", "index_bytes_per_account"))
# payments[(slot, to)] = amount; every one is paid by Alice
PAY = {(int(s), to): int(n) for s, to, n in find(STORY, r"pay (\d+) Alice (\w+) (\d+)")}
ROWS = [(a, int(v)) for a, v in find(SNAP, r"row (\w+) (\d+)")]
assert all(VAL[103][a] == v for a, v in ROWS if a in VAL[103])
AGREED, LOADED = find(SNAP, r"agreed (\w+)")[0][0], find(SNAP, r"loaded (\w+)")[0][0]
MAL = num(SNAP, "mallory")


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# ---------- the shared picture: a chain of blocks over a table of account versions ----------
COL = {100: 108, 101: 178, 102: 248, 103: 318}
ROWY = {"Alice": 102, "Bob": 148, "Shop": 194}
BW, BY, BH, CH = 56, 32, 36, 38


def blk(slot, fill=LW, ink=G):
    x = COL[slot] - BW / 2
    return rect(x, BY, BW, BH, fill, 9) + txt(COL[slot], BY + 23, slot, 15, ink, weight=600)


def dead_blk(slot, color=CORAL):
    x = COL[slot] - BW / 2
    return rect(x, BY, BW, BH, P, 9, color, 2, True) + txt(COL[slot], BY + 23, slot, 15, color, weight=600)


def link(slot, color=LW, w=2.5):
    """The arrow from a block back to its parent."""
    if slot == 101:
        return line(f"M{COL[101] - BW / 2} 50 H{COL[100] + BW / 2 + 2} m6 -5 l-6 5 l6 5", color, w)
    if slot == 102:  # under block 101, back to block 100
        return line(f"M{COL[102]} 68 C{COL[102] - 20} 86 {COL[100] + 30} 86 {COL[100] + 6} 71 m9 2 l-9 -2 l2 9", color, w)
    return line(f"M{COL[103]} 32 C{COL[103] - 25} 6 {COL[101] + 25} 6 {COL[101] + 4} 29 m9 -2 l-9 2 l2 -9", color, w)


def names(rows=("Alice", "Bob", "Shop"), head=True):
    out = txt(12, BY + 23, "block", 13, MUT, "start") if head else ""
    return out + "".join(txt(12, ROWY[r] + 25, r, 15, LW, "start", weight=600) for r in rows)


def cell(col, row, value, fill=P, stroke=MID, ink=LW):
    x = COL[col] - BW / 2
    return rect(x, ROWY[row], BW, CH, fill, 8, stroke) + txt(COL[col], ROWY[row] + 26, value, 18, ink, code=True, weight=600)


def slot_free(col, row):
    x = COL[col] - BW / 2
    return f'<g opacity="0.4">{rect(x, ROWY[row], BW, CH, "none", 8, MUT, 1.5, True)}</g>'


def ring(col, row, color=LIME, w=3.5):
    return rect(COL[col] - BW / 2 - 4, ROWY[row] - 4, BW + 8, CH + 8, "none", 11, color, w)


def bring(slot, color=LIME, w=3.5):
    return rect(COL[slot] - BW / 2 - 4, BY - 4, BW + 8, BH + 8, "none", 12, color, w)


def chain3(with_102=True):
    out = blk(100) + blk(101) + link(101)
    return out + (blk(102) + link(102) if with_102 else "")


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("fade", 0.2, chain3()),
    g("up", 0.6, names(("Alice",), head=True)),
    g("pop", 0.8, cell(100, "Alice", VAL[100]["Alice"])),
    g("pop", 1.1, cell(101, "Alice", VAL[101]["Alice"], LW, LW, G)),
    g("pop", 1.3, cell(102, "Alice", VAL[102]["Alice"], LW, LW, G)),
    g("pop", 1.7, pill(COL[101] - 28, 160, 126, 44, "which one?", CORAL, CORAL, INK, 17)),
    drawn(f"M{COL[101]} 142 V158", 1.6, CORAL, 3),
    drawn(f"M{COL[102]} 142 V158", 1.6, CORAL, 3),
    cap("one account, two versions", 2.0, y=260, fs=17),
)

# ---------- 2 the problem ----------
t_ten, t_two, t_s1, t_s2, t_both, t_bob, t_shop, t_ask = (
    T(2, "Alice has ten", 0.3), T(2, "Two new blocks", 2.0), T(2, "one hundred one", 3.4), T(2, "one hundred two", 4.4),
    T(2, "Both build", 5.8), T(2, "pays Bob three", 8.0), T(2, "pays a shop", 10.0), T(2, "what is Alice's", 12.6))
figs["TwoBalances"] = join(
    g("fade", 0.1, blk(100) + names(("Alice",))),
    g("pop", t_ten, cell(100, "Alice", VAL[100]["Alice"], LW, LW, G)),
    g("pop", max(t_s1, t_two), blk(101)),
    g("pop", max(t_s2, t_two + 0.3), blk(102)),
    g("fade", t_both, link(101) + link(102)),
    g("pop", t_bob, cell(101, "Alice", VAL[101]["Alice"])) + g("fade", t_bob, txt(COL[101], 160, f"pays Bob {PAY[101, 'Bob']}", 12, MUT)),
    g("pop", t_shop, cell(102, "Alice", VAL[102]["Alice"])) + g("fade", t_shop, txt(COL[102], 176, f"pays shop {PAY[102, 'Shop']}", 12, MUT)),
    g("pop", t_ask, pill(70, 196, 220, 56, "Alice has ... ?", P, CORAL, LW, 19)),
    cap("the chain has not picked yet", t_ask + 0.8),
)

# ---------- 3 two kinds of data ----------
t_hist, t_grows, t_rare, t_state, t_rw, t_right, t_fast = (
    T(3, "History is", 0.4), T(3, "only grows", 2.6), T(3, "rarely read", 4.0), T(3, "State is", 5.6),
    T(3, "read and written", 8.6), T(3, "right on every", 10.6), T(3, "then fast", 13.4))


def shelf_history(d0, d_grow):
    out = g("fade", d0, rect(8, 8, 128, 240, P, 12, LW) + txt(72, 32, "history", 16, LW, weight=600))
    for i in range(5):
        d = d0 + 0.2 + 0.15 * i if i < 2 else d_grow + 0.35 * (i - 2)
        out += g("drop" if i >= 2 else "fade", d, g("fade", d, rect(22, 210 - 38 * i, 100, 32, MID, 6, MUT, 1.5)
                                                   + txt(72, 231 - 38 * i, f"block {i + 1}", 13, LW)))
    return out


def shelf_state(d0):
    out = g("fade", d0, rect(150, 8, 202, 240, P, 12, LIME) + txt(251, 32, "state", 16, LIME, weight=600))
    for i, a in enumerate(["Alice", "Bob", "Shop"]):
        y = 46 + 44 * i
        out += g("up", d0 + 0.2 + 0.2 * i, rect(162, y, 178, 36, MID, 7) + txt(176, y + 24, a, 15, LW, "start", weight=600))
    return out


figs["TwoShelves"] = join(
    shelf_history(t_hist, t_grows),
    g("fade", t_rare, txt(72, 270, "read rarely", 13, MUT)),
    shelf_state(t_state),
    g("fade", t_state + 0.4, txt(326, 70, VAL[100]["Alice"], 17, LW, "end", code=True, weight=600)
      + txt(326, 158, VAL[100]["Shop"], 17, LW, "end", code=True)),
    g("out", t_rw, g("fade", t_state + 0.6, txt(326, 114, VAL[100]["Bob"], 17, LW, "end", code=True))),
    g("fade", t_rw + 0.3, txt(326, 114, VAL[101]["Bob"], 17, LIME, "end", code=True, weight=600)
      + rect(162, 90, 178, 36, "none", 7, LIME, 2.5)),
    g("fade", t_rw, txt(251, 196, "read and written", 13, LW) + txt(251, 213, "all the time", 13, LW)),
    g("pop", t_right, pill(166, 220, 170, 24, "right on every branch", P, CORAL, LW, 12)),
    g("fade", t_fast, txt(251, 270, "right first, then fast", 14, LIME, weight=600)),
)

# ---------- 4 estimates ----------
t_made, t_acc, t_gb, t_block, t_change, t_mb, t_hist, t_tb = (
    T(4, "made up", 0.5), T(4, "hundred million accounts", 2.4), T(4, "twenty gigabytes", 5.2), T(4, "One block", 7.0),
    T(4, "five thousand", 8.6), T(4, "one megabyte", 9.8), T(4, "History", 11.6), T(4, "sixteen terabytes", 14.6))
figs["SizeSums"] = join(
    g("fade", 0.3, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_acc, rect(8, 32, 344, 62, P, 10, LIME) + txt(22, 56, "state", 15, LIME, "start", weight=600)
      + txt(22, 80, f"{ACCOUNTS:,} accounts × {ACCOUNT_B} B", 13, LW, "start", code=True)),
    g("pop", t_gb, txt(340, 58, f"{STATE_GB} GB", 21, LIME, "end", weight=600)),
    g("up", t_block, rect(8, 106, 344, 62, P, 10, LW) + txt(22, 130, "one block changes", 15, LW, "start", weight=600)
      + g("fade", t_change, txt(22, 154, f"{CHANGED:,} accounts × {ACCOUNT_B} B", 13, LW, "start", code=True))),
    g("pop", t_mb, txt(340, 132, f"{MB} MB", 21, LW, "end", weight=600)),
    g("up", t_hist, rect(8, 180, 344, 62, P, 10, MUT) + txt(22, 204, "history", 15, LW, "start", weight=600)
      + txt(22, 228, f"{BLOCK_KB} KB × {BPS} block a second", 13, LW, "start", code=True)),
    g("pop", t_tb, txt(340, 204, f"{TB} TB", 21, CORAL, "end", weight=600) + txt(340, 228, "a year", 13, MUT, "end")),
    cap("state is small, but busy", t_tb + 1.0, y=276),
)

# ---------- 5 first design: overwrite in place ----------
t_table, t_index, t_run, t_over, t_one, t_fine = (
    T(5, "one table", 1.0), T(5, "An index", 7.4), T(5, "Run each new block", 3.4), T(5, "overwrite", 4.8),
    T(5, "nothing piles up", 9.6), T(5, "never forks", 11.6))


def tcell(row, value, stroke=MID, ink=LW):
    return cell(101, row, value, P, stroke, ink)


figs["OneTable"] = join(
    g("fade", 0.1, names() + blk(100)),
    g("fade", t_table, txt(COL[101], 90, "table", 13, MUT) + "".join(slot_free(101, r) for r in ROWY)),
    g("pop", t_run, blk(101) + link(101)),
    g("out", t_over, g("fade", t_table + 0.2, tcell("Alice", VAL[100]["Alice"]) + tcell("Bob", VAL[100]["Bob"]))),
    g("fade", t_over + 0.35, tcell("Alice", VAL[101]["Alice"], LIME, LIME) + tcell("Bob", VAL[101]["Bob"], LIME, LIME)),
    g("fade", t_table + 0.4, tcell("Shop", VAL[100]["Shop"])),
    g("fade", t_run + 0.3, txt(286, 58, "Alice pays", 13, LW) + txt(286, 76, f"Bob {PAY[101, 'Bob']}", 13, LW)),
    g("up", t_index, rect(232, 102, 112, 130, P, 10, LIME) + txt(288, 126, "index", 15, LIME, weight=600)
      + txt(288, 154, "Alice → row 1", 13, LW) + txt(288, 178, "Bob → row 2", 13, LW) + txt(288, 202, "Shop → row 3", 13, LW)),
    g("fade", t_one, txt(180, 256, "one row per account, nothing extra", 13, MUT)),
    cap("enough, if the chain never forks", t_fine),
)

# ---------- 6 what breaks ----------
t_first, t_seven, t_second, t_also, t_needs, t_only, t_anyway, t_two = (
    T(6, "arrives first", 1.0), T(6, "becomes seven", 2.8), T(6, "Then block", 4.6), T(6, "also builds", 6.4),
    T(6, "needs Alice's balance", 8.4), T(6, "only says seven", 11.0), T(6, "Run it anyway", 12.8), T(6, "not five", 15.4))
figs["LostBalance"] = join(
    g("fade", 0.1, names(("Alice",)) + blk(100) + txt(142, ROWY["Alice"] + 25, "table", 12, MUT, "end")),
    g("pop", t_first, blk(101) + link(101)),
    g("out", t_seven, g("fade", 0.3, cell(101, "Alice", VAL[100]["Alice"]))),
    g("fade", t_seven + 0.35, cell(101, "Alice", VAL[101]["Alice"])),
    g("pop", t_second, blk(102)),
    g("fade", t_also, link(102)),
    g("pop", t_needs, pill(COL[102] - 30, ROWY["Alice"], 96, CH, f"needs {VAL[100]['Alice']}", P, LW, LW, 15)),
    g("pop", t_only, ring(101, "Alice", CORAL)),
    g("fade", t_only + 0.2, txt(COL[101], 164, f"{VAL[100]['Alice']} is gone", 13, CORAL, weight=600)),
    g("up", t_anyway, rect(8, 180, 166, 66, P, 10, CORAL) + txt(91, 203, f"run it on {VAL[101]['Alice']}", 13, MUT)
      + txt(91, 232, f"{VAL[101]['Alice']} − {PAY[102, 'Shop']} = {BAD}", 19, CORAL, code=True, weight=600)),
    g("up", t_two, rect(186, 180, 166, 66, P, 10, LIME) + txt(269, 203, "right answer", 13, MUT)
      + txt(269, 232, f"{VAL[100]['Alice']} − {PAY[102, 'Shop']} = {RIGHT}", 19, LIME, code=True, weight=600)),
    cap("overwriting threw the past away", t_two + 0.9, color=CORAL),
)

# ---------- 8 add a version ----------
t_tag, t_stays, t_101, t_102, t_only, t_rocks = (
    T(8, "write a new row", 1.6), T(8, "ten stays", 5.0), T(8, "one hundred one adds", 6.4), T(8, "one hundred two adds", 8.8),
    T(8, "Only changed accounts", 11.0), T(8, "Storage engines", 13.4))
figs["AddVersion"] = join(
    g("fade", 0.1, names() + chain3()),
    g("fade", 0.3, cell(100, "Alice", VERS["Alice"][100]) + cell(100, "Bob", VERS["Bob"][100]) + cell(100, "Shop", VERS["Shop"][100])),
    g("fade", t_tag, "".join(slot_free(c, r) for c in (101, 102) for r in ROWY)),
    g("fade", t_stays, ring(100, "Alice")),
    g("drop", t_101 + 0.6, g("fade", t_101 + 0.6, cell(101, "Alice", VERS["Alice"][101], LW, LW, G))),
    g("drop", t_101 + 0.9, g("fade", t_101 + 0.9, cell(101, "Bob", VERS["Bob"][101], LW, LW, G))),
    g("drop", t_102 + 0.6, g("fade", t_102 + 0.6, cell(102, "Alice", VERS["Alice"][102], LW, LW, G))),
    g("drop", t_102 + 0.9, g("fade", t_102 + 0.9, cell(102, "Shop", VERS["Shop"][102], LW, LW, G))),
    g("fade", t_only, txt(COL[102], ROWY["Bob"] + 25, "same", 13, MUT) + txt(COL[101], ROWY["Shop"] + 25, "same", 13, MUT)),
    g("up", t_rocks, rect(8, 242, 344, 30, P, 8, MID) + txt(180, 262, "append first, tidy up later", 13, LW)),
    cap("nothing is overwritten", t_rocks + 1.2, y=292),
)


# ---------- 9, 10: the finished three-block grid ----------
def grid(d):
    out = names() + chain3()
    for a, have in VERS.items():
        for s in (100, 101, 102):
            out += cell(s, a, have[s]) if s in have else slot_free(s, a)
    return g("fade", d, out)


t_list, t_follow, t_newest, t_seven, t_five = (
    T(9, "An index in memory", 0.6), T(9, "follow the block's own parents", 4.6), T(9, "newest version", 7.0),
    T(9, "Alice has seven", 11.0), T(9, "other five", 13.0))
t_other = T(9, "On the other", 12.4)
figs["ReadBranch"] = join(
    grid(0.1),
    g("up", t_list, rect(8, 242, 344, 32, P, 8, LIME) + txt(20, 263, "index", 13, MUT, "start")
      + txt(340, 263, "Alice → " + ", ".join(str(s) for s in sorted(VERS["Alice"]) if s <= 102), 14, LW, "end", code=True)),
    during(t_follow, t_other, bring(101) + bring(100) + link(101, LIME, 4)),
    during(t_newest + 0.8, t_other, ring(101, "Alice")),
    g("fade", t_other, bring(102) + bring(100) + link(102, LIME, 4)),
    g("pop", t_five, ring(102, "Alice")),
    during(t_seven, t_other, txt(180, 292, f"reading on 101: {VAL[101]['Alice']}", 15, LIME, weight=600)),
    g("fade", t_five, txt(180, 292, f"reading on 102: {VAL[102]['Alice']}", 15, LIME, weight=600)),
)

t_paid, t_reader, t_taking, t_credit, t_right = (
    T(10, "shop was paid only", 0.6), T(10, "A reader on", 3.6), T(10, "Taking the highest", 6.4),
    T(10, "credit the shop", 8.0), T(10, "older zero", 12.4))
figs["HighestSlot"] = join(
    grid(0.1),
    g("pop", t_paid, ring(102, "Shop", LW, 2.5)),
    g("fade", t_reader, bring(101) + txt(COL[101], 246, "reader is here", 13, LIME, weight=600)),
    g("pop", t_taking, ring(102, "Shop", CORAL)),
    g("pop", t_credit, g("shake", t_credit + 0.3, pill(284, 191, 68, 44, f"shop {HI_SHOP}?", P, CORAL, LW, 14))),
    g("pop", t_credit + 0.9, cross(336, 180, 8)),
    g("pop", t_right, ring(100, "Shop") + tick(COL[100], 248)),
    cap(f"highest slot says {HI_SHOP}, the truth is {OK_SHOP}", t_right + 0.7, y=280, color=CORAL),
)

# ---------- 11 the walk: root, then sweep ----------
t_103, t_pays, t_root, t_cant, t_lost, t_old, t_one = (
    T(11, "Block one hundred three", 0.4), T(11, "Alice pays Bob", 3.0), T(11, "is rooted", 5.6), T(11, "never be undone", 7.4),
    T(11, "lost", 9.8), T(11, "Older versions", 11.6), T(11, "keeps one", 14.0))
parts = [g("fade", 0.1, names() + blk(100) + blk(101) + link(101))]
parts.append(g("out", t_lost, g("fade", 0.1, blk(102) + link(102))))
parts.append(g("fade", t_lost + 0.3, dead_blk(102) + link(102, CORAL, 2)))
parts.append(g("pop", t_103, blk(103) + link(103)))
parts.append(g("fade", 0.3, "".join(slot_free(s, a) for s in (100, 101, 102, 103) for a in ROWY)))
for a, have in VERS.items():
    for s in (100, 101, 102, 103):
        if s not in have:
            continue
        c = cell(s, a, have[s])
        born = t_pays + 0.3 if s == 103 else 0.4
        if s == KEPT[a]:
            parts.append(g("fade", born, c))
        else:
            gone_at = t_lost + 0.3 if s == 102 else t_old + 0.3
            parts.append(g("out", gone_at, g("fade", born, c)))
    parts.append(g("pop", t_one, ring(KEPT[a], a)))
parts += [
    g("pop", t_root, pill(COL[103] - 34, 74, 68, 22, "rooted", LIME, LIME, G, 12)),
    g("fade", t_cant, bring(103) + txt(180, 248, "it can no longer be undone", 13, MUT)),
    g("fade", t_one + 0.3, txt(180, 268, f"{ROWS0} versions become {ROWS1}", 15, LW, weight=600)),
    cap("sweep what nobody can ask for again", t_one + 1.0, y=290, fs=14),
]
figs["RootSweep"] = join(*parts)

# ---------- 12 full versus archive ----------
t_recent, t_arch, t_every, t_ask, t_look, t_rebuild = (
    T(12, "only recent states", 4.8), T(12, "An archive node", 6.6),
    T(12, "every past state", 8.2), T(12, "Ask for Alice's", 9.8), T(12, "just looks it up", 12.6), T(12, "must rebuild it", 14.8))
HIST = [(100, VAL[100]["Alice"]), (101, VAL[101]["Alice"]), (103, VAL[103]["Alice"])]


def old_chip(x, y, slot, v, color=MID):
    return rect(x, y, 70, 46, MID, 8, color) + txt(x + 35, y + 18, f"block {slot}", 12, MUT) + txt(x + 35, y + 39, v, 17, LW, code=True, weight=600)


XS = [108, 188, 268]
parts = [
    g("fade", 0.3, rect(8, 10, 344, 94, P, 12, LW) + txt(22, 40, "full node", 15, LW, "start", weight=600)
      + txt(22, 60, "Alice over", 12, MUT, "start") + txt(22, 76, "time", 12, MUT, "start")),
    g("fade", t_arch, rect(8, 116, 344, 94, P, 12, LIME) + txt(22, 146, "archive", 15, LIME, "start", weight=600)
      + txt(22, 164, "node", 15, LIME, "start", weight=600)),
]
for i, (s, v) in enumerate(HIST):
    chip = old_chip(XS[i] - 4, 36, s, v)
    if i < 2:
        parts.append(g("out", t_recent + 0.25 * i, g("fade", 0.5, chip)))
        parts.append(g("fade", t_recent + 0.3 + 0.25 * i, rect(XS[i] - 4, 36, 70, 46, "none", 8, CORAL, 1.5, True)
                       + txt(XS[i] + 31, 64, "pruned", 12, CORAL)))
    else:
        parts.append(g("fade", 0.5, chip))
    parts.append(g("pop", t_every + 0.2 * i, old_chip(XS[i] - 4, 142, s, v)))
parts += [
    g("up", t_ask, pill(8, 220, 150, 34, "Alice at block 100?", P, LW, LW, 13)),
    g("pop", t_look, rect(XS[0] - 8, 138, 78, 54, "none", 11, LIME, 3.5)),
    g("fade", t_look + 0.3, txt(XS[0] + 31, 204, "instant", 13, LIME, weight=600)),
    g("up", t_rebuild, pill(186, 220, 166, 34, "run old blocks again", P, CORAL, LW, 13)),
    drawn("M338 219 C343 190 343 130 343 86 m-6 9 l6 -9 l6 9", t_rebuild + 0.3, CORAL, 3),
    cap("disk space, or waiting time", t_rebuild + 1.0, y=282),
]
figs["FullArchive"] = join(*parts)

# ---------- 13 the trie ----------
t_eth, t_root, t_price, t_walk, t_step = (
    T(13, "Merkle trie", 1.2), T(13, "one state root", 3.4), T(13, "price is reading", 8.6),
    T(13, "walking down", 10.4), T(13, "database lookup", 13.0))
# node centres: root, then the path to Alice's leaf, with dimmed siblings
PATH = [(130, 82), (96, 126), (134, 170), (104, 214)]
SIBS = [[(60, 126), (166, 126), (206, 126)], [(62, 170), (98, 170), (172, 170)], [(68, 214), (140, 214), (176, 214)]]


def trie(d0, dim=MID):
    out = ""
    for i in range(3):
        px, py = PATH[i]
        for x, y in SIBS[i] + [PATH[i + 1]]:
            out += line(f"M{px} {py + 10} L{x} {y - 10}", dim, 2)
    for i in range(3):
        for x, y in SIBS[i]:
            out += circle(x, y, 10, P, dim)
    for x, y in PATH:
        out += circle(x, y, 12, P, MUT)
    return g("fade", d0, out)


step_t = [t_walk + 0.55 * i for i in range(4)]
step_t[-1] = max(step_t[-1], t_step)
parts = [
    g("up", 0.2, rect(8, 8, 244, 42, LW, 10) + txt(22, 34, "block 103 header", 13, G, "start", weight=600)),
    g("pop", t_root, pill(132, 15, 112, 28, "state root", G, G, LIME, 13)),
    g("fade", t_root + 0.3, line(f"M188 44 L{PATH[0][0] + 6} {PATH[0][1] - 12}", LIME, 2.5)),
    trie(t_eth),
    g("fade", t_eth + 0.3, rect(64, 232, 112, 28, LIME, 8) + txt(120, 251, f"Alice: {VAL[103]['Alice']}", 14, G, code=True, weight=600)
      + line(f"M{PATH[3][0]} {PATH[3][1] + 12} V232", LIME, 2.5)),
]
for i, (x, y) in enumerate(PATH):
    parts.append(g("pop", step_t[i], circle(x, y, 12, CORAL) + txt(x, y + 5, i + 1, 13, INK, weight=600)))
    parts.append(g("fade", step_t[i], txt(344, y + 5, f"lookup {i + 1}", 14, CORAL, "end", weight=600)))
parts.append(cap("one balance, many lookups", t_step + 0.9, y=286, color=CORAL))
figs["TrieWalk"] = join(*parts)

# ---------- 14 the flat copy ----------
t_flat, t_acct, t_reads, t_trie, t_name, t_saved, t_disk = (
    T(14, "flat table", 2.2), T(14, "straight to value", 3.6), T(14, "Reads use", 5.0), T(14, "trie still makes", 7.0),
    T(14, "Geth calls", 9.2), T(14, "saved about eight", 14.0), T(14, "extra disk", 17.0))
flat = g("up", t_flat, rect(214, 74, 138, 150, P, 12, LIME) + txt(283, 98, "flat copy", 15, LIME, weight=600))
for i, a in enumerate(["Alice", "Bob", "Shop"]):
    flat += g("fade", t_acct + 0.2 * i, rect(224, 110 + 36 * i, 118, 30, MID, 6) + txt(234, 130 + 36 * i, a, 13, LW, "start")
              + txt(332, 131 + 36 * i, VAL[103][a], 15, LW, "end", code=True, weight=600))


def mini_trie():
    out = rect(8, 74, 150, 150, P, 12, MUT) + txt(83, 98, "trie", 15, LW, weight=600)
    out += line("M83 122 L110 160 M56 160 L32 198 M110 160 L132 198", MID, 2) + line("M83 122 L56 160 L84 198", MUT, 2)
    out += "".join(circle(x, y, 9, P, MID) for x, y in [(110, 160), (32, 198), (132, 198)])
    return out + "".join(circle(x, y, 10, P, MUT) for x, y in [(83, 122), (56, 160), (84, 198)])


figs["FlatCopy"] = join(
    g("fade", 0.1, mini_trie()),
    flat,
    g("up", 0.3, pill(120, 8, 120, 34, "read Alice", P, LW, LW, 14)),
    drawn("M242 25 H283 V70 m-7 -9 l7 9 l7 -9", t_reads, LIME, 3.5),
    g("pop", t_reads + 0.5, rect(221, 107, 124, 36, "none", 9, LIME, 3)),
    g("fade", t_reads + 0.7, txt(348, 56, "1 lookup", 13, LIME, "end", weight=600)),
    g("pop", t_trie, pill(34, 232, 98, 28, "state root", G, LIME, LIME, 13)),
    drawn("M83 208 V230 m-6 -7 l6 7 l6 -7", t_trie - 0.3, LIME, 2.5),
    g("fade", t_name, txt(283, 244, "Geth: \u201csnapshot\u201d", 13, MUT)),
    g("fade", t_saved, txt(180, 274, f"{_facts.GETH_YEAR}: about {_facts.GETH_LOOKUPS_SAVED} lookups saved per read", 13, LW, weight=600)),
    cap("faster reads, more disk", t_disk, y=292),
)

# ---------- 15 restart ----------
t_restart, t_zero, t_days, t_snap, t_saved, t_load, t_since, t_three = (
    T(15, "node restarts", 0.3), T(15, "Replaying every block", 1.6), T(15, "twelve days", 4.6), T(15, "A snapshot", 6.8),
    T(15, "saved copy", 7.6), T(15, "Load it", 10.4), T(15, "replay only the blocks", 11.6), T(15, "three minutes", 14.6))
W = 328
SEG = W / FULL_DAYS
parts = [
    g("pop", t_restart, pill(120, 8, 120, 32, "node restarts", P, CORAL, LW, 14)),
    g("fade", t_zero, txt(16, 68, "replay from block 0", 14, LW, "start", weight=600) + rect(16, 78, W, 28, P, 6, MID)),
]
step = max(0.25, (t_snap - t_zero - 0.6) / FULL_DAYS)
for i in range(FULL_DAYS):
    parts.append(g("fade", t_zero + 0.3 + step * i, rect(16 + SEG * i + 1, 80, SEG - 2, 24, CORAL, 3)))
parts += [
    g("pop", t_days, txt(344, 130, f"about {FULL_DAYS} days", 18, CORAL, "end", weight=600)),
    g("fade", t_snap, txt(16, 166, "snapshot, then the blocks since", 14, LW, "start", weight=600) + rect(16, 176, W, 28, P, 6, MID)),
    g("fade", t_saved, rect(16, 214, 104, 28, P, 7, LW) + txt(68, 233, "saved state", 13, LW)),
    f'<rect class="grow" style="--d:{t_load:.2f}s" x="18" y="178" width="30" height="24" rx="3" fill="{LIME}"/>',
    f'<rect class="grow" style="--d:{t_since:.2f}s" x="50" y="178" width="22" height="24" rx="3" fill="{LW}"/>',
    g("fade", t_load, txt(128, 195, "load", 13, LIME, "start", weight=600)),
    g("fade", t_since, txt(166, 195, "+ replay", 13, LW, "start", weight=600)),
    g("pop", t_three, txt(344, 233, f"about {SNAP_MIN} minutes", 18, LIME, "end", weight=600)),
    g("fade", t_three + 0.6, txt(180, 262, "toy model, made-up speeds", 12, MUT)),
    cap("start near the end, not at zero", t_three + 1.0, y=288),
]
figs["RestartBars"] = join(*parts)

# ---------- 16 a snapshot can lie ----------
t_stranger, t_fake, t_adds, t_hashes, t_compare, t_nomatch = (
    T(16, "from a stranger", 0.6), T(16, "fake balance", 2.4), T(16, "Mallory adds", 4.0), T(16, "node hashes", 6.6),
    T(16, "compares it", 8.6), T(16, "No match", 12.0))
parts = [g("up", t_stranger, rect(8, 8, 170, 176, P, 12, LW) + txt(93, 32, "stranger's snapshot", 13, MUT))]
for i, (a, v) in enumerate(sorted(ROWS, key=lambda r: r[0] == "Mallory")):
    y = 44 + 34 * i
    parts.append(g("fade", t_stranger + 0.3, rect(18, y, 150, 28, MID, 6) + txt(28, y + 19, a, 13, LW, "start")))
    if a == "Mallory":
        parts.append(g("out", t_adds, g("fade", t_stranger + 0.3, txt(158, y + 20, v, 15, LW, "end", code=True, weight=600))))
        parts.append(g("pop", t_adds + 0.35, rect(18, y, 150, 28, "none", 6, CORAL, 2.5) + txt(158, y + 20, f"{MAL:,}", 15, CORAL, "end", code=True, weight=600)))
    else:
        parts.append(g("fade", t_stranger + 0.3, txt(158, y + 20, v, 15, LW, "end", code=True, weight=600)))
parts += [
    g("fade", t_fake, txt(93, 204, "looks like any other", 12, MUT)),
    g("up", t_hashes, rect(202, 40, 150, 66, P, 10, CORAL) + txt(277, 62, "hash of what I", 13, MUT) + txt(277, 79, "loaded", 13, MUT)
      + txt(277, 100, LOADED, 17, CORAL, code=True, weight=600)),
    drawn("M180 73 H198 m-7 -7 l7 7 l-7 7", t_hashes, LW, 2.5),
    g("up", t_compare, rect(202, 156, 150, 66, P, 10, LIME) + txt(277, 180, "network agreed on", 13, MUT)
      + txt(277, 209, AGREED, 17, LIME, code=True, weight=600)),
    g("pop", t_compare + 0.8, circle(277, 131, 17, CORAL) + txt(277, 138, "≠", 21, INK, weight=600)),
    g("pop", t_nomatch, pill(96, 232, 168, 34, "no match: no start", CORAL, CORAL, INK, 14)),
    cap("check it before you trust it", t_nomatch + 1.0, y=290),
]
figs["SnapshotLie"] = join(*parts)

# ---------- 17 the trade-off ----------
t_ver, t_cheap, t_noroot, t_trie, t_pays, t_disk, t_mem, t_ten = (
    T(17, "Versioned accounts", 0.4), T(17, "cheap forks", 2.4), T(17, "nothing to prove", 4.0), T(17, "A trie gives", 6.4),
    T(17, "pays in lookups", 9.0), T(17, "pays in disk", 10.6), T(17, "lives in memory", 12.6), T(17, "ten gigabytes", 15.6))
parts = [
    g("up", t_ver, rect(8, 8, 166, 222, P, 12, LW) + txt(91, 34, "versioned", 15, LW, weight=600) + txt(91, 52, "accounts", 15, LW, weight=600)),
    g("up", t_trie, rect(186, 8, 166, 222, P, 12, MUT) + txt(269, 34, "Merkle trie", 15, LW, weight=600) + txt(269, 52, "with flat copy", 13, MUT)),
    g("pop", t_cheap, tick(30, 84) + txt(46, 89, "quick reads", 13, LW, "start") + tick(30, 114) + txt(46, 119, "cheap forks", 13, LW, "start")),
    g("pop", t_noroot, cross(30, 144, 6) + txt(46, 149, "no proof per balance", 12, CORAL, "start")),
    g("pop", t_trie + 0.8, tick(208, 84) + txt(224, 89, "root per block", 13, LW, "start") + tick(208, 114) + txt(224, 119, "proofs", 13, LW, "start")),
    g("pop", t_pays, cross(208, 144, 6) + txt(224, 149, "more lookups", 13, CORAL, "start")),
    g("pop", t_disk, cross(208, 174, 6) + txt(224, 179, "more disk", 13, CORAL, "start")),
    g("up", t_mem, rect(18, 166, 146, 52, MID, 8) + txt(91, 187, "index in memory", 12, MUT)),
    g("pop", t_ten, txt(91, 209, f"{IDX_GB} GB", 18, CORAL, weight=600)),
    g("fade", t_ten + 0.5, txt(180, 250, f"our toy: {INDEX_B} bytes an account", 12, MUT)),
    cap("pick by what you must prove", t_ten + 1.0, y=282),
]
figs["TwoBills"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
