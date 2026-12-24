"""Generate the cr-post-quantum short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-post-quantum/figures.py src/components/shorts/figures/cr-post-quantum
Sizes and counts come from sims/ (the same functions sims/*.py assert on). Animation timings come from the
narration's word timings in public/shorts/cr-post-quantum/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-post-quantum"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
from _chain import Chain  # noqa: E402
from _classical import ed25519  # noqa: E402
from _fips import mldsa, slhdsa  # noqa: E402

# ---------- checked values (from sims) ----------
ED_PK, ED_SIG = ed25519()
ML_PK, ML_SIG = mldsa()["ML-DSA-44"]
SLH_PK, SLH_SIG = slhdsa()["SLH-DSA-128s"]
FITS = (ML_PK + ML_SIG) // (ED_PK + ED_SIG)

SPENT, LEFT = 5, 3
_c = Chain()
_c.pay("alice", "p2pkh", SPENT)
_c.pay("alice", "p2pkh", LEFT)
assert _c.exposed() == 0
_c.broadcast("alice", SPENT, change_to="alice")
_c.confirm()
assert _c.exposed() == LEFT

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def At(card, phrase, fallback):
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


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    """old is visible until t, then new."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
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


def cross(x, y, r=8, color=CORAL, w=4):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def key_icon(x, y, color=LIME):
    """A small key; (x, y) is the centre of its ring."""
    return circle(x, y, 6, "none", color, 2.5) + line(f"M{x + 6:g} {y:g} H{x + 22:g} M{x + 17:g} {y:g} v6 M{x + 22:g} {y:g} v6", color, 2.5)


def coins(x, y, n, fill=LIME, gap=18, r=7):
    return "".join(circle(x + i * gap, y, r, fill) for i in range(n))


def chip(x, y, s=1.0, color=CORAL):
    """The quantum computer: a chip with pins, centred on (x, y)."""
    h = 24 * s
    pins = "".join(line(f"M{x + k * h * 0.55:g} {y - h:g} v{-7 * s:g} M{x + k * h * 0.55:g} {y + h:g} v{7 * s:g} "
                        f"M{x - h:g} {y + k * h * 0.55:g} h{-7 * s:g} M{x + h:g} {y + k * h * 0.55:g} h{7 * s:g}", color, 2.5)
                   for k in (-1, 0, 1))
    return pins + rect(x - h, y - h, 2 * h, 2 * h, P, 7, color, 2.5) + txt(x, y + 7 * s, "QC", 18 * s, color, weight=600)


def key_box(x, y, title, sub, stroke=LIME, w=124, h=70):
    return rect(x, y, w, h, P, 12, stroke) + txt(x + w / 2, y + 28, title, 15, LW, weight=600) + txt(x + w / 2, y + 52, sub, 13, MUT)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- cover: can it run backwards? ----------
figs["Cover"] = join(
    g("up", 0.2, key_box(12, 48, "private key", "kept secret")),
    g("up", 0.4, key_box(224, 48, "public key", "shared")),
    drawn("M138 68 H218 m-8 -7 l8 7 l-8 7", 0.6, LIME, 3),
    drawn("M286 122 C286 230 74 230 74 124 m-8 9 l8 -9 l8 9", 1.1, CORAL, 3.5),
    g("pop", 1.5, chip(180, 201, 1.15)),
    cap("can it run backwards?", 2.0, y=276, color=LW, fs=21),
)

# ---------- 2 two wallets ----------
t_hold, t_sent, t_recv, t_qc, t_danger = (
    At(2, "hold coins", 0.5), At(2, "has sent", 2.5), At(2, "only ever received", 4.5), At(2, "quantum computer", 7.0), At(2, "same danger", 9.0))


def wallet(x, who):
    return (rect(x, 104, 156, 128, P, 12, LW) + txt(x + 78, 128, who + "'s address", 15, LW, weight=600)
            + coins(x + 60, 150, 3))


