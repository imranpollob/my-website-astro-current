"""Generate the bc-data-availability short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-data-availability/figures.py src/components/shorts/figures/bc-data-availability
Every balance, hash, piece and chance comes from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-data-availability/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-data-availability"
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


RT, ER, SA, BL = read("root.out"), read("erasure.out"), read("sampling.out"), read("blobs.out")
w = find(RT, r"state (.+)")[0][0].split()
STATE = {w[i]: int(w[i + 1]) for i in range(0, len(w), 2)}
ROOT_HEX = find(RT, r"root (\w+)")[0][0]
NEW_CAROL, ROOT2 = find(RT, r"changed Carol (\d+) root (\w+)")[0]
LINE = [int(x) for x in find(ER, r"line data 3 5 extended (.+?) pairs_that_rebuild .+")[0][0].split()]
PLAIN_HOLE = int(find(SA, r"plain hole (\d+) looks .+")[0][0])
PLAIN_LOOKS = [int(x) for x in find(SA, r"plain hole \d+ looks (.+)")[0][0].split()]
HOLES = [int(x) for x in find(SA, r"walk holes (.+)")[0][0].split()]
LOOKS = [int(x) for x in find(SA, r"walk looks (.+)")[0][0].split()]
assert len(HOLES) == 33 and len(LOOKS) == 3 and LOOKS[2] in HOLES and not set(LOOKS[:2]) & set(HOLES)
assert PLAIN_HOLE not in PLAIN_LOOKS and len(PLAIN_LOOKS) == 8
COLS, NEED, SAMPLES = [int(x) for x in find(SA, r"peerdas columns (\d+) rebuild_from (\d+) samples (\d+) .+")[0]]
NODES, FOOLED = [int(x) for x in find(SA, r"crowd nodes (\d+) fooled (\d+) .+")[0]]
assert (COLS, NEED, SAMPLES) == (128, 64, 8) and (NODES, FOOLED) == (10000, 200)
PIECES, HIDDEN_ONE, PLAIN_N, MISS_N, MISS_D = [int(x) for x in find(SA, r"plain pieces (\d+) hidden (\d+) samples (\d+) miss (\d+)/(\d+)")[0]]
CODED, CODED_NEED, CODED_HIDDEN = [int(x) for x in find(SA, r"coded pieces (\d+) need (\d+) hidden (\d+) .+")[0]]
find(SA, r"coded ten_samples all_found [\d.]+ below_one_in_thousand yes")
VALUES, EXTENDED = [int(x) for x in find(SA, r"blob values (\d+) extended (\d+)")[0]]
# the exponent EIP-7594 states for this case, rounded toward zero so the card's "below" still holds
ODDS_EXP = int(-float(find(SA, rf"eip7594 nodes {NODES} fooled {FOOLED} log10_bound (-[\d.]+)")[0][0]))
assert (PIECES, HIDDEN_ONE, CODED) == (64, 1, 64) and len(PLAIN_LOOKS) == PLAIN_N and len(HOLES) == CODED_HIDDEN
KIB = int(find(BL, r"blob bytes \d+ kib (\d+)")[0][0])
EPOCHS, DAYS, WINDOW, SPARE = find(BL, r"kept epochs (\d+) days ([\d.]+) window_days (\d+) spare_days ([\d.]+)")[0]
DAYS, WINDOW = float(DAYS), int(WINDOW)
LIVE_YEAR = find(BL, r"peerdas live December (\d+)")[0][0]
TARGET = int(find(BL, r"toy target (\d+) used .+")[0][0])
USED = [int(x) for x in find(BL, r"toy target \d+ used (.+)")[0][0].split()]
PRICE = [float(x) for x in find(BL, r"toy price (.+)")[0][0].split()]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    wt = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{wt} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def mono(x, y, s, fill=LW, fs=16, anchor="middle"):
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" class="code" fill="{fill}">{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, t, color=LW, w=2.5):
    """A line that draws itself, then gets its head."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    head = f"M{x2 - 9 * ux - 6 * uy:.1f} {y2 - 9 * uy + 6 * ux:.1f} L{x2:g} {y2:g} L{x2 - 9 * ux + 6 * uy:.1f} {y2 - 9 * uy - 6 * ux:.1f}"
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", t, color, w) + g("fade", t + 0.55, line(head, color, w))


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def chip(cx, y, s, color=LIME, fs=13, w=None, fill=P, ink=None):
    w = w or len(s) * fs * 0.6 + 18
    return rect(cx - w / 2, y, w, 26, fill, 8, color, 2) + bold(cx, y + 17.5, s, fs, ink or color)


def pc(x, y, w, color, fill=P):
    """A little computer: a screen on a stand. (x, y) is its top left."""
    h = w * 0.66
    return (rect(x, y, w, h, fill, 3, color, 2)
            + line(f"M{x + w / 2:g} {y + h:g} v{w * 0.14:g} M{x + w * 0.3:g} {y + h + w * 0.14:g} h{w * 0.4:g}", color, 2))


def person(cx, y, name, color=LW):
    """A head and shoulders with a name under it. (cx, y) is the top of the head."""
    return (circle(cx, y + 11, 11, color) + line(f"M{cx - 19:g} {y + 44:g} C {cx - 18:g} {y + 22:g} {cx + 18:g} {y + 22:g} {cx + 19:g} {y + 44:g}", color, 4)
            + bold(cx, y + 62, name, 13, color))


