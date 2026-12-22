"""Generate the bc-proof-of-work short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-proof-of-work/figures.py src/components/shorts/figures/bc-proof-of-work
Every hash, nonce, count and probability comes from sims/*.out, which scripts/lang/check.py
compares with real runs. Animation timings come from the narration's word timings in
public/shorts/bc-proof-of-work/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-proof-of-work"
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
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def find(name, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in read(name)) if m]
    assert out, (name, pattern)
    return out


GEN_NONCE = int(find("vectors", r"genesis nonce (\d+)")[0][0])
GEN_HASH = find("vectors", r"genesis hash (\w+)")[0][0]
GEN_NEXT = find("vectors", r"genesis next (\w+)")[0][0]
GEN_TARGET = find("vectors", r"genesis target (\w+)")[0][0]
GEN_TRIES = int(find("vectors", r"difficulty one tries (\d+)")[0][0])

TOY_TARGET = find("miner", r"target (\w+)")[0][0]
TOY_EXPECT = int(find("miner", r"expected (\d+)")[0][0])
TRIES = {int(n): h for n, h in find("miner", r"try (\d+) (\w+)")}
LAST = {int(n): h for n, h in find("miner", r"last (\d+) (\w+)")}
WIN = int(find("miner", r"win (\d+)")[0][0])

SAMPLES = int(find("odds", r"blocks (\d+)")[0][0])
E1, E2 = map(int, find("odds", r"expected (\d+) (\d+)")[0])
M1, M2 = map(int, find("odds", r"mean (\d+) (\d+)")[0])
LATE, MORE = map(int, find("odds", r"missed (\d+) then (\d+) more")[0])

ADJ = {n: (float(d), float(r), float(m)) for n, d, r, m in find("retarget", r"(\w+) days (\S+) target (\S+) minutes (\S+)")}
NEXT_TARGET = float(find("retarget", r"tenfold next days \S+ target (\S+)")[0][0])
INTERVAL, SPACING, WEEKS, CLAMP = map(int, find("retarget", r"interval (\d+) spacing (\d+) weeks (\d+) clamp (\d+)")[0])
BEFORE = int(find("retarget", r"double before (\d+)")[0][0])
(HB, HEACH, HSUM), = [tuple(map(int, x)) for x in find("work", r"honest blocks (\d+) each (\d+) total (\d+)")]
(MB, MEACH, MSUM), = [tuple(map(int, x)) for x in find("work", r"mallory blocks (\d+) each (\d+) total (\d+)")]

FIRST = find("share", r"first ([ABC ]+)")[0][0].split()
SHARE = {n: (int(p), int(b)) for n, p, b in find("share", r"(\w+) power (\d+) blocks (\d+)")}
TOTAL = int(find("share", r"total (\d+)")[0][0])

ASHARE = int(find("attack", r"share (\d+)")[0][0])
ORDER = find("attack", r"seed \d+ order (\w+)")[0][0]
AH, AM = map(int, find("attack", r"honest (\d+) mallory (\d+)")[0])

CATCH = {int(q): [float(p.split(":")[1]) for p in rest.split()] for q, rest in find("catchup", r"q (\d+) (.+)")}

# The facts the cards say out loud.
assert WIN == 1714 and TRIES[0].startswith("99") and TOY_TARGET.startswith("000f") and LAST[WIN].startswith("000")
assert all(not h.startswith("000") for h in TRIES.values()) and not LAST[WIN - 1].startswith("000")
assert 2.0e9 < GEN_NONCE < 2.1e9 and 4.29e9 < GEN_TRIES < 4.30e9
assert E1 == TOY_EXPECT == 4096 and 3700 < M1 < 4400 and 7500 < M2 < 8800 and 3700 < MORE < 4400
assert (INTERVAL, SPACING, WEEKS, CLAMP, BEFORE) == (2016, 10, 2, 4, 5) and NEXT_TARGET == 0.1
assert ADJ["double"] == (7.0, 0.5, 10.0) and ADJ["tenfold"][1:] == (0.25, 4.0) and ADJ["same"][0] == 14
assert (HB, MB) == (4, 6) and HSUM > MSUM
assert SHARE["Alice"][0] == 50 and SHARE["Bob"][0] == 30 and SHARE["Carol"][0] == 20 and 470 <= SHARE["Alice"][1] <= 530
assert ASHARE == 60 and (AH, AM) == (3, 4) and ORDER.count("H") == 3 and ORDER[0] == "H" and ORDER[-1] == "H"
assert CATCH[10][5] < 0.001 and 0.17 < CATCH[30][5] < 0.19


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


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, r=6, color=CORAL):
    return stroke(f"M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}", color, 3)


def tick(x, y, color=LIME, w=3):
    return stroke(f"M{x - 7} {y} L{x - 2} {y + 5} L{x + 8} {y - 6}", color, w)


def both(*parts):
    return "\n".join(parts)


def short(h, n=8):
    return h[:n] + "\u2026"


def commas(n):
    return f"{n:,}"


figs = {}

# ---------- 1 cover ----------
dots = [(int(TRIES[i][:4], 16) / 0xFFFF, TRIES[i]) for i in range(4)]


def cover_dot(x, v, h, d):
    y = 150 - v * 108
    return g("drop", d, g("fade", d, f'<circle cx="{x}" cy="{y:g}" r="11" fill="{CORAL}"/>' + txt(x, y - 17, h[:4], 14, LW, code=True)))


figs["Cover"] = both(
    g("fade", 0.1, rect(16, 186, 328, 60, MID, 10) + stroke("M16 186 H344", LIME, 3, True) + txt(28, 208, "target", 14, LIME, "start", weight=600)),
    "".join(cover_dot(x, v, h, 0.4 + 0.3 * i) for i, (x, (v, h)) in enumerate(zip((60, 138, 216, 294), dots))),
    g("drop", 1.9, g("fade", 1.9, f'<circle cx="116" cy="222" r="12" fill="{LIME}"/>' + txt(138, 228, short(LAST[WIN]), 18, LW, "start", True, 600))),
    cap("Guess until one lands under.", 2.4, y=278),
)

# ---------- 2 the puzzle ----------
t_hear, t_four, t_six, t_boss, t_which = (T(2, "two chains", 1), T(2, "added four", 3), T(2, "added six", 5.5), T(2, "Nobody is", 7), T(2, "Which chain", 8.5))


def block(x, y, color, label=""):
    ink = INK if color == CORAL else G
    return rect(x, y, 38, 38, color, 7) + (txt(x + 19, y + 24, label, 14, ink, weight=600) if label else "")


hx = [66 + 46 * i for i in range(6)]
figs["TwoChains"] = both(
    g("fade", 0.3, block(10, 108, LW) + txt(29, 166, "shared", 13, MUT)),
    g("fade", t_hear, stroke("M48 118 L66 70", MUT) + stroke("M48 136 L66 184", MUT)),
    "".join(g("pop", t_four + 0.2 * i, (stroke(f"M{hx[i] - 8} 70 H{hx[i]}", MUT) if i else "") + block(hx[i], 51, LIME, str(i + 1))) for i in range(4)),
    g("fade", t_four, txt(66, 40, "honest: four more", 14, LIME, "start", weight=600)),
    "".join(g("pop", t_six + 0.18 * i, (stroke(f"M{hx[i] - 8} 184 H{hx[i]}", MUT) if i else "") + block(hx[i], 165, CORAL, str(i + 1))) for i in range(6)),
    g("fade", t_six, txt(66, 224, "Mallory's: six more", 14, CORAL, "start", weight=600)),
    g("fade", t_boss, pill(118, 243, 124, 36, "your node", P, LW, LW, 14)),
    g("pop", t_which, txt(96, 272, "?", 30, LIME, weight=600) + txt(264, 272, "?", 30, CORAL, weight=600)),
)

# ---------- 4 the nonce ----------
t_part, t_comp, t_paid, t_spare, t_change, t_hash, t_diff, t_fail, t_else = (
    T(4, "costly", 1), T(4, "Miners compete", 2.5), T(4, "paid", 4), T(4, "spare field", 5.5), T(4, "Change it", 7),
    T(4, "hash the header", 8), T(4, "completely different", 9.5), T(4, "If every", 11), T(4, "something else", 13))
step = max((t_fail - t_change) / 3, 0.9)
times = [t_change + step * i for i in range(1, 4)]
nonce_vals, hash_vals = [], []
for i in range(4):
    v = txt(286, 121, str(i), 20, G, code=True, weight=600)
    h = txt(180, 224, short(TRIES[i], 16), 17, LW, code=True, weight=600)
    if i == 0:
        nonce_vals.append(g("out", times[0], v))
        hash_vals.append(during(t_hash, times[0], h))
    elif i < 3:
        nonce_vals.append(during(times[i - 1], times[i], v))
        hash_vals.append(during(times[i - 1] + 0.25, times[i], h))
    else:
        nonce_vals.append(g("fade", times[2], v))
        hash_vals.append(g("fade", times[2] + 0.25, h))


def field(x, y, w, label, value="", color=MID, ink=MUT):
    return rect(x, y, w, 46, color, 8) + txt(x + w / 2, y + 19, label, 13, ink) + (txt(x + w / 2, y + 37, value, 13, ink, code=True) if value else "")


figs["NonceChanges"] = both(
    g("fade", 0.2, rect(8, 34, 344, 112, P, 12, MID) + txt(20, 24, "block header", 14, LW, "start", weight=600)),
    g("fade", 0.4, field(18, 44, 158, "parent hash") + field(184, 44, 158, "Merkle root") + field(18, 96, 158, "time, target, version")),
    g("fade", 0.6, rect(230, 90, 112, 48, LW, 8)),
    g("pop", t_spare, rect(228, 88, 116, 52, "none", 9, LIME, 3)),
    g("fade", 0.6, txt(224, 119, "nonce", 14, LW, "end", weight=600)),
    "".join(nonce_vals),
    g("pop", t_paid, txt(346, 24, "winner gets coins + fees", 13, LIME, "end", weight=600)),
    arrow("M180 150 V170", 180, 170, "d", t_hash, LIME, 3),
    g("fade", t_hash, rect(94, 174, 172, 24, MID, 12) + txt(180, 191, "double SHA-256", 13, LW)),
    g("fade", t_hash, rect(32, 204, 296, 30, P, 8, MID)),
    "".join(hash_vals),
    g("fade", t_fail, txt(180, 256, "all nonces fail?", 13, CORAL, weight=600)),
    g("pop", t_else, rect(184, 44, 158, 46, "none", 8, CORAL, 3) + txt(263, 81, "change this", 13, CORAL, weight=600)),
    g("fade", t_else, txt(180, 278, "change something else, start over", 14, LIME, weight=600)),
)

# ---------- 5 under the line ----------
t_num, t_only, t_target, t_dice, t_under = (T(5, "very large number", 1), T(5, "only counts", 3), T(5, "called the target", 5),
                                             T(5, "rolling dice", 6.5), T(5, "under a line", 8))


def spot(x, v):
    return x, 184 - v * 140


def miss_dot(x, v, h, d):
    x, y = spot(x, v)
    return g("drop", d, g("fade", d, f'<circle cx="{x:g}" cy="{y:g}" r="10" fill="{CORAL}"/>' + txt(x, y - 16, h[:4], 14, LW, code=True)))


when = [t_num, t_num + 0.6, t_dice, t_dice + 0.5]
figs["UnderLine"] = both(
    g("fade", 0.1, stroke("M34 262 V22", MUT) + stroke("M28 30 L34 20 L40 30", MUT) + txt(46, 22, "bigger hash", 13, MUT, "start") + txt(34, 280, "0", 13, MUT)),
    g("fade", t_target, rect(36, 200, 316, 62, MID, 8) + stroke("M34 200 H352", LIME, 3, True) + txt(346, 218, "target", 14, LIME, "end", weight=600)),
    "".join(miss_dot(x, v, h, d) for x, (v, h), d in zip((88, 158, 232, 304), dots, when)),
    g("pop", t_only, txt(268, 22, "read as a number", 14, LW, weight=600)),
    g("drop", t_under, g("fade", t_under, f'<circle cx="100" cy="238" r="12" fill="{LIME}"/>' + txt(122, 244, short(LAST[WIN]), 17, LW, "start", True, 600))),
    g("pop", t_under + 0.4, tick(262, 238) + txt(280, 244, "counts", 14, LIME, "start", weight=600)),
    cap("Not to scale.", 0.6, y=292, color=MUT, fs=12),
)

# ---------- 6 the walk ----------
t_toy, t_n0, t_n1, t_n23, t_keep, t_win, t_zeros, t_ok = (
    T(6, "toy miner", 0.6), T(6, "Nonce zero", 2.5), T(6, "Nonce one misses", 4), T(6, "and so do", 5), T(6, "keeps going", 6.5),
    T(6, "At nonce", 8), T(6, "starts with", 11.5), T(6, "under the target", 14))


def try_row(y, nonce, h, ok=False):
    bg = rect(8, y, 344, 28, LIME if ok else P, 6)
    ink = G if ok else LW
    body = bg + txt(20, y + 19, commas(nonce), 14, ink, "start", True, 600) + txt(96, y + 19, short(h, 20), 14, ink, "start", True)
    return body + (tick(328, y + 14, G) if ok else cross(328, y + 14, 5))


ys = [50, 82, 114, 146]
figs["GuessWalk"] = both(
    g("fade", t_toy, txt(20, 20, "must be at or below", 13, MUT, "start") + txt(20, 40, short(TOY_TARGET, 20), 14, LIME, "start", True, 600)),
    g("fade", t_toy, txt(346, 20, "about 1 in " + commas(TOY_EXPECT), 13, MUT, "end")),
    g("up", t_n0, g("fade", t_n0, try_row(ys[0], 0, TRIES[0]))),
    g("up", t_n1, g("fade", t_n1, try_row(ys[1], 1, TRIES[1]))),
    g("up", t_n23, g("fade", t_n23, try_row(ys[2], 2, TRIES[2]))),
    g("up", t_n23 + 0.5, g("fade", t_n23 + 0.5, try_row(ys[3], 3, TRIES[3]))),
    g("fade", t_keep, txt(180, 196, "\u22ee", 22, MUT) + txt(200, 194, commas(WIN - 4) + " more misses", 14, CORAL, "start", weight=600)),
    g("up", t_win, g("fade", t_win, try_row(208, WIN, LAST[WIN], True))),
    g("pop", t_zeros, rect(93, 209, 31, 26, "none", 5, G, 2.5)),
    g("pop", t_ok, pill(80, 248, 200, 32, "under the target", P, LIME, LIME, 15)),
)

# ---------- 7 misses add nothing ----------
t_back, t_try, t_fresh, t_toy, t_avg, t_miss, t_still = (
    T(7, "work backwards", 1), T(7, "only way", 3), T(7, "fresh roll", 4.5), T(7, "In our toy", 8), T(7, "on average", 9.5),
    T(7, "already missed", 11), T(7, "still needed", 13))
marks = []
for i in range(36):
    x, y = 26 + (i % 12) * 28, 60 + (i // 12) * 26
    marks.append(g("pop", t_fresh + 0.06 * i, rect(x - 11, y - 11, 22, 22, P, 5) + cross(x, y, 5)))
BW = 320
figs["NoProgress"] = both(
    g("fade", t_back, txt(20, 22, "hash", 14, LW, "start", True, 600) + stroke("M110 17 H68", CORAL, 3) + stroke("M76 11 L68 17 L76 23", CORAL, 3)
      + cross(90, 17, 7) + txt(122, 22, "no way back to a nonce", 14, CORAL, "start", weight=600)),
    "".join(marks),
    g("fade", t_toy, txt(20, 150, "tries for a new miner", 14, LW, "start", weight=600)),
    g("grow", t_avg, rect(20, 158, BW * M1 / max(M1, MORE), 24, LIME, 6)),
    g("fade", t_avg + 0.6, txt(30, 175, "about " + commas(M1), 14, G, "start", True, 600)),
    g("fade", t_miss, txt(20, 210, f"more tries after {commas(E1)} misses", 14, LW, "start", weight=600)),
    g("grow", t_still, rect(20, 218, BW * MORE / max(M1, MORE), 24, LIME, 6)),
    g("fade", t_still + 0.6, txt(30, 235, "still about " + commas(MORE), 14, G, "start", True, 600)),
    cap("No miner is ever \u201cdue\u201d.", t_still + 1.0, y=278),
)

# ---------- 8 find and check ----------
t_first, t_check, t_hashes, t_find = T(8, "very first", 0.6), T(8, "To check", 3.5), T(8, "hashes that header", 4.5), T(8, "Finding", 7)
counter_at = [t_first, t_first + 0.45, t_first + 0.9, t_first + 1.35]
counter = [during(a, b, txt(180, 74, commas(n), 26, MUT, code=True, weight=600))
           for n, a, b in zip((1, 4096, 1_000_000, 500_000_000), [0.1] + counter_at, counter_at)]
counter.append(g("pop", counter_at[-1] + 0.3, txt(180, 74, commas(GEN_NONCE), 26, LW, code=True, weight=600)))
figs["FindCheck"] = both(
    g("fade", 0.1, rect(8, 8, 344, 112, P, 12, MID) + txt(20, 32, "find: the miner guesses", 14, CORAL, "start", weight=600)),
    "".join(counter),
    g("fade", 0.2, txt(180, 94, "the nonce in Bitcoin's first block", 13, MUT)),
    g("fade", t_find, txt(180, 112, f"about {GEN_TRIES / 1e9:.1f} billion tries on average", 13, CORAL, weight=600)),
    g("fade", t_check, rect(8, 134, 344, 122, P, 12, LIME) + txt(20, 158, "check: your node", 14, LIME, "start", weight=600)),
    g("up", t_hashes, g("fade", t_hashes, pill(20, 170, 84, 34, "header", LW, LW, G, 14))),
    arrow("M108 187 H132", 136, 187, "r", t_hashes + 0.2, LIME, 3),
    g("fade", t_hashes + 0.4, txt(144, 183, "double SHA-256", 13, MUT, "start") + txt(144, 202, short(GEN_HASH, 18), 14, LW, "start", True, 600)),
    g("fade", t_hashes + 0.8, txt(20, 232, "target", 13, MUT, "start") + txt(144, 232, short(GEN_TARGET, 18), 14, LIME, "start", True, 600)),
    g("pop", t_hashes + 1.2, tick(328, 226) + txt(20, 250, "hash is not above target", 13, LIME, "start", weight=600)),
    cap("Hard to find, easy to check.", t_find + 0.9, y=284),
)

# ---------- 9 lower target ----------
t_fewer, t_half, t_twice, t_toy, t_two, t_diff = (T(9, "fewer hashes", 1.5), T(9, "in half", 3.5), T(9, "twice as many", 5.5),
                                                  T(9, "In our toy", 7), T(9, "eight thousand", 9), T(9, "difficulty", 11))
TOP, BOT = 44, 240
half_y = BOT - 60
figs["LowerTarget"] = both(
    g("fade", 0.1, rect(24, TOP, 96, BOT - TOP, P, 10, MID) + txt(72, 30, "all hashes", 13, MUT)),
    g("out", t_half + 0.2, rect(24, BOT - 120, 96, 120, LIME, 10) + txt(72, BOT - 52, "passes", 14, G, weight=600)),
    g("fade", t_half + 0.4, rect(24, half_y, 96, 60, LIME, 10) + txt(72, half_y + 35, "passes", 14, G, weight=600)),
    g("fade", t_fewer, stroke(f"M18 {BOT - 120} H126", LW, 2, True)),
    move(t_fewer, t_half + 0.2, 0, -60, stroke(f"M18 {half_y} H134", CORAL, 3)
         + during(t_fewer, t_half + 0.2, txt(72, half_y - 8, "target", 13, CORAL, weight=600))
         + g("fade", t_half + 0.6, txt(72, half_y - 8, "new target", 13, CORAL, weight=600))),
    g("fade", t_twice, txt(246, 30, "average tries per block", 13, MUT)),
    g("fade", t_toy, rect(170, BOT - 90, 66, 90, LW, 8) + txt(203, BOT - 98, commas(M1), 16, LW, code=True, weight=600) + txt(203, BOT + 18, "target", 13, MUT)),
    g("up", t_two, g("fade", t_two, rect(258, BOT - round(90 * M2 / M1), 66, round(90 * M2 / M1), CORAL, 8)
      + txt(291, BOT - round(90 * M2 / M1) - 8, commas(M2), 16, CORAL, code=True, weight=600) + txt(291, BOT + 18, "half target", 13, MUT))),
    cap("Lower target, higher difficulty.", t_diff, y=286),
)

# ---------- 10 on pace ----------
t_aim, t_every, t_check, t_two, t_fast, t_slow = (T(10, "one block", 1), T(10, "Every two thousand", 3.5), T(10, "how long", 5.5),
                                                  T(10, "Two weeks", 7.5), T(10, "came faster", 9.5), T(10, "If slower", 11))
minis = []
for i in range(48):
    x, y = 14 + (i % 24) * 14, 52 + (i // 24) * 18
    minis.append(g("pop", t_every + 0.025 * i, rect(x, y, 11, 13, LW, 2)))


def outcome(y, when, then, color, d):
    return g("up", d, g("fade", d, rect(8, y, 344, 36, P, 8, color) + txt(20, y + 23, when, 14, LW, "start", weight=600)
                        + txt(340, y + 23, then, 14, color, "end", weight=600)))


figs["OnPace"] = both(
    g("fade", t_aim, txt(14, 24, f"goal: a block about every {SPACING} minutes", 14, LW, "start", weight=600)),
    "".join(minis),
    g("fade", t_every + 1.2, txt(14, 112, commas(INTERVAL) + " blocks", 14, LIME, "start", weight=600)),
    g("fade", t_check, stroke("M14 122 H346", MUT) + stroke("M14 116 V128 M346 116 V128", MUT) + txt(346, 112, "how long did they take?", 13, MUT, "end")),
    outcome(140, f"took {WEEKS} weeks", "target stays", LIME, t_two),
    outcome(184, "took less", "target drops: harder", CORAL, t_fast),
    outcome(228, "took more", "target rises: easier", LW, t_slow),
    cap("Each node computes it alone.", t_slow + 1.0, y=288),
)

# ---------- 11 double the power ----------
t_dbl, t_five, t_week, t_half, t_ten = (T(11, "double", 1), T(11, "every five minutes", 3), T(11, "one week", 6),
                                        T(11, "cut in half", 8), T(11, "return to ten", 10))


def mx(m):
    return 40 + m * 20


def marker(m, color):
    return f'<path d="M{mx(m)} 142 l-9 -14 h18 z" fill="{color}"/>' + txt(mx(m), 122, f"{m} min", 14, color, weight=600)


figs["DoublePower"] = both(
    g("fade", 0.1, txt(14, 22, "mining power", 13, MUT, "start") + rect(14, 30, 160, 24, LW, 6)),
    g("grow", t_dbl, rect(178, 30, 160, 24, CORAL, 6)),
    g("fade", t_dbl + 0.6, txt(258, 47, "doubled", 14, INK, weight=600)),
    g("fade", 0.2, txt(14, 92, "time per block", 13, MUT, "start") + stroke(f"M{mx(0)} 150 H{mx(15)}", MID, 6)
      + "".join(stroke(f"M{mx(m)} 144 V156", MUT) + txt(mx(m), 172, str(m), 13, MUT) for m in (0, 5, 10, 15))),
    during(0.3, t_five, marker(SPACING, LIME)),
    during(t_five + 0.2, t_ten, marker(BEFORE, CORAL)),
    g("pop", t_ten + 0.25, marker(SPACING, LIME)),
    g("fade", 0.4, txt(14, 204, commas(INTERVAL) + " blocks take", 14, LW, "start", weight=600)),
    during(0.4, t_week, txt(346, 204, f"{WEEKS} weeks", 15, LW, "end", weight=600)),
    g("fade", t_week + 0.25, txt(346, 204, f"{ADJ['double'][0] / 7:g} week", 15, CORAL, "end", weight=600)),
    g("fade", 0.5, txt(14, 232, "target", 13, MUT, "start")),
    g("out", t_half, rect(14, 240, 324, 18, LIME, 5)),
    g("fade", t_half + 0.2, rect(14, 240, 324, 18, "none", 5, MUT, 1.5, True) + rect(14, 240, 162, 18, LIME, 5) + txt(95, 254, "half", 13, G, weight=600)),
    cap("Twice the power, half the target.", t_ten + 0.6, y=286),
)

# ---------- 12 the limit ----------
t_one, t_four, t_ten, t_quarter, t_still, t_next = (T(12, "One adjustment", 0.6), T(12, "four times", 2), T(12, "ten times", 4),
                                                    T(12, "to a quarter", 6), T(12, "still arrive", 7.5), T(12, "next adjustment", 9.5))
W = 320
figs["StepLimit"] = both(
    g("fade", 0.1, txt(20, 22, "target now", 13, MUT, "start") + rect(20, 30, W, 26, LW, 6)),
    g("fade", t_four, pill(208, 2, 140, 24, f"max {CLAMP}\u00d7 per step", P, CORAL, CORAL, 13)),
    g("fade", t_ten, txt(20, 88, "power is 10\u00d7, so fair target is", 13, MUT, "start") + rect(20, 96, W / 10, 26, "none", 6, CORAL, 2, True)
      + txt(20 + W / 10 + 10, 114, "one tenth", 14, CORAL, "start", weight=600)),
    g("fade", t_quarter - 0.4, txt(20, 154, "allowed this time", 13, MUT, "start")),
    g("grow", t_quarter, rect(20, 162, W / 4, 26, LIME, 6)),
    g("fade", t_quarter + 0.6, txt(20 + W / 4 + 10, 180, "one quarter", 14, LIME, "start", weight=600)),
    g("pop", t_still, pill(60, 208, 240, 40, f"blocks every {ADJ['tenfold'][2]:g} minutes", P, LW, LW, 16)),
    g("fade", t_next, txt(180, 280, "the next step closes the gap", 14, LIME, weight=600)),
)

# ---------- 13 share of power ----------
t_six, t_fake, t_alice, t_toy, t_half, t_small = (T(13, "lottery ticket", 1), T(13, "fake names", 4), T(13, "Alice makes", 5.5),
                                                  T(13, "toy run", 9), T(13, "about half", 11), T(13, "Small miners", 12.5))
COL = {"A": (LIME, G), "B": (LW, G), "C": (MID, LW)}
chips = []
for i, c in enumerate(FIRST):
    x, y = 14 + (i % 10) * 34, 110 + (i // 10) * 30
    fill, ink = COL[c]
    chips.append(g("pop", t_toy + 0.06 * i, rect(x, y, 28, 24, fill, 6) + txt(x + 14, y + 17, c, 14, ink, weight=600)))


def legend(y, name, d):
    power, got = SHARE[name]
    fill, _ = COL[name[0]]
    return (g("fade", d, txt(14, y + 14, name, 14, LW, "start", weight=600) + rect(78, y, 150, 18, P, 4))
            + g("grow", d + 0.1, rect(78, y, 150 * got / TOTAL * 1.6, 18, fill, 4))
            + g("fade", d + 0.6, txt(346, y + 14, f"{commas(got)} blocks", 14, LW, "end", weight=600)))


figs["PowerShare"] = both(
    g("fade", 0.3, txt(14, 22, "share of all guesses", 13, MUT, "start")),
    g("grow", t_alice, rect(14, 32, 165, 40, LIME, 6)),
    g("fade", t_alice + 0.2, txt(96, 57, "Alice 50%", 14, G, weight=600)),
    g("fade", t_alice + 0.8, rect(181, 32, 98, 40, LW, 6) + txt(230, 57, "Bob 30%", 14, G, weight=600)),
    g("fade", t_alice + 1.4, rect(281, 32, 65, 40, MID, 6) + txt(313, 57, "Carol 20%", 12, LW, weight=600)),
    g("fade", t_toy, txt(14, 100, "who found the first 30 blocks", 13, MUT, "start")),
    "".join(chips),
    g("fade", t_half - 0.3, txt(346, 210, f"all {commas(TOTAL)} blocks", 13, MUT, "end")),
    legend(218, "Alice", t_half),
    legend(244, "Bob", t_small),
    legend(270, "Carol", t_small + 0.4),
    g("pop", t_fake, txt(346, 22, "new names add none", 13, CORAL, "end", weight=600)),
)

# ---------- 14 most work ----------
t_back, t_share, t_more, t_adj, t_diff, t_four, t_total = (
    T(14, "Back to", 0.6), T(14, "share one target", 2.5), T(14, "more work", 4), T(14, "across an adjustment", 6),
    T(14, "different targets", 7.5), T(14, "four hard", 9), T(14, "most total", 11.5))


def wblock(x, y, w, h, color, n, d):
    return g("pop", d, rect(x, y, w, h, color, 7) + txt(x + w / 2, y + h / 2 + 5, commas(n), 13, G if color == LIME else INK, code=True, weight=600))


figs["MostWork"] = both(
    g("fade", 0.1, txt(346, 14, "toy numbers", 12, MUT, "end")),
    g("fade", t_back, txt(14, 36, "honest: 4 hard blocks", 14, LIME, "start", weight=600)),
    "".join(wblock(14 + 56 * i, 46, 50, 50, LIME, HEACH, t_back + 0.2 * i) for i in range(HB)),
    g("fade", t_back + 0.4, txt(14, 130, "Mallory: 6 easy blocks", 14, CORAL, "start", weight=600)),
    "".join(wblock(14 + 56 * i, 140, 50, 30, CORAL, MEACH, t_back + 0.6 + 0.15 * i) for i in range(MB)),
    g("fade", t_diff, txt(346, 80, "lower", 13, LIME, "end", weight=600) + txt(346, 96, "target", 13, LIME, "end", weight=600)),
    g("fade", t_four - 0.4, txt(14, 196, "total work (expected tries)", 13, MUT, "start")),
    g("grow", t_four, rect(14, 204, 240, 24, LIME, 6)),
    g("fade", t_four + 0.6, txt(262, 221, commas(HSUM), 15, LIME, "start", True, 600)),
    g("grow", t_four + 0.5, rect(14, 234, 240 * MSUM / HSUM, 24, CORAL, 6)),
    g("fade", t_four + 1.1, txt(14 + 240 * MSUM / HSUM + 8, 251, commas(MSUM), 15, CORAL, "start", True, 600)),
    g("pop", t_total, tick(328, 217) + txt(180, 285, "nodes pick the most work", 15, LW, weight=600)),
)

# ---------- 15 the majority attack ----------
t_pays, t_secret, t_most, t_grows, t_three, t_ships, t_pub, t_switch, t_gone, t_keys = (
    T(15, "pays Bob", 0.6), T(15, "secretly mines", 2), T(15, "most of the power", 5), T(15, "grows faster", 6.5),
    T(15, "three confirmations", 8), T(15, "ships", 9.5), T(15, "publishes", 11), T(15, "every node switches", 12.5),
    T(15, "payment is gone", 14), T(15, "still cannot", 15.5))
h_at = [t_pays, t_secret, t_three]
m_at = [t_secret + 0.8, t_most, t_most + 0.7, t_grows]
assert m_at == sorted(m_at)
hbx = [56 + 68 * i for i in range(3)]
mbx = [56 + 68 * i for i in range(4)]


def ablock(x, y, color, top, bottom, ink):
    return rect(x, y, 60, 46, color, 8) + txt(x + 30, y + 19, top, 13, ink, weight=600) + txt(x + 30, y + 37, bottom, 12, ink)


honest_lane = [g("pop", h_at[i], (stroke(f"M{hbx[i] - 8} 67 H{hbx[i]}", MUT) if i else "")
                 + ablock(hbx[i], 44, LIME, "to Bob" if i == 0 else "block", f"conf {i + 1}", G)) for i in range(3)]
secret = [g("pop", m_at[i], (stroke(f"M{mbx[i] - 8} 161 H{mbx[i]}", MUT) if i else "")
            + g("out", t_pub, rect(mbx[i], 138, 60, 46, P, 8, CORAL, 2, True))
            + g("fade", t_pub + 0.2, rect(mbx[i], 138, 60, 46, CORAL, 8))
            + txt(mbx[i] + 30, 157, "to self" if i == 0 else "block", 13, LW, weight=600) + txt(mbx[i] + 30, 175, str(i + 1), 12, LW)) for i in range(4)]
# After the reveal the labels sit on coral, so draw dark ink on top.
ink = "".join(txt(mbx[i] + 30, 157, "to self" if i == 0 else "block", 13, INK, weight=600) + txt(mbx[i] + 30, 175, str(i + 1), 12, INK) for i in range(4))
figs["MajorityUndo"] = both(
    g("fade", 0.1, rect(8, 92, 40, 46, LW, 8) + stroke("M48 104 L56 68", MUT) + stroke("M48 126 L56 160", MUT)),
    g("fade", t_pays, txt(56, 34, "what everyone sees", 13, LIME, "start", weight=600)),
    g("gone", t_switch, "".join(honest_lane)),
    g("fade", t_secret, g("out", t_pub, txt(56, 202, "Mallory's secret branch", 13, CORAL, "start", weight=600))),
    "".join(secret),
    g("fade", t_pub + 0.2, ink + txt(56, 202, "published: 4 beats 3", 14, CORAL, "start", weight=600)),
    g("pop", t_ships, pill(262, 46, 90, 42, "bike sent", P, LW, LW, 13)),
    g("fade", t_gone, stroke("M60 52 L112 82 M112 52 L60 82", CORAL, 4)),
    g("pop", t_gone + 0.3, txt(180, 232, "Bob's payment is gone", 16, CORAL, weight=600)),
    g("fade", t_keys, pill(60, 244, 240, 28, "your keys still sign only for you", P, LIME, LIME, 13)),
    cap(f"toy run: Mallory has {ASHARE}% of the power", 0.4, y=292, color=MUT, fs=12),
)

# ---------- 16 under half ----------
t_waits, t_five, t_paper, t_ten, t_thousand, t_thirty, t_eighteen = (
    T(16, "waits until", 0.6), T(16, "five blocks", 2), T(16, "computes", 4), T(16, "ten percent", 6),
    T(16, "one in a thousand", 7.5), T(16, "thirty percent", 9), T(16, "eighteen in", 11))
BASE, H = 232, 170


def bar(x, v, color, d):
    h = max(v * H, 2)
    return g("up", d, g("fade", d, rect(x, BASE - h, 20, h, color, 3)))


groups = []
for z in range(6):
    x = 32 + z * 54
    groups.append(g("fade", t_waits + 0.1 * z, txt(x + 21, BASE + 20, str(z), 14, LW, weight=600)))
    groups.append(bar(x, CATCH[10][z], LIME, t_ten + 0.15 * z))
    groups.append(bar(x + 22, CATCH[30][z], CORAL, t_thirty + 0.15 * z))
figs["UnderHalf"] = both(
    g("fade", 0.1, txt(14, 20, "chance Mallory still catches up", 14, LW, "start", weight=600) + stroke(f"M24 {BASE} H348", MUT)),
    g("fade", t_waits, txt(180, BASE + 40, "blocks on top of the payment", 13, MUT)),
    "".join(groups),
    g("pop", t_five, rect(298, BASE + 4, 46, 22, "none", 6, LW, 2)),
    g("fade", t_ten, rect(118, 36, 14, 14, LIME, 3) + txt(138, 48, "10% of the power", 13, LW, "start")),
    g("fade", t_thirty, rect(118, 58, 14, 14, CORAL, 3) + txt(138, 70, "30% of the power", 13, LW, "start")),
    g("pop", t_thousand, txt(286, 118, f"{CATCH[10][5] * 100:.2f}%", 15, LIME, weight=600) + stroke(f"M290 126 L312 {BASE - 8}", LIME, 1.5, True)),
    g("pop", t_eighteen, txt(336, BASE - CATCH[30][5] * H - 12, f"{CATCH[30][5] * 100:.0f}%", 17, CORAL, weight=600)),
    cap("Waiting lowers it, never to zero.", t_eighteen + 0.8, y=292),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