figs["TwoWallets"] = join(
    g("up", 0.2, wallet(14, "Alice")),
    g("up", 0.5, wallet(190, "Bob")),
    g("pop", t_sent, pill(28, 174, 128, 30, "has sent", CORAL, CORAL, INK, 14) + txt(92, 222, "spent before", 12, MUT)),
    g("pop", t_recv, pill(204, 174, 128, 30, "only received", G, LIME, LIME, 14) + txt(268, 222, "never spent", 12, MUT)),
    g("drop", 0, g("fade", t_qc, chip(180, 48, 1.0))),
    g("fade", t_qc, txt(264, 52, "one day?", 14, CORAL, weight=600)),
    g("fade", t_danger, drawn("M152 62 L94 100", t_danger, CORAL, 2.5) + drawn("M208 62 L266 100", t_danger, CORAL, 2.5)),
    g("pop", t_danger + 0.3, txt(180, 268, "same danger?", 22, LW, weight=600)),
)


# ---------- the one way street, shared by cards 4 and 5 ----------
def street(d1=0.2, d2=0.4):
    return g("up", d1, key_box(12, 40, "private key", "only Alice")) + g("up", d2, key_box(224, 40, "public key", "everyone"))


t_keeps, t_easy, t_back, t_every = (
    At(4, "keeps a private", 0.6), At(4, "is easy", 3.5), At(4, "Going back", 5.0), At(4, "Every signature", 8.0))
parts = [street(t_keeps - 0.3, t_keeps + 0.5),
         drawn("M138 62 H218 m-8 -7 l8 7 l-8 7", t_easy - 0.4, LIME, 3),
         g("pop", t_easy, txt(180, 90, "easy", 15, LIME, weight=600)),
         drawn("M286 114 C286 184 190 172 190 166", t_back, CORAL, 3),
         g("pop", t_back + 0.7, rect(170, 142, 14, 50, CORAL, 4)),
         g("fade", t_back + 0.9, line("M162 166 C74 172 74 150 74 114", MID, 2.5, True)),
         g("pop", t_back + 1.0, txt(286, 182, "out of reach", 14, CORAL, weight=600))]
for i, name in enumerate(("ECDSA", "Schnorr", "EdDSA")):
    parts.append(g("up", t_every + i * 0.25, pill(20 + i * 110, 214, 100, 32, name, G, LW, LW, 14)))
parts.append(cap("all rest on this one way step", t_every + 1.0, y=278))
figs["OneWay"] = join(*parts)

# ---------- 5 Shor drives back ----------
t_shor, t_fast, t_large, t_turns, t_all, t_curve = (
    At(5, "Peter Shor", 1.0), At(5, "quantum method", 3.0), At(5, "large enough", 4.5), At(5, "turns a public", 6.0),
    At(5, "all fall", 9.0), At(5, "Switching curves", 11.0))
parts = [street(0.1, 0.2),
         drawn("M138 62 H218 m-8 -7 l8 7 l-8 7", 0.4, LIME, 3),
         g("pop", t_shor, pill(112, 112, 136, 28, "Shor, 1994", P, LW, LW, 14)),
         g("fade", t_large, g("pop", t_large, chip(180, 172, 0.95))),
         drawn("M286 114 C286 150 260 172 214 172", t_turns - 0.3, CORAL, 3.5),
         drawn("M146 172 C100 172 74 150 74 116 m-8 9 l8 -9 l8 9", t_turns + 0.3, CORAL, 3.5),
         g("fade", t_turns + 1.0, rect(12, 40, 124, 70, "none", 12, CORAL, 4))]
for i, name in enumerate(("ECDSA", "Schnorr", "EdDSA")):
    x = 20 + i * 110
    parts.append(g("up", t_turns + 0.4 + i * 0.15, pill(x, 214, 100, 32, name, G, LW, LW, 14)))
    parts.append(g("pop", t_all + i * 0.2, rect(x, 214, 100, 32, "none", 8, CORAL, 3) + cross(x + 90, 214, 7)))
parts.append(cap("a new curve does not help", t_curve, y=278, color=CORAL))
figs["ShorBack"] = join(*parts)

# ---------- 6 nobody knows when ----------
t_no, t_small, t_nobody, t_nist, t_dep, t_dis = (
    At(6, "No quantum computer", 0.3), At(6, "too small", 2.5), At(6, "Nobody knows when", 4.5), At(6, "has set dates", 7.0),
    At(6, "are deprecated after", 9.0), At(6, "disallowed after", 11.0))


def xyear(y):
    return 30 + (y - 2024) * 26