def sheet(x, y, w=40, h=48, fill=LW, ink=G):
    """A page of data: a paper with a few lines."""
    out = rect(x, y, w, h, fill, 4)
    for i in range(4):
        out += line(f"M{x + 6:g} {y + 10 + i * (h - 16) / 4:g} h{w - 12 - (8 if i == 3 else 0):g}", ink, 2.5)
    return out


def lock(cx, y, color=LIME):
    """A padlock, top of the shackle at y."""
    return (line(f"M{cx - 11:g} {y + 20:g} v-7 c0 -16 22 -16 22 0 v7", color, 4)
            + rect(cx - 17, y + 18, 34, 27, color, 5) + circle(cx, y + 29, 4, G) + line(f"M{cx:g} {y + 31:g} v7", G, 3))


def both(*parts):
    return "\n".join(parts)


figs = {}


# ---------- 1 cover ----------
def cover():
    parts = []
    parts.append(g("fade", 0.1, rect(82, 62, 196, 138, P, 14, LW, 3) + line("M82 96 H278", MID, 3)))
    parts.append(g("fade", 0.3, bold(180, 85, "the data", 16, LW)))
    for i in range(3):
        parts.append(move(0.3 + 0.2 * i, 0.5 + 0.2 * i, 0, -60, sheet(112 + 48 * i, 112, 40, 52, MID, MUT)))
    parts.append(g("drop", 1.3, lock(180, 118, LIME)))
    parts.append(g("pop", 2.0, circle(292, 62, 24, CORAL) + bold(292, 72, "?", 28, INK)))
    parts.append(g("fade", 1.8, line("M180 200 V222", LW, 3, True)))
    parts.append(g("up", 1.9, rect(96, 222, 168, 40, LW, 10) + bold(132, 247, "root", 14, G) + mono(206, 248, ROOT_HEX + "…", G, 18)))
    parts.append(cap("a root shown, data unseen", 2.6, y=290, fs=15))
    return both(*parts)


figs["Cover"] = cover()


# ---------- 2 a root with nothing behind it ----------
def root_alone():
    t_post, t_mal, t_only, t_carol, t_hide, t_can = (T(2, "posting its data", 1.2), T(2, "Now Mallory", 3.6), T(2, "posts only", 5.0),
                                                    T(2, "Carol wants", 6.8), T(2, "hides behind", 9.0), T(2, "Can Carol", 10.8))
    parts = [g("fade", 0.1, rect(8, 206, 344, 84, P, 12, LW, 2) + bold(20, 228, "layer one", 14, LW, "start"))]
    parts.append(g("fade", 0.2, rect(122, 238, 116, 40, MID, 8, LIME, 2)))
    parts.append(g("fade", t_only + 0.7, mono(180, 264, "root " + ROOT_HEX + "…", LIME, 15)))
    # first the honest way: data and root both go down
    honest = sheet(44, 44, 40, 48) + chip(64, 98, "root", LIME, 13, 56)
    parts.append(during(t_post, t_mal - 0.2, move(t_post, t_post + 0.3, 0, -28, honest)))
    parts.append(during(t_post + 0.9, t_mal - 0.2, arrow(96, 110, 118, 236, t_post + 0.9, LIME, 3)))
    # Mallory's box keeps the data
    parts.append(g("up", t_mal, rect(14, 34, 122, 118, P, 12, CORAL, 2.5) + bold(75, 56, "Mallory", 14, CORAL)))
    parts.append(g("pop", t_mal + 0.5, sheet(34, 72, 40, 48, MID, MUT) + sheet(80, 72, 40, 48, MID, MUT)))
    parts.append(g("fade", t_only, g("drop", t_only, lock(75, 90, CORAL))))
    parts.append(arrow(122, 156, 158, 234, t_only, CORAL, 3))
    parts.append(g("up", t_carol, person(300, 40, "Carol")))
    parts.append(g("pop", t_carol + 0.6, chip(300, 110, f"{STATE['Carol']} ether out", LIME, 13, 100)))
    parts.append(g("fade", t_hide, line("M142 84 H236", MUT, 2.5, True) + cross(190, 84, 9)))
    parts.append(g("fade", t_hide + 0.3, txt(190, 66, "cannot see in", 13, CORAL)))
    parts.append(g("pop", t_can, circle(300, 170, 22, CORAL) + bold(300, 179, "?", 26, INK)))
    return both(*parts)


figs["RootAlone"] = root_alone()


