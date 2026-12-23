"""Generate the sd-risk-screening short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-risk-screening/figures.py src/components/shorts/figures/sd-risk-screening
Numbers come from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/sd-risk-screening/audio/manifest.json;
without it, placeholders are used.
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-risk-screening"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


WALK, LOAD, HOPS, RE = read("walk.out"), read("load.out"), read("hops.out"), read("rescreen.out")
COINS, DIRTY, SHARE, NHOPS = find(WALK, r"alice coins (\d+) tainted (\d+) share (\d+) hops (\d+)")[0]
WHALE, WSHARE, WDIRTY = find(WALK, r"whale deposit (\d+) share (\d+) tainted (\d+)")[0]
POOL_BAD = find(WALK, r"pool stop=False customers tainted (\d+) of (\d+)")[0]
POOL_OK = find(WALK, r"pool stop=True customers tainted (\d+) of (\d+)")[0]
SPECK, POISON, CUT = find(WALK, r"dust speck ([\d.]+) poison flags (\d+) haircut flags ([\d.]+)")[0]
PER_DAY, AVG, PEAK = find(LOAD, r"checks per day (\d+) average ([\d.]+) peak (\d+)")[0]
LAYERS = [int(x) for x in find(LOAD, r"layers ([\d ]+)")[0][0].split()]
TOTAL, LOOK_US, SECONDS = find(LOAD, r"wallets (\d+) lookup us (\d+) seconds ([\d.]+)")[0]
PEAK_LOOK = find(LOAD, r"peak lookups per second ([\d.]+) million")[0][0]
ROWS = [(int(a), int(b), int(d), int(e)) for a, b, d, e in
        find(HOPS, r"limit (\d+) caught (\d+) of 20 honest flagged share rule (\d+) any trace (\d+) of 100")]
THEFT, LISTED, GAP = find(RE, r"ronin theft (\S+) listed (\S+) days (\d+)")[0]
REOPEN = [int(m[0]) for m in find(RE, r"row hop (\d+) reopen")]
FROM_NEW, FROM_BOB = find(WALK, r"alice paid fresh (\d+) bob (\d+)")[0]
S_HACK, S_NEW, NEW_HOPS = find(WALK, r"shares hack (\d+) fresh (\d+) fresh hops (\d+)")[0]
LIM_SHARE, LIM_AMOUNT = find(WALK, r"limits share (\d+) amount (\d+)")[0]
DUST_BELOW = find(WALK, r"dust share below percent ([\d.]+)")[0][0]


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B}"


assert REOPEN == [1, 2] and find(RE, r"row before (\w+)")[0][0] == "clean"
assert [r[0] for r in ROWS] == [1, 2, 3, 4, 5] and (COINS, DIRTY, SHARE, NHOPS) == ("4", "1", "25", "2")
assert POOL_BAD == ("20", "20") and POOL_OK == ("0", "20") and GAP == "22"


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
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2):
    """Path for a straight arrow from (x1,y1) to (x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    bx, by = x2 - 8 * ux, y2 - 8 * uy
    return (f"M{x1:g} {y1:g} L{x2:g} {y2:g} M{bx - 5 * uy:.1f} {by + 5 * ux:.1f} L{x2:g} {y2:g} "
            f"L{bx + 5 * uy:.1f} {by - 5 * ux:.1f}")


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def coin(x, y, v="", r=11, fill=LIME, ink=G):
    return circle(x, y, r, fill) + (txt(x, y + 4.5, v, 13, ink, weight=600) if v != "" else "")


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def wallet(x, y, name, fill=P, stroke=LW, ink=LW, w=76, h=36, fs=13):
    """A wallet (address) as a rounded box centred on (x, y)."""
    return rect(x - w / 2, y - h / 2, w, h, fill, 10, stroke) + txt(x, y + fs * 0.36, name, fs, ink, weight=600)


def join(*parts):
    return "\n".join(parts)


def magnify(x, y, r=13, color=LIME):
    return circle(x, y, r, "none", color, 3.5) + line(f"M{x + r * 0.72:g} {y + r * 0.72:g} l{r * 0.8:g} {r * 0.8:g}", color, 4)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, wallet(58, 62, "hack", CORAL, CORAL, INK)),
    drawn(arrow(100, 62, 140, 62), 0.5, CORAL, 3),
    g("up", 0.7, wallet(182, 62, "new")),
    drawn(arrow(200, 84, 232, 122), 1.0, CORAL, 3),
    g("up", 1.2, wallet(258, 142, "Alice")),
    g("up", 0.6, wallet(76, 142, "Bob")),
    drawn(arrow(118, 142, 216, 142), 0.9, LW, 3),
    drawn(arrow(258, 164, 258, 202), 1.4, LW, 3),
    g("up", 1.6, rect(150, 208, 196, 46, LIME, 12) + txt(248, 237, "exchange check", 16, G, weight=600)),
    g("pop", 1.9, magnify(100, 222, 20) + txt(100, 229, "?", 18, LW, weight=600)),
    cap("where did the coins come from?", 2.1, y=284),
)

