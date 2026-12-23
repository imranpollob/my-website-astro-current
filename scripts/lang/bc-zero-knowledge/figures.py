"""Generate the bc-zero-knowledge short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-zero-knowledge/figures.py src/components/shorts/figures/bc-zero-knowledge
Every number comes from sims/*.out (checked by scripts/lang/check.py) or from the shared sims/_zk.py.
Animation timings come from the narration's word timings in public/shorts/bc-zero-knowledge/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-zero-knowledge"
sys.path.append(os.path.join(HERE, "sims"))
import _zk  # noqa: E402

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


CAVE, SCH, FS = read("cave.out"), read("schnorr.out"), read("fiat_shamir.out")
RUN = [(w, c, v) for _, w, c, v in find(CAVE, r"round (\d) walked (\w+) called (\w+) (pass|caught)")]
ODDS = {int(n): int(k) for n, k in find(CAVE, r"odds rounds (\d+) one_in (\d+)")}
TAKES = find(CAVE, r"takes (.*)")[0][0].split()
SECRET, PUB = map(int, find(SCH, r"secret (\d+) public (\d+)")[0])
NONCE, COMMIT = map(int, find(SCH, r"commit v (\d+) V (\d+)")[0])
CHAL = int(find(SCH, r"challenge (\d+)")[0][0])
RESP = int(find(SCH, r"response (\d+)")[0][0])
GR, AC, CHECK = map(int, find(SCH, r"verify g\^r (\d+) times A\^c (\d+) equals (\d+)")[0])
FG, FR, FV, ASKED = map(int, find(SCH, r"faker guess (\d+) response (\d+) commitment (\d+) asked (\d+) fails")[0])
RV, RC, RR, RC2, RR2, REC = map(int, find(SCH, r"reuse V (\d+) c (\d+) r (\d+) c2 (\d+) r2 (\d+) recovered (\d+)")[0])
HC, HR = map(int, find(FS, r"honest V \d+ c (\d+) r (\d+)")[0])
BC, BR, BV = map(int, find(FS, r"no_commitment c (\d+) r (\d+) V (\d+) .*")[0])
TRIES = int(find(FS, r"offline_grind first_success_after (\d+) tries, .*")[0][0])
assert [v for *_, v in RUN] == ["pass", "pass", "caught"] and REC == SECRET and CHECK == COMMIT == RV
assert (NONCE - SECRET * CHAL) % _zk.Q == RESP and _zk.public(SECRET) == PUB
assert TAKES.count("pass") == 5 and ODDS[10] == 1024


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, head=False):
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="h"' if head else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def cap(s, t, y=282, color=LIME, fs=15):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


def chip(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 9, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def arrow(x1, y1, x2, y2, color=LW, t=None, sw=2.5):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)
    hx2, hy2 = x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5)
    style = f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    line = f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" {style}/>'
    tip = f'<path d="M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}" {style}/>'
    if t is None:
        return line + tip
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" {style}/>'
            + g("fade", t + 0.45, tip))


def tick(x, y, color=LIME, s=1.0):
    return f'<path d="M{x - 7 * s:g} {y:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}" fill="none" stroke="{color}" stroke-width="{3.5 * s:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, color=CORAL, s=1.0):
    return f'<path d="M{x - 6 * s:g} {y - 6 * s:g} l{12 * s:g} {12 * s:g} M{x + 6 * s:g} {y - 6 * s:g} l{-12 * s:g} {12 * s:g}" fill="none" stroke="{color}" stroke-width="{3.5 * s:g}" stroke-linecap="round"/>'


def who(x, y, letter, color, r=12):
    """A person as a round token with an initial."""
    ink = INK if color == CORAL else G
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{color}" stroke="{G}" stroke-width="2"/>' + txt(x, y + 5, letter, 14, ink, weight=700)


def bubble(x, y, s, color=LW, ink=G, fs=13, tail="down"):
    w = len(s) * fs * 0.56 + 18
    body = rect(x - w / 2, y - 14, w, 26, color, 13)
    if tail == "down":
        body += f'<path d="M{x - 6:g} {y + 11:g} L{x:g} {y + 19:g} L{x + 6:g} {y + 11:g} Z" fill="{color}"/>'
    if tail == "up":
        body += f'<path d="M{x - 6:g} {y - 13:g} L{x:g} {y - 21:g} L{x + 6:g} {y - 13:g} Z" fill="{color}"/>'
    return body + txt(x, y + 4, s, fs, ink, weight=600)


def walk(points, times, token):
    """token(x, y) is drawn at the last point; nested move groups walk it there from the first."""
    inner = token(*points[-1])
    for (x0, y0), (x1, y1), t in zip(points, points[1:], times):
        inner = g("move", t, inner, f";--dx:{x0 - x1:g}px;--dy:{y0 - y1:g}px")
    return inner


def steps(t0, n, gap=0.42):
    return [t0 + gap * i for i in range(n)]


# ---------- the cave, seen from above ----------
E, F, L1, L2, L3 = (180, 244), (180, 200), (100, 184), (80, 122), (114, 74)
D, R3, R2, R1 = (180, 60), (246, 74), (280, 122), (260, 184)


class Cave:
    def __init__(self, scale=1.0, cx=180.0, top=42.0, width=34):
        self.s, self.cx, self.top, self.w = scale, cx, top, width * scale

    def p(self, pt):
        return (round(self.cx + (pt[0] - 180) * self.s, 1), round(self.top + (pt[1] - 42) * self.s, 1))

    def corridor(self):
        def line(pts):
            return "M" + " L".join(f"{x:g} {y:g}" for x, y in map(self.p, pts))
        d = " ".join([line([E, F]), line([F, L1, L2, L3, D, R3, R2, R1, F])])
        return f'<path d="{d}" fill="none" stroke="{MID}" stroke-width="{self.w:g}" stroke-linecap="round" stroke-linejoin="round"/>'

    def door(self, color=CORAL):
        x, y = self.p(D)
        return rect(x - 5 * self.s, y - self.w / 2 - 3, 10 * self.s, self.w + 6, color, 2)

    def doorframe(self):
        x, y = self.p(D)
        h = self.w / 2 + 3
        return "".join(rect(x - 6 * self.s, yy, 12 * self.s, 5, LW, 1) for yy in (y - h - 4, y + h - 1))


figs = {}
big = Cave()


def peggy(x, y):
    return who(x, y, "P", LIME)


def victor(x, y):
    return who(x, y, "V", LW)


def mallory(x, y):
    return who(x, y, "M", CORAL)


# ---------- cover ----------
figs["Cover"] = (big.corridor() + big.door() + big.doorframe()
                 + txt(180, 25, "magic door", 13, MUT)
                 + peggy(*big.p(L2)) + victor(*big.p(F))
                 + g("pop", 0.5, bubble(180, 154, "right side!", LW, G, 14))
                 + g("pop", 1.0, bubble(58, 74, "I know it", LIME, G))
                 + txt(180, 286, "knows it, never says it", 16, LIME, weight=600))

# ---------- card 2: prove it, but do not tell ----------
t_door, t_says, t_want, t_leak, t_keep = (T(2, "door", 0.8), T(2, "Peggy says", 2.5), T(2, "Victor wants", 3.8),
                                         T(2, "Victor learns", 6.0), T(2, "Can Peggy", 7.5))
figs["ProveQuietly"] = (
    big.corridor() + big.doorframe() + g("drop", t_door, g("fade", t_door, big.door()))
    + g("fade", t_door, txt(180, 25, "opens only to a secret phrase", 13, MUT))
    + peggy(*big.p(F)) + victor(*big.p(E))
    + during(t_says, t_leak - 0.8, bubble(100, 156, "I know it", LIME, G, 14, "none"))
    + during(t_want, t_leak - 0.8, bubble(272, 236, "prove it!", LW, G, 14, "none"))
    # said out loud: the phrase travels to Victor
    + g("fade", t_leak - 0.8, g("move", t_leak, bubble(284, 244, "open sesame", CORAL, INK, 13, "none"), ";--dx:-184px;--dy:-88px"))
    + g("pop", t_leak + 0.5, txt(284, 278, "now Victor has it", 13, CORAL, weight=600))
    + g("pop", t_keep, txt(180, 143, "?", 46, LIME, head=True)))

# ---------- card 4: walk in, then the call ----------
t_split, t_door4, t_wait, t_walk, t_fork, t_shout, t_out, t_thru = (
    T(4, "splits", 0.5), T(4, "magic door", 2.0), T(4, "Victor waits", 3.5), T(4, "Peggy walks", 5.0),
    T(4, "Then Victor", 7.0), T(4, "shouts", 8.0), T(4, "Peggy comes", 9.0), T(4, "through the door", 10.5))
in_path = [big.p(q) for q in (E, F, L1, L2)]
out_path = [big.p(q) for q in (L2, L3, D, R3, R2, R1)]
in_t = steps(t_walk, 3)
out_t = [t_out, t_thru, t_thru + 0.45, t_thru + 0.9, t_thru + 1.35]
peg = walk(in_path + out_path[1:], in_t + out_t, peggy)
vic = walk([(208, 252), (180, 200)], [t_fork], victor)
figs["WalkCall"] = (
    g("fade", t_split, big.corridor()) + big.doorframe()
    + g("out", t_thru - 0.2, g("fade", t_door4, big.door()))
    + g("fade", t_door4, txt(180, 25, "magic door", 13, MUT))
    + g("fade", t_split, txt(34, 126, "left", 14, LW, weight=600) + txt(328, 126, "right", 14, LW, weight=600))
    + g("fade", t_wait, vic) + g("fade", t_wait, peg)
    + g("pop", t_shout, bubble(180, 154, "right!", LW, G, 16))
    + cap("out of the side Victor called", t_thru + 1.8, 284))

# ---------- card 5: a faker passes half the time ----------
t_try, t_pick, t_same, t_pass, t_other, t_shut, t_caught = (
    T(5, "Mallory tries", 0.3), T(5, "pick a side", 2.0), T(5, "If Victor calls that", 4.0), T(5, "walks out", 5.2),
    T(5, "calls the other", 6.5), T(5, "door stays", 8.0), T(5, "Mallory is caught", 9.0))
out5 = []
for i, (cx, called, call_t) in enumerate([(91, "left", t_same), (269, "right", t_other)]):
    cv = Cave(0.66, cx, 62, 32)
    out5.append(cv.corridor() + cv.doorframe() + cv.door())
    out5.append(txt(cx, 30, "same side called" if i == 0 else "other side called", 13, LW, weight=600))
    pts = [cv.p(q) for q in (E, F, L1, L2)]
    ts = steps(t_pick, 3, 0.35)
    if i == 0:  # walks back out the way it came
        pts += [cv.p(q) for q in (L1, F)]
        ts += [t_pass, t_pass + 0.45]
    else:  # runs up to the shut door
        x, y = cv.p(D)
        pts += [cv.p(L3), (x - 14, y)]
        ts += [t_shut, t_shut + 0.45]
    token = walk(pts, ts, mallory)
    out5.append(g("fade", t_try, g("shake", t_shut + 1.0, token) if i else token))
    out5.append(g("pop", call_t + 0.3, bubble(cx, cv.p((180, 148))[1], called + "!", LW, G, 13)))
out5.append(g("pop", t_pass + 1.0, tick(58, 226, LIME, 1.4) + txt(108, 231, "passes", 17, LIME, weight=700)))
out5.append(g("pop", t_caught, cross(236, 226, CORAL, 1.4) + txt(286, 231, "caught", 17, CORAL, weight=700)))
out5.append(rect(179, 46, 2, 190, MID, 1))
out5.append(cap("a guess works one time in two", t_caught + 0.6, 272))
figs["FakerHalf"] = "".join(out5)

# ---------- card 6: the odds halve ----------
t_again, t_lucky, t_fail, t_two, t_ten, t_twenty, t_forty = (
    T(6, "play again", 0.3), T(6, "lucky twice", 2.5), T(6, "then fails", 3.5), T(6, "two rounds", 5.0),
    T(6, "Ten rounds", 7.0), T(6, "Twenty rounds", 9.0), T(6, "Forty rounds", 11.0))
out6 = []
for i, (w, c, v) in enumerate(RUN):
    x = 14 + i * 113
    t = t_lucky + 0.45 * i if v == "pass" else t_fail
    col = LIME if v == "pass" else CORAL
    out6.append(g("fade", t_again, rect(x, 14, 106, 52, P, 9, MID) + txt(x + 53, 34, f"call: {c}", 13, MUT)))
    out6.append(g("pop", t, rect(x, 14, 106, 52, "none", 9, col, 2.5) + (tick(x + 53, 52, col) if v == "pass" else cross(x + 53, 52, col))))
for n in (1, 2, 3, 4, 5):
    y = 82 + (n - 1) * 21
    w = 220 / 2 ** (n - 1)
    t = (t_two - 1.0 if n == 1 else t_two + (n - 2) * 0.4)
    out6.append(g("fade", t, txt(14, y + 12, f"{n} round" + ("s" if n > 1 else ""), 12, MUT, "start")))
    out6.append(rect(78, y + 1, 220, 14, P, 4) if n == 1 else g("fade", t, rect(78, y + 1, 220, 14, P, 4)))
    out6.append(g("grow", t, rect(78, y + 1, w, 14, CORAL, 4)))
    out6.append(g("fade", t, txt(346, y + 13, f"1 in {2 ** n}", 13, LW, "end", 600)))
for i, (n, t) in enumerate([(10, t_ten), (20, t_twenty), (40, t_forty)]):
    y = 196 + i * 33
    s = f"1 in {ODDS[n]:,}"
    out6.append(g("up", t, rect(14, y, 332, 28, P, 8, MID) + txt(28, y + 19, f"{n} rounds", 14, MUT, "start", 600)
                  + txt(334, y + 19, s, 15, LIME, "end", 700)))
figs["HalveLuck"] = "".join(out6)

# ---------- card 7: three promises ----------
t_c, t_c2, t_s, t_s2, t_z, t_z2 = (T(7, "Completeness", 0.3), T(7, "always passes", 2.5), T(7, "Soundness", 4.0),
                                   T(7, "is caught", 5.0), T(7, "Zero knowledge", 7.0), T(7, "nothing else", 9.0))


def panel(y, name, t):
    return g("up", t, rect(14, y, 332, 82, P, 12, MID) + txt(28, y + 26, name, 16, LIME, "start", 700, True))


out7 = [panel(14, "Completeness", t_c), panel(105, "Soundness", t_s), panel(196, "Zero knowledge", t_z)]
out7.append(g("fade", t_c, txt(28, 62, "the honest prover passes", 13, MUT, "start") + peggy(44, 80)))
for i in range(5):
    out7.append(g("pop", t_c2 + 0.2 * i, tick(96 + i * 34, 80, LIME)))
out7.append(g("fade", t_s, txt(28, 153, "a faker does not", 13, MUT, "start") + mallory(44, 171)))
for i, (w, c, v) in enumerate(RUN):
    out7.append(g("pop", t_s2 + 0.3 * i, tick(96 + i * 34, 171, LIME) if v == "pass" else cross(96 + i * 34, 171)))
out7.append(g("pop", t_s2 + 1.1, txt(196, 176, "caught", 15, CORAL, "start", 700)))
out7.append(g("fade", t_z, txt(28, 244, "Victor learns only this:", 13, MUT, "start") + victor(44, 262)))
out7.append(g("pop", t_z + 0.9, chip(66, 249, 130, 26, "the claim is true", LIME, LIME, G)))
out7.append(g("pop", t_z2, rect(210, 249, 122, 26, MID, 9, CORAL) + txt(271, 266, "phrase: hidden", 13, LW, weight=600)))
figs["ThreePromises"] = "".join(out7)

# ---------- card 8: the staged film ----------
t_film, t_cut, t_like, t_cannot, t_sure = (T(8, "film Mallory", 0.3), T(8, "cut out", 2.2), T(8, "looks just", 4.0),
                                           T(8, "cannot carry", 7.0), T(8, "Victor is sure", 9.0))


def frame(x, y, ok, person):
    body = rect(x, y, 40, 46, LW, 5) + person(x + 20, y + 18)
    return body + (tick(x + 20, y + 38, G, 0.8) if ok else cross(x + 20, y + 38, CORAL, 0.8))


def strip(y):
    holes = "".join(rect(16 + i * 17, y - 9, 8, 5, G, 1) + rect(16 + i * 17, y + 50, 8, 5, G, 1) for i in range(20))
    return rect(10, y - 14, 340, 74, P, 8) + holes


n_takes = len(TAKES)
pitch = 47
x_all = [180 - (n_takes * pitch - 7) / 2 + i * pitch for i in range(n_takes)]
x_kept = [180 - (5 * pitch - 7) / 2 + i * pitch for i in range(5)]
out8 = [txt(180, 17, "the real film: Peggy knows it", 14, LIME, weight=600), strip(40)]
out8 += [frame(x, 40, True, lambda a, b: who(a, b, "P", LIME, 11)) for x in x_kept]
out8 += [g("fade", t_film, txt(180, 148, "the staged film: Mallory does not", 14, CORAL, weight=600) + strip(170))]
k = 0
for i, v in enumerate(TAKES):
    person = lambda a, b: who(a, b, "M", CORAL, 11)  # noqa: E731
    t = t_film + 0.18 * i
    if v == "pass":
        x = x_kept[k]
        k += 1
        out8.append(g("fade", t, g("move", t_cut + 0.5, frame(x, 170, True, person), f";--dx:{x_all[i] - x:g}px")))
    else:
        out8.append(g("out", t_cut + 0.2, g("fade", t, frame(x_all[i], 170, False, person))))
out8.append(g("pop", t_like + 0.4, chip(84, 104, 192, 26, "nobody can tell them apart", LW, LW, G, 13)))
out8.append(g("up", t_cannot, txt(180, 254, "so the film does not hold the phrase", 14, LW, weight=600)))
out8.append(g("up", t_sure, txt(180, 280, "Victor chose each call live", 15, LIME, weight=700)))
figs["StagedFilm"] = "".join(out8)

# ---------- card 9: toy numbers ----------
t_key, t_toy, t_mult, t_rem, t_peg, t_sch = (T(9, "public key", 1.5), T(9, "toy version", 4.0), T(9, "Multiply", 5.0),
                                             T(9, "remainders", 7.5), T(9, "Peggy will", 9.0), T(9, "Schnorr's", 11.0))
chain = [pow(_zk.G, k, _zk.P) for k in range(1, 7)]
assert chain == [4, 16, 64, 256, 1024, 18]
out9 = [g("fade", t_key - 0.8, txt(180, 24, "secret → public key: one way", 16, LW, weight=600))]
out9.append(g("pop", t_toy, chip(100, 38, 160, 26, f"TOY: remainders of {_zk.P}", P, CORAL, LW, 12)))
for i, val in enumerate(chain):
    x = 12 + i * 49
    out9.append(g("pop", t_mult + 0.3 * i, chip(x, 92, 40, 30, str(val), P, MID, LW, 13)))
    if i < 5:
        out9.append(g("fade", t_mult + 0.3 * i + 0.15, txt(x + 44.5, 111, "›", 16, MUT)))
out9.append(g("fade", t_mult, txt(180, 82, f"multiply by {_zk.G}, again and again", 13, MUT)))
out9.append(g("fade", t_rem, txt(312, 138, "wrapped", 12, CORAL, weight=600) + txt(180, 160, f"… {SECRET} times in all …", 14, MUT)))
out9.append(g("up", t_key - 0.4, rect(14, 180, 130, 56, P, 12, LIME) + txt(79, 202, "secret", 13, MUT)))
out9.append(arrow(150, 208, 208, 208, LW, t_key))
out9.append(g("up", t_key + 0.4, rect(216, 180, 130, 56, LW, 12) + txt(281, 202, "public key", 13, G, weight=600)))
out9.append(g("pop", t_rem + 0.8, txt(79, 226, str(SECRET), 20, LIME, weight=700)))
out9.append(g("pop", t_rem + 1.3, txt(281, 226, str(PUB), 20, G, weight=700)))
out9.append(g("fade", t_peg, txt(79, 261, "only Peggy knows it", 13, LIME, weight=600)))
out9.append(g("fade", t_peg + 0.8, txt(281, 261, "anyone can see it", 13, MUT)))
out9.append(cap("Schnorr's protocol", t_sch, 290))
figs["ToyNumbers"] = "".join(out9)

# ---------- card 10: commit, challenge, respond ----------
t1, t1b, t_like10, t2, t3, t3b, t_chk, t_match = (
    T(10, "First", 0.3), T(10, "sends", 2.0), T(10, "like walking", 3.5), T(10, "Second", 5.5), T(10, "Third", 8.5),
    T(10, "one response", 11.0), T(10, "Victor checks", 12.0), T(10, "it matches", 13.5))


def sup(n):
    return str(n).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))


out10 = [peggy(44, 20), txt(64, 25, "Peggy", 14, LIME, "start", 600), victor(316, 20), txt(296, 25, "Victor", 14, LW, "end", 600),
         rect(43, 38, 2, 242, MID, 1), rect(315, 38, 2, 242, MID, 1),
         txt(180, 25, "TOY numbers", 12, CORAL, weight=700)]
out10.append(g("fade", t1, chip(54, 40, 130, 24, f"random: {NONCE}", P, MID, MUT, 13)))
out10.append(arrow(52, 92, 308, 92, LIME, t1b))
out10.append(g("fade", t1b + 0.2, txt(180, 84, f"commitment {COMMIT}", 14, LIME, weight=700)))
out10.append(g("fade", t_like10, txt(180, 110, "like walking in", 12, MUT)))
out10.append(arrow(308, 140, 52, 140, LW, t2 + 0.6))
out10.append(g("fade", t2 + 0.8, txt(180, 132, f"challenge {CHAL}", 14, LW, weight=700)))
out10.append(g("fade", t2 + 1.4, txt(180, 157, "like shouting a side", 12, MUT)))
wrap = f"{NONCE} − {CHAL} × {SECRET}, wrapped at {_zk.Q}"
out10.append(g("fade", t3 + 0.5, txt(54, 181, wrap, 13, MUT, "start")))
out10.append(arrow(52, 213, 308, 213, LIME, t3b))
out10.append(g("fade", t3b + 0.2, txt(180, 205, f"response {RESP}", 14, LIME, weight=700)))
chk = f"{_zk.G}{sup(RESP)} × {PUB}{sup(CHAL)} → {CHECK}"
out10.append(g("up", t_chk, rect(76, 232, 270, 46, P, 10, LW) + txt(211, 251, "Victor's sum, remainders only", 12, MUT) + txt(211, 270, chk, 15, LW, weight=600)))
out10.append(g("pop", t_match, tick(64, 255, LIME, 1.5)))
out10.append(cap(f"equals the commitment {COMMIT}", t_match, 296, LIME, 13))
figs["ThreeMessages"] = "".join(out10)

# ---------- card 11: know the question first ----------
t_none, t_early, t_pickr, t_fit, t_fake, t_live, t_first, t_sixteen, t_one = (
    T(11, "Mallory has", 0.3), T(11, "Knowing", 1.5), T(11, "pick any", 3.5), T(11, "work out", 4.5),
    T(11, "fake records", 7.0), T(11, "But live", 12.0), T(11, "commit first", 13.0), T(11, "sixteen toy", 14.5),
    T(11, "one time", 16.5))
out11 = [txt(14, 20, "TOY: knows the question early", 13, MUT, "start")]
for i, (label, val, t) in enumerate([("1  challenge", FG, t_early), ("2  response", FR, t_pickr), ("3  commitment", FV, t_fit)]):
    x = 14 + i * 114
    out11.append(g("pop", t, rect(x, 30, 104, 52, P, 10, CORAL) + txt(x + 52, 50, label, 12, MUT) + txt(x + 52, 72, str(val), 18, LW, weight=700)))
    if i:
        out11.append(g("fade", t, txt(x - 5, 61, "›", 16, MUT)))
out11.append(g("up", t_fake, tick(30, 100, LIME) + txt(46, 105, "a fake record that checks out", 14, LIME, "start", 600)))
out11.append(rect(14, 118, 332, 2, MID, 1))
out11.append(g("fade", t_live, txt(14, 139, "live game", 13, MUT, "start") + mallory(36, 166) + victor(324, 166)))
out11.append(arrow(58, 160, 300, 160, CORAL, t_first))
out11.append(g("fade", t_first + 0.2, txt(180, 153, f"commitment {FV} first", 13, LW, weight=600)))
out11.append(arrow(300, 184, 58, 184, LW, t_first + 1.0))
out11.append(g("fade", t_first + 1.2, txt(180, 200, f"then the call: {ASKED}, not {FG}", 13, LW, weight=600)))
out11.append(g("pop", t_first + 1.8, cross(36, 196, CORAL, 1.1)))
for i in range(_zk.CHALLENGES):
    x = 14 + i * 20.9
    out11.append(g("pop", t_sixteen + 0.04 * i, rect(x, 220, 18, 24, MID, 4) + txt(x + 9, 237, str(i), 12, LW)))
x_g, x_a = 14 + FG * 20.9, 14 + ASKED * 20.9
out11.append(g("pop", t_one, rect(x_g, 220, 18, 24, CORAL, 4) + txt(x_g + 9, 237, str(FG), 12, INK, weight=700)))
out11.append(g("pop", t_sixteen + 0.9, rect(x_a, 220, 18, 24, "none", 4, LIME, 2.5)))
out11.append(cap("one guess in sixteen", t_one, 274, CORAL))
figs["GuessFirst"] = "".join(out11)

# ---------- card 12: reused commitment ----------
t_never, t_two12, t_diff, t_sub, t_fall, t_why, t_who = (
    T(12, "never reuse", 0.5), T(12, "Two answers", 2.5), T(12, "two different", 4.0), T(12, "Subtract", 6.0),
    T(12, "falls out", 8.0), T(12, "why cheating", 9.5), T(12, "Whoever", 11.0))
out12 = [txt(180, 20, "TOY: one commitment, two answers", 14, MUT)]
for i, (c, r, t) in enumerate([(RC, RR, t_two12), (RC2, RR2, t_two12 + 0.8)]):
    y = 32 + i * 46
    out12.append(g("up", t, rect(14, y, 332, 38, P, 10, MID)
                   + txt(116, y + 25, f"commitment {RV}", 13, LW, weight=600)
                   + txt(222, y + 25, f"call {c}", 13, MUT) + txt(336, y + 25, f"answer {r}", 13, LIME, "end", 600)))
    out12.append(g("pop", t_diff, rect(56, y + 7, 120, 24, "none", 6, CORAL, 2.5)))
    out12.append(g("fade", t, txt(28, y + 25, str(i + 1), 14, CORAL, weight=700)))
out12.append(g("up", t_sub, txt(180, 150, f"answers: {RR} − {RR2} = {RR - RR2}", 15, LW, weight=600)))
out12.append(g("up", t_sub + 0.8, txt(180, 176, f"calls: {RC2} − {RC} = {RC2 - RC}", 15, LW, weight=600)))
out12.append(g("up", t_sub + 1.5, txt(180, 202, f"{RR - RR2} ÷ {RC2 - RC}, wrapped at {_zk.Q}", 14, MUT)))
out12.append(g("pop", t_fall, rect(90, 216, 180, 40, CORAL, 12) + txt(180, 242, f"secret = {REC}", 20, INK, weight=700)))
out12.append(cap("answer two calls, and you know it", t_who, 284))
figs["ReusedCommit"] = "".join(out12)

# ---------- card 13: a hash plays Victor ----------
t_slow, t_drop, t_hash, t_res, t_steer, t_one13, t_any, t_retry, t_huge = (
    T(13, "slow", 0.5), T(13, "drops", 3.0), T(13, "Peggy hashes", 4.0), T(13, "as the challenge", 6.5),
    T(13, "nobody can steer", 8.0), T(13, "one message", 10.0), T(13, "anyone", 11.0), T(13, "retry", 13.0),
    T(13, "huge", 15.0))
out13 = [g("out", t_drop + 0.4, victor(312, 34) + txt(312, 64, "Victor", 13, LW)
           + arrow(250, 34, 292, 34, MUT) + arrow(292, 46, 250, 46, MUT))]
out13.append(peggy(40, 30) + txt(40, 60, "Peggy", 13, LIME))
for i, (s, x, w) in enumerate([(f"start {_zk.G}", 10, 66), (f"key {PUB}", 80, 82), (f"commit {COMMIT}", 166, 108), ("Peggy", 278, 72)]):
    out13.append(g("fade", t_hash + 0.4 * i, g("move", t_hash + 0.4 * i + 0.5, chip(x, 76, w, 28, s, P, LIME, LW, 13), f";--dy:-26px")))
    out13.append(g("fade", t_hash + 1.6, arrow(x + w / 2, 106, 180 + (i - 1.5) * 28, 126, MUT)))
out13.append(g("pop", t_hash + 1.6, rect(108, 128, 144, 40, LW, 12) + txt(180, 154, "hash", 19, G, weight=700, head=True)))
out13.append(arrow(180, 170, 180, 188, LW, t_res - 0.3))
out13.append(g("pop", t_res + 0.2, chip(112, 190, 136, 30, f"challenge {HC}", LIME, LIME, G, 15)))
out13.append(g("up", t_one13, rect(14, 230, 188, 30, P, 9, LW) + txt(108, 250, f"proof: {COMMIT} and {HR}", 14, LW, weight=600)))
for i in range(3):
    out13.append(g("pop", t_any + 0.25 * i, who(232 + i * 44, 245, "✓", LIME, 14)))
out13.append(g("up", t_retry, txt(180, 284, f"toy, 16 calls: a faker wins on try {TRIES}", 13, CORAL, weight=600)))
figs["HashVictor"] = "".join(out13)

# ---------- card 14: leave something out ----------
t_coder, t_knows, t_passes, t_tob, t_hashall, t_who14, t_replay = (
    T(14, "leaves the commitment", 1.0), T(14, "knows the challenge", 3.5), T(14, "passes as", 5.0),
    T(14, "Trail of Bits", 7.0), T(14, "Hash every", 10.5), T(14, "plus who", 11.5), T(14, "replayed", 13.5))
out14 = [rect(112, 72, 136, 44, P, 12, LW) + txt(180, 100, "hash", 19, LW, weight=700, head=True)]
out14.append(chip(10, 16, 112, 30, "start, key", P, LIME, LW, 13))
out14.append(arrow(70, 48, 130, 70, MUT))
# the commitment bounces off and stays out, then goes in when everything is hashed
out14.append(g("out", t_hashall + 0.2, g("move", t_coder + 0.3, chip(230, 16, 116, 30, "commitment", P, CORAL, LW, 13), ";--dx:-102px;--dy:0px")
               + g("fade", t_coder + 0.7, cross(262, 72, CORAL, 1.1) + txt(300, 77, "left out", 13, CORAL, weight=600))))
out14.append(g("fade", t_hashall + 0.4, chip(128, 16, 120, 30, "commitment", LIME, LIME, G, 13) + arrow(188, 48, 182, 70, LIME)))
out14.append(g("fade", t_who14, chip(258, 16, 92, 30, "who, what", LIME, LIME, G, 13) + arrow(292, 48, 236, 70, LIME)))
t_fix = t_hashall + 0.5
out14.append(g("gone", t_fix, g("pop", t_knows, chip(112, 126, 136, 28, f"challenge {BC}", P, CORAL, CORAL, 14))))
out14.append(txt(306, 145, "toy numbers", 12, MUT))
out14.append(during(t_knows, t_fix, txt(58, 145, "known early", 12, CORAL, weight=600)))
out14.append(g("up", t_knows + 0.9, mallory(34, 182) + txt(54, 187, f"picks answer {BR}, fits commitment {BV}", 13, LW, "start", 600)))
out14.append(during(t_passes, t_fix, rect(48, 200, 264, 32, CORAL, 10) + txt(180, 221, "passes as Peggy, no secret", 14, INK, weight=700)))
out14.append(g("pop", t_fix, rect(48, 200, 264, 32, LIME, 10) + txt(180, 221, "full hash: the fake is rejected", 14, G, weight=700)))
out14.append(g("fade", t_tob, txt(180, 253, "2022: flaws like this in proof libraries", 13, MUT)))
out14.append(cap("add who and what, so no replays", t_replay, 284))
figs["LeaveOut"] = "".join(out14)

# ---------- card 15: a whole program ----------
t_far, t_long, t_roll, t_zc, t_shr, t_hide = (
    T(15, "far past", 0.8), T(15, "long computation", 3.0), T(15, "Validity rollups", 5.0), T(15, "Zcash", 8.0),
    T(15, "shrinks", 11.0), T(15, "hides", 12.5))
out15 = [g("fade", t_far, rect(14, 14, 124, 134, P, 10, MID) + txt(76, 32, "long program", 13, LW, weight=600))]
for i in range(8):
    y = 42 + i * 13
    out15.append(g("grow", t_long + 0.12 * i, rect(26, y, 100 - (i * 37) % 46, 7, MUT if i % 3 else LIME, 3)))
out15.append(arrow(146, 80, 224, 80, LW, t_long + 1.2))
out15.append(g("pop", t_long + 1.7, rect(232, 52, 114, 56, LIME, 12) + txt(289, 77, "small", 16, G, weight=700) + txt(289, 96, "proof", 16, G, weight=700)))
out15.append(g("fade", t_long + 2.0, txt(185, 72, "proves", 12, MUT)))
out15.append(g("up", t_roll, rect(14, 160, 162, 80, P, 12, LIME) + txt(95, 180, "validity rollup", 14, LIME, weight=700)
               + "".join(rect(30 + i * 22, 190, 18, 18, MUT, 3) for i in range(6)) + txt(95, 228, "a whole batch", 13, LW)))
out15.append(g("up", t_zc, rect(184, 160, 162, 80, P, 12, LIME) + txt(265, 180, "Zcash", 14, LIME, weight=700)
               + rect(212, 188, 106, 22, MID, 6, CORAL) + txt(265, 204, "details: ••••", 13, LW) + txt(265, 228, "still checked", 13, LW)))
out15.append(g("pop", t_shr, chip(30, 252, 130, 28, "less to check", LIME, LIME, G, 13)))
out15.append(g("pop", t_hide, chip(200, 252, 130, 28, "data hidden", LIME, LIME, G, 13)))
figs["WholeProgram"] = "".join(out15)

# ---------- card 16: SNARK setup ----------
t_sn, t_one16, t_setup, t_rand, t_keep, t_many, t_throw, t_sound, t_newer = (
    T(16, "short proof", 0.8), T(16, "one message", 2.0), T(16, "trusted setup", 4.0), T(16, "secret randomness", 5.5),
    T(16, "whoever keeps", 7.0), T(16, "many people", 9.0), T(16, "throws", 11.0), T(16, "stays sound", 12.5),
    T(16, "newer ones", 14.0))
out16 = [g("up", t_sn, rect(14, 12, 332, 42, P, 10, LIME) + txt(28, 38, "SNARK proof", 15, LIME, "start", 700))]
out16.append(g("pop", t_one16, rect(150, 21, 46, 24, LIME, 5) + txt(206, 38, "one short message", 12, LW, "start")))
out16.append(g("fade", t_setup, txt(180, 76, "trusted setup: secret randomness", 14, LW, weight=600)))
during_secret = rect(124, 86, 112, 30, CORAL, 9) + txt(180, 106, "the secret", 14, INK, weight=700)
out16.append(g("out", t_sound - 0.2, g("fade", t_rand, during_secret)))
out16.append(during(t_keep, t_many - 0.3, txt(180, 140, "whoever keeps it can forge proofs", 14, CORAL, weight=600)
                    + cross(180, 168, CORAL, 1.6)))
for i in range(5):
    x = 36 + i * 72
    tp = t_many + 0.25 * i
    out16.append(g("up", tp, who(x, 224, str(i + 1), LW, 15)))
    share = rect(x - 20, 171, 40, 22, LIME if i == 2 else LW, 6) + txt(x, 186, "share", 12, G, weight=600)
    if i == 2:
        out16.append(g("out", t_throw + 0.2, g("fade", tp + 0.2, share)))
        out16.append(g("fade", t_throw + 0.3, rect(x - 20, 171, 40, 22, "none", 6, LIME, 2, True) + txt(x, 186, "gone", 12, LIME, weight=700)))
    else:
        out16.append(g("fade", tp + 0.2, share))
    out16.append(g("fade", tp + 0.4, arrow(x, 167, 180 + (i - 2) * 24, 134, MUT, None, 1.5)))
out16.append(g("pop", t_many + 1.4, chip(106, 118, 148, 26, "public setup", P, LW, LW, 13)))
out16.append(g("pop", t_sound, rect(124, 86, 112, 30, LIME, 9) + txt(180, 106, "stays sound", 14, G, weight=700)))
out16.append(g("fade", t_throw, txt(180, 257, "one honest share destroyed is enough", 13, LW, weight=600)))
out16.append(cap("some newer SNARKs need no setup", t_newer, 284))
figs["SnarkSetup"] = "".join(out16)

# ---------- card 17: STARK ----------
t_swap, t_pub, t_hash17, t_qc, t_price, t_big, t_cost = (
    T(17, "swaps", 0.8), T(17, "public randomness", 2.0), T(17, "hash functions", 4.5), T(17, "quantum", 7.0),
    T(17, "The price", 9.0), T(17, "bigger proof", 9.8), T(17, "costs more", 11.0))
out17 = [txt(138, 28, "SNARK", 17, LW, weight=700, head=True), txt(280, 28, "STARK", 17, LIME, weight=700, head=True)]


def row17(y, label, a, b, t, bad_a=True):
    return (g("fade", t, txt(10, y + 22, label, 13, MUT, "start"))
            + g("fade", t, rect(70, y, 136, 36, P, 9, MID) + txt(138, y + 23, a, 12, LW))
            + g("up", t + 0.3, rect(214, y, 136, 36, P, 9, LIME) + txt(282, y + 23, b, 12, LIME, weight=600)))


out17.append(row17(42, "setup", "some need a secret", "public randomness", t_pub))
out17.append(row17(88, "rests on", "elliptic curves", "hash functions", t_hash17))
out17.append(row17(134, "quantum", "could break", "thought safe", t_qc))
out17.append(g("fade", t_price, txt(10, 208, "proof", 13, MUT, "start") + txt(10, 224, "size", 13, MUT, "start")))
out17.append(g("grow", t_big - 0.5, rect(70, 196, 46, 34, LW, 6)))
out17.append(g("grow", t_big, rect(214, 196, 136, 34, CORAL, 6)))
out17.append(g("fade", t_big - 0.4, txt(93, 248, "small", 13, LW)))
out17.append(g("fade", t_big + 0.6, txt(282, 218, "bigger", 14, INK, weight=700)))
out17.append(cap("usually costs more to check on chain", t_cost, 281, CORAL, 14))
figs["StarkHash"] = "".join(out17)


# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body.replace("><", ">\n<") + "\n")
print("wrote", len(figs), "figures; narration", "yes" if CARDS else "no (placeholders)")