figs["WhenUnknown"] = join(
    g("up", t_no, chip(58, 48, 0.8, MUT)),
    g("fade", t_small, txt(108, 44, "today: too small,", 14, LW, "start", 600) + txt(108, 66, "too many errors", 14, LW, "start", 600)),
    g("pop", t_nobody, pill(82, 90, 196, 32, "when? nobody knows", CORAL, CORAL, INK, 14)),
    g("fade", t_nist - 0.4, line(f"M{xyear(2024)} 184 H346", LW, 3)
      + "".join(line(f"M{xyear(y)} 178 v12", LW, 2.5) for y in (2024, 2030, 2035))),
    g("fade", t_nist, txt(180, 140, "NIST timeline for ECDSA, EdDSA", 13, MUT)),
    g("pop", t_nist, txt(xyear(2024), 208, "2024", 13, LW, weight=600) + txt(xyear(2024) + 14, 226, "new standards", 12, MUT)),
    g("drop", 0, g("fade", t_dep, rect(xyear(2030), 178, xyear(2035) - xyear(2030), 12, MUT, 3)
      + txt(172, 164, "deprecated after", 13, LW, weight=600) + txt(xyear(2030), 208, "2030", 13, LW, weight=600))),
    g("drop", 0, g("fade", t_dis, rect(xyear(2035), 178, 346 - xyear(2035), 12, CORAL, 3)
      + txt(296, 164, "disallowed after", 13, CORAL, weight=600) + txt(xyear(2035), 208, "2035", 13, CORAL, weight=600))),
    cap("dates are set, the machine is not", t_dis + 1.2, y=280),
)

# ---------- 7 hashes bend but hold ----------
t_trick, t_root, t_256, t_128, t_split = (
    At(7, "Grover's search", 1.0), At(7, "square root", 3.0), At(7, "two hundred fifty six", 5.0), At(7, "one hundred twenty eight", 7.0),
    At(7, "splits badly", 9.0))
W256 = 300
parts = [g("up", 0.2, txt(30, 34, "search a 256 bit hash", 14, LW, "start", 600)),
         g("fade", t_256, txt(30, 68, "ordinary computer", 13, MUT, "start")),
         g("fade", t_256, f'<g class="grow" style="--d:{t_256:.2f}s">' + rect(30, 78, W256, 26, LW, 5) + "</g>" + txt(W256 + 24, 97, "2^256", 16, G, "end", 600, True)),
         g("pop", t_trick, pill(30, 122, 300, 32, "Grover: about the square root", P, LIME, LIME, 14)),
         g("fade", t_128, txt(30, 180, "quantum computer", 13, MUT, "start")
           + f'<g class="grow" style="--d:{t_128:.2f}s">' + rect(30, 190, W256 / 2, 26, LIME, 5) + "</g>"
           + txt(W256 / 2 + 24, 209, "2^128", 16, G, "end", 600, True)),
         g("pop", t_128 + 0.6, txt(266, 209, "still huge", 15, LIME, weight=600)),
         g("up", t_split, pill(58, 236, 244, 30, "hard to spread over machines", G, MUT, LW, 13)),
         g("fade", t_split + 0.6, txt(180, 290, "bar length = the exponent", 12, MUT))]
figs["HashHolds"] = join(*parts)

# ---------- 8 an address can hide the key ----------
t_many, t_hash, t_needs, t_nothing = (
    At(8, "Many addresses", 1.0), At(8, "only a hash", 2.0), At(8, "needs the public key", 6.0), At(8, "nothing to work", 8.0))
figs["HiddenHash"] = join(
    g("up", 0.2, txt(180, 24, "on chain", 13, MUT) + rect(24, 34, 312, 92, P, 12, LW)),
    g("pop", t_many, coins(48, 62, 3) + txt(108, 67, "coins at", 14, LW, "start", 600)),
    g("pop", t_hash, pill(62, 80, 236, 34, "hash(public key)", G, LIME, LIME, 15)),
    g("up", t_hash + 0.6, rect(106, 134, 148, 34, MID, 8, MUT, 2, True) + txt(180, 156, "public key: hidden", 13, MUT, weight=600)),
    g("fade", t_needs, chip(180, 232, 0.9)),
    drawn("M180 202 V176 m-7 8 l7 -8 l7 8", t_needs + 0.3, CORAL, 3),
    g("pop", t_nothing, cross(208, 186, 10)),
    g("fade", t_nothing, txt(296, 228, "no key", 15, LIME, weight=600) + txt(296, 248, "to attack", 15, LIME, weight=600)),
    cap("Shor needs the key itself", t_nothing + 0.8, y=286),
)