# ---------- 2 the coins have a past ----------
t_bike, t_bob, t_send, t_hack, t_two, t_sees, t_credit = (
    T(2, "Alice sells", 0.3), T(2, "Bob pays", 3.0), T(2, "sends all four", 4.8), T(2, "came from a hack", 7.0),
    T(2, "two payments back", 8.0), T(2, "sees only", 9.6), T(2, "Should it", 11.6))
figs["CoinsPast"] = join(
    g("fade", 0.1, wallet(236, 110, "Alice")),
    g("up", t_bike, wallet(140, 40, "stranger")),
    drawn(arrow(166, 62, 208, 90), t_bike + 0.5, LW, 3),
    g("pop", t_bike + 0.9, coin(198, 66, FROM_NEW)),
    g("up", t_bob, wallet(112, 164, "Bob")),
    drawn(arrow(152, 154, 196, 128), t_bob + 0.3, LW, 3),
    g("pop", t_bob + 0.7, coin(166, 130, FROM_BOB)),
    g("up", 0.2, rect(212, 196, 134, 56, LW, 12) + txt(279, 222, "exchange", 15, G, weight=600) + txt(279, 241, "deposit", 13, G)),
    drawn(arrow(254, 132, 272, 192), t_send, LIME, 3),
    g("fade", t_send + 0.2, move(t_send + 0.4, -18, -44, coin(282, 168, COINS, 13))),
    g("up", t_hack, wallet(38, 40, "hack", CORAL, CORAL, INK, 60)),
    drawn(arrow(72, 40, 98, 40), t_hack + 0.4, CORAL, 3.5),
    g("fade", t_two, drawn(arrow(166, 62, 208, 90), t_two, CORAL, 3.5)),
    g("fade", t_two + 0.9, txt(98, 80, "2 back", 13, CORAL, weight=600)),
    g("fade", t_two + 0.4, txt(216, 66, "1 back", 13, CORAL, "start", weight=600)),
    g("fade", t_sees, rect(184, 86, 172, 172, "none", 14, LIME, 2.5, True) + txt(12, 232, "the exchange sees", 13, LIME, "start")
      + txt(12, 250, "only this part", 13, LIME, "start")),
    g("pop", t_credit, circle(188, 224, 17, CORAL) + txt(188, 231, "?", 20, INK, weight=600)),
    cap("is this money clean?", t_credit + 0.4, y=286),
)

# ---------- 3 requirements ----------
t_block, t_law, t_rare, t_fast, t_why, t_cannot, t_waits = (
    T(3, "First block", 0.4), T(3, "can break the law", 3.0), T(3, "rarely hold", 4.8), T(3, "answer inside", 7.0),
    T(3, "write down why", 9.0), T(3, "cannot answer", 10.6), T(3, "money waits", 12.0))


def req(y, n, head, sub, color):
    return (rect(8, y, 344, 44, P, 10, color) + circle(32, y + 22, 13, color) + txt(32, y + 27, n, 14, G if color != CORAL else INK, weight=600)
            + txt(54, y + 19, head, 14, LW, "start", weight=600) + txt(54, y + 36, sub, 12, MUT, "start"))


figs["TheRules"] = join(
    g("up", t_block, req(10, 1, "block listed addresses", "on a sanctions list", CORAL)),
    g("fade", t_law, txt(340, 37, "US law", 13, CORAL, "end", weight=600)),
    g("up", t_rare, req(62, 2, "few false alarms", "honest customers go through", LIME)),
    g("up", t_fast, req(114, 3, "fast answer", "inside deposit and withdrawal", LIME)),
    g("up", t_why, req(166, 4, "record why", "every decision can be explained", LIME)),
    g("fade", t_cannot, rect(8, 222, 150, 36, P, 9, MUT, 2, True) + txt(83, 245, "check is down", 13, MUT)),
    g("fade", t_cannot + 0.4, line(arrow(164, 240, 204, 240), LW, 3)),
    g("pop", t_waits, pill(212, 222, 140, 36, "money waits", P, LIME, LIME, 14)),
    cap("no answer is not a yes", t_waits + 0.6, y=286),
)

# ---------- 4 how big ----------
t_day, t_sec, t_peak, t_heavy, t_ten, t_five = (
    T(4, "two hundred thousand", 2.0), T(4, "two checks a second", 4.6), T(4, "twenty three", 6.2), T(4, "heavy part", 8.0),
    T(4, "paid by ten others", 9.4), T(4, "five steps back", 11.4))
