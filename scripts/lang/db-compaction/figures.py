"""Figures for the db-compaction short (inner SVG only, no braces).

Numbers come from the sims. Animation delays come from the word timings in the narration manifest
when it exists, so run this again after narrating. Run with:
  python3 -I scripts/lang/db-compaction/figures.py src/components/shorts/figures/db-compaction
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE / "sims"))
import _stall  # noqa: E402
import story  # noqa: E402
import walk  # noqa: E402
import writes as writes_sim  # noqa: E402
from _compact import Leveled  # noqa: E402

OUT = Path(sys.argv[1])
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---- numbers from the sims -------------------------------------------------------------------
def out(name):
    return (HERE / "sims" / f"{name}.out").read_text()


def num(text, pattern):
    return float(re.search(pattern, text).group(1))


W, S = out("writes"), out("stall")
LEV_WA = num(W, r"leveled write amplification ([\d.]+)")
TIER_WA = num(W, r"tiered write amplification ([\d.]+)")
LEV_CHK = num(W, r"leveled .*files checked ([\d.]+)")
TIER_CHK = num(W, r"tiered .*files checked ([\d.]+)")
LEV_SPACE = num(W, r"leveled .*[^k] space ([\d.]+)")
TIER_SPACE = num(W, r"tiered .*[^k] space ([\d.]+)")
LEV_PEAK = num(W, r"leveled .*peak space ([\d.]+)")
TIER_PEAK = num(W, r"tiered .*peak space ([\d.]+)")
NONE_FILES = int(num(W, r"no merging files (\d+)"))
NONE_CHK = int(num(W, r"no merging .*files checked (\d+)"))
TIP_MERGING = int(num(S, r"tip .*merging (\d+)%"))
SYNC_MERGING = int(num(S, r"sync .*merging (\d+)%"))
SYNC_TOOK, SYNC_OFFERED = [int(x) for x in re.search(r"sync took (\d+) of (\d+)", S).groups()]
NOLIMIT_L0 = int(num(S, r"nolimit .*level0 end (\d+)"))
NOLIMIT_READS = num(S, r"nolimit .*files checked ([\d.]+)")
SYNC_READS = num(S, r"sync .*files checked ([\d.]+)")
WALK = walk.results()
MOVE_LOW, MOVE_HIGH = [round(float(x)) for x in re.search(r"moved down L1-L2 ([\d.]+) L2-L3 ([\d.]+)", W).groups()]
LIMITS = [Leveled().target(n) for n in range(3)]


# ---- cues ------------------------------------------------------------------------------------
def load_cues():
    m = ROOT / "public/shorts/db-compaction/audio/manifest.json"
    y = ROOT / "src/content/shorts/db-compaction.yaml"
    if not (m.exists() and y.exists()):
        return {}
    blocks = re.split(r"^  - ", y.read_text().split("\ncards:")[1], flags=re.M)[1:]
    cards = json.loads(m.read_text())["cards"]
    out_ = {}
    for j, block in enumerate(blocks):
        found = re.search(r"^(?:    )?title: (.*)$", block, re.M)
        if found and j + 1 < len(cards):
            out_[j + 2] = (cards[j + 1], len(found.group(1).strip().strip('"').split()))
    return out_


CUES = load_cues()
MISSING = []
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def cue(card, phrase, default, offset=0.0):
    """Start time of the first word of `phrase` in the body of manifest card `card` (cover is 1)."""
    if card not in CUES:
        return default
    c, skip = CUES[card]
    words = [norm(w) for w in c["text"].split()]
    want = [norm(w) for w in phrase.split()]
    for i in range(skip, len(words) - len(want) + 1):
        if words[i:i + len(want)] == want:
            return round(max(0, c["words"][i][0] + offset), 2)
    MISSING.append((card, phrase))
    return default


# ---- drawing helpers -------------------------------------------------------------------------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def anim(cls, d, extra=""):
    return f' class="{cls}" style="--d:{d:.2f}s{extra}"' if cls else ""


def g(body, cls="", d=0.0, extra=""):
    return f"<g{anim(cls, d, extra)}>\n{body}\n</g>" if cls else body


def t(x, y, s, fs=13, fill=MUT, anchor="middle", weight=400, cls="", d=0.0, code=False, head=False):
    c = " ".join(x for x in (cls, "code" if code else "", "h" if head else "") if x)
    a = f' class="{c}"' if c else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def rect(x, y, w, h, fill=P, rx=6, stroke=None, sw=2, cls="", d=0.0, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    s += ' stroke-dasharray="4 4"' if dash else ""
    return f'<rect{anim(cls, d)} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def line(path, color=LIME, sw=3, d=0.0, cls="draw"):
    pl = ' pathLength="1"' if cls == "draw" else ""
    return f'<path{anim(cls, d)}{pl} d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def down(x, y1, y2, color=LIME, d=0.0):
    return line(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", color, 3, d)


def caption(s, d, color=LIME, y=282, fs=15):
    return t(180, y, s, fs, color, weight=600, cls="fade", d=d)


def swap(x, y, old, new, d, fs=14, fill=LW, newfill=LIME, anchor="middle", weight=600):
    """A value that turns into another at time d."""
    return (t(x, y, old, fs, fill, anchor, weight, cls="out", d=d) + "\n"
            + t(x, y, new, fs, newfill, anchor, weight, cls="fade", d=d + 0.3))


FIGS = {}

# ---- cover: files merging down the levels ----------------------------------------------------
def files_row(y, n, w, x0, gap, fill, h=24):
    return "\n".join(rect(x0 + i * (w + gap), y, w, h, fill, 5) for i in range(n))


FIGS["Cover"] = "\n".join([
    files_row(30, 4, 52, 62, 8, LW),
    files_row(108, 2, 118, 59, 8, LIME),
    files_row(186, 1, 304, 28, 0, LIME, 30),
    down(130, 62, 98, LW, 0.6), down(230, 62, 98, LW, 0.75),
    down(130, 140, 176, LW, 1.2), down(230, 140, 176, LW, 1.35),
    # old values fall out of each merge
    *[g(rect(x, y, 24, 24, CORAL, 5) + t(x + 12, y + 18, "✗", 15, INK, weight=700), "pop", d)
      for x, y, d in ((14, 70, 0.9), (322, 70, 1.05), (14, 148, 1.5), (322, 148, 1.65))],
    t(180, 245, "written, then written again", 15, LW, weight=600, cls="fade", d=2.1),
    caption("Old values drop out on the way", 2.5),
])


# ---- card 3: the disk never rests ------------------------------------------------------------
def f_puzzle():
    a, m, q = cue(2, "account changes", 1.5), cue(2, "fourteen", 6.0), cue(2, "why", 8.5)
    writes = cue(2, "a million", 4.6)
    more = cue(2, "far more than that", 3.0)
    scale = 236 / LEV_WA
    return "\n".join([
        rect(16, 26, 110, 62, P, 10, LIME),
        t(71, 54, "N1", 20, LW, head=True),
        t(71, 75, "catching up", 13, MUT),
        rect(250, 26, 94, 62, P, 10, MID),
        t(297, 63, "disk", 18, LW, head=True),
        "\n".join(f'<g class="move" style="--d:{a + 0.3 * i:.2f}s;--dx:-98px"><g class="fade" style="--d:{a + 0.3 * i:.2f}s">'
                  f'<rect x="{226 - 24 * i}" y="50" width="16" height="16" rx="3" fill="{LW}"/></g></g>' for i in range(4)),
        t(188, 100, "account changes", 13, MUT, cls="fade", d=a),
        "\n".join(rect(258 + 21 * (i % 4), 96 + 16 * (i // 4), 16, 11, CORAL, 2, cls="pop", d=more + 0.13 * i) for i in range(8)),
        t(297, 142, "and again", 13, CORAL, weight=600, cls="fade", d=more + 0.6),
        t(16, 134, "N1 wrote", 13, MUT, "start", cls="fade", d=writes),
        rect(16, 142, scale, 24, LW, 4, cls="grow", d=writes),
        t(16 + scale + 10, 159, f"{writes_sim.UPDATES / 1e6:.1f} million", 14, LW, "start", 600, cls="fade", d=writes + 0.5),
        t(16, 196, "the disk wrote", 13, MUT, "start", cls="fade", d=m),
        rect(16, 204, LEV_WA * scale, 24, CORAL, 4, cls="grow", d=m),
        t(16 + LEV_WA * scale + 8, 221, f"{LEV_WA:.1f}", 14, CORAL, "start", 700, cls="fade", d=m + 1.0),
        t(16, 248, "million entries, in our toy model", 13, MUT, "start", cls="fade", d=m + 1.0),
        caption("Where do the extra writes come from?", q),
    ])


FIGS["DiskNeverRests"] = f_puzzle()


# ---- cards 5 and 6: part six's four files of balances -----------------------------------------
NONE_SPACE = num(W, r"no merging .*[^k] space ([\d.]+)")
SX = (94, 178, 262)  # the three slots of a file row, as in part six


def file_frame(y, n):
    return rect(88, y, 260, 32, P, 8, MID) + "\n" + t(12, y + 21, f"file {n}", 13, MUT, "start", 600)


def cell(i, y, k, v, state="on"):
    """One entry in slot i of the file row at y."""
    if v == story.TOMB:
        fill, stroke, ink, s = (CORAL, None, INK, f"{k} deleted") if state == "old" else (P, LW, LW, f"{k} deleted")
    else:
        fill, ink = {"on": (LW, G), "old": (CORAL, INK), "new": (LIME, G)}[state]
        stroke, s = None, f"{k} {v}"
    return rect(SX[i], y + 3, 80, 26, fill, 6, stroke, 2, dash=stroke is not None) + "\n" + t(SX[i] + 40, y + 21, s, 12 if v == story.TOMB else 13, ink, weight=600)


def file_cells(y, data, state="on"):
    return "\n".join(cell(i, y, k, v, state) for i, (k, v) in enumerate(data.items()))


# Newest on top: file 4 down to file 1.
ROW_Y = {4: 16, 3: 52, 2: 88, 1: 124}
STALE = [(1, "Alice"), (1, "Bob"), (1, "Carol")]  # replaced by a newer entry, or deleted


def slot(n, key):
    return list(story.FILES[n - 1]).index(key)


def f_pile():
    d_stay, d_run = cue(4, "old balances stay", 3.0), cue(4, "Now load", 5.5)
    d_files, d_read, d_space = cue(4, "two thousand four hundred", 11.0), cue(4, "One read checked", 12.0), cue(4, "six times", 17.0)
    parts = []
    for n, y in ROW_Y.items():
        parts.append(g(file_frame(y, n) + "\n" + file_cells(y, story.FILES[n - 1]), "fade", 0.3 + 0.25 * (n - 1)))
    for j, (n, k) in enumerate(STALE):
        parts.append(g(cell(slot(n, k), ROW_Y[n], k, story.FILES[n - 1][k], "old"), "fade", d_stay + 0.25 * j))
    # More files keep landing on top: a thin stack under the newest.
    parts.append(g("\n".join(rect(88 + 6 * i, 166 + 7 * i, 260 - 12 * i, 5, MUT, 2) for i in range(4)), "fade", d_run))
    parts.append(t(12, 180, "more files", 13, MUT, "start", cls="fade", d=d_run))
    for i, (y, label, value, when) in enumerate((
            (204, "files", f"{NONE_FILES:,}", d_files), (232, "files checked, one read", f"about {NONE_CHK}", d_read),
            (260, "disk used, per live data", f"{NONE_SPACE:.0f}×", d_space))):
        parts.append(g(rect(16, y, 328, 24, P, 6) + t(28, y + 17, label, 13, LW, "start")
                       + t(332, y + 17, value, 15, CORAL, "end", 700), "up", when - 0.3))
    parts.append(t(180, 298, f"toy model: {writes_sim.KEYS:,} keys, then {writes_sim.UPDATES:,} updates", 12, MUT, cls="fade", d=d_files))
    return "\n".join(parts)


FIGS["OldValuesPile"] = f_pile()


def f_merge():
    d_read, d_new = cue(5, "reads several files", 2.0), cue(5, "one new sorted file", 5.0)
    d_drop, d_mark, d_n = cue(5, "drop out", 8.0, -0.6), cue(5, "tombstone can go", 12.0), cue(5, "Ten entries", 14.0)
    parts = [file_frame(y, n) + "\n" + file_cells(y, story.FILES[n - 1]) for n, y in ROW_Y.items()]
    # Stale values, then the tombstone, fall away.
    for n, k, when in [(n, k, d_drop + 0.4 * j) for j, (n, k) in enumerate(STALE)] + [(4, "Bob", d_mark)]:
        x, y = SX[slot(n, k)], ROW_Y[n]
        parts.append(g(cell(slot(n, k), y, k, story.FILES[n - 1][k], "old"), "fade", when))
        parts.append(line(f"M{x + 4} {y + 16} H{x + 76}", INK, 3, when + 0.3))
    parts.append(line("M218 160 V176 m-6 -7 l6 7 l6 -7", LIME, 3, d_read))
    parts.append(g(rect(88, 180, 260, 66, P, 8, LIME) + t(12, 209, "new file", 13, LIME, "start", 600), "fade", d_new))
    for j, (k, v) in enumerate(story.MERGED):
        src = max(n for n in ROW_Y if k in story.FILES[n - 1])
        i, y = j % 3, 180 + 34 * (j // 3)
        dx, dy = SX[slot(src, k)] - SX[i], ROW_Y[src] - y
        d = d_new + 0.3 + 0.3 * j
        parts.append(f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">'
                     f'<g class="fade" style="--d:{d:.2f}s">{cell(i, y, k, v, "new")}</g></g>')
    parts.append(caption(f"{story.ENTRIES_IN} entries in, {story.ENTRIES_OUT} out", d_n, y=276))
    return "\n".join(parts)


FIGS["KeepNewest"] = f_merge()


# ---- card 7: write amplification -------------------------------------------------------------
def f_amp():
    d_count, d_num = cue(6, "counts every byte", 2.5), cue(6, "about fourteen and a half", 8.0)
    d_log, d_fl, d_mg = cue(6, "once for the log", 9.5), cue(6, "once to flush", 10.8), cue(6, "merging", 12.3)
    d_ssd = cue(6, "wears out", 16.0)
    unit = 270 / LEV_WA
    merges = LEV_WA - 2
    x0, y = 45, 148
    return "\n".join([
        t(45, 40, "your app writes", 13, MUT, "start"),
        rect(x0, 50, unit, 30, LW, 4, cls="pop", d=d_count),
        t(x0 + unit + 10, 70, "1", 16, LW, "start", 700, cls="fade", d=d_count),
        t(45, 136, "the disk writes", 13, MUT, "start"),
        rect(x0, y, unit - 1, 30, LIME, 3, cls="grow", d=d_log),
        rect(x0 + unit, y, unit - 1, 30, LW, 3, cls="grow", d=d_fl),
        "\n".join(rect(x0 + (2 + i) * unit, y, (merges - i if merges - i < 1 else 1) * unit - 1, 30, CORAL, 3,
                       cls="pop", d=d_mg + 0.1 * i) for i in range(int(merges) + 1)),
        t(x0 + unit / 2, y + 48, "log", 12, LIME, cls="fade", d=d_log),
        t(x0 + unit * 1.5, y + 66, "flush", 12, LW, cls="fade", d=d_fl),
        t(x0 + unit * (2 + merges / 2), y + 48, "merges", 13, CORAL, weight=600, cls="fade", d=d_mg),
        t(180, 240, f"write amplification: {LEV_WA:.1f}", 18, LW, weight=700, cls="pop", d=d_num),
        t(180, 259, "toy model, random updates", 12, MUT, cls="fade", d=d_num),
        caption("More rewriting, more flash wear", d_ssd, CORAL),
    ])


FIGS["WrittenAgain"] = f_amp()


# ---- cards 8 to 10: the level ladder ---------------------------------------------------------
def ladder_label(y, name, limit=""):
    s = t(8, y + 17, name, 13, LW, "start", 700)
    if limit:
        s += "\n" + t(8, y + 33, limit, 12, MUT, "start")
    return s


def f_levels():
    d0, d1 = cue(7, "Level zero", 2.5), cue(7, "Below it", 5.0)
    d10, d_read, d_name = cue(7, "ten times", 9.0), cue(7, "at most one", 11.5), cue(7, "leveled", 14.0)
    l0x = [96, 136, 176, 216]
    parts = [ladder_label(36, "L0", "from memory"), ladder_label(92, "L1", f"{LIMITS[0]:,}"),
             ladder_label(148, "L2", f"{LIMITS[1]:,}"), ladder_label(204, "L3", f"{LIMITS[2]:,}")]
    # L0: four files whose key ranges overlap.
    parts.append(g("\n".join(rect(l0x[i] + (i % 2) * 6, 30 + i * 10, 118, 9, LW, 3) for i in range(4)), "fade", d0))
    read_x, hit = 190, []
    for n, (y, w, k) in enumerate(((94, 92, 2), (150, 168, 5), (206, 240, 9))):
        seg = w / k
        x0 = 200 - w / 2
        i_hit = int((read_x - x0) // seg)
        hit.append((x0 + i_hit * seg, y, seg - 3))
        parts.append(g("\n".join(rect(x0 + i * seg, y, seg - 3, 28, LIME, 4) for i in range(k)), "up", d1 + 0.45 * n))
    parts += [
        t(350, 108, "×1", 13, MUT, "end", cls="fade", d=d10),
        t(350, 164, "×10", 14, LIME, "end", 700, cls="pop", d=d10 + 0.3),
        t(352, 228, "×10", 14, LIME, "end", 700, cls="pop", d=d10 + 0.6),
        # one read: every L0 file, then one file in each level below
        line(f"M{read_x} 26 V250", CORAL, 3, d_read),
        "\n".join(rect(x, y, w, 28, "none", 4, CORAL, 3, cls="fade", d=d_read + 0.3 * (i + 1))
                  for i, (x, y, w) in enumerate(hit)),
        t(read_x, 260, "one read", 12, CORAL, cls="fade", d=d_read + 0.6),
        caption("Leveled compaction", d_name),
    ]
    return "\n".join(parts)


FIGS["TenfoldLevels"] = f_levels()


def f_push():
    d_wait, d_merge = cue(8, "Four files wait", 2.0), cue(8, "merges them", 4.0)
    d_now, d_lim, d_push = cue(8, "almost four thousand", 7.0), cue(8, "Its limit", 9.5), cue(8, "push something down", 11.5)
    before, after, target = WALK["l1_before"], WALK["l1_after"], WALK["l1_target"]
    w = lambda n: 250 * n / 4000
    x = 60
    parts = [ladder_label(46, "L0"), ladder_label(128, "L1"), ladder_label(226, "L2")]
    for i in range(4):
        px = 60 + i * 66
        parts.append(f'<g class="out" style="--d:{d_merge + 0.5:.2f}s">'
                     f'<g class="up" style="--d:{d_wait + 0.15 * i:.2f}s">{rect(px, 44, 60, 30, LW, 5)}'
                     f'{t(px + 30, 64, WALK["l0_entries"] // WALK["l0_files"], 13, G, weight=600)}</g></g>')
        # the same file sliding down into L1
        parts.append(f'<g class="out" style="--d:{d_merge + 1.2:.2f}s"><g class="move" style="--d:{d_merge + 0.5:.2f}s;--dy:-82px">'
                     f'<g class="fade" style="--d:{d_merge + 0.5:.2f}s">{rect(px, 126, 60, 30, LW, 5)}</g></g></g>')
    parts += [
        f'<g class="out" style="--d:{d_merge + 1.2:.2f}s">{rect(x, 126, w(before), 30, LIME, 5)}</g>',
        rect(x, 126, w(after), 30, LIME, 5, cls="fade", d=d_merge + 1.2),
        swap(x + 40, 146, f"{before:,}", f"{after:,}", d_merge + 1.2, 15, G, G),
        line(f"M{x + w(target):g} 112 V172", CORAL, 3, d_lim),
        t(x + w(target), 188, f"limit {target:,}", 13, CORAL, weight=600, cls="fade", d=d_lim),
        rect(x, 126, w(after), 30, "none", 5, CORAL, 3, cls="fade", d=d_now + 0.8),
        rect(x, 224, 280, 30, MID, 5),
        t(x + 140, 244, f"{LIMITS[1]:,} entries", 13, MUT),
        down(280, 162, 214, CORAL, d_push),
        caption("Level one is over its limit", d_push + 0.4, CORAL),
    ]
    return "\n".join(parts)


FIGS["FourPushDown"] = f_push()


def f_one_ten():
    d_pick, d_spread = cue(9, "picks one file", 2.0), cue(9, "spread across", 4.0)
    d_merge, d_cost = cue(9, "All ten", 6.5), cue(9, "almost five thousand", 9.5)
    d_l3, d_avg = cue(9, "overflows", 12.5), cue(9, "On average", 15.0)
    lo, hi = WALK["moved_span"]
    spans = WALK["below_spans"]
    a, b = spans[0][0], spans[-1][1]
    # Zoom the key axis so the nine real files fill most of the width.
    X = lambda k: 40 + 280 * (k - a) / (b - a)
    parts = [t(8, 36, "L1", 13, LW, "start", 700), t(8, 148, "L2", 13, LW, "start", 700),
             t(8, 216, "L3", 13, LW, "start", 700)]
    parts.append(f'<g class="out" style="--d:{d_merge + 0.4:.2f}s"><g class="pop" style="--d:{d_pick:.2f}s">'
                 f'{rect(X(lo), 22, X(hi) - X(lo), 30, LIME, 5)}{t((X(lo) + X(hi)) / 2, 42, f"{WALK['moved']:,} entries", 14, G, weight=700)}</g></g>')
    parts += [line(f"M{X(lo):g} 56 V132", MUT, 1.5, d_spread), line(f"M{X(hi):g} 56 V132", MUT, 1.5, d_spread)]
    parts.append(rect(30, 134, 300, 30, "none", 5, MID, 2))
    for i, (s, e) in enumerate(spans):
        parts.append(rect(X(s) + 1, 134, X(e) - X(s) - 2, 30, LW, 3))
        parts.append(rect(X(s) + 1, 134, X(e) - X(s) - 2, 30, CORAL, 3, cls="fade", d=d_spread + 0.12 * i))
    # The moved file drops into L2 and the run is written out again.
    parts.append(f'<g class="out" style="--d:{d_merge + 1.1:.2f}s"><g class="move" style="--d:{d_merge + 0.4:.2f}s;--dy:-106px">'
                 f'<g class="fade" style="--d:{d_merge + 0.4:.2f}s">{rect(X(lo), 128, X(hi) - X(lo), 12, LIME, 3)}</g></g></g>')
    parts.append(rect(40, 134, 280, 30, LIME, 4, cls="grow", d=d_merge + 1.2))
    parts.append(t(180, 154, "written again, one new run", 13, G, weight=700, cls="fade", d=d_merge + 2.0))
    parts += [
        t(180, 92, f"moved down {WALK['moved']:,}", 14, LW, weight=600, cls="fade", d=d_cost),
        t(180, 112, f"written {WALK['written']:,}", 16, CORAL, weight=700, cls="pop", d=d_cost + 0.4),
        rect(30, 202, 300, 24, MID, 5),
        down(180, 170, 196, LW, d_l3),
        t(180, 219, f"{LIMITS[2]:,} entries", 13, MUT),
        t(180, 256, f"toy average: about {MOVE_LOW} to {MOVE_HIGH} writes per entry", 13, MUT, cls="fade", d=d_avg),
        caption("One small move, a wide rewrite", d_cost + 0.8, CORAL),
    ]
    return "\n".join(parts)


FIGS["OneFileTen"] = f_one_ten()


# ---- card 11: tiered -------------------------------------------------------------------------
def f_tiered():
    d_gather, d_merge = cue(10, "gather", 3.0), cue(10, "merges them together", 6.0)
    d_keep, d_num = cue(10, "Nothing already", 8.5), cue(10, "fell from", 12.0)
    parts = [t(8, 58, "tier 1", 13, LW, "start", 700), t(8, 154, "tier 2", 13, LW, "start", 700)]
    for i in range(4):
        x = 66 + 70 * i
        parts.append(rect(x, 38, 62, 32, "none", 5, MID, 2, cls="fade", d=0.5 + 0.2 * i, dash=True))
        parts.append(f'<g class="out" style="--d:{d_merge + 0.9:.2f}s"><g class="drop" style="--d:{d_gather + 0.45 * i:.2f}s">'
                     f'<g class="fade" style="--d:{d_gather + 0.45 * i:.2f}s">{rect(x, 38, 62, 32, LW, 5)}</g></g></g>')
        parts.append(f'<g class="out" style="--d:{d_merge + 0.9:.2f}s"><g class="move" style="--d:{d_merge + 0.3:.2f}s;--dy:-96px;--dx:{x - (206 + 24 * i)}px">'
                     f'<g class="fade" style="--d:{d_merge + 0.3:.2f}s">{rect(206 + 24 * i, 134, 62, 32, LW, 5)}</g></g></g>')
    # tier 2: one run already there, the new one lands beside it.
    parts.append(rect(58, 134, 140, 32, LIME, 5))
    parts.append(t(128, 155, "already there", 13, G, weight=600))
    parts.append(rect(204, 134, 140, 32, LIME, 5, cls="fade", d=d_merge + 1.0))
    parts.append(t(274, 155, "new run", 13, G, weight=700, cls="fade", d=d_merge + 1.2))
    parts += [
        rect(58, 134, 140, 32, "none", 5, LW, 3, cls="fade", d=d_keep),
        t(128, 188, "✓ not rewritten", 13, LIME, weight=600, cls="fade", d=d_keep),
        t(180, 226, "written per entry, toy model", 13, MUT, cls="fade", d=d_num),
        t(118, 256, f"{LEV_WA:.1f}", 24, CORAL, weight=700, cls="fade", d=d_num + 0.3),
        t(180, 254, "→", 20, MUT, cls="fade", d=d_num + 0.9),
        t(242, 256, f"{TIER_WA:.1f}", 24, LIME, weight=700, cls="pop", d=d_num + 1.4),
        t(118, 278, "leveled", 12, MUT, cls="fade", d=d_num + 0.3),
        t(242, 278, "tiered", 12, MUT, cls="fade", d=d_num + 1.4),
    ]
    return "\n".join(parts)


FIGS["MergeInBulk"] = f_tiered()


# ---- card 12: the trade-off ------------------------------------------------------------------
def f_trade():
    d_w, d_r, d_s = cue(11, "Tiered wrote", 2.5), cue(11, "a read checked", 5.0), cue(11, "its disk held", 8.0)
    d_wiki = cue(11, "RocksDB", 13.0)
    groups = [("written per entry", LEV_WA, TIER_WA, f"{LEV_WA:.1f}", f"{TIER_WA:.1f}", d_w),
              ("files checked per read", LEV_CHK, TIER_CHK, f"{LEV_CHK:.0f}", f"{TIER_CHK:.0f}", d_r),
              ("disk used, per live data", LEV_SPACE, TIER_SPACE, f"{LEV_SPACE:.1f}×", f"{TIER_SPACE:.1f}×", d_s)]
    parts = []
    for n, (name, lv, tv, ls, ts, d) in enumerate(groups):
        y = 14 + n * 82
        parts.append(t(8, y + 12, name, 14, LW, "start", 700, cls="fade", d=0.4 + 0.3 * n))
        top = max(lv, tv)
        for i, (label, v, s) in enumerate((("leveled", lv, ls), ("tiered", tv, ts))):
            yy = y + 20 + i * 25
            better = v == min(lv, tv)
            parts.append(t(8, yy + 15, label, 13, MUT, "start", cls="fade", d=0.6 + 0.3 * n))
            parts.append(rect(78, yy, 220 * v / top, 20, LIME if better else CORAL, 4, cls="grow", d=d + 0.3 * i))
            parts.append(t(84 + 220 * v / top, yy + 15, s, 14, LIME if better else CORAL, "start", 700, cls="fade", d=d + 0.3 * i + 0.6))
    parts.append(t(8, 262, "toy model, same million updates", 12, MUT, "start", cls="fade", d=d_w))
    parts.append(caption("Cheaper writes, dearer reads and space", d_wiki, y=286, fs=14))
    return "\n".join(parts)


FIGS["CheaperWrites"] = f_trade()


# ---- card 13: tip against catching up --------------------------------------------------------
def f_sync():
    d_tip, d_gap = cue(12, "At the tip", 1.5), cue(12, "in the gaps", 3.5)
    d_fast, d_q, d_all = cue(12, "catching up", 5.0), cue(12, "a quarter", 9.0), cue(12, "almost every one", 12.0)
    n = 120
    parts = []
    for row, (rate, y, name, d0, dp, pct, color) in enumerate((
            (_stall_rates[0], 52, "at the tip", d_tip, d_q, TIP_MERGING, LIME),
            (_stall_rates[1], 156, "catching up", d_fast, d_all, SYNC_MERGING, CORAL))):
        _, hist, _, _ = _stall.run(rate, n)
        parts.append(t(8, y - 12, name, 15, LW, "start", 700, cls="fade", d=d0))
        parts.append(rect(8, y, 344, 36, P, 4))
        cells = [h["merging"] for h in hist]
        for chunk in range(8):
            seg = "\n".join(f'<rect x="{12 + i * 2.8:.1f}" y="{y + 4}" width="2.3" height="28" fill="{color if cells[i] else MID}"/>'
                            for i in range(chunk * 15, (chunk + 1) * 15))
            parts.append(g(seg, "fade", d0 + 0.25 * chunk))
        parts.append(t(352, y + 58, f"merging in {'over 99' if pct >= 100 else pct}% of steps", 14, color, "end", 700, cls="fade", d=dp))
    parts += [
        t(8, 110, "gaps to catch up in", 13, MUT, "start", cls="fade", d=d_gap),
        t(8, 214, "no quiet time", 13, MUT, "start", cls="fade", d=d_all + 0.4),
        caption("Toy model: one step is one slice of disk time", d_all + 0.6, MUT, 270, 12),
    ]
    return "\n".join(parts)


_stall_rates = (100, 1000)
FIGS["NoQuietTime"] = f_sync()


# ---- card 14: the write stall ----------------------------------------------------------------
def f_stall():
    d_fast, d_lim = cue(13, "land faster", 3.0), cue(13, "At twelve", 6.0)
    d_stall, d_half = cue(13, "write stall", 9.5), cue(13, "only half", 12.0)
    d_bp = cue(13, "backpressure", 14.0)
    _, hist, _, _ = _stall.run(1000, 40)
    n = len(hist)
    X = lambda i: 20 + i * 8.2
    base, unit = 160, 9
    parts = [t(8, 24, "files waiting in level zero", 13, LW, "start", 600),
             t(8, 196, "writes taken", 13, LW, "start", 600)]
    first_full = next(i for i, h in enumerate(hist) if h["l0"] >= _stall.STOP)
    for i, h in enumerate(hist):
        d = d_fast + (d_lim - d_fast) * i / max(first_full, 1) if i <= first_full else d_lim + (d_half - d_lim) * (i - first_full) / (n - first_full)
        full = h["l0"] >= _stall.STOP
        body = ""
        if h["l0"]:
            body += f'<rect x="{X(i):.1f}" y="{base - h["l0"] * unit}" width="6" height="{h["l0"] * unit}" fill="{CORAL if full else LW}"/>'
        share = h["taken"] / 1000
        body += f'<rect x="{X(i):.1f}" y="204" width="6" height="30" fill="{MID}"/>'
        if share:
            body += f'<rect x="{X(i):.1f}" y="{234 - 30 * share:.1f}" width="6" height="{30 * share:.1f}" fill="{LIME}"/>'
        if share == 0:
            body += f'<rect x="{X(i):.1f}" y="237" width="6" height="6" fill="{CORAL}"/>'
        parts.append(g(body, "fade", d))
    y_lim = base - _stall.STOP * unit
    parts += [
        line(f"M16 {y_lim} H348", CORAL, 2, d_lim),
        t(348, y_lim - 8, f"limit {_stall.STOP}", 13, CORAL, "end", 700, cls="fade", d=d_lim),
        t(180, 260, "✗ stall: nothing taken", 14, CORAL, weight=700, cls="pop", d=d_stall),
        t(180, 282, f"took {SYNC_TOOK / SYNC_OFFERED:.0%} of the writes offered", 14, LW, weight=600, cls="fade", d=d_half),
        t(348, 196, "backpressure", 13, LIME, "end", 700, cls="pop", d=d_bp),
    ]
    return "\n".join(parts)


FIGS["WritesWait"] = f_stall()


# ---- card 15: Geth ---------------------------------------------------------------------------
def f_geth():
    d_peb, d_meas = cue(14, "Pebble", 1.8), cue(14, "measures how long", 4.5)
    d_log, d_drive = cue(14, "Database compacting", 8.5), cue(14, "Geth's hardware page", 11.5)
    return "\n".join([
        rect(10, 16, 340, 80, P, 12, LIME),
        t(26, 42, "N1 running Geth", 15, LW, "start", 700),
        g(rect(26, 54, 190, 30, LW, 6) + t(121, 74, "recent data: Pebble (LSM)", 13, G, weight=700), "pop", d_peb),
        g(t(284, 66, "write delay", 13, MUT) + rect(236, 74, 96, 10, MID, 5), "fade", d_meas),
        rect(236, 74, 80, 10, CORAL, 5, cls="grow", d=d_meas + 0.4),
        g(rect(10, 112, 340, 66, "#00201a", 10, MID)
          + t(22, 138, "WARN Database compacting,", 14, CORAL, "start", 600, code=True)
          + t(22, 160, "degraded performance", 14, CORAL, "start", 600, code=True), "up", d_log - 0.3),
        g(rect(30, 204, 120, 46, P, 8, CORAL) + t(90, 232, "hard disk", 14, LW, weight=600)
          + rect(210, 204, 120, 46, P, 8, CORAL) + t(270, 232, "cheap SSD", 14, LW, weight=600), "up", d_drive),
        t(180, 278, "Geth: these can struggle to sync", 14, CORAL, weight=700, cls="fade", d=d_drive + 1.2),
    ])


FIGS["GethSays"] = f_geth()


# ---- card 16: room to merge ------------------------------------------------------------------
def f_room():
    d_both, d_wiki = cue(15, "both sit on disk", 4.0, -1.0), cue(15, "double", 7.5)
    d_tier, d_full = cue(15, "four times", 10.5), cue(15, "nearly full", 13.0)
    unit = 76
    x = 26
    return "\n".join([
        t(x, 30, "the disk during one merge", 13, MUT, "start"),
        rect(16, 40, 328, 62, P, 10, MID),
        rect(x, 52, 140, 38, LW, 5),
        t(x + 70, 76, "old files", 14, G, weight=700),
        rect(x + 148, 52, 140, 38, LIME, 5, cls="grow", d=d_both),
        t(x + 218, 76, "new files", 14, G, weight=700, cls="fade", d=d_both + 0.8),
        t(180, 126, "old ones go only after the new ones exist", 13, LW, cls="fade", d=d_both + 1.2),
        t(180, 150, "a full merge can double the space", 14, CORAL, weight=700, cls="fade", d=d_wiki),
        t(16, 184, "peak disk use, tiered, toy model", 13, MUT, "start", cls="fade", d=d_tier),
        rect(16, 194, unit, 24, LIME, 4, cls="fade", d=d_tier),
        t(16 + unit / 2, 211, "live", 13, G, weight=700, cls="fade", d=d_tier),
        rect(16, 222, unit * TIER_PEAK, 24, CORAL, 4, cls="grow", d=d_tier + 0.4),
        t(24 + unit * TIER_PEAK, 240, f"{TIER_PEAK:.1f}×", 15, CORAL, "start", 700, cls="fade", d=d_tier + 1.2),
        caption("A full disk cannot merge", d_full, CORAL, 280),
    ])


FIGS["SpareRoom"] = f_room()


# ---- card 17: raising the limit --------------------------------------------------------------
def f_limit():
    d_raise, d_gone = cue(16, "raises the limit", 2.5), cue(16, "stalls vanish", 4.5)
    d_disk, d_pile = cue(16, "disk is no faster", 6.0), cue(16, "grew to", 8.5)
    d_read = cue(16, "A read then checked", 11.5)
    d_debt = cue(16, "hidden", 15.0)
    # One small square per waiting file.
    def pile(x, y, n, cols, color, d0, step, chunk):
        out_ = []
        for c in range(0, n, chunk):
            out_.append(g("\n".join(f'<rect x="{x + (i % cols) * 8}" y="{y - (i // cols) * 8}" width="6" height="6" fill="{color}"/>'
                                    for i in range(c, min(c + chunk, n))), "fade", d0 + step * c / chunk))
        return "\n".join(out_)
    return "\n".join([
        t(70, 30, f"limit {_stall.STOP}", 15, LW, weight=700),
        t(248, 30, "limit raised", 15, LW, weight=700, cls="fade", d=d_raise),
        line("M140 16 V232", MID, 2, 0.2, "fade"),
        pile(46, 160, _stall.STOP, _stall.STOP // 2, LW, 0.3, 0.1, _stall.STOP // 2),
        t(70, 190, "stalls", 14, CORAL, weight=700),
        g(t(248, 190, "stalls", 14, CORAL, weight=700, cls="out", d=d_gone), "fade", d_raise),
        t(248, 190, "no stalls ✓", 14, LIME, weight=700, cls="fade", d=d_gone + 0.3),
        pile(168, 160, NOLIMIT_L0, 20, CORAL, d_pile, 0.18, 20),
        t(248, 60, f"{NOLIMIT_L0} files waiting", 14, CORAL, weight=700, cls="fade", d=d_pile + 1.2),
        t(248, 208, "same slow disk", 13, MUT, cls="fade", d=d_disk),
        t(70, 236, f"{SYNC_READS:.0f}", 26, LIME, weight=700, cls="fade", d=d_read),
        t(248, 236, f"{NOLIMIT_READS:.0f}", 26, CORAL, weight=700, cls="pop", d=d_read + 1.0),
        t(180, 254, "files checked per read, toy model", 13, MUT, cls="fade", d=d_read),
        caption("Hidden, not paid", d_debt, CORAL, 282),
    ])


FIGS["LimitNotFix"] = f_limit()


OUT.mkdir(parents=True, exist_ok=True)
for name, body in FIGS.items():
    assert "{" not in body and "}" not in body, name
    (OUT / f"{name}.astro").write_text(body + "\n")
print(len(FIGS), "figures; cues:", "from narration" if CUES else "defaults")
if MISSING:
    print("cues not found:", MISSING)