# ---------- 9 spending shows the key ----------
t_spend, t_forever, t_say, t_stay, t_rest, t_eth = (
    At(9, "To spend", 0.4), At(9, "stays on chain", 3.5), At(9, "Say Alice spends", 5.5), At(9, "stay at the", 7.0),
    At(9, "now sit behind", 9.0), At(9, "On Ethereum", 11.0))
coin_xs = [58 + i * 26 for i in range(SPENT)]
left_xs = [222 + i * 26 for i in range(LEFT)]
parts = [g("up", 0.2, rect(24, 110, 312, 92, P, 12, LW) + txt(180, 134, "Alice's one address", 15, LW, weight=600)),
         g("up", 0.3, txt(110, 192, f"{SPENT} coins", 13, MUT) + txt(248, 192, f"{LEFT} coins", 13, MUT))]
parts.append(g("fade", 0.4, g("out", t_say + 0.5, "".join(circle(x, 164, 10, LIME) for x in coin_xs))))
parts.append(g("fade", t_say + 0.9, rect(50, 150, 120, 28, G, 8, MUT, 2, True) + txt(110, 169, "spent", 14, MUT, weight=600)))
parts.append(g("fade", 0.4, swap(t_rest, "".join(circle(x, 164, 10, LIME) for x in left_xs),
                                 "".join(g("pop", t_rest + 0.25 + i * 0.1, circle(x, 164, 10, CORAL)) for i, x in enumerate(left_xs)))))
parts.append(g("up", t_spend, rect(40, 14, 280, 46, G, 10, LW) + txt(180, 33, "the spend carries", 12, MUT)
                 + txt(180, 52, "signature + public key", 15, LW, weight=600)))
parts.append(drawn("M180 64 V104 m-7 -8 l7 8 l7 -8", t_spend + 0.8, CORAL, 3))
parts.append(g("pop", t_forever, pill(64, 214, 232, 32, "public key: on chain forever", CORAL, CORAL, INK, 14)))
parts.append(cap(f"the other {LEFT} are exposed", t_rest + 0.5, y=268, color=CORAL))
parts.append(g("fade", t_eth, txt(180, 292, "Ethereum: exposed from the first send", 13, MUT)))
figs["SpendShows"] = join(*parts)

# ---------- 10 some keys were never hidden ----------
t_out, t_p2pk, t_tap, t_xpub, t_third = (
    At(10, "carry the public key", 1.0), At(10, "Early pay to", 3.0), At(10, "So do Taproot", 5.0), At(10, "extended public key", 8.0),
    At(10, "over a third", 11.0))


def exposed_row(y, name, sub):
    return (rect(14, y, 332, 46, P, 10, CORAL) + txt(28, y + 20, name, 15, LW, "start", 600)
            + txt(28, y + 38, sub, 12, MUT, "start") + key_icon(304, y + 23, CORAL))


figs["NeverHidden"] = join(
    g("fade", t_out, txt(180, 26, "no hash in front of these", 14, MUT)),
    g("up", t_p2pk, exposed_row(40, "early pay-to-public-key", "the output is the key")),
    g("up", t_tap, exposed_row(94, "Taproot outputs", "one Schnorr key, in the output")),
    g("up", t_xpub, exposed_row(148, "a shared extended public key", "it derives many public keys")),
    g("up", t_third, rect(14, 210, 332, 16, MID, 6) + f'<g class="grow" style="--d:{t_third + 0.3:.2f}s">'
      + rect(14, 210, 332 * 0.34, 16, CORAL, 6) + "</g>"),
    g("fade", t_third + 0.6, txt(180, 248, "over 34% of bitcoin: key revealed", 14, CORAL, weight=600)
      + txt(180, 270, "BIP-361 draft, as of March 2026", 12, MUT)),
)