parts = [
    g("up", t_day, rect(8, 8, 150, 62, P, 10, LW) + txt(83, 36, f"{int(PER_DAY):,}", 20, LW, weight=600) + txt(83, 56, "checks a day", 13, MUT)),
    g("fade", t_sec, rect(170, 8, 182, 62, P, 10, LIME)),
    g("fade", t_sec, txt(218, 36, f"{float(AVG):.0f}", 20, LIME, weight=600) + txt(218, 56, "a second", 13, MUT)),
    g("fade", t_peak, txt(306, 36, PEAK, 20, LIME, weight=600) + txt(306, 56, "at peak", 13, MUT)),
    g("fade", t_heavy, txt(8, 96, "history of one check", 13, LW, "start", weight=600)),
]
widths = [44, 92, 150, 210, 270]
names = ["1 step", "2 steps", "3 steps", "4 steps", "5 steps"]
for i, n in enumerate(LAYERS):
    y = 104 + 30 * i
    t = t_ten + 0.2 if i == 0 else t_ten + 0.5 + i * max(0.2, (t_five - t_ten - 0.5) / 4)
    color = CORAL if i == 4 else MID
    parts.append(g("pop", t, rect(208 - widths[i] / 2, y, widths[i], 24, color, 6)
                   + txt(208, y + 17, f"{n:,}", 13, INK if i == 4 else LW, weight=600)))
    parts.append(g("fade", t, txt(8, y + 17, names[i], 12, MUT, "start")))
parts.append(cap("made-up numbers: each wallet paid by ten", t_five + 0.8, y=280, fs=14))
figs["HowBig"] = join(*parts)


# ---------- the system, shared by cards 5 and 6 ----------
def dep_box(label="deposit"):
    return rect(8, 120, 82, 50, P, 10, LW) + txt(49, 150, label, 13, LW, weight=600)


def screen_box(stroke=LIME):
    return rect(124, 120, 112, 50, P, 10, stroke, 2.5) + txt(180, 150, "screening", 14, LW, weight=600)


def ledger_box(stroke=LW):
    return rect(270, 120, 82, 50, P, 10, stroke) + txt(311, 150, "ledger", 14, LW, weight=600)


PIPE = line(arrow(92, 145, 120, 145), MID, 3) + line(arrow(238, 145, 266, 145), MID, 3)

# ---------- 5 first design ----------
t_table, t_who, t_list, t_us, t_hacks, t_serv, t_arr, t_look, t_no, t_cred = (
    T(5, "table of labels", 0.4), T(5, "who is behind", 2.0), T(5, "sanctions list", 4.4), T(5, "US Treasury", 5.2),
    T(5, "known hacks", 8.0), T(5, "known services", 9.0), T(5, "deposit arrives", 10.4), T(5, "look up", 11.4),
    T(5, "No match", 13.0), T(5, "credit it", 13.8))
figs["ListLookup"] = join(
    g("up", 0.2, dep_box()),
    g("up", 0.35, screen_box()),
    g("up", 0.5, ledger_box()),
    g("fade", 0.6, PIPE),
    g("up", t_table, rect(60, 190, 240, 84, P, 10, LW) + txt(180, 209, "address  and  who it is", 12, MUT)),
    g("fade", t_list, txt(74, 230, "sanctions list", 13, CORAL, "start", weight=600)),
    g("fade", t_us, txt(286, 230, "US Treasury", 12, MUT, "end")),
    g("fade", t_hacks, txt(74, 248, "known hacks", 13, CORAL, "start", weight=600)),
    g("fade", t_serv, txt(74, 266, "known services", 13, LIME, "start", weight=600)),
    g("pop", t_arr, coin(105, 100, "")),
    g("fade", t_arr + 0.4, txt(105, 80, "sender", 12, MUT)),
    drawn(arrow(180, 172, 180, 188), t_look, LIME, 3),
    g("pop", t_no, pill(126, 72, 108, 30, "no match", P, LIME, LIME, 13)),
    g("fade", t_cred, rect(270, 120, 82, 50, "none", 10, LIME, 3)),
    g("pop", t_cred + 0.2, pill(270, 72, 82, 30, "credited", LIME, LIME, G, 13)),
    g("fade", t_cred + 0.6, txt(180, 24, "an exact match, or nothing", 14, LW, weight=600)),
)

# ---------- 6 one hop walks around it ----------
t_sit, t_move, t_dep, t_none, t_allow, t_cred, t_treas, t_comp = (
    T(6, "sit on a listed", 0.6), T(6, "moves them", 2.8), T(6, "deposits from there", 4.6), T(6, "on no list", 6.4),
    T(6, "says allow", 7.6), T(6, "coins are credited", 8.8), T(6, "Treasury itself", 10.4), T(6, "not likely", 12.0))
