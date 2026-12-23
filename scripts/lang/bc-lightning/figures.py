"""Generate the bc-lightning short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-lightning/figures.py src/components/shorts/figures/bc-lightning
Every balance, block height and hash comes from sims/*.out, which scripts/lang/check.py compares with
real runs. Animation timings come from the narration's word timings in
public/shorts/bc-lightning/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-lightning"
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
def sim(name):
    out = {}
    for l in open(os.path.join(HERE, "sims", name)).read().split("\n"):
        if l:
            k, _, v = l.partition(" ")
            out[k] = v
    return out


CH, RT = sim("channel.out"), sim("route.out")
pairs = lambda s: [tuple(int(n) for n in p.split(":")) for p in s.split()]
CAP = int(CH["capacity"])
AB, MB = pairs(CH["alice_bob"]), pairs(CH["mallory_bob"])
DELAY, _, HOURS = CH["delay"].split()
CAUGHT_M, CAUGHT_B = [int(x) for x in re.findall(r"\d+", CH["caught"])]
SLEPT_M, SLEPT_B = [int(x) for x in re.findall(r"\d+", CH["asleep"])]
TRUE_M, TRUE_B = [int(x) for x in re.findall(r"\d+", CH["mallory_true_share"])]
REVOKED = CH["revoked_secret"]
RESERVE = int(CH["reserve_percent"])
AMT = int(RT["amount"])
SECRET, HASH = RT["secret"].split()[0], RT["secret"].split()[2]
BEFORE_AB, BEFORE_BC = pairs(RT["before"].replace("ab ", "").replace("bc ", ""))
AFTER_AB, AFTER_BC = pairs(RT["after"].replace("ab ", "").replace("bc ", ""))
NOW, BC_EXP, AB_EXP, GAP = [int(x) for x in re.findall(r"\d+", "now " + RT["now"])]
BOB_LOSS = int(RT["equal_deadlines"].split()[1])
BOB_SIDE = int(RT["next_payment"].split()[2])
assert AB[-1] == BEFORE_AB and (DELAY, HOURS) == ("144", "24") and BOB_SIDE == AFTER_BC[0]
assert (BC_EXP, AB_EXP) == (118, 152) and AB == [(10, 0), (7, 3), (5, 5), (6, 4)] and AFTER_AB == (3, 7)


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="code"' if code else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, 600, code)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, way, color, w=2.5):
    d = dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
             d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]
    return line(d, color, w)


def arrow(path, end, d, color=LW, w=2.5):
    return drawn(path, d, color, w) + g("fade", d + 0.45, head(*end, color, w))


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def person(x, y, name, color=LW, r=19, below=True):
    ink = INK if color == CORAL else G
    out = circle(x, y, r, color) + bold(x, y + 6, name[0], 17, ink)
    if below:
        out += txt(x, y + r + 16, name, 13, LW)
    return out


def coin(x, y, r=9, color=LIME):
    return circle(x, y, r, color, G, 1.5) + circle(x, y, r - 4, "none", G, 1.2)


def padlock(x, y, color=LW, open_=False):
    """Body 26 wide, centred on x, top of the body at y."""
    shackle = f"M{x - 7:g} {y:g} V{y - 8:g} A7 7 0 0 1 {x + 7:g} {y - 8:g} V{y - (6 if open_ else 0):g}"
    return line(shackle, color, 3.5) + rect(x - 13, y, 26, 20, color, 4) + circle(x, y + 9, 3, G)


def paper(x, y, w, h, fill=LW):
    """A sheet with a folded corner."""
    return (f'<path d="M{x:g} {y + 5:g} Q{x:g} {y:g} {x + 5:g} {y:g} H{x + w - 14:g} L{x + w:g} {y + 14:g} V{y + h - 5:g} '
            f'Q{x + w:g} {y + h:g} {x + w - 5:g} {y + h:g} H{x + 5:g} Q{x:g} {y + h:g} {x:g} {y + h - 5:g} Z" fill="{fill}"/>'
            f'<path d="M{x + w - 14:g} {y:g} V{y + 14:g} H{x + w:g}" fill="none" stroke="{G}" stroke-width="1.5" opacity=".5"/>')


def split_paper(x, y, a, b, w=70, h=54, fill=LW, ink=G, fs=16):
    return paper(x, y, w, h, fill) + bold(x + w / 2, y + 34, f"{a} | {b}", fs, ink, code=True)


def block(x, y, w, h, label="", stroke=MUT, ink=MUT):
    out = rect(x, y, w, h, P, 8, stroke)
    if label:
        out += bold(x + w / 2, y + h / 2 + 5, label, 13, ink)
    return out


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    person(46, 74, "Alice"), person(314, 74, "Bob"),
    g("fade", 0.2, rect(78, 52, 204, 46, P, 23, LIME)),
    g("fade", 0.4, arrow("M112 66 H248", (250, 66, "r"), 0.5, LW) + arrow("M248 84 H112", (110, 84, "l"), 0.9, LIME)),
    g("fade", 0.5, bold(180, 36, "payment channel", 14, LIME)),
    "".join(g("pop", 1.0 + 0.2 * i, split_paper(50 + 68 * i, 128, a, b, 64, 48, fs=14)) for i, (a, b) in enumerate(AB)),
    g("fade", 1.9, txt(180, 196, "signed, but never sent", 13, LW)),
    g("fade", 0.3, line("M84 241 H116 M186 241 H218", MID, 4) + block(16, 220, 68, 42) + block(116, 220, 70, 42, "open", LW, LW)
      + block(218, 220, 68, 42)),
    g("fade", 0.3, txt(322, 238, "Bitcoin", 13, MUT) + txt(322, 254, "chain", 13, MUT)),
    cap("Pay off the chain. Settle on it.", 2.2),
])

# ---------- 2 paid, nothing on chain ----------
t_again, t_moment, t_none, t_still, t_sure = (T(2, "again and", 1.4), T(2, "takes a moment", 2.8), T(2, "records none", 4.6),
                                             T(2, "hands over", 6.0), T(2, "so sure", 7.6))
coins2 = []
for i, t in enumerate((0.6, t_again, t_again + 0.6, t_moment)):
    coins2.append(move(t, t + 0.1, -196, 0, coin(278, 58, 10)))
    coins2.append(g("pop", t + 0.7, coin(104 + 50 * i, 132, 10) + bold(104 + 50 * i, 162, "paid", 12, LIME)))
figs["PaidNothing"] = "\n".join([
    person(46, 58, "Alice"), person(314, 58, "Bob"),
    g("fade", 0.3, line("M76 58 H284", MID, 3, True)),
    "".join(coins2),
    g("fade", 0.3, txt(16, 196, "Bitcoin chain", 13, MUT, "start")),
    g("fade", 0.3, line("M82 228 H106 M172 228 H196 M262 228 H286", MID, 4) + block(16, 208, 66, 40) + block(106, 208, 66, 40)
      + block(196, 208, 66, 40) + block(286, 208, 58, 40)),
    g("pop", t_none, pill(196, 176, 148, 26, "0 new payments", P, CORAL, CORAL)),
    g("pop", t_still, rect(304, 122, 30, 30, LW, 5) + line("M334 129 h4 a7 7 0 0 1 0 14 h-4", LW, 3)
      + line("M312 116 q-4 -6 0 -12 M323 116 q-4 -6 0 -12", MUT, 2)),
    cap("Why trust what is not there?", t_sure),
])

# ---------- 4 two locks ----------
t_move, t_both, t_14, t_jar, t_chain = (T(4, "moves ten", 0.6), T(4, "needs both", 2.6), T(4, "two of two", 4.4),
                                       T(4, "like a jar", 7.0), T(4, "goes on", 9.0))
jar = rect(128, 68, 104, 112, P, 26, LW, 3) + rect(146, 52, 68, 18, LW, 5)
slots = [(152 + 19 * (i % 4) + (9.5 if i // 4 == 2 else 0), 162 - 20 * (i // 4)) for i in range(CAP)]
figs["TwoLocks"] = "\n".join([
    person(40, 92, "Alice"), person(320, 92, "Bob"),
    g("fade", 0.2, jar),
    "".join(move(t_move + 0.12 * i, t_move + 0.12 * i + 0.1, 52 - x, 92 - y, coin(x, y)) for i, (x, y) in enumerate(slots)),
    g("fade", t_move + 1.4, bold(180, 98, f"{CAP} coins", 15, LW)),
    g("pop", t_both, padlock(106, 104, LW) + txt(106, 140, "Alice", 12, MUT)),
    g("pop", t_both + 0.4, padlock(254, 104, LIME) + txt(254, 140, "Bob", 12, MUT)),
    g("fade", t_14, txt(180, 28, "2 of 2: both must sign", 15, LIME, weight=600)),
    g("fade", t_chain - 0.3, line("M86 236 H118", MID, 4) + line("M242 236 H274", MID, 4) + block(20, 214, 66, 44) + block(274, 214, 66, 44)),
    g("up", t_chain, g("fade", t_chain, pill(118, 214, 124, 44, "funding tx", P, LIME, LIME, 14))),
    cap("This one goes on the chain.", t_chain + 0.5),
])

# ---------- 5 sign the way out ----------
t_gone, t_alone, t_collect, t_refund, t_back, t_only = (T(5, "vanished now", 0.5), T(5, "Not alone", 2.8), T(5, "collects", 4.6),
                                                       T(5, "a refund", 5.8), T(5, "all ten back", 6.8), T(5, "Only then", 8.6))
figs["ExitFirst"] = "\n".join([
    during(0.4, t_collect - 0.2, rect(130, 56, 100, 104, P, 24, CORAL, 3) + rect(146, 42, 68, 16, CORAL, 5)
           + bold(180, 112, f"{CAP} coins", 15, LW) + padlock(130, 160, LW) + padlock(230, 160, LIME)
           + txt(230, 200, "Bob", 13, MUT) + txt(130, 200, "Alice", 13, MUT)),
    during(t_gone, t_collect - 0.2, cross(230, 170, 14) + bold(230, 222, "gone", 13, CORAL)),
    during(t_alone, t_collect - 0.2, bold(180, 252, "stuck: one signature is not enough", 14, CORAL)),
    g("fade", t_collect, bold(30, 40, "1", 20, LIME) + paper(56, 22, 248, 92)),
    g("fade", t_refund, bold(180, 44, "refund", 16, G) + txt(180, 61, "spends the jar", 13, G)),
    g("fade", t_collect, line("M78 98 H168", G, 1.5) + txt(122, 111, "Alice signs", 12, G) + line("M192 98 H282", G, 1.5)
      + txt(238, 111, "Bob signs", 12, G)),
    g("pop", t_collect + 0.7, tick(268, 90, G, 4, 1.2)),
    g("pop", t_back, bold(180, 81, f"{CAP} to Alice", 13, G, code=True)),
    g("fade", t_only, bold(30, 184, "2", 20, LIME) + person(78, 176, "Alice") + rect(246, 146, 84, 86, P, 20, LW, 3) + rect(262, 134, 52, 14, LW, 4)),
    arrow("M108 180 H232", (236, 180, "r"), t_only + 0.3, LIME, 3),
    g("fade", t_only + 0.5, bold(170, 164, "funding tx", 13, LIME)),
    "".join(move(t_only + 0.8 + 0.1 * i, t_only + 0.9 + 0.1 * i, 78 - (264 + 16 * (i % 4)), 176 - (212 - 18 * (i // 4)),
                 coin(264 + 16 * (i % 4), 212 - 18 * (i // 4), 8)) for i in range(CAP)),
    cap("The exit exists before the entry.", t_only + 1.6),
])

# ---------- 6 signing new splits ----------
t_sign, t_name, t_3, t_5, t_1 = (T(6, "sign a new", 0.8), T(6, "commitment", 3.6), T(6, "pays three", 5.2),
                                 T(6, "two more", 7.0), T(6, "pays one back", 9.0))
cue6 = [t_sign, t_3 + 0.7, t_5 + 0.7, t_1 + 0.7]
UNIT = 32.8


def bar(y, a, b, left="Alice", right="Bob", h=40):
    wa = a * UNIT
    out = rect(16, y, 328, h, LIME, 8)
    if a:
        out += rect(16, y, wa, h, LW, 8)
        if a < CAP:
            out += rect(16 + wa - 8, y, 8, h, LW, 0)
    out += bold(16 + wa / 2 if a else 0, y + h / 2 + 6, str(a), 18, G, code=True) if a else ""
    out += bold(16 + wa + (328 - wa) / 2, y + h / 2 + 6, str(b), 18, G, code=True) if b else ""
    return out


fig6 = [g("fade", 0.2, bold(16, 30, "Alice", 14, LW, "start") + bold(344, 30, "Bob", 14, LIME, "end"))]
for i, (a, b) in enumerate(AB):
    body = bar(42, a, b)
    fig6.append(during(0.3 if i == 0 else cue6[i], cue6[i + 1], body) if i < 3 else g("fade", cue6[i], body))
fig6.append(g("fade", t_name, bold(180, 112, "commitment transactions", 14, LIME)))
for i, (a, b) in enumerate(AB):
    t = cue6[i]
    fig6.append(g("up", t, g("fade", t, split_paper(20 + 82 * i, 128, a, b)
                             + tick(20 + 82 * i + 14, 128 + 12, G, 2.5, 0.8) + tick(20 + 82 * i + 30, 128 + 12, G, 2.5, 0.8))))
fig6 += [
    g("fade", t_sign + 0.8, txt(180, 202, "two ticks: signed by both", 13, MUT)),
    g("fade", t_sign + 0.4, line("M90 240 H124", MID, 4) + block(16, 220, 74, 40, "funding", LW, LW)
      + rect(124, 220, 220, 40, "none", 8, MID, 2, True) + txt(234, 245, "none of these sent", 13, MUT)),
    cap("Instant: only two people update.", t_1 + 1.4),
]
figs["SignedUnsent"] = "\n".join(fig6)

# ---------- 7 old splits ----------
t_mal, t_put, t_p1, t_p2, t_holds, t_signed, t_old = (T(7, "put Mallory", 0.5), T(7, "put in ten", 2.2), T(7, "paid Bob", 3.4), T(7, "and three more", 4.6),
                                                      T(7, "still holds", 5.8), T(7, "Bob signed", 8.0), T(7, "cannot tell", 9.4))
fig7 = [g("fade", t_mal, person(52, 30, "Mallory", CORAL, below=False) + bold(80, 36, "Mallory", 14, CORAL, "start")
          + person(308, 30, "Bob", below=False) + bold(280, 36, "Bob", 14, LW, "end"))]
for i, ((a, b), t) in enumerate(zip(MB, (t_put, t_p1, t_p2))):
    x = 24 + 118 * i
    fig7.append(g("up", t, g("fade", t, split_paper(x, 64, a, b, 76, 56))))
    fig7.append(g("fade", t, txt(x + 38, 140, ("first", "then", "latest")[i], 13, MUT)))
fig7 += [
    g("pop", t_holds, rect(18, 58, 88, 68, "none", 10, CORAL, 3.5) + bold(62, 160, "still held", 13, CORAL)),
    g("pop", t_signed, tick(38, 77, G, 3, 0.9) + tick(56, 77, G, 3, 0.9) + bold(62, 178, "both signatures", 12, LW)),
    arrow("M62 188 V216 H126", (130, 216, "r"), t_old, CORAL, 3),
    g("fade", t_old, line("M222 216 H256", MID, 4) + block(136, 194, 86, 44, "valid?", CORAL, CORAL) + block(256, 194, 86, 44)),
    g("fade", t_old + 0.4, txt(239, 258, "to the chain, it is just signed", 13, MUT)),
    cap("The chain has no idea it is stale.", t_old + 0.8, color=CORAL),
]
figs["OldSplits"] = "\n".join(fig7)

# ---------- 8 each update arms a penalty ----------
t_each, t_secret, t_old8, t_erase, t_keeps, t_now, t_diff, t_known = (T(8, "each update", 0.5), T(8, "a secret", 2.4), T(8, "old split", 3.2), T(8, "Nothing gets", 4.6),
                                                                      T(8, "keeps the", 5.8), T(8, "Bob now holds", 6.8), T(8, "is different", 9.2), T(8, "is known", 10.4))
figs["PenaltyArmed"] = "\n".join([
    person(52, 34, "Mallory", CORAL, below=False), bold(80, 40, "Mallory", 14, CORAL, "start"),
    person(308, 34, "Bob", below=False), bold(280, 40, "Bob", 14, LW, "end"),
    g("fade", 0.3, split_paper(20, 64, *MB[0], 92, 62) + txt(66, 146, "old split", 13, MUT)),
    g("pop", t_old8 + 0.3, rect(30, 104, 72, 20, CORAL, 4) + bold(66, 119, "revoked", 13, INK)),
    move(t_secret, t_secret + 0.3, -170, 0, pill(204, 72, 148, 34, "secret " + REVOKED[:4] + "..", P, LIME, LIME, 13, True)),
    g("fade", t_erase, txt(66, 164, "still signed", 13, CORAL, weight=600)),
    g("fade", t_keeps, txt(66, 180, "and still kept", 13, CORAL, weight=600)),
    g("pop", t_now, rect(204, 116, 148, 48, P, 10, LIME, 3) + bold(278, 136, "Bob can punish", 13, LIME) + bold(278, 154, "that split", 13, LIME)),
    g("fade", t_diff, rect(20, 196, 156, 50, P, 10, CORAL) + bold(98, 217, "Mallory's copy", 13, CORAL) + txt(98, 236, "only Mallory sends", 12, MUT)
      + rect(186, 196, 156, 50, P, 10, LW) + bold(264, 217, "Bob's copy", 13, LW) + txt(264, 236, "only Bob sends", 12, MUT)),
    cap("A copy on chain names its sender.", t_known, y=280),
])

# ---------- 9 cheat and lose it ----------
t_send, t_wait, t_blocks, t_day, t_uses, t_takes, t_even = (T(9, "sends the first", 0.6), T(9, "must wait", 2.6), T(9, "say one hundred", 4.0), T(9, "about a day", 5.6),
                                                            T(9, "uses the secret", 7.0), T(9, "takes all ten", 8.8), T(9, "loses even", 10.4))


def purse(x, name, color, v, vcolor=LW):
    return rect(x, 184, 140, 62, P, 12, color) + bold(x + 70, 206, name, 14, color) + bold(x + 70, 234, f"{v} coins", 17, vcolor, code=True)


figs["CheatCaught"] = "\n".join([
    g("fade", 0.2, txt(16, 22, "chain", 13, MUT, "start") + line("M82 52 H112", MID, 4) + block(16, 32, 66, 40, "funding", LW, LW)),
    move(t_send, t_send + 0.2, -84, 118, pill(112, 32, 100, 40, f"old {MB[0][0]} | {MB[0][1]}", CORAL, CORAL, INK, 14, True)),
    g("fade", t_wait, padlock(34, 104, CORAL) + bold(56, 112, f"Mallory's {MB[0][0]} are locked", 14, CORAL, "start")),
    g("fade", t_blocks - 0.2, rect(56, 122, 288, 14, P, 7, MID)),
    g("grow", t_blocks, rect(56, 122, 288, 14, CORAL, 7)),
    g("fade", t_blocks, txt(56, 154, f"{DELAY} blocks", 13, LW, "start", True)),
    g("fade", t_day, txt(344, 154, "about a day", 13, MUT, "end")),
    during(0.3, t_takes + 0.4, purse(16, "Mallory", CORAL, MB[0][0])),
    during(0.3, t_takes + 0.4, purse(204, "Bob", LW, MB[0][1])),
    g("fade", t_takes + 0.7, purse(16, "Mallory", CORAL, CAUGHT_M, CORAL) + purse(204, "Bob", LIME, CAUGHT_B, LIME)),
    move(t_uses, t_uses + 0.3, 90, 96, pill(232, 32, 112, 40, "penalty", P, LIME, LIME, 14)),
    g("fade", t_uses + 0.9, line("M212 52 H232", LIME, 4)),
    "".join(move(t_takes + 0.05 * i, t_takes + 0.05 * i + 0.1, -188, 0, g("out", t_takes + 0.9, coin(274, 215, 8))) for i in range(6)),
    g("fade", t_even, bold(180, 270, f"even the {TRUE_M} Mallory really had", 14, CORAL)),
    cap("Cheating costs everything.", t_even + 0.8, y=292),
])

# ---------- 10 reserve ----------
t_late, t_then, t_keep, t_res, t_pct = (T(10, "almost nothing", 1.0), T(10, "would risk", 3.0), T(10, "must keep", 5.2),
                                        T(10, "reserve", 6.4), T(10, "one percent", 8.6))
figs["KeepStake"] = "\n".join([
    g("fade", 0.2, txt(16, 30, "Mallory's side", 13, CORAL, "start", 600) + txt(344, 30, "Bob's side", 13, LW, "end", 600)),
    g("fade", 0.3, rect(16, 42, 328, 40, LIME, 8)),
    during(0.4, t_late, rect(16, 42, 180, 40, LW, 8)),
    g("fade", t_late, rect(16, 42, 6, 40, LW, 3)),
    g("fade", t_late + 0.2, arrow("M76 108 L28 90", (26, 89, "l"), t_late + 0.2, CORAL) + txt(84, 114, "almost nothing left", 13, CORAL, "start")),
    during(t_then, t_keep, pill(40, 140, 280, 42, "old split: risks almost nothing", P, CORAL, CORAL, 14)),
    g("pop", t_res, rect(16, 40, 34, 44, CORAL, 6, LW, 2.5) + padlock(33, 56, INK)),
    g("fade", t_res, bold(58, 68, "reserve: cannot be spent", 14, G, "start")),
    g("fade", t_res + 0.3, pill(40, 140, 280, 42, "old split: the reserve is lost", P, LIME, LIME, 14)),
    g("fade", t_pct, rect(70, 206, 220, 44, P, 10, MID) + bold(180, 234, f"suggested: {RESERVE}% of the channel", 14, LW)),
    cap("A cheat always has something to lose.", t_pct + 0.8, fs=14),
])

# ---------- 11 keep watch ----------
t_only11, t_off, t_coll, t_gone11, t_stay, t_tower, t_can, t_never = (T(11, "only works", 0.6), T(11, "is offline", 2.6), T(11, "collects all", 4.2), T(11, "are gone", 5.6),
                                                                     T(11, "stay online", 6.8), T(11, "watchtower", 8.0), T(11, "can send", 9.4), T(11, "never holds", 10.4))
figs["KeepWatch"] = "\n".join([
    g("fade", 0.2, txt(16, 24, "old split is on chain", 13, CORAL, "start", 600)),
    g("fade", 0.3, rect(16, 34, 250, 14, P, 7, MID) + line("M272 26 V56", LW, 3) + txt(276, 45, "delay over", 13, LW, "start")),
    g("grow", t_off, rect(16, 34, 250, 14, CORAL, 7)),
    person(52, 98, "Bob", MUT, below=False), g("fade", t_off, bold(80, 92, "z z z", 15, MUT, "start") + txt(52, 134, "offline", 13, MUT)),
    g("pop", t_coll, pill(130, 78, 214, 40, f"Mallory takes {SLEPT_M}", CORAL, CORAL, INK, 15)),
    g("pop", t_gone11, bold(237, 140, f"Bob's {TRUE_B} are gone", 14, CORAL)),
    g("fade", t_tower, line("M40 250 L56 182 L72 250 M46 224 H66", LW, 3) + rect(38, 160, 36, 24, P, 5, LW)
      + circle(56, 172, 5, LIME) + txt(56, 268, "watchtower", 13, LIME, weight=600)),
    arrow("M86 172 H150", (154, 172, "r"), t_can, LIME, 3),
    g("pop", t_can + 0.4, pill(160, 154, 184, 36, "sends the penalty", P, LIME, LIME, 14)),
    g("fade", t_stay, pill(120, 204, 224, 30, "stay online, or hire one", P, MID, LW, 13)),
    g("fade", t_never, txt(232, 260, "holds none of your funds", 13, LW, weight=600)),
    cap("Someone has to be looking.", t_never + 0.6, y=292),
])

# ---------- 12, 13 the route ----------
XA, XB, XC = 44, 180, 316


def route_people(y=44):
    return person(XA, y, "Alice") + person(XB, y, "Bob") + person(XC, y, "Carol") + line(f"M68 {y} H156 M204 {y} H292", MID, 5)


t_no, t_pick, t_hash, t_offer, t_paid, t_out, t_htlc = (T(12, "no channel", 0.5), T(12, "picks a secret", 2.8), T(12, "sends Alice", 3.9), T(12, "offers Bob", 5.6),
                                                        T(12, "paid only", 6.8), T(12, "runs out", 8.4), T(12, "hashed", 10.2))


def lockbox(cx, y, label="3 coins", color=LW, open_=False):
    return rect(cx - 50, y, 100, 46, P, 10, color) + padlock(cx - 30, y + 20, color, open_) + bold(cx + 16, y + 29, label, 14, color)


figs["HashLock"] = "\n".join([
    route_people(),
    g("fade", t_no, line(f"M{XA} 18 H128 M232 18 H{XC}", CORAL, 2, True) + txt(180, 22, "no channel", 13, CORAL, weight=600)),
    g("pop", t_pick, pill(248, 90, 104, 42, "secret R", LIME, LIME, G, 14)),
    move(t_hash, t_hash + 0.3, 232, 0, pill(8, 90, 126, 42, "hash " + HASH[:4] + "..", P, LIME, LIME, 13, True)),
    g("pop", t_offer, lockbox(112, 146)),
    g("fade", t_offer + 0.3, txt(112, 210, "Alice to Bob", 12, MUT)),
    g("fade", t_paid, bold(172, 164, "show R, matching the hash:", 13, LIME, "start") + bold(172, 182, "Bob is paid", 13, LIME, "start")),
    g("fade", t_out, bold(172, 212, "time runs out first:", 13, CORAL, "start") + bold(172, 230, "Alice gets it back", 13, CORAL, "start")),
    g("fade", t_htlc, pill(40, 244, 280, 30, "HTLC: hash lock + time lock", P, LW, LW, 14)),
])

t_bob, t_shows, t_takes3, t_knows, t_back3, t_none13 = (T(13, "Bob offers", 0.5), T(13, "shows Bob", 3.2), T(13, "takes three", 4.6), T(13, "knows it", 5.8),
                                                        T(13, "shows it to", 7.0), T(13, "None of", 9.4))


def chan(cx, y, a, b, color=LW):
    return rect(cx - 52, y, 104, 30, P, 8, MID) + bold(cx, y + 20, f"{a} | {b}", 15, color, code=True)


t_bc_done, t_ab_done = t_takes3 + 0.3, t_back3 + 1.3
figs["SecretBack"] = "\n".join([
    route_people(36),
    during(0.3, t_ab_done, lockbox(112, 100)),
    during(t_bob, t_bc_done, lockbox(248, 100)),
    g("pop", t_bc_done, lockbox(248, 100, "paid", LIME, True)),
    g("pop", t_ab_done, lockbox(112, 100, "paid", LIME, True)),
    during(0.3, t_bc_done + 0.2, chan(248, 158, *BEFORE_BC)),
    g("fade", t_bc_done + 0.4, chan(248, 158, *AFTER_BC, LIME)),
    during(0.3, t_ab_done + 0.2, chan(112, 158, *BEFORE_AB)),
    g("fade", t_ab_done + 0.4, chan(112, 158, *AFTER_AB, LIME)),
    g("fade", 0.3, txt(112, 206, "Alice | Bob", 12, MUT) + txt(248, 206, "Bob | Carol", 12, MUT)),
    move(t_shows, t_shows + 0.3, 68, 0, pill(214, 216, 68, 30, "R", LIME, LIME, G, 15)),
    g("fade", t_shows + 0.9, arrow("M266 254 H232", (228, 254, "l"), t_shows + 0.9, LIME)),
    move(t_back3, t_back3 + 0.4, 136, 0, pill(78, 216, 68, 30, "R", LIME, LIME, G, 15)),
    g("fade", t_back3 + 1.0, arrow("M130 254 H96", (92, 254, "l"), t_back3 + 1.0, LIME)),
    g("fade", t_none13, bold(180, 288, "one secret, two payments, no chain", 14, LIME)),
])

# ---------- 14 stepped deadlines ----------
t_c, t_a, t_so, t_time, t_eq, t_late14, t_bpay, t_refund14 = (T(14, "Carol's deal", 0.5), T(14, "ends later", 3.4), T(14, "So even", 5.4), T(14, "Bob time", 6.8),
                                                             T(14, "equal deadlines", 8.0), T(14, "reveal late", 9.6), T(14, "Bob would pay", 10.8), T(14, "take a refund", 12.0))


def HX(h):
    return 22 + (h - 100) * 5.6


def deadline(y, h, label, color):
    return (rect(HX(NOW), y, HX(h) - HX(NOW), 22, color, 6) + txt(HX(NOW) + 8, y + 16, label, 13, G if color != CORAL else INK, "start", 600)
            + bold(HX(h) + 6, y + 17, str(h), 14, color, "start", True))


figs["SteppedDeadlines"] = "\n".join([
    g("fade", 0.2, txt(HX(NOW), 20, "block " + str(NOW), 13, MUT, "start", code=True) + line(f"M{HX(NOW)} 26 V116", MID, 2)),
    g("grow", t_c, deadline(34, BC_EXP, "Bob to Carol", LW)),
    g("grow", t_a, deadline(66, AB_EXP, "Alice to Bob", LIME)),
    g("fade", t_time, line(f"M{HX(BC_EXP)} 96 v10 H{HX(AB_EXP)} v-10", LIME, 2.5) + bold((HX(BC_EXP) + HX(AB_EXP)) / 2, 124, f"{GAP} blocks for Bob to claim", 13, LIME)),
    g("fade", t_eq, line("M16 140 H344", MID, 2, True) + bold(16, 162, "if both end at " + str(BC_EXP), 14, CORAL, "start")),
    g("grow", t_eq + 0.3, deadline(172, BC_EXP, "Bob to Carol", CORAL)),
    g("grow", t_eq + 0.5, deadline(200, BC_EXP, "Alice to Bob", CORAL)),
    g("pop", t_late14, pill(172, 184, 172, 26, "R shown at " + str(BC_EXP), P, CORAL, CORAL, 13)),
    g("fade", t_bpay, bold(24, 250, f"Bob paid Carol {AMT}", 14, LW, "start")),
    g("fade", t_refund14, bold(24, 270, "Alice took the refund", 14, LW, "start")),
    g("pop", t_refund14 + 0.6, pill(236, 236, 108, 38, f"Bob -{BOB_LOSS}", CORAL, CORAL, INK, 16, True)),
])

# ---------- 15 one direction ----------
t_hold, t_two, t_three, t_still, t_online = (T(15, "holds ten", 0.5), T(15, "only two", 2.6), T(15, "another three", 4.0),
                                             T(15, "Carol could", 6.4), T(15, "be online", 8.6))
wb = AFTER_BC[0] / CAP * 280
figs["OneDirection"] = "\n".join([
    person(40, 40, "Bob"), person(320, 40, "Carol"),
    g("fade", t_hold, bold(180, 46, f"channel: {CAP} coins", 15, LW)),
    g("fade", 0.3, rect(40, 88, 280, 36, LIME, 8)),
    g("fade", t_two, rect(40, 88, wb, 36, LW, 8) + bold(40 + wb / 2, 112, str(AFTER_BC[0]), 17, G, code=True)
      + bold(40 + wb + (280 - wb) / 2, 112, str(AFTER_BC[1]), 17, G, code=True)),
    g("fade", t_two, txt(40, 142, "Bob's side", 12, MUT, "start") + txt(320, 142, "Carol's side", 12, MUT, "end")),
    g("fade", t_three, arrow("M40 168 H160", (164, 168, "r"), t_three, CORAL, 3) + txt(100, 160, f"send {AMT}", 13, CORAL, weight=600)),
    g("pop", t_three + 0.8, cross(184, 168, 11, CORAL, 4.5)),
    g("fade", t_three + 1.0, txt(206, 173, f"only {AFTER_BC[0]} there", 13, CORAL, "start")),
    g("fade", t_still, arrow("M320 210 H160", (156, 210, "l"), t_still, LIME, 3) + txt(240, 201, "Carol pays Bob", 13, LIME, weight=600)),
    g("pop", t_still + 0.9, tick(132, 210, LIME, 4.5, 1.3)),
    g("fade", t_online, pill(16, 232, 100, 32, "Alice online", P, LIME, LIME, 13) + pill(130, 232, 100, 32, "Bob online", P, LIME, LIME, 13)
      + pill(244, 232, 100, 32, "Carol online", P, LIME, LIME, 13)),
    cap("Capacity is not what you can send.", t_online + 0.6),
])

# ---------- 16 one close ----------
t_fin, t_latest, t_vanish, t_alone16, t_share, t_either = (T(16, "one closing", 1.0), T(16, "latest balances", 3.0), T(16, "vanishes", 5.0),
                                                          T(16, "alone", 6.4), T(16, "waits out", 8.0), T(16, "Either way", 9.6))
a, b = AFTER_AB
figs["OneClose"] = "\n".join([
    g("fade", 0.2, bold(16, 26, "both agree", 14, LIME, "start")),
    g("fade", t_fin, person(40, 62, "Alice", below=False) + person(196, 62, "Bob", below=False) + arrow("M66 62 H92", (96, 62, "r"), t_fin, LW)
      + arrow("M170 62 H144", (140, 62, "l"), t_fin, LW)),
    g("pop", t_fin + 0.4, pill(98, 46, 40, 32, "tx", LW, LW, G, 14)),
    g("fade", t_latest, txt(286, 30, "on chain", 13, MUT) + pill(228, 40, 116, 44, f"A {a} | B {b}", P, LIME, LIME, 15, True) + txt(286, 102, "paid at once", 13, LIME)),
    g("fade", t_latest, line("M218 62 H228", LIME, 4)),
    g("fade", t_vanish, line("M16 120 H344", MID, 2, True) + bold(16, 144, "Bob vanishes", 14, CORAL, "start")),
    g("fade", t_alone16, person(40, 182, "Alice", below=False) + pill(84, 164, 124, 36, "latest split", P, LW, LW, 13)
      + arrow("M212 182 H236", (240, 182, "r"), t_alone16 + 0.3, LW) + block(244, 162, 100, 40, "chain", LW, LW)),
    g("fade", t_alone16 + 0.8, txt(84, 222, f"Bob's {b}: now", 13, LW, "start", 600)),
    g("fade", t_share, txt(84, 240, f"Alice's {a}: after the delay", 13, CORAL, "start", 600)),
    g("pop", t_either, bold(180, 264, "no payment history on chain", 13, MUT)),
    cap("Only the ends touch the chain.", t_either + 0.6, y=288),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
