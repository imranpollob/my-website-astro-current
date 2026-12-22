"""Generate the bc-chained-blocks short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-chained-blocks/figures.py src/components/shorts/figures/bc-chained-blocks
Every hash, count and race result comes from sims/chain.out and sims/race.out, which
scripts/lang/check.py compares with real runs. Animation timings come from the narration's word
timings in public/shorts/bc-chained-blocks/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-chained-blocks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


CHAIN, RACE = read("chain.out"), read("race.out")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


ORIG = {int(n): dict(hash=h, prev=p, root=r, tries=int(t)) for n, h, p, r, t in
        find(CHAIN, r"block (\d) hash (\w+) prev (\w+) root (\w+) tries (\d+)")}
ROOT2, HASH2 = find(CHAIN, r"edited block 2 root (\w+) hash (\w+) broken \[3\]")[0]
FIX = {int(n): dict(prev=p, hash=h) for n, p, h in find(CHAIN, r"repair block (\d) prev (\w+) hash (\w+) broken .*")}
REMINE = {int(n): dict(hash=h, tries=int(t)) for n, h, t in find(CHAIN, r"remine block (\d) hash (\w+) tries (\d+)")}
GUESS = [h for _, h in find(CHAIN, r"guess (\d) hash (\w+)")]
TOTAL = int(find(CHAIN, r"redo total tries (\d+)")[0][0])
NEW_HASHES = int(find(CHAIN, r"new block hashes to make every link match (\d+)")[0][0])
GENESIS = find(CHAIN, r"genesis hash (\w+)")[0][0]
ORDER = find(RACE, r"order (\w+)")[0][0]
SHARE = int(find(RACE, r"share (\d+)")[0][0])
TARGET = find(CHAIN, r"target (\w+)")[0][0]
TX2 = [t for t, in find(CHAIN, r"block 2 tx (.+)")]
FORGED = find(CHAIN, r"forged tx (.+)")[0][0]
PAID = int(TX2[0].split()[-1])
assert len(TX2) == 2 and TX2[0] == f"Mallory pays Bob {PAID}" and PAID == 5  # five coins in the narration
HONEST_H, MAL_H = map(int, find(RACE, r"honest (\d+) mallory (\d+)")[0])
CATCH = [float(x) for x in find(RACE, r"catch (.+)")[0][0].split()]
assert len(ORIG) == 6 and sorted(FIX) == [3, 4, 5, 6] and sorted(REMINE) == [2, 3, 4, 5, 6]
assert NEW_HASHES == 5 and len(CATCH) == 5
assert 6 + ORDER.count("H") == HONEST_H and 1 + ORDER.count("M") == MAL_H


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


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


def stroke(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(path, x, y, way, d, color=LW, w=2.5):
    head = dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]
    return drawn(path, d, color, w) + g("fade", d + 0.45, stroke(head, color, w))


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def coin(x, y, r=9):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{LIME}" stroke="{G}" stroke-width="1.5"/>' + txt(x, y + 4.5, "1", 12, G, weight=600)


def bike(x, y, color=LW):
    return (f'<g fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="{x - 17:g}" cy="{y + 6:g}" r="11"/><circle cx="{x + 17:g}" cy="{y + 6:g}" r="11"/>'
            f'<path d="M{x - 17:g} {y + 6:g} L{x - 7:g} {y - 9:g} H{x + 10:g} L{x + 17:g} {y + 6:g} M{x - 7:g} {y - 9:g} L{x:g} {y + 6:g} L{x + 10:g} {y - 9:g} M{x - 12:g} {y - 13:g} H{x - 3:g} M{x + 10:g} {y - 9:g} L{x + 7:g} {y - 16:g} H{x + 14:g}"/></g>')


# ---------- the six-row chain used by several cards ----------
RY = [6 + 45 * i for i in range(6)]  # top of each row
RH = 29


def row_box(n, fill=P, line=MID):
    y = RY[n - 1]
    return rect(8, y, 344, RH, fill, 8, line) + txt(18, y + 20, f"block {n}", 13, LW, "start", weight=600)


def prev_text(n, value, color=MUT):
    return txt(92, RY[n - 1] + 20, "parent " + value, 13, color, "start", True)


def hash_text(n, value, color=LW):
    return txt(230, RY[n - 1] + 20, "hash " + value, 13, color, "start", True)


def link_ok(n):
    """The link from block n to block n + 1."""
    y0, y1 = RY[n - 1] + RH, RY[n]
    return stroke(f"M276 {y0 + 1:g} L152 {y1 - 1:g}", LIME, 3)


def link_bad(n):
    y0, y1 = RY[n - 1] + RH, RY[n]
    return stroke(f"M276 {y0 + 1:g} L152 {y1 - 1:g}", CORAL, 3, True) + txt(300, (y0 + y1) / 2 + 5.5, "\u2717 no match", 13, CORAL, weight=600)


figs = {}


def both(*parts):
    return "\n".join(parts)


# ---------- 1 cover ----------
def cbox(x, n, fill, line, ink):
    return (rect(x, 92, 76, 92, fill, 10, line, 2.5) + txt(x + 38, 116, f"block {n}", 14, ink, weight=600)
            + "".join(rect(x + 14, 130 + 15 * i, 48 - 12 * (i == 2), 6, ink if fill == CORAL else MID, 3) for i in range(3)))


figs["Cover"] = both(
    g("fade", 0.1, txt(180, 40, "one old line edited", 16, LW, weight=600)),
    g("up", 0.2, cbox(8, 1, LW, None, G)),
    g("up", 0.4, cbox(98, 2, CORAL, None, INK)),
    g("up", 0.6, cbox(188, 3, LW, None, G)),
    g("up", 0.8, cbox(276, 4, LW, None, G)),
    g("fade", 1.0, stroke("M84 138 H98", LIME, 5) + stroke("M264 138 H276", LIME, 5)),
    g("pop", 1.4, stroke("M174 131 L188 145 M188 131 L174 145", CORAL, 4)),
    g("fade", 1.5, stroke("M136 62 V82", CORAL, 3) + stroke("M130 76 L136 84 L142 76", CORAL, 3)),
    g("pop", 1.7, txt(181, 214, "the link snaps", 15, CORAL, weight=600)),
    cap("Why does the edit not stick?", 2.1, y=256),
)

# ---------- 2 the hook ----------
t_paid, t_two, t_four, t_hand, t_open, t_change = (T(2, "Mallory paid", 0.5), T(2, "block two", 2.6), T(2, "Four more", 4.0),
                                                   T(2, "handed over", 6.0), T(2, "Now Mallory", 7.6), T(2, "changes that", 9.2))


def mini(n, on=False):
    x = 8 + (n - 1) * 59
    fill, ink = (LW, G) if on else (P, LW)
    return rect(x, 96, 49, 40, fill, 8, None if on else MID) + txt(x + 24.5, 121, str(n), 15, ink, weight=600)


figs["CoinsBack"] = both(
    g("fade", 0.2, pill(8, 14, 86, 34, "Mallory", P, CORAL, LW, 14)),
    g("fade", 0.2, pill(266, 14, 86, 34, "Bob", P, LW, LW, 14)),
    move(t_paid, t_paid + 0.3, -132, 0, "".join(coin(250 - 22 * i, 31, 10) for i in range(PAID))),
    g("fade", t_paid + 0.2, txt(180, 66, f"{PAID} coins for a bike", 13, MUT)),
    g("up", t_two - 0.4, "".join(mini(n) for n in (1,)) + mini(2, True)),
    g("fade", t_two, txt(91.5, 154, TX2[0], 13, LW, weight=600) + stroke("M91.5 137 V141", LW, 3)),
    "".join(g("pop", t_four + 0.3 * i, mini(n)) for i, n in enumerate((3, 4, 5, 6))),
    g("fade", t_four + 0.3, "".join(stroke(f"M{57 + 59 * i} 116 H{67 + 59 * i}", LIME, 3) for i in range(5))),
    move(0.3, t_hand, 204, 0, bike(66, 68)),
    g("fade", t_open, rect(24, 170, 312, 84, P, 12, CORAL) + txt(40, 192, "Mallory's own copy, block 2", 13, MUT, "start")),
    g("fade", t_open + 0.2, g("out", t_change, txt(180, 229, TX2[0], 16, LW, code=True, weight=600))),
    g("fade", t_change + 0.25, txt(180, 229, FORGED, 16, CORAL, code=True, weight=600)),
    cap("Can Mallory keep the bike and the coins?", t_change + 0.9, y=282, fs=14),
)

# ---------- 4 the header ----------
t_list, t_head, t_root, t_put, t_hash = (T(4, "list of payments", 0.6), T(4, "short header", 2.0), T(4, "Merkle root", 3.6),
                                         T(4, "Put the header", 7.0), T(4, "block hash", 10.0))
figs["BlockHeader"] = both(
    g("fade", 0.1, rect(8, 18, 226, 250, MID, 14)),
    g("fade", 0.1, txt(121, 14, "block 2", 13, LW, weight=600)),
    g("up", t_list, rect(18, 160, 206, 98, P, 10) + txt(30, 182, "payments", 13, MUT, "start")
      + txt(30, 213, TX2[0], 13, LW, "start", True) + txt(30, 241, TX2[1], 13, LW, "start", True)),
    g("up", t_head, rect(18, 30, 206, 110, LW, 10) + txt(30, 52, "header", 14, G, "start", weight=600)
      + txt(30, 78, "parent " + ORIG[2]["prev"], 13, G, "start", True) + txt(30, 126, "time, and more", 13, G, "start")),
    arrow("M121 158 V146", 121, 143, "u", t_root, LIME, 3),
    g("fade", t_root + 0.3, rect(26, 87, 190, 22, LIME, 5) + txt(30, 103, "root  " + ORIG[2]["root"], 13, G, "start", True, 600)),
    arrow("M226 84 H256", 260, 84, "r", t_put, LIME, 3),
    g("pop", t_put + 0.3, rect(262, 54, 90, 60, P, 10, LIME) + txt(307, 80, "hash", 15, LW, weight=600) + txt(307, 100, "function", 13, MUT)),
    arrow("M307 116 V160", 307, 164, "d", t_hash - 0.3, LIME, 3),
    g("pop", t_hash, rect(256, 170, 96, 56, LIME, 10) + txt(304, 192, "block hash", 13, G, weight=600) + txt(304, 214, ORIG[2]["hash"], 13, G, code=True, weight=600)),
    g("fade", t_hash + 0.5, txt(300, 250, "SHA-256, twice", 12, MUT)),
    cap("The hash is the block's name.", t_hash + 0.9, y=292),
)

# ---------- 5 parent links ----------
t_every, t_note, t_copies, t_both = (T(5, "Every header", 0.5), T(5, "Picture", 3.0), T(5, "tie the pages", 6.0), T(5, "Bitcoin and", 8.0))


def pbox(i):
    n = i + 1
    x = 8 + 120 * i
    return (rect(x, 46, 104, 158, P, 10, LW) + txt(x + 52, 68, f"block {n}", 14, LW, weight=600)
            + txt(x + 52, 94, "parent hash", 12, MUT) + rect(x + 8, 102, 88, 26, G, 5, MID)
            + txt(x + 52, 150, "own hash", 12, MUT) + rect(x + 8, 158, 88, 26, MID, 5)
            + txt(x + 52, 176, ORIG[n]["hash"], 13, LIME, code=True, weight=600))


def pval(i, value, color=LW):
    return txt(60 + 120 * i, 120, value, 13, color, code=True, weight=600)


assert ORIG[2]["prev"] == ORIG[1]["hash"] and ORIG[3]["prev"] == ORIG[2]["hash"]
figs["ParentLinks"] = both(
    "".join(g("up", 0.2 + 0.2 * i, pbox(i)) for i in range(3)),
    g("fade", 0.8, pval(0, "00000000", MUT)),
    move(t_every, t_every + 0.5, -120 + 0, 56, pval(1, ORIG[2]["prev"], LIME)),
    move(t_every + 1.0, t_every + 1.5, -120, 56, pval(2, ORIG[3]["prev"], LIME)),
    arrow("M106 170 C118 170 110 115 122 115", 126, 115, "r", t_copies, LIME, 3),
    arrow("M226 170 C238 170 230 115 242 115", 246, 115, "r", t_copies + 0.4, LIME, 3),
    g("fade", t_note, txt(180, 24, "like a notebook of copied fingerprints", 13, MUT)),
    g("fade", t_both, pill(52, 222, 256, 30, "Bitcoin and Ethereum too", P, LIME, LW, 13)),
    cap("Linked by hash, one after another.", t_copies + 0.9, y=282),
)

# ---------- 6 the newest hash ----------
t_six, t_five, t_on, t_depends, t_keep, t_tell = (T(6, "Block six", 0.5), T(6, "Block five", 2.4), T(6, "so on down", 4.0),
                                                  T(6, "newest block hash", 5.6), T(6, "Keep that", 8.0), T(6, "if anything", 9.6))
NY = [6 + 36 * i for i in range(6)]


def nrow(n):
    y = NY[n - 1]
    return (rect(8, y, 344, 28, P, 8, MID) + txt(18, y + 19, f"block {n}", 13, LW, "start", weight=600)
            + txt(92, y + 19, "parent " + ORIG[n]["prev"], 13, MUT, "start", True) + txt(230, y + 19, "hash " + ORIG[n]["hash"], 13, LW, "start", True))


def nlink(n, d):
    """Lights the link from block n + 1 back to block n."""
    y0, y1 = NY[n - 1] + 28, NY[n]
    return g("fade", d, stroke(f"M152 {y1 - 1:g} L276 {y0 + 1:g}", LIME, 3.5) + rect(228, NY[n - 1] + 3, 118, 22, "none", 5, LIME))


newest_times = [t_six, t_five, t_on, t_on + 0.35, t_on + 0.7]  # links 5, 4, 3, 2, 1
figs["NewestHash"] = both(
    "".join(g("fade", 0.1 + 0.08 * n, nrow(n)) for n in range(1, 7)),
    "".join(nlink(n, d) for n, d in zip((5, 4, 3, 2, 1), newest_times)),
    g("pop", t_depends, rect(226, NY[5] + 2, 122, 24, LIME, 6) + txt(230, NY[5] + 19, "hash " + ORIG[6]["hash"], 13, G, "start", True, 600)),
    g("fade", t_keep, pill(40, 228, 280, 32, "keep only this: " + ORIG[6]["hash"], P, LIME, LW, 14)),
    cap("One hash vouches for all six.", t_tell, y=286),
)

# ---------- 7 edit one line ----------
t_line, t_list, t_rootc, t_headc, t_newh = (T(7, "The line", 0.5), T(7, "list changed", 2.8), T(7, "Merkle root changes", 3.6),
                                            T(7, "header changes", 6.2), T(7, "completely new", 8.6))
figs["EditLine"] = both(
    g("fade", 0.1, rect(8, 8, 344, 84, P, 12, MID) + txt(20, 28, "block 2 payments", 13, MUT, "start")
      + txt(20, 80, TX2[1], 14, LW, "start", True)),
    g("fade", t_line + 1.2, rect(14, 38, 332, 24, CORAL, 5)),
    swap(t_line + 1.2, txt(20, 55, TX2[0], 14, LW, "start", True), txt(20, 55, FORGED, 14, INK, "start", True, 600)),
    arrow("M180 96 V112", 180, 116, "d", t_list, CORAL, 3),
    g("fade", 0.2, rect(8, 122, 344, 78, P, 12, MID) + txt(20, 142, "block 2 header", 13, MUT, "start")
      + txt(20, 164, "parent hash", 13, LW, "start") + txt(340, 164, ORIG[2]["prev"], 14, MUT, "end", True)
      + txt(20, 188, "Merkle root", 13, LW, "start")),
    g("fade", t_headc, rect(8, 122, 344, 78, "none", 12, CORAL, 3)),
    swap(t_rootc, txt(340, 188, ORIG[2]["root"], 14, LW, "end", True, 600), txt(340, 188, ROOT2, 14, CORAL, "end", True, 600)),
    arrow("M180 204 V220", 180, 224, "d", t_headc + 0.4, CORAL, 3),
    g("fade", 0.3, rect(60, 230, 240, 36, P, 10, MID) + txt(76, 253, "block hash", 13, MUT, "start")),
    g("fade", t_newh, rect(60, 230, 240, 36, "none", 10, CORAL, 3)),
    swap(t_newh, txt(284, 253, ORIG[2]["hash"], 15, LW, "end", True, 600), txt(284, 253, HASH2, 15, CORAL, "end", True, 600)),
    cap("One line in, a new hash out.", t_newh + 0.8, y=290),
)

# ---------- 8 the next link snaps ----------
t_still, t_nomatch, t_see, t_same, t_built = (T(8, "old hash", 0.8), T(8, "no longer match", 2.8), T(8, "anyone who checks", 4.2),
                                              T(8, "have not changed", 6.2), T(8, "built on", 8.4))


def start_rows(broken_at_start=False):
    parts = []
    for n in range(1, 7):
        parts.append(row_box(n))
        if n == 2:
            parts.append(rect(8, RY[1], 344, RH, "none", 8, CORAL, 2.5) + hash_text(2, HASH2, CORAL))
            parts.append(prev_text(2, ORIG[2]["prev"]))
        else:
            parts.append(prev_text(n, ORIG[n]["prev"]))
    return "".join(parts)


figs["LinkSnaps"] = both(
    g("fade", 0.1, start_rows()),
    g("fade", 0.1, "".join(hash_text(n, ORIG[n]["hash"]) for n in (1, 3, 4, 5, 6)) + link_ok(1) + link_ok(3) + link_ok(4) + link_ok(5)),
    g("fade", 0.1, g("out", t_nomatch, link_ok(2))),
    g("fade", t_still, rect(86, RY[2] + 4, 132, 21, "none", 5, LIME, 2.5)),
    g("fade", t_nomatch, link_bad(2)),
    g("pop", t_nomatch + 0.3, rect(86, RY[2] + 4, 132, 21, CORAL, 5) + txt(92, RY[2] + 20, "parent " + ORIG[3]["prev"], 13, INK, "start", True, 600)),
    g("fade", t_same, "".join(rect(8, RY[n - 1], 344, RH, "none", 8, LW, 2, True) for n in (4, 5, 6))),
    g("fade", t_built, stroke(f"M8 {RY[2]} H2 V{RY[5] + RH} H8", CORAL, 3.5) + "".join(rect(12, RY[n - 1] + 5, 70, 20, P, 3) + txt(18, RY[n - 1] + 20, f"block {n}", 13, CORAL, "start", weight=600) for n in (3, 4, 5, 6))),
    cap("Still built on the old block 2.", t_built + 0.3, y=286, color=CORAL),
)

# ---------- 9 fix one, break the next ----------
t_write, t_newhash, t_b4, t_fix4, t_b5, t_b6 = (T(9, "writes the new", 0.6), T(9, "gets a new hash", 3.4), T(9, "does not match", 5.2),
                                                T(9, "Fix it", 6.8), T(9, "block five breaks", 7.6), T(9, "then block six", 8.8))
t_fix5 = max(t_b6 - 0.55, t_fix4 + 1.0)
h3, h4, h5 = t_newhash + 0.25, t_fix4 + 0.65, t_fix5 + 0.55  # when each new hash shows
assert FIX[3]["prev"] == HASH2 and FIX[4]["prev"] == FIX[3]["hash"] and FIX[5]["prev"] == FIX[4]["hash"] and FIX[6]["prev"] == FIX[5]["hash"]


def fix_prev(n, t):
    return swap(t, prev_text(n, ORIG[n]["prev"]), prev_text(n, FIX[n]["prev"], LIME))


def new_hash(n, t):
    return swap(t, hash_text(n, ORIG[n]["hash"]), hash_text(n, FIX[n]["hash"], CORAL)) + g("fade", t, rect(8, RY[n - 1], 344, RH, "none", 8, CORAL, 2.5))


figs["FixCascade"] = both(
    g("fade", 0.1, "".join(row_box(n) for n in range(1, 7)) + rect(8, RY[1], 344, RH, "none", 8, CORAL, 2.5)
      + hash_text(1, ORIG[1]["hash"]) + prev_text(1, ORIG[1]["prev"]) + prev_text(2, ORIG[2]["prev"]) + hash_text(2, HASH2, CORAL)
      + hash_text(6, ORIG[6]["hash"]) + link_ok(1)),
    # block 3: broken, then fixed, then its own hash changes
    g("out", t_write + 0.3, link_bad(2)), g("fade", t_write + 0.5, link_ok(2)), g("fade", 0.1, fix_prev(3, t_write)),
    g("fade", 0.1, new_hash(3, t_newhash)),
    g("fade", 0.1, g("out", h3, link_ok(3))), during(h3, t_fix4, link_bad(3)),
    # block 4
    g("fade", t_fix4 + 0.2, link_ok(3)), g("fade", 0.1, fix_prev(4, t_fix4)),
    g("fade", 0.1, new_hash(4, t_fix4 + 0.4)),
    g("fade", 0.1, g("out", h4, link_ok(4))), during(h4, t_fix5, link_bad(4)),
    # block 5
    g("fade", t_fix5 + 0.2, link_ok(4)), g("fade", 0.1, fix_prev(5, t_fix5)),
    g("fade", 0.1, new_hash(5, t_fix5 + 0.3)),
    g("fade", 0.1, g("out", h5, link_ok(5))), g("fade", h5, link_bad(5)),
    g("fade", 0.1, prev_text(6, ORIG[6]["prev"])),
    cap("The damage walks down the chain.", t_b6 + 0.6, y=286, color=CORAL),
)

# ---------- 10 hashing alone ----------
t_blink, t_five, t_every, t_diff, t_cannot = (T(10, "redoes those", 0.8), T(10, "five new", 3.0), T(10, "every link match", 4.6),
                                              T(10, "two copies differ", 7.0), T(10, "cannot say", 8.6))
CY = [32 + 34 * i for i in range(6)]


def cblock(x, n, value, color=LW, line=MID):
    y = CY[n - 1]
    return rect(x, y, 134, 26, P, 7, line) + txt(x + 12, y + 18, str(n), 13, MUT, "start", weight=600) + txt(x + 122, y + 18, value, 13, color, "end", True, 600)


def clinks(x, color=LIME):
    return "".join(stroke(f"M{x + 67} {CY[i] + 27} V{CY[i + 1] - 1}", color, 4) for i in range(5))


forged = {1: ORIG[1]["hash"], 2: HASH2, **{n: FIX[n]["hash"] for n in (3, 4, 5, 6)}}
figs["HashAlone"] = both(
    g("fade", 0.1, txt(75, 20, "honest copy", 14, LW, weight=600) + "".join(cblock(8, n, ORIG[n]["hash"]) for n in range(1, 7)) + clinks(8)),
    g("fade", 0.1, txt(285, 20, "Mallory's copy", 14, CORAL, weight=600) + cblock(218, 1, forged[1])),
    "".join(g("pop", t_blink + 0.12 * (n - 2), cblock(218, n, forged[n], CORAL, CORAL)) for n in range(2, 7)),
    g("fade", t_every, clinks(218)),
    g("pop", t_five, txt(180, 108, "5", 28, CORAL, weight=600) + txt(180, 128, "new", 12, MUT) + txt(180, 143, "hashes", 12, MUT)),
    g("fade", t_every + 0.3, txt(75, 250, "\u2713 links match", 14, LIME, weight=600) + txt(285, 250, "\u2713 links match", 14, LIME, weight=600)),
    g("fade", t_diff, txt(180, 186, "\u2260", 30, LW, weight=600)),
    g("pop", t_cannot, txt(180, 222, "?", 32, CORAL, weight=600)),
    cap("Which copy is the real one?", t_cannot + 0.4, y=286, color=CORAL),
)

# ---------- 11 a block must cost something ----------
t_hard, t_guess, t_check, t_pow, t_fails = (T(11, "hard test", 1.2), T(11, "Finding a header", 3.6), T(11, "checking it", 6.0),
                                            T(11, "proof of work", 7.6), T(11, "fails the test", 10.6))


def guess_row(y, label, value, ok, d):
    color = LIME if ok else CORAL
    return g("up", d, g("fade", d, rect(8, y, 214, 26, P, 7, color) + txt(18, y + 18, label, 13, MUT, "start")
                        + txt(182, y + 18, value, 14, LW, "end", True, 600) + txt(204, y + 19, "\u2713" if ok else "\u2717", 16, color, weight=600)))


figs["BlockCosts"] = both(
    g("fade", 0.3, pill(8, 10, 344, 34, f"toy test: hash must start with {TARGET}", P, LIME, LW, 14)),
    g("fade", t_hard, rect(8, 10, 344, 34, "none", 8, LIME, 4)),
    "".join(guess_row(56 + 32 * i, f"try {i + 1}", GUESS[i], False, t_guess + 0.3 * i) for i in range(3)),
    g("fade", t_guess + 0.9, txt(115, 166, "\u22ee", 18, MUT, weight=600)),
    guess_row(176, f"try {ORIG[2]['tries']:,}", ORIG[2]["hash"], True, t_guess + 1.4),
    g("fade", t_guess + 1.6, txt(294, 92, "to find", 13, MUT) + txt(294, 118, f"{ORIG[2]['tries']:,}", 19, CORAL, weight=600) + txt(294, 138, "hashes", 13, MUT)),
    g("pop", t_check, txt(294, 174, "to check", 13, MUT) + txt(294, 200, "1", 22, LIME, weight=600) + txt(294, 220, "hash", 13, MUT)),
    g("fade", t_pow, txt(180, 282, "proof of work", 16, LIME, weight=600)),
    g("fade", t_fails, g("shake", t_fails, rect(8, 228, 344, 32, P, 8, CORAL, 2.5) + txt(18, 249, "Mallory's edit", 13, LW, "start", weight=600)
                         + txt(204, 249, HASH2, 14, CORAL, "end", True, 600) + txt(340, 249, "\u2717 fails", 14, CORAL, "end", weight=600))),
)

# ---------- 12 redo every block ----------
t_two, t_three, t_about, t_real = (T(12, "block two", 2.0), T(12, "blocks three", 4.2), T(12, "about two hundred", 7.6), T(12, "Real blocks", 10.2))
MAXT = max(r["tries"] for r in REMINE.values())


def work_row(n, d):
    y = 10 + 34 * (n - 2)
    r = REMINE[n]
    w = 150 * r["tries"] / MAXT
    return (g("fade", 0.2 + 0.1 * n, txt(10, y + 18, f"block {n}", 13, LW, "start", weight=600) + rect(74, y + 4, 150, 20, P, 5))
            + g("grow", d + 0.1, rect(74, y + 4, w, 20, CORAL, 5))
            + g("fade", d + 0.9, txt(232, y + 19, f"{r['tries']:,} tries", 13, LW, "start", True)))


figs["RedoWork"] = both(
    work_row(2, t_two - 0.2), "".join(work_row(n, t_three + 0.55 * (n - 3)) for n in (3, 4, 5, 6)),
    g("fade", t_about, stroke("M10 186 H350", MID, 2)),
    g("pop", t_about, txt(180, 212, f"redo all five: {TOTAL:,} hashes", 16, CORAL, weight=600)),
    g("up", t_real, g("fade", t_real, rect(8, 226, 344, 46, P, 10, LIME) + txt(180, 245, "Bitcoin's very first block hash:", 13, MUT)
                      + txt(180, 264, GENESIS[:20] + "\u2026", 14, LIME, code=True, weight=600))),
    cap("Many more zeros, far more work.", t_real + 1.0, y=292, fs=14),
)

# ---------- 13 the race ----------
t_keep, t_catch, t_share, t_ten, t_behind = (T(13, "keep adding", 1.6), T(13, "catch up", 5.0), T(13, "thirty percent", 8.4), T(13, "Ten new", 10.6), T(13, "still far behind", 12.4))
t_end = max(t_behind - 0.2, t_ten + 2.0)
EV = [t_keep + (t_end - t_keep) * i / (len(ORDER) - 1) for i in range(len(ORDER))]


def sq(n, y, fill, ink):
    x = 12 + 28 * (n - 1)
    return rect(x, y, 26, 30, fill, 5) + txt(x + 13, y + 20, str(n), 13, ink, weight=600)


race = [g("fade", 0.1, txt(12, 30, "honest nodes", 14, LIME, "start", weight=600) + "".join(sq(n, 42, LW, G) for n in range(1, 7))),
        g("fade", 0.1, txt(12, 112, "Mallory, redoing from block 2", 14, CORAL, "start", weight=600) + sq(1, 124, LW, G))]
hn, mn = 6, 1
for d, who in zip(EV, ORDER):
    if who == "H":
        hn += 1
        race.append(g("pop", d, sq(hn, 42, LIME, G)))
    else:
        mn += 1
        race.append(g("pop", d, sq(mn, 124, CORAL, INK)))
assert (hn, mn) == (HONEST_H, MAL_H)
figs["ChainGrows"] = both(
    *race,
    g("fade", t_catch, txt(348, 144, "must get ahead of them", 13, MUT, "end")),
    g("fade", t_share, txt(12, 184, "share of computing power", 13, MUT, "start") + rect(12, 194, 336 * (100 - SHARE) / 100, 24, LIME, 5) + rect(12 + 336 * (100 - SHARE) / 100 + 1, 194, 336 * SHARE / 100 - 1, 24, CORAL, 5)
      + txt(130, 211, f"honest {100 - SHARE}%", 13, G, weight=600) + txt(298, 211, f"Mallory {SHARE}%", 13, INK, weight=600)),
    g("pop", t_end + 0.3, pill(12, 232, 160, 30, f"honest: at {HONEST_H}", P, LIME, LIME, 14) + pill(188, 232, 160, 30, f"Mallory: at {MAL_H}", P, CORAL, CORAL, 14)),
    cap("The target keeps moving away.", t_end + 0.8, y=286),
)

# ---------- 14 deeper is safer ----------
t_holds, t_each, t_less, t_drops, t_bob = (T(14, "The block holding", 0.5), T(14, "Each block added", 2.8), T(14, "less computing", 5.0),
                                           T(14, "drops fast", 7.0), T(14, "Bob waited", 8.8))
assert 6 - 2 + 1 == 5  # five confirmations in the hook: blocks 2 to 6


def deep_y(k):  # k = 0 is block 2, at the bottom
    return 212 - 40 * k


stack = []
times = [t_holds] + [t_each + 0.4 * i for i in range(4)]
for k, d in enumerate(times):
    y, n = deep_y(k), k + 2
    inner = rect(8, y, 176, 34, LW if k == 0 else P, 8, None if k == 0 else LW)
    ink = G if k == 0 else LW
    inner += txt(18, y + 22, "Bob's payment" if k == 0 else f"block {n}", 13, ink, "start", weight=600)
    inner += txt(176, y + 22, f"conf. {k + 1}", 13, ink, "end", weight=600)
    stack.append(g("drop", d, g("fade", d, inner)))
bars = []
for k, c in enumerate(CATCH):
    y = deep_y(k)
    bars.append(g("grow", t_drops + 0.18 * k, rect(198, y + 8, 150 * c / CATCH[0], 18, CORAL, 4)))
figs["DeeperSafer"] = both(
    *stack,
    g("fade", t_less, txt(198, 26, "chance to catch up", 13, CORAL, "start", weight=600) + txt(198, 44, f"shape, at {SHARE}% power", 12, MUT, "start")),
    *bars,
    g("pop", t_bob, rect(4, deep_y(4) - 4, 184, deep_y(0) - deep_y(4) + 42, "none", 10, LIME, 3)),
    cap("Bob waited for five.", t_bob + 0.3, y=276),
)

# ---------- 15 hard, not impossible ----------
t_own, t_others, t_not, t_most, t_out, t_later = (T(15, "editing their own", 0.6), T(15, "Other nodes", 2.8), T(15, "not follow", 3.8),
                                                  T(15, "most of the mining", 6.4), T(15, "outpace", 8.2), T(15, "A later part", 11.0))
nodes = "".join(pill(236, 14 + 40 * i, 116, 30, f"node {i + 1}", P, LW, LW, 13) for i in range(3))
figs["RewriteLimits"] = both(
    g("fade", 0.1, nodes),
    g("fade", t_own, rect(8, 34, 132, 70, P, 10, CORAL) + txt(74, 62, "Mallory's copy", 13, LW, weight=600) + txt(74, 86, "edited", 14, CORAL, weight=600)),
    "".join(arrow(f"M144 {62 + 7 * i} L222 {29 + 40 * i}", 228, 29 + 40 * i, "r", t_others + 0.15 * i, MUT, 2) for i in range(3)),
    "".join(g("pop", t_not + 0.2 * i, rect(326, 18 + 40 * i, 22, 22, CORAL, 11) + txt(337, 34 + 40 * i, "\u2717", 14, INK, weight=600)) for i in range(3)),
    g("fade", t_most, stroke("M8 132 H352", MID, 2) + txt(12, 158, "if Mallory had most of the power", 14, CORAL, "start", weight=600)),
    g("fade", t_most + 0.3, txt(12, 192, "honest", 13, LW, "start") + "".join(rect(84 + 30 * i, 178, 26, 22, LW, 4) for i in range(5))),
    g("fade", t_most + 0.3, txt(12, 228, "Mallory", 13, CORAL, "start")),
    "".join(g("pop", t_out + 0.25 * i, rect(84 + 30 * i, 214, 26, 22, CORAL, 4)) for i in range(7)),
    g("pop", t_out + 1.9, txt(340, 232, "ahead", 14, CORAL, "end", weight=600)),
    cap("Then recent history gets rewritten.", t_out + 2.1, y=276, color=CORAL, fs=14),
)

# ---------- 16 not your coins ----------
t_could, t_reject, t_sign, t_undo, t_keep = (T(16, "Nodes still", 2.6), T(16, "invalid payments", 4.4),
                                                    T(16, "cannot sign", 6.0), T(16, "undo their own", 8.6), T(16, "keep the bike", 11.0))
figs["OwnCoins"] = both(
    g("fade", 0.3, rect(8, 12, 344, 112, P, 12, MID) + txt(22, 36, "spend Alice's coins?", 14, LW, "start", weight=600)
      + "".join(coin(280 + 20 * i, 32, 9) for i in range(3))),
    g("up", t_could, g("fade", t_could, pill(22, 50, 200, 30, "Alice pays Mallory", P, CORAL, CORAL, 14, True))),
    g("fade", t_reject, g("shake", t_reject, txt(290, 71, "\u2717 rejected", 14, CORAL, weight=600))),
    g("fade", t_sign, txt(22, 108, "no signature from Alice's key", 13, MUT, "start")),
    g("fade", t_undo - 0.4, rect(8, 136, 344, 110, P, 12, MID) + txt(22, 160, "undo Mallory's own payment?", 14, LW, "start", weight=600)),
    g("fade", t_undo - 0.2, swap(t_undo + 0.5, txt(22, 196, TX2[0], 14, LW, "start", True), txt(22, 196, FORGED, 14, CORAL, "start", True, 600))),
    g("fade", t_undo + 1.0, txt(22, 228, "signed by Mallory, so valid", 13, CORAL, "start", weight=600)),
    g("pop", t_keep, bike(302, 202, CORAL)),
    cap("Rewrite history, yes. Sign as you, no.", t_keep + 0.5, y=276, fs=14),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