figs["OneHop"] = join(
    g("fade", 0.1, wallet(52, 36, "listed", CORAL, CORAL, INK, 80)),
    g("fade", t_move, wallet(196, 36, "brand new", P, LW, LW, 96)),
    g("fade", t_move - 0.3, line(arrow(96, 36, 144, 36), CORAL, 3)),
    g("fade", t_sit, move(t_move + 0.3, -144, 0, coin(262, 36, "$", 13, CORAL, INK))),
    g("up", 0.2, screen_box()),
    g("up", 0.2, dep_box()),
    g("up", 0.2, ledger_box()),
    g("fade", 0.4, PIPE),
    drawn("M172 58 V88 H49 V116 m-6 -8 l6 8 l6 -8", t_dep, CORAL, 3),
    g("up", 0.3, rect(100, 190, 160, 50, P, 10, LW) + txt(180, 212, "label table", 13, MUT) + txt(180, 230, "listed address", 13, CORAL, weight=600)),
    drawn(arrow(180, 172, 180, 188), t_none - 0.4, LW, 3),
    g("pop", t_none, pill(268, 198, 84, 30, "not there", P, CORAL, LW, 12)),
    g("pop", t_allow, pill(140, 90, 80, 28, "allow", LIME, LIME, G, 14)),
    g("fade", t_cred, rect(270, 120, 82, 50, "none", 10, CORAL, 3)),
    g("pop", t_cred + 0.2, pill(266, 80, 86, 30, "credited", CORAL, CORAL, INK, 13)),
    g("fade", t_treas, txt(180, 262, "OFAC: its address listings are", 13, MUT)),
    g("fade", t_comp, txt(180, 282, "not likely to be exhaustive", 14, CORAL, weight=600)),
)


# ---------- 8 follow the money ----------
t_graph, t_hop, t_one, t_two, t_coin, t_pct = (
    T(8, "form a graph", 0.6), T(8, "called a hop", 4.6), T(8, "one hop", 6.2), T(8, "Alice is two", 8.0),
    T(8, "Only one", 9.4), T(8, "twenty five percent", 11.8))
parts = [
    g("up", 0.3, wallet(44, 46, "hack", CORAL, CORAL, INK, 68)),
    g("up", 0.45, wallet(176, 46, "new", P, LW, LW, 68)),
    g("up", 0.6, wallet(308, 46, "Alice", P, LIME, LW, 68)),
    g("up", 0.75, wallet(176, 122, "Carol", P, LW, LW, 68)),
    g("up", 0.9, wallet(308, 122, "Bob", P, LW, LW, 68)),
    drawn(arrow(80, 46, 140, 46), t_graph, LW, 3),
    drawn(arrow(212, 46, 272, 46), t_graph + 0.3, LW, 3),
    drawn(arrow(212, 122, 272, 122), t_graph + 0.6, LW, 3),
    drawn(arrow(308, 102, 308, 68), t_graph + 0.9, LW, 3),
    g("fade", t_one, line(arrow(80, 46, 140, 46), CORAL, 4)),
    g("pop", t_one + 0.2, pill(136, 68, 80, 26, f"{NEW_HOPS} hop", P, CORAL, CORAL, 13)),
    g("fade", t_two, line(arrow(212, 46, 272, 46), CORAL, 4)),
    g("pop", t_two + 0.2, txt(308, 19, f"{NHOPS} hops", 13, CORAL, weight=600)),
    g("fade", t_coin, txt(8, 172, "Alice's four coins", 13, MUT, "start")),
]
for i in range(4):
    x = 8 + 62 * i
    parts.append(g("pop", t_coin + 0.15 * i, rect(x, 182, 54, 44, MID, 8, LW, 1.5) + txt(x + 27, 209, "coin", 13, LW)))
parts += [
    g("fade", t_coin + 1.1, rect(8, 182, 54, 44, CORAL, 8) + txt(35, 209, "coin", 13, INK, weight=600)),
    g("pop", t_pct, txt(306, 214, f"{SHARE}%", 28, CORAL, weight=600)),
    g("fade", t_pct + 0.3, txt(306, 240, "exposure", 13, MUT)),
    cap("how much, and how many hops away", t_pct + 0.8, y=278),
]
figs["TraceBack"] = join(*parts)

# ---------- 9 walking back is too slow ----------
t_wait, t_crowd, t_say, t_made, t_five, t_secs, t_peak, t_mil = (
    T(9, "Alice waits", 0.8), T(9, "crowd of wallets", 2.4), T(9, "tenth of a millisecond", 4.6), T(9, "made up number", 6.2),
    T(9, "Five hops back", 7.6), T(9, "eleven seconds", 9.0), T(9, "At the peak", 11.0), T(9, "two million", 12.4))
parts = [g("up", 0.2, wallet(52, 38, "Alice", P, LIME, LW, 76)),
         g("fade", t_wait, pill(102, 22, 90, 32, "waiting", P, CORAL, LW, 13))]
for i, n in enumerate(LAYERS):
    y = 72 + 26 * i
    t = t_crowd + 0.4 * i
    parts.append(g("fade", t, rect(8, y, 184, 22, MID, 5) + txt(16, y + 16, f"{i + 1} back", 12, MUT, "start")
                   + txt(184, y + 16, f"{n:,}", 13, LW, "end", weight=600)))
