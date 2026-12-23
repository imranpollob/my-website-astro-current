"""Generate the sd-rollup-sequencer short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-rollup-sequencer/figures.py src/components/shorts/figures/sd-rollup-sequencer
Numbers come from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-rollup-sequencer/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-rollup-sequencer"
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


EST, BATCH, LAT = read("estimates.out"), read("batching.out"), read("latency.out")
TPS = int(find(EST, r"transactions per second (\d+)")[0][0])
SMALL = int(find(EST, r"bytes compressed (\d+)")[0][0])
PER_SECOND = int(find(EST, r"bytes per second (\d+)")[0][0])
FILL = int(find(EST, r"seconds to fill one blob (\d+)")[0][0])
BLOB_KB = _facts.BLOB_BYTES // 1024
POST = {int(n): (float(b), int(f), int(w)) for n, b, f, w in
        find(BATCH, r"post every (\d+) s: blobs per minute ([\d.]+) fill (\d+) mean wait \d+ worst wait (\d+)")}
SOFT_WORST = int(find(LAT, r"soft ms worst (\d+)")[0][0])
FAST, SLOW = POST[_facts.SLOT_SECONDS], POST[60]
assert FAST[0] == 5 and SLOW[0] == 1 and SOFT_WORST < 333
SLOW_EVERY = next(n for n, v in POST.items() if v == SLOW)
ORDER = read("ordering.out")
TIP = {who: int(tip) for who, tip in find(ORDER, r"arrives (\w+) tip (\d+)")}
NONCE = int(find(read("failover.out"), r"alice nonce (\d+)")[0][0])
TERM = int(find(read("failover.out"), r"majority: .* new leader term (\d+)")[0][0])
SLOT = f"{_facts.SLOT_SECONDS} s"
LOW, HIGH = _facts.OP_FINAL_MINUTES
ARB_DAYS = _facts.ARB_MAX_HOURS // 24
assert ARB_DAYS == 1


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


def box(x, y, w, h, label, fill=P, stroke=MID, ink=LW, fs=13, sub=None, subink=MUT, dash=False):
    out = rect(x, y, w, h, fill, 9, stroke, 2, dash)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, label, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 14, sub, 12, subink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=280, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def badge(x, y, color=LIME):
    """A round tick badge."""
    return circle(x, y, 11, color) + line(f"M{x - 5:g} {y:g} L{x - 1:g} {y + 4:g} L{x + 6:g} {y - 4:g}", G, 3)


def dot(t, pts, color=LIME, r=6, leg=0.4, stay=False):
    """A message: a dot that travels along pts starting at t, then vanishes unless stay."""
    ex, ey = pts[-1]
    inner = circle(ex, ey, r, color)
    for i in range(len(pts) - 1, 0, -1):
        inner = move(t + leg * (i - 1), pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1], inner)
    inner = g("fade", max(0, t - 0.1), inner)
    return inner if stay else g("out", t + leg * (len(pts) - 1) + 0.15, inner)


def join(*parts):
    return "\n".join(parts)


# ---------- the shared picture: users, sequencer, batcher, Ethereum ----------
SX, SY, SW, SH = 92, 14, 142, 118          # the sequencer
BX, BY, BW, BH = 264, 50, 88, 46           # the batcher
EY, EH = 188, 60                           # the Ethereum strip
SLOT_X = [101, 144, 187]                   # places in the waiting line
LINE_Y = 40
RUN_Y = 92


def chip(y, name, stroke=MID):
    return box(8, y, 60, 36, name, P, stroke, LW, 13)


def seq_box(stroke=LW, label="sequencer", color=LW, parts=True):
    out = rect(SX, SY, SW, SH, P, 12, stroke, 2.5) + txt(SX + SW / 2, SY + 18, label, 14, color, weight=600)
    if parts:
        for x in SLOT_X:
            out += rect(x, LINE_Y, 38, 28, G, 6, MID, 1.5)
        out += txt(SX + SW / 2, LINE_Y + 43, "the line", 12, MUT)
        out += box(SX + 12, RUN_Y, SW - 24, 28, "run", G, MID, LW, 13)
    return out


def item(i, label, fill=LIME, ink=G):
    x = SLOT_X[i]
    return rect(x + 3, LINE_Y + 3, 32, 22, fill, 5) + txt(x + 19, LINE_Y + 18, label, 12, ink, weight=600)


def batcher_box(stroke=MID):
    return box(BX, BY, BW, BH, "batcher", P, stroke, LW, 14)


def eth(label="Ethereum"):
    return rect(8, EY, 344, EH, P, 10, MID, 2) + txt(18, EY + 17, label, 12, MUT, "start", weight=600)


def eblock(i, label="", fill=MID, ink=LW, stroke=None, y=EY + 24):
    x = 18 + 54 * i
    return rect(x, y, 46, 28, fill, 6, stroke, 2) + txt(x + 23, y + 19, label, 12, ink, weight=600)


def blob(x, y, w=40, h=22, label="blob", fill=LIME):
    return rect(x, y, w, h, fill, 11) + txt(x + w / 2, y + h / 2 + 4, label, 12, G, weight=600)


def arrow(x1, y1, x2, y2, color=MID, w=2, dash=False):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    head = "".join(f" M{x2:g} {y2:g} L{x2 - 7 * math.cos(a + s):.1f} {y2 - 7 * math.sin(a + s):.1f}" for s in (0.5, -0.5))
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash) + line(head.strip(), color, w)


def standby(x, label="standby", stroke=MID, ink=MUT, fill=P):
    return rect(x, 142, 70, 41, fill, 9, stroke, 2) + txt(x + 35, 157, label, 12, ink, weight=600)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.1, chip(40, "Alice") + chip(88, "Bob")),
    g("up", 0.25, seq_box() + item(0, "A") + item(1, "B", LW)),
    g("up", 0.4, batcher_box(LW)),
    g("up", 0.55, eth() + eblock(0) + eblock(1) + eblock(2) + eblock(3) + eblock(4, "blob", LIME, G)),
    g("fade", 0.8, arrow(68, 58, 90, 58) + arrow(68, 106, 90, 92) + arrow(234, 73, 262, 73) + arrow(308, 96, 275, EY + 22)),
    g("fade", 1.0, line(f"M38 126 V{EY - 2}", CORAL, 2.5, True) + txt(46, 162, "side door", 13, CORAL, "start", 600)
      + arrow(38, EY - 14, 38, EY - 2, CORAL, 2.5)),
    g("pop", 1.3, badge(70, 34)),
    cap("order fast, settle on Ethereum", 1.6, y=276),
)

# ---------- 2 the problem: a fast tick ----------
t_sw, t_eth, t_12, t_final, t_blink, t_who = (T(2, "swaps tokens", 0.8), T(2, "Ethereum makes", 3.2), T(2, "twelve seconds", 4.4),
                                              T(2, "takes minutes", 5.6), T(2, "Yet her wallet", 7.6), T(2, "Which service", 10.0))
parts = [
    g("up", 0.2, box(8, 34, 92, 66, "Alice", P, LW, LW, 15, sub="swap")),
    g("fade", t_sw, arrow(102, 56, 226, 56, MID, 2)),
    dot(t_sw + 0.1, [(108, 56), (222, 56)], LW, 6, 0.6),
    g("fade", t_sw + 0.6, box(230, 34, 122, 66, "?", P, MID, MUT, 30)),
    g("fade", t_eth, eth()),
]
for i in range(3):
    parts.append(g("pop", t_eth + 0.5 + 0.55 * i, eblock(i, SLOT)))
parts += [
    g("fade", t_12, txt(210, EY + 43, f"one every {SLOT}", 13, LW, "start", 600)),
    g("up", t_final, box(96, 252, 168, 30, "final: minutes", P, CORAL, CORAL, 14)),
    dot(t_blink, [(222, 82), (108, 82)], LIME, 6, 0.25),
    g("pop", t_blink + 0.3, badge(100, 34)),
    g("fade", t_who, rect(230, 34, 122, 66, "none", 9, LIME, 3.5)),
    g("fade", t_who, txt(291, 120, "who said yes?", 14, LIME, weight=600)),
]
figs["FastTick"] = join(*parts)

# ---------- 3 requirements ----------
t_des, t_sec, t_ord, t_lose, t_in, t_two = (T(3, "Now we design", 2.6), T(3, "under a second", 4.2), T(3, "strict order", 6.0),
                                           T(3, "not lose", 7.8), T(3, "must get in", 9.8), T(3, "last two", 12.6))


def need(y, n, s, sub):
    return (rect(8, y, 344, 44, P, 9, MID) + circle(32, y + 22, 12, MUT) + txt(32, y + 27, n, 13, G, weight=600)
            + txt(54, y + 27, s, 14, LW, "start", weight=600) + txt(340, y + 27, sub, 12, MUT, "end"))


figs["FourNeeds"] = join(
    g("fade", t_des, txt(180, 22, "our sequencer must", 13, MUT)),
    g("up", t_sec, need(34, 1, "answer fast", "under 1 s")),
    g("up", t_ord, need(86, 2, "keep one order", "no two lines")),
    g("up", t_lose, need(138, 3, "lose nothing ticked", "after the tick")),
    g("up", t_in, need(190, 4, "leave a way in", "if it says no")),
    g("fade", t_two, rect(8, 138, 344, 44, "none", 9, LIME, 3.5) + rect(8, 190, 344, 44, "none", 9, LIME, 3.5)),
    cap("the last two matter most", t_two, y=276),
)

# ---------- 4 estimates: a blob filling ----------
t_made, t_20, t_100, t_bps, t_blob, t_min = (T(4, "made up", 0.3), T(4, "Twenty transactions", 2.0), T(4, "a hundred bytes", 4.2),
                                            T(4, "two thousand", 6.2), T(4, "Rollup data", 8.2), T(4, "One blob takes", 11.6))
parts = [
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_20, box(8, 34, 104, 46, f"{TPS} tx", P, LW, LW, 16, sub="each second")),
    g("fade", t_100, txt(128, 62, "×", 18, MUT)),
    g("up", t_100, box(144, 34, 88, 46, f"{SMALL} B", P, LW, LW, 16, sub="each")),
    g("fade", t_bps, txt(248, 62, "=", 18, MUT)),
    g("up", t_bps, box(264, 34, 88, 46, f"{PER_SECOND:,} B", P, LIME, LIME, 15, sub="a second")),
    g("fade", t_blob, rect(20, 130, 320, 50, P, 25, LW) + txt(180, 120, f"one blob: {BLOB_KB} KiB", 14, LW, weight=600)),
]
# six steps of ten seconds each, ending at the checked fill time
step = 304 * 10 / FILL
for k in range(6):
    t = t_min + 0.35 * k
    parts.append(g("fade", t, rect(28 + step * k, 138, step - 2, 34, LIME, 4)))
    parts.append(during(t, t + 0.35, txt(180, 210, f"{10 * (k + 1)} s", 18, LW, weight=600)))
parts.append(g("fade", t_min + 2.1, rect(28 + step * 6, 138, 304 - step * 6, 34, LIME, 4)))
parts.append(g("fade", t_min + 2.1, txt(180, 210, f"{FILL} s", 18, LIME, weight=600)))
parts.append(cap("about one blob a minute", t_min + 2.3, y=258))
figs["BlobFilling"] = join(*parts)

# ---------- 5 first design ----------
t_user, t_line, t_run, t_tick, t_third, t_bat, t_post, t_all = (
    T(5, "Every user", 1.4), T(5, "lines up", 3.4), T(5, "runs it", 4.4), T(5, "with a tick", 5.4), T(5, "third of", 6.8),
    T(5, "batcher then", 8.2), T(5, "posts it", 9.8), T(5, "Optimism", 11.4))
parts = [
    g("up", 0.1, chip(40, "Alice")), g("up", 0.2, chip(88, "Bob")),
    g("up", 0.4, seq_box()),
    g("fade", t_user, arrow(68, 54, 90, 54) + arrow(68, 106, 90, 80)),
    dot(t_user, [(68, 54), (120, 54)], LIME, 6, 0.5),
    dot(t_user + 0.3, [(68, 106), (163, 54)], LW, 6, 0.5),
    g("fade", t_line, item(0, "A")), g("fade", t_line + 0.3, item(1, "B", LW)),
    dot(t_run, [(120, 66), (163, 100)], LIME, 7, 0.45),
    g("fade", t_run + 0.45, rect(SX + 12, RUN_Y, SW - 24, 28, "none", 9, LIME, 3)),
    dot(t_tick, [(SX + 12, 106), (70, 44)], LIME, 6, 0.4),
    g("pop", t_tick + 0.4, badge(70, 34)),
    g("fade", t_third, txt(40, 140, "soft tick", 13, LIME, weight=600) + txt(40, 158, f"< {round(SOFT_WORST / 1000, 1):g} s", 13, LIME, weight=600)
      + txt(40, 174, "(toy)", 12, MUT)),
    g("up", t_bat, batcher_box(LW) + arrow(234, 73, 262, 73)),
    g("fade", t_post, eth()),
    g("fade", t_post, arrow(308, 98, 250, EY + 20)),
    dot(t_post + 0.1, [(308, 96), (249, EY + 36)], LIME, 8, 0.6),
]
for i in range(3):
    parts.append(g("fade", t_post, eblock(i)))
parts.append(g("pop", t_post + 0.8, eblock(4, "blob", LIME, G)))
parts.append(cap("two services, then Ethereum", t_all, y=278))
figs["FirstDesign"] = join(*parts)

# ---------- 6 the order rule ----------
t_mem, t_rule, t_fc, t_tip, t_bob, t_arb = (T(6, "own memory", 1.2), T(6, "A rule picks", 3.6), T(6, "First come", 5.2),
                                                  T(6, "highest tip", 7.4), T(6, "Bob tips", 9.8), T(6, "Arbitrum One", 11.6))


def who(x, y, name, tip, fill):
    return rect(x, y, 66, 44, fill, 8) + txt(x + 33, y + 19, name, 14, G, weight=600) + txt(x + 33, y + 36, f"tip {tip}", 12, G)


def lane(y, title):
    return (rect(8, y, 344, 76, P, 10, MID) + txt(18, y + 20, title, 13, LW, "start", weight=600)
            + arrow(322, y + 49, 344, y + 49, MUT, 2) + txt(250, y + 20, "goes first →", 12, MUT))


# Alice arrives first in both lanes, then Bob; in the tip lane he then moves ahead of her
figs["LineRule"] = join(
    g("fade", t_mem, txt(180, 20, "a private line in the sequencer", 13, MUT)),
    g("up", t_mem + 0.6, lane(32, "first come")),
    g("up", t_mem + 0.9, lane(122, "highest tip")),
    g("pop", t_rule, who(246, 56, "Alice", TIP["Alice"], LIME)),
    g("pop", t_rule + 0.7, who(166, 56, "Bob", TIP["Bob"], LW)),
    g("fade", t_fc + 0.4, rect(246, 56, 66, 44, "none", 8, LIME, 3)),
    g("fade", t_rule, move(t_tip + 0.4, 80, 0, who(166, 146, "Alice", TIP["Alice"], LIME))),
    g("fade", t_rule + 0.7, move(t_tip + 0.4, -80, 0, who(246, 146, "Bob", TIP["Bob"], LW))),
    g("fade", t_bob, rect(246, 146, 66, 44, "none", 8, LIME, 3)),
    g("up", t_arb, rect(8, 214, 344, 40, P, 9, LIME) + txt(180, 239, "Arbitrum One: highest tip, in rounds", 13, LIME, weight=600)),
    cap("the rule is part of the design", t_arb + 0.8, y=282),
)

# ---------- 7 one box ----------
t_crash, t_dead, t_blocks, t_still, t_sb, t_ping, t_take = (
    T(7, "sequencer crashes", 0.8), T(7, "dead box", 2.6), T(7, "keeps making", 4.2), T(7, "stands still", 5.8),
    T(7, "obvious fix", 7.2), T(7, "It pings", 8.6), T(7, "takes over", 9.8))
parts = [
    g("fade", 0.1, chip(40, "Alice") + chip(88, "Bob") + batcher_box() + eth() + eblock(0) + eblock(1)),
    g("out", t_crash, seq_box()),
    g("fade", t_crash, seq_box(CORAL, "crashed", CORAL) + cross(SX + SW / 2, 74, 24, CORAL, 6)),
    dot(t_dead, [(68, 58), (90, 58), (74, 58)], CORAL, 7, 0.4),
    dot(t_dead + 0.4, [(68, 100), (90, 88), (74, 96)], CORAL, 7, 0.4),
]
for i in range(2, 6):
    parts.append(g("pop", t_blocks + 0.35 * (i - 2), eblock(i)))
parts += [
    g("pop", t_still, rect(246, 108, 106, 46, P, 9, CORAL) + txt(299, 127, "rollup stuck", 13, CORAL, weight=600)
      + txt(299, 145, "no new ticks", 12, CORAL)),
    g("up", t_sb, standby(128, "standby", LW, LW)),
    g("fade", t_ping, line("M163 132 V142", LIME, 3, True) + txt(174, 140, "ping?", 12, LIME, "start", 600)),
    g("fade", t_take, rect(128, 142, 70, 41, "none", 9, LIME, 3.5)),
    cap("a standby steps in", t_take, y=278),
]
figs["DeadBox"] = join(*parts)

# ---------- 9 split brain ----------
t_link, t_alive, t_hear, t_start, t_two, t_al, t_bob, t_one = (
    T(9, "link between", 0.8), T(9, "still serving", 3.2), T(9, "hears nothing", 5.0),
    T(9, "starts too", 6.2), T(9, "two chains", 7.6), T(9, "Alice is told", 8.8), T(9, "Bob another", 10.0), T(9, "Only one", 11.4))


def chain_block(x, y, label, fill, ink=G):
    return rect(x, y, 66, 30, fill, 7) + txt(x + 33, y + 20, label, 12, ink, weight=600)


figs["SplitBrain"] = join(
    g("up", 0.2, box(8, 40, 130, 48, "sequencer", P, LW, LW, 14, sub="active")),
    g("out", t_start, box(222, 40, 130, 48, "standby", P, MID, MUT, 14, sub="waiting")),
    g("fade", t_start, box(222, 40, 130, 48, "also active", P, CORAL, CORAL, 14, sub="it took over")),
    g("out", t_link, line("M140 64 H220", LIME, 3, True)),
    g("fade", t_link, line("M140 64 H166 M194 64 H220", CORAL, 3, True) + cross(180, 64, 9, CORAL, 4)),
    g("pop", t_alive, badge(138, 40)),
    g("fade", t_hear, txt(287, 108, "no pings heard", 12, CORAL, weight=600)),
    g("fade", t_two, line("M73 90 V128 M287 114 V128", MID, 2)),
    g("pop", t_two, chain_block(8, 130, "block 1", MID, LW) + chain_block(220, 130, "block 1", MID, LW)),
    g("pop", t_two + 0.5, chain_block(8, 164, "2: Alice", LIME) + line("M41 160 V164", MUT, 2)),
    g("pop", t_two + 0.8, chain_block(220, 164, "2: Bob", CORAL, INK) + line("M253 160 V164", MUT, 2)),
    g("up", t_al, box(80, 204, 86, 34, "Alice", P, LIME, LW) + arrow(100, 204, 66, 196, LIME, 2)),
    g("up", t_bob, box(194, 204, 86, 34, "Bob", P, CORAL, LW) + arrow(260, 204, 262, 196, CORAL, 2)),
    g("fade", t_one, txt(180, 158, "≠", 34, CORAL, weight=600)),
    cap("two histories at one height", t_one, y=276, color=CORAL),
)

# ---------- 10 three with a majority ----------
t_run3, t_lead, t_votes, t_term, t_rec, t_cut, t_never, t_cond, t_lock = (
    T(10, "Run three", 0.6), T(10, "one leader", 1.8), T(10, "two votes", 3.8), T(10, "called a term", 5.8), T(10, "Before a block", 7.2),
    T(10, "cut off", 9.8), T(10, "never leave", 11.8), T(10, "conductor", 13.6), T(10, "shared lock", 15.8))
AX, AY = 16, 30
BX3, BY3 = 228, 30
CX3, CY3 = 122, 170


def node(x, y, name, stroke=MID, ink=LW, sub=None):
    return box(x, y, 116, 48, name, P, stroke, ink, 14, sub=sub)


parts = [
    g("up", t_run3, node(AX, AY, "A", sub="sequencer")), g("up", t_run3 + 0.2, node(BX3, BY3, "B", sub="sequencer")),
    g("up", t_run3 + 0.4, node(CX3, CY3, "C", sub="sequencer")),
    g("out", t_cut, line("M134 54 H226 M76 80 L138 168", MID, 2)),
    g("fade", t_run3, line("M284 80 L222 168", MID, 2)),
    during(t_lead, t_cut, node(AX, AY, "A: leader", LIME, LIME, "term 1")),
    dot(t_votes, [(230, 46), (140, 46)], LIME, 6, 0.4),
    during(t_votes, t_rec, txt(180, 124, "2 votes of 3 win", 14, LIME, weight=600)),
    during(t_term, t_rec, txt(180, 144, "each new leader: next term", 12, MUT)),
    dot(t_rec, [(136, 62), (226, 62)], LW, 6, 0.5),
    during(t_rec, t_cut, txt(180, 124, "stored on 2, then sent", 14, LW, weight=600)),
    # the link from A breaks; B and C elect B
    g("fade", t_cut, node(AX, AY, "A", CORAL, CORAL, "cut off, term 1") + line("M134 54 H226 M76 80 L138 168", CORAL, 2, True)
      + cross(180, 54, 8) + cross(107, 124, 8)),
    g("fade", t_cut + 0.7, node(BX3, BY3, "B: leader", LIME, LIME, "term 2") + line("M284 80 L222 168", LIME, 3)),
    during(t_never - 0.6, t_cond, txt(180, 24, "1 vote of 3", 13, CORAL, weight=600)),
    g("pop", t_never, rect(8, 138, 92, 30, P, 8, CORAL) + txt(54, 158, "not sent", 13, CORAL, weight=600)),
    g("up", t_cond, rect(8, 232, 168, 30, P, 8, LIME) + txt(92, 252, "Optimism: Raft vote", 13, LIME, weight=600)),
    g("up", t_lock, rect(184, 232, 168, 30, P, 8, LW) + txt(268, 252, "Arbitrum: a lock", 13, LW, weight=600)),
    cap("no majority, no block", t_never + 0.3, y=284),
]
figs["ThreeVote"] = join(*parts)

# ---------- 11 fill the blob ----------
t_pay, t_12, t_five, t_wait, t_nine, t_fewer, t_later = (
    T(11, "whole blob", 0.6), T(11, "every twelve", 3.0), T(11, "five blobs", 6.0), T(11, "Wait a minute", 7.8),
    T(11, "nine tenths", 10.0), T(11, "Five times", 11.6), T(11, "later", 13.6))


def tank(x, y, w, h, pct):
    fh = h * pct / 100
    return rect(x, y, w, h, G, 6, LW, 1.5) + rect(x + 3, y + h - fh - 1, w - 6, fh, LIME, 2)


parts = [g("fade", t_pay, txt(180, 20, "one minute of our toy traffic", 13, MUT)),
         g("fade", t_12, txt(8, 46, f"post every {_facts.SLOT_SECONDS} s", 13, LW, "start", 600))]
for k in range(5):
    parts.append(g("pop", t_12 + 0.35 * k, tank(8 + 46 * k, 56, 38, 62, FAST[1])))
parts += [
    g("fade", t_five, txt(248, 82, f"{FAST[0]:g} blobs", 14, CORAL, "start", 600) + txt(248, 102, f"{FAST[1]}% full", 13, CORAL, "start")),
    g("fade", t_wait, txt(8, 148, f"post every {SLOW_EVERY} s", 13, LW, "start", 600)),
    g("pop", t_wait + 0.4, tank(100, 158, 38, 62, SLOW[1])),
    g("fade", t_nine, txt(248, 184, f"{SLOW[0]:g} blob", 14, LIME, "start", 600) + txt(248, 204, f"{SLOW[1]}% full", 13, LIME, "start")),
    g("up", t_fewer, rect(8, 232, 168, 30, P, 8, LIME) + txt(92, 252, f"{FAST[0] / SLOW[0]:g} times fewer blobs", 13, LIME, weight=600)),
    g("up", t_later, rect(184, 232, 168, 30, P, 8, CORAL) + txt(268, 252, f"waits up to {SLOW[2]} s", 13, CORAL, weight=600)),
    cap("cheaper, but later", t_later + 0.4, y=286),
]
figs["FillBlob"] = join(*parts)

# ---------- 12 soft, posted, final ----------
t_soft, t_post, t_final, t_two, t_few, t_long, t_ex = (
    T(12, "Soft when", 1.4), T(12, "Posted once", 3.2), T(12, "Final once", 5.4), T(12, "two seconds", 8.0), T(12, "few minutes", 9.2),
    T(12, "fifteen to", 10.4), T(12, "An exchange", 12.6))


def stair(x, top, label, sub, fill=P, stroke=MID, ink=LW):
    return rect(x, top, 108, 224 - top, fill, 8, stroke, 2) + txt(x + 54, top + 24, label, 15, ink, weight=600) + txt(x + 54, top + 44, sub, 12, MUT)


parts = [
    g("up", t_soft, stair(8, 150, "soft", "it ran")),
    g("up", t_post, stair(126, 112, "posted", "in a block")),
    g("up", t_final, stair(244, 74, "final", "block is final")),
    g("fade", t_soft + 0.2, move(t_post + 0.2, -118, 38, move(t_final + 0.2, -118, 38, circle(298, 58, 11, LIME) + txt(298, 62, "tx", 12, G, weight=600)))),
    g("fade", t_two, txt(62, 214, f"about {_facts.OP_SOFT_SECONDS} s", 13, LIME, weight=600)),
    g("fade", t_few, txt(180, 214, "a few min", 13, LIME, weight=600)),
    g("fade", t_long, txt(298, 214, f"{LOW} to {HIGH} min", 13, LIME, weight=600)),
    g("fade", t_two, txt(180, 24, "OP Mainnet, time from sending", 13, MUT)),
    g("up", t_ex, rect(72, 236, 216, 30, P, 8, LIME) + txt(180, 256, "exchange: wait for posted", 13, LIME, weight=600)),
    g("pop", t_ex + 0.3, arrow(180, 236, 180, 226, LIME, 3)),
]
figs["ThreeSteps"] = join(*parts)

# ---------- 13 the side door ----------
t_mal, t_ign, t_inbox, t_send, t_take, t_day, t_12h, t_pause = (
    T(13, "Mallory runs", 0.6), T(13, "ignores Alice", 1.8), T(13, "adds an inbox", 3.6), T(13, "Alice sends", 6.0), T(13, "must take", 7.8),
    T(13, "at most a day", 10.0), T(13, "within twelve", 13.0), T(13, "can still pause", 15.4))
parts = [
    g("fade", 0.1, chip(58, "Alice") + batcher_box() + eth("") + txt(130, EY + 50, "Ethereum", 12, MUT, "start", 600)),
    g("fade", 0.1, rect(246, 138, 106, 42, P, 9, MID) + txt(299, 154, "rollup chain", 12, MUT, weight=600)),
    g("out", t_mal, seq_box()),
    g("fade", t_mal, seq_box(CORAL, "Mallory's", CORAL)),
    dot(t_ign, [(68, 70), (104, 62), (60, 108)], CORAL, 7, 0.45),
    g("pop", t_ign + 0.6, cross(80, 76, 9)),
    g("up", t_inbox, box(14, EY + 22, 70, 32, "inbox", G, LIME, LIME, 13)),
    g("fade", t_send, arrow(38, 96, 38, EY + 20, LIME, 2.5)),
    dot(t_send + 0.1, [(38, 96), (38, EY + 20)], LIME, 7, 0.8),
    g("pop", t_send + 1.0, circle(98, EY + 38, 8, LIME) + txt(98, EY + 42, "A", 12, G, weight=600)),
    g("fade", t_take, arrow(86, EY + 24, 244, 162, LIME, 2.5)),
    dot(t_take + 0.2, [(88, EY + 22), (299, 170)], LIME, 7, 0.8),
    g("pop", t_take + 1.0, rect(276, 159, 46, 18, LIME, 5) + txt(299, 172, "Alice", 12, G, weight=600)),
    g("up", t_day, rect(186, EY + 6, 160, 22, G, 6) + txt(266, EY + 22, f"Arbitrum One: ≤ {ARB_DAYS} day", 12, LW, weight=600)),
    g("up", t_12h, rect(186, EY + 32, 160, 22, G, 6) + txt(266, EY + 48, f"OP default: ≤ {_facts.OP_WINDOW_HOURS} h", 12, LW, weight=600)),
    g("fade", t_pause, txt(180, 266, "on Arbitrum, the owner can pause it", 13, CORAL, weight=600)),
    cap("another way in", t_take + 1.0, y=288),
]
figs["SideDoor"] = join(*parts)

# ---------- 14 one payment ----------
t_al, t_lead, t_rec, t_two, t_tick, t_gos, t_bat, t_eth, t_fin = (
    T(14, "Alice pays", 0.4), T(14, "leader lines", 1.6), T(14, "records the", 3.4), T(14, "two of", 5.0), T(14, "Alice gets", 6.6),
    T(14, "Other nodes", 8.0), T(14, "batcher adds", 10.0), T(14, "Ethereum includes", 10.0), T(14, "later finalizes", 11.6))


def mini(x, t, label="7"):
    """The stored block, shown on a standby."""
    return g("pop", t, rect(x + 23, 163, 24, 16, LIME, 4) + txt(x + 35, 175, label, 12, G, weight=600))


parts = [
    g("fade", 0.1, chip(58, "Alice") + seq_box(LW, "leader") + batcher_box() + eth() + eblock(0) + eblock(1) + eblock(2)),
    g("fade", 0.1, standby(92) + standby(164)),
    dot(t_al, [(68, 70), (120, 54)], LIME, 7, 0.6),
    g("out", t_lead + 1.0, g("fade", t_al + 0.6, item(0, "A"))),
    dot(t_lead + 0.6, [(120, 66), (163, 106)], LIME, 7, 0.45),
    g("pop", t_lead + 1.1, rect(SX + 12, RUN_Y, SW - 24, 28, LIME, 9) + txt(SX + SW / 2, RUN_Y + 19, "block 7", 13, G, weight=600)),
    dot(t_rec, [(140, 120), (127, 162)], LIME, 6, 0.5),
    mini(92, t_rec + 0.6),
    g("pop", t_two, badge(234, 120) + txt(46, 158, "2 of 3", 13, LIME, weight=600) + txt(46, 174, "hold it", 13, LIME, weight=600)),
    g("fade", t_gos, txt(300, 180, "other nodes", 12, MUT)),
    "".join(g("fade", t_gos, circle(x, y, 9, P, MID)) + dot(t_gos + 0.2 + 0.2 * k, [(236, 106), (x, y)], LIME, 5, 0.6)
            + g("pop", t_gos + 0.8 + 0.2 * k, circle(x, y, 9, LIME)) for k, (x, y) in enumerate([(268, 122), (300, 152), (334, 122)])),
    dot(t_tick, [(SX + 12, 106), (60, 62)], LIME, 7, 0.5),
    g("pop", t_tick + 0.5, badge(68, 56)),
    g("fade", t_tick + 0.5, txt(38, 112, "soft", 13, LIME, weight=600)),
    dot(t_bat, [(234, 73), (290, 73)], LIME, 8, 0.6),
    g("fade", t_bat + 0.6, rect(BX, BY, BW, BH, "none", 9, LIME, 3)),
    dot(t_eth - 0.4, [(308, 96), (203, EY + 36)], LIME, 8, 0.6),
    g("pop", t_eth + 0.3, eblock(3, "blob", LIME, G)),
    g("fade", t_eth + 0.3, txt(264, EY + 43, "posted", 13, LW, "start", 600)),
    g("pop", t_fin, rect(18 + 54 * 3 - 3, EY + 21, 52, 34, "none", 8, LW, 3)),
    g("fade", t_fin, txt(314, EY + 43, "→ final", 13, LIME, "start", 600)),
    cap("each step makes the promise firmer", t_fin + 0.3, y=276, fs=14),
]
figs["OnePayment"] = join(*parts)

# ---------- 15 the leader dies ----------
t_crash, t_live, t_win, t_mem, t_gone, t_send, t_nonce, t_twice = (
    T(15, "leader crashes", 0.6), T(15, "live on", 2.6), T(15, "wins term", 5.0), T(15, "waiting line", 6.8), T(15, "is gone", 8.0),
    T(15, "sends the same", 9.6), T(15, "Its nonce", 11.6), T(15, "running twice", 12.6))
parts = [
    g("fade", 0.1, chip(40, "Alice") + batcher_box() + eth() + eblock(0) + eblock(1) + eblock(2) + eblock(3, "blob", MID)),
    g("out", t_crash, seq_box(LW, "leader") + item(0, "A")),
    # the dead leader keeps its frame; its line is drawn separately so it can vanish later
    g("fade", t_crash, seq_box(CORAL, "crashed", CORAL)),
    during(t_crash, t_gone, item(0, "A", CORAL, INK)),
    g("fade", 0.1, standby(92) + standby(164)),
    mini(92, 0.3), mini(164, 0.5),
    g("fade", t_live, rect(113, 161, 28, 20, "none", 5, LW, 2) + rect(185, 161, 28, 20, "none", 5, LW, 2)),
    g("fade", t_win, standby(92, "leader", LIME, LIME) + rect(115, 163, 24, 16, LIME, 4) + txt(127, 175, "7", 12, G, weight=600)),
    g("pop", t_win + 0.3, rect(246, 144, 70, 28, P, 8, LIME) + txt(281, 163, f"term {TERM}", 13, LIME, weight=600)),
    g("fade", t_mem, rect(SLOT_X[0] - 3, LINE_Y - 3, 130, 34, "none", 6, CORAL, 2, True)),
    g("fade", t_gone, txt(SX + SW / 2, LINE_Y + 19, "line lost", 13, CORAL, weight=600)),
    g("fade", t_send, arrow(44, 78, 92, 150, LIME, 2.5)),
    dot(t_send + 0.1, [(44, 78), (98, 158)], LIME, 7, 0.9),
    g("up", t_nonce, rect(246, 108, 106, 30, P, 8, LW) + txt(299, 128, f"nonce {NONCE}", 13, LW, weight=600)),
    g("pop", t_twice, badge(246, 108)),
    cap("resent, and it runs once", t_twice, y=276),
]
figs["LeaderDies"] = join(*parts)

# ---------- 16 a tick can vanish ----------
t_word, t_miss, t_without, t_force, t_redo, t_lost = (
    T(16, "operator's word", 2.0), T(16, "misses its", 4.4), T(16, "without it", 6.6), T(16, "forced message", 8.6),
    T(16, "are redone", 11.4), T(16, "can be lost", 12.8))


def blk(x, y, label, fill, ink=G):
    return rect(x, y, 70, 32, fill, 7) + txt(x + 35, y + 21, label, 13, ink, weight=600)


parts = [
    g("fade", 0.1, txt(8, 24, "ticked by the sequencer", 13, MUT, "start")),
    g("up", 0.2, blk(8, 34, "block 1", LW) + blk(84, 34, "Alice's", LIME) + blk(160, 34, "block 3", LIME)),
    g("pop", t_word, badge(148, 34) + badge(224, 34)),
    g("fade", 0.4, txt(8, 96, "Optimism: batch too late", 13, LW, "start", 600)),
    g("fade", t_miss, blk(8, 106, "block 1", LW) + rect(84, 106, 70, 32, "none", 7, CORAL, 2, True) + rect(160, 106, 70, 32, "none", 7, CORAL, 2, True)),
    g("fade", t_miss, txt(296, 120, f"{_facts.OP_WINDOW_HOURS} h window", 12, CORAL, weight=600) + txt(296, 137, "missed", 12, CORAL, weight=600)),
    g("pop", t_without, cross(119, 122, 9) + cross(195, 122, 9)),
    g("fade", 0.6, txt(8, 168, "Arbitrum: a forced message", 13, LW, "start", 600)),
    g("fade", t_force - 0.6, blk(8, 178, "block 1", LW)),
    g("fade", t_force - 0.6, move(t_force, -76, 0, blk(160, 178, "Alice's", LIME))),
    g("fade", t_force - 0.6, move(t_force, -76, 0, blk(236, 178, "block 3", LIME))),
    g("drop", t_force + 0.5, g("fade", t_force + 0.5, blk(84, 178, "forced", MID, LW))),
    g("fade", t_redo, rect(158, 176, 74, 36, "none", 8, CORAL, 3) + rect(234, 176, 74, 36, "none", 8, CORAL, 3)
      + txt(233, 230, "run again, may fail", 13, CORAL, weight=600)),
    cap("a tick is not on Ethereum yet", t_lost, y=274, color=CORAL),
]
figs["TickGone"] = join(*parts)

# ---------- 17 the trade-off ----------
t_one, t_maj, t_down, t_big, t_door = (T(17, "One leader", 0.4), T(17, "majority rule", 3.0), T(17, "two of three down", 6.4),
                                       T(17, "Bigger batches", 9.4), T(17, "side door", 11.6))


def pair(y, gain, price, t_g, t_p):
    return (g("up", t_g, rect(8, y, 162, 44, P, 9, LIME) + txt(89, y + 27, gain, 13, LIME, weight=600))
            + g("up", t_p, rect(190, y, 162, 44, P, 9, CORAL) + txt(271, y + 27, price, 13, CORAL, weight=600)))


figs["WhatCosts"] = join(
    g("fade", 0.1, txt(89, 20, "you get", 13, MUT) + txt(271, 20, "you pay", 13, MUT)),
    pair(30, "one fast leader", "it decides who waits", t_one, t_one + 1.2),
    pair(84, "safe from crashes", "not from a liar", t_maj, t_maj + 1.6),
    pair(138, "one history", "2 down: it stops", t_down + 1.0, t_down),
    pair(192, "cheaper batches", "posted later", t_big, t_big + 1.2),
    pair(246, "a side door", "it is slow", t_door, t_door + 1.0),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
