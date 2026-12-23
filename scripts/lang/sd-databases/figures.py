"""Generate the sd-databases short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-databases/figures.py src/components/shorts/figures/sd-databases
Every number comes from sims/*.out, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-databases/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-databases"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.environ.get("SD_YML") or os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


def n(s):
    return f"{int(s):,}"


IDX, COST, LOST, WALK, SHELF, SCALE = (read(f) for f in ("index.out", "write_cost.out", "lost_update.out", "walk.out", "shelves.out", "scale.out"))
ROWS, FANOUT = find(IDX, r"rows (\d+) fanout (\d+)")[0]
NODES = [int(x) for x in find(IDX, r"nodes per level ([\d ]+)")[0][0].split()]
LEVELS = int(find(IDX, r"levels (\d+)")[0][0])
D_SMALL, D_MID, D_BIG = find(IDX, r"depth for 10000 rows (\d+), 1000000 rows (\d+), 100000000 rows (\d+)")[0]
SCAN_X, READS_A, READS_B = find(IDX, r"scan growth (\d+) times, index reads (\d+) to (\d+)")[0]
assert LEVELS == 3 == len(NODES) and NODES[-1] == 1 and (int(D_SMALL), int(D_MID), int(D_BIG)) == (2, 3, 4) and int(SCAN_X) == 100
W = {int(a): int(b) for a, b in find(COST, r"indexes (\d+) writes per insert (\d+) for 1000 inserts \d+")}
assert W == {0: 1, 1: 2, 3: 4}
NOTX_BAL, NOTX_PAID = find(LOST, r"no transaction: balance (\d+) paid out (\d+) started with 100")[0]
UPD_BAL, UPD_PAID, UPD_REF = find(LOST, r"update with a rule: balance (\d+) paid out (\d+) refused (\d+)")[0]
SESSION = find(WALK, r"session (\S+) is (\w+)")[0]
PAY1 = find(WALK, r"pay 30 ok alice (\d+) bob (\d+)")[0]
PAY2 = find(WALK, r"pay 90 refused alice (\d+) bob (\d+)")[0]
KV_ONE, KV_ALL = find(SHELF, r"key-value lookup reads 1 of (\d+)")[0][0], find(SHELF, r"key-value 'all sessions from berlin' reads (\d+)")[0][0]
SPREAD = find(SHELF, r"spread keys writes per server (\d+) (\d+) (\d+) (\d+)")[0]
TIMED = find(SHELF, r"timestamp-first keys writes per server (\d+) (\d+) (\d+) (\d+)")[0]
TS_TOUCH, TS_CHUNKS = find(SHELF, r"time-series last hour touches (\d+) of (\d+) chunks")[0]
TS_KEEP, TS_DROP, TS_ROWS = find(SHELF, r"time-series keep (\d+) days: dropped (\d+) chunks, not (\d+) rows one by one")[0]
SHELF_OF = dict(find(SHELF, r"(.+) -> (.+)"))
assert SHELF_OF == {"balances": "relational", "sessions": "key-value", "price ticks": "time-series", "event firehose": "wide-column"}
READS, WRITES = find(SCALE, r"one server: reads (\d+) writes (\d+)")[0]
REP_READS, REP_REPLAY = find(SCALE, r"primary plus 3 replicas: each replica reads (\d+) and replays (\d+) writes; primary writes \d+")[0]
STALE, FRESH = find(SCALE, r"replica read after write: before replay (\d+) after replay (\d+)")[0]
SHARD_W = find(SCALE, r"writes per second per shard (\d+) of (\d+)")[0]
CROSS, CROSS_OF, CROSS_PCT = find(SCALE, r"transfers touching two shards (\d+) of (\d+) \((\d+) percent\)")[0]
PER_SEC, USERS, ACTIONS = find(SCALE, r"writes per second ([\d.]+) for (\d+) users at (\d+) writes a day")[0]
assert int(USERS) * int(ACTIONS) == 200_000 and int(CROSS_PCT) == 75 and int(REP_READS) * 3 == int(READS)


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
    """inner sits offset by (dx, dy) and slides home at t_move."""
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


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def coin(x, y, v, r=13):
    return circle(x, y, r, LIME) + txt(x, y + 4.5, v, 13, G, weight=600)


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# small pictures of the four shelves, each about 64 wide and 40 tall, centred on (cx, cy)
def icon_rel(cx, cy, ink=LIME):
    out = ""
    for r in range(3):
        for c in range(3):
            out += rect(cx - 30 + c * 21, cy - 19 + r * 14, 18, 11, ink if r == 0 else LW, 2)
    return out


def icon_kv(cx, cy, ink=LIME):
    return (rect(cx - 31, cy - 10, 20, 20, LW, 4) + txt(cx - 21, cy + 5, "k", 13, G, weight=600)
            + line(f"M{cx - 8} {cy} H{cx + 8} m-6 -5 l6 5 l-6 5", ink, 2.5)
            + rect(cx + 11, cy - 10, 20, 20, ink, 4) + txt(cx + 21, cy + 5, "v", 13, G, weight=600))


def icon_wide(cx, cy, ink=LIME):
    out = ""
    for i in range(4):
        out += rect(cx - 31 + i * 17, cy - 19, 13, 38, ink if i == 1 else LW, 3)
    return out


def icon_ts(cx, cy, ink=LIME):
    return (line(f"M{cx - 31} {cy + 18} H{cx + 31}", MUT, 2)
            + line(f"M{cx - 29} {cy + 8} L{cx - 15} {cy - 4} L{cx - 3} {cy + 4} L{cx + 10} {cy - 14} L{cx + 29} {cy - 6}", ink, 3))


figs = {}

SHELVES4 = [("relational", icon_rel), ("key-value", icon_kv), ("time-series", icon_ts), ("wide-column", icon_wide)]

# ---------- 1 cover ----------
parts = []
for i, (name, icon) in enumerate(SHELVES4):
    x, y = 14 + (i % 2) * 168, 24 + (i // 2) * 108
    parts.append(g("up", 0.2 + 0.25 * i, rect(x, y, 160, 96, P, 12, MID) + icon(x + 80, y + 38) + txt(x + 80, y + 82, name, 14, LW, weight=600)))
parts.append(cap("Pick the shelf by how it is used", 1.6, y=262))
figs["Cover"] = join(*parts)

# ---------- 2 the page that slowed down ----------
t_year, t_now, t_grew, t_what = (T(2, "A year ago", 1.2), T(2, "Now it takes", 3.2), T(2, "The table just grew", 6.4), T(2, "What is the database", 8.6))
OLD_ROWS = 10_000
figs["SlowPage"] = join(
    g("up", 0.2, rect(8, 14, 156, 150, P, 12, MID) + txt(86, 38, "a year ago", 14, MUT, weight=600)),
    g("up", t_year, rect(30, 52, 112, 22, LW, 5) + txt(86, 94, "orders", 13, MUT) + txt(86, 118, n(OLD_ROWS) + " rows", 15, LW, weight=600)),
    g("fade", t_year + 0.5, rect(18, 128, 136, 14, MID, 7) + g("grow", t_year + 0.6, rect(18, 128, 22, 14, LIME, 7))),
    g("fade", t_year + 0.6, txt(86, 158, "instant", 13, LIME, weight=600)),
    g("up", t_now - 0.6, rect(196, 14, 156, 150, P, 12, CORAL) + txt(274, 38, "now", 14, CORAL, weight=600)),
    g("up", t_now - 0.4, rect(216, 50, 116, 22, LW, 5) + rect(216, 76, 116, 22, LW, 5) + txt(274, 118, "orders", 13, MUT)
      + txt(274, 140, n(ROWS) + " rows", 15, LW, weight=600)),
    g("fade", t_now, rect(206, 146, 136, 12, MID, 6) + g("grow", t_now + 0.1, rect(206, 146, 136, 12, CORAL, 6))),
    g("fade", t_now + 0.2, txt(274, 180, "seconds", 13, CORAL, weight=600)),
    g("fade", t_grew, line("M170 96 H190 m-6 -6 l6 6 l-6 6", LIME, 3) + txt(180, 82, "x" + n(int(ROWS) // OLD_ROWS), 12, LIME, weight=600)),
    g("fade", t_grew + 0.2, txt(180, 214, "made-up numbers for the example", 12, MUT)),
    g("pop", t_what, rect(110, 226, 140, 40, CORAL, 10) + txt(180, 252, "what is it doing?", 14, INK, weight=600)),
)

# ---------- 4 four questions ----------
t_ride, t_four, t_read, t_write, t_often, t_wrong = (T(4, "You pick a vehicle", 0.6), T(4, "Ask four things", 4.6), T(4, "What do you read", 5.6),
                                                     T(4, "What do you write", 8.0), T(4, "How many of each", 9.6), T(4, "what must never be wrong", 12.0))
bike = (circle(60, 44, 10, "none", LW, 3) + circle(98, 44, 10, "none", LW, 3) + line("M60 44 L74 24 L90 24 L98 44 M74 24 L82 44 H60", LW, 3))
truck = (rect(236, 18, 56, 28, LW, 4) + rect(294, 28, 24, 18, LW, 4) + circle(252, 50, 7, G, LW, 3) + circle(304, 50, 7, G, LW, 3))
QS = [("Read", "by which field?", "by id", t_read, 8, 76), ("Write", "what, and how big?", "an order", t_write, 188, 76),
      ("How often?", "per second", "reads, writes", t_often, 8, 156), ("Never wrong?", "what must agree", "a balance", t_wrong, 188, 156)]
parts = [g("up", t_ride, bike + txt(80, 70, "a light trip", 12, MUT)), g("up", t_ride + 0.4, truck + txt(264, 70, "a heavy load", 12, MUT)),
         g("fade", t_ride + 1.4, line("M138 34 H214", MID, 3, True) + txt(176, 28, "not the badge", 12, MUT))]
for i, (h, sub, ex, t, x, y) in enumerate(QS):
    parts.append(g("up", t - 0.4, rect(x, y, 164, 70, P, 12, MID) + txt(x + 82, y + 26, h, 16, LW, weight=600)
                   + txt(x + 82, y + 46, sub, 13, MUT) + txt(x + 82, y + 63, ex, 13, LIME, code=True)))
    parts.append(g("fade", t - 0.2, rect(x, y, 164, 70, "none", 12, LIME, 3)))
parts.append(cap("the answers pick the shelf", t_wrong + 2.2, y=262))
figs["FourQuestions"] = join(*parts)

# ---------- 5 scan or jump ----------
t_without, t_index, t_toy, t_grow = (T(5, "Without one", 0.4), T(5, "An index works like", 6.0), T(5, "In our toy tree", 8.8), T(5, "Grow the table", 14.6))
parts = [g("fade", 0.1, txt(10, 22, "no index: read row after row", 13, MUT, "start", weight=600))]
CW, CH = 14, 12
for r in range(4):
    for c in range(24):
        parts.append(rect(10 + c * (CW + 0.4), 30 + r * (CH + 3), CW, CH, MID, 2))
    parts.append(g("grow", t_without + 0.4 + 1.1 * r, rect(10, 30 + r * (CH + 3), 24 * (CW + 0.4) - 0.4, CH, LIME, 2)))
parts.append(g("fade", t_without + 0.3, txt(350, 22, "reads up to " + n(ROWS), 13, LIME, "end", weight=600)))
# the tree: root, three branches, leaves, then the row
parts.append(g("fade", t_index, txt(10, 120, "index: three steps, then the row", 13, MUT, "start", weight=600)))
TY = [132, 168, 204]
for lv in range(3):
    xs = [155] if lv == 0 else ([55, 155, 255] if lv == 1 else [20, 70, 120, 170, 220, 270])
    for x in xs:
        parts.append(g("up", t_index + 0.2 + 0.25 * lv, rect(x, TY[lv], 50 if lv == 2 else 50, 26, P, 6, MID)))
for a, b in [((180, 158), (80, 168)), ((180, 158), (180, 168)), ((180, 158), (280, 168))]:
    parts.append(g("fade", t_index + 0.3, line(f"M{a[0]} {a[1]} L{b[0]} {b[1]}", MID, 2)))
for a, b in [((80, 194), (45, 204)), ((80, 194), (95, 204)), ((180, 194), (145, 204)), ((180, 194), (195, 204)), ((280, 194), (245, 204)), ((280, 194), (295, 204))]:
    parts.append(g("fade", t_index + 0.5, line(f"M{a[0]} {a[1]} L{b[0]} {b[1]}", MID, 2)))
walk_t = [t_index + 1.4 + 0.6 * i for i in range(4)]
parts += [g("fade", walk_t[0], rect(155, 132, 50, 26, LIME, 6) + txt(180, 150, "root", 12, G, weight=600)),
          g("fade", walk_t[1], rect(155, 168, 50, 26, LIME, 6) + txt(180, 186, "branch", 12, G, weight=600)),
          g("fade", walk_t[2], rect(170, 204, 50, 26, LIME, 6) + txt(195, 222, "leaf", 12, G, weight=600)),
          g("pop", walk_t[3], rect(250, 236, 100, 26, LIME, 6) + txt(300, 254, "the row", 13, G, weight=600) + line("M220 222 L250 246", LIME, 2.5)),
          g("fade", t_toy, txt(10, 254, FANOUT + " keys per node (toy)", 12, MUT, "start")),
          cap(f"x{SCAN_X} the rows: one step more", t_grow, y=284)]
figs["ScanOrJump"] = join(*parts)

# ---------- 6 index cost ----------
t_book, t_each, t_none, t_one, t_three, t_only = (T(6, "Add a page", 0.4), T(6, "Each insert writes", 4.4), T(6, "one write with no index", 7.4),
                                                  T(6, "two with one", 9.6), T(6, "four with three", 11.2), T(6, "Index what you search", 13.0))
t_row, t_entry = T(6, "writes the row", 5.0), T(6, "an entry in every index", 6.4)
# (indexes, x, coin drops, table lights, first index lights, badge pops)
cols = [(0, 8, t_none - 1.0, t_none - 0.4, 0, t_none + 0.2), (1, 128, t_one - 1.2, t_one - 0.6, t_one - 0.2, t_one + 0.4),
        (3, 248, t_each - 0.2, t_row, t_entry, t_three + 0.2)]
parts = []
for k, x, t_coin, t_tab, t_idx, t_badge in cols:
    w = W[k]
    title = "no index" if k == 0 else (f"{k} index" if k == 1 else f"{k} indexes")
    parts.append(g("up", 0.3 + 0.1 * k, txt(x + 52, 18, title, 14, LW, weight=600) + rect(x, 60, 104, 32, LW, 8) + txt(x + 52, 81, "table", 14, G, weight=600)))
    for j in range(k):
        parts.append(g("up", 0.5 + 0.1 * j, rect(x, 100 + 34 * j, 104, 28, P, 8, MID) + txt(x + 52, 119 + 34 * j, "index " + "ABC"[j], 13, MUT)))
    # a new row arrives, lands in the table, and then one entry goes into every index
    parts.append(g("fade", t_coin, g("drop", t_coin, coin(x + 52, 40, "new", 13))))
    parts.append(g("pop", t_tab, rect(x, 60, 104, 32, "none", 8, LIME, 3)))
    for j in range(k):
        parts.append(g("pop", t_idx + 0.5 * j, rect(x, 100 + 34 * j, 104, 28, "none", 8, LIME, 3)))
    ink = INK if k == 3 else G
    parts.append(g("pop", t_badge, rect(x + 12, 208, 80, 46, CORAL if k == 3 else (LIME if k == 0 else LW), 10) + txt(x + 52, 230, str(w), 20, ink, weight=600)
                   + txt(x + 52, 247, "write" if w == 1 else "writes", 13, ink, weight=600)))
parts.append(cap("index what you search, no more", t_only, y=284))
figs["IndexCost"] = join(*parts)

# ---------- 7 relational ----------
PX, PY, PW, PH = 40, 48, 280, 82          # the main database box: the same place in every card that shows it
START_A, START_B = 100, 50
RA, RB = PY + 28, PY + 54                 # the Alice and Bob rows
t_money, t_trans, t_rule, t_join, t_both = (T(7, "Money and relationships", 0.4), T(7, "A transaction bundles", 2.6), T(7, "A rule can forbid", 6.4),
                                            T(7, "A join combines", 9.0), T(7, "When Alice pays Bob", 11.6))


def main_box(label, t=0.2, stroke=LW):
    return g("up", t, rect(PX, PY, PW, PH, P, 12, stroke) + txt(PX + 14, PY + 20, label, 14, LW, "start", weight=600))


def row(y, who, t):
    return g("up", t, rect(PX + 12, y, PW - 24, 24, MID, 6) + txt(PX + 24, y + 17, who, 14, LW, "start", weight=600))


def val(y, v, color=LW, size=15):
    return txt(PX + PW - 24, y + 17, v, size, color, "end", weight=600)


parts = [
    g("up", t_trans, pill(8, 10, 108, 28, "transaction", P, LIME, LW, 13)),
    g("up", t_rule, pill(126, 10, 108, 28, "rule", P, LIME, LW, 13)),
    g("up", t_join, pill(244, 10, 108, 28, "join", P, LIME, LW, 13)),
    main_box("relational", t_money), row(RA, "Alice", t_money + 0.3), row(RB, "Bob", t_money + 0.5),
    # a bracket round both rows: begin ... commit
    drawn(f"M{PX - 4} {RA - 2} H{PX - 12} V{RB + 26} H{PX - 4}", t_trans + 0.5, LIME, 3),
    g("fade", t_rule + 0.2, txt(180, 152, "rule: a balance is never below zero", 13, LIME, weight=600)),
    # the transfer: both numbers change at one moment
    g("out", t_both + 0.9, g("fade", t_money + 0.6, val(RA, START_A) + val(RB, START_B))),
    g("fade", t_both + 1.1, val(RA, PAY1[0], LIME) + val(RB, PAY1[1], LIME)),
    g("out", t_both + 1.2, g("fade", t_both - 0.4, move(t_both, 0, -26, coin(PX + PW - 100, RB + 12, 30, 11)))),
]
parts = [p for p in parts if p]
# join: two small tables that meet on a shared id
parts += [
    g("up", t_join, rect(20, 170, 140, 70, P, 10, MID) + txt(90, 188, "users", 13, MUT, weight=600)
      + txt(34, 210, "1  Alice", 13, LW, "start", code=True) + txt(34, 230, "2  Bob", 13, LW, "start", code=True)),
    g("up", t_join + 0.2, rect(200, 170, 140, 70, P, 10, MID) + txt(270, 188, "orders", 13, MUT, weight=600)
      + txt(214, 210, "order 7  of 1", 13, LW, "start", code=True) + txt(214, 230, "order 8  of 2", 13, LW, "start", code=True)),
    drawn("M162 206 C180 206 180 206 198 206", t_join + 0.7, LIME, 3), drawn("M162 226 C180 226 180 226 198 226", t_join + 0.9, LIME, 3),
    cap("agree together, or not at all", t_both + 1.6, y=270),
]
figs["RelationalShelf"] = join(*parts)

# ---------- 8 key-value ----------
t_ask, t_jump, t_exp, t_berlin, t_every, t_limit = (T(8, "A session store asks", 0.4), T(8, "It jumps straight", 3.6), T(8, "expire by themselves", 6.4),
                                                    T(8, "which sessions come from Berlin", 9.2), T(8, "must check every one", 11.6), T(8, "also the limit", 13.4))
SES = [("s-91f2", "Berlin"), ("s-17c0", "Paris"), ("s-5d3a", "Berlin"), ("s-c8e4", "Paris"), ("s-02b7", "Paris"), ("s-9e61", "Berlin")]
RX, RY, RH = 132, 30, 28
parts = [g("up", 0.2, txt(RX + 110, 20, "sessions: key, city", 13, MUT, weight=600))]
for i, (k, city) in enumerate(SES):
    y = RY + i * RH
    inner = rect(RX, y, 220, RH - 4, P, 6, MID) + txt(RX + 12, y + 18, k, 13, LW, "start", code=True) + txt(RX + 208, y + 18, city, 13, MUT, "end")
    if i == 4:
        inner = g("gone", t_exp, inner)
    parts.append(g("up", 0.3 + 0.08 * i, inner))
parts += [
    g("up", t_ask, pill(8, 40, 108, 30, "get s-91f2", P, LIME, LW, 13, True)),
    drawn("M118 55 C124 55 124 44 132 44", t_jump, LIME, 3),
    g("pop", t_jump + 0.3, rect(RX, RY, 220, RH - 4, "none", 6, LIME, 3)),
    g("pop", t_jump + 0.6, pill(8, 82, 108, 30, "alice", LIME, LIME, G, 15)),
    g("fade", t_exp + 0.3, txt(RX + 110, RY + 6 * RH + 14, "timers clear old sessions", 12, CORAL)),
]
parts = [p for p in parts if p]
# scan: every row is looked at, one after another
for i in range(6):
    parts.append(during(t_berlin + 0.3 + 0.38 * i, t_berlin + 0.3 + 0.38 * (i + 1), rect(RX, RY + i * RH, 220, RH - 4, "none", 6, CORAL, 3)))
for i in (0, 2, 5):
    parts.append(g("fade", t_berlin + 2.7, rect(RX + 150, RY + i * RH + 2, 66, RH - 8, LIME, 4) + txt(RX + 183, RY + i * RH + 18, "Berlin", 13, G, weight=600)))
parts += [
    g("out", t_berlin, g("fade", t_jump + 0.8, txt(62, 140, "reads 1", 14, LIME, weight=600) + txt(62, 158, "of " + n(KV_ONE), 12, MUT))),
    g("fade", t_every - 0.3, txt(62, 140, "reads", 14, CORAL, weight=600) + txt(62, 160, n(KV_ALL), 15, CORAL, weight=600)),
    cap("the strength is also the limit", t_limit, y=270),
]
figs["KeyValueShelf"] = join(*parts)

# ---------- 9 wide-column ----------
t_table, t_cut, t_one, t_spread, t_bt, t_time, t_last = (T(9, "Picture a huge table", 0.4), T(9, "cut into ranges", 2.4), T(9, "served by one machine", 4.4),
                                                         T(9, "so writes spread out", 6.0), T(9, "Bigtable works this way", 8.0), T(9, "Start keys with the time", 11.6),
                                                         T(9, "hits the last range", 13.6))
BX = [8, 96, 184, 272]
parts = [
    g("fade", 0.2, txt(10, 20, "row keys, sorted", 13, MUT, "start", weight=600)),
    g("up", t_table, rect(10, 28, 340, 20, LW, 5)),
]
for i, x in enumerate(BX):
    parts.append(g("fade", t_cut + 0.2 * i, line(f"M{10 + 85 * i} 28 V48", G, 3) if i else ""))
    parts.append(g("up", t_cut + 0.3 + 0.15 * i, rect(x, 64, 80, 100, P, 10, MID) + txt(x + 40, 84, f"range {i + 1}", 13, LW, weight=600)
                   + txt(x + 40, 102, "one machine", 12, MUT)))
parts = [p for p in parts if p]
for i, x in enumerate(BX):
    for j in range(3):
        parts.append(g("fade", t_spread + 0.25 * j + 0.1 * i, g("drop", t_spread + 0.25 * j + 0.1 * i, circle(x + 20 + 20 * j, 128 + 14 * (j % 2), 6, LIME))))
    # counts of writes per range, out of 100,000
    parts.append(g("out", t_time, g("fade", t_spread + 0.6, txt(x + 40, 190, n(SPREAD[i]), 16, LIME, weight=600))))
    last = i == 3
    parts.append(g("fade", t_time + 0.4, txt(x + 40, 190, n(TIMED[i]), 16, CORAL if last else MUT, weight=600)))
parts += [
    g("fade", t_spread + 0.8, txt(180, 212, "writes per range, of " + n(sum(int(v) for v in SPREAD)), 12, MUT)),
    g("fade", t_bt, rect(60, 224, 240, 28, P, 8, LIME) + txt(180, 243, "transactions: one row only", 13, LIME, weight=600)),
    g("fade", t_time + 0.2, rect(272, 64, 80, 100, "none", 10, CORAL, 4)),
    g("fade", t_time - 0.2, txt(180, 270, "", 13)),
    g("fade", t_last, txt(180, 280, "a key that starts with the time", 14, CORAL, weight=600)),
]
figs["WideColumnShelf"] = join(*parts)

# ---------- 10 time-series ----------
t_in, t_chunks, t_toy, t_hour, t_old = (T(10, "Price ticks and metrics", 0.4), T(10, "cuts data into chunks", 3.4), T(10, "In our toy model", 6.0),
                                        T(10, "The last hour touches", 8.4), T(10, "old data leaves", 11.8))
tick_path = "M12 56 L34 40 L56 50 L80 28 L104 44 L128 32 L152 52 L176 36 L200 46 L224 24 L248 40 L272 30 L296 48 L320 34 L346 42"
nch = int(TS_CHUNKS)
parts = [
    g("fade", 0.2, txt(10, 20, "ticks arrive in time order", 13, MUT, "start", weight=600)),
    drawn(tick_path, t_in + 0.4, LIME, 3),
]
for i in range(nch):
    x = 10 + 34 * i
    inner = rect(x, 100, 30, 70, LW, 5) + txt(x + 15, 190, str(i + 1), 12, MUT)
    parts.append(g("pop", t_chunks + 0.12 * i, g("out", t_old + 0.25 * i, inner) if i < int(TS_DROP) else inner))
parts += [
    g("fade", t_toy, txt(180, 90, "one chunk = one day (toy)", 12, MUT)),
    g("fade", t_hour - 0.2, drawn(f"M{10 + 34 * (nch - 1) + 15} 92 V98", t_hour, LIME, 3)),
    g("pop", t_hour, rect(10 + 34 * (nch - 1) - 2, 98, 34, 74, "none", 6, LIME, 4)),
    g("fade", t_hour + 0.2, pill(188, 212, 160, 28, f"last hour: {TS_TOUCH} of {TS_CHUNKS} chunks", P, LIME, LIME, 12)),
]
for i in range(int(TS_DROP)):
    parts.append(g("fade", t_old + 0.25 * i, rect(10 + 34 * i - 2, 98, 34, 74, "none", 6, CORAL, 2.5, True)))
parts += [
    g("fade", t_old + 0.9, txt(10, 232, f"dropped {TS_DROP} chunks, not", 13, CORAL, "start", weight=600) + txt(10, 252, f"{n(TS_ROWS)} rows one by one", 13, CORAL, "start", weight=600)),
    cap("time in, time out", t_old + 1.8, y=280),
]
figs["TimeSeriesShelf"] = join(*parts)

# ---------- 11 shelves ----------
t_sort, t_bal, t_ses, t_tick, t_fire, t_pick = (T(11, "Now sort", 0.4), T(11, "Balances must agree", 1.6), T(11, "Sessions are fetched", 4.8),
                                                T(11, "Price ticks arrive", 7.6), T(11, "A firehose of events", 10.0), T(11, "The workload picks", 13.0))
ICONS = dict(zip(["relational", "key-value", "time-series", "wide-column"], [icon_rel, icon_kv, icon_ts, icon_wide]))
CUES = {"balances": t_bal, "sessions": t_ses, "price ticks": t_tick, "event firehose": t_fire}
parts = []
for i, (work, shelf) in enumerate(SHELF_OF.items()):
    y = 14 + 62 * i
    parts.append(g("up", 0.2 + 0.12 * i, rect(8, y, 344, 52, P, 12, MID) + ICONS[shelf](46, y + 26) + txt(88, y + 31, shelf, 15, LW, "start", weight=600)))
    parts.append(g("fade", CUES[work] - 0.3, g("move", CUES[work] - 0.3, rect(232, y + 8, 112, 36, LW, 8) + txt(288, y + 31, work, 13, G, weight=600), ";--dx:150px")))
    parts.append(g("pop", CUES[work] + 0.9, rect(8, y, 344, 52, "none", 12, LIME, 3)))
parts.append(cap("the workload picks the shelf", t_pick, y=280))
figs["Shelves"] = join(*parts)

# ---------- 12 replicas ----------
t_def, t_nums, t_replay, t_behind, t_stale = (T(12, "A replica is a copy", 0.4), T(12, "With made-up numbers", 4.4), T(12, "every copy still replays", 9.2),
                                              T(12, "runs a little behind", 11.4), T(12, "can be stale", 13.8))
RXS = [8, 128, 248]
parts = [
    g("up", 0.2, rect(100, 8, 160, 50, P, 12, LW) + txt(130, 29, "main", 14, LW, "start", weight=600) + txt(130, 47, "Alice", 12, MUT, "start")),
    g("fade", 0.4, pill(8, 20, 76, 26, WRITES + " writes", P, MID, LW, 12) + line("M86 33 H98 m-6 -5 l6 5 l-6 5", LW, 2.5)),
    g("out", t_behind, g("fade", 0.5, txt(250, 47, str(STALE), 15, LW, "end", weight=600))),
    g("fade", t_behind + 0.3, txt(250, 47, str(FRESH), 15, LIME, "end", weight=600)),
]
for i, x in enumerate(RXS):
    parts.append(g("up", t_def + 0.2 * i, rect(x, 100, 104, 82, P, 10, MID) + txt(x + 52, 119, f"copy {i + 1}", 13, LW, weight=600)))
    parts.append(g("fade", t_def + 0.6 + 0.2 * i, line(f"M{180 + (x + 52 - 180) * 0.2:g} 58 L{x + 52} 98", MID, 2.5, True)))
    parts.append(g("fade", t_nums + 0.3 * i, txt(x + 52, 137, f"reads {REP_READS}", 13, LIME, weight=600)))
    parts.append(g("fade", t_replay + 0.3 * i, txt(x + 52, 155, f"replays {REP_REPLAY}", 13, CORAL, weight=600)))
    parts.append(g("fade", t_nums + 1.6, line(f"M{x + 52} 212 V186 m-6 8 l6 -8 l6 8", LIME, 2.5)))
parts = [p for p in parts if p]
parts += [
    g("fade", t_nums, rect(60, 214, 240, 28, P, 8, LIME) + txt(180, 233, f"app: {n(READS)} reads a second", 13, LIME, weight=600)),
    # one copy shows an old balance for a moment, then catches up
    g("out", t_stale + 1.4, g("fade", t_behind + 0.4, txt(RXS[0] + 52, 173, f"Alice {STALE}", 13, CORAL, weight=600))),
    g("fade", t_stale + 1.7, txt(RXS[0] + 52, 173, f"Alice {FRESH}", 13, LIME, weight=600)),
    g("out", t_stale + 1.4, g("pop", t_stale, rect(RXS[0], 100, 104, 82, "none", 10, CORAL, 3))),
    g("fade", t_stale + 0.2, txt(180, 270, "stale for a moment", 14, CORAL, weight=600)),
]
figs["Replicas"] = join(*parts)

# ---------- 13 shards ----------
t_split, t_cab, t_qtr, t_pay, t_none, t_toy, t_three = (T(13, "split the rows by key", 0.6), T(13, "four filing cabinets", 2.6), T(13, "takes a quarter", 4.4),
                                                        T(13, "a payment between two users", 6.4), T(13, "no single database keeps", 9.4), T(13, "In our toy model", 12.0),
                                                        T(13, "three in four", 13.4))
parts = [g("fade", 0.3, pill(8, 8, 120, 30, f"{WRITES} writes a second", P, MID, LW, 12))]
for i, x in enumerate(BX):
    parts.append(g("up", t_split + 0.15 * i, rect(x, 56, 80, 70, P, 10, MID) + txt(x + 40, 76, f"shard {i + 1}", 13, LW, weight=600)))
    parts.append(g("fade", t_cab + 0.1 * i, line(f"M68 40 L{x + 40} 54", MID, 2.5, True)))
    parts.append(g("fade", t_qtr + 0.2 * i, txt(x + 40, 100, f"{SHARD_W[0]} a second", 13, LIME, weight=600)))
parts += [
    g("fade", t_cab, line("M128 22 H134", MID, 2.5)),
    g("pop", t_pay, pill(BX[0], 136, 80, 26, "Alice", LW, LW, G, 14) + pill(BX[2], 136, 80, 26, "Bob", LW, LW, G, 14)),
    drawn(f"M{BX[0] + 40} 164 C{BX[0] + 40} 206 {BX[2] + 40} 206 {BX[2] + 40} 164", t_pay + 0.6, CORAL, 3),
    g("pop", t_none, pill(78, 190, 164, 26, "no single transaction", INK, CORAL, CORAL, 13)),
    g("fade", t_three, rect(10, 230, 340, 28, LIME, 8) + g("grow", t_three + 0.2, rect(10, 230, 340 * int(CROSS_PCT) // 100, 28, CORAL, 8))
      + txt(10 + 340 * int(CROSS_PCT) / 200, 249, f"{CROSS_PCT}% touch two shards", 13, INK, weight=600) + txt(10 + 340 * (1 + int(CROSS_PCT) / 100) / 2, 249, f"{100 - int(CROSS_PCT)}%", 13, G, weight=600)),
    g("fade", t_toy, txt(180, 280, "toy model: " + n(CROSS_OF) + " random transfers", 12, MUT)),
]
figs["Shards"] = join(*parts)

# ---------- 14 the pay walk ----------
t_find, t_trx, t_moves, t_try, t_below, t_undone = (T(14, "The app finds", 0.4), T(14, "Then one transaction", 3.4), T(14, "moves thirty", 5.2),
                                                    T(14, "Alice tries to pay ninety", 8.6), T(14, "go below zero", 11.4), T(14, "undone", 14.0))
SKEY, SWHO = SESSION
parts = [
    g("up", t_find, rect(8, 8, 344, 30, P, 8, LIME) + txt(18, 28, "key-value", 13, MUT, "start") + txt(342, 28, f"{SKEY} is {SWHO}", 14, LIME, "end", code=True, weight=600)),
    main_box("relational", 0.3), row(RA, "Alice", 0.4), row(RB, "Bob", 0.5),
    g("out", t_moves + 0.9, g("fade", 0.6, val(RA, START_A) + val(RB, START_B))),
    g("fade", t_trx - 0.2, drawn(f"M{PX - 4} {RA - 2} H{PX - 12} V{RB + 26} H{PX - 4}", t_trx, LIME, 3)),
    g("out", t_moves + 1.2, g("fade", t_moves - 0.4, move(t_moves, 0, -26, coin(PX + PW - 100, RB + 12, 30, 11)))),
    g("fade", t_moves + 1.1, val(RA, PAY1[0], LIME) + val(RB, PAY1[1], LIME)),
    # the second payment tries, breaks the rule, and is undone
    g("out", t_undone, g("fade", t_try + 0.3, rect(PX + 12, RA, PW - 24, 24, MID, 6) + txt(PX + 24, RA + 17, "Alice", 14, LW, "start", weight=600) + val(RA, int(PAY1[0]) - 90, CORAL))),
]
steps = [(t_find + 0.6, tick, "find Alice by her session key", LIME, LW), (t_moves + 1.4, tick, "pay 30: commit", LIME, LW),
         (t_below + 0.3, lambda x, y, c, w: cross(x, y, 7, c, w), "pay 90: rule broken, undone", CORAL, CORAL)]
for i, (t, mark, label, c, tc) in enumerate(steps):
    y = 160 + 34 * i
    parts.append(g("up", t, rect(8, y, 344, 28, P, 8, c) + mark(30, y + 14, c, 3) + txt(50, y + 19, label, 14, tc, "start", weight=600)))
parts.append(g("fade", t_undone + 0.4, txt(180, 280, f"Alice {PAY2[0]}, Bob {PAY2[1]}: nothing changed", 14, LIME, weight=600)))
figs["PayWalk"] = join(*parts)

# ---------- 15 do the math ----------
t_users, t_two, t_made, t_shard, t_est, t_add = (T(15, "Ten thousand users", 0.4), T(15, "about two writes", 4.4), T(15, "numbers are made up", 6.0),
                                                 T(15, "Sharding that load", 8.6), T(15, "Run the estimates", 12.2), T(15, "from part two first", 13.6))
per_day = int(USERS) * int(ACTIONS)
parts = [
    g("up", t_users, pill(8, 12, 150, 34, f"{n(USERS)} users", P, LW, LW, 15) + txt(180, 36, "×", 20, LIME, weight=600) + pill(200, 12, 152, 34, f"{ACTIONS} writes a day", P, LW, LW, 14)),
    g("up", t_users + 1.4, rect(8, 62, 150, 34, LW, 8) + txt(83, 85, f"{n(per_day)} a day", 15, G, weight=600) + txt(180, 86, "÷", 20, LIME, weight=600)
      + pill(200, 62, 152, 34, "86,400 seconds", P, LW, LW, 14)),
    g("pop", t_two, rect(60, 112, 240, 50, LIME, 12) + txt(180, 145, f"about {PER_SEC} writes a second", 17, G, weight=600)),
    g("fade", t_made, txt(180, 182, "made-up numbers for the example", 12, MUT)),
    g("up", t_shard, rect(8, 196, 164, 50, P, 10, CORAL) + txt(90, 217, "4 shards", 15, LW, weight=600) + txt(90, 236, "split transactions", 12, MUT) + cross(150, 207, 8, CORAL, 4)),
    g("up", t_est, rect(188, 196, 164, 50, P, 10, LIME) + txt(270, 217, "estimate first", 15, LW, weight=600) + txt(270, 236, "scale when numbers ask", 12, MUT) + tick(332, 207, LIME, 3.5)),
    cap("scale when the numbers ask", t_add, y=276),
]
figs["DoTheMath"] = join(*parts)

# ---------- 16 both requests win ----------
t_say, t_alice, t_two2, t_read, t_yes, t_write, t_out, t_rel, t_wait, t_ref = (
    T(16, "Say a store only", 0.4), T(16, "Alice has one hundred", 2.2), T(16, "two requests each withdraw", 4.0), T(16, "Both read one hundred", 6.2),
    T(16, "both say yes", 8.0), T(16, "each writes twenty", 9.2), T(16, "One hundred sixty", 11.0), T(16, "A relational update", 13.0),
    T(16, "The second waits", 15.2), T(16, "the rule refuses it", 17.2))
parts = [
    g("up", t_alice, rect(120, 8, 120, 40, P, 10, LW) + txt(136, 33, "Alice", 14, LW, "start", weight=600)),
    g("out", t_write + 0.6, g("fade", t_alice + 0.2, txt(226, 34, "100", 18, LW, "end", weight=600))),
    g("fade", t_write + 0.9, txt(226, 34, str(NOTX_BAL), 18, CORAL, "end", weight=600)),
]
for i, x in enumerate([8, 188]):
    parts.append(g("up", t_two2 + 0.3 * i, rect(x, 58, 164, 78, P, 10, MID) + txt(x + 82, 76, f"request {i + 1}", 13, LW, weight=600)))
    parts.append(g("fade", t_read + 0.2 * i, txt(x + 14, 96, "read 100", 13, LIME, "start", code=True)))
    parts.append(g("fade", t_yes + 0.2 * i, txt(x + 14, 114, "enough: yes", 13, LIME, "start") + tick(x + 140, 109, LIME, 3)))
    parts.append(g("fade", t_write + 0.2 * i, txt(x + 14, 131, "write 20", 13, CORAL, "start", code=True)))
parts += [
    g("pop", t_out, rect(90, 144, 180, 28, CORAL, 8) + txt(180, 163, f"{NOTX_PAID} out, only 100 there", 13, INK, weight=600)),
    g("up", t_rel, rect(8, 182, 344, 76, P, 12, LIME) + txt(20, 202, "relational update with a rule", 13, LIME, "start", weight=600)),
    g("fade", t_wait, txt(20, 222, "second one waits, starts from 20", 13, LW, "start")),
    g("fade", t_ref, txt(20, 244, "rule: below zero, refused", 13, LW, "start") + cross(232, 239, 7, CORAL, 3.5) + txt(342, 244, f"{UPD_PAID} out", 14, LIME, "end", weight=600)),
]
figs["BothWin"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
