"""Generate the bc-hash-functions short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-hash-functions/figures.py src/components/shorts/figures/bc-hash-functions
Every number and digest comes from sims/_hashing.py, which scripts/lang/check.py runs through the
sims. Animation timings come from the narration's word timings in
public/shorts/bc-hash-functions/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _hashing as H  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-hash-functions"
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


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def line(path, color=MID, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]


def arrow(path, head, d, color=LW, w=2.5):
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def eye(x, y, color=CORAL):
    return (f'<path d="M{x - 15:g} {y:g} Q{x:g} {y - 14:g} {x + 15:g} {y:g} Q{x:g} {y + 14:g} {x - 15:g} {y:g} Z" fill="{P}" stroke="{color}" stroke-width="2.2"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{color}"/>')


def chunks(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


def hexblock(x, y, digest, per=16, fs=13, fill=LW, lh=17):
    return "".join(txt(x, y + i * lh, part, fs, fill, code=True) for i, part in enumerate(chunks(digest, per)))


def hashbox(x, y, w, h, name="hash", stroke=LIME):
    """The blender: a box with a funnel on top."""
    return (f'<path d="M{x + 10:g} {y - 10:g} H{x + w - 10:g} L{x + w - 20:g} {y:g} H{x + 20:g} Z" fill="{MID}"/>'
            + rect(x, y, w, h, P, 10, stroke, 2.5) + txt(x + w / 2, y + h / 2 + 5, name, 14, LW, code=True, weight=600))


def power(x, y, base, exp, fs, fill, anchor="middle"):
    return (f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">'
            f'{base}<tspan dy="-9" font-size="{max(12, int(fs * 0.7))}">{exp}</tspan></text>')


figs = {}

# ---------- 1 cover ----------
digest = H.sha256_hex(H.SHORT)
figs["Cover"] = "\n".join([
    g("up", 0.2, pill(125, 24, 110, 40, "cat", LW, LW, G, 18)),
    arrow("M180 70 V96", (180, 100, "d"), 0.7, LW, 3),
    g("pop", 1.0, hashbox(96, 114, 168, 54, "hash")),
    arrow("M180 174 V198", (180, 202, "d"), 1.4, LIME, 3),
    g("fade", 1.8, rect(36, 208, 288, 52, P, 10, LIME) + hexblock(180, 229, digest, 32, 14, LIME, 20)),
    cap("A short fingerprint of anything.", 2.2),
])

# ---------- 2 the puzzle ----------
t_bid, t_post, t_open, t_mal, t_early, t_late, t_what = (T(2, "bids between", 0.6), T(2, "posts only", 2.6), T(2, "opens it", 4.2),
                                                         T(2, "Mallory wants", 6), T(2, "read it", 6.8), T(2, "change it", 8.6), T(2, "What must", 10))
posted = H.plain_commit(H.BID)[:16]
figs["SealedBid"] = "\n".join([
    g("fade", 0.2, pill(10, 34, 84, 50, "Alice", P, LW, LW, 15, False)),
    g("fade", t_bid, txt(52, 106, "bid: 1 to 100", 13, MUT)),
    g("fade", 0.3, rect(128, 16, 224, 108, P, 12, MID) + txt(240, 40, "public board", 14, MUT)),
    arrow("M98 59 H134", (138, 59, "r"), t_post, LIME),
    move(t_post, t_post + 0.2, -126, -4, rect(142, 52, 196, 50, LW, 8) + txt(240, 71, "fingerprint", 12, G) + txt(240, 92, posted, 14, G, code=True, weight=600)),
    g("up", t_open, g("fade", t_open, pill(128, 136, 224, 32, "later: show the number", P, LIME, LW, 13, False))),
    g("fade", t_mal, pill(258, 210, 94, 46, "Mallory", P, CORAL, CORAL, 15, False)),
    g("pop", t_early, eye(318, 190) + txt(232, 196, "read it early?", 13, CORAL, weight=600)),
    g("fade", t_late, g("shake", t_late, pill(10, 144, 110, 46, "change it?", P, CORAL, CORAL, 14, False))),
    g("pop", t_what, txt(180, 244, "?", 46, LIME, weight=600)),
    cap("What must a fingerprint do?", t_what + 0.3),
])

# ---------- 4 the fingerprint ----------
t_takes, t_three, t_million, t_same = (T(4, "takes any", 0.5), T(4, "Three letters", 3), T(4, "A million", 5), T(4, "same input", 7.5))
d_short, d_long = H.sha256_hex(H.SHORT), H.sha256_hex(H.LONG)
assert len(H.LONG) == 1_000_000 and len(H.SHORT) == 3 and len(d_short) == len(d_long) == 64


def column(cx, label, sub, digest_, d):
    out = [g("up", d, g("fade", d, pill(cx - 76, 6, 152, 36, label, LW, LW, G, 14) + txt(cx, 58, sub, 13, MUT))),
           arrow(f"M{cx} 64 V82", (cx, 86, "d"), d + 0.2, LW),
           arrow(f"M{cx} 134 V148", (cx, 152, "d"), d + 0.7, LIME),
           g("up", d + 1.0, g("fade", d + 1.0, rect(cx - 76, 156, 152, 80, P, 10, LIME) + hexblock(cx, 176, digest_, 16, 13, LIME, 17)))]
    return "".join(out)


figs["Fingerprint"] = "\n".join([
    g("fade", t_takes, hashbox(30, 96, 116, 34, "SHA-256") + hashbox(214, 96, 116, 34, "SHA-256")),
    column(88, "cat", "3 letters", d_short, t_three),
    column(272, "aaaaaaaa...", "1,000,000 letters", d_long, t_million),
    g("fade", t_million + 1.6, txt(88, 254, "64 characters", 13, LW, weight=600) + txt(272, 254, "64 characters", 13, LW, weight=600)),
    cap("Same input, same output, every time.", t_same),
])

# ---------- 5 avalanche ----------
t_change, t_whole, t_flip, t_avg, t_name = (T(5, "Change five", 0.4), T(5, "whole fingerprint", 2), T(5, "one hundred thirty", 3.8),
                                            T(5, "thousand tries", 6.5), T(5, "avalanche effect", 9))
ha, hb = H.sha256(H.MSG_A.encode()), H.sha256(H.MSG_B.encode())
flipped = H.diff_bits(ha, hb)
mean = H.average_diff()
assert len(flipped) == 131 and round(mean, 1) == 127.5


def cell_xy(i):
    return 13 + (i % 32) * 10.5, 82 + (i // 32) * 10.5


base = "".join(rect(*cell_xy(i), 9, 9, MID, 1) for i in range(256))
lit = "".join(g("pop", t_flip + 1.4 * k / len(flipped), rect(*cell_xy(i), 9, 9, CORAL, 1)) for k, i in enumerate(flipped))


def msg_row(y, digit, color, digest_, d, dh):
    return (g("fade", d, f'<text class="code" x="8" y="{y}" font-size="13" fill="{LW}">Alice pays Bob <tspan fill="{color}" font-weight="600">{digit}</tspan> coins</text>')
            + g("fade", dh, txt(352, y, digest_.hex()[:12] + "...", 13, color, "end", True, 600)))


figs["HalfFlip"] = "\n".join([
    msg_row(22, "5", LIME, ha, 0.2, 0.5),
    msg_row(46, "6", CORAL, hb, t_change, t_whole),
    g("fade", 0.3, txt(13, 72, "the 256 output bits", 13, MUT, "start")),
    g("fade", 0.3, base), lit,
    g("fade", t_flip + 1.4, txt(346, 72, f"{len(flipped)} flipped", 14, CORAL, "end", weight=600)),
    g("fade", t_avg, txt(13, 190, "average over 1,000 changed letters", 13, MUT, "start") + rect(13, 200, 334, 22, P, 6, MID)),
    g("grow", t_avg + 0.3, rect(13, 200, 334 * mean / 256, 22, LIME, 6)),
    g("fade", t_avg + 1.0, line("M180 194 V230", LW, 2.5, True) + txt(180, 248, f"{mean:.1f} of 256: about half", 14, LW, weight=600)),
    cap("The avalanche effect.", t_name),
])

# ---------- 6 rule one: preimage ----------
t_given, t_find, t_name, t_enc, t_nokey, t_keys = (T(6, "Given only", 0.4), T(6, "find any input", 2), T(6, "preimage", 4.5),
                                                    T(6, "not encryption", 6), T(6, "no key", 7.2), T(6, "Keys are", 8.6))
target = H.sha256_hex(H.MSG_A)[:12]
guesses = []
for k in range(3):
    s = f"guess {k + 1}"
    h = H.sha256_hex(s)[:6]
    assert h != target[:6]
    y = 98 + k * 34
    guesses.append(g("up", t_find + 0.45 * k, g("fade", t_find + 0.45 * k, rect(20, y, 320, 28, P, 6, MID)
                   + txt(34, y + 19, s, 13, LW, "start", True) + txt(196, y + 19, h + "...", 13, MUT, "middle", True)
                   + txt(326, y + 19, "\u2717 no", 13, CORAL, "end", weight=600))))
figs["NoWayBack"] = "\n".join([
    g("fade", t_given, rect(70, 8, 220, 46, LW, 8) + txt(180, 26, "known fingerprint", 12, G) + txt(180, 45, target + "...", 14, G, code=True, weight=600)),
    g("fade", t_find, txt(180, 80, "which input made it?", 14, CORAL, weight=600)),
    "".join(guesses),
    g("pop", t_name, pill(70, 202, 220, 30, "preimage resistance", P, LIME, LIME, 14, False)),
    g("fade", t_enc, pill(10, 242, 166, 30, "lock: a key opens", P, MID, MUT, 13, False)),
    g("fade", t_nokey, pill(184, 242, 166, 30, "hash: no key", P, CORAL, CORAL, 13, False)),
    cap("Public and private keys: another tool.", t_keys, y=292, fs=13, color=MUT),
])

# ---------- 7 rule two: second preimage ----------
t_now, t_second, t_other, t_swap, t_name = (T(7, "Now you", 0.4), T(7, "second message", 3), T(7, "Otherwise", 5.5), T(7, "swap", 6.5), T(7, "second preimage", 8.5))
fa = H.sha256_hex(H.MSG_A)[:10]
evil = "Alice pays Mallory 5 coins"
fm = H.sha256_hex(evil)[:10]
assert fa != fm
figs["NoStandIn"] = "\n".join([
    g("up", t_now, g("fade", t_now, rect(8, 16, 344, 66, P, 10, LIME) + txt(22, 40, "given", 13, MUT, "start")
                     + txt(22, 66, H.MSG_A, 14, LW, "start", True, 600) + txt(338, 40, fa + "...", 14, LIME, "end", True, 600))),
    g("slide", t_second, g("fade", t_second, rect(8, 130, 344, 66, P, 10, CORAL) + txt(22, 154, "Mallory's try", 13, CORAL, "start")
                           + txt(22, 180, evil, 14, LW, "start", True, 600) + txt(338, 154, fm + "...", 14, CORAL, "end", True, 600))),
    g("pop", t_other, f'<circle cx="180" cy="106" r="18" fill="{CORAL}"/>' + txt(180, 114, "\u2260", 22, INK, weight=600)),
    g("fade", t_other + 0.4, txt(208, 111, "no match", 13, CORAL, "start", weight=600)),
    g("fade", t_swap, txt(180, 224, "a match would let Mallory swap them", 14, CORAL, weight=600)),
    g("pop", t_name, pill(56, 240, 248, 30, "second preimage resistance", P, LIME, LIME, 14, False)),
    cap("No stand-in for a given message.", t_name + 0.5, y=292),
])

# ---------- 8 rule three: collision, pigeonhole ----------
t_any, t_name, t_must, t_five, t_prom = (T(8, "any two", 0.5), T(8, "collision resistance", 2.5), T(8, "Twins must", 4), T(8, "five pigeons", 6.5), T(8, "promise", 8.8))
HX = [52, 137, 223, 308]


def bird(x, y, label, color=LW, ink=G):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="{color}"/><path d="M{x + 13} {y - 5} l11 4 -10 5 Z" fill="{color}"/>'
            + txt(x - 1, y + 5, label, 14, ink, weight=600))


holes = "".join(rect(x - 36, 128, 72, 76, P, 10, MID) for x in HX)
birds = []
spots = [(HX[0], 166), (HX[1], 150), (HX[2], 166), (HX[3], 166)]
for k, (x, y) in enumerate(spots):
    d = t_five + 0.3 * k
    birds.append(move(t_five - 0.2 + 0.05 * k, d, 62 + 52 * k - x, 66 - y, bird(x, y, "ABCD"[k])))
fifth = move(t_five, t_five + 1.5, 270 - HX[1], 66 - 182, bird(HX[1], 182, "E", CORAL, INK))
figs["NoTwins"] = "\n".join([
    g("pop", t_any, txt(180, 24, "Mallory picks both inputs", 14, CORAL, weight=600)),
    g("fade", t_must, txt(180, 48, "inputs: endless", 13, MUT)),
    g("fade", t_must, holes + txt(180, 222, "fingerprints: a fixed number", 13, MUT)),
    "".join(birds), fifth,
    g("pop", t_five + 2.0, rect(HX[1] - 36, 128, 72, 76, "none", 10, CORAL, 3) + txt(HX[1], 122, "twins!", 14, CORAL, weight=600)),
    g("pop", t_name, pill(84, 232, 192, 28, "collision resistance", P, LIME, LIME, 14, False)),
    cap("Twins exist. Finding them must fail.", t_prom, y=286),
])

# ---------- 9 birthdays ----------
t_room, t_share, t_date, t_pairs, t_attack = (T(9, "twenty three", 0.5), T(9, "likely share", 2.2), T(9, "Nobody picked", 4), T(9, "pairs pile", 6), T(9, "birthday attack", 8))
N = 23
pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
assert len(pairs) == 253 and H.shared_birthday(N) > 0.5


def seat(i):
    a = 2 * math.pi * i / N - math.pi / 2
    return 118 + 100 * math.cos(a), 140 + 100 * math.sin(a)


web = "".join(f"M{seat(i)[0]:.0f} {seat(i)[1]:.0f}L{seat(j)[0]:.0f} {seat(j)[1]:.0f}" for i, j in pairs)
dots = "".join(g("pop", t_room + 0.04 * i, f'<circle cx="{seat(i)[0]:.1f}" cy="{seat(i)[1]:.1f}" r="7" fill="{LW}"/>') for i in range(N))
m1, m2 = seat(3), seat(15)
figs["BirthdayRoom"] = "\n".join([
    g("fade", t_pairs, f'<path d="{web}" fill="none" stroke="{MUT}" stroke-width="0.6" opacity=".3"/>'),
    dots,
    g("fade", t_share, line(f"M{m1[0]:.0f} {m1[1]:.0f} L{m2[0]:.0f} {m2[1]:.0f}", CORAL, 3.5)),
    g("pop", t_share, "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{CORAL}"/>' for x, y in (m1, m2))),
    g("fade", t_room, txt(295, 62, str(N), 30, LW, weight=600) + txt(295, 82, "people", 13, MUT)),
    g("pop", t_share + 0.6, txt(295, 130, f"{H.shared_birthday(N) * 100:.1f}%", 24, CORAL, weight=600) + txt(295, 150, "two match", 13, MUT)),
    g("fade", t_pairs, txt(295, 200, str(len(pairs)), 30, LIME, weight=600) + txt(295, 220, "pairs", 13, MUT)),
    cap("Any pair counts: the birthday attack.", t_attack, y=278),
])

# ---------- 10 the toy walk ----------
t_cut, t_match, t_10k, t_twins, t_227, t_every = (T(10, "Cut the", 0.4), T(10, "Finding a match", 2.4), T(10, "ten thousand", 4.4),
                                                  T(10, "Finding any", 6.8), T(10, "two hundred twenty", 8.2), T(10, "Over a hundred", 12))
other, tries = H.toy_match(H.MSG_A, "Alice pays Mallory {} coins")
a, b, n = H.toy_twins("note {}")
m_avg, t_avg_ = H.toy_averages()
assert tries == 10214 and n == 227 and H.toy(H.MSG_A) == "40a4" and H.toy(a) == "ce04"
left = rect(8, 40, 168, 170, P, 12, MID) + txt(92, 62, "match Alice's", 14, LW, weight=600) + pill(52, 72, 80, 28, H.toy(H.MSG_A), LW, LW, G, 14)
right = rect(184, 40, 168, 170, P, 12, MID) + txt(268, 62, "any two twins", 14, LW, weight=600)


def counter(x, steps, t0, color):
    out = []
    for k, v in enumerate(steps):
        d = t0 + 0.28 * k
        face = txt(x, 138, f"{v:,}", 28, color, code=True, weight=600)
        out.append(during(d, d + 0.28, face) if k < len(steps) - 1 else g("fade", d, face))
    return "".join(out) + g("fade", t0, txt(x, 156, "tries", 13, MUT))


figs["ToyTwins"] = "\n".join([
    g("fade", t_cut, txt(180, 22, "toy: only 4 characters of SHA-256", 14, LIME, weight=600)),
    g("fade", t_match, left), g("fade", t_twins, right),
    counter(92, [7, 1500, 6300, tries], t_10k - 0.5, CORAL),
    g("fade", t_10k + 0.8, txt(92, 180, "Mallory 10214", 13, LW, code=True) + txt(92, 198, "\u2192 " + H.toy(other), 13, LW, code=True)),
    counter(268, [3, 40, 140, n], t_227 - 0.5, LIME),
    g("fade", t_227 + 0.8, txt(268, 180, f"{a}, {b}", 13, LW, code=True) + txt(268, 198, "\u2192 both " + H.toy(a), 13, LW, code=True)),
    g("up", t_every, g("fade", t_every, rect(8, 218, 344, 46, P, 10, MID)
                       + txt(180, 236, "average of 100 runs", 13, MUT)
                       + txt(92, 255, f"{m_avg:,.0f}", 14, CORAL, code=True, weight=600) + txt(268, 255, f"{t_avg_:,.0f}", 14, LIME, code=True, weight=600))),
    cap("Twins come far sooner.", t_every + 0.8, y=290),
])

# ---------- 11 full size ----------
t_match, t_twins, t_128, t_out = (T(11, "tries to match", 1.5), T(11, "Finding twins", 4), T(11, "So SHA-256", 6.5), T(11, "enormous", 9))
figs["HalfStrength"] = "\n".join([
    g("fade", 0.2, txt(180, 22, "SHA-256: a 256-bit fingerprint", 15, LW, weight=600)),
    g("fade", t_match, txt(14, 64, "match a given one", 14, MUT, "start") + power(346, 66, "2", "256", 20, LIME, "end")),
    g("grow", t_match + 0.2, rect(14, 76, 332, 30, LIME, 6)),
    g("fade", t_twins, txt(14, 150, "find any twins", 14, MUT, "start") + power(346, 152, "2", "128", 20, CORAL, "end")),
    g("grow", t_twins + 0.2, rect(14, 162, 166, 30, CORAL, 6)),
    g("pop", t_128, pill(40, 210, 280, 38, "128 bits against collisions", P, CORAL, LW, 15, False)),
    g("fade", t_128 + 0.5, txt(180, 268, "bars compare bits, not tries", 12, MUT)),
    cap("Half the bits, still enormous.", t_out, y=292),
])

# ---------- 12 SHA-1 ----------
t_year, t_two, t_same, t_nine, t_nist, t_rule = (T(12, "twenty seventeen", 0.4), T(12, "two different", 3), T(12, "same SHA-1", 4.8),
                                                 T(12, "nine quintillion", 6.8), T(12, "NIST says", 9.5), T(12, "rule three", 12))


def doc(x, name, color):
    body = (f'<path d="M{x} 34 h66 l18 18 v70 h-84 Z" fill="#fff"/>' + rect(x + 10, 62, 64, 9, color, 2)
            + rect(x + 10, 80, 46 if color == CORAL else 62, 7, MID, 2) + rect(x + 10, 96, 60 if color == CORAL else 34, 7, MID, 2))
    return body + txt(x + 42, 26, name, 13, LW, weight=600)


figs["BrokenTwins"] = "\n".join([
    g("fade", t_year, txt(10, 20, "2017", 16, CORAL, "start", code=True, weight=600)),
    g("slide", t_two, g("fade", t_two, doc(62, "PDF one", CORAL))),
    g("slide2", t_two + 0.3, doc(214, "PDF two", LIME)),
    arrow("M104 126 L150 152", (151, 153, "r"), t_same, MUT),
    arrow("M256 126 L210 152", (209, 153, "l"), t_same, MUT),
    g("pop", t_same + 0.3, pill(84, 158, 192, 34, "one SHA-1 value", CORAL, CORAL, INK, 14, False)),
    g("fade", t_nine, txt(180, 216, "about 9 quintillion SHA-1 runs", 14, LW, weight=600)),
    g("fade", t_nist, pill(40, 226, 280, 30, "NIST: phase out by end of 2030", P, LIME, LIME, 13, False)),
    cap("Rule three broke, not rule one.", t_rule, y=286, color=CORAL),
])

# ---------- 13 a guessable secret ----------
t_bare, t_hundred, t_each, t_73, t_add, t_miss = (T(13, "bare hash", 0.4), T(13, "only one hundred", 2), T(13, "hashes each", 3.6),
                                                  T(13, "seventy three", 5.6), T(13, "Add a", 7.4), T(13, "guesses miss", 10))
assert H.guess_bid(H.plain_commit(H.BID)) == (73, 73) and H.guess_bid(H.salted_commit(H.BID))[0] is None


def chip_xy(b):
    return 17 + ((b - 1) % 10) * 33, 30 + ((b - 1) // 10) * 17


grid = []
for b_ in H.CHOICES:
    x, y = chip_xy(b_)
    grid.append(rect(x, y, 30, 15, P, 3) + txt(x + 15, y + 11.5, str(b_), 12, MUT, code=True))
scan = "".join(g("fade", t_each + (t_73 - t_each) * (k / 72), rect(*chip_xy(k + 1), 30, 15, MID, 3)
                 + txt(chip_xy(k + 1)[0] + 15, chip_xy(k + 1)[1] + 11.5, str(k + 1), 12, LW, code=True)) for k in range(72))
hx, hy = chip_xy(73)
figs["EveryBid"] = "\n".join([
    g("fade", t_bare, txt(180, 18, "Alice's bare hash: " + posted[:8] + "...", 13, LW, code=True)),
    g("fade", t_hundred, "".join(grid)),
    g("out", t_add, scan + g("pop", t_73 + 0.1, rect(hx - 2, hy - 2, 34, 19, CORAL, 4) + txt(hx + 15, hy + 11.5, "73", 12, INK, code=True, weight=600))),
    g("up", t_add, g("fade", t_add, rect(8, 208, 344, 52, P, 10, LIME) + txt(180, 228, "hash( 73 + long random secret )", 13, LW, code=True)
                     + txt(180, 249, H.salted_commit(H.BID)[:16] + "...", 13, LIME, code=True, weight=600))),
    cap("All 100 guesses now miss.", t_miss, y=286),
])

# ---------- 14 back to Alice ----------
t_posts, t_later, t_again, t_keeps, t_coll = (T(14, "posts the hash", 0.4), T(14, "Later", 3.2), T(14, "hash them again", 4.8),
                                              T(14, "secret keeps", 6.4), T(14, "Collision resistance", 8.8))
sealed, swapped = H.salted_commit(H.BID)[:8], H.salted_commit(37)[:8]
assert sealed != swapped
figs["SealAndOpen"] = "\n".join([
    g("fade", t_posts, txt(14, 22, "1. seal", 14, LIME, "start", weight=600)),
    g("up", t_posts, g("fade", t_posts, rect(14, 30, 332, 40, LW, 8) + txt(26, 55, "hash(73 + secret)", 13, G, "start", True)
                       + txt(334, 55, sealed + "...", 14, G, "end", True, 600))),
    g("fade", t_later, txt(14, 98, "2. open later", 14, LIME, "start", weight=600)),
    g("up", t_later, g("fade", t_later, pill(14, 106, 80, 32, "73", P, LIME, LW, 14) + pill(102, 106, 120, 32, "secret", P, LIME, LW, 14))),
    arrow("M230 122 H252", (256, 122, "r"), t_again, LIME),
    g("fade", t_again + 0.3, pill(262, 106, 84, 32, sealed[:6] + "..", P, LIME, LIME, 13)),
    g("pop", t_again + 0.8, txt(304, 156, "\u2713 same", 14, LIME, weight=600)),
    g("fade", t_keeps, txt(14, 180, "secret: Mallory cannot guess", 14, LW, "start", weight=600)),
    g("fade", t_coll, g("shake", t_coll, rect(14, 194, 332, 40, P, 8, CORAL) + txt(26, 219, "swap in 37?", 13, LW, "start", True)
                        + txt(334, 219, "\u2717 " + swapped + "...", 14, CORAL, "end", True, 600))),
    g("fade", t_coll + 0.6, txt(180, 256, "binding: no twins to prepare", 14, CORAL, weight=600)),
    cap("Hidden until opened, then fixed.", t_coll + 1.4, y=288),
])

# ---------- 15 Bitcoin hashes twice ----------
t_btc, t_again, t_result, t_first, t_zeros = (T(15, "runs SHA-256", 0.6), T(15, "then runs", 2.6), T(15, "outcome", 4.2), T(15, "very first", 6), T(15, "ten zeros", 7.6))
first, shown = H.genesis_hashes()
zeros = len(shown) - len(shown.lstrip("0"))
assert zeros == 10 and shown == H.GENESIS_HASH
fields = ["version", "previous hash", "merkle root", "time", "bits", "nonce"]
boxes = []
for i, f in enumerate(fields):
    x, y = 14 + (i % 3) * 112, 28 + (i // 3) * 28
    boxes.append(rect(x, y, 108, 24, MID, 5) + txt(x + 54, y + 16, f, 12, LW))
figs["TwiceHashed"] = "\n".join([
    g("fade", 0.3, txt(180, 18, "first block's header, 80 bytes", 13, MUT) + "".join(boxes)),
    arrow("M180 86 V102", (180, 106, "d"), t_btc, LIME),
    g("fade", t_btc + 0.3, pill(120, 110, 120, 28, "SHA-256", P, LIME, LW, 13)),
    g("fade", t_btc + 0.8, txt(180, 158, first[:24] + "...", 13, MUT, code=True)),
    arrow("M180 166 V180", (180, 184, "d"), t_again, LIME),
    g("fade", t_again + 0.3, pill(120, 188, 120, 28, "SHA-256", P, LIME, LW, 13)),
    g("up", t_result, g("fade", t_result, rect(8, 226, 344, 34, P, 8, LIME)
                        + f'<text class="code" x="180" y="248" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">{shown[:24]}...</text>')),
    g("pop", t_zeros, f'<text class="code" x="180" y="248" text-anchor="middle" font-size="14" font-weight="600" fill="none"><tspan fill="{CORAL}">{shown[:zeros]}</tspan>{shown[zeros:24]}...</text>'
      + txt(180, 280, f"block hash: {zeros} leading zeros", 14, CORAL, weight=600)),
    g("fade", t_result + 0.6, txt(180, 298, "shown with bytes reversed", 12, MUT)),
])

# ---------- 16 Keccak is not SHA-3 ----------
t_eth, t_nist, t_pad, t_empty, t_check = (T(16, "Ethereum uses", 0.4), T(16, "NIST", 2.6), T(16, "adds two", 4.6), T(16, "empty input", 6.8), T(16, "check which", 9))
kk, s3 = H.keccak256_hex(b""), H.sha3_256_hex(b"")


def side(x, name, pad, digest_, color, d_name, d_pad):
    return (g("fade", d_name, rect(x, 46, 168, 200, P, 12, color) + txt(x + 84, 70, name, 14, LW, code=True, weight=600))
            + g("fade", d_pad, txt(x + 84, 96, "first padding byte", 12, MUT) + pill(x + 54, 104, 60, 30, pad, color, color, G if color == LIME else INK, 15))
            + g("up", t_empty, g("fade", t_empty, hexblock(x + 84, 166, digest_[:64], 16, 13, color, 18))))


figs["NotSameThree"] = "\n".join([
    g("fade", t_empty - 0.3, pill(110, 6, 140, 30, 'input: ""', LW, LW, G, 14)),
    side(8, "Keccak-256", f"0x{H.PAD_KECCAK:02x}", kk, LIME, t_eth, t_pad),
    side(184, "SHA3-256", f"0x{H.PAD_SHA3:02x}", s3, CORAL, t_nist, t_pad),
    cap("Same design, different outputs.", t_check, y=278),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
