"""Generate the os-file-descriptors short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-file-descriptors/figures.py src/components/shorts/figures/os-file-descriptors
Every count comes from sims/*.out, which scripts/lang/check.py checks. Animation timings come from the
narration's word timings in public/shorts/os-file-descriptors/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "os-file-descriptors"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n")
              if re.match(r"  (- |  )title:", l)]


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
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


NODE, LEAK, TABLE = read("node"), read("leak"), read("table")
LIMIT = int(one(NODE, r"limit (\d+)")[0])
STD, LISTEN, DB, PEERS = map(int, one(NODE, r"std (\d+) listen (\d+) database (\d+) peers (\d+)"))
ROOM = int(one(NODE, r"room for wallets (\d+)")[0])
SERVED, FAILS, APP_HOLDS = map(int, one(LEAK, r"leak: (\d+) calls served, call (\d+) fails, then all fail; app holds (\d+)"))
CLOSED_CALLS, CLOSED_PEAK = map(int, one(LEAK, r"close: (\d+) calls served, at most (\d+) slot in use"))
LASTS = [(int(a), int(b)) for a, b in re.findall(r"limit (\d+) -> (\d+) calls", one(LEAK, r"leak lasts: (.*)")[0])]
IDLE, IDLE_CALLS, IDLE_PEAK = map(int, one(LEAK, r"idle close after (\d+): (\d+) calls served, at most (\d+) wallet slots"))
FD_DB, FD_PEER, FD_PIPE = map(int, one(TABLE, r"database file (\d+), peer socket (\d+), pipe (\d+)"))
CLOSED, REUSED = map(int, one(TABLE, r"closed (\d+), next open gets (\d+)"))
assert LIMIT == 32 and STD + LISTEN + DB + PEERS + ROOM == LIMIT


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 3"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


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


def tick(x, y, r=7, color=LIME, w=3.5):
    return line(f"M{x - r:g} {y:g} l{r * .6:g} {r * .7:g} l{r * 1.3:g} {-r * 1.4:g}", color, w)


# ---------- the table: thirty two rows drawn as a grid, the same picture card after card ----------
KINDS = {  # fill, ink, stroke
    "std": (MID, LW, MUT),
    "listen": (MID, LW, LIME),
    "db": (LW, G, None),
    "peer": (LIME, G, None),
    "wallet": (WHITE, G, None),
    "bad": (CORAL, INK, None),
}
BASE = ["std"] * STD + ["listen"] * LISTEN + ["db"] * DB + ["peer"] * PEERS
assert len(BASE) == LIMIT - ROOM


class Grid:
    def __init__(self, x0=20, y0=56, cw=37, ch=28, gap=3.4, cols=8, fs=12):
        self.x0, self.y0, self.cw, self.ch, self.gap, self.cols, self.fs = x0, y0, cw, ch, gap, cols, fs

    def pos(self, n):
        return (self.x0 + (n % self.cols) * (self.cw + self.gap), self.y0 + (n // self.cols) * (self.ch + self.gap))

    def mid(self, n):
        x, y = self.pos(n)
        return x + self.cw / 2, y + self.ch / 2

    def bottom(self):
        return self.y0 + (LIMIT // self.cols) * (self.ch + self.gap) - self.gap

    def empty(self):
        out = []
        for n in range(LIMIT):
            x, y = self.pos(n)
            out.append(rect(x, y, self.cw, self.ch, P, 5, MID, 1.5))
            out.append(txt(x + self.cw / 2, y + self.ch / 2 + 4.3, n, self.fs, MUT, code=True))
        return "".join(out)

    def cell(self, n, kind):
        fill, ink, stroke = KINDS[kind]
        x, y = self.pos(n)
        return (rect(x, y, self.cw, self.ch, fill, 5, stroke, 2)
                + txt(x + self.cw / 2, y + self.ch / 2 + 4.3, n, self.fs, ink, code=True, weight=600))

    def ring(self, n, color=LIME):
        x, y = self.pos(n)
        return rect(x - 1.5, y - 1.5, self.cw + 3, self.ch + 3, "none", 6, color, 2.5)


GRID = Grid()


def legend(y, items, x=14, step=None):
    out = []
    step = step or 332 / len(items)
    for i, (kind, label) in enumerate(items):
        fill, _, stroke = KINDS[kind]
        lx = x + i * step
        out.append(rect(lx, y - 10, 12, 12, fill, 3, stroke, 2) + txt(lx + 17, y, label, 12, LW, "start"))
    return "".join(out)


ALL_LEGEND = [("std", "std"), ("listen", "listen"), ("db", "database"), ("peer", "peers"), ("wallet", "wallets")]
figs = {}

# ---------- cover: a full table, a newcomer turned away ----------
cells = "".join(GRID.cell(n, (BASE + ["wallet"] * ROOM)[n]) for n in range(LIMIT))
figs["Cover"] = "\n".join([
    pill(118, 8, 124, 32, "new peer N2", P, CORAL, LW, 14),
    cross(262, 24, 9),
    rect(12, 48, 336, 138, "none", 12, MUT, 1.5),
    cells,
    pill(52, 208, 256, 36, "Too many open files", CORAL, None, INK, 16),
    txt(180, 274, "Every row in the table is taken", 14, LIME, weight=600),
])

# ---------- card 2: old peers talk, the new one is turned away ----------
t_old = T(2, "old peers still send", 1.5)
t_new = T(2, "new peer cannot", 3.5)
t_calls = T(2, "some wallet calls", 4.8)
t_log = T(2, "log says", 6.0)
t_mem = T(2, "Memory and disk", 7.5)
t_what = T(2, "What ran out", 9.0)
parts = [rect(138, 56, 84, 112, P, 12, LW, 2.5), txt(180, 88, "N1", 22, LW, weight=700), txt(180, 108, "chain node", 12, MUT)]
for i, y in enumerate((62, 102, 142)):
    parts.append(pill(10, y - 4, 72, 26, f"peer {i + 1}", P, LIME, LW, 12))
    parts.append(line(f"M84 {y + 9} H136", MID, 2))
    parts.append(g("fade", t_old + 0.2 * i, move(t_old + 0.2 * i, -38, 0, circle(122, y + 9, 6, LIME))))
parts.append(g("pop", t_new, pill(278, 66, 74, 28, "new N2", P, CORAL, LW, 12)))
parts.append(g("fade", t_new + 0.5, line("M276 80 H234", CORAL, 3) + cross(231, 80, 7)))
parts.append(g("pop", t_calls, pill(278, 128, 74, 28, "wallet", P, MUT, LW, 12)))
parts.append(g("fade", t_calls + 0.4, line("M276 142 H234", CORAL, 3, True) + cross(231, 142, 7)))
parts.append(g("up", t_log, rect(20, 188, 320, 38, P, 8, CORAL, 2) + txt(34, 212, "log: too many open files", 13, CORAL, "start", True, 600)))
parts.append(g("fade", t_mem, txt(100, 252, "memory", 13, LW) + tick(136, 247, 6) + txt(212, 252, "disk", 13, LW) + tick(240, 247, 6)))
parts.append(cap("What ran out?", t_what, 284, LIME, 17))
figs["TwoFaces"] = "\n".join(parts)

# ---------- card 4: coat check tickets ----------
t_ask = T(4, "asks the kernel", 0.8)
t_back = T(4, "hands back", 4.0)
t_ticket = T(4, "coat check ticket", 7.0)
t_show = T(4, "shows the ticket", 9.0)
t_files = T(4, "Files sockets", 11.5)
t_sock = T(4, "sockets to peers", 12.0)
t_pipe = T(4, "and pipes", 13.0)
parts = [rect(8, 38, 96, 190, P, 12, LW, 2), txt(56, 62, "N1", 18, LW, weight=700),
         rect(256, 38, 96, 190, MID, 12, LIME, 2), txt(304, 62, "kernel", 15, LW, weight=700), txt(304, 80, "the clerk", 12, MUT)]
parts.append(g("fade", t_ask, pill(112, 46, 136, 28, "open this file", P, MUT, LW, 12) + line("M108 90 H250 m-8 -6 l8 6 l-8 6", LW, 2.5)))
rows = [(FD_DB, "database file", t_back, 104), (FD_PEER, "peer socket", t_sock, 144), (FD_PIPE, "pipe", t_pipe, 184)]
for num, label, t, y in rows:
    parts.append(g("fade", t, pill(264, y, 80, 30, label.replace("database ", "db "), P, MUT, LW, 12)))
    ticket = (rect(34, y, 44, 30, LIME, 6) + txt(56, y + 21, num, 17, G, code=True, weight=700))
    parts.append(g("fade", t + 0.2, move(t + 0.2, 210, 0, ticket)))
parts.append(g("fade", t_ticket, txt(180, 130, "a ticket,", 14, LIME, weight=600) + txt(180, 148, "not the coat", 14, LIME, weight=600)))
parts.append(g("fade", t_show, drawn("M108 213 H176 m-8 -6 l8 6 l-8 6", t_show, LIME, 3) + txt(180, 236, f"N1 asks with number {FD_DB}", 13, LW)))
parts.append(cap("A small number: a file descriptor", t_back + 1.0, 282, LIME, 14))
figs["CoatTickets"] = "\n".join(parts)

# ---------- card 5: the rows of the table ----------
t_table = T(5, "keeps a table", 0.6)
t_012 = T(5, "Rows zero", 4.5)
t_low = T(5, "lowest free", 7.5)
t_close = T(5, "Close row four", 9.5)
t_again = T(5, "gets four again", 11.5)
labels = ["input", "output", "errors", "database file", "peer socket", "pipe"]
parts = [txt(180, 24, "N1's descriptor table", 14, LW, weight=600), txt(78, 50, "number", 12), txt(226, 50, "points to", 12)]
for n, label in enumerate(labels + ["", ""]):
    y = 58 + n * 26
    parts.append(rect(56, y, 44, 22, P, 5, MID, 1.5) + txt(78, y + 16, n, 13, MUT, code=True))
    parts.append(rect(108, y, 236, 22, P, 5, MID, 1.5))
for n, label in enumerate(labels):
    y = 58 + n * 26
    kind = "std" if n < 3 else {3: "db", 4: "peer", 5: "std"}[n]
    fill, ink, stroke = KINDS[kind]
    row = rect(108, y, 236, 22, fill, 5, stroke, 1.5) + txt(226, y + 16, label, 13, ink, weight=600)
    t = t_012 + 0.15 * n if n < 3 else t_table + 0.5 + 0.2 * (n - 3)
    if n == CLOSED:
        parts.append(during(t, t_close, row))
    else:
        parts.append(g("fade", t, row))
y4 = 58 + CLOSED * 26
parts.append(during(t_close + 0.3, t_again, txt(226, y4 + 16, "free", 13, CORAL, weight=600) + rect(108, y4, 236, 22, "none", 5, CORAL, 2, True)))
fill, ink, stroke = KINDS["wallet"]
parts.append(g("pop", t_again, rect(108, y4, 236, 22, fill, 5) + txt(226, y4 + 16, "new open: wallet socket", 13, ink, weight=600)))
parts.append(g("fade", t_012 + 0.5, line("M46 58 v74", MUT, 2) + txt(30, 100, "std", 12, MUT)))
parts.append(g("fade", t_low, txt(180, 284, "A new open takes the lowest free row", 14, LIME, weight=600)))
figs["NumberRows"] = "\n".join(parts)

# ---------- card 6: a fixed size ----------
t_limit = T(6, "Each process has", 0.5)
t_full = T(6, "every row is taken", 2.0)
t_fail = T(6, "opening fails", 3.2)
t_soft = T(6, "starts with a soft limit", 6.0)
t_hard = T(6, "hard limit", 9.5)
t_tiny = T(6, "tiny table", 11.0)
g6 = Grid(y0=78, ch=27)
parts = [g("fade", t_limit, g6.empty())]
for n in range(LIMIT):
    parts.append(during(t_full + 0.025 * n, t_tiny, g6.cell(n, "wallet")))
parts.append(during(t_fail, t_tiny, pill(104, 226, 152, 30, "open fails", CORAL, None, INK, 15)))
parts.append(g("pop", t_soft, pill(20, 14, 156, 42, "", P, LIME) + txt(98, 31, "soft limit", 12, MUT) + txt(98, 49, "1,024", 16, LIME, code=True, weight=700)))
parts.append(g("fade", t_hard - 0.3, line("M180 35 H192 m-6 -5 l6 5 l-6 5", LW, 2)))
parts.append(g("pop", t_hard, pill(196, 14, 144, 42, "", P, CORAL) + txt(268, 31, "hard limit", 12, MUT) + txt(268, 49, "the ceiling", 13, LW, weight=600)))
parts.append(g("fade", t_tiny, txt(180, 240, f"our toy table: {LIMIT} rows", 15, LW, weight=600)))
parts.append(during(t_fail, t_tiny, cap("Too many open files", t_fail, 282, CORAL, 16)))
figs["TableSize"] = "\n".join(parts)

# ---------- card 7: N1 fills its table ----------
t_std = T(7, "Three rows", 1.2)
t_lis = T(7, "Two are listening", 3.8)
t_db = T(7, "Eight are database", 6.0)
t_pe = T(7, "Six are peers", 7.8)
t_free = T(7, "leaves thirteen", 9.3)
parts = [txt(180, 34, "N1's table", 15, LW, weight=600), GRID.empty()]
times = [t_std] * STD + [t_lis] * LISTEN + [t_db] * DB + [t_pe] * PEERS
start = 0
for count, t in ((STD, t_std), (LISTEN, t_lis), (DB, t_db), (PEERS, t_pe)):
    for i in range(count):
        parts.append(g("pop", t + 0.07 * i, GRID.cell(start + i, BASE[start + i])))
    start += count
for i, (kind, label) in enumerate(ALL_LEGEND[:4]):
    t = (t_std, t_lis, t_db, t_pe)[i]
    count = (STD, LISTEN, DB, PEERS)[i]
    parts.append(g("fade", t, legend(208, [(kind, f"{label} {count}")], 16 + i * 84)))
for i, n in enumerate(range(len(BASE), LIMIT)):
    parts.append(g("fade", t_free + 0.05 * i, GRID.ring(n, LIME)))
parts.append(g("fade", t_free, txt(180, 246, f"{ROOM} rows left for wallets and apps", 15, LIME, weight=600)))
parts.append(cap("Each holds its row until closed", T(7, "Each one holds", 11.0), 282, LW, 14))
figs["NodeFill"] = "\n".join(parts)

# ---------- card 8: wallets take the rest ----------
t_conn = T(8, "Wallets connect", 0.6)
t_sd = T(8, "each app holds", 5.0)
t_last = T(8, "thirteenth wallet", 9.5)
t_none = T(8, "nothing left", 11.5)
parts = [txt(180, 34, "N1's table", 15, LW, weight=600), GRID.empty()]
parts += [GRID.cell(n, BASE[n]) for n in range(len(BASE))]
step = (t_last - 0.4 - t_conn) / (ROOM - 2)
times = [t_conn + i * step for i in range(ROOM - 1)] + [t_last]
for i, n in enumerate(range(len(BASE), LIMIT)):
    t = times[i]
    parts.append(g("pop", t, GRID.cell(n, "wallet")))
    nxt = times[i + 1] if i + 1 < ROOM else None
    label = txt(180, 216, f"wallets connected: {i + 1}", 15, LW, weight=600)
    parts.append(during(t, nxt - 0.4, label) if nxt else g("fade", t, label))
parts.append(g("fade", t_sd, pill(46, 228, 268, 28, "gateway: one WebSocket = one row", P, MUT, LW, 13)))
parts.append(g("pop", t_last + 0.3, GRID.ring(LIMIT - 1, CORAL)))
parts.append(cap("Table full: no row left to hand out", t_none, 282, CORAL, 15))
figs["WalletsArrive"] = "\n".join(parts)

# ---------- card 9: the walk, a new peer waits ----------
t_arr = T(9, "Peer N2 arrives", 0.4)
t_hs = T(9, "finishes the network", 2.2)
t_q = T(9, "waits in a queue", 4.0)
t_acc = T(9, "calls accept", 5.6)
t_af = T(9, "accept fails", 7.2)
t_hear = T(9, "hears nothing", 9.6)
t_old = T(9, "six old peers", 11.0)
g9 = Grid(x0=56, y0=146, cw=29, ch=19, gap=2.6, fs=12)
parts = []
parts.append(g("fade", t_arr, pill(10, 16, 88, 32, "peer N2", P, LIME, LW, 13)))
parts.append(rect(128, 10, 224, 48, P, 10, MUT, 1.5, True) + txt(240, 70, "kernel queue", 12, MUT))
parts.append(g("fade", t_hs, line("M100 26 H126 m-6 -5 l6 5 l-6 5", LIME, 2.5) + txt(54, 68, "handshake done", 12, LIME, weight=600)))
chip = rect(196, 18, 88, 32, LW, 8) + txt(240, 39, "N2 waiting", 12, G, weight=600)
parts.append(g("fade", t_q, move(t_q, -180, 0, chip)))
parts.append(g("fade", t_acc, line("M240 78 V128 m-6 -8 l6 8 l6 -8", LW, 2.5) + txt(232, 100, "accept()", 13, LW, "end", True, 600)))
parts.append(g("pop", t_af, cross(240, 112, 10) + txt(258, 108, "too many", 13, CORAL, "start", weight=600) + txt(258, 125, "open files", 13, CORAL, "start", weight=600)))
parts.append(g("fade", t_hear, txt(54, 92, "N2 hears", 13, CORAL, weight=600) + txt(54, 110, "nothing", 13, CORAL, weight=600)))
full = BASE + ["wallet"] * ROOM
parts += [g9.cell(n, full[n]) for n in range(LIMIT)]
for i, n in enumerate(range(STD + LISTEN + DB, len(BASE))):
    parts.append(g("fade", t_old + 0.1 * i, g9.ring(n, WHITE)))
assert PEERS == 6
for i, n in enumerate(range(STD + LISTEN + DB, len(BASE))):
    x, y = g9.mid(n)
    for k in range(2):
        t = t_old + 0.15 * i + 1.0 * k
        parts.append(during(t, t + 0.8, move(t, 24 - x, g9.mid(16)[1] - y, circle(x, y + 1, 5, G, LIME))))
parts.append(g("fade", t_old, txt(28, g9.mid(16)[1] - 10, "blocks", 12, LIME, weight=600) + line(f"M10 {g9.mid(16)[1]:g} H48 m-6 -5 l6 5 l-6 5", LIME, 2.5)))
parts.append(cap("The six old peers keep sending blocks", t_old, 260, LIME, 14))
parts.append(g("fade", t_old + 0.5, legend(285, [("peer", "peers already hold their rows")], 78)))
figs["PeerWaits"] = "\n".join(parts)

# ---------- card 10: anything that needs a new row ----------
t_db = T(10, "database wants", 1.6)
t_nr = T(10, "no row for it", 4.0)
t_what = T(10, "Whatever needs", 6.0)
t_on = T(10, "already open carries", 8.0)
t_rand = T(10, "look random", 10.5)
parts = [txt(180, 30, "table: 32 of 32 rows taken", 14, CORAL, weight=600)]
g10 = Grid(x0=56, y0=42, cw=29, ch=19, gap=2.6, fs=12)
parts += [g10.cell(n, full[n]) for n in range(LIMIT)]
asks = [("new database file", t_db, t_nr), ("new peer", t_what, t_what + 0.4), ("new wallet", t_what + 0.5, t_what + 0.9)]
for i, (label, t, tx) in enumerate(asks):
    y = 140 + i * 36
    parts.append(g("fade", t, pill(14, y, 156, 28, label, P, MUT, LW, 13)))
    parts.append(g("pop", tx, cross(190, y + 14, 8) + txt(206, y + 19, "fails", 13, CORAL, "start", weight=600)))
parts.append(g("fade", t_on, pill(246, 140, 104, 100, "", P, LIME) + txt(298, 168, "already", 13, LIME, weight=600)
               + txt(298, 186, "open:", 13, LIME, weight=600) + txt(298, 204, "still work", 13, LW) + tick(296, 222, 8)))
parts.append(cap("Only new openings fail", t_rand, 282, LIME, 15))
figs["AnythingNew"] = "\n".join(parts)

# ---------- card 11: Geth and Bitcoin Core plan the table ----------
t_geth = T(11, "Geth an Ethereum", 0.4)
t_raise = T(11, "raises its own limit", 2.0)
t_half = T(11, "gives half", 4.0)
t_rest = T(11, "other half", 5.5)
t_btc = T(11, "Bitcoin Core", 8.0)
t_small = T(11, "not room", 10.2)
t_fewer = T(11, "takes fewer", 11.8)
t_warn = T(11, "warns you", 12.8)
parts = [g("fade", t_geth, txt(16, 30, "Geth", 16, LW, "start", weight=700))]
parts.append(g("grow", t_raise, rect(16, 42, 328, 36, MID, 8)) + g("fade", t_raise + 0.3, txt(180, 65, "limit raised as far as allowed", 13, LW, weight=600)))
parts.append(g("fade", t_half, rect(16, 86, 162, 40, LW, 8) + txt(97, 111, "database: half", 14, G, weight=600)))
parts.append(g("fade", t_rest, rect(182, 86, 162, 40, LIME, 8) + txt(263, 111, "network and rest", 13, G, weight=600)))
parts.append(line("M16 144 H344", MID, 2))
parts.append(g("fade", t_btc, txt(16, 170, "Bitcoin Core", 16, LW, "start", weight=700) + txt(344, 170, "counts what it needs", 13, MUT, "end")))
parts.append(g("fade", t_btc + 0.3, rect(16, 184, 136, 40, LW, 8) + txt(84, 209, "core and RPC", 13, G, weight=600)))
parts.append(during(t_btc + 0.6, t_fewer, rect(156, 184, 188, 40, LIME, 8) + txt(250, 209, "peers", 14, G, weight=600)))
parts.append(g("fade", t_small, rect(280, 178, 4, 52, CORAL, 2) + txt(282, 244, "limit", 13, CORAL, weight=600)))
parts.append(g("fade", t_fewer, rect(156, 184, 120, 40, LIME, 8) + txt(216, 209, "fewer peers", 14, G, weight=600)))
parts.append(g("pop", t_warn, pill(84, 252, 192, 32, "warning in the log", P, CORAL, CORAL, 13)))
figs["ShareOut"] = "\n".join(parts)

# ---------- card 12: the leak ----------
t_app = T(12, "one app opens", 0.4)
t_never = T(12, "never closes", 3.0)
t_stays = T(12, "row stays taken", 5.0)
t_work = T(12, "thirteen calls work", 7.0)
t_14 = T(12, "Call fourteen", 9.0)
t_every = T(12, "every call after", 10.5)
t_close = T(12, "With closing", 12.5)
t_one = T(12, "than one row", 14.5)
parts = [GRID.empty()] + [GRID.cell(n, BASE[n]) for n in range(len(BASE))]
parts.append(g("fade", t_app, txt(180, 34, "one app, a new connection per call", 14, LW, weight=600)))
leak_times = [t_app + 0.5 + i * (t_work + 0.8 - t_app - 0.5) / (SERVED - 1) for i in range(SERVED)]
assert SERVED == ROOM
for i, t in enumerate(leak_times):
    n = len(BASE) + i
    parts.append(during(t, t_close, GRID.cell(n, "wallet")))
    label = txt(180, 218, f"call {i + 1}: served", 15, LIME, weight=600)
    nxt = leak_times[i + 1] - 0.4 if i + 1 < SERVED else t_14
    parts.append(during(t, nxt, label))
parts.append(during(t_never, t_work, txt(180, 250, "never closed, so never freed", 14, CORAL, weight=600)))
parts.append(during(t_14, t_every, txt(180, 218, f"call {FAILS}: no answer", 15, CORAL, weight=600)))
parts.append(during(t_every, t_close, txt(180, 218, f"calls {FAILS + 1}, {FAILS + 2}, ...: no answer", 15, CORAL, weight=600)))
first = len(BASE)
for k in range(4):
    t = t_close + 0.5 + k * 0.45
    parts.append(during(t, t + 0.42, GRID.cell(first, "wallet")))
parts.append(g("fade", t_close + 2.3, GRID.cell(first, "wallet")))
parts.append(g("fade", t_close, txt(180, 218, "close after each call", 15, LIME, weight=600)))
parts.append(g("fade", t_one, txt(180, 250, f"{CLOSED_CALLS:,} calls, never more than {CLOSED_PEAK} row", 14, LW, weight=600)))
figs["CallLeak"] = "\n".join(parts)

# ---------- card 13: close, and time out the idle ----------
t_every = T(13, "every path", 0.6)
t_err = T(13, "errors included", 2.0)
t_go = T(13, "The Go short", 3.6)
t_trust = T(13, "cannot trust", 6.6)
t_idle = T(13, "sit idle", 9.5)
t_five = T(13, "five quiet calls", 11.5)
t_never = T(13, "never fills", 13.0)
parts = [g("fade", t_every, pill(14, 16, 80, 34, "open", P, LW, LW, 14))]
parts.append(g("fade", t_every + 0.3, line("M96 28 C130 28 130 20 160 20", LIME, 2.5) + pill(162, 8, 76, 26, "success", P, LIME, LW, 12)))
parts.append(g("fade", t_err, line("M96 40 C130 40 130 56 160 56", CORAL, 2.5) + pill(162, 44, 76, 26, "error", P, CORAL, LW, 12)))
parts.append(g("pop", t_err + 0.5, line("M240 21 C258 21 258 38 272 38 M240 57 C258 57 258 40 272 40", LW, 2.5) + pill(274, 22, 72, 34, "close", LIME, None, G, 14)))
parts.append(g("fade", t_go, txt(180, 96, "Go: defer the close", 13, MUT, code=True)))
# thirteen wallet rows, at most five in use
sx = lambda i: 14 + i * 25.5
parts.append(g("fade", t_trust, txt(180, 134, f"the {ROOM} wallet rows", 13, LW, weight=600)))
for i in range(ROOM):
    parts.append(g("fade", t_trust, rect(sx(i), 146, 22, 30, P, 4, MID, 1.5)))
for i in range(IDLE):
    cell_ = rect(sx(i), 146, 22, 30, WHITE, 4)
    parts.append(during(t_trust + 0.3 + 0.2 * i, t_idle + 0.35 * i, cell_))
    parts.append(g("fade", t_idle + 0.35 * i + 0.6, cell_))
parts.append(during(t_idle, t_five, txt(180, 204, "quiet too long: N1 closes it", 14, CORAL, weight=600)))
parts.append(g("fade", t_five, txt(180, 204, f"closed after {IDLE} quiet calls", 14, LIME, weight=600)))
parts.append(g("fade", t_never, txt(180, 238, f"{IDLE_CALLS:,} calls: at most {IDLE_PEAK} of {ROOM} rows", 14, LW, weight=600)))
parts.append(cap("The table never fills", t_never + 0.4, 280, LIME, 16))
figs["IdleClose"] = "\n".join(parts)

# ---------- card 14: a bigger table only delays ----------
t_real = T(14, "real load", 0.8)
t_anza = T(14, "Anzas guide", 2.4)
t_mil = T(14, "a million", 4.4)
t_leak = T(14, "Against a leak", 6.6)
t_32 = T(14, "thirty two rows", 8.6)
t_64 = T(14, "sixty four last", 11.0)
t_1024 = T(14, "a thousand and twenty four", 13.0)
t_watch = T(14, "Watch how many", 16.0)
parts = [g("fade", t_real, txt(180, 26, "raise it for real load", 14, LIME, weight=600))]
parts.append(g("fade", t_anza, pill(40, 40, 280, 40, "", P, LIME) + txt(58, 65, "Anza validator guide", 13, LW, "start")))
parts.append(g("pop", t_mil, txt(302, 66, "1,000,000", 16, LIME, "end", True, 700)))
parts.append(g("fade", t_leak, txt(180, 112, "with a leak, calls before failing", 13, CORAL, weight=600)))
widths = {13: 26, 45: 62, 1005: 170}
for i, ((limit, calls), t) in enumerate(zip(LASTS, (t_32, t_64, t_1024))):
    y = 126 + i * 42
    w = widths[calls]
    parts.append(g("fade", t, txt(86, y + 19, f"{limit:,} rows", 13, LW, "end")))
    parts.append(g("grow", t + 0.2, rect(96, y + 3, w, 24, LW, 5)))
    parts.append(g("pop", t + 0.9, cross(96 + w + 12, y + 15, 6) + txt(96 + w + 24, y + 20, f"{calls:,}" if calls < 1000 else f"~{round(calls, -3):,}", 13, LW, "start", True, 600)))
parts.append(g("fade", t_1024 + 1.0, txt(344, 252, "bars not to scale", 12, MUT, "end")))
parts.append(cap("Watch how many are open", t_watch, 280, LIME, 15))
figs["BuysTime"] = "\n".join(parts)

# ---------- card 15: time wait ----------
t_close = T(15, "Close a connection", 0.4)
t_free = T(15, "free at once", 2.2)
t_side = T(15, "side that closed first", 3.6)
t_rec = T(15, "small record", 5.0)
t_tw = T(15, "called time wait", 6.4)
t_60 = T(15, "sixty seconds", 7.8)
t_no = T(15, "takes no row", 10.0)
t_pair = T(15, "pair of addresses", 11.6)
t_ports = T(15, "run out of ports", 14.6)
parts = [txt(92, 24, "one side's table", 13, LW, weight=600)]
g15 = Grid(x0=20, y0=36, cw=33, ch=26, gap=3, cols=4, fs=12)
# three rows of the table: the closing side's
for n, kind in enumerate(("peer", "peer", "wallet", "peer")):
    x, y = g15.pos(n)
    parts.append(rect(x, y, 33, 26, P, 5, MID, 1.5) + txt(x + 16.5, y + 17.3, n + 22, 12, MUT, code=True))
    if n == 2:
        parts.append(during(0.0, t_close + 0.6, rect(x, y, 33, 26, WHITE, 5) + txt(x + 16.5, y + 17.3, n + 22, 12, G, code=True, weight=600)))
    else:
        f, ink, _ = KINDS[kind]
        parts.append(rect(x, y, 33, 26, f, 5) + txt(x + 16.5, y + 17.3, n + 22, 12, ink, code=True, weight=600))
parts.append(g("pop", t_free, rect(92, 34, 37, 30, "none", 6, LIME, 2.5) + txt(172, 54, "row 24 free", 14, LIME, "start", weight=600)))
parts.append(g("fade", t_side, txt(180, 98, "the side that closed first keeps:", 13, MUT)))
rec = rect(40, 110, 280, 62, P, 10, CORAL, 2)
parts.append(g("up", t_rec, rec + txt(56, 134, "in the kernel", 12, MUT, "start")))
parts.append(g("fade", t_tw, txt(56, 158, "TIME_WAIT", 16, CORAL, "start", True, 700)))
parts.append(g("pop", t_60, txt(304, 152, "60 s", 20, LW, "end", True, 700)))
parts.append(g("fade", t_no, txt(180, 194, "no row in the table", 14, LIME, weight=600)))
parts.append(g("fade", t_pair, pill(26, 206, 308, 30, "holds: both addresses, both ports", P, MUT, LW, 13)))
for i in range(12):
    parts.append(g("fade", t_ports + 0.08 * i, rect(16 + i * 27.6, 246, 24, 20, CORAL, 4)))
parts.append(cap("A busy client can run out of ports", t_ports + 0.9, 286, CORAL, 14))
figs["TimeWait"] = "\n".join(parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures", "with narration timings" if CARDS else "with placeholder timings")