# ---------- 11 the walk: a fresh address has a window ----------
t_sends, t_wait, t_plain, t_fast, t_rival, t_block, t_needs2 = (
    At(11, "sends all coins", 0.5), At(11, "waits in the mempool", 2.5), At(11, "in plain view", 4.0), At(11, "fast enough", 5.5),
    At(11, "rival payment", 8.0), At(11, "block confirms", 9.5), At(11, "needs a faster", 12.0))
XS = (8, 128, 248)
parts = []
for i, (name, d) in enumerate((("Bob's address", 0.2), ("mempool", 0.35), ("block", 0.5))):
    parts.append(g("up", d, rect(XS[i], 24, 104, 126, P, 12, LW if i != 1 else MID) + txt(XS[i] + 52, 48, name, 13, LW, weight=600)))
parts.append(g("fade", 0.6, swap(t_wait, pill(16, 62, 88, 30, "hash only", G, LIME, LIME, 13),
                                 txt(60, 82, "sent", 13, MUT))))
parts.append(drawn("M112 77 H126 m-6 -6 l6 6 l-6 6", t_wait - 0.2, LW, 2.5))
parts.append(g("up", t_wait, pill(136, 62, 88, 30, "payment", G, LW, LW, 13)))
parts.append(g("pop", t_plain, pill(136, 98, 88, 40, "", CORAL, CORAL, INK) + txt(180, 115, "public key", 13, INK, weight=600)
                 + txt(180, 131, "visible", 13, INK, weight=600)))
parts.append(g("fade", t_fast, chip(70, 214, 0.9)))
parts.append(drawn("M136 140 C120 168 110 190 102 200", t_fast + 0.4, CORAL, 2.5))
parts.append(g("pop", t_fast + 1.0, txt(70, 264, "works out the key", 12, CORAL, weight=600)))
parts.append(g("up", t_rival, pill(130, 198, 104, 32, "rival payment", P, CORAL, CORAL, 13)))
parts.append(drawn("M182 196 V156 m-6 7 l6 -7 l6 7", t_rival + 0.4, CORAL, 2.5))
parts.append(drawn("M232 77 H246 m-6 -6 l6 6 l-6 6", t_block - 0.2, LW, 2.5))
parts.append(g("pop", t_block, circle(300, 100, 22, LIME) + tick(299, 100, G, 5) + txt(300, 140, "confirmed", 12, LIME, weight=600)))
parts.append(g("fade", t_block + 0.6, txt(292, 196, "window:", 13, LW, weight=600)
                 + txt(292, 214, "sent until", 13, MUT) + txt(292, 232, "confirmed", 13, MUT)))
parts.append(cap("a short attack needs a faster machine", t_needs2, y=290, fs=14))
figs["MempoolWindow"] = join(*parts)

# ---------- 12 splitting the key does not help ----------
t_nine, t_ten, t_copy, t_one, t_back2, t_touch = (
    At(12, "locked a key", 0.5), At(12, "split it across", 2.5), At(12, "stop a thief", 4.5), At(12, "one ordinary public key", 7.0),
    At(12, "work backwards", 9.0), At(12, "without touching", 10.5))
parts = [g("up", t_nine, rect(12, 14, 148, 82, P, 12, LW) + txt(86, 36, "secure hardware", 13, LW, weight=600)
           + rect(70, 55, 32, 26, LIME, 5) + line("M76 55 v-4 a10 10 0 0 1 20 0 v4", LIME, 3)),
         g("up", t_ten, rect(200, 14, 148, 82, P, 12, LW) + txt(274, 36, "three shares", 13, LW, weight=600)
           + "".join(circle(238 + i * 36, 66, 13, G, LIME) + txt(238 + i * 36, 71, str(i + 1), 13, LIME, weight=600) for i in range(3))),
         g("pop", t_copy, circle(160, 14 + 2, 12, LIME) + tick(159, 16, G, 3.5)),
         g("pop", t_copy + 0.2, circle(344, 16, 12, LIME) + tick(343, 16, G, 3.5)),
         g("fade", t_one - 0.3, drawn("M86 98 L150 128", t_one - 0.3, LW, 2) + drawn("M274 98 L210 128", t_one - 0.3, LW, 2)),
         g("up", t_one, rect(90, 130, 180, 42, P, 10, LW) + txt(180, 156, "one public key", 15, LW, weight=600)),
         g("fade", t_back2, chip(62, 225, 0.85)),
         drawn("M90 156 C62 156 62 170 62 192", t_back2 - 0.2, CORAL, 3),
         drawn("M94 225 H176 m-8 -7 l8 7 l-8 7", t_back2 + 0.6, CORAL, 3),
         g("pop", t_back2 + 1.2, rect(184, 202, 164, 46, CORAL, 10) + txt(266, 222, "the whole", 13, INK, weight=600)
           + txt(266, 240, "private key", 15, INK, weight=600)),
         cap("copy protection is not quantum protection", t_touch, y=284, fs=14)]