parts += [
    g("up", t_say, rect(204, 72, 148, 62, P, 10, LW) + txt(278, 96, "one lookup", 13, MUT) + txt(278, 120, f"{int(LOOK_US) / 1000:g} ms", 18, LW, weight=600)),
    g("fade", t_made, txt(278, 150, "made-up", 12, MUT)),
    g("fade", t_five, txt(8, 222, f"{int(TOTAL):,} lookups for one check", 14, LW, "start")),
    f'<rect class="grow" style="--d:{t_five + 0.2:.2f}s" x="8" y="232" width="232" height="14" rx="4" fill="{CORAL}"/>',
    g("pop", t_secs, txt(300, 246, f"{float(SECONDS):.0f} s", 26, CORAL, weight=600)),
    g("fade", t_peak, txt(8, 276, "at peak:", 14, MUT, "start")),
    g("pop", t_mil, txt(76, 277, f"{PEAK_LOOK} million lookups a second", 16, CORAL, "start", weight=600)),
]
figs["SlowWalk"] = join(*parts)

# ---------- 10 carry the score forward ----------
t_blocks, t_idx, t_moves, t_dye, t_one, t_replace, t_undo = (
    T(10, "as blocks arrive", 0.6), T(10, "indexer from", 2.2), T(10, "money moves", 5.2), T(10, "like dye", 7.4),
    T(10, "one lookup", 9.2), T(10, "replaces a block", 11.0), T(10, "undo", 12.2))


def tank(x, name, frac, t_fill, label):
    h = 70
    out = txt(x + 34, 88, name, 13, LW, weight=600) + rect(x, 94, 68, h, P, 8, LW)
    fill = g("fade", t_fill, rect(x + 3, 94 + 3 + (h - 6) * (1 - frac), 62, (h - 6) * frac, CORAL, 5)
             + txt(x + 34, 182, label, 14, CORAL, weight=600))
    return out + fill


parts = []
for i, n in enumerate([101, 102, 103]):
    x = 8 + 76 * i
    parts.append(g("slide2", t_blocks + 0.35 * i, g("fade", t_blocks + 0.35 * i, rect(x, 14, 66, 36, LW, 8) + txt(x + 33, 37, f"block {n}", 12, G, weight=600))))
parts += [
    g("up", t_idx, rect(250, 10, 102, 44, P, 10, LIME) + txt(301, 37, "indexer", 14, LW, weight=600)),
    drawn(arrow(228, 32, 246, 32), t_idx + 0.3, LIME, 3),
    g("up", 0.3, tank(24, "hack", int(S_HACK) / 100, t_moves - 0.4, f"{S_HACK}%")),
    g("up", 0.45, tank(146, "new", int(S_NEW) / 100, t_moves + 0.6, f"{S_NEW}%")),
    g("up", 0.6, tank(268, "Alice", int(SHARE) / 100, t_dye + 0.4, f"{SHARE}%")),
    drawn(arrow(96, 130, 142, 130), t_moves, CORAL, 3),
    drawn(arrow(218, 130, 264, 130), t_dye, CORAL, 3),
    g("up", t_one, rect(8, 196, 220, 40, P, 10, LIME) + txt(20, 221, "score of Alice", 13, MUT, "start") + txt(216, 222, f"{SHARE}%", 17, LIME, "end", weight=600)),
    g("pop", t_one + 0.4, pill(240, 198, 112, 36, "one lookup", LIME, LIME, G, 14)),
    g("fade", t_replace, rect(160, 14, 66, 36, P, 8, CORAL, 2, True) + txt(193, 37, "block 103", 12, CORAL, weight=600)),
    g("pop", t_undo, txt(180, 258, "block 103 gone: undo its scores", 14, CORAL, weight=600)),
    cap("the work is done before anyone asks", t_undo + 0.8, y=286),
]
figs["CarryScore"] = join(*parts)

# ---------- 11 pooled money ----------
t_enter, t_pool, t_bob, t_tell, t_stop, t_else = (
    T(11, "tainted coin enters", 0.6), T(11, "exchange wallet", 2.6), T(11, "Bob later withdraws", 4.4), T(11, "nobody can say", 6.4),
    T(11, "stops at known", 8.6), T(11, "Otherwise", 10.8))
parts = [
    g("up", 0.2, rect(92, 8, 176, 112, P, 14, LW) + txt(180, 28, "exchange wallet", 13, MUT)),
]
DOTS = [(112 + 23 * c, 44 + 21 * r) for r in range(4) for c in range(7)]
for i, (x, y) in enumerate(DOTS):
    if i != 16:
        parts.append(g("fade", (t_enter if i % 2 else t_pool) - 0.5 if i % 2 == 0 else 0.3 + i * 0.02, circle(x, y, 8, LIME)))