# ---------- 4 a fingerprint, not a copy ----------
def fingerprint():
    t_runs, t_sq, t_change, t_root, t_unpack, t_many = (T(4, "runs one way", 1.2), T(4, "four balances", 2.8), T(4, "Change one balance", 5.4),
                                                       T(4, "root changes", 6.6), T(4, "cannot be unpacked", 8.4), T(4, "far too many", 10.8))
    names = list(STATE)
    parts = [g("fade", 0.1, bold(62, 22, "balances", 13, MUT) + bold(294, 22, "root", 13, MUT))]
    for i, n in enumerate(names):
        y = 34 + 36 * i
        parts.append(g("up", 0.2 + 0.1 * i, rect(8, y, 108, 30, P, 8, MID, 2) + txt(18, y + 20, n, 13, LW, "start")))
        if n == "Carol":
            parts.append(during(0.3, t_change, bold(108, y + 21, str(STATE[n]), 15, LW, "end")))
            parts.append(g("fade", t_change + 0.25, rect(8, y, 108, 30, "none", 8, CORAL, 2.5) + bold(108, y + 21, str(NEW_CAROL), 15, CORAL, "end")))
        else:
            parts.append(g("fade", 0.3 + 0.1 * i, bold(108, y + 21, str(STATE[n]), 15, LW, "end")))
    parts.append(g("pop", t_runs, rect(150, 68, 62, 62, LW, 12) + bold(181, 104, "hash", 14, G)))
    parts.append(arrow(120, 99, 146, 99, t_sq))
    parts.append(arrow(216, 99, 242, 99, t_sq + 0.5))
    parts.append(g("fade", t_sq + 0.9, rect(246, 80, 96, 38, P, 8, LIME, 2)))
    parts.append(during(t_sq + 1.0, t_root, mono(294, 105, ROOT_HEX + "…", LIME, 18)))
    parts.append(g("fade", t_root + 0.25, rect(246, 80, 96, 38, P, 8, CORAL, 2) + mono(294, 105, ROOT2 + "…", CORAL, 18)))
    # the way back does not exist
    parts.append(arrow(294, 122, 294, 204, t_unpack, CORAL, 3))
    parts.append(g("fade", t_unpack + 0.5, line("M294 204 H62 V180", CORAL, 3, True) + line("M54 189 L62 179 L70 189", CORAL, 3)))
    parts.append(g("pop", t_unpack + 0.9, circle(178, 204, 17, CORAL) + cross(178, 204, 8, INK)))
    parts.append(g("fade", t_unpack + 1.0, bold(178, 240, "no way back", 15, CORAL)))
    parts.append(cap("a fingerprint is not the data", t_many, y=282, fs=15))
    return both(*parts)


figs["Fingerprint"] = fingerprint()


# ---------- 5 no data, no way to check ----------
def no_check():
    t_pay, t_fraud, t_bal, t_merkle, t_false, t_stuck = (T(5, "Without the payments", 0.6), T(5, "no fraud proof", 3.0), T(5, "Without the balances", 4.8),
                                                        T(5, "Merkle proof", 6.6), T(5, "false root", 8.8), T(5, "money stuck", 11.0))
    parts = [g("fade", 0.1, line("M180 10 V280", MID, 2, True) + bold(90, 24, "catch a lie", 15, LW) + bold(270, 24, "get out", 15, LW))]
    # left: replay needs the payments
    for i in range(3):
        y = 40 + 38 * i
        parts.append(g("fade", 0.3 + 0.1 * i, rect(34, y, 112, 30, P, 8, MID, 2, True) + txt(90, y + 20, f"payment {i + 1}", 13, MUT)))
        parts.append(g("pop", t_pay + 0.3 * i, rect(34, y, 112, 30, P, 8, CORAL, 2, True) + bold(90, y + 21, "missing", 14, CORAL)))
    parts.append(arrow(90, 156, 90, 178, t_fraud - 0.4, MUT))
    parts.append(g("pop", t_fraud, chip(90, 184, "no fraud proof", CORAL, 13, 130)))
    # right: a Merkle path with the leaf and its sibling unknown
    nodes = [(270, 52), (230, 102), (310, 102), (205, 152), (255, 152)]
    parts.append(g("fade", t_bal, line("M270 52 L230 102 M270 52 L310 102 M230 102 L205 152 M230 102 L255 152", MID, 2.5)))
    parts.append(g("fade", t_bal, rect(240, 38, 60, 28, LIME, 6) + mono(270, 57, ROOT_HEX, G, 13)))
    for i, (x, y) in enumerate(nodes[1:]):
        parts.append(g("pop", t_bal + 0.2 * i, rect(x - 22, y - 14, 44, 28, P, 6, CORAL, 2, True) + bold(x, y + 6, "?", 17, CORAL)))
    parts.append(g("pop", t_merkle + 0.4, chip(270, 184, "no Merkle proof", CORAL, 13, 138)))
    parts.append(g("up", t_false, rect(14, 226, 152, 54, CORAL, 10) + bold(90, 249, "a false root", 14, INK) + bold(90, 268, "may slip through", 14, INK)))
    parts.append(g("up", t_stuck, rect(194, 226, 152, 54, CORAL, 10) + bold(270, 249, "money can sit", 14, INK) + bold(270, 268, "stuck", 14, INK)))
    return both(*parts)


figs["NoCheck"] = no_check()


