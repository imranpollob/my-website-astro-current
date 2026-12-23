"""Generate the db-wal short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/db-wal/figures.py src/components/shorts/figures/db-wal
The counts and balances come from the sims' .out files. Animation timings come from the
narration's word timings in public/shorts/db-wal/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-wal"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def sim(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def num(name, label):
    return int(re.search(re.escape(label) + r" (\d+)", sim(name)).group(1))


# general idea: Alice pays Bob
m = re.search(r"between the two page writes (\d+) (\d+) total (\d+) was (\d+)", sim("story"))
A1, B0, TOTAL_CUT, TOTAL = (int(x) for x in m.groups())
m = re.search(r"log records on disk 0 after restart (\d+) (\d+)", sim("story"))
A0 = int(m.group(1))
m = re.search(r"log records on disk 3 after restart (\d+) (\d+)", sim("story"))
B1 = int(m.group(2))
PAY = A0 - A1
# the exchange
OLD = int(re.search(r"deposit, log records on disk 0 ledger rows 0 balance (\d+)", sim("story")).group(1))
NEW = int(re.search(r"deposit, log records on disk 3 ledger rows 1 balance (\d+)", sim("story")).group(1))
DEP = NEW - OLD
ADD_TWICE = num("replay", "replay add")
SET_TWICE = num("replay", "replay set")
LSN = num("replay", "and on the page")
BLOCK = re.findall(r"(\w+):([+-]\d+)", re.search(r"block changes (.*)", sim("story")).group(1))
assert (A0, A1, B0, B1, PAY, OLD, DEP, NEW, ADD_TWICE, SET_TWICE) == (10, 7, 5, 8, 3, 10, 5, 15, 20, 15)
CUTS = num("crash", "power cuts")
NO_LOG = num("crash", "no log, books unbalanced")
WITH_LOG = num("crash", "log first, books unbalanced after recovery")
LOST = num("crash", "log first, acknowledged deposits lost")
COMMITS = num("group", "commits")
FLUSHES = num("group", "flushes, grouped")
SECTORS = num("torn", "sectors in a page")
PAGE = num("torn", "page bytes")
SECTOR = num("torn", "sector bytes")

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


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def bolt(x, y, s=1.0):
    """A lightning bolt whose top is near (x, y)."""
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})"><path d="M4 0 L-16 30 L-3 30 L-10 56 L18 20 L4 20 L14 0 Z" '
            f'fill="{CORAL}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def tick(x, y, color=LIME):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -12", color, 3.5)


def cross(x, y, color=CORAL):
    return path(f"M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12", color, 3.5)


# ---------- the one system: a log on the left, two pages on the right ----------
LX, LY, LWID = 12, 30, 182
PX, PWID, PH = 208, 140, 94
PY = (30, 136)


def log_panel(title="log on disk"):
    return rect(LX, LY, LWID, 200, P, 12, MID) + txt(LX + LWID / 2, LY + 20, title, 13, MUT)


def rec_y(i):
    return LY + 32 + i * 40


def rec(i, s, stroke=LW, fill=MID, ink=LW, dash=False):
    y = rec_y(i)
    return rect(LX + 8, y, LWID - 16, 34, fill, 7, stroke, 2, dash) + txt(LX + LWID / 2, y + 22, s, 13, ink, code=True, weight=600)


def commit_rec(i):
    return rec(i, "commit ✓", LIME, LIME, G)


def page(i, name, stroke=MID):
    y = PY[i]
    return rect(PX, y, PWID, PH, P, 10, stroke) + txt(PX + PWID / 2, y + 20, name, 13, MUT) + path(f"M{PX + 12} {y + 30} h{PWID - 24}", MID, 1.5)


def value(i, s, color=LW, fs=20, dy=65):
    return txt(PX + PWID / 2, PY[i] + dy, s, fs, color, weight=600)


def shelf():
    return path(f"M{PX - 4} {PY[0] + PH + 5} h{PWID + 8} M{PX - 4} {PY[1] + PH + 5} h{PWID + 8}", MID, 3)


figs = {}

# 1 Cover: a bolt above a log and two pages.
figs["Cover"] = "\n".join([
    '<g transform="translate(0 40)">',
    log_panel(),
    up(0.2, rec(0, f"Alice = {A1}")),
    up(0.5, rec(1, f"Bob = {B1}")),
    up(0.8, commit_rec(2)),
    shelf(),
    page(0, "page 2"), value(0, f"Alice {A0}"),
    page(1, "page 7"), value(1, f"Bob {B0}"),
    "</g>",
    pop(1.3, bolt(202, 6, 1.0)),
    caption("write it down first", 1.6, y=292, fs=17),
])

# 2 The puzzle: two pages, one written, then the power fails.
t_pay, t_write, t_cut, t_where = T(2, "Alice pays", 0.4), T(2, "database writes", 4.0), T(2, "power fails", 6.5), T(2, "Where are", 9.5)


def big_page(x, name, stroke=MID):
    return rect(x, 138, 140, 92, P, 10, stroke) + txt(x + 70, 158, name, 13, MUT) + path(f"M{x + 12} 168 h116", MID, 1.5)


desk = (rect(12, 14, 336, 82, P, 12, LW) + txt(24, 34, "memory, the desk", 13, MUT, "start")
        + txt(94, 72, f"Alice {A0}", 19, LW, weight=600) + txt(266, 72, f"Bob {B0}", 19, LW, weight=600))
desk_new = (txt(94, 72, f"Alice {A1}", 19, LIME, weight=600) + txt(266, 72, f"Bob {B1}", 19, LIME, weight=600))
desk_old = (txt(94, 72, f"Alice {A0}", 19, LW, weight=600) + txt(266, 72, f"Bob {B0}", 19, LW, weight=600))
figs["CoinsVanish"] = "\n".join([
    rect(12, 14, 336, 82, P, 12, LW) + txt(24, 34, "memory, the desk", 13, MUT, "start"),
    out(t_cut + 0.3, swap(t_pay + 0.6, desk_old, desk_new)),
    fade(t_cut + 0.7, txt(180, 72, "memory is lost", 17, CORAL, weight=600)),
    path("M20 236 h320", MID, 4),
    txt(24, 256, "disk, a shelf of pages", 13, MUT, "start"),
    big_page(24, "page 2") + swap(t_write + 0.9, txt(94, 204, f"Alice {A0}", 19, LW, weight=600), txt(94, 204, f"Alice {A1}", 19, LIME, weight=600)),
    big_page(196, "page 7") + txt(266, 204, f"Bob {B0}", 19, LW, weight=600),
    drawn("M94 100 V130", t_write, LIME, 3), fade(t_write + 0.6, head(94, 136, LIME, "d")),
    pop(t_cut, bolt(178, 100, 1.6)),
    fade(t_where, rect(196, 138, 140, 92, "none", 10, CORAL, 3, True)),
    pop(t_where + 0.5, rect(78, 264, 204, 30, CORAL, 9) + txt(180, 284, f"{A1} + {B0} = {TOTAL_CUT}, it was {TOTAL}", 14, INK, weight=600)),
])

# 4 The general idea: the note first.
t_note, t_a, t_b, t_c = T(4, "writes a note", 2.0), T(4, "Alice becomes", 5.0), T(4, "Bob becomes", 6.5), T(4, "commit mark", 8.0)
t_flush, t_done = T(4, "forces", 10.5), T(4, "say done", 13.0)
figs["NoteFirst"] = "\n".join([
    log_panel(),
    fade(t_note, rect(LX + 8, rec_y(0), LWID - 16, 34, "none", 7, MID, 2, True)),
    up(t_a, rec(0, f"Alice = {A1}")),
    up(t_b, rec(1, f"Bob = {B1}")),
    up(t_c, commit_rec(2)),
    fade(t_flush + 0.4, rect(LX, LY, LWID, 200, "none", 12, LIME, 4)),
    pop(t_flush + 0.7, txt(LX + LWID / 2, rec_y(3) + 24, "forced to disk", 14, LIME, weight=600)),
    shelf(),
    page(0, "page 2"), value(0, f"Alice {A0}"),
    page(1, "page 7"), value(1, f"Bob {B0}"),
    fade(t_flush + 1.0, value(0, "still old", MUT, 13, 84) + value(1, "still old", MUT, 13, 84)),
    pop(t_done, rect(110, 244, 140, 40, LIME, 10) + txt(180, 270, "done ✓", 18, G, weight=600)),
])

# 5 Pages can wait: one run at the end of the log, against pages all over the disk.
t_later, t_safe, t_desk = T(5, "updated later", 1.0), T(5, "already safe", 3.0), T(5, "wait in memory", 5.0)
t_run, t_spread = T(5, "one run", 8.0), T(5, "spread all over", 11.0)
CELL = 40
tape = "".join(rect(16 + i * CELL, 46, 36, 32, MID, 5, LW, 1.5) + txt(34 + i * CELL, 67, i + 1, 13, LW, code=True) for i in range(5))
new_cells = "".join(
    pop(t_run + 0.35 * k, rect(16 + (5 + k) * CELL, 46, 36, 32, LIME, 5) + txt(34 + (5 + k) * CELL, 67, 6 + k, 13, G, code=True, weight=600))
    for k in range(3))
pages = {}
for n in range(12):
    col, row = n % 6, n // 6
    pages[n + 1] = (20 + col * 56, 146 + row * 56)
DIRTY = (2, 6, 7, 11)
grid = "".join(rect(x, y, 40, 42, P, 6, MID) + txt(x + 20, y + 26, n, 13, MUT, code=True) for n, (x, y) in pages.items())
dirty = "".join(fade(t_desk + 0.15 * k, rect(pages[n][0], pages[n][1], 40, 42, "none", 6, LW, 2.5, True)) for k, n in enumerate(DIRTY))
hop_order = (2, 11, 6, 7)
hops = "M" + " L".join(f"{pages[n][0] + 20:g} {pages[n][1] + 21:g}" for n in hop_order)
written = "".join(
    pop(t_spread + 0.3 + 0.45 * k, rect(pages[n][0], pages[n][1], 40, 42, LIME, 6) + txt(pages[n][0] + 20, pages[n][1] + 26, n, 13, G, code=True, weight=600))
    for k, n in enumerate(hop_order))
figs["PagesWait"] = "\n".join([
    txt(16, 30, "log: always add at the end", 13, LW, "start", weight=600),
    tape, new_cells,
    fade(t_safe, txt(344, 100, "safe on disk ✓", 13, LIME, "end", weight=600)),
    fade(t_later, txt(16, 130, "pages: write them later", 13, LW, "start", weight=600)),
    grid, dirty,
    drawn(hops, t_spread, CORAL, 2.5),
    written,
    caption("one neat run, or hops across the disk", t_spread + 2.0, y=276),
])

# 6 The rule: a page never gets ahead of its note.
t_rule, t_until, t_break, t_toy, t_wrong = T(6, "may not go", 2.0), T(6, "its note is there", 4.0), T(6, "Break it", 6.5), T(6, "We broke it", 11.0), T(6, "books went wrong", 13.0)


def lane_box(x, y, title, body, stroke, ink=LW, dash=False, fill=P):
    return rect(x, y, 128, 62, fill, 9, stroke, 2, dash) + txt(x + 64, y + 22, title, 13, MUT) + txt(x + 64, y + 47, body, 14, ink, code=True, weight=600)


def step_badge(x, y, n, color):
    return f'<circle cx="{x}" cy="{y}" r="11" fill="{color}"/>' + txt(x, y + 5, n, 13, G if color == LIME else INK, weight=600)


figs["NeverAhead"] = "\n".join([
    txt(16, 24, "the rule", 15, LIME, "start", weight=600),
    up(t_rule, lane_box(24, 40, "log on disk", f"Alice = {A1}", LIME)),
    pop(t_rule + 0.3, step_badge(30, 40, 1, LIME)),
    fade(t_rule + 0.2, rect(208, 40, 128, 62, "none", 9, MID, 2, True)),
    drawn("M158 71 H196", t_until, LIME, 3), fade(t_until + 0.6, head(204, 71, LIME)),
    up(t_until + 0.6, lane_box(208, 40, "page on disk", f"Alice {A1}", LIME)),
    pop(t_until + 0.9, step_badge(214, 40, 2, LIME)),
    fade(t_break, path("M16 134 h328", MID, 2, True) + txt(16, 160, "broken", 15, CORAL, "start", weight=600)),
    up(t_break + 0.4, lane_box(208, 176, "page on disk", f"Alice {A1}", CORAL)),
    pop(t_break + 0.7, step_badge(214, 176, 1, CORAL)),
    pop(t_break + 1.5, bolt(168, 172, 1.2)),
    fade(t_break + 2.2, rect(24, 176, 128, 62, "none", 9, CORAL, 2, True) + txt(88, 198, "log on disk", 13, MUT) + txt(88, 223, "no note", 14, CORAL, code=True, weight=600)),
    pop(t_wrong, rect(52, 256, 256, 32, CORAL, 9) + txt(180, 277, "books wrong after recovery", 14, INK, weight=600)),
])

# 7 The deposit: two changes and a mark.
t_dep, t_row, t_bal, t_both, t_mark = T(7, "credits", 1.0), T(7, "adds a row", 4.0), T(7, "raises her balance", 5.5), T(7, "go into the log", 9.0), T(7, "commit mark", 10.5)
figs["TwoChanges"] = "\n".join([
    log_panel(),
    shelf(),
    page(0, "ledger page"), value(0, "no new row", MUT, 14),
    page(1, "balance page"), value(1, f"Alice {OLD}"),
    pop(t_dep, rect(60, 246, 240, 36, P, 10, LIME) + txt(180, 269, f"Alice deposits {DEP} coins", 15, LW, weight=600)),
    fade(t_row, rect(PX, PY[0], PWID, PH, "none", 10, LIME, 3, True)),
    fade(t_bal, rect(PX, PY[1], PWID, PH, "none", 10, LIME, 3, True)),
    up(t_both, rec(0, f"row: Alice +{DEP}")),
    up(t_both + 0.6, rec(1, f"Alice = {NEW}")),
    up(t_mark, commit_rec(2)),
])

# 8 Cut before the mark.
t_cut, t_restart, t_skip, t_alice, t_half = T(8, "Cut the power", 0.3), T(8, "On restart", 4.5), T(8, "ignores", 7.0), T(8, "Alice has ten", 8.5), T(8, "half written", 11.0)
torn_rec = (rect(LX + 8, rec_y(2), (LWID - 16) * 0.55, 34, P, 7, CORAL, 2, True)
            + txt(LX + 58, rec_y(2) + 22, "comm", 13, CORAL, code=True, weight=600))
figs["CutBefore"] = "\n".join([
    log_panel(),
    rec(0, f"row: Alice +{DEP}"),
    rec(1, f"Alice = {NEW}"),
    swap(t_cut + 0.5, rect(LX + 8, rec_y(2), LWID - 16, 34, "none", 7, MID, 2, True) + txt(LX + LWID / 2, rec_y(2) + 22, "mark to come", 13, MUT), torn_rec),
    pop(t_cut + 0.3, bolt(176, 4, 0.95)),
    fade(t_restart, txt(LX + LWID / 2, rec_y(3) + 24, "restart: read the log", 13, LW, weight=600)),
    fade(t_skip, path(f"M{LX + 16} {rec_y(0) + 17} h{LWID - 32} M{LX + 16} {rec_y(1) + 17} h{LWID - 32}", CORAL, 3)),
    fade(t_half, cross(LX + 132, rec_y(2) + 17) + txt(LX + 130, rec_y(2) + 46, "bad checksum", 12, CORAL)),
    shelf(),
    page(0, "ledger page"), value(0, "no new row", MUT, 14),
    page(1, "balance page"), value(1, f"Alice {OLD}"),
    pop(t_alice + 0.4, tick(PX + PWID / 2, PY[0] + 80) + tick(PX + PWID / 2, PY[1] + 80)),
    caption("no mark, so it never happened", t_alice + 1.0, y=262),
])

# 9 Cut after the mark.
t_mk, t_restart, t_sees, t_redo, t_alice, t_row, t_never = (T(9, "mark is on disk", 0.5), T(9, "On restart", 4.0), T(9, "sees the mark", 6.0),
                                                            T(9, "redoes", 7.5), T(9, "Alice has fifteen", 9.0), T(9, "ledger has", 10.5), T(9, "committed deposit", 12.5))
figs["CutAfter"] = "\n".join([
    log_panel(),
    rec(0, f"row: Alice +{DEP}"),
    rec(1, f"Alice = {NEW}"),
    commit_rec(2),
    pop(t_mk + 1.6, bolt(176, 4, 0.95)),
    fade(t_restart, txt(LX + LWID / 2, rec_y(3) + 24, "restart: read the log", 13, LW, weight=600)),
    fade(t_sees, rect(LX + 4, rec_y(2) - 4, LWID - 8, 42, "none", 10, LW, 3)),
    shelf(),
    page(0, "ledger page"), page(1, "balance page"),
    swap(t_redo + 1.0, value(0, "no new row", MUT, 14), value(0, f"Alice +{DEP}", LIME)),
    swap(t_redo + 1.6, value(1, f"Alice {OLD}"), value(1, f"Alice {NEW}", LIME)),
    drawn(f"M{LX + LWID - 6} {rec_y(0) + 17} C204 {rec_y(0) + 17} 196 77 {PX - 6} 77", t_redo, LIME, 3),
    fade(t_redo + 0.7, head(PX, 77, LIME)),
    drawn(f"M{LX + LWID - 6} {rec_y(1) + 17} C204 {rec_y(1) + 17} 196 183 {PX - 6} 183", t_redo + 0.6, LIME, 3),
    fade(t_redo + 1.3, head(PX, 183, LIME)),
    caption("all of it, not half", t_never, y=266, fs=16),
])

# 10 Ten thousand power cuts.
t_cuts, t_nolog, t_log, t_conf = T(10, "cut the power", 1.0), T(10, "no log", 4.0), T(10, "With the log", 8.0), T(10, "every deposit", 10.0)
H = 132
figs["TenThousand"] = "\n".join([
    fade(t_cuts, txt(180, 28, f"{CUTS:,} random power cuts, toy model", 14, LW, weight=600)),
    txt(180, 48, "times the books did not add up", 13, MUT),
    path("M40 222 h280", MID, 3),
    up(t_nolog + 0.3, rect(78, 222 - H, 72, H, CORAL, 6)),
    pop(t_nolog + 1.2, txt(114, 222 - H - 8, f"{NO_LOG:,}", 20, CORAL, weight=600)),
    fade(t_nolog, txt(114, 242, "no log", 14, LW, weight=600)),
    fade(t_log, txt(246, 242, "log first", 14, LW, weight=600)),
    pop(t_log + 0.7, rect(210, 218, 72, 4, LIME, 2) + txt(246, 204, str(WITH_LOG), 30, LIME, weight=600)),
    pop(t_conf + 0.3, rect(40, 256, 280, 32, P, 10, LIME) + txt(180, 277, f"confirmed deposits lost: {LOST} ✓", 14, LIME, weight=600)),
])

# 11 Group commit.
t_slow, t_wait, t_next, t_done, t_toy = T(11, "Forcing the log", 0.3), T(11, "arrive during", 4.0), T(11, "next flush takes", 7.0), T(11, "Nobody hears", 9.0), T(11, "toy model", 12.0)


def chip(x, y, name, fill=MID, ink=LW, stroke=LW):
    return rect(x, y, 34, 30, fill, 7, stroke, 1.5) + txt(x + 17, y + 20, name, 13, ink, code=True, weight=600)


def mover(chip_svg, dx, dy, t):
    return g("move", t, chip_svg, f";--dx:{dx:g}px;--dy:{dy:g}px")


figs["OneFlush"] = "\n".join([
    txt(16, 24, "commits", 13, MUT, "start"),
    txt(344, 24, "disk", 13, MUT, "end"),
    rect(196, 36, 152, 68, P, 10, LW) + txt(272, 57, "flush 1", 13, MUT),
    rect(196, 122, 152, 68, P, 10, LIME) + txt(272, 143, "flush 2", 13, MUT),
    mover(chip(255, 66, "C1"), -235, 0, t_slow + 0.8),
    "".join(fade(t_wait + 0.35 * k, mover(chip(204 + 34.5 * k, 152, f"C{k + 2}"), -(188 + 0.5 * k), -0, t_next + 0.3)) for k in range(4)),
    fade(t_wait + 1.4, out(t_next + 0.3, txt(84, 200, "waiting together", 13, LW))),
    fade(t_next + 1.2, rect(196, 122, 152, 68, "none", 10, LIME, 4)),
    "".join(pop(t_done + 0.1 * k, tick(x, 208)) for k, x in enumerate((221, 255, 290, 324))),
    pop(t_done, tick(272, 112)),
    fade(t_toy, rect(24, 236, 312, 52, P, 12, LIME) + txt(180, 258, f"{COMMITS:,} commits, {FLUSHES} flushes", 17, LIME, weight=600)
         + txt(180, 278, "toy model", 13, MUT)),
])

# 12 A node saves a block as one batch.
t_block, t_stop, t_batch, t_peb, t_after = T(12, "One block changes", 3.0), T(12, "Stop halfway", 5.0), T(12, "one batch", 9.0), T(12, "logs the whole batch", 12.0), T(12, "all of it", 15.0)
changes = [f"{name} {delta.replace('-', '−')}" for name, delta in BLOCK]
figs["NodeBatch"] = "\n".join([
    txt(16, 18, "one block", 13, MUT, "start"),
    "".join(up(t_block + 0.25 * i, rect(16 + 112 * i, 34, 104, 34, MID, 8, LW, 1.5) + txt(68 + 112 * i, 56, s, 13, LW, code=True, weight=600))
            for i, s in enumerate(changes)),
    out(t_batch, fade(t_stop, rect(60, 82, 240, 30, CORAL, 8) + txt(180, 102, "half a block: matches nothing", 13, INK, weight=600))),
    fade(t_batch + 0.4, rect(8, 26, 344, 50, "none", 12, LIME, 3)),
    drawn("M180 78 V112", t_batch + 0.6, LIME, 3), fade(t_batch + 1.1, head(180, 118, LIME, "d")),
    up(t_peb, rect(70, 122, 220, 46, P, 10, LIME) + txt(180, 141, "Pebble's log", 13, MUT) + txt(180, 160, "one whole batch ✓", 14, LIME, weight=600)),
    pop(t_after - 0.6, bolt(314, 110, 1.2)),
    up(t_after, rect(16, 196, 154, 54, P, 10, LIME) + txt(93, 219, "before the block", 13, LW, weight=600) + txt(93, 240, "none of it ✓", 13, LIME)),
    up(t_after + 0.9, rect(190, 196, 154, 54, P, 10, LIME) + txt(267, 219, "after the block", 13, LW, weight=600) + txt(267, 240, "all of it ✓", 13, LIME)),
    caption("never in between", t_after + 1.6, y=280),
])

# 13 Replay must be safe twice.
t_page, t_add, t_twenty, t_set, t_num = T(13, "reached disk", 1.0), T(13, "Replay a note", 3.0), T(13, "she gets twenty", 5.0), T(13, "log the new value", 7.0), T(13, "number each note", 9.5)


def lane(y, note, result, color, mark):
    return (rect(16, y, 122, 40, MID, 8, LW, 1.5) + txt(77, y + 25, note, 13, LW, code=True, weight=600)
            + path(f"M146 {y + 20} H188", color, 3) + head(196, y + 20, color)
            + rect(204, y, 100, 40, P, 8, color) + txt(254, y + 26, result, 16, color, weight=600) + mark(328, y + 20))


figs["SafeTwice"] = "\n".join([
    fade(t_page, rect(70, 14, 220, 52, P, 10, LW) + txt(180, 35, "page already on disk", 13, MUT) + txt(180, 57, f"Alice {NEW}", 17, LW, weight=600)),
    up(t_add, lane(86, f"add {DEP}", "", CORAL, lambda x, y: "")),
    pop(t_twenty, txt(254, 112, f"Alice {ADD_TWICE}", 16, CORAL, weight=600) + cross(328, 106)),
    up(t_set, lane(146, f"set {NEW}", f"Alice {SET_TWICE}", LIME, tick)),
    up(t_num, lane(206, f"note {LSN}: +{DEP}", f"Alice {SET_TWICE}", LIME, tick)),
    fade(t_num + 0.8, txt(254, 262, f"page says {LSN}: skip", 12, LIME)),
    fade(t_num + 1.6, txt(16, 288, "the ARIES method numbers its pages", 12, MUT, "start")),
])

# 14 A torn page.
t_page, t_sec, t_fail, t_note, t_full = T(14, "bigger than", 0.5), T(14, "sixteen sectors", 4.0), T(14, "Power can fail", 6.0), T(14, "short change note", 10.0), T(14, "full copy", 12.5)
assert SECTORS == 16 and PAGE // SECTOR == SECTORS
cells, fresh, fixed = [], [], []
for n in range(SECTORS):
    x, y = 24 + 40 * (n % 4), 46 + 40 * (n // 4)
    cells.append(rect(x, y, 34, 34, MID, 5) + txt(x + 17, y + 22, "old", 12, MUT))
    if n < SECTORS // 2:
        fresh.append(pop(t_fail + 0.14 * n, rect(x, y, 34, 34, LIME, 5) + txt(x + 17, y + 22, "new", 12, G, weight=600)))
    fixed.append(fade(t_full + 1.0 + 0.04 * n, rect(x, y, 34, 34, LIME, 5) + txt(x + 17, y + 22, "new", 12, G, weight=600)))
figs["TornPage"] = "\n".join([
    fade(t_page, txt(101, 28, f"one page, {PAGE:,} bytes", 13, LW, weight=600)),
    "".join(cells),
    "".join(fresh),
    fade(t_sec, txt(101, 226, f"{SECTORS} sectors of {SECTOR}", 13, MUT)),
    pop(t_fail + 1.2, bolt(196, 96, 1.0)),
    out(t_full + 1.0, pop(t_fail + 2.0, rect(214, 54, 130, 32, CORAL, 9) + txt(279, 75, "torn page", 15, INK, weight=600))),
    fade(t_note, rect(214, 100, 130, 44, P, 9, CORAL) + txt(279, 119, f"set {NEW}", 13, LW, code=True) + txt(279, 137, "cannot mend it", 12, CORAL)),
    up(t_full, rect(214, 158, 130, 52, P, 9, LIME) + txt(279, 180, "in the log:", 12, MUT) + txt(279, 200, "whole page copy", 13, LIME, weight=600)),
    "".join(fixed),
    pop(t_full + 1.9, rect(214, 54, 130, 32, LIME, 9) + txt(279, 75, "whole again ✓", 14, G, weight=600)),
    drawn("M212 186 C196 200 196 214 176 196", t_full + 0.5, LIME, 3),
    caption("copy it whole, then change it", t_full + 2.0, y=270),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures; timings from", "manifest" if CARDS else "placeholders")
