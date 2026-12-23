"""Generate the bc-pbs short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-pbs/figures.py src/components/shorts/figures/bc-pbs
Every number comes from sims/ (the helper module _pbs, and the .out files that scripts/lang/check.py
compares with real runs). Animation timings come from the narration's word timings in
public/shorts/bc-pbs/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-pbs"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
from _pbs import BODY, BUILDERS, LOCAL_VALUE, auction, commitment, short  # noqa: E402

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
def read(name, pattern):
    text = open(os.path.join(HERE, "sims", name)).read()
    return re.search(pattern, text).groups()


HON_P, HON_A = read("order.out", r"arrival order: Mallory (\d+) ETH, Alice (\d+) coins")
SAN_P, SAN_A = read("order.out", r"sandwich order: Mallory (\d+) ETH, Alice (\d+) coins")
WINNER, VALUE, BID = auction()
OPEN_V2 = read("steal.out", r"block shown first: V2 (\d+)")[0]
SILENT_PAID = read("epbs.out", r"silent builder, timely block: proposer paid (\d+)")[0]
SIGNED = short(commitment(BODY))
CHANGED = short(commitment([BODY[0], "tx 2 by Mallory", BODY[2]]))
assert CHANGED == short(read("commit.out", r"changed 0x(\w{4})")[0] + read("commit.out", r"changed 0x\w{4}…(\w{4})")[0])
SIGNS = read("steal.out", r"takes (\d+) signatures")[0]


# ---------- helpers ----------
def a(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def g(inner, cls="", d=0.0):
    return f"<g{a(cls, d)}>{inner}</g>"


def move(inner, d, dx=0, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=0.0, w=None, font=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    weight = f' font-weight="{w}"' if w else ""
    c = " ".join(x for x in (cls, font) if x)
    st = f' style="--d:{d:.2f}s"' if cls else ""
    cl = f' class="{c}"' if c else ""
    return f'<text{cl}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{weight} fill="{fill}">{s}</text>'


def rect(x, y, w, h, fill=P, rx=8, stroke=None, sw=2, dash=None, cls="", d=0.0):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect{a(cls, d)} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}{ds}/>'


def circle(x, y, r, fill, cls="", d=0.0, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle{a(cls, d)} cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def path(dpath, stroke, sw=2.5, fill="none", cls="", d=0.0, dash=None):
    pl = ' pathLength="1"' if cls == "draw" else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a(cls, d)}{pl} d="{dpath}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{ds}/>'


def lock(x, y, color=LIME, ink=G, s=1.0):
    """A closed padlock centred on (x, y)."""
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})">'
            f'<path d="M-7 -3 V-8 a7 7 0 0 1 14 0 V-3" fill="none" stroke="{color}" stroke-width="3.5"/>'
            f'<rect x="-11" y="-4" width="22" height="17" rx="4" fill="{color}"/>'
            f'<circle cx="0" cy="3" r="2.6" fill="{ink}"/><rect x="-1.2" y="3" width="2.4" height="6" fill="{ink}"/></g>')


def chip(x, y, w, h, label, fill=LW, ink=G, fs=13, rx=6):
    return rect(x, y, w, h, fill, rx=rx) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, w=600)


def person(x, y, name, fill=LW, r=20, label=True):
    out = circle(x, y, r, fill) + txt(x, y + 5, name, 14, INK if fill == CORAL else G, w=700)
    return out


def caption(s, d, color=LIME, y=282, fs=15):
    return txt(180, y, s, fs, color, cls="fade", d=d, w=600)


def tick(x, y, color=LIME, s=1.0):
    return path(f"M{x - 7 * s:g} {y:g} l{5 * s:g} {5 * s:g} l{9 * s:g} {-10 * s:g}", color, 3.5)


def cross(x, y, color=CORAL, s=6):
    return path(f"M{x - s} {y - s} l{2 * s} {2 * s} M{x + s} {y - s} l{-2 * s} {2 * s}", color, 3.5)


def arrow(x1, y1, x2, y2, color=LW, d=0.0, sw=2.5, cls="draw"):
    """A straight arrow: the line draws, then the head pops."""
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 9 * math.cos(ang - 0.5), y2 - 9 * math.sin(ang - 0.5)
    hx2, hy2 = x2 - 9 * math.cos(ang + 0.5), y2 - 9 * math.sin(ang + 0.5)
    return (path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, sw, cls=cls, d=d)
            + g(path(f"M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}", color, sw), "fade", d + 0.55))


figs = {}

# ---------- cover ----------
s = []
s.append(txt(180, 34, "one slot, one block", 16, LIME, cls="fade", d=0.2, font="h"))
for i, (name, (value, bid)) in enumerate(sorted(BUILDERS.items())):
    y = 64 + i * 66
    hot = name == WINNER
    body = rect(226, y, 116, 52, LW if hot else P, rx=10, stroke=LIME if hot else MUT)
    body += lock(248, y + 24, color=G if hot else MUT, ink=LW if hot else P)
    body += txt(303, y + 22, "builder " + name[1], 12, G if hot else MUT)
    body += txt(303, y + 42, f"bids {bid}", 17, G if hot else LW, w=700)
    s.append(g(body, "slide2", 0.3 + i * 0.25))
s.append(g(person(62, 156, "V2", LIME, 34) + txt(62, 214, "proposer", 13, LW), "pop", 0.4))
s.append(arrow(220, 222, 108, 176, LIME, 1.4, 3.5))
s.append(g(chip(102, 112, 104, 32, "header + bid", LW, G, 13), "pop", 1.9))
s.append(caption("the best bid wins the slot", 2.3, y=280))
figs["Cover"] = "\n".join(s)

# ---------- card 2: a richer block, from a stranger ----------
C = 2
d_slot = T(C, "Validator V2", 0.2)
d_own = T(C, "fill the block itself", 1.6)
d_str = T(C, "A stranger", 4.0)
d_see = T(C, "sees inside", 7.0)
d_copy = T(C, "copy the trades", 8.0)
d_how = T(C, "How can", 10.0)
s = []
s.append(g(person(58, 76, "V2", LIME, 30) + txt(58, 128, "has the slot", 13, LW), "pop", d_slot))
own = rect(16, 160, 130, 78, P, rx=10, stroke=MUT) + txt(81, 186, "own block", 13, MUT) + txt(81, 218, f"{LOCAL_VALUE} ETH", 22, LW, w=700)
s.append(g(own, "up", d_own))
box = rect(214, 120, 130, 118, LW, rx=12) + txt(279, 144, "builder's block", 13, G, w=600) + lock(279, 178, color=G, ink=LW, s=1.4) + txt(279, 224, f"pays V2 {BID} ETH", 15, G, w=700)
s.append(g(box, "slide2", d_str))
eye = path("M235 90 Q279 60 323 90 Q279 120 235 90 Z", CORAL, 3) + circle(279, 90, 11, CORAL) + circle(279, 90, 4, INK)
s.append(g(eye, "pop", d_see))
s.append(arrow(214, 166, 96, 108, CORAL, d_copy, 3.5))
s.append(g(txt(150, 100, "copy?", 16, CORAL, w=700), "pop", d_copy + 0.4))
s.append(caption("how can they trade?", d_how))
s.append(txt(344, 18, "example numbers", 12, MUT, "end"))
figs["RicherBlock"] = "\n".join(s)

# ---------- card 4: whoever orders the block ----------
C = 4
d_three = T(C, "Three transactions", 0.3)
d_first = T(C, "With Alice first", 4.0)
d_nothing = T(C, "nothing", 5.6)
d_put = T(C, "Put Alice between", 7.0)
d_prof = T(C, "thirty six", 9.5)
d_mev = T(C, "The money", 11.0)
XS = [20, 130, 240]


def tx_chip(x, y, who, what, fill):
    ink = INK if fill == CORAL else G
    return rect(x, y, 100, 44, fill, rx=8) + txt(x + 50, y + 19, who, 13, ink, w=700) + txt(x + 50, y + 36, what, 13, ink)


s = [txt(180, 20, "same three transactions", 13, MUT, cls="fade", d=d_three)]
for i, (who, what, fill) in enumerate([("Alice", "buys", LW), ("Mallory", "buys", CORAL), ("Mallory", "sells", CORAL)]):
    s.append(g(tx_chip(XS[i], 32, who, what, fill), "pop", d_three + 0.2 * i))
s.append(g(txt(20, 108, "Alice first", 14, LW, "start", w=600) + txt(340, 108, f"Alice gets {HON_A} coins", 13, MUT, "end"), "fade", d_first))
s.append(g(g(txt(180, 178, f"Mallory makes {HON_P}", 18, LW, w=700)), "fade", d_nothing))
s.append(g(path("M20 116 H340", MID, 2), "fade", d_first))
for i, (who, what, fill) in enumerate([("Alice", "buys", LW), ("Mallory", "buys", CORAL), ("Mallory", "sells", CORAL)]):
    s.append(g(tx_chip(XS[i], 114, who, what, fill), "up", d_first + 0.15 * i))
s.append(g(txt(20, 205, "Alice in between", 14, LW, "start", w=600) + txt(340, 205, f"Alice gets {SAN_A} coins", 13, CORAL, "end"), "fade", d_put))
# the second row starts in the first row's order, then the two front chips trade places
s.append(g(move(tx_chip(XS[0], 214, "Mallory", "buys", CORAL), d_put + 0.7, dx=110), "fade", d_put))
s.append(g(move(tx_chip(XS[1], 214, "Alice", "buys", LW), d_put + 0.7, dx=-110), "fade", d_put))
s.append(g(tx_chip(XS[2], 214, "Mallory", "sells", CORAL), "fade", d_put))
s.append(g(txt(180, 278, f"Mallory makes +{SAN_P} ETH", 19, CORAL, w=700), "pop", d_prof))
s.append(g(rect(258, 3, 84, 24, LIME, rx=12) + txt(300, 20, "MEV", 14, G, w=700), "pop", d_mev))
figs["OrderPays"] = "\n".join(s)

# ---------- card 5: specialists build ----------
C = 5
d_search = T(C, "Searchers look", 1.5)
d_bundle = T(C, "bundle their", 3.0)
d_build = T(C, "Builders collect", 4.5)
d_most = T(C, "most valuable", 7.0)
d_home = T(C, "A validator", 9.0)
s = [rect(10, 14, 168, 96, P, rx=12, stroke=MID), txt(94, 34, "waiting transactions", 12, MUT)]
dots = [(24, 46), (74, 46), (124, 46), (24, 76), (74, 76), (124, 76)]
for i, (x, y) in enumerate(dots):
    s.append(g(chip(x, y, 40, 22, "tx", LW, G, 12), "pop", 0.3 + 0.1 * i))
s.append(g(person(232, 62, "S", MUT, 22) + txt(232, 102, "searcher", 13, LW), "pop", d_search))
bundle = rect(262, 40, 84, 44, "none", rx=8, stroke=LIME, dash="5 4") + chip(268, 50, 34, 24, "tx", LIME, G, 12) + chip(306, 50, 34, 24, "tx", LIME, G, 12) + txt(304, 102, "bundle", 13, LIME)
s.append(g(bundle, "pop", d_bundle))
s.append(txt(68, 146, "builder", 14, LW, w=600, cls="fade", d=d_build))
s.append(rect(14, 156, 108, 108, P, rx=10, stroke=MUT, cls="fade", d=d_build))
s.append(g(move(chip(22, 164, 44, 26, "tx", LIME, G, 12) + chip(70, 164, 44, 26, "tx", LIME, G, 12), d_build + 0.3, dx=240, dy=-112), "fade", d_build + 0.3))
s.append(g(move(chip(22, 198, 92, 26, "tx", LW, G, 12), d_build + 1.0, dx=24, dy=-152), "fade", d_build + 1.0))
s.append(g(move(chip(22, 232, 92, 26, "tx", LW, G, 12), d_build + 1.5, dx=74, dy=-156), "fade", d_build + 1.5))
s.append(g(txt(210, 196, "block worth", 13, MUT) + txt(210, 226, f"{VALUE} ETH", 26, LIME, w=700), "pop", d_most))
s.append(g(person(310, 190, "V2", LW, 22) + txt(310, 232, "at home", 13, LW) + txt(310, 248, "just picks", 13, MUT), "up", d_home))
s.append(caption("building becomes a trade of its own", d_most + 0.6, fs=14))
figs["Builders"] = "\n".join(s)

# ---------- card 6: the auction ----------
C = 6
d_offer = T(C, "Each builder offers", 0.3)
d_keep = T(C, "keeps whatever", 3.0)
d_high = T(C, "highest offer", 5.0)
d_alone = T(C, "three ether alone", 7.0)
d_best = T(C, "best bid", 8.5)
d_pbs = T(C, "proposer builder separation", 10.5)
BASE, UNIT = 222, 17
s = [path(f"M14 {BASE} H346", MUT, 2)]
for i, (name, (value, bid)) in enumerate(sorted(BUILDERS.items())):
    x = 24 + i * 78
    hot = name == WINNER
    bar = rect(x, BASE - bid * UNIT, 56, bid * UNIT, LW, rx=6) + txt(x + 28, BASE - bid * UNIT + 24, str(bid), 19, G, w=700)
    s.append(g(bar, "up", d_offer + 0.35 * i))
    keep = rect(x, BASE - value * UNIT, 56, (value - bid) * UNIT - 2, "none", rx=5, stroke=MUT, dash="4 4")
    keep += txt(x + 28, BASE - value * UNIT + (value - bid) * UNIT / 2 + 4, f"keeps {value - bid}", 12, MUT)
    s.append(g(keep, "fade", d_keep + 0.15 * i))
    s.append(txt(x + 28, BASE + 18, "builder " + name[1], 12, LW, cls="fade", d=d_offer + 0.35 * i))
    if hot:
        s.append(g(rect(x - 3, BASE - bid * UNIT - 3, 62, bid * UNIT + 3, "none", rx=8, stroke=LIME, sw=5) + tick(x + 28, BASE - 40, G, 1.3), "pop", max(d_high, d_best)))
own = rect(276, BASE - LOCAL_VALUE * UNIT, 62, LOCAL_VALUE * UNIT, MID, rx=6, stroke=MUT, dash="5 4") + txt(307, BASE - LOCAL_VALUE * UNIT + 30, str(LOCAL_VALUE), 19, LW, w=700)
s.append(g(own + txt(307, BASE + 18, "V2 alone", 12, MUT), "up", d_alone))
s.append(g(rect(30, 254, 300, 34, P, rx=10, stroke=LIME) + txt(180, 276, "PBS: one builds, one proposes", 15, LIME, w=700), "pop", d_pbs))
s.append(txt(344, 14, "example numbers", 12, MUT, "end"))
figs["Auction"] = "\n".join(s)

# ---------- card 7: show the block, it gets copied ----------
C = 7
d_open = T(C, "open the winning block", 1.0)
d_copy = T(C, "copies the trades", 3.0)
d_sign = T(C, "signs that one", 5.0)
d_all = T(C, "collects all", 6.5)
d_zero = T(C, "gets nothing", 8.0)
d_never = T(C, "No builder", 9.5)
s = []
s.append(txt(85, 30, "builder's block", 14, LW, w=600))
s.append(rect(20, 68, 130, 140, P, rx=10, stroke=LW))
s.append(g(rect(20, 44, 130, 24, LW, rx=6) + lock(85, 55, color=G, ink=LW, s=0.7), "out", d_open))
s.append(g(path("M62 52 Q85 34 108 52 Q85 70 62 52 Z", CORAL, 3) + circle(85, 52, 6, CORAL), "pop", d_open))
s.append(txt(275, 30, "V2's own block", 14, LW, w=600, cls="fade", d=d_copy))
s.append(rect(210, 68, 130, 140, P, rx=10, stroke=CORAL, cls="fade", d=d_copy))
for i, label in enumerate(["trade 1", "trade 2", "trade 3"]):
    y = 80 + i * 42
    s.append(chip(32, y, 106, 32, label, MID, MUT, 13))
    s.append(g(move(chip(222, y, 106, 32, label, LIME, G, 13), d_copy + 0.25 * i, dx=-190), "fade", d_copy + 0.25 * i))
s.append(g(g(circle(322, 196, 24, CORAL) + txt(322, 193, "V2", 13, INK, w=700) + txt(322, 207, "signs", 12, INK), "pop", d_sign)))
s.append(g(txt(275, 246, f"V2 gets {OPEN_V2}", 20, CORAL, w=700), "pop", d_all))
s.append(g(txt(85, 246, "builder gets 0", 18, CORAL, w=700), "pop", d_zero))
s.append(caption("no builder sends a block again", d_never, CORAL))
figs["Copied"] = "\n".join(s)

# ---------- card 8: the envelope ----------
C = 8
d_header = T(C, "only a header", 1.0)
d_print = T(C, "fingerprint", 2.5)
d_bid = T(C, "plus the bid", 3.8)
d_seal = T(C, "stay sealed", 5.5)
d_signs = T(C, "V2 signs", 8.0)
d_change = T(C, "Change even one", 10.0)
d_match = T(C, "would not match", 12.0)
s = [txt(80, 22, "body: transactions", 13, MUT, cls="fade", d=0.2)]
s.append(rect(14, 32, 132, 138, P, rx=10, stroke=MID))
for i, label in enumerate(BODY):
    y = 42 + i * 42
    if i == 1:
        s.append(g(chip(24, y, 112, 32, label, LW, G, 13), "out", d_change))
        s.append(g(chip(24, y, 112, 32, "tx 2 by Mallory", CORAL, INK, 12), "fade", d_change + 0.2))
    else:
        s.append(g(chip(24, y, 112, 32, label, LW, G, 13), "pop", 0.3 + 0.15 * i))
s.append(g(g(rect(14, 32, 132, 138, MID, rx=10) + lock(80, 96, color=LIME, ink=MID, s=2) + txt(80, 146, "sealed", 14, LIME, w=700), "out", d_change - 0.3), "fade", d_seal))
s.append(arrow(150, 100, 194, 100, LW, d_print))
s.append(txt(172, 86, "hash", 12, MUT, cls="fade", d=d_print))
head = rect(198, 32, 148, 138, LW, rx=12) + txt(272, 56, "header", 15, G, w=700)
s.append(g(head, "up", d_header))
s.append(g(txt(272, 88, SIGNED, 14, G, w=700, font="code") + txt(272, 72, "fingerprint", 12, "#0f5a4d"), "fade", d_print + 0.4))
s.append(g(txt(272, 118, f"bid: {BID} ETH", 17, G, w=700), "fade", d_bid))
s.append(g(rect(216, 130, 112, 30, LIME, rx=15, stroke=G) + txt(272, 150, "signed: V2", 14, G, w=700), "pop", d_signs))
new = txt(80, 196, "new fingerprint", 12, MUT) + txt(80, 218, CHANGED, 15, CORAL, w=700, font="code")
s.append(g(new, "up", d_change + 0.5))
s.append(g(txt(272, 196, "signed one", 12, MUT) + txt(272, 218, SIGNED, 15, LIME, w=700, font="code"), "fade", d_match - 0.4))
s.append(g(circle(175, 212, 18, CORAL) + cross(175, 212, INK, 7), "pop", d_match))
s.append(caption("toy hash of a toy block", d_change + 0.8, MUT, y=252, fs=13))
s.append(caption("the header names one exact body", d_match + 0.3))
figs["Envelope"] = "\n".join(s)

# ---------- card 9: the relay ----------
C = 9
d_relay = T(C, "A relay", 1.5)
d_check = T(C, "checks each", 3.0)
d_pass = T(C, "passes only", 4.5)
d_leak = T(C, "not to leak", 7.0)
d_real = T(C, "is real and pays", 9.0)
d_boost = T(C, "MEVBoost", 11.0)
d_claim = T(C, "dishonest relay", 13.0)
s = []
for i in range(3):
    x = 34 + i * 108
    s.append(g(chip(x, 8, 76, 30, f"builder {i + 1}", LW, G, 13), "pop", 0.2 + 0.2 * i))
    s.append(g(move(rect(x + 20, 96, 36, 28, LIME, rx=5) + lock(x + 38, 109, color=G, ink=LIME, s=0.55), d_relay + 0.3 + 0.15 * i, dy=-58), "fade", d_relay + 0.3 + 0.15 * i))
s.insert(0, g(rect(24, 68, 312, 68, P, rx=14, stroke=LIME), "fade", d_relay))
s.append(txt(180, 86, "relay", 14, LIME, w=700, cls="fade", d=d_relay))
for i in range(3):
    x = 34 + i * 108
    s.append(g(tick(x + 70, 108), "pop", d_check + 0.2 * i))
s.append(arrow(180, 138, 180, 176, LW, d_pass, 3))
s.append(g(chip(194, 144, 112, 26, "header + bid", LW, G, 12), "fade", d_pass + 0.3))
s.append(g(person(180, 202, "V2", LIME, 22), "pop", d_pass + 0.5))
left = rect(10, 160, 130, 62, P, rx=10, stroke=MID) + txt(75, 182, "builders trust:", 12, MUT) + txt(75, 204, "no leaking", 14, LW, w=600)
s.append(g(left, "up", d_leak))
right = rect(220, 176, 130, 62, P, rx=10, stroke=MID) + txt(285, 198, "proposer trusts:", 12, MUT) + txt(285, 220, "real, and pays", 14, LW, w=600)
s.append(g(right, "up", d_real))
s.append(g(txt(180, 254, "MEV-Boost", 16, LIME, w=700, font="h"), "pop", d_boost))
s.append(caption("the bid is a claim to be trusted", d_claim, CORAL, y=282))
figs["Relay"] = "\n".join(s)

# ---------- card 10: one slot, message by message ----------
C = 10
d_send = T(C, "Builders send", 0.5)
d_ask = T(C, "asks every relay", 3.5)
d_high = T(C, "picks the highest", 5.0)
d_sign = T(C, "V2 signs", 6.5)
d_chk = T(C, "checks the signature", 8.5)
d_pub = T(C, "publishes", 10.0)
d_none = T(C, "If no offer", 12.0)
LX = [42, 134, 232, 320]
NAMES = ["builders", "relay", "V2", "network"]
s = []
for x, n in zip(LX, NAMES):
    s.append(chip(x - 38, 10, 76, 28, n, LIME if n == "V2" else LW, G, 13))
    s.append(path(f"M{x} 40 V236", MID, 2, dash="4 5"))


def msg(i_from, i_to, y, label, d, color=LW, lx=None):
    x1, x2 = LX[i_from], LX[i_to]
    out = arrow(x1 + (4 if x2 > x1 else -4), y, x2 + (-4 if x2 > x1 else 4), y, color, d, 2.5)
    out += txt(lx if lx is not None else (x1 + x2) / 2, y - 7, label, 13, color, cls="fade", d=d + 0.2, w=600)
    return out


s.append(msg(0, 1, 68, "blocks + bids", d_send))
s.append(msg(2, 1, 100, "best offer?", d_ask, MUT))
s.append(msg(1, 2, 132, "header + bid", max(d_high, d_ask + 0.6), LIME))
s.append(msg(2, 1, 164, "signature", d_sign, LIME))
s.append(g(circle(LX[1], 182, 12, G, stroke=LIME) + tick(LX[1], 182, LIME, 0.9), "pop", d_chk))
s.append(msg(1, 3, 214, "full block", d_pub, LW, lx=258))
s.append(g(rect(150, 244, 200, 40, P, rx=10, stroke=MUT, dash="5 4") + txt(250, 262, "no offer in time?", 12, MUT) + txt(250, 278, "V2 builds its own", 13, LW, w=600), "up", d_none))
s.append(g(txt(72, 262, "V2 never gets", 13, MUT) + txt(72, 278, "the body first", 13, MUT), "fade", d_pub + 1.0))
figs["OneSlot"] = "\n".join(s)

# ---------- card 11: no second choice ----------
C = 11
d_before = T(C, "Before signing", 0.5)
d_after = T(C, "After signing", 3.5)
d_second = T(C, "A second block", 6.0)
d_slash = T(C, "slashed", 8.5)
d_steal = T(C, "signing twice", 11.0)
d_race = T(C, "racing", 12.5)
s = [path("M20 62 H340", MUT, 4)]
s.append(g(circle(180, 62, 14, LIME) + tick(180, 62, G, 1.0) + txt(180, 28, "V2 signs", 14, LIME, w=700), "pop", 0.3))
s.append(g(rect(20, 82, 140, 52, P, rx=10, stroke=LIME) + txt(90, 104, "before: own block", 13, LW) + txt(90, 124, "allowed", 15, LIME, w=700), "up", d_before))
s.append(g(rect(200, 82, 140, 52, P, rx=10, stroke=CORAL) + txt(270, 104, "after: own block", 13, LW) + txt(270, 124, "never", 15, CORAL, w=700), "up", d_after))
one = rect(20, 152, 140, 56, LW, rx=10) + txt(90, 176, "relay's block", 14, G, w=700) + txt(90, 196, "slot 7, signed V2", 12, G)
two = rect(200, 152, 140, 56, CORAL, rx=10) + txt(270, 176, "second block", 14, INK, w=700) + txt(270, 196, "slot 7, signed V2", 12, INK)
s.append(g(one, "up", d_second))
s.append(g(two, "up", d_second + 0.5))
s.append(g(rect(118, 220, 124, 30, CORAL, rx=15, stroke=G) + txt(180, 240, "slashable", 15, INK, w=700), "pop", d_slash))
s.append(g(txt(180, 266, f"to steal: {SIGNS} signatures, one slot", 13, LW), "fade", d_steal))
s.append(g(txt(180, 286, "and the relay's block is already out", 13, LIME, w=600), "fade", d_race))
figs["NoSecond"] = "\n".join(s)

# ---------- card 12: April 2023 ----------
C = 12
d_hand = T(C, "handed over", 1.0)
d_broken = T(C, "signed a broken", 6.0)
d_got = T(C, "got the transactions", 8.0)
d_own = T(C, "built its own", 10.0)
d_money = T(C, "twenty million", 11.5)
d_fix = T(C, "Relays were patched", 14.0)
s = []
s.append(chip(118, 6, 124, 28, "network", LW, G, 13))
s.append(g(chip(10, 112, 96, 46, "one relay", LIME, G, 14), "pop", d_hand))
s.append(g(chip(254, 112, 96, 46, "proposer", CORAL, INK, 14), "pop", d_hand + 0.3))
s.append(arrow(252, 122, 110, 122, CORAL, d_broken, 2.5))
s.append(txt(180, 112, "signed, but broken", 12, CORAL, cls="fade", d=d_broken + 0.2, w=600))
s.append(arrow(72, 110, 136, 40, MUT, d_broken + 0.9))
s.append(g(circle(98, 70, 13, CORAL) + cross(98, 70, INK, 5), "pop", d_broken + 1.5))
s.append(txt(46, 66, "rejected", 12, CORAL, cls="fade", d=d_broken + 1.5))
body = chip(214, 170, 44, 26, "tx", LW, G, 12) + chip(262, 170, 44, 26, "tx", LW, G, 12) + chip(310, 170, 34, 26, "tx", LW, G, 12)
s.append(arrow(110, 150, 250, 150, LW, d_got - 0.4))
s.append(txt(150, 170, "body sent anyway", 13, LW, cls="fade", d=d_got))
s.append(g(move(body, d_got, dx=-190), "fade", d_got))
s.append(arrow(312, 110, 236, 40, CORAL, d_own, 3))
s.append(txt(306, 66, "own block", 13, CORAL, cls="fade", d=d_own + 0.3, w=700))
s.append(g(txt(180, 222, "about $20M taken from sandwich bots", 14, CORAL, w=700), "pop", d_money))
s.append(g(rect(28, 240, 304, 44, P, rx=10, stroke=LIME) + lock(52, 262, color=LIME, ink=P, s=0.9) + txt(192, 259, "patched relays: if publishing", 13, LW) + txt(192, 277, "fails, hand over nothing", 14, LIME, w=700), "up", d_fix))
figs["AprilLeak"] = "\n".join(s)

# ---------- card 13: left out ----------
C = 13
d_few = T(C, "few builders make", 0.5)
d_skip = T(C, "all skip", 4.0)
d_carol = T(C, "Carols payment", 5.0)
d_stop = T(C, "does not stop", 7.0)
d_wait = T(C, "Carol has to wait", 9.0)
s = [txt(180, 22, "eight slots, a picture not data", 13, MUT, cls="fade", d=0.2)]
kinds = "AABABACA"
for i, k in enumerate(kinds):
    x = 16 + (i % 4) * 84
    y = 36 + (i // 4) * 62
    fill = {"A": LW, "B": MUT, "C": LIME}[k]
    label = {"A": "big", "B": "big", "C": "other"}[k]
    if k == "C":
        cell = rect(x, y, 74, 46, P, rx=8, stroke=LIME, dash="5 4")
        s.append(g(cell + txt(x + 37, y + 28, "?", 18, LIME, w=700), "out", d_wait))
        s.append(g(rect(x, y, 74, 46, LIME, rx=8) + txt(x + 37, y + 15, "willing", 12, G, w=600), "fade", d_wait))
    else:
        s.append(g(rect(x, y, 74, 46, fill, rx=8) + txt(x + 37, y + 28, "big " + ("1" if k == "A" else "2"), 13, G, w=600), "pop", d_few + 0.12 * i))
        s.append(g(circle(x + 66, y + 4, 9, CORAL) + cross(x + 66, y + 4, INK, 3.5), "pop", d_skip + 0.12 * i))
s.append(g(person(60, 202, "C", LIME, 22) + txt(60, 244, "Carol", 13, LW), "pop", d_carol))
s.append(g(g(chip(100, 188, 96, 30, "payment", LW, G, 13), "fade", d_carol + 0.3), "out", d_wait + 0.9))
s.append(g(move(chip(193, 119, 56, 21, "Carol", LW, G, 12), d_wait + 0.9, dx=-93, dy=71), "fade", d_wait + 0.9))
s.append(g(txt(232, 210, "PBS alone does not", 14, CORAL, w=600) + txt(232, 230, "stop censorship", 14, CORAL, w=600), "fade", d_stop))
s.append(caption("Carol waits for a willing builder", d_wait + 1.2, LW))
figs["LeftOut"] = "\n".join(s)

# ---------- card 14: inclusion lists ----------
C = 14
d_comm = T(C, "small committee", 0.5)
d_list = T(C, "publish a list", 2.5)
d_must = T(C, "must include them", 4.5)
d_full = T(C, "unless", 5.8)
d_refuse = T(C, "would refuse", 8.0)
d_prop = T(C, "At the time", 10.0)
d_dec = T(C, "declined", 12.5)
s = [txt(180, 20, "committee", 13, MUT, cls="fade", d=d_comm)]
for i in range(5):
    x = 76 + i * 52
    s.append(g(person(x, 44, f"V{i + 4}", MUT, 17), "pop", d_comm + 0.12 * i))
    s.append(g(rect(x - 20, 70, 40, 34, LW, rx=4) + txt(x, 85, "list", 12, G) + txt(x, 99, "Carol", 12, G, w=700), "up", d_list + 0.15 * i))
# a block with room that skips Carol is refused, then one that includes her is accepted
s.append(g(txt(90, 130, "block without Carol", 13, LW), "fade", d_must))
s.append(g(rect(20, 140, 140, 70, P, rx=10, stroke=CORAL) + chip(30, 150, 56, 24, "tx", MUT, G, 12) + chip(94, 150, 56, 24, "tx", MUT, G, 12) + rect(30, 178, 120, 24, "none", rx=5, stroke=MUT, dash="4 4") + txt(90, 195, "room left", 12, MUT), "up", d_must))
s.append(g(circle(160, 140, 15, CORAL) + cross(160, 140, INK, 6), "pop", d_refuse))
s.append(g(txt(270, 130, "block with Carol", 13, LW), "fade", d_refuse + 0.6))
s.append(g(rect(200, 140, 140, 70, P, rx=10, stroke=LIME) + chip(210, 150, 56, 24, "tx", MUT, G, 12) + chip(274, 150, 56, 24, "tx", MUT, G, 12) + chip(210, 178, 120, 24, "Carol", LIME, G, 13), "up", d_refuse + 0.6))
s.append(g(circle(340, 140, 15, LIME) + tick(340, 140, G, 1.0), "pop", d_refuse + 1.2))
s.append(txt(180, 230, "a full block or an invalid payment may miss out", 12, MUT, cls="fade", d=d_full))
s.append(g(rect(36, 242, 288, 44, P, rx=10, stroke=CORAL) + txt(180, 260, "a proposal: EIP-7805", 13, LW, cls="fade", d=d_prop) + txt(180, 278, "declined for Hegotá, 10 Dec 2026", 13, CORAL, cls="fade", d=d_dec, w=700), "fade", d_prop))
figs["Inclusion"] = "\n".join(s)

# ---------- card 15: the chain holds the envelope ----------
C = 15
d_rules = T(C, "own rules", 1.5)
d_dep = T(C, "lock a deposit", 3.0)
d_bid = T(C, "signed bid", 5.0)
d_rev = T(C, "reveals", 7.0)
d_com = T(C, "committee checks", 8.5)
d_norelay = T(C, "No relay", 10.5)
d_status = T(C, "At the time", 12.5)
s = []
s.append(g(rect(8, 10, 344, 26, P, rx=13, stroke=LIME) + txt(180, 28, "EIP-7732: inside the protocol", 13, LIME, w=700), "fade", d_rules))


def step(y, n, label, d):
    return g(circle(28, y + 17, 13, LIME) + txt(28, y + 22, n, 14, G, w=700) + txt(52, y + 22, label, 14, LW, "start", w=600), "up", d)


s.append(step(50, "1", "builder locks a deposit", d_dep))
s.append(g(rect(280, 50, 60, 34, LW, rx=8) + lock(310, 66, color=G, ink=LW, s=0.9), "pop", d_dep + 0.4))
s.append(step(96, "2", "signed bid in the block", d_bid))
s.append(g(rect(268, 96, 72, 34, LIME, rx=6) + txt(304, 118, f"bid {BID}", 14, G, w=700), "slide2", d_bid + 0.3))
s.append(step(142, "3", "builder reveals txs", d_rev))
s.append(g(g(chip(226, 146, 34, 26, "tx", LW, G, 12) + chip(264, 146, 34, 26, "tx", LW, G, 12) + chip(302, 146, 34, 26, "tx", LW, G, 12), "drop", d_rev + 0.4), "fade", d_rev + 0.4))
s.append(step(188, "4", "committee: on time?", d_com))
for i in range(3):
    s.append(g(circle(258 + i * 34, 205, 13, MID, stroke=LIME) + tick(258 + i * 34, 205, LIME, 0.8), "pop", d_com + 0.4 + 0.2 * i))
relay = rect(24, 232, 120, 32, P, rx=8, stroke=MUT, dash="5 4") + txt(84, 253, "relay", 14, MUT)
s.append(g(relay, "fade", d_norelay - 0.4))
s.append(path("M30 260 L138 236", CORAL, 3.5, cls="draw", d=d_norelay + 0.3))
s.append(g(txt(250, 253, "not needed here", 13, LIME, w=600), "fade", d_norelay + 0.5))
s.append(caption("testnets now, not yet mainnet", d_status, CORAL, y=286, fs=14))
figs["ChainHolds"] = "\n".join(s)

# ---------- card 16: the silent builder ----------
C = 16
d_hide = T(C, "not to reveal", 1.0)
d_empty = T(C, "no transactions", 3.5)
d_time = T(C, "arrived in time", 5.5)
d_paid = T(C, "still paid", 7.5)
d_wait = T(C, "users still wait", 10.0)
s = []
s.append(g(person(58, 66, "B3", LW, 26) + txt(58, 112, "builder", 13, LW), "pop", 0.3))
s.append(g(rect(94, 36, 96, 34, P, rx=17, stroke=CORAL) + txt(142, 58, "silent", 15, CORAL, w=700), "pop", d_hide))
s.append(rect(188, 92, 156, 116, P, rx=12, stroke=LW) + txt(266, 114, "the slot's block", 13, LW, w=600))
s.append(chip(204, 124, 124, 26, f"bid {BID}, signed", LIME, G, 13))
s.append(g(rect(204, 158, 124, 40, "none", rx=8, stroke=CORAL, dash="5 4") + txt(266, 183, "empty", 15, CORAL, w=700), "fade", d_empty))
s.append(g(txt(266, 228, "on time, enough votes", 13, LIME, w=600), "fade", d_time))
s.append(g(person(58, 184, "V2", LIME, 26) + txt(58, 230, "proposer", 13, LW), "pop", d_time))
s.append(g(move(chip(96, 166, 82, 30, f"{SILENT_PAID} ETH", LW, G, 15), d_paid, dx=-50, dy=-102), "fade", d_paid))
s.append(g(txt(137, 216, "paid from the", 12, MUT) + txt(137, 232, "deposit", 12, MUT), "fade", d_paid + 0.6))
s.append(caption("proposer paid, users still wait", d_wait, CORAL, y=270))
figs["SilentBuilder"] = "\n".join(s)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures; timings from", "manifest" if CARDS else "placeholders")