# ---------- 6 available means published ----------
def published():
    t_pub, t_down, t_board, t_copy, t_keep = (T(6, "was published", 1.4), T(6, "could download", 3.0), T(6, "public board", 4.6),
                                             T(6, "Anyone may copy", 6.4), T(6, "nothing about keeping", 9.4))
    parts = [g("fade", 0.1, rect(96, 14, 168, 138, P, 10, LW, 3) + line("M128 152 V172 M232 152 V172", LW, 4))]
    parts.append(g("fade", t_board, bold(180, 38, "public board", 14, LW)))
    note = sheet(146, 52, 68, 86) + circle(180, 56, 5, CORAL)
    parts.append(g("out", t_keep, g("fade", t_pub, g("drop", t_pub, note))))
    parts.append(g("fade", t_keep + 0.5, rect(146, 52, 68, 86, "none", 4, MID, 2, True) + txt(180, 100, "gone", 14, MUT)))
    for i, x in enumerate((60, 180, 300)):
        parts.append(g("up", 0.3 + 0.15 * i, pc(x - 30, 204, 60, LW)))
        parts.append(g("fade", t_down + 0.2 * i, line(f"M180 160 L{x} 200", MID, 2, True)))
        t = t_copy + 0.45 * i
        parts.append(move(t, t, 180 - x, -148, sheet(x - 12, 208, 24, 30, LIME)))
    parts.append(cap("published is not stored forever", t_keep + 0.4, y=286, fs=15))
    return both(*parts)


figs["PublishedNotice"] = published()


# ---------- 7 blobs ride beside the block ----------
def blobs_beside():
    t_first, t_good, t_added, t_size, t_beside, t_read, t_commit = (
        T(7, "At first", 0.4), T(7, "stays in the chain", 3.0), T(7, "added blobs", 5.4), T(7, "one hundred and twenty", 7.0),
        T(7, "travels beside", 9.0), T(7, "cannot read", 10.6), T(7, "called a commitment", 13.0))
    parts = [g("fade", t_first, bold(14, 22, "before: inside the transactions", 14, MUT, "start"))]
    parts.append(g("up", t_first, rect(14, 34, 150, 74, P, 10, LW, 2) + bold(89, 54, "block", 13, LW)))
    for i in range(3):
        parts.append(g("pop", t_first + 0.6 + 0.25 * i, rect(26 + 45 * i, 64, 36, 34, LW, 5) + line(f"M{32 + 45 * i} 74 h24 M{32 + 45 * i} 82 h24 M{32 + 45 * i} 90 h14", G, 2.5)))
    parts.append(g("pop", t_good, chip(262, 58, "kept for good", CORAL, 13, 120)))
    parts.append(g("fade", t_added, bold(14, 142, "now: blobs", 14, LIME, "start")))
    parts.append(g("up", t_added, rect(14, 154, 150, 106, P, 10, LW, 2) + bold(89, 176, "block", 13, LW)))
    for i in range(3):
        y = 156 + 36 * i
        parts.append(g("fade", t_added + 0.3 * i, g("slide2", t_added + 0.3 * i, rect(196, y, 76, 30, LIME, 8) + bold(234, y + 20, "blob", 14, G))))
    parts.append(g("fade", t_size, bold(350, 196, f"~{KIB} KiB", 13, LW, "end") + bold(350, 214, "each", 13, MUT, "end")))
    parts.append(g("fade", t_beside, bold(234, 280, "beside the block", 13, LIME)))
    parts.append(g("pop", t_read, rect(26, 190, 126, 28, MID, 6) + txt(89, 209, "contract", 13, LW)))
    parts.append(g("pop", t_read + 0.5, cross(180, 207, 9)))
    parts.append(g("fade", t_commit, arrow(89, 232, 89, 221, t_commit, LIME, 2) + rect(26, 230, 126, 24, LIME, 6) + bold(89, 247, "commitment", 13, G)))
    return both(*parts)


figs["BlobsBeside"] = blobs_beside()


# ---------- 8 blobs have their own price ----------
def blob_price():
    t_own, t_target, t_above, t_below, t_floor, t_gas = (T(8, "market of their own", 1.0), T(8, "target number", 3.2), T(8, "Above the target", 5.0),
                                                        T(8, "Below it", 7.2), T(8, "a floor", 8.8), T(8, "Ordinary gas", 10.2))
    x0, step, base, unit = 26, 35, 242, 13

    def x(i):
        return x0 + step * i + 12

    parts = [g("fade", 0.1, line(f"M20 {base} H342", MID, 2) + txt(20, 278, "blocks, left to right (toy)", 12, MUT, "start"))]
    parts.append(g("fade", t_own, bold(20, 22, "blob market", 14, LIME, "start") + txt(20, 40, "bars: blobs per block", 12, MUT, "start")))
    ty = base - TARGET * unit
    parts.append(g("fade", t_target, line(f"M20 {ty} H342", LW, 2, True) + txt(342, ty - 6, "target", 12, LW, "end")))
    for i, u in enumerate(USED):
        # the first block sits exactly on the target, so it arrives with the target line
        t = t_target + 0.4 if i == 0 else (t_above + 0.2 * i) if i <= 4 else (t_below + 0.2 * (i - 5))
        h = max(u * unit, 2)
        col = CORAL if u > TARGET else (LIME if u < TARGET else MUT)
        parts.append(g("up", t, rect(x0 + step * i, base - h, 24, h, col, 3)))
        parts.append(g("fade", 0.2, txt(x(i), 260, str(u), 12, MUT)))
    top, low, hi = 62, 136, max(PRICE)

    def py(v):
        return low - (v - 1) / (hi - 1) * (low - top)

    up = "M" + " L".join(f"{x(i)} {py(PRICE[i]):.1f}" for i in range(0, 5))
    down = "M" + " L".join(f"{x(i)} {py(PRICE[i]):.1f}" for i in range(4, len(PRICE)))
    parts.append(drawn(up, t_above + 0.3, LIME, 3.5))
    parts.append(drawn(down, t_below + 0.2, LIME, 3.5))
    parts.append(g("fade", t_above + 0.9, bold(x(4), py(PRICE[4]) - 10, "blob price", 13, LIME)))
    parts.append(g("fade", t_floor, line(f"M20 {low + 7} H342", CORAL, 2, True) + txt(20, low + 21, "floor", 12, CORAL, "start")))
    parts.append(g("up", t_gas, rect(222, 8, 130, 40, P, 8, LW, 2) + txt(287, 25, "ordinary gas", 13, LW) + txt(287, 41, "its own price", 12, MUT)))
    return both(*parts)