figs["SplitNoHelp"] = join(*parts)

# ---------- 13 sizes ----------
t_std, t_mld, t_slh, t_ed, t_a, t_b = (
    At(13, "two general post", 1.0), At(13, "rests on lattice", 4.0), At(13, "rests only on", 6.0), At(13, "Ed25519 signature", 8.0),
    At(13, "The smallest", 10.0), At(13, "starts at", 12.5))
BARW = 300


def bar(y, name, sub, size, d_name, d_bar, color):
    w = BARW * size / SLH_SIG
    out = g("fade", d_name, txt(20, y, name, 15, LW, "start", 600) + txt(340, y, sub, 12, MUT, "end"))
    out += f'<g class="grow" style="--d:{d_bar:.2f}s">' + rect(20, y + 8, w, 22, color, 3 if w > 8 else 1) + "</g>"
    out += g("fade", d_bar + 0.5, txt(min(20 + w + 6, 340), y + 25, f"{size:,} B", 14, color, "start" if w < 250 else "end", 600)
             if w < 250 else txt(20 + w - 6, y + 25, f"{size:,} B", 14, G, "end", 600))
    return out


figs["SizeBars"] = join(
    g("fade", t_std, txt(180, 24, "signature size, to scale", 13, MUT)),
    bar(62, "Ed25519", "today", ED_SIG, t_ed - 0.2, t_ed, LW),
    bar(128, "ML-DSA-44", "lattice math", ML_SIG, t_mld, t_a, LIME),
    bar(194, "SLH-DSA-128s", "hash functions", SLH_SIG, t_slh, t_b, LIME),
    g("fade", t_b + 1.0, txt(180, 254, f"public keys: {ED_PK} B, {ML_PK:,} B, {SLH_PK} B", 13, LW, weight=600)),
    cap("NIST, August 2024", t_std + 0.5, y=284, fs=13, color=MUT),
)

# ---------- 14 room ----------
t_carry, t_room, t_fit, t_less, t_eth2 = (
    At(14, "carries its signature", 1.0), At(14, "In the room", 4.0), At(14, "thirty eight", 5.5), At(14, "Bigger transactions", 8.0),
    At(14, "Ethereum's validators", 11.0))
parts = [g("fade", t_carry - 0.5, txt(180, 24, "signature + public key", 13, MUT)),
         g("up", t_room, rect(14, 58, 154, 176, CORAL, 10) + txt(91, 138, "one ML-DSA-44", 15, INK, weight=600)
           + txt(91, 160, f"{ML_PK + ML_SIG:,} B", 15, INK, weight=600)),
         g("fade", t_room + 0.4, rect(192, 58, 154, 176, "none", 10, MUT, 2, True) + txt(269, 46, "same room", 13, MUT))]
