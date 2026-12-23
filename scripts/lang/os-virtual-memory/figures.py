"""Generate the os-virtual-memory short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-virtual-memory/figures.py \
           src/components/shorts/figures/os-virtual-memory
Page tables and the walk come from sims/, the measured values from measured/mapping.out.
Animation timings come from the narration's word timings in
public/shorts/os-virtual-memory/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import _toy  # noqa: E402
    import rss  # noqa: E402
    import walk  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-virtual-memory"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims and the measured run ----------
def measured():
    rows = dict()
    for line_ in open(os.path.join(HERE, "measured", "mapping.out")):
        label, *pairs = line_.split()
        if label != "cpu":
            rows[label] = dict((k, float(v)) for k, v in (p.split("=") for p in pairs if not p.startswith("kernel")))
    return rows


M = measured()
MiB, GiB, TiB = _toy.MB, _toy.GB, _toy.TB
ANON_VIRT = M["anon_touched"]["virt_up"] / GiB
ANON_RES0 = M["anon_mapped"]["res_up"] / MiB
ANON_RES = M["anon_touched"]["res_up"] / MiB
ANON_PAGES = int(M["anon_touched"]["pages"])
ANON_FAULTS = int(M["anon_touched"]["minor"] + M["anon_touched"]["major"])
BIG_VIRT = M["file_8tb"]["virt_up"] / TiB
BIG_RES = M["file_8tb"]["res_up"] / MiB
BIG_PT = M["file_8tb"]["page_tables"] / MiB
BIG_PAGES = int(M["file_8tb"]["pages"])
BIG_DISK = int(M["file_8tb"]["on_disk"])
COLD_US = M["cold"]["usec_per_touch"]
WARM_US = M["warm"]["usec_per_touch"]

# The narration says these rounded values. A new measured run that drifts must fail here.
assert ANON_VIRT == 1 and ANON_RES0 < 1          # "a gigabyte", "by nothing"
assert ANON_PAGES == 25_000 and 90 <= ANON_RES <= 110     # "about a hundred megabytes"
assert BIG_PAGES == 10_000 and BIG_VIRT == 8 and BIG_DISK == 0
assert 35 <= BIG_RES <= 45 and 55 <= BIG_PT <= 70         # "about forty", "about sixty"
assert 110 <= COLD_US <= 150 and 0.8 <= WARM_US <= 1.5    # "a hundred and thirty", "about one"
assert 70 <= COLD_US / WARM_US <= 150                     # "about a hundred times"

# ---------- sourced constants ----------
RETH_MAX_DB = 8 * TiB          # reth v2.12.1, DatabaseArguments::new, the --db.max-size default
X86_USER_SPACE = 128 * TiB     # kernel docs, x86_64 memory map: user space is about 128 TB
SCENE_RAM = 64 * GiB           # the story's machine, not a fact about reth
PAGE_KB = _toy.PAGE // _toy.KB  # kernel docs, hugetlbpage: x86 normally supports 4K pages

A, B = _toy.two_programs()
TA, TB_ = dict(A.table), dict(B.table)
_a2, _b2 = _toy.two_programs()
_a2.access(3 * _toy.PAGE)
NEW_FRAME = _a2.table[3]
ADDR = 8200
PG, OFF = _toy.split(ADDR)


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


# ---------- the two programs and the one real memory ----------
PW, PH = 36, 40
AX0, BX0 = 14, 194
FW, FH, FG = 38, 44, 4
FX0 = (360 - (8 * FW + 7 * FG)) / 2
PY, FY = 40, 206


def px(prog, page):
    return (AX0 if prog == "A" else BX0) + page * (PW + 4)


def fx(frame):
    return FX0 + frame * (FW + FG)


def box(x, y, w, h, label, fill=P, ink=LW, stroke=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 5, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)


def page_box(prog, page, y=PY, **kw):
    return box(px(prog, page), y, PW, PH, str(page), **kw)


WHO = dict(A="node", B="wallet")


def program(prog, y=PY, name=None, dash3=True):
    out_ = [txt(px(prog, 0), y - 8, name or f"{WHO[prog]}: pages", 12, MUT, "start")]
    for p in range(4):
        out_.append(page_box(prog, p, y, stroke=MID if p == 3 and dash3 else LW, dash=p == 3 and dash3))
    return "".join(out_)


def frame_box(f, y=FY, fill=P, ink=MUT, stroke=MID):
    return box(fx(f), y, FW, FH, str(f), fill, ink, stroke)


def memory(y=FY, label="desk: memory, in frames"):
    out_ = [txt(FX0, y + FH + 20, label, 12, MUT, "start")]
    for f in range(8):
        out_.append(frame_box(f, y))
    return "".join(out_)


def link(prog, page, frame, d, color=None, y=PY, fy=FY):
    color = color or (LIME if prog == "A" else LW)
    x1, y1 = px(prog, page) + PW / 2, y + PH
    x2 = fx(frame) + FW / 2
    mid = (y1 + fy) / 2
    return drawn(f"M{x1:g} {y1} C{x1:g} {mid:g} {x2:g} {mid:g} {x2:g} {fy - 8}", d, color, 2.2) + fade(d + 0.35, head_d(x2, fy, color))


def owned(prog, frame, y=FY):
    return box(fx(frame), y, FW, FH, str(frame), LIME if prog == "A" else LW, G, None)


def cross(x, y, color=CORAL, r=8, w=4):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 7:g} {y:g} l5 5 l9 -10" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


figs = {}

# ---------- 1: cover ----------
c = [program("A", 44, "node", False), program("B", 44, "wallet", False), memory(206, "desk: memory")]
for i, (pg, f) in enumerate(sorted(TA.items())):
    c.append(link("A", pg, f, 0.3 + 0.2 * i, y=44, fy=206))
    c.append(pop(0.8 + 0.2 * i, owned("A", f)))
for i, (pg, f) in enumerate(sorted(TB_.items())):
    c.append(link("B", pg, f, 0.9 + 0.2 * i, y=44, fy=206))
    c.append(pop(1.4 + 0.2 * i, owned("B", f)))
c.append(txt(180, 290, "each thinks it has it all", 17, LIME, weight=600, cls="h"))
figs["Cover"] = "".join(c)

# ---------- 2: eight terabytes ----------
t_open = T(2, "opens", 1.0)
t_virt = T(2, "virtual memory", 3.5)
t_ram = T(2, "sixty four", 7.0)
t_crash = T(2, "Nothing is crashing", 9.5)
t_where = T(2, "Where", 11.0)
c = [fade(t_open, rect(16, 26, 328, 116, P, 12, MID) + txt(32, 50, "process list on N1 (reth)", 13, MUT, "start")
          + line(16, 62, 344, 62, MID))]
c.append(fade(t_virt, txt(32, 92, "virtual", 15, LW, "start") + txt(328, 94, f"{RETH_MAX_DB // TiB} TB +", 26, CORAL, "end", True, 600)))
c.append(fade(t_virt + 0.6, txt(32, 126, "resident", 15, MUT, "start") + txt(328, 126, "?", 20, MUT, "end", True, 600)))
c.append(fade(t_virt, txt(16, 176, "virtual size", 13, MUT, "start")) + g("grow", t_virt + 0.2, rect(16, 184, 328, 20, CORAL, 4)))
c.append(fade(t_ram, txt(16, 232, f"the machine's desk (memory): {SCENE_RAM // GiB} GB", 13, MUT, "start")
              + rect(16, 240, 328 * SCENE_RAM / RETH_MAX_DB, 20, LIME, 0)
              + txt(28, 255, "same scale: a sliver", 13, LIME, "start", weight=600)))
c.append(fade(t_crash, txt(344, 232, "no crash", 13, LIME, "end", weight=600)))
c.append(caption("Where is all that memory?", t_where, LW, 290, 16))
figs["TerabyteNode"] = "".join(c)

# ---------- 4: own addresses ----------
t_part = T(4, "Part one", 0.5)
t_sees = T(4, "sees", 3.5)
t_virtual = T(4, "virtual addresses", 7.5)
t_behind = T(4, "Behind them", 9.5)
t_128 = T(4, "one hundred and twenty eight", 14.0)
c = []
for i, (x, name, d) in enumerate(((14, "node", t_sees), (194, "wallet", t_sees + 0.8))):
    col = [txt(x + 76, 24, name, 14, LW, weight=600), rect(x, 34, 152, 126, P, 10, LIME if i == 0 else LW, 2)]
    for k, lab in enumerate((0, _toy.PAGE, 2 * _toy.PAGE, "...")):
        col.append(txt(x + 12, 58 + k * 28, lab, 13, MUT, "start", True))
        col.append(line(x + 56, 54 + k * 28, x + 140, 54 + k * 28, MID, 8))
    c.append(g("up", d, "".join(col)))
c.append(fade(t_virtual, txt(180, 182, "virtual addresses", 15, LIME, weight=600)))
c.append(g("up", t_behind, rect(30, 208, 300, 40, LW, 8) + txt(180, 233, "one desk: real memory, shared", 15, G, weight=600)))
c.append(caption(f"About {X86_USER_SPACE // TiB} TB of addresses each", t_128, LIME, 278))
figs["OwnAddresses"] = "".join(c)

# ---------- 5: pages and page tables ----------
t_cut = T(5, "pages", 2.0)
t_frames = T(5, "frames", 6.0)
t_table = T(5, "page table", 8.0)
t_apart = T(5, "far apart", 13.0)
c = [fade(t_cut, program("A")), fade(t_cut + 0.3, program("B")),
     fade(t_cut + 0.6, txt(346, FY + FH + 20, f"page = {PAGE_KB} KB", 13, LIME, "end", weight=600)),
     fade(t_frames, memory())]
for i, (pg, f) in enumerate(sorted(TA.items())):
    c.append(link("A", pg, f, t_table + 0.4 * i))
    c.append(pop(t_table + 0.4 * i + 0.4, owned("A", f)))
for i, (pg, f) in enumerate(sorted(TB_.items())):
    c.append(link("B", pg, f, t_table + 1.4 + 0.4 * i))
    c.append(pop(t_table + 1.4 + 0.4 * i + 0.4, owned("B", f)))
c.append(caption("Neighbours can sit far apart.", t_apart, LIME, 292))
figs["PageTable"] = "".join(c)

# ---------- 6: translation and the TLB ----------
t_addr = T(6, "address eight thousand", 1.5)
t_page = T(6, "page two", 5.0)
t_off = T(6, "eight bytes", 6.5)
t_tab = T(6, "table says", 8.0)
t_same = T(6, "offset stays", 11.0)
t_tlb = T(6, "keeps recent", 13.5)
t_skip = T(6, "rarely", 16.5)
fr = TA[PG]
c = [fade(t_addr, txt(180, 24, "the node reads address", 13, MUT) + txt(180, 50, str(ADDR), 24, LW, code=True, weight=600))]
c.append(fade(t_page, pill(66, 66, 104, 34, f"page {PG}", P, LIME, LIME, 15)))
c.append(fade(t_off, pill(190, 66, 104, 34, f"+ {OFF}", P, LW, LW, 15)))
rows = [txt(24, 130, "node's page table", 13, MUT, "start")]
for i, pg in enumerate(sorted(TA)):
    y = 140 + i * 28
    rows.append(rect(24, y, 140, 24, P, 4, MID, 1.5) + txt(60, y + 17, f"page {pg}", 13, MUT) + txt(128, y + 17, f"frame {TA[pg]}", 13, MUT))
c.append(fade(t_page, "".join(rows)))
c.append(fade(t_tab, rect(24, 140 + PG * 28, 140, 24, LIME, 4) + txt(60, 157 + PG * 28, f"page {PG}", 13, G, weight=600)
              + txt(128, 157 + PG * 28, f"frame {fr}", 13, G, weight=600)))
c.append(g("up", t_same, pill(190, 196, 150, 34, f"frame {fr} + {OFF}", LW, LW, G, 15)))
c.append(drawn(f"M242 104 V188", t_same - 0.2, LW, 2.2) + fade(t_same + 0.3, head_d(242, 194, LW)))
c.append(g("up", t_tlb, rect(190, 118, 150, 52, P, 10, LIME, 2) + txt(265, 137, "TLB: recent answers", 12, LIME, weight=600)
           + txt(265, 160, f"{PG} → {fr}", 16, LW, code=True, weight=600)))
c.append(pop(t_skip, pill(196, 244, 138, 30, "hit: no table walk", LIME, LIME, G, 13)))
c.append(caption("Page changes. Offset does not.", t_same + 0.6, LIME, 292, 13))
figs["Translate"] = "".join(c)

# ---------- 7: no entry, no access ----------
t_only = T(7, "only reach", 0.8)
t_guess = T(7, "guessing", 5.0)
t_share = T(7, "unless", 6.5)
t_none = T(7, "no mapping", 9.5)
t_seg = T(7, "segmentation fault", 13.0)
c = [program("A"), program("B"), memory()]
for f in TB_.values():
    c.append(owned("B", f))
for f in TA.values():
    c.append(owned("A", f))
rows = [rect(14, 96, 142, 92, P, 8, LW, 2), txt(85, 114, "wallet's page table", 12, LW, weight=600)]
for i, (pg, f) in enumerate(sorted(TB_.items())):
    rows.append(txt(85, 136 + i * 20, f"page {pg} → frame {f}", 13, MUT))
c.append(fade(t_only, "".join(rows)))
victim = TA[0]
vx = fx(victim) + FW / 2
c.append(drawn(f"M156 170 C200 170 {vx:g} 160 {vx:g} 186", t_guess, CORAL, 3))
c.append(pop(t_guess + 0.6, cross(vx, 194)))
c.append(fade(t_guess + 0.8, txt(vx + 14, 180, "not listed", 13, CORAL, "start", weight=600)))
c.append(fade(t_none, pill(200, 96, 144, 30, "wallet reads page 10", P, CORAL, LW, 13)))
c.append(fade(t_seg, g("shake", t_seg + 0.1, pill(214, 134, 116, 30, "segfault", CORAL, CORAL, INK, 15))))
c.append(caption("A table reaches only its own frames.", t_share, LIME, 292, 13))
figs["NoEntry"] = "".join(c)

# ---------- 8: page fault ----------
t_ask = T(8, "Ask for", 0.3)
t_promise = T(8, "promise", 3.0)
t_first = T(8, "first time", 4.5)
t_fault = T(8, "page fault", 9.0)
t_pick = T(8, "picks", 11.0)
t_zero = T(8, "zeros", 12.5)
t_update = T(8, "updates", 14.0)
t_on = T(8, "carries on", 15.0)
c = [program("A", PY, "node asks for 4 pages")]
c.append(memory())
for f in TB_.values():
    c.append(frame_box(f, FY, MID, MUT, MID))
for f in TA.values():
    c.append(owned("A", f))
c.append(during(t_promise, t_update, txt(344, 30, "page 3: no frame yet", 13, LW, "end", weight=600)))
c.append(fade(t_first, rect(px("A", 3) - 3, PY - 3, PW + 6, PH + 6, "none", 7, LW, 3)
              + txt(px("A", 3) + 46, PY + 26, "write", 14, LW, "start", weight=600)))
c.append(during(t_fault, t_on, g("pop", t_fault, pill(14, 104, 148, 34, "page fault!", CORAL, CORAL, INK, 16))))
c.append(during(t_pick, t_on, pill(14, 146, 148, 34, f"clerk: frame {NEW_FRAME}", P, LW, LW, 14)))
c.append(fade(t_pick + 0.3, rect(fx(NEW_FRAME) - 3, FY - 3, FW + 6, FH + 6, "none", 7, LIME, 3)))
c.append(fade(t_zero, box(fx(NEW_FRAME), FY, FW, FH, "000", LW, G, None, 13)))
c.append(link("A", 3, NEW_FRAME, t_update, LIME))
c.append(pop(t_on, pill(14, 124, 148, 34, "program resumes", LIME, LIME, G, 14)))
c.append(caption("Real memory arrives at first touch.", t_on + 0.4, LIME, 292, 13))
figs["FirstTouch"] = "".join(c)

# ---------- 9: virtual versus resident (measured) ----------
t_virt = T(9, "Virtual size counts", 0.3)
t_res = T(9, "Resident size counts", 3.0)
t_ask = T(9, "Asking for", 7.0)
t_vup = T(9, "raised virtual", 8.5)
t_rno = T(9, "by nothing", 10.0)
t_write = T(9, "Writing to", 11.0)
t_rup = T(9, "raised resident size by about", 13.0)
c = [txt(16, 24, "measured on one machine", 12, MUT, "start")]
c.append(fade(t_virt, txt(16, 58, "virtual: addresses given", 14, LW, "start", weight=600) + rect(16, 68, 328, 28, P, 6, MID, 1.5)))
c.append(fade(t_res, txt(16, 148, "resident: in real memory", 14, LW, "start", weight=600) + rect(16, 158, 328, 28, P, 6, MID, 1.5)))
c.append(fade(t_ask, pill(232, 10, 112, 28, f"ask for {ANON_VIRT:.0f} GB", P, LW, LW, 13)))
c.append(g("grow", t_vup, rect(16, 68, 328, 28, LW, 6)))
c.append(fade(t_vup + 0.6, txt(336, 87, f"+{ANON_VIRT:.0f} GB", 16, G, "end", True, 600)))
c.append(during(t_rno, t_rup, txt(28, 177, f"+{ANON_RES0:.0f} MB", 16, LIME, "start", True, 600)))
c.append(fade(t_write, pill(206, 116, 138, 28, f"write {ANON_PAGES:,} pages", P, LIME, LIME, 13)))
w = 328 * ANON_RES / (ANON_VIRT * 1024)
c.append(g("grow", t_rup, rect(16, 158, w, 28, LIME, 4)))
c.append(fade(t_rup + 0.6, txt(24 + w, 177, f"+{ANON_RES:.0f} MB", 16, LIME, "start", True, 600)))
c.append(fade(t_rup + 0.9, txt(180, 228, f"page faults: {ANON_FAULTS:,}", 16, CORAL, code=True, weight=600)))
c.append(caption("Promised is not the same as used.", t_rup + 1.3, LIME, 278))
figs["VirtResident"] = "".join(c)

# ---------- 10: mmap ----------
FILE_X = [28 + i * 39 for i in range(8)]
t_map = T(10, "map a file", 2.0)
t_name = T(10, "called mmap", 4.0)
t_read = T(10, "Reading that memory", 6.0)
t_touch = T(10, "touch a page", 11.0)
t_bring = T(10, "brings that part", 13.5)
c = [txt(28, 26, "addresses of the node", 12, MUT, "start")]
c.append(fade(t_map, "".join(rect(x, 34, 33, 38, "none", 5, LW, 2, True) for x in FILE_X)))
c.append(fade(t_name, pill(232, 6, 100, 24, "mmap", LIME, LIME, G, 14, True)))
c.append(txt(28, 120, "desk: memory", 12, MUT, "start") + "".join(rect(x, 128, 33, 38, "none", 5, MID, 2, True) for x in FILE_X))
c.append(txt(28, 214, "shelf: a file on disk", 12, MUT, "start") + "".join(box(x, 222, 33, 38, str(i), P, LW, MID) for i, x in enumerate(FILE_X)))
c.append(line(24, 264, 336, 264, MID, 4))
for k, (i, d) in enumerate(((2, t_touch), (5, t_bring + 0.5))):
    x = FILE_X[i]
    c.append(during(d - 0.2 if k == 0 else d - 0.5, d + 1.0, rect(x - 2, 32, 37, 42, "none", 6, CORAL, 3)))
    c.append(fly(d + 0.3, 0, 94, box(x, 128, 33, 38, str(i), LIME, G, None)))
    c.append(drawn(f"M{x + 16.5} 74 V118", d + 0.9, LIME, 2.5) + fade(d + 1.3, head_d(x + 16.5, 126, LIME)))
c.append(caption("Pages come in as they are touched.", t_bring + 1.6, LIME, 290))
figs["MapFile"] = "".join(c)

# ---------- 11: minor and major ----------
t_in = T(11, "already in memory", 1.0)
t_minor = T(11, "minor fault", 4.0)
t_disk = T(11, "from disk", 6.0)
t_major = T(11, "major fault", 8.0)
t_on = T(11, "On one machine", 10.0)
t_130 = T(11, "hundred and thirty", 13.0)
t_one = T(11, "about one", 16.0)
BARW = 250
c = [fade(t_in, txt(16, 30, "page already on the desk", 13, MUT, "start")
          + box(16, 42, 50, 36, "page", LW, G, None, 13) + drawn("M72 60 H128", t_in + 0.3, LW, 2.5)
          + box(134, 42, 100, 36, "table entry", P, LW, LW, 13))]
c.append(pop(t_minor, pill(248, 44, 96, 32, "minor", LIME, LIME, G, 15)))
c.append(fade(t_disk, txt(16, 108, "page on the shelf (disk)", 13, MUT, "start")
              + box(16, 120, 50, 36, "shelf", P, LW, MID, 13) + drawn("M72 138 H128", t_disk + 0.3, CORAL, 2.5)
              + box(134, 120, 100, 36, "desk, table", P, LW, LW, 12)))
c.append(pop(t_major, pill(248, 122, 96, 32, "major", CORAL, CORAL, INK, 15)))
c.append(fade(t_on, txt(180, 188, "time per touch, measured on one machine", 12, MUT)))
c.append(fade(t_130 - 0.2, txt(16, 216, "from disk", 13, LW, "start")) + g("grow", t_130, rect(90, 204, BARW, 16, CORAL, 3))
         + fade(t_130 + 0.6, txt(340, 238, f"{COLD_US:.0f} µs", 14, CORAL, "end", True, 600)))
c.append(fade(t_one - 0.2, txt(16, 262, "in memory", 13, LW, "start")) + g("grow", t_one, rect(90, 250, BARW * WARM_US / COLD_US, 16, LIME, 0))
         + fade(t_one + 0.3, txt(102, 263, f"{WARM_US:.1f} µs", 14, LIME, "start", True, 600)))
c.append(caption(f"About {round(COLD_US / WARM_US, -2):.0f} times apart.", t_one + 0.8, LIME, 292, 13))
figs["TwoFaults"] = "".join(c)

# ---------- 12: reth reserves 8 TB ----------
t_keeps = T(12, "keeps its main", 1.0)
t_maps = T(12, "maps its file", 6.5)
t_sets = T(12, "sets the largest", 9.0)
t_whole = T(12, "whole range", 12.0)
t_far = T(12, "far smaller", 15.0)
c = [fade(t_keeps, pill(16, 20, 120, 34, "reth", LW, LW, G, 16) + drawn("M140 37 H206", t_keeps + 0.3, LW, 2.5)
          + pill(210, 20, 134, 34, "MDBX file", P, LIME, LIME, 15))]
c.append(txt(16, 100, "N1's address space", 13, MUT, "start"))
c.append(fade(t_maps, rect(16, 110, 90, 44, LIME, 4) + txt(61, 137, "file", 14, G, weight=600)))
c.append(fade(t_sets, txt(344, 100, f"largest size: {RETH_MAX_DB // TiB} TB", 14, LIME, "end", weight=600)))
c.append(g("grow", t_whole, rect(16, 110, 328, 44, "none", 4, LIME, 3)))
c.append(fade(t_whole + 0.6, txt(224, 137, "reserved, empty", 13, MUT)))
c.append(fade(t_whole + 0.2, drawn("M16 166 V176 H344 V166", t_whole + 0.4, LW, 2) + txt(180, 198, f"mapped all at once: {RETH_MAX_DB // TiB} TB", 15, LW, weight=600)))
c.append(fade(t_far, txt(16, 234, "file on disk: far smaller", 14, LIME, "start", weight=600) + txt(344, 234, "not to scale", 12, MUT, "end")))
c.append(caption("Addresses are cheap to reserve.", t_far + 0.8, LIME, 278))
figs["RethMap"] = "".join(c)

# ---------- 13: the measured answer ----------
t_map = T(13, "mapped an empty", 0.8)
t_read = T(13, "read ten thousand", 4.0)
t_v = T(13, "Virtual size rose", 7.0)
t_r = T(13, "Resident size rose", 9.5)
t_pt = T(13, "page tables", 12.5)
t_big = T(13, "Big virtual size", 16.0)
c = [txt(16, 24, "measured on one machine", 12, MUT, "start"),
     fade(t_map, rect(16, 34, 328, 52, P, 8, MID, 1.5) + txt(30, 55, "empty file, mapped", 14, LW, "start", weight=600)
          + txt(30, 76, f"{BIG_VIRT:.0f} TB, no disk blocks used", 12, MUT, "start"))]
dots = "".join(rect(206 + (i % 11) * 12, 44 + (i // 11) * 14, 7, 9, LIME, 2) for i in (1, 6, 9, 13, 18, 21, 26, 30))
c.append(fade(t_read, dots + txt(342, 102, f"{BIG_PAGES:,} pages read", 13, LIME, "end", weight=600)))


def readout(y, label, val, color, d):
    return fade(d, rect(16, y, 328, 36, P, 8, MID, 1.5) + txt(30, y + 24, label, 15, LW, "start")
                + txt(330, y + 25, val, 18, color, "end", True, 600))


c.append(readout(114, "virtual rose", f"{BIG_VIRT:.0f} TB", CORAL, t_v))
c.append(readout(156, "resident rose", f"{BIG_RES:.0f} MB", LIME, t_r))
c.append(readout(198, "page tables", f"{BIG_PT:.0f} MB", LW, t_pt))
c.append(caption("Big virtual: mostly reserved.", t_big, LIME, 276, 16))
figs["MeasuredHuge"] = "".join(c)

# ---------- 14 and 15: the walk ----------
NODES = [(130, 26, "root", walk.ROOT_PAGE), (130, 96, "branch", walk.BRANCH_PAGE), (130, 166, "leaf", walk.LEAF_PAGE)]


def node(i, lit, dash=False):
    x, y, name, pg = NODES[i]
    fill, ink, stroke = (LIME, G, None) if lit else (P, MUT, MID)
    s = rect(x, y, 100, 44, fill, 8, stroke, 2, dash)
    return s + txt(x + 50, y + 19, name, 14, ink, weight=600) + txt(x + 50, y + 36, f"page {pg}", 12, ink)


def tree(lit):
    s = txt(16, 20, "N1's mapped file (toy)", 12, MUT, "start")
    s += line(180, 70, 180, 96, MID, 2.5) + line(180, 140, 180, 166, MID, 2.5)
    for i in range(3):
        s += node(i, i in lit, i not in lit)
    return s


t_look = T(14, "looks up", 0.5)
t_root = T(14, "root and branch", 4.0)
t_plain = T(14, "plain memory reads", 7.5)
t_leaf = T(14, "leaf page is not", 9.5)
t_flt = T(14, "faults", 11.5)
t_fetch = T(14, "fetches it", 13.0)
t_done = T(14, "finishes", 15.5)
t_never = T(14, "never called", 17.0)
c = [tree({0, 1})]
c.append(fade(t_look, pill(16, 30, 92, 32, "Alice?", P, LW, LW, 14)))
c.append(fade(t_root, tick(248, 48)) + fade(t_root + 0.5, tick(248, 118)))
c.append(fade(t_plain, txt(344, 92, "in memory", 13, LIME, "end", weight=600)))
c.append(during(t_leaf, t_done, rect(126, 162, 108, 52, "none", 10, CORAL, 3)))
c.append(during(t_flt, t_done, g("pop", t_flt, pill(246, 172, 100, 32, "fault!", CORAL, CORAL, INK, 15))))
c.append(rect(130, 236, 100, 34, P, 6, MID, 1.5) + txt(180, 258, "shelf: disk", 14, MUT, weight=600))
c.append(fly(t_fetch, 0, 70, node(2, True)))
c.append(drawn("M110 252 C70 240 70 200 122 190", t_fetch, CORAL, 2.5) + fade(t_fetch + 0.3, txt(62, 262, "read page", 13, CORAL, weight=600)))
c.append(pop(t_done, pill(246, 172, 100, 32, "value ✓", LIME, LIME, G, 15)))
c.append(caption("No read call. Just memory.", t_never, LIME, 292, 13))
figs["WalkFault"] = "".join(c)

t_again = T(15, "read again", 1.0)
t_all = T(15, "Every page is there", 3.0)
t_bob = T(15, "Bob's balance", 6.0)
t_restart = T(15, "node restarts", 10.5)
t_cache = T(15, "file cache", 13.0)
t_minor = T(15, "faults are minor", 14.5)
c = [tree({0, 1, 2})]
c.append(during(t_again, t_bob, pill(16, 30, 92, 32, "Alice?", P, LW, LW, 14)))
for i in range(3):
    c.append(during(t_all + 0.25 * i, t_restart, tick(248, 48 + 70 * i)))
c.append(during(t_bob, t_restart, pill(16, 30, 92, 32, "Bob?", P, LW, LW, 14)))
c.append(during(t_bob + 0.5, t_restart, txt(296, 193, "same leaf", 13, LIME, weight=600)))
c.append(during(0.3, t_restart, txt(296, 118, "no fault", 14, LIME, weight=600)))
c.append(fade(t_restart, pill(14, 30, 100, 32, "restart", P, CORAL, LW, 14) + txt(64, 82, "table empty", 13, CORAL, weight=600)))
c.append(fade(t_cache, rect(30, 228, 300, 42, P, 8, LW, 2) + txt(180, 254, "kernel's file cache still holds them", 13, LW, weight=600)))
for i in range(3):
    c.append(fade(t_minor + 0.3 * i, txt(296, 53 + 70 * i, "minor", 14, LIME, weight=600)))
    y = 48 + 70 * i
    c.append(drawn(f"M118 228 V{y} H126", t_minor + 0.3 * (2 - i), LW, 2))
c.append(caption("No disk needed.", t_minor + 1.2, LIME, 292, 13))
figs["WalkAgain"] = "".join(c)

# ---------- 16: resident is not all yours ----------
own, files = rss.own, rss.files
after_own, after_files = rss.own2, rss.files2
U = 30
t_adds = T(16, "adds two", 1.0)
t_own = T(16, "program made itself", 3.0)
t_files = T(16, "pages of files", 4.5)
t_much = T(16, "much of it", 8.0)
t_drop = T(16, "drop a clean", 11.0)
t_proof = T(16, "not proof", 16.0)
x0 = 30
c = [txt(x0, 30, "resident size (toy)", 13, MUT, "start")]
c.append(during(t_adds, t_drop + 0.6, txt(330, 30, f"{own + files} GB", 16, LW, "end", True, 600)))
c.append(fade(t_drop + 0.8, txt(330, 30, f"{after_own + after_files} GB", 16, LIME, "end", True, 600)))
c.append(fade(t_own, rect(x0, 44, own * U, 56, LW, 4) + txt(x0 + own * U / 2, 68, "own memory", 14, G, weight=600)
              + txt(x0 + own * U / 2, 90, f"{own} GB", 14, G, code=True, weight=600)))
fw = files * U
c.append(fade(t_files, out(t_drop, rect(x0 + own * U + 2, 44, fw, 56, LIME, 4) + txt(x0 + own * U + 2 + fw / 2, 68, "file pages", 14, G, weight=600)
                                   + txt(x0 + own * U + 2 + fw / 2, 90, f"{files} GB", 14, G, code=True, weight=600))))
c.append(fade(t_much, txt(x0 + own * U + fw / 2, 122, "mapped database", 13, LIME, weight=600)))
c.append(fade(t_drop + 0.2, rect(x0 + own * U + 2, 44, after_files * U, 56, LIME, 4)
              + txt(x0 + own * U + 2 + after_files * U / 2, 78, f"{after_files}", 14, G, code=True, weight=600)
              + rect(x0 + (own + after_files) * U + 4, 44, (files - after_files) * U - 2, 56, "none", 4, MID, 2, True)))
c.append(g("up", t_drop + 0.6, pill(60, 150, 240, 34, "dropped, read back later", P, LIME, LIME, 14)))
c.append(g("up", t_drop + 2.2, pill(60, 196, 240, 34, "own memory: untouched", P, LW, LW, 14)))
c.append(caption("High resident is not proof of a leak.", t_proof, LIME, 270, 14))
figs["ResidentParts"] = "".join(c)

# ---------- 17: a memory read that waits on disk ----------
t_hide = T(17, "disk waits hide", 1.0)
t_nocall = T(17, "No read call", 5.0)
t_stop = T(17, "just stops", 8.0)
t_watch = T(17, "major fault count", 13.0)
t_not = T(17, "not its virtual", 16.0)
c = [fade(t_hide, rect(16, 18, 328, 52, P, 10, MID, 1.5) + txt(28, 40, "in the code:", 12, MUT, "start")
          + txt(28, 60, "x = balances[i]", 15, LW, "start", True))]
c.append(fade(t_nocall, txt(330, 49, "no read()", 14, CORAL, "end", True, 600)))
c.append(txt(16, 96, "one thread, over time", 13, MUT, "start"))
c.append(fade(t_hide, rect(16, 106, 62, 30, LIME, 4) + txt(47, 126, "runs", 13, G, weight=600)))
c.append(g("grow", t_stop, rect(82, 106, 196, 30, CORAL, 4)))
c.append(fade(t_stop + 0.7, txt(180, 126, "waits for the page", 14, INK, weight=600)))
c.append(fade(t_stop + 1.6, rect(282, 106, 62, 30, LIME, 4) + txt(313, 126, "runs", 13, G, weight=600)))
c.append(fade(t_watch - 0.2, txt(16, 174, "watch", 13, MUT, "start")))
c.append(g("up", t_watch, pill(16, 184, 156, 36, "major faults", LIME, LIME, G, 14)))
c.append(g("up", t_watch + 0.9, pill(188, 184, 156, 36, "resident size", P, LIME, LIME, 14)))
c.append(g("up", t_not, pill(102, 232, 156, 36, "virtual size", P, MID, MUT, 14) + line(120, 250, 240, 250, CORAL, 3)))
c.append(caption("A plain read can wait on disk.", t_not + 0.6, LIME, 292, 13))
figs["DiskWait"] = "".join(c)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