figs["BlobPrice"] = blob_price()


# ---------- 9 then the data expires ----------
def expires():
    t_serve, t_days, t_delete, t_stay, t_show, t_fits = (T(9, "only have to serve", 0.8), T(9, "eighteen days", 4.6), T(9, "may delete", 6.4),
                                                        T(9, "commitment stays", 8.0), T(9, "challenge windows", 10.0), T(9, "room to spare", 12.4))
    x0, x1 = 20, 340
    k = (x1 - x0) / DAYS

    parts = [g("fade", 0.1, bold(20, 24, "a block's blob data", 14, LW, "start") + line(f"M{x0} 180 H{x1}", MUT, 2)
               + txt(x0, 198, "day 0", 12, MUT, "start"))]
    for i in range(3):
        blob = rect(42 + 100 * i, 40, 76, 36, LIME, 8) + bold(80 + 100 * i, 63, "blob", 14, G)
        parts.append(g("out", t_delete + 0.2 * i, g("fade", 0.2 + 0.15 * i, blob)))
        parts.append(g("fade", t_delete + 0.2 * i + 0.5, rect(42 + 100 * i, 40, 76, 36, "none", 8, CORAL, 2, True) + txt(80 + 100 * i, 63, "deleted", 13, CORAL)))
    parts.append(g("fade", t_serve, rect(x0, 156, x1 - x0, 22, MID, 6)))
    parts.append(g("grow", t_serve + 0.2, rect(x0, 156, x1 - x0, 22, LW, 6)))
    parts.append(g("fade", t_days, bold(x1, 198, f"day {round(DAYS)}", 13, LIME, "end") + bold(180, 172, f"must be served: ~{round(DAYS)} days", 13, G)))
    parts.append(g("fade", t_stay, rect(98, 90, 164, 30, P, 8, LIME, 2) + bold(180, 110, "commitment stays", 14, LIME)))
    parts.append(g("fade", t_show, rect(x0, 214, WINDOW * k, 26, "none", 6, MID, 2) + txt(x0, 260, "challenge window", 13, LIME, "start")))
    parts.append(g("grow", t_show + 0.3, rect(x0, 214, WINDOW * k, 26, LIME, 6)))
    parts.append(g("fade", t_show + 1.1, bold(x0 + WINDOW * k / 2, 232, f"~{WINDOW} days", 13, G)))
    parts.append(g("fade", t_fits, rect(x0 + WINDOW * k + 4, 214, x1 - x0 - WINDOW * k - 4, 26, "none", 6, LW, 2, True)
                   + txt((x0 + WINDOW * k + x1) / 2, 232, "room to spare", 13, LW)))
    parts.append(cap("need it longer? keep a copy", t_fits + 0.6, y=288, fs=14))
    return both(*parts)


figs["BlobExpiry"] = expires()