assert FITS == 38
for i in range(FITS):
    x, y = 198 + (i % 6) * 24, 64 + (i // 6) * 24
    parts.append(g("pop", t_fit + i * 0.045, rect(x, y, 22, 22, LIME, 4)))
parts.append(g("pop", t_fit + FITS * 0.045 + 0.3, txt(269, 256, f"{FITS} Ed25519 pairs", 15, LIME, weight=600)
                 + txt(91, 256, "1 pair", 15, CORAL, weight=600)))
parts.append(cap("less fits in each block", t_less, y=288))
figs["BlockRoom"] = join(*parts)

# ---------- 15 plans ----------
t_btc, t_360, t_nosig, t_361, t_eth3, t_keep, t_retire, t_none = (
    At(15, "Bitcoin has drafts", 0.3), At(15, "BIP-360 proposes", 1.5), At(15, "no new signatures", 4.0), At(15, "BIP-361 would", 6.0),
    At(15, "Ethereum plans", 8.0), At(15, "keep its address", 9.0), At(15, "retire the old", 11.0), At(15, "none is live", 13.0))


def plan_box(x, y, a, b):
    return rect(x, y, 164, 52, P, 10, MID) + txt(x + 82, y + 22, a, 13, LW, weight=600) + txt(x + 82, y + 41, b, 12, MUT)


figs["BothPlans"] = join(
    g("up", t_btc, txt(90, 28, "Bitcoin", 17, LW, weight=600)),
    g("up", t_360, plan_box(8, 40, "BIP-360, draft", "no exposed key output")),
    g("pop", t_nosig, pill(20, 96, 140, 26, "no new signatures yet", G, CORAL, CORAL, 12)),
    g("up", t_361, plan_box(8, 130, "BIP-361, draft", "phase out old signatures")),
    g("up", t_eth3, txt(270, 28, "Ethereum", 17, LW, weight=600)),
    g("up", t_keep, plan_box(188, 40, "keep your address", "account stays put")),
    drawn("M270 96 V108 m-6 -6 l6 6 l6 -6", t_keep + 0.5, LIME, 2.5),
    g("up", t_keep + 0.7, plan_box(188, 112, "switch signature type", "a quantum safe one")),
    drawn("M270 168 V180 m-6 -6 l6 6 l6 -6", t_retire - 0.3, LIME, 2.5),
    g("up", t_retire, plan_box(188, 184, "retire the old key", "so it cannot bypass")),
    g("pop", t_none, pill(40, 248, 280, 34, "proposed, not live (December 2026)", CORAL, CORAL, INK, 14)),
)

# ---------- 16 a custody team gets ready ----------
t_list, t_reuse, t_sweep, t_waits, t_conf, t_swap = (
    At(16, "listing which keys", 0.8), At(16, "stop reusing", 3.5), At(16, "sweep all exposed", 5.5), At(16, "each sweep waits", 8.0),
    At(16, "it confirms", 10.0), At(16, "can swap", 12.0))
parts = []
for i, (s, t) in enumerate((("1  list exposed keys", t_list), ("2  stop reusing addresses", t_reuse), ("3  sweep to fresh ones", t_sweep), ("4  plan to swap schemes", t_swap))):
    parts.append(g("up", t, txt(64, 26 + i * 24, s, 14, LW, "start", 600) + tick(44, 21 + i * 24)))
parts.append(g("up", t_list, rect(10, 122, 140, 120, P, 12, CORAL) + txt(80, 144, "exposed address", 13, CORAL, weight=600)))
parts.append(g("up", t_sweep, rect(210, 122, 140, 120, P, 12, LIME) + txt(280, 144, "fresh hashed address", 12, LIME, weight=600)))
# old box, then held between the boxes while the sweep waits, then the fresh box
t_leave = t_sweep + 0.8
START = [(42, 172), (66, 172), (90, 172), (114, 172)]
HELD = [(170, 164), (190, 164), (170, 188), (190, 188)]
END = [(242, 172), (266, 172), (290, 172), (314, 172)]
for (x0, y0), (x1, y1), (x2, y2) in zip(START, HELD, END):
    hop = g("move", t_leave, circle(x2, y2, 8, LIME), f";--dx:{x0 - x1}px;--dy:{y0 - y1}px")
    parts.append(g("fade", t_list, g("move", t_conf, hop, f";--dx:{x1 - x2}px;--dy:{y1 - y2}px")))
parts.append(g("fade", t_list, swap(t_conf, key_icon(56, 214, CORAL) + txt(104, 219, "shown", 13, CORAL, weight=600),
                                    txt(80, 219, "empty", 14, MUT, weight=600))))
parts.append(g("fade", t_conf + 0.3, txt(280, 219, "hash only", 13, LIME, weight=600)))
parts.append(g("fade", t_waits, g("out", t_conf, pill(52, 254, 256, 28, "in flight: old key still visible", CORAL, CORAL, INK, 13))))
parts.append(g("fade", t_conf + 0.3, pill(52, 254, 256, 28, "confirmed: new key is hidden", G, LIME, LIME, 13)))
figs["GetReady"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(f"{len(figs)} figures; timings from {'the manifest' if CARDS else 'placeholders'}")