x16, y16 = DOTS[16]
parts += [
    g("fade", t_enter - 0.3, move(t_enter, 24 - x16, 64 - y16, circle(x16, y16, 8, CORAL))),
    g("fade", t_bob, line(arrow(270, 64, 300, 64), LW, 3) + wallet(328, 64, "Bob", P, LW, LW, 46)),
    g("pop", t_bob + 0.4, coin(284, 46, "", 8, MUT)),
    g("pop", t_tell, txt(328, 108, "?", 26, LW, weight=600)),
    g("fade", t_stop, line("M284 12 V118", CORAL, 4, True) + txt(284, 138, "trace stops", 13, CORAL, weight=600)),
    g("fade", t_else, txt(8, 164, "no stop", 13, MUT, "start")),
]
for i in range(20):
    x = 84 + 27 * (i % 10)
    y = 154 + 20 * (i // 10)
    parts.append(g("pop", t_else + 0.05 * i, circle(x, y, 8, CORAL)))
parts += [
    g("fade", t_else + 1.1, txt(352, 196, f"{POOL_BAD[0]} of {POOL_BAD[1]} tainted", 13, CORAL, "end", weight=600)),
    g("fade", t_else + 1.3, txt(8, 226, "with stop", 13, MUT, "start")),
]
for i in range(20):
    x = 84 + 27 * (i % 10)
    y = 216 + 20 * (i // 10)
    parts.append(g("pop", t_else + 1.3 + 0.03 * i, circle(x, y, 8, LIME)))
parts += [
    g("fade", t_else + 1.9, txt(352, 258, f"{POOL_OK[0]} of {POOL_OK[1]} tainted", 13, LIME, "end", weight=600)),
    cap("toy: one coin in, twenty customers out", t_else + 2.0, y=284, color=MUT, fs=13),
]
figs["PooledMoney"] = join(*parts)

# ---------- 12 allow, review or block ----------
t_rule, t_listed, t_block, t_large, t_person, t_else, t_allow, t_both, t_still, t_lim = (
    T(12, "A rule turns", 0.3), T(12, "A listed address", 3.2), T(12, "is blocked", 5.2), T(12, "large share", 8.0),
    T(12, "goes to a person", 9.8), T(12, "Everything else", 11.4), T(12, "is allowed", 12.4), T(12, "Check both", 13.6),
    T(12, "still a lot", 15.6), (T(12, "still a lot", 15.6) + 1.2))
figs["ThreeAnswers"] = join(
    g("up", t_rule, rect(8, 82, 76, 56, P, 10, LW) + txt(46, 106, "score", 14, LW, weight=600) + txt(46, 126, "+ amount", 12, MUT)),
    g("fade", t_rule + 0.3, line("M84 110 H104 M104 36 V184 M104 36 H122 M104 110 H122 M104 184 H122", LW, 3)),
    g("up", t_listed, rect(122, 10, 230, 52, P, 10, CORAL, 2.5) + txt(134, 41, "listed, either side", 13, LW, "start")),
    g("pop", t_block, pill(276, 21, 68, 30, "block", CORAL, CORAL, INK, 14)),
    g("up", t_large, rect(122, 84, 230, 52, P, 10, LW) + txt(134, 115, "large share or sum", 13, LW, "start")),
    g("pop", t_person, pill(276, 95, 68, 30, "review", LW, LW, G, 14)),
    g("up", t_else, rect(122, 158, 230, 52, P, 10, LIME) + txt(134, 189, "everything else", 13, LW, "start")),
    g("pop", t_allow, pill(276, 169, 68, 30, "allow", LIME, LIME, G, 14)),
    g("up", t_both, rect(8, 222, 344, 38, MID, 9) + txt(20, 246, f"{WSHARE}% of {int(WHALE):,} coins", 14, LW, "start")),
    g("pop", t_still, txt(340, 246, f"= {WDIRTY} tainted coins", 14, CORAL, "end", weight=600)),
    g("fade", t_lim, txt(180, 284, f"toy limits: share {LIM_SHARE}%, or {LIM_AMOUNT} coins", 14, LIME, weight=600)),
)

# ---------- 13 the walk ----------
t_blk, t_upd, t_dep, t_over, t_case, t_pend, t_ana, t_dec, t_rec, t_ans, t_path, t_labels = (
    T(13, "block arrives", 0.3), T(13, "updates", 1.6), T(13, "Her deposit", 4.6), T(13, "over the limit", 7.0),
    T(13, "opens a case", 8.4), T(13, "as pending", 10.0), T(13, "analyst sees", 11.4), T(13, "decides", 12.8),
    T(13, "record keeps", 14.0), T(13, "the answer", 14.8), T(13, "path and which", 15.6), T(13, "which labels", 16.6))


def step(y, n, label, value, color=LW):
    return (rect(8, y, 344, 34, P, 9, MID) + circle(28, y + 17, 10, LW) + txt(28, y + 22, n, 13, G, weight=600)
            + txt(46, y + 22, label, 13, LW, "start") + txt(342, y + 22, value, 13, color, "end", weight=600))


figs["AliceWalk"] = join(
    g("up", t_blk, step(8, 1, "indexer updates the score", "")),
    g("fade", t_upd + 0.3, txt(342, 30, f"{DIRTY} coin in {COINS}", 13, CORAL, "end", weight=600)),
    g("up", t_dep, step(46, 2, "her deposit asks for it", f"{SHARE}%", CORAL)),
    g("fade", t_over, rect(8, 46, 344, 34, "none", 9, CORAL, 2.5)),
    g("up", t_case, step(84, 3, "over the limit: open a case", "review")),
    g("up", t_pend, step(122, 4, "the money shows as", "pending", MUT)),
    g("up", t_ana, step(160, 5, "an analyst reads the path", "")),
    g("fade", t_dec, txt(342, 182, "decides", 13, LIME, "end", weight=600)),
    g("up", t_rec, rect(8, 204, 344, 66, P, 10, LIME) + txt(22, 227, "audit record", 13, MUT, "start")),
    g("pop", t_ans, pill(20, 234, 84, 28, "answer", P, LIME, LW, 13)),
    g("pop", t_path, pill(112, 234, 132, 28, "hack, new, Alice", P, LIME, LW, 12)),
    g("pop", t_labels, pill(252, 234, 90, 28, "label list", P, LIME, LW, 13)),
    cap("every answer can be explained", t_labels + 0.8, y=290, fs=14),
)

# ---------- 14 a label arrives late ----------
t_march, t_robbed, t_listed, t_days, t_between, t_land, t_follow, t_reopen, t_before, t_clean, t_treas = (
    T(14, "March twenty", 0.3), T(14, "was robbed", 2.0), T(14, "listed the thief's", 5.6), T(14, "twenty two days later", 7.0),
    T(14, "screened in between", 8.8), T(14, "new label lands", 11.4), T(14, "forward", 13.2), T(14, "reopen what", 14.4),
    T(14, "it reached", 16.4), (T(14, "it reached", 16.4) + 0.8), (T(14, "it reached", 16.4) + 1.6))
X_THEFT, X_LIST = 56, 304
figs["LateLabel"] = join(
    g("fade", 0.2, line("M16 62 H344", MID, 6) + txt(180, 18, "Ronin bridge, 2022", 13, MUT)),
    g("pop", t_march, circle(X_THEFT, 62, 9, CORAL) + txt(X_THEFT, 42, day(THEFT), 13, LW, weight=600)),
    g("fade", t_robbed, txt(X_THEFT, 90, "robbed", 13, CORAL, weight=600)),
    g("pop", t_listed, circle(X_LIST, 62, 9, LIME) + txt(X_LIST, 42, day(LISTED), 13, LW, weight=600) + txt(X_LIST, 90, "listed", 13, LIME, weight=600)),
    drawn(f"M{X_THEFT + 12} 62 H{X_LIST - 12}", t_days - 0.5, CORAL, 4),
    g("pop", t_days, txt(180, 90, f"{GAP} days", 18, LW, weight=600)),
    g("up", t_between - 1.0, rect(8, 108, 344, 130, P, 12, LW) + txt(22, 130, "our toy deposits", 13, MUT, "start")),
    g("fade", t_between - 0.4, rect(22, 140, 316, 26, MID, 7) + txt(34, 158, "before the money arrived", 13, LW, "start") + tick(318, 153)),
    g("fade", t_between, rect(22, 172, 316, 26, MID, 7) + txt(34, 190, f"{REOPEN[0]} hop from the thief", 13, LW, "start") + during(0, t_reopen + 0.3, tick(318, 185))),
    g("fade", t_between + 0.4, rect(22, 204, 316, 26, MID, 7) + txt(34, 222, f"{REOPEN[1]} hops from the thief", 13, LW, "start") + during(0, t_reopen + 0.6, tick(318, 217))),
    g("fade", t_land, txt(342, 130, "new label!", 13, CORAL, "end", weight=600)),
    drawn("M14 154 V218 m-5 -8 l5 8 l5 -8", t_follow, CORAL, 3),
    g("pop", t_reopen + 0.3, rect(22, 172, 316, 26, "none", 7, CORAL, 2.5) + txt(330, 190, "reopen", 13, CORAL, "end", weight=600)),
    g("pop", t_reopen + 0.6, rect(22, 204, 316, 26, "none", 7, CORAL, 2.5) + txt(330, 222, "reopen", 13, CORAL, "end", weight=600)),
    g("fade", t_clean, rect(22, 140, 316, 26, "none", 7, LIME, 2.5)),
    g("fade", t_treas, txt(180, 262, "OFAC: firms may consider a lookback", 13, MUT)),
    cap("a pass only means: clean as far as we knew", t_treas + 0.6, y=286, fs=13),
)

# ---------- 15 hop trade-off ----------
t_hide, t_oneh, t_fiveh, t_any, t_zero, t_share, t_split = (
    T(15, "hides twenty", 1.0), T(15, "one hop back", 4.0), T(15, "Five hops", 5.6), T(15, "Flag any trace", 7.4),
    T(15, "from zero", 9.2), T(15, "share and amount", 11.4), T(15, "splits and mixes", 14.4))
BX = [52 + 62 * i for i in range(5)]
parts = [
    g("fade", t_hide, txt(8, 18, "Mallory's deposits caught, of 20", 13, LIME, "start", weight=600)),
    g("fade", t_hide, line("M30 108 H340", MID, 2)),
    g("fade", t_any - 0.3, txt(8, 142, "honest customers held, of 100", 13, CORAL, "start", weight=600)),
    g("fade", t_any - 0.3, line("M30 236 H340", MID, 2)),
]
S1, S2 = 72 / 20, 72 / 34
for i, (limit, caught, share_rule, touch) in enumerate(ROWS):
    x = BX[i]
    t1 = t_oneh if i == 0 else t_fiveh + 0.12 * i
    h1 = caught * S1
    parts.append(g("fade", t1, rect(x, 108 - h1, 34, h1, LIME, 3) + txt(x + 17, 108 - h1 - 6, caught, 14, LW, weight=600)))
    t2 = t_zero + 0.3 * i
    h2 = touch * S2
    parts.append(g("fade", t2, rect(x, 236 - h2, 34, max(h2, 1.5), CORAL, 3) + txt(x + 17, 236 - h2 - 9, touch, 14, LW, weight=600)))
    parts.append(g("fade", t_hide, txt(x + 17, 124, f"{limit} hop" + ("s" if limit > 1 else ""), 12, MUT)))
    parts.append(g("fade", t_hide, txt(x + 17, 252, f"{limit}", 12, MUT)))
ys = 236 - ROWS[-1][2] * S2
parts += [
    drawn("M" + " L".join(f"{BX[i] + 17} {236 - r[2] * S2:.1f}" for i, r in enumerate(ROWS)), t_share, LW, 3),
    g("fade", t_share + 0.6, "".join(circle(BX[i] + 17, 236 - r[2] * S2, 4, LW) for i, r in enumerate(ROWS))),
    g("fade", t_share + 0.4, line("M20 268 H44", LW, 3) + txt(52, 272, f"share or amount rule: levels off at {ROWS[-1][2]}", 13, LW, "start")),
    g("fade", t_split, txt(180, 291, "split and mixed money can slip under it", 13, CORAL, weight=600)),
]
figs["HopTradeoff"] = join(*parts)

# ---------- 16 dust ----------
t_any, t_speck, t_holds, t_poison, t_all, t_hair, t_tiny, t_abuse = (
    T(16, "Anyone can send", 0.3), T(16, "a speck", 3.0), T(16, "fifty coins", 4.6), T(16, "poison rule", 6.4),
    T(16, "all fifty", 8.8), T(16, "haircut rule", 10.4), T(16, "under one hundredth", 12.2), T(16, "With poison", 14.6))


def stack(x0, y0, fill):
    return "".join(circle(x0 + 15 * c, y0 + 15 * r, 6, fill) for r in range(5) for c in range(10))


figs["DustSpeck"] = join(
    g("up", 0.2, wallet(44, 34, "Mallory", CORAL, CORAL, INK, 72)),
    g("up", t_holds, wallet(300, 34, "Carol", P, LW, LW, 72)),
    g("fade", t_any, line(arrow(84, 34, 258, 34), MID, 3)),
    g("fade", t_speck, move(t_speck + 0.3, -150, 0, circle(230, 34, 4.5, CORAL))),
    g("fade", t_speck + 0.3, txt(170, 62, "a speck", 13, CORAL, weight=600)),
    g("up", t_poison, rect(8, 82, 164, 168, P, 12, LW) + txt(90, 106, "poison", 15, LW, weight=600)),
    g("up", t_hair, rect(188, 82, 164, 168, P, 12, LW) + txt(270, 106, "haircut", 15, LW, weight=600)),
    g("fade", t_poison + 0.3, stack(22, 126, LIME)),
    g("fade", t_all, stack(22, 126, CORAL)),
    g("fade", t_hair + 0.3, stack(202, 126, LIME)),
    g("fade", t_tiny - 0.4, circle(337, 186, 2.2, CORAL)),
    g("pop", t_all + 0.2, txt(90, 226, f"all {POISON} flagged", 15, CORAL, weight=600)),
    g("pop", t_tiny, txt(270, 222, f"under {DUST_BELOW}%", 15, LIME, weight=600) + txt(270, 240, "of Carol's coins", 12, MUT)),
    cap("anyone can send a speck to anyone", t_abuse, y=282),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