def piece_xy(i, x0=8, y0=40, step=26):
    return x0 + step * (i % 8), y0 + step * (i // 8)


# ---------- 10 must every node take it all ----------
def one_hidden():
    t_all, t_small, t_few, t_hide, t_eight, t_miss = (T(10, "every node downloads", 0.6), T(10, "stay few", 2.4), T(10, "few random pieces", 6.0),
                                                     T(10, "hides one piece", 9.0), T(10, "Eight random looks", 11.0), T(10, "miss it", 12.6))
    parts = [g("fade", 0.1, bold(110, 24, f"{PIECES} pieces", 14, LW))]
    for i in range(64):
        x, y = piece_xy(i)
        parts.append(g("fade", 0.2 + 0.006 * i, rect(x, y, 22, 22, MID, 4)))
    # everyone takes all of it: heavy
    parts.append(during(t_all, t_few - 0.3, rect(226, 60, 126, 54, P, 10, CORAL, 2) + bold(289, 83, "download all?", 14, CORAL) + txt(289, 102, "too heavy", 13, MUT)))
    parts.append(g("fade", t_few, rect(226, 60, 126, 54, P, 10, LIME, 2) + bold(289, 83, "check a few?", 14, LIME) + txt(289, 102, f"{PLAIN_N} random looks", 13, MUT)))
    for n, i in enumerate(PLAIN_LOOKS):
        x, y = piece_xy(i)
        t = t_eight + 0.17 * n
        parts.append(g("pop", t, rect(x, y, 22, 22, LIME, 4) + tick(x + 11, y + 11, G, 2.5, 0.7)))
    hx, hy = piece_xy(PLAIN_HOLE)
    parts.append(g("pop", t_hide, rect(hx, hy, 22, 22, INK, 4, CORAL, 2.5) + cross(hx + 11, hy + 11, 5, CORAL, 2.5)))
    parts.append(g("fade", t_hide, bold(289, 150, "one hidden", 14, CORAL)))
    parts.append(g("fade", t_miss, bold(289, 196, f"miss: {MISS_N} in {MISS_D}", 16, CORAL)))
    parts.append(cap("a few looks rarely find one hole", t_miss + 0.6, y=282, fs=14))
    return both(*parts)


figs["HiddenPiece"] = one_hidden()


# ---------- 11 make any half enough ----------
def draw_line():
    t_fix, t_data, t_line, t_more, t_any, t_half = (T(11, "erasure coding", 0.8), T(11, "three and five", 2.6), T(11, "Draw a line", 4.4),
                                                   T(11, "seven and nine", 6.0), T(11, "any two", 7.8), T(11, "any half", 10.6))

    def xy(i, v):
        return 52 + 78 * i, 218 - 19 * v

    parts = [g("fade", 0.1, line("M24 228 H336 M24 228 V20", MID, 2))]
    parts.append(g("pop", t_fix, chip(98, 14, "erasure coding", LIME, 13, 126)))
    for i in range(4):
        parts.append(g("fade", 0.2, txt(xy(i, 0)[0], 246, f"piece {i + 1}", 12, MUT)))
    first = "M{:g} {:g} L{:g} {:g}".format(*xy(0, LINE[0]), *xy(3, LINE[3]))
    parts.append(g("out", t_any + 0.2, drawn(first, t_line, LW, 2.5)))
    # drawn again from the last two points; under the dots
    parts.append(drawn("M{:g} {:g} L{:g} {:g}".format(*xy(3, LINE[3]), *xy(0, LINE[0])), t_any + 1.2, LIME, 3))
    for i, v in enumerate(LINE):
        x, y = xy(i, v)
        t = t_data + 0.3 * i if i < 2 else t_more + 0.4 * (i - 2)
        fill = LIME if i < 2 else LW
        dot = circle(x, y, 13, fill) + bold(x, y + 4.5, str(v), 13, G)
        if i < 2:
            # the two data points are lost, then found again from the other two
            parts.append(g("out", t_any + 0.15 * i, g("pop", t, dot)))
            parts.append(g("fade", t_any + 0.6, circle(x, y, 13, "none", CORAL, 2.5) + cross(x, y, 5, CORAL, 2.5)))
            parts.append(g("pop", t_any + 2.0 + 0.3 * i, circle(x, y, 14, LIME, G, 2) + bold(x, y + 4.5, str(v), 13, G)))
        else:
            parts.append(g("pop", t, dot))
    parts.append(g("fade", t_data, bold(226, 204, "data: the first two", 13, LIME)))
    parts.append(g("fade", t_more, bold(226, 222, "extra: the last two", 13, LW)))
    parts.append(g("fade", t_half, bold(180, 268, f"any {len(LINE) // 2} of the {len(LINE)} rebuild all", 15, LIME)))
    parts.append(cap(f"a real blob: {VALUES} values become {EXTENDED}", t_half + 0.7, y=290, color=MUT, fs=13))
    return both(*parts)


figs["DrawLine"] = draw_line()


# ---------- 12 now hiding has to be big ----------
def hiding_big():
    t_half, t_l1, t_l2, t_l3, t_alarm, t_ten, t_fake = (T(12, "more than half", 2.0), T(12, "Look one", 4.0), T(12, "Look two", 5.6), T(12, "Look three", 7.4),
                                                       T(12, "Alarm", 9.0), T(12, "Ten lucky looks", 10.2), T(12, "Each piece", 13.0))
    parts = [g("fade", 0.1, bold(110, 24, f"{CODED} pieces, any {CODED_NEED} rebuild", 13, LW))]
    for i in range(64):
        x, y = piece_xy(i)
        parts.append(g("fade", 0.2 + 0.005 * i, rect(x, y, 22, 22, MID, 4)))
    for n, i in enumerate(HOLES):
        x, y = piece_xy(i)
        parts.append(g("pop", t_half + 0.025 * n, rect(x, y, 22, 22, INK, 4, CORAL, 1.5)))
    parts.append(g("fade", t_half + 0.3, bold(289, 58, "Mallory hides", 14, CORAL) + bold(289, 80, f"{len(HOLES)} of {CODED}", 17, CORAL)))
    for n, (i, t) in enumerate(zip(LOOKS, (t_l1, t_l2, t_l3))):
        x, y = piece_xy(i)
        good = i not in HOLES
        yy = 100 + 34 * n
        if good:
            parts.append(g("pop", t, rect(x - 2, y - 2, 26, 26, LIME, 5) + bold(x + 11, y + 16, str(n + 1), 13, G)))
            parts.append(g("up", t + 0.4, chip(289, yy, f"look {n + 1}: there", LIME, 13, 122)))
        else:
            parts.append(g("pop", t, rect(x - 3, y - 3, 28, 28, CORAL, 5, LW, 2) + bold(x + 11, y + 16, str(n + 1), 13, INK)))
            parts.append(g("up", t + 0.5, chip(289, yy, f"look {n + 1}: hole", CORAL, 13, 122)))
    parts.append(g("fade", t_alarm, g("shake", t_alarm, rect(228, 204, 122, 40, CORAL, 10) + bold(289, 229, "reject block", 14, INK))))
    parts.append(g("fade", t_ten, bold(180, 268, "10 looks all found: < 1 in 1000", 14, LIME)))
    parts.append(cap("a commitment checks every piece", t_fake, y=290, color=MUT, fs=13))
    return both(*parts)


figs["HidingBig"] = hiding_big()


# ---------- 13 ethereum samples by column ----------
def columns():
    t_live, t_double, t_cut, t_eight, t_any, t_rest = (T(13, "live since", 2.6), T(13, "is doubled", 5.0), T(13, "columns", 6.6),
                                                      T(13, "checks at least", 8.6), T(13, "Any sixty four", 11.0), T(13, "rebuild the rest", 12.6))
    n, x0, pitch = 32, 20, 10  # 32 drawn columns, each standing for 4 of the 128
    assert COLS // n == 4
    mine = [5, 22]  # two drawn columns: the 8 real ones an ordinary node samples
    assert len(mine) * (COLS // n) == SAMPLES
    have = [0, 2, 3, 5, 8, 9, 13, 15, 16, 19, 20, 22, 25, 27, 28, 30]
    assert len(have) * (COLS // n) == NEED
    parts = [g("fade", t_live, chip(180, 6, f"PeerDAS: live since December {LIVE_YEAR}", LIME, 13, 270))]
    for row in range(4):
        y = 70 + 28 * row
        parts.append(g("fade", 0.2 + 0.1 * row, "".join(rect(x0 + pitch * c, y, 8, 22, LW, 2) for c in range(n // 2))))
        parts.append(g("fade", t_double + 0.1 * row, g("slide2", t_double + 0.1 * row, "".join(rect(x0 + pitch * c, y, 8, 22, LIME, 2) for c in range(n // 2, n)))))
    parts.append(g("fade", 0.3, bold(x0, 56, "4 blobs", 13, LW, "start")))
    parts.append(g("fade", t_double, bold(x0 + pitch * n - 2, 56, "+ extension", 13, LIME, "end")))
    parts.append(g("fade", t_cut, txt(180, 56, f"{COLS} columns", 13, MUT)))
    for c in mine:
        parts.append(g("pop", t_eight, rect(x0 + pitch * c - 2, 66, 12, 114, "none", 4, CORAL, 3)))
    parts.append(during(t_eight + 0.2, t_any - 0.3, pc(152, 210, 56, LW) + bold(180, 272, f"one node checks {SAMPLES}+", 14, LW)
                        + line(f"M{x0 + pitch * 5 + 4} 182 L160 208 M{x0 + pitch * 22 + 4} 182 L200 208", CORAL, 2, True)))
    # any half: the columns in hand, then the others come back
    missing = [c for c in range(n) if c not in have]
    block = "".join(rect(x0 + pitch * c - 1, 68, 10, 110, INK, 2, CORAL, 1) for c in missing)
    parts.append(g("out", t_rest, g("fade", t_any, block)))
    parts.append(g("pop", t_rest + 0.4, rect(x0 - 4, 66, pitch * n + 6, 114, "none", 6, LIME, 3)))
    parts.append(during(t_any, t_rest, bold(180, 222, f"only {NEED} columns left", 15, CORAL)))
    parts.append(g("fade", t_rest + 0.3, bold(180, 222, f"any {NEED} rebuild all {COLS}", 16, LIME)))
    parts.append(cap(f"drawn: {n} columns for {COLS}", 0.6, y=294, color=MUT, fs=12))
    return both(*parts)


figs["ColumnSamples"] = columns()


# ---------- 14 the crowd is hard to fool ----------
def crowd():
    t_one, t_own, t_prop, t_two, t_odds = (T(14, "one node asks", 1.6), T(14, "its own set", 4.2), T(14, "ten thousand nodes", 7.0),
                                          T(14, "two in a hundred", 9.0), T(14, "below one in", 10.6))
    cols, rows = 20, 10  # 200 dots, each 50 of the 10,000 nodes
    assert cols * rows * 50 == NODES and 4 * 50 == FOOLED
    fooled = [23, 87, 134, 171]

    def xy(i):
        return 28 + 16 * (i % cols), 52 + 16 * (i // cols)

    parts = [g("fade", 0.1, bold(180, 28, "every node picks its own columns", 14, LW))]
    parts.append(g("fade", 0.2, "".join(circle(*xy(i), 5, MID) for i in range(cols * rows))))
    x, y = xy(fooled[0])
    parts.append(g("pop", t_one, circle(x, y, 7, CORAL) + circle(x, y, 11, "none", CORAL, 2)))
    parts.append(during(t_one + 0.2, t_own, bold(180, 232, "one node can be served", 14, CORAL)))
    for k in range(8):
        group = "".join(circle(*xy(i), 5, LIME) for i in range(cols * rows) if (i * 7 + i // cols) % 8 == k and i not in fooled)
        parts.append(g("fade", t_own + 0.2 * k, group))
    parts.append(during(t_own + 0.5, t_two, bold(180, 232, "the others ask elsewhere", 14, LIME)))
    parts.append(g("fade", t_prop, txt(180, 250, f"{cols * rows} dots = {NODES:,} nodes", 12, MUT)))
    for i in fooled[1:]:
        x, y = xy(i)
        parts.append(g("pop", t_two, circle(x, y, 7, CORAL) + circle(x, y, 11, "none", CORAL, 2)))
    parts.append(g("fade", t_two + 0.2, bold(180, 232, f"fool {FOOLED * 100 // NODES} in 100?", 15, CORAL)))
    parts.append(g("up", t_odds, rect(70, 260, 220, 32, P, 8, LIME, 2) + f'<text x="180" y="283" text-anchor="middle" font-size="17" class="code" fill="{LIME}">odds &lt; 1 in 10<tspan dy="-7" font-size="12">{ODDS_EXP}</tspan></text>'))
    return both(*parts)


figs["CrowdCheck"] = crowd()


# ---------- 15 missing data cannot be proved ----------
def cannot_prove():
    t_why, t_bob, t_pub, t_later, t_tell, t_self = (T(15, "Why not prove", 0.6), T(15, "Bob raises", 3.0), T(15, "then publishes", 5.0),
                                                   T(15, "looks later", 7.2), T(15, "cannot tell", 8.6), T(15, "check for itself", 12.0))
    parts = [g("fade", t_why, bold(8, 26, "Mallory hid it", 14, CORAL, "start") + bold(8, 126, "Bob cried wolf", 14, MUT, "start"))]
    for y in (64, 164):
        parts.append(g("fade", t_why, line(f"M14 {y} H346", MID, 2.5)))
    # case one: data missing when Bob looks, then shown
    parts.append(g("fade", t_why + 0.4, rect(24, 48, 56, 32, P, 6, CORAL, 2, True) + txt(52, 69, "hidden", 12, CORAL)))
    parts.append(g("fade", t_why + 0.4, rect(24, 148, 56, 32, LIME, 6) + bold(52, 169, "shown", 12, G)))
    for y in (44, 144):
        parts.append(g("pop", t_bob, chip(144, y + 7, "alarm!", LW, 13, 70)))
    parts.append(g("pop", t_pub, rect(206, 48, 56, 32, LIME, 6) + bold(234, 69, "shown", 12, G)))
    parts.append(g("pop", t_pub + 0.3, rect(206, 148, 56, 32, LIME, 6) + bold(234, 169, "shown", 12, G)))
    for y in (64, 164):
        parts.append(g("pop", t_later, circle(318, y, 20, P, LW, 2.5) + tick(318, y, LIME, 3.5)))
    parts.append(g("fade", t_later, bold(318, 30, "later", 13, LW)))
    parts.append(g("fade", t_tell, rect(292, 90, 52, 48, "none", 8, CORAL, 2) + bold(318, 123, "=", 28, CORAL)))
    parts.append(g("fade", t_tell + 0.3, bold(180, 214, "both look the same: who lied?", 14, CORAL)))
    for i, x in enumerate((110, 180, 250)):
        parts.append(g("pop", t_self + 0.15 * i, pc(x - 17, 232, 34, LIME) + tick(x, 243, LIME, 2.5, 0.8)))
    parts.append(cap("each node checks, at the time", t_self + 0.5, y=292, fs=14))
    return both(*parts)


figs["CannotShow"] = cannot_prove()


# ---------- 16 data kept elsewhere ----------
def elsewhere():
    t_some, t_comm, t_cel, t_rely, t_with, t_valid, t_ask = (T(16, "off Ethereum", 0.8), T(16, "committee", 2.2), T(16, "Celestia", 4.0),
                                                            T(16, "rely on them", 6.0), T(16, "withheld", 8.4), T(16, "validity proofs", 10.0), T(16, "Always ask", 11.8))
    parts = [g("fade", 0.1, rect(8, 26, 150, 112, P, 12, LW, 2.5) + bold(83, 48, "Ethereum", 14, LW))]
    parts.append(g("fade", 0.4, rect(24, 60, 118, 28, MID, 6) + txt(83, 79, "state root", 13, LW)))
    parts.append(g("fade", t_valid, rect(24, 96, 118, 28, LIME, 6) + bold(83, 115, "valid proof", 13, G)))
    parts.append(g("up", t_some, rect(202, 26, 150, 112, P, 12, LIME, 2) + bold(277, 48, "elsewhere", 14, LIME)))
    for i in range(3):
        parts.append(g("pop", t_comm + 0.15 * i, pc(216 + 44 * i, 60, 34, LW)))
    parts.append(g("fade", t_cel, txt(277, 106, "a committee, or a", 12, MUT) + txt(277, 124, "Celestia / EigenDA layer", 12, MUT)))
    parts.append(g("up", t_rely, person(180, 208, "you")))
    parts.append(arrow(268, 144, 206, 216, t_rely + 0.4, LIME, 3))
    parts.append(g("pop", t_with, cross(236, 182, 13)))
    parts.append(g("fade", t_with + 0.2, bold(300, 190, "withheld", 14, CORAL)))
    parts.append(arrow(92, 144, 154, 216, t_valid + 0.4, MUT, 2.5))
    parts.append(g("pop", t_valid + 1.0, chip(68, 224, "money stuck", CORAL, 13, 112)))
    parts.append(g("up", t_ask, chip(284, 236, "ask: where is it?", LIME, 13, 132)))
    return both(*parts)


figs["DataElsewhere"] = elsewhere()

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures written")
