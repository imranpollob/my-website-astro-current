"""Generate the sd-wallet-backend short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-wallet-backend/figures.py src/components/shorts/figures/sd-wallet-backend
Every number comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/sd-wallet-backend/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-wallet-backend"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"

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
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

def find(name, pattern):
    for line in open(os.path.join(HERE, "sims", name)).read().split("\n"):
        m = re.fullmatch(pattern, line)
        if m:
            return m.groups()
    raise AssertionError((name, pattern))


BLOCK0, START = map(int, find("walk.out", r"start block (\d+) balance (\d+)"))
BOB_BLOCK, SHOWN, FINAL = find("walk.out", r"bob pays 5 in block (\d+): shown (\d+) final (\d+) .*")
MAL_BLOCK, MAL_HASH, MAL_SHOWN = find("walk.out", r"mallory pays 9 in block (\d+) hash (\w+): shown (\d+) .*")[:3]
_, NEW_HASH, BACK = find("walk.out", r"block (\d+) replaced by (\w+): shown (\d+) .*")
BOB_BLOCK, SHOWN, MAL_BLOCK, MAL_SHOWN, BACK = map(int, (BOB_BLOCK, SHOWN, MAL_BLOCK, MAL_SHOWN, BACK))
PAY, MPAY = SHOWN - START, MAL_SHOWN - BACK
assert (START, PAY, MPAY, BACK) == (10, 5, 9, 15)
SCREENS = int(find("endtoend.out", r"runs \d+ reorgs \d+ screens (\d+)")[0])
MIXED = int(find("endtoend.out", r"mixed blocks: screens that disagree (\d+) .*")[0])
PINNED = int(find("endtoend.out", r"pinned block: screens that disagree (\d+)")[0])
EARLY_GONE = int(find("endtoend.out", r"early alerts \d+ for removed payments (\d+)")[0])
LATE_GONE = int(find("endtoend.out", r"final-choice alerts \d+ for removed payments (\d+)")[0])
USERS, OPENS, READS, NCHAINS, PEAKX = map(int, find("estimates.out", r"users (\d+) opens (\d+) reads (\d+) chains (\d+) peakfactor (\d+)"))
AVG, PEAK = map(int, find("estimates.out", r"average (\d+) peak (\d+)"))
BTC, SOL = _facts.OTHER_HOLDINGS["BTC"], _facts.OTHER_HOLDINGS["SOL"]
WATCHED = int(find("estimates.out", r"watched (\d+)")[0])
POLL, RATIO = map(int, find("estimates.out", r"poll (\d+) ratio (\d+)"))
TOTAL = int(find("tokens.out", r"total (\d+)")[0])
TOKEN_ROWS = []
for line in open(os.path.join(HERE, "sims", "tokens.out")).read().split("\n"):
    m = re.fullmatch(r"(shown|hidden) (\w+) ([\w-]+) (\d+)(?: value (\d+))?( price old)?", line)
    if m:
        TOKEN_ROWS.append(m.groups())
assert [r[0] for r in TOKEN_ROWS] == ["shown", "shown", "hidden", "hidden"]
PRICE = [int(find("tokens.out", rf"price {r[2]} (\d+)")[0]) for r in TOKEN_ROWS[:2]]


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


def cap(s, d, y=294, color=LIME, fs=14):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def travel(t, x0, y0, x1, y1, fill=LIME, r=6, show=None):
    """A dot that appears at (x0, y0) just before t, slides to (x1, y1), then leaves."""
    return during(t - 0.1, t + 1.0, move(t, x0 - x1, y0 - y1, circle(x1, y1, r, fill)))


def join(*parts):
    return "\n".join(parts)


# ---------- the system map: the same boxes in the same places on every card ----------
BOX = {  # name: x, y, w, h, title, second line
    "prices": (120, 16, 92, 46, "price feed", "part 29"),
    "gateway": (240, 16, 96, 46, "gateway", "+ cache"),
    "api": (120, 100, 92, 46, "our server", "wallet API"),
    "indexer": (240, 100, 96, 46, "indexer", "rows"),
    "watcher": (120, 182, 92, 46, "watcher", "+ notifier"),
    "stream": (240, 182, 96, 46, "stream", "part 17"),
    "nodes": (120, 250, 216, 26, "nodes: 3 chains", None),
}
LINKS = {
    "phone-api": "M100 123 H120",
    "api-gateway": "M212 108 L240 52",
    "api-indexer": "M212 123 H240",
    "api-prices": "M166 100 V62",
    "api-nodes": "M166 146 V250",
    "nodes-stream": "M288 250 V228",
    "stream-indexer": "M288 182 V146",
    "indexer-watcher": "M240 140 L212 190",
    "watcher-phone": "M120 205 H100",
    "gateway-nodes": "M336 39 H348 V263 H336",
}


def box(name, stroke=MID, fill=P, ink=LW):
    x, y, w, h, a, b = BOX[name]
    out = rect(x, y, w, h, fill, 9, stroke)
    if b is None:
        return out + txt(x + w / 2, y + h / 2 + 5, a, 13, ink, weight=600)
    return out + txt(x + w / 2, y + 20, a, 13, ink, weight=600) + txt(x + w / 2, y + 37, b, 12, MUT if ink == LW else ink)


def lit(name, d, color=LIME):
    x, y, w, h = BOX[name][:4]
    return g("fade", d, rect(x, y, w, h, "none", 9, color, 3))


def link(name, color=MID, w=2.5, dash=False):
    return line(LINKS[name], color, w, dash)


def phone(rows, extra=""):
    """The phone at the left. rows: list of (chain, balance svg)."""
    out = rect(8, 16, 92, 210, P, 14, LW, 2.5) + rect(36, 23, 36, 5, MID, 2) + txt(54, 46, "Alice", 13, MUT)
    for i, (chain, val) in enumerate(rows):
        y = 56 + 30 * i
        out += rect(14, y, 80, 26, G, 6) + txt(20, y + 18, chain, 13, LW, "start", weight=600) + val
    return out + extra


def bal(i, v, color=LIME):
    return txt(88, 74 + 30 * i, v, 14, color, "end", weight=600)


CHAINS = ["ETH", "BTC", "SOL"]
STILL = [("ETH", bal(0, START)), ("BTC", bal(1, BTC)), ("SOL", bal(2, SOL))]

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    *[link(n, LIME if n == "watcher-phone" else MID) for n in ("phone-api", "api-gateway", "api-indexer", "api-prices", "nodes-stream", "stream-indexer", "indexer-watcher", "watcher-phone", "gateway-nodes")],
    g("up", 0.2, phone(STILL)),
    g("pop", 1.5, rect(14, 162, 80, 54, LIME, 8) + txt(54, 184, f"Bob +{PAY}", 14, G, weight=600) + txt(54, 204, "pending", 13, G)),
    *[g("pop", 0.4 + 0.12 * i, box(n, LIME if n in ("api", "indexer") else MID))
      for i, n in enumerate(["api", "gateway", "indexer", "prices", "stream", "watcher", "nodes"])],
)

# ---------- 2 the problem ----------
t_open, t_eth, t_btc, t_sol, t_past, t_bob, t_buzz, t_nochain, t_behind = (
    T(2, "Alice opens", 0.3), T(2, "Ethereum", 2.2), T(2, "Bitcoin", 3.0), T(2, "Solana", 3.8), T(2, "past payments", 4.8),
    T(2, "When Bob", 6.0), T(2, "buzzes", 7.2), T(2, "no chain", 8.6), T(2, "what sits behind", 11.0))
parts = [g("up", t_open, phone([(c, "") for c in CHAINS]))]
for i, (t, v) in enumerate([(t_eth, START), (t_btc, BTC), (t_sol, SOL)]):
    parts.append(g("pop", t, bal(i, v)))
parts += [
    g("up", t_past, txt(20, 164, "history", 12, MUT, "start") + rect(14, 170, 80, 8, MID, 3) + rect(14, 184, 80, 8, MID, 3)
      + rect(14, 198, 80, 8, MID, 3)),
    g("fade", t_bob, rect(248, 30, 88, 40, P, 10, LW) + txt(292, 55, "Bob", 14, LW, weight=600)),
    g("fade", t_bob + 0.3, line("M248 50 H116 m12 -8 l-12 8 l12 8", LIME, 3) + txt(182, 40, f"sends {PAY}", 13, LIME, weight=600)),
    g("pop", t_buzz, g("shake", t_buzz + 0.2, rect(10, 20, 88, 34, LIME, 10) + txt(54, 42, f"buzz! Bob +{PAY}", 12, G, weight=600))),
    g("fade", t_nochain, rect(122, 96, 214, 56, P, 10, CORAL) + txt(229, 119, "the chains", 14, LW, weight=600)
      + txt(229, 139, "do not know her app", 13, CORAL)),
    g("up", t_behind, rect(122, 172, 214, 54, P, 10, MUT, 2, True) + txt(229, 207, "?", 28, LIME, weight=600)),
    cap("what sits behind the screen?", t_behind + 0.4, y=270),
]
figs["Problem"] = join(*parts)

# ---------- 3 requirements ----------
t_show, t_mill, t_sec, t_final, t_nokey, t_stay, t_read, t_spend = (
    T(3, "Show balances", 0.4), T(3, "millions", 2.0), T(3, "about a second", 3.6), T(3, "Never call", 5.0),
    T(3, "hold no keys", 6.8), T(3, "Keys stay", 8.0), T(3, "read the chains", 10.0), T(3, "cannot spend", 11.4))
items = [(t_show, "balances, history, alerts", LW), (t_mill, "millions of users", LW), (t_sec, f"screen in about {_facts.SCREEN_SECONDS} s", LW),
         (t_final, "pending is never \"final\"", LIME), (t_nokey, "servers hold no keys", LIME)]
parts = []
for i, (t, s, col) in enumerate(items):
    y = 14 + 36 * i
    parts.append(g("up", t, rect(16, y, 328, 30, P, 8, MID) + tick(36, y + 15) + txt(58, y + 20, s, 14, col, "start", weight=600)))
key = (circle(0, 0, 10, "none", LIME, 4) + line("M10 0 H34 M26 0 V9 M34 0 V9", LIME, 4))
parts += [
    g("up", t_stay, rect(16, 200, 120, 72, P, 14, LW, 2.5) + txt(76, 222, "Alice's phone", 13, LW, weight=600)
      + f'<g transform="translate(62 247)">{key}</g>'),
    g("up", t_read - 0.3, rect(224, 200, 120, 72, P, 10, MID) + txt(284, 232, "our servers", 14, LW, weight=600)
      + txt(284, 254, "no keys", 13, MUT)),
    drawn("M224 222 H142 m10 -7 l-10 7 l10 7", t_read, LIME, 3),
    g("fade", t_read + 0.2, txt(180, 212, "read", 13, LIME, weight=600)),
    g("pop", t_spend, g("shake", t_spend + 0.3, circle(180, 250, 15, CORAL) + cross(180, 250, 6, INK))),
    cap("a break-in cannot sign for Alice", t_spend + 0.4, y=292),
]
figs["Needs"] = join(*parts)

# ---------- 4 estimates ----------
t_mk, t_day, t_open5, t_reads, t_avg, t_peak, t_three, t_watch = (
    T(4, "made up", 0.3), T(4, "Five million", 2.0), T(4, "five times", 3.6), T(4, "twelve balances", 5.2),
    T(4, "three thousand five hundred", 7.0), T(4, "ten thousand", 9.2), T(4, "three chains", 11.0), T(4, "fifteen million", 13.0))


def calc(y, t, left, right, color=LW):
    return g("up", t, rect(16, y, 328, 36, P, 8, MID) + txt(30, y + 23, left, 13, MUT, "start") + txt(330, y + 24, right, 16, color, "end", weight=600))


figs["Sizes"] = join(
    g("fade", t_mk, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    calc(30, t_day, "people a day", f"{USERS:,}"),
    calc(72, t_open5, "app opens each", f"× {OPENS}"),
    calc(114, t_reads, "balance reads per open", f"× {READS}"),
    calc(156, t_avg, "reads a second", f"≈ {AVG:,}", LIME),
    calc(198, t_peak, f"at the peak, × {PEAKX}", f"≈ {PEAK:,}", LIME),
    g("up", t_watch, rect(16, 242, 328, 36, LIME, 8) + txt(30, 265, f"watched: {USERS // 1_000_000}M × {NCHAINS} chains", 13, G, "start")
      + txt(330, 266, f"{WATCHED:,}", 16, G, "end", weight=600)),
    cap("two different loads", t_watch + 0.5, y=296),
)

# ---------- 5 first design ----------
t_phone, t_asks, t_node, t_hist, t_spot, t_again, t_easy = (
    T(5, "The phone asks", 1.2), T(5, "our server", 2.0), T(5, "asks a node", 3.2), T(5, "For history", 5.4),
    T(5, "To spot new", 7.0), T(5, "again and again", 9.2), T(5, "easy to build", 10.6))
parts = [
    g("fade", 0.1, phone(STILL)),
    g("up", t_asks, link("phone-api", LW) + box("api", LW)),
    g("up", t_node, link("api-nodes", LW) + box("nodes", LW)),
    travel(t_phone, 100, 123, 120, 123),
    travel(t_node, 166, 148, 166, 244),
    travel(t_node + 0.9, 166, 244, 166, 148, LW),
    g("fade", t_node + 0.2, txt(178, 176, "balance?", 13, LW, "start", weight=600)),
    g("fade", t_hist, txt(178, 198, "history? search the chain", 13, MUT, "start")),
    g("fade", t_spot, txt(178, 220, "new payments? ask again", 13, MUT, "start")),
]
for k in range(3):
    parts.append(travel(t_again + 0.45 * k, 166, 148, 166, 244, LIME, 5))
parts.append(cap("one call per question", t_easy, y=294))
figs["FirstDesign"] = join(*parts)

# ---------- 6 what breaks ----------
t_hist, t_block, t_num, t_search, t_open_, t_alerts, t_five, t_over, t_forty = (
    T(6, "History first", 0.4), T(6, "balance call", 2.0), T(6, "how much", 4.0), T(6, "searching block", 6.0), T(6, "after block", 7.6),
    T(6, "Then alerts", 9.0), T(6, "five million", 10.0), T(6, "four hundred thousand", 14.0), T(6, "forty times", 16.0))
parts = [g("fade", 0.1, phone(STILL)), g("fade", 0.1, link("phone-api") + box("api") + link("api-nodes") + box("nodes")),
         g("fade", t_hist, txt(120, 24, "history: search the chain", 13, MUT, "start"))]
for i in range(6):
    x = 120 + 36 * i
    parts.append(g("pop", t_block + 0.1 * i, rect(x, 34, 30, 34, P, 6, MID) + txt(x + 15, 56, f"{BLOCK0 - 5 + i}", 13, MUT)))
for i in range(6):
    x = 120 + 36 * i
    parts.append(during(t_search + 0.3 * i, t_search + 0.3 * i + 0.5, rect(x, 34, 30, 34, "none", 6, CORAL, 3)))
parts += [
    g("fade", t_open_, txt(120, 88, "block after block, every open", 13, CORAL, "start", weight=600)),
    g("fade", t_alerts, txt(178, 168, "calls a second", 14, MUT, "start")),
    g("up", t_five, txt(178, 190, f"screens {PEAK:,}", 15, LW, "start")
      + rect(178, 196, max(3, 164 * PEAK / POLL), 10, LIME, 2)),
    g("fade", t_over - 0.4, txt(178, 228, f"alerts {POLL:,}", 15, CORAL, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_over:.2f}s" x="178" y="234" width="164" height="10" rx="2" fill="{CORAL}"/>',
]
for k in range(5):
    parts.append(g("fade", t_five + 0.35 * k, line(f"M{132 + 8 * k} 146 V250", CORAL, 2)))
parts += [
    g("fade", t_over, rect(120, 250, 216, 26, "none", 9, CORAL, 3)),
    cap(f"asking again and again: {RATIO} times the peak", t_forty, y=294, color=CORAL),
]
figs["WhatBreaks"] = join(*parts)

# ---------- 8 the indexer ----------
t_built, t_reads, t_once, t_files, t_look, t_stream, t_arrive, t_repl, t_undo = (
    T(8, "Part sixteen", 0.3), T(8, "reads each", 2.0), T(8, "block once", 2.8), T(8, "files every payment", 4.2),
    T(8, "quick lookup", 7.4), T(8, "A stream", 8.8), T(8, "brings blocks", 10.2), T(8, "replaces a block", 12.6), T(8, "undoes its rows", 14.0))
row_ok = (rect(128, 36, 208, 26, G, 6) + txt(136, 54, "Alice", 13, LW, "start", weight=600) + txt(232, 54, f"from Bob +{PAY}", 13, LIME))
parts = [
    g("fade", 0.1, phone(STILL)),
    g("fade", 0.1, link("phone-api") + box("api") + box("nodes")),
    g("up", t_built, box("indexer", LIME)),
    g("fade", t_built + 0.3, link("api-indexer", LW)),
    g("up", t_stream, box("stream", LIME)),
    drawn(LINKS["nodes-stream"], t_stream + 0.4, LW),
    drawn(LINKS["stream-indexer"], t_stream + 0.8, LW),
    travel(t_reads, 288, 250, 288, 146, LIME, 7),
    g("up", t_files, rect(120, 8, 224, 84, P, 10, MID) + txt(130, 27, "rows, filed by address", 13, MUT, "start") + row_ok),
    g("pop", t_look, rect(128, 36, 208, 26, "none", 6, LIME, 3)),
    travel(t_look, 240, 123, 212, 123, LIME),
    travel(t_arrive, 288, 250, 288, 190, LIME, 7),
    travel(t_arrive + 0.6, 288, 182, 288, 146, LIME, 7),
    g("pop", t_arrive + 1.0, rect(128, 64, 208, 24, G, 6) + txt(136, 81, "Alice", 13, LW, "start", weight=600) + txt(232, 81, f"from Mallory +{MPAY}", 13, LIME)),
    g("fade", t_repl, lit("nodes", t_repl, CORAL)),
    g("fade", t_undo, rect(128, 64, 208, 24, "none", 6, CORAL, 2.5) + line("M134 76 H326", CORAL, 3)),
    cap("read once, look up forever", t_undo + 0.6, y=294),
]
figs["Indexer"] = join(*parts)

# ---------- 9 one block ----------
t_gate, t_trap, t_hsit, t_ahead, t_ask, t_read, t_cache = (
    T(9, "gateway", 1.0), T(9, "mixing blocks", 3.2), T(9, "History may stop", 4.6), T(9, "node is at", 7.2), T(9, "ask the indexer", 9.0),
    T(9, "read each balance", 11.4), T(9, "Cache it", 13.6))
t_toy = t_ahead + 1.4  # the mixed-block count arrives with the mixed screen
figs["OneBlock"] = join(
    g("fade", 0.1, phone(STILL)),
    g("fade", 0.1, link("phone-api") + box("api") + link("api-indexer", LW) + box("indexer") + link("nodes-stream") + link("stream-indexer")
      + box("stream") + box("nodes")),
    g("up", t_gate, box("gateway", LIME)),
    drawn(LINKS["api-gateway"], t_gate + 0.3, LW),
    drawn(LINKS["gateway-nodes"], t_gate + 0.6, LW),
    during(t_hsit, t_ask, pill(236, 151, 104, 26, f"at block {BLOCK0}", P, CORAL, LW, 13)),
    during(t_ahead, t_ask, pill(236, 66, 104, 26, f"at block {BOB_BLOCK}", P, CORAL, LW, 13)),
    during(t_ahead + 0.5, t_ask, txt(166, 176, "mixed!", 16, CORAL, weight=600)),
    travel(t_ask, 212, 123, 240, 123, LIME),
    g("pop", t_ask + 0.8, pill(236, 151, 104, 26, f"at block {BLOCK0}", P, LIME, LIME, 13)),
    g("pop", t_read, pill(228, 66, 116, 26, "read at its hash", P, LIME, LIME, 12)),
    travel(t_read + 0.5, 166, 123, 240, 40, LIME),
    g("pop", t_cache, pill(108, 24, 120, 40, "cache by hash", LIME, LIME, G, 13)),
    g("fade", t_toy, rect(104, 178, 128, 62, P, 8, MID) + txt(168, 196, f"{SCREENS:,} toy screens", 12, MUT)
      + txt(168, 215, f"mixed: {MIXED:,} wrong", 13, CORAL, weight=600)),
    g("fade", t_read + 1.0, txt(168, 233, f"pinned: {PINNED} wrong", 13, LIME, weight=600)),
    cap("one screen, one block", t_cache + 0.8, y=296),
)

# ---------- 10 watcher ----------
t_log, t_watch, t_check, t_set, t_match, t_grow, t_fifteen = (
    T(10, "to a log", 1.2), T(10, "A watcher", 2.6), T(10, "checks each receiver", 4.0), T(10, "watched addresses", 5.6),
    T(10, "A match", 6.8), T(10, "work now grows", 8.8), T(10, "Fifteen million", 11.4))


def tx_row(y, s, color):
    return rect(128, y, 90, 22, G, 6, color, 1.5) + txt(173, y + 16, s, 13, LW, weight=600)


figs["Watcher"] = join(
    g("fade", 0.1, phone(STILL)),
    g("fade", 0.1, link("phone-api") + box("api") + link("api-indexer") + box("indexer") + link("nodes-stream") + link("stream-indexer")
      + box("stream") + box("nodes")),
    g("up", t_watch, box("watcher", LIME)),
    drawn(LINKS["indexer-watcher"], t_log, LIME, 3),
    g("fade", t_log + 0.2, txt(219, 162, "log", 13, LIME, "end", weight=600)),
    g("up", t_check, tx_row(14, "to Alice", MID) + tx_row(40, "to 0x7c…", MID) + tx_row(66, "to 0x19…", MID)),
    g("up", t_set, rect(236, 14, 108, 74, P, 10, LIME) + txt(290, 36, "watched set", 13, LIME, weight=600)
      + txt(290, 57, "Alice ...", 13, LW) + g("fade", t_fifteen, txt(290, 78, f"{WATCHED:,}", 13, LW, weight=600))),
    g("pop", t_check + 0.8, cross(226, 51, 5, MUT, 2.5)),
    g("pop", t_check + 1.2, cross(226, 77, 5, MUT, 2.5)),
    g("pop", t_match, tick(226, 25)),
    g("fade", t_match, rect(128, 14, 90, 22, "none", 6, LIME, 3)),
    travel(t_match + 0.4, 173, 36, 166, 182, LIME, 7),
    drawn(LINKS["watcher-phone"], t_match + 1.1, LIME, 3),
    g("pop", t_match + 1.4, g("shake", t_match + 1.6, rect(12, 160, 84, 30, LIME, 8) + txt(54, 180, f"Bob +{PAY}", 13, G, weight=600))),
    cap("cost follows chain traffic, not users", t_grow, y=296),
)

# ---------- 11 how sure ----------
t_fin, t_tags, t_15, t_btc, t_enough, t_sol, t_two, t_pend, t_final = (
    T(11, "The Blockchain short", 0.3), T(11, "Ethereum's tags", 2.0), T(11, "fifteen minutes", 4.0), T(11, "Bitcoin counts", 7.0),
    T(11, "how many", 9.0), T(11, "Solana has", 10.4), T(11, "two words", 13.6), T(11, "Pending could", 14.8), T(11, "Final is settled", 16.6))


def lane(y, t, name, a, b):
    return g("up", t, rect(16, y, 328, 46, P, 9, MID) + txt(28, y + 28, name, 14, LW, "start", weight=600)) + a + b


figs["HowSure"] = join(
    lane(12, t_tags, "Ethereum", g("fade", t_tags + 0.4, txt(216, 40, "latest · safe", 13, MUT)),
         g("fade", t_15, txt(334, 32, "finalized", 13, LIME, "end", weight=600) + txt(334, 50, f"about {_facts.FINALITY_MINUTES} min", 12, LIME, "end"))),
    lane(66, t_btc, "Bitcoin", g("fade", t_btc + 0.4, txt(216, 94, "1, 2, 3 …", 13, MUT)),
         g("fade", t_enough, txt(334, 94, "our number", 13, LIME, "end", weight=600))),
    lane(120, t_sol, "Solana", g("fade", t_sol + 0.4, txt(216, 148, "processed", 13, MUT)),
         g("fade", t_sol + 1.2, txt(334, 148, "finalized", 13, LIME, "end", weight=600))),
    drawn("M180 170 V196 H100 V206", t_two, MUT, 2.5),
    drawn("M180 170 V196 H260 V206", t_two + 0.2, LIME, 2.5),
    g("pop", t_two + 0.3, pill(40, 208, 120, 36, "pending", P, MUT, LW, 16)),
    g("pop", t_two + 0.6, pill(200, 208, 120, 36, "final", LIME, LIME, G, 16)),
    g("fade", t_pend + 0.2, txt(100, 266, "could still vanish", 13, CORAL, weight=600)),
    g("fade", t_final, txt(260, 266, "we treat it as settled", 13, LIME, weight=600)),
    cap("one shape for every chain", t_final + 0.8, y=294),
)

# ---------- 12 tokens ----------
t_name, t_spam, t_check, t_list, t_price, t_hide, t_total = (
    T(12, "picks its own name", 0.6), T(12, "Spam tokens", 4.2), T(12, "check each contract", 6.6), T(12, "token list", 8.4),
    T(12, "price from", 11.0), T(12, "Hide the rest", 13.4), T(12, "leave them out", 14.8))
ADDR = [r[1][:6] for r in TOKEN_ROWS]
NAMES = [r[2] for r in TOKEN_ROWS]
AMT = [int(r[3]) for r in TOKEN_ROWS]


def token_row(i, color):
    y = 36 + 34 * i
    amt = f"{AMT[i]:,}"
    return (rect(12, y, 220, 28, P, 7, color) + txt(20, y + 19, NAMES[i], 13, LW, "start", weight=600)
            + txt(150, y + 19, amt, 12, MUT, "end") + txt(226, y + 19, ADDR[i], 12, LW, "end", code=True))


parts = [g("out", t_name + 1.3, g("fade", 0.1, txt(12, 24, "tokens at Alice's address (toy)", 13, MUT, "start"))),
         g("fade", t_name + 1.6, txt(12, 24, f"two of them are called {NAMES[0]} (toy)", 13, LW, "start", weight=600))]
t_in = [0.2, t_name + 0.2, t_name + 1.0, t_spam]
for i in range(4):
    parts.append(g("up", t_in[i], token_row(i, MID)))
parts += [
    g("fade", t_name + 1.3, rect(20, 108, 44, 20, "none", 4, WHITE, 1.5, True) + rect(20, 40, 44, 20, "none", 4, WHITE, 1.5, True)),
    g("up", t_list, rect(244, 36, 104, 62, P, 9, LIME) + txt(296, 58, "trusted list", 13, LIME, weight=600)
      + txt(296, 76, ADDR[0], 12, LW, code=True) + txt(296, 92, ADDR[1], 12, LW, code=True)),
    g("fade", t_check + 0.8, rect(12, 36, 220, 28, "none", 7, LIME, 2.5) + rect(12, 70, 220, 28, "none", 7, LIME, 2.5)),
    g("up", t_price, rect(244, 108, 104, 44, P, 9, LIME) + txt(296, 126, "price feed", 13, LW, weight=600) + txt(296, 144, "part 29", 12, MUT)),
    g("pop", t_price + 0.6, txt(12, 196, f"{NAMES[0]} {AMT[0]} × {PRICE[0]} = {TOKEN_ROWS[0][4]}", 14, LW, "start", code=True)),
    g("pop", t_price + 1.2, txt(12, 220, f"{NAMES[1]} {AMT[1]} × {PRICE[1]} = {TOKEN_ROWS[1][4]}", 14, LW, "start", code=True)
      + pill(184, 206, 84, 20, "price old", P, CORAL, CORAL, 12)),
    g("fade", t_hide, rect(12, 104, 220, 62, "none", 8, CORAL, 2.5, True)
      + pill(244, 160, 104, 26, "hidden", CORAL, CORAL, INK, 13)),
    g("up", t_total, rect(12, 236, 336, 36, LIME, 9) + txt(26, 259, "total on screen", 14, G, "start")
      + txt(334, 260, f"{TOTAL} toy dollars", 16, G, "end", weight=600)),
    cap("trust the contract address", t_total + 0.6, y=292),
]
figs["Tokens"] = join(*parts)

# ---------- 13 the walk ----------
t_chose, t_bob, t_block, t_row, t_spot, t_buzz, t_ask, t_shows, t_more, t_isfinal, t_turns = (
    T(13, "early alerts", 0.5), T(13, "Bob sends", 1.8), T(13, "a block carries", 3.4), T(13, "indexer adds", 4.8), T(13, "watcher spots", 6.4),
    T(13, "phone buzzes", 8.0), T(13, "app asks again", 9.6), T(13, "shows fifteen", 10.8), T(13, "More blocks", 13.0),
    T(13, "block is final", 14.8), T(13, "row turns final", 16.0))
base = [link(n) for n in ("phone-api", "api-gateway", "api-indexer", "api-prices", "nodes-stream", "stream-indexer", "indexer-watcher", "watcher-phone", "gateway-nodes")]
base += [box(n) for n in BOX]


def note(t, label, color=LIME, t_out=None):
    s = g("pop", t, g("shake", t + 0.2, rect(12, 196, 84, 26, color, 8) + txt(54, 214, label, 13, G if color == LIME else INK, weight=600)))
    return g("out", t_out, s) if t_out else s


walk_rows = [("ETH", g("out", t_shows, bal(0, START)) + g("fade", t_shows + 0.3, bal(0, SHOWN))), ("BTC", bal(1, BTC)), ("SOL", bal(2, SOL))]
parts = [
    g("fade", 0.1, join(*base) + phone(walk_rows)),
    g("fade", t_chose, txt(54, 175, "alerts: early", 12, LIME)),
    g("fade", t_bob, pill(120, 74, 92, 20, f"Bob pays {PAY}", LIME, LIME, G, 12)),
    g("fade", t_block, lit("nodes", t_block)),
    travel(t_block + 0.2, 288, 250, 288, 190, LIME, 7),
    lit("stream", t_block + 0.6),
    travel(t_block + 0.9, 288, 182, 288, 146, LIME, 7),
    lit("indexer", t_row),
    g("out", t_turns, g("pop", t_row + 0.2, pill(236, 151, 104, 26, f"+{PAY} pending", P, MUT, LW, 13))),
    g("pop", t_turns + 0.4, pill(236, 151, 104, 26, f"+{PAY} final ✓", LIME, LIME, G, 13)),
    travel(t_spot, 240, 140, 212, 190, LIME, 7),
    lit("watcher", t_spot + 0.3),
    travel(t_buzz - 0.4, 120, 205, 100, 205, LIME),
    note(t_buzz, f"Bob +{PAY}"),
    travel(t_ask, 100, 123, 120, 123, LW),
    lit("api", t_ask),
    lit("gateway", t_ask + 0.5),
    lit("prices", t_ask + 0.9),
    g("out", t_turns, g("fade", t_shows + 0.4, rect(14, 56, 80, 26, "none", 6, LW, 1.5, True) + txt(54, 158, f"{PAY} ETH pending", 12, LW, weight=600))),
    g("fade", t_turns + 0.4, txt(54, 158, "all final", 13, LIME, weight=600)),
]
for k in range(3):
    parts.append(g("pop", t_more + 0.45 * k, rect(120 + 32 * k, 232, 28, 16, MID, 3, LW, 1.5) + txt(134 + 32 * k, 245, "+1", 12, LW)))
parts.append(cap(f"one buzz, then {SHOWN} is final", t_turns + 1.0, y=294))
figs["Walk"] = join(*parts)

# ---------- 14 the reorg walk ----------
t_mal, t_buzz, t_then, t_repl, t_strike, t_drop, t_cannot, t_had, t_toy = (
    T(14, "Mallory sends", 0.5), T(14, "phone buzzes", 2.6), T(14, "Then the chain", 4.6), T(14, "replaces that block", 5.4),
    T(14, "strikes out", 7.6), T(14, "drops back", 9.2), T(14, "cannot be taken back", 11.0), T(14, "With final", 12.8), T(14, "In our toy", 15.6))
reorg_rows = [("ETH", g("out", t_mal + 0.8, bal(0, BACK)) + during(t_mal + 1.1, t_drop, bal(0, MAL_SHOWN, MUT))
               + g("fade", t_drop + 0.3, bal(0, BACK))), ("BTC", bal(1, BTC)), ("SOL", bal(2, SOL))]
parts = [
    g("fade", 0.1, join(*base) + phone(reorg_rows)),
    g("fade", t_mal, pill(108, 72, 116, 24, f"Mallory +{MPAY}", CORAL, CORAL, INK, 14)),
    travel(t_mal + 0.2, 288, 250, 288, 146, CORAL, 7),
    g("out", t_strike, g("pop", t_mal + 0.8, pill(236, 151, 104, 26, f"+{MPAY} pending", P, MUT, LW, 13))),
    g("out", t_drop, g("fade", t_mal + 1.1, rect(14, 56, 80, 26, "none", 6, CORAL, 1.5, True) + txt(54, 158, f"{MPAY} ETH pending", 12, LW, weight=600))),
    travel(t_buzz - 0.4, 120, 205, 100, 205, CORAL),
    note(t_buzz, f"Mallory +{MPAY}", CORAL),
    g("fade", t_repl, lit("nodes", t_repl, CORAL) + txt(228, 246, f"block {MAL_BLOCK} replaced", 13, CORAL, weight=600)),
    travel(t_repl + 0.6, 288, 250, 288, 146, CORAL, 7),
    g("pop", t_strike, pill(236, 151, 104, 26, f"+{MPAY} removed", CORAL, CORAL, INK, 13)),
    g("fade", t_cannot, rect(10, 194, 88, 30, "none", 9, WHITE, 2, True)),
    g("fade", t_cannot, txt(54, 244, "already sent", 14, CORAL, weight=600)),
    g("up", t_had, rect(112, 2, 232, 68, P, 9, LIME) + txt(228, 23, "with final alerts instead", 13, MUT)
      + txt(228, 45, "no buzz at all", 16, LIME, weight=600)),
    g("fade", t_toy, txt(228, 63, f"toy runs, false final alerts: {LATE_GONE}", 13, LW)),
    cap("the screen heals, a sent alert cannot", t_cannot + 0.4, y=294, color=CORAL),
]
figs["Reorg"] = join(*parts)

# ---------- 15 push is a nudge ----------
t_svc, t_best, t_order, t_off, t_one, t_never, t_tap, t_ask = (
    T(15, "push service", 0.8), T(15, "best effort", 2.8), T(15, "out of order", 4.6), T(15, "phone is offline", 6.4), T(15, "only one", 7.8),
    T(15, "never put the truth", 9.2), T(15, "Alice taps", 11.0), T(15, "asks our server again", 12.4))


def msg(n, x, y, color=LW):
    return rect(x, y, 58, 26, color, 6) + txt(x + 29, y + 18, f"push {n}", 13, G, weight=600)


parts = [
    g("fade", 0.1, box("watcher")),
    g("fade", 0.1, rect(8, 16, 92, 210, P, 14, LW, 2.5) + rect(36, 23, 36, 5, MID, 2) + txt(54, 46, "Alice", 13, MUT)),
    g("up", t_svc, rect(224, 182, 120, 46, P, 9, LW) + txt(284, 202, "push service", 13, LW, weight=600) + txt(284, 219, "Apple, for one", 12, MUT)),
    g("fade", t_svc + 0.3, line("M212 205 H224", LW)),
    g("fade", t_best, pill(232, 150, 104, 24, "best effort", P, CORAL, CORAL, 13)),
    g("fade", t_order, txt(166, 26, "sent: 1, 2, 3", 13, MUT)),
    during(t_order + 0.3, t_off, move(t_order + 0.6, 180, 140, msg(2, 25, 62))),
    during(t_order + 0.8, t_off, move(t_order + 1.1, 180, 106, msg(1, 25, 96))),
    g("fade", t_off, rect(12, 52, 84, 26, CORAL, 7) + txt(54, 70, "offline", 13, INK, weight=600)),
    g("fade", t_one, rect(234, 96, 92, 44, "none", 8, LIME, 2, True) + txt(280, 90, "kept: one", 13, LIME, weight=600) + msg(3, 251, 105)),
    g("fade", t_one, msg(1, 128, 36, MUT) + msg(2, 128, 66, MUT) + cross(198, 49, 5) + cross(198, 79, 5)),
    g("fade", t_never, txt(180, 250, "a push says: something changed", 13, LW, weight=600)),
    g("pop", t_tap, msg(3, 25, 96, LIME) + circle(86, 124, 9, "none", WHITE, 3) + txt(54, 136, "tap", 13, LW, weight=600)),
    g("up", t_ask, box("api", LIME)),
    drawn("M100 123 H120", t_ask, LIME, 3),
    travel(t_ask + 0.3, 100, 123, 120, 123, LIME),
    g("pop", t_ask + 1.0, rect(12, 138, 84, 46, G, 8, LIME) + txt(54, 158, "the truth:", 12, MUT) + txt(54, 176, f"ETH {SHOWN}", 14, LIME, weight=600)),
    cap("the push nudges, the backend answers", t_ask + 1.2, y=286),
]
figs["Nudge"] = join(*parts)

# ---------- 16 trade-off ----------
t_quick, t_never, t_learns, t_store, t_let, t_early, t_final = (
    T(16, "app quick", 0.8), T(16, "never reads", 2.4), T(16, "learns that", 4.2), T(16, "store as little", 6.8),
    T(16, "choose her", 9.6), T(16, "Early ones", 11.0), T(16, "Final ones", 13.0))
parts = [g("up", t_quick, rect(236, 16, 108, 112, P, 10, LW) + txt(290, 40, "our backend", 13, LW, weight=600) + txt(290, 60, "quick for Alice", 12, LIME))]
for i, a in enumerate(["ETH address", "BTC address", "SOL address"]):
    y = 16 + 40 * i
    parts.append(g("up", t_never + 0.2 * i, pill(16, y, 112, 32, a, P, MID, LW, 13)))
    parts.append(drawn(f"M128 {y + 16} L236 {84 + 12 * i}", t_learns + 0.25 * i, CORAL, 2.5))
parts += [
    g("pop", t_learns + 0.9, pill(246, 78, 88, 40, "one phone", CORAL, CORAL, INK, 13)),
    g("up", t_store, pill(90, 140, 180, 30, "store as little as you can", P, LIME, LIME, 13)),
    g("fade", t_let, txt(180, 196, "Alice picks her alerts", 14, LW, weight=600)),
    g("up", t_early, rect(16, 208, 160, 60, P, 10, CORAL) + txt(96, 232, "early: fast", 15, LW, weight=600) + txt(96, 254, "can be wrong", 13, CORAL)),
    g("up", t_final, rect(184, 208, 160, 60, P, 10, LIME) + txt(264, 232, "final: safe", 15, LW, weight=600) + txt(264, 254, "comes late", 13, LIME)),
    cap(f"toy: {EARLY_GONE} early alerts were for vanished payments", t_final + 0.8, y=292, color=MUT, fs=13),
]
figs["Tradeoff"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
