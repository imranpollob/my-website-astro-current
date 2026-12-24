"""Generate the cr-constant-time short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-constant-time/figures.py src/components/shorts/figures/cr-constant-time
Every step count, try count and tag comes from sims/ (the same functions sims/*.py assert on). Animation timings come
from the narration's word timings in public/shorts/cr-constant-time/audio/manifest.json; without it, placeholders.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-constant-time"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _signer as S  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import bits as BITS_SIM  # noqa: E402
    import cache as CACHE_SIM  # noqa: E402
    import noise as NOISE_SIM  # noqa: E402
    import nonce as NONCE_SIM  # noqa: E402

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


# ---------- checked values (from sims) ----------
TAG = S.tag_of(S.FORGED)
_signer = S.Signer()
FOUND, TRIES, PER_BYTE = S.recover(_signer, S.FORGED)
assert FOUND == TAG and _signer.paid == [S.FORGED]
BOUND = S.TAG_LEN * 256
assert BOUND == 8192


def steps_for(right):
    """Bytes the early-exit compare looks at when exactly the first `right` bytes of the guess are right."""
    guess = (TAG[:right] + bytes([TAG[right] ^ 0xFF]) + bytes(32))[:32]
    ok, n = S.early_exit(TAG, guess)
    assert not ok
    return n


assert [steps_for(i) for i in range(4)] == [1, 2, 3, 4]
NOISE_ONE, NOISE_MANY, TRIALS = NOISE_SIM.one, NOISE_SIM.many, NOISE_SIM.TRIALS
KEYS = BITS_SIM.KEYS
BRANCH = [BITS_SIM.branching(k)[1] for k in KEYS]
FIXED = [BITS_SIM.fixed(k)[1] for k in KEYS]
FASTEST = NONCE_SIM.fastest
BITS = NONCE_SIM.BITS
LOOPS = [k.bit_length() for k in NONCE_SIM.nonces]
assert TAG[:8] == FOUND[:8]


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


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def badge(x, y, ok, r=13):
    return circle(x, y, r, LIME if ok else CORAL) + (tick(x, y, G) if ok else cross(x, y, 5.5, INK))


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def mallory(x, y, r=16):
    return person(x, y, "Mallory", CORAL, INK, r)


def watch(x, y, r=20, color=LW, angle_end=(0.7, -0.7)):
    """A stopwatch: ring, crown and one hand."""
    ex, ey = x + angle_end[0] * r * 0.62, y + angle_end[1] * r * 0.62
    return (circle(x, y, r, P, color, 3) + line(f"M{x:g} {y - r - 6:g} V{y - r:g} M{x - 6:g} {y - r - 6:g} H{x + 6:g}", color, 3)
            + line(f"M{x:g} {y:g} L{ex:.1f} {ey:.1f}", color, 3) + circle(x, y, 2.5, color))


def tbar(x, y, steps, d, color, unit=30, h=16):
    """A time bar of `steps` units, drawn left to right."""
    return f'<rect class="grow" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{steps * unit:g}" height="{h}" rx="5" fill="{color}"/>'


def cell(x, y, w, h, s, fill, ink, stroke=None, fs=13):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=True, weight=600)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
row_y = (56, 104, 152)
figs["Cover"] = join(
    g("pop", 0.3, watch(180, 46, 24, LIME)),
    *[g("up", 0.5 + 0.35 * i, pill(14, y + 30, 104, 30, f"guess {i + 1}", P, MID, LW, 13)
        + tbar(130, y + 37, i + 1, 0.8 + 0.35 * i, CORAL, 46)
        + txt(130 + 46 * (i + 1) + 14, y + 50, "no", 14, CORAL, "start", weight=600))
      for i, y in enumerate(row_y)],
    g("fade", 2.0, txt(180, 232, "every answer is the same: no", 14, LW)),
    cap("but not every no takes as long", 2.3, y=268, fs=17),
)

# ---------- 2 the puzzle ----------
t_checks, t_sends, t_refused, t_another, t_again, t_watch, t_longer = (
    T(2, "checks a tag", 0.6), T(2, "sends a request", 3.0), T(2, "Refused", 6.0), T(2, "Another tag", 7.0),
    T(2, "refused again", 8.0), T(2, "stopwatch", 9.6), T(2, "take a little longer", 11.2))


def signer_box(y=8, h=92):
    return rect(248, y, 104, h, MID, 12, LW) + txt(300, y + 24, "signer", 15, LW, weight=600)


def guess_row(y, n, t, steps, label):
    return (g("up", t, pill(8, y, 176, 30, label, P, CORAL, LW, 13))
            + g("fade", t + 0.6, txt(204, y + 21, "no", 15, CORAL, weight=600))
            + tbar(228, y + 7, steps, t + 0.8, CORAL, 56))


figs["RefusedSlower"] = join(
    g("up", 0.2, mallory(40, 40)),
    g("up", t_checks, signer_box() + txt(300, 62, "checks the", 12, MUT) + txt(300, 78, "tag", 12, MUT)),
    g("fade", t_sends, pill(78, 30, 154, 40, "pay Mallory", LW, LW, G, 15)),
    drawn("M234 50 H244 m-8 -6 l8 6 l-8 6", t_sends + 0.4, LW, 3),
    guess_row(124, 1, t_sends + 1.0, steps_for(0), "made up tag 1"),
    guess_row(170, 2, t_another, steps_for(1), "made up tag 2"),
    g("fade", t_watch, watch(40, 232, 18, LIME) + txt(68, 238, "Mallory times each no", 13, LIME, "start", weight=600)),
    g("fade", t_longer, rect(222, 166, 130, 38, "none", 8, LIME, 3)),
    cap("same answer, different wait", t_longer + 0.4, y=286),
)

# ---------- 4 the guard ----------
t_guard, t_letter, t_first, t_no, t_slower, t_more, t_job, t_kocher = (
    T(4, "guard", 0.5), T(4, "one letter at a time", 2.0), T(4, "first wrong letter", 4.0), T(4, "says no", 5.4),
    T(4, "slower no", 6.6), T(4, "more letters", 7.6), T(4, "depends on a secret", 10.0), T(4, "Paul Kocher", 13.0))
SECRETW = b"moon"
ROWS = [(b"bark", t_first), (b"mask", t_slower), (b"moat", t_more)]
lines = []
for i, (guess, t) in enumerate(ROWS):
    ok, n = S.early_exit(SECRETW, guess)
    assert not ok and n == i + 1
    y = 82 + i * 46
    row = []
    for j, ch in enumerate(guess.decode()):
        x = 12 + j * 34
        row.append(rect(x, y, 30, 30, P, 6, MID) + txt(x + 15, y + 21, ch, 16, LW, code=True, weight=600))
        if j < n:
            good = SECRETW[j:j + 1].decode() == ch
            col, ink = (LIME, G) if good else (CORAL, INK)
            row.append(g("fade", t + 0.35 * (j + 1), rect(x, y, 30, 30, col, 6) + txt(x + 15, y + 21, ch, 16, ink, code=True, weight=600)))
    row.append(tbar(156, y + 7, n, t + 0.35, CORAL, 44))
    row.append(g("fade", t + 0.35 * n + 0.3, txt(156 + 44 * n + 12, y + 20, f"{n}", 14, LW, "start", weight=600)))
    lines.append(g("fade", t - 0.2 if i else t_letter, join(*row)))
figs["GuardLetters"] = join(
    g("up", t_guard, rect(12, 14, 128, 44, LW, 10) + txt(76, 41, "guard", 15, G, weight=600)),
    g("up", t_guard + 0.4, txt(158, 34, "knows the password:", 12, MUT, "start") + "".join(circle(290 + j * 16, 30, 6, LIME) for j in range(4))),
    g("fade", t_letter, txt(12, 74, "guess", 12, MUT, "start") + txt(156, 74, "letters checked (time)", 12, MUT, "start")),
    *lines,
    g("fade", t_job, txt(180, 244, "time depends on the secret", 15, CORAL, weight=600)),
    g("fade", t_kocher, rect(8, 258, 344, 34, P, 8, LIME) + txt(180, 280, "Kocher, 1996: keys can leak this way", 14, LIME, weight=600)),
)

# ---------- 5 stops early ----------
t_builds, t_expect, t_compares, t_byte, t_stops, t_save, t_mitre, t_java = (
    T(5, "builds the tag", 0.6), T(5, "it expects", 1.6), T(5, "compares it", 3.0), T(5, "byte by byte", 4.0),
    T(5, "stops at the first", 6.6), T(5, "to save work", 8.2), T(5, "MITREs list", 9.6), T(5, "Java framework", 11.0))
SHOWN = 8
GUESS = (TAG[:3] + bytes([TAG[3] ^ 0x5A]) + bytes(32))[:32]
_ok, LOOKED = S.early_exit(TAG, GUESS)
assert LOOKED == 4 and not _ok
CW = 42


def cells8(y, data, fill=P, ink=LW, stroke=MID):
    return "".join(cell(8 + i * CW + i * 1.14, y, CW - 3, 34, f"{data[i]:02x}", fill, ink, stroke, 14) for i in range(SHOWN))


def cx(i):
    return 8 + i * (CW + 1.14) + (CW - 3) / 2


marks = []
for i in range(LOOKED):
    t = t_byte + i * 0.55
    good = i < 3
    marks.append(g("fade", t, rect(8 + i * (CW + 1.14), 58, CW - 3, 34, "none", 5, LIME if good else CORAL, 3)
                   + rect(8 + i * (CW + 1.14), 118, CW - 3, 34, "none", 5, LIME if good else CORAL, 3)))
    marks.append(g("pop", t + 0.25, badge(cx(i), 105, good, 10)))
figs["StopsEarly"] = join(
    g("fade", t_builds, txt(8, 46, "the tag the signer expects", 13, MUT, "start")),
    g("up", t_expect, cells8(58, TAG)),
    g("up", t_compares, cells8(118, GUESS) + txt(8, 174, "Mallory's guess", 13, MUT, "start")),
    *marks,
    g("fade", t_stops + 0.4, rect(8 + 4 * (CW + 1.14), 54, 4 * (CW + 1.14) - 1, 102, G, 6).replace('fill="#00463c"', 'fill="#00463c" opacity="0.72"')
      + txt(268, 110, "never read", 14, LW, weight=600)),
    g("pop", t_stops, rect(196, 182, 156, 34, CORAL, 10) + txt(274, 204, f"stops after {LOOKED} bytes", 14, INK, weight=600)),
    g("fade", t_save, txt(274, 232, "saves work, leaks time", 13, CORAL, weight=600)),
    g("up", t_mitre, rect(8, 244, 344, 46, P, 10, CORAL) + txt(180, 264, "MITRE CWE-208 lists a Java framework", 13, LW)
      + txt(180, 282, "that compared tags this way", 13, LW)),
)

# ---------- 6 longer bars ----------
t_count, t_looks, t_none, t_one, t_two, t_never, t_clock, t_far = (
    T(6, "count the bytes", 1.0), T(6, "compare looks at", 2.0), T(6, "Nothing right", 3.6), T(6, "One right byte", 5.4),
    T(6, "Two right", 7.0), T(6, "never sees", 9.0), T(6, "the clock", 10.6), T(6, "how far", 12.0))


def mini(x, y, right, n):
    out = ""
    for i in range(4):
        fill = LIME if i < right else (CORAL if i == right else P)
        stroke = MID if i > right else None
        out += rect(x + i * 17, y, 14, 18, fill, 3, stroke)
    return out


bars = []
for right, t in ((0, t_none), (1, t_one), (2, t_two), (3, t_two + 1.0)):
    n = steps_for(right)
    y = 46 + right * 46
    bars.append(g("up", t, txt(8, y + 14, f"{right} right", 14, LW, "start", weight=600) + mini(72, y, right, n)
                  + tbar(150, y + 1, n, t + 0.25, CORAL if right < 3 else LIME, 38)
                  + txt(150 + 38 * n + 10, y + 14, str(n), 15, LW, "start", weight=600)))
figs["LongerBars"] = join(
    g("fade", t_count, txt(72, 30, "guess", 12, MUT, "start") + txt(150, 30, "bytes looked at (time)", 12, MUT, "start")),
    *bars,
    g("up", t_never, rect(8, 238, 344, 46, P, 10, LIME) + txt(180, 258, "the tag stays hidden,", 13, LW)),
    g("fade", t_clock, watch(30, 262, 10, LIME)),
    g("fade", t_far, txt(180, 276, "but longer means closer", 14, LIME, weight=600)),
)

# ---------- 7 grow the tag ----------
t_tries, t_runs, t_right, t_keep, t_second, t_last, t_yes, t_toy, t_built, t_signed = (
    T(7, "tries values", 0.5), T(7, "runs longer", 2.6), T(7, "is right", 3.8), T(7, "Keep it", 4.8),
    T(7, "move to the second", 5.6), T(7, "last byte", 7.2), T(7, "says yes", 9.0), T(7, "In our toy run", 10.4),
    T(7, "built all", 13.0), T(7, "The signer signed", 15.4))
# bytes 1 to 6, a gap, then byte 32: the one that only the signer's yes can show
SLOT_X = [8 + i * 43 for i in range(6)] + [313]
SHOW = [0, 1, 2, 3, 4, 5, 31]
slots = [rect(x, 150, 39, 36, P, 6, MID) for x in SLOT_X] + [txt(289, 173, "...", 18, MUT)]
filled = []
times = [t_right] + [t_second + 0.2 + i * 0.25 for i in range(5)] + [t_yes]
for x, i, t in zip(SLOT_X, SHOW, times):
    filled.append(g("pop", t, cell(x, 150, 39, 36, f"{FOUND[i]:02x}", LIME, G, None, 14)))
# three sample values for byte 1: the right one runs longer
SAMPLES = [FOUND[0] ^ 0x40, FOUND[0], FOUND[0] ^ 0x07]
cand = []
for k, v in enumerate(SAMPLES):
    ok, n = S.early_exit(TAG, bytes([v]) + bytes(31))
    assert (n == 2) == (v == FOUND[0]) and n in (1, 2)
    y = 28 + k * 32
    cand.append(g("up", t_tries + k * 0.3, pill(8, y, 96, 26, f"try {v:02x}", P, MID, LW, 13, True))
                + tbar(116, y + 6, n, t_tries + 0.4 + k * 0.3, CORAL if n == 1 else LIME, 62, 14))
    if n == 2:
        cand.append(g("pop", t_runs, rect(8, y, 96, 26, "none", 8, LIME, 3) + badge(116 + 124 + 18, y + 13, True, 11)))
figs["GrowTag"] = join(
    g("fade", t_tries, txt(8, 18, "byte 1: which value runs longer?", 13, MUT, "start")),
    *cand,
    g("fade", t_right - 0.3, txt(8, 142, "the tag, byte by byte", 13, MUT, "start")),
    g("fade", t_right - 0.3, join(*slots)),
    *filled,
    g("fade", t_last, txt(332, 204, "last byte", 12, MUT)),
    g("pop", t_yes, txt(8, 204, "signer says yes", 13, LIME, "start", weight=600) + badge(126, 200, True, 9)),
    g("up", t_toy, rect(8, 216, 344, 40, P, 10, LIME) + txt(180, 241, f"{TRIES:,} requests in our toy (first byte: {PER_BYTE[0]})", 14, LW, weight=600)),
    g("pop", t_signed, rect(58, 262, 244, 32, CORAL, 10) + txt(180, 283, "signed: pay Mallory", 15, INK, weight=600)),
)

# ---------- 8 from hopeless to a few thousand ----------
t_all, t_means, t_choices, t_hope, t_bybyte, t_most, t_times, t_makes = (
    T(8, "Guessing all", 0.5), T(8, "means two", 2.2), T(8, "choices", 6.0), T(8, "hopeless", 7.0),
    T(8, "Byte by byte", 8.4), T(8, "at most", 9.6), T(8, "thirty two times", 11.6), T(8, "That makes", 13.0))
NUM = str(2 ** 256)
assert len(NUM) == 78
figs["ShrinkSpace"] = join(
    g("up", t_all, rect(8, 8, 344, 132, P, 12, CORAL) + txt(180, 30, "all 32 bytes at once", 13, CORAL, weight=600)),
    g("pop", t_means, txt(180, 68, "2^256", 30, LW, code=True, weight=600)),
    g("fade", t_choices, "".join(txt(180, 92 + i * 14, NUM[i * 39:(i + 1) * 39], 12, MUT, code=True) for i in range(2))),
    g("fade", t_hope, txt(180, 132, f"a {len(NUM)} digit number", 13, CORAL, weight=600)),
    g("up", t_bybyte, rect(8, 154, 344, 130, P, 12, LIME) + txt(180, 176, "one byte at a time", 13, LIME, weight=600)),
    g("pop", t_most, cell(30, 190, 96, 40, "256", LW, G, None, 18) + txt(78, 246, "values", 12, MUT)),
    g("fade", t_times, txt(145, 217, "x", 18, MUT)),
    g("pop", t_times, cell(164, 190, 60, 40, "32", LW, G, None, 18) + txt(194, 246, "bytes", 12, MUT)),
    g("fade", t_makes, txt(244, 217, "=", 20, MUT)),
    g("pop", t_makes + 0.2, cell(262, 190, 76, 40, f"{BOUND:,}", LIME, G, None, 17) + txt(300, 246, "at most", 12, MUT)),
    g("fade", t_makes + 0.5, txt(180, 272, "requests", 13, LW)),
)

# ---------- 9 noise ----------
t_network, t_repeat, t_avg, t_toy9, t_one9, t_won, t_ten, t_won2, t_random = (
    T(9, "network", 0.4), T(9, "repeats each guess", 2.4), T(9, "averages", 4.0), T(9, "In our toy", 5.2),
    T(9, "One try each", 7.8), T(9, "won once", 9.4), T(9, "Ten thousand", 11.4), T(9, "won one hundred", 13.4),
    T(9, "Random delays", 16.0))


def curve(mean, sd, color, y0=170, h=112, scale=130, origin=50):
    """A bell curve drawn over x in toy time units 0..3 (screen x = origin + scale * t)."""
    import math
    pts = []
    for i in range(0, 301):
        t = i / 100.0 - 0.0
        v = math.exp(-0.5 * ((t - mean) / sd) ** 2)
        pts.append(f"{origin + scale * t * 0.66:.1f} {y0 - h * v:.1f}")
    return line("M" + " L".join(pts), color, 3)


def axis9():
    return line("M20 170 H340", MID, 2) + txt(50 + 130 * 0.66 * 1, 188, "wrong value", 12, CORAL) + txt(50 + 130 * 0.66 * 2, 188, "right value", 12, LIME)


one_view = curve(1.0, 1.9, CORAL) + curve(2.0, 1.9, LIME)
many_view = curve(1.0, 0.12, CORAL) + curve(2.0, 0.12, LIME)
figs["NoiseAverage"] = join(
    g("fade", t_network, txt(180, 20, "measured time of one request", 13, MUT)),
    g("fade", t_network, axis9()),
    g("fade", t_network, txt(340, 40, "sketch, not to scale", 12, MUT, "end")),
    g("out", t_ten - 0.3, g("fade", t_repeat, one_view)),
    g("fade", t_ten, many_view),
    g("fade", t_repeat, txt(180, 212, "repeat each guess, then average", 13, LW)),
    g("out", t_ten - 0.3, g("up", t_one9, rect(8, 224, 344, 40, P, 10, CORAL)
      + txt(180, 249, f"1 try each: right value wins {NOISE_ONE} of {TRIALS}", 14, CORAL, weight=600))),
    g("up", t_ten, rect(8, 224, 344, 40, P, 10, LIME)
      + txt(180, 249, f"10,000 tries each: wins {NOISE_MANY} of {TRIALS}", 14, LIME, weight=600)),
    cap("noise only raises the number of tries", t_random, y=288, fs=14),
)

# ---------- 10 reads all ----------
t_fix, t_look, t_every, t_remember, t_perfect, t_hopeless, t_same, t_clock10 = (
    T(10, "stop stopping", 0.6), T(10, "Look at all", 2.0), T(10, "every time", 3.6), T(10, "remember whether", 4.6),
    T(10, "perfect guess", 7.0), T(10, "hopeless one", 8.2), T(10, "same steps", 9.8), T(10, "nothing left", 11.2))
_ok, N_ALL = S.constant_time(TAG, GUESS)
assert N_ALL == 32 and not _ok
sweep = []
for i in range(SHOWN):
    t = t_look + i * 0.22
    differ = i < SHOWN and TAG[i] != GUESS[i]
    sweep.append(g("fade", t, rect(8 + i * (CW + 1.14), 40, CW - 3, 34, "none", 5, LIME, 3)
                   + rect(8 + i * (CW + 1.14), 82, CW - 3, 34, "none", 5, LIME, 3)))
flag_t = t_look + 3 * 0.22
figs["ReadsAll"] = join(
    g("up", 0.2, cells8(40, TAG) + cells8(82, GUESS)),
    g("fade", 0.3, txt(8, 28, "expected, then guess (8 of 32 bytes shown)", 12, MUT, "start")),
    *sweep,
    g("fade", t_remember, rect(8, 128, 344, 32, P, 8, MID)),
    g("fade", t_remember + 0.3, txt(180, 149, "differs: yes (keep going to the end)", 14, CORAL, weight=600)),
    g("up", t_perfect, txt(8, 188, "perfect guess", 13, LIME, "start", weight=600) + tbar(120, 176, 32, t_perfect + 0.2, LIME, 6)
      + txt(320, 188, "32", 14, LW, "start", weight=600)),
    g("up", t_hopeless, txt(8, 222, "hopeless guess", 13, CORAL, "start", weight=600) + tbar(120, 210, 32, t_hopeless + 0.2, CORAL, 6)
      + txt(320, 222, "32", 14, LW, "start", weight=600)),
    g("pop", t_same, line("M312 176 V228", LW, 2, True)),
    cap("same steps: nothing to climb", t_clock10, y=270, fs=17),
)

# ---------- 11 library compare ----------
t_own, t_python, t_go, t_compiler, t_undo, t_len, t_public = (
    T(11, "Do not write", 0.4), T(11, "Python offers", 2.6), T(11, "Go offers", 4.8), T(11, "compiler", 7.2),
    T(11, "undo your care", 8.8), T(11, "difference in length", 10.2), T(11, "length is public", 12.4))


def code(x, y, s, fill=LW, fs=13):
    return txt(x, y, s, fs, fill, "start", code=True)


figs["LibraryCall"] = join(
    g("up", t_own, rect(8, 8, 344, 46, P, 10, CORAL) + code(52, 36, "expected == given", CORAL, 15)),
    g("pop", t_own + 0.3, cross(28, 31, 7)),
    g("up", t_python, rect(8, 66, 344, 62, P, 10, LIME) + txt(20, 86, "Python", 12, MUT, "start")
      + code(20, 112, "hmac.compare_digest(expected, given)", LIME)),
    g("up", t_go, rect(8, 140, 344, 62, P, 10, LIME) + txt(20, 160, "Go", 12, MUT, "start")
      + code(20, 186, "subtle.ConstantTimeCompare(a, b)", LIME)),
    g("up", t_compiler, rect(8, 214, 176, 46, P, 10, CORAL) + txt(96, 234, "your own loop", 12, LW) + txt(96, 251, "then the compiler", 12, LW)),
    g("fade", t_undo, drawn("M188 237 H212 m-7 -6 l7 6 l-7 6", t_undo, CORAL, 3) + rect(218, 214, 134, 46, P, 10, CORAL)
      + txt(285, 234, "may add back", 12, CORAL, weight=600) + txt(285, 251, "a secret branch", 12, CORAL, weight=600)),
    g("fade", t_len, txt(180, 282, "length can still show; a tag's length is public", 12, MUT)),
)

# ---------- 12 two keys ----------
t_walks, t_bit, t_simple, t_extra, t_two, t_const, t_either, t_2003, t_web = (
    T(12, "walks through", 0.4), T(12, "bit by bit", 2.0), T(12, "simple loop", 3.0), T(12, "extra step", 4.6),
    T(12, "two keys", 6.0), T(12, "Constant time code", 9.0), T(12, "either way", 10.6), T(12, "two thousand and three", 12.2),
    T(12, "across a local network", 14.6))
UNIT = 14.5


def keyrow(y, k, t):
    bits = f"{k:08b}"
    out = "".join(cell(8 + i * 24, y, 21, 24, b, P, LW if b == "0" else CORAL, MID, 13) for i, b in enumerate(bits))
    return g("up", t, out)


def loop_bar(y, k, t, fixed=False):
    """One square per step: a doubling (mid) for every bit after the top, an extra (coral) for a one."""
    out, x, n = [], 8, 0
    for b in f"{k:08b}"[1:]:
        kinds = ["d", "a"] if (fixed or b == "1") else ["d"]
        for kind in kinds:
            col = LW if kind == "d" else (CORAL if b == "1" else MUT)
            out.append(g("fade", t + n * 0.09, rect(x, y, UNIT - 2, 16, col, 3)))
            x += UNIT
            n += 1
    out.append(g("fade", t + n * 0.09, txt(x + 8, y + 13, f"{n} steps", 13, LW, "start", weight=600)))
    return join(*out), n


bar_a, na = loop_bar(72, KEYS[0], t_extra)
bar_b, nb = loop_bar(128, KEYS[1], t_extra + 0.3)
assert [na, nb] == BRANCH
fix_a, fa = loop_bar(208, KEYS[0], t_either - 0.3, True)
fix_b, fb = loop_bar(232, KEYS[1], t_either - 0.3, True)
assert [fa, fb] == FIXED
figs["TwoKeys"] = join(
    g("fade", t_walks, txt(8, 18, "two 8 bit keys (a toy)", 12, MUT, "start")),
    keyrow(28, KEYS[0], t_bit),
    keyrow(100, KEYS[1], t_bit + 0.3),
    g("fade", t_simple, txt(340, 44, "simple loop", 12, CORAL, "end")),
    bar_a, bar_b,
    g("fade", t_extra, txt(352, 85, "light: double, red: add", 12, MUT, "end")),
    g("fade", t_const, line("M8 170 H352", MID, 2, True) + txt(8, 196, "constant time: the same work for 0 and 1", 13, LIME, "start", weight=600)),
    fix_a, fix_b,
    g("up", t_2003, rect(8, 256, 344, 36, P, 8, CORAL) + txt(180, 279, "2003: a web server's key, timed over a LAN", 13, CORAL, weight=600)),
)

# ---------- 13 table lookup ----------
t_keeps, t_cache, t_read, t_fast, t_other, t_notice, t_const13, t_entry, t_linux = (
    T(13, "keeps recently", 0.4), T(13, "in a cache", 2.2), T(13, "Read a table", 3.8), T(13, "becomes fast", 5.8),
    T(13, "Another program", 7.2), T(13, "notice which", 9.2), T(13, "Constant time code", 10.6), T(13, "every entry", 12.0),
    T(13, "Linux short", 14.6))
SECRET_I = CACHE_SIM.SECRET
assert f"{SECRET_I:04b}" == "1011" and SECRET_I // CACHE_SIM.PER_LINE == 2
TX, TY = 100, 40


def table_cell(i, fill, ink):
    r, c = divmod(i, 4)
    return cell(TX + c * 40, TY + r * 34, 36, 28, str(i), fill, ink, MID if fill == P else None, 13)


grid = "".join(table_cell(i, P, MUT) for i in range(16))
hot = "".join(table_cell(i, LIME if i == SECRET_I else MID, G if i == SECRET_I else LW) for i in range(8, 12))
allhot = "".join(table_cell(i, MID, LW) for i in range(16))
figs["TableCache"] = join(
    g("fade", t_keeps, txt(180, 24, "a toy table: 16 entries, 4 per line", 13, MUT)),
    g("up", t_keeps + 0.2, grid),
    g("fade", t_cache, "".join(txt(70, TY + r * 34 + 19, f"line {r}", 12, MUT, "end") for r in range(4))),
    g("out", t_const13, g("fade", t_read, rect(8, 8 + 4 * 34 + 40, 344, 30, P, 8, LIME)
      + txt(180, 208, f"secret index {SECRET_I} = binary 1011", 14, LIME, weight=600))),
    g("out", t_const13, g("fade", t_fast, hot + rect(TX - 4, TY + 2 * 34 - 3, 164, 34, "none", 6, LIME, 3)
      + txt(322, TY + 2 * 34 + 19, "fast", 14, LIME, weight=600))),
    g("out", t_const13, g("fade", t_other, person(36, 236, "other", CORAL, INK, 14))),
    g("out", t_const13, g("up", t_notice, rect(66, 220, 286, 34, P, 8, CORAL)
      + txt(209, 242, "fast line 2: top bits are 10", 14, CORAL, weight=600))),
    g("fade", t_entry, allhot + rect(TX - 4, TY - 3, 164, 4 * 34 + 2, "none", 6, LIME, 3)
      + rect(8, 184, 344, 30, P, 8, LIME) + txt(180, 204, "every entry read, every line warm", 14, LIME, weight=600)),
    g("fade", t_entry + 0.5, txt(180, 240, "nothing to tell apart", 14, LW, weight=600)),
    cap("Linux short: CPU caches", t_linux, y=286, fs=13, color=MUT),
)

# ---------- 14 Minerva loop turns ----------
t_2019, t_found, t_card, t_draws, t_nonce, t_shorter, t_fewer, t_fews, t_recover = (
    T(14, "two thousand and nineteen", 0.4), T(14, "found signing libraries", 2.4), T(14, "smart card", 4.0), T(14, "ECDSA draws", 6.0),
    T(14, "the nonce", 7.4), T(14, "shorter nonce", 9.4), T(14, "fewer loop turns", 10.8), T(14, "few hundred", 12.8),
    T(14, "recover private keys", 16.0))
SHORT_LOOP = FASTEST[0]
assert BITS == 256 and SHORT_LOOP == 243
SC = 300 / BITS


def nonce_bar(y, loops, color, t):
    lead = BITS - loops
    out = rect(8, y, 300, 22, P, 5, MID)
    if lead:
        out += rect(8, y, lead * SC, 22, "#c4d8cc", 2)
    out += f'<rect class="grow" style="--d:{t:.2f}s" x="{8 + lead * SC:g}" y="{y}" width="{loops * SC:g}" height="22" rx="4" fill="{color}"/>'
    return out


figs["LoopTurns"] = join(
    g("up", t_2019, rect(8, 8, 344, 34, P, 8, LW) + txt(180, 31, "Minerva, 2019: signing time leaked", 14, LW, weight=600)),
    g("fade", t_card, txt(180, 62, "found in libraries and a smart card", 13, MUT)),
    g("fade", t_nonce, txt(8, 88, "nonce, first bit on the left", 12, MUT, "start")),
    g("up", t_nonce, nonce_bar(94, BITS, LW, t_shorter - 0.2)),
    g("fade", t_shorter, txt(352, 110, str(BITS), 13, LW, "end", weight=600)),
    g("up", t_shorter, nonce_bar(130, SHORT_LOOP, LIME, t_shorter + 0.2)),
    g("fade", t_fewer, txt(352, 146, str(SHORT_LOOP), 13, LIME, "end", weight=600)),
    g("fade", t_fewer, txt(8, 172, "grey: leading zeros, no loop turn (toy model)", 12, MUT, "start")),
    g("pop", t_fews, rect(8, 188, 344, 42, P, 10, LIME) + txt(180, 214, "hundreds to thousands of timed signatures", 14, LIME, weight=600)),
    drawn("M180 232 V244 m-7 -7 l7 7 l7 -7", t_recover - 0.4, LW, 3),
    g("pop", t_recover, rect(90, 248, 180, 38, CORAL, 10) + txt(180, 272, "private key", 16, INK, weight=600)),
)

# ---------- 15 pick the fastest ----------
t_how, t_time, t_keep20, t_every15, t_five, t_seven, t_lattice = (
    T(15, "How does timing help", 0.2), T(15, "two thousand signatures", 2.6), T(15, "keep the twenty", 4.6), T(15, "Every one", 6.4),
    T(15, "five bits short", 8.0), T(15, "Part seven", 10.0), T(15, "lattice math", 13.0))
cnt = {}
for v in LOOPS:
    cnt[v] = cnt.get(v, 0) + 1
xs = list(range(243, 257))
tail = [v for v in xs if v <= 251]
assert sum(cnt.get(v, 0) for v in range(0, 243)) == 0 and sum(cnt.get(v, 0) for v in tail) >= 20
acc = 0
for v in tail:
    acc += cnt.get(v, 0)
    if acc >= 20:
        break
assert v == FASTEST[-1]
BW = 23
import math  # noqa: E402

hist = []
for i, v in enumerate(xs):
    n = cnt.get(v, 0)
    h = 0 if not n else max(4, 130 * math.sqrt(n / cnt[256]))
    x = 12 + i * (BW + 1)
    col = CORAL if v <= FASTEST[-1] else MID
    hist.append(f'<rect class="up" style="--d:{t_time + i * 0.05:.2f}s" x="{x}" y="{178 - h:.1f}" width="{BW - 2}" height="{h:.1f}" rx="3" fill="{col}"/>')
    if v in (243, 246, 249, 252, 256):
        hist.append(g("fade", t_time, txt(x + BW / 2 - 1, 194, str(v), 12, MUT)))
    if v >= 253:
        hist.append(g("fade", t_time + 0.8, txt(x + BW / 2 - 1, 172 - h, str(n), 12, LW)))
boundx = 12 + (FASTEST[-1] - 243 + 1) * (BW + 1) - 2
figs["PickFastest"] = join(
    g("fade", t_time, txt(180, 20, "2,000 signatures, by loop turns (our toy)", 13, MUT)),
    g("fade", t_time, line("M10 178 H350", MID, 2)),
    g("fade", t_time, txt(12, 40, "heights compressed", 12, MUT, "start")),
    *hist,
    g("fade", t_keep20, rect(8, 110, boundx - 8, 70, "none", 8, CORAL, 3) + txt(8, 100, "the fastest 20 are in this tail", 13, CORAL, "start", weight=600)),
    g("pop", t_five, rect(8, 204, 344, 34, P, 8, CORAL) + txt(180, 226, f"each nonce at least {BITS - FASTEST[-1]} bits short", 14, CORAL, weight=600)),
    drawn("M180 240 V250 m-6 -6 l6 6 l6 -6", t_lattice - 0.4, LW, 3),
    g("pop", t_lattice, rect(62, 256, 236, 32, LIME, 10) + txt(180, 277, "lattice math finds the key", 14, G, weight=600)),
)

# ---------- 16 same nonce ----------
t_made, t_stops, t_timing, t_again16, t_many, t_avg16, t_code = (
    T(16, "from the key and the message", 1.6), T(16, "stops repeats", 4.0), T(16, "not timing", 5.4), T(16, "same nonce again", 7.6),
    T(16, "timing it many times", 9.8), T(16, "average the noise", 11.4), T(16, "signing code itself", 13.6))
# Scattered measurements of one signature, around one true time (illustration of noise, no numbers).
import random  # noqa: E402

_r = random.Random(7)
dots = []
for i in range(24):
    x = 210 + _r.gauss(0, 46)
    y = 198 + _r.uniform(-12, 12)
    x = max(24, min(336, x))
    dots.append(g("pop", t_many + i * 0.06, circle(round(x, 1), round(y, 1), 4, MUT)))
figs["SameNonce"] = join(
    g("up", 0.3, pill(8, 14, 104, 32, "message", LW, LW, G, 14) + txt(128, 36, "+", 18, MUT) + pill(142, 14, 92, 32, "key", P, LIME, LW, 14)),
    g("up", t_made, rect(250, 14, 102, 32, MID, 8, LW) + txt(301, 35, "nonce", 14, LW, weight=600)),
    drawn("M236 30 H246 m-7 -6 l7 6 l-7 6", t_made, LW, 3),
    g("pop", t_stops, rect(8, 62, 168, 34, P, 8, LIME) + txt(92, 84, "no repeats, no bias", 13, LIME, weight=600)),
    g("pop", t_timing, rect(184, 62, 168, 34, P, 8, CORAL) + txt(268, 84, "timing still leaks", 13, CORAL, weight=600)),
    g("up", t_again16, "".join(pill(8 + i * 116, 112, 108, 30, "same nonce", P, MID, LW, 13) for i in range(3))),
    g("fade", t_again16 + 0.3, txt(180, 162, "same message, so sign it again", 13, MUT)),
    g("fade", t_many, line("M20 198 H340", MID, 2)),
    *dots,
    g("fade", t_avg16, line("M210 172 V226", LIME, 3) + txt(210, 246, "the average: true time", 13, LIME, weight=600)),
    cap("fix the code, not only the nonce", t_code, y=282, fs=16),
)

# ---------- 17 safe signer ----------
t_three, t_checks17, t_lib17, t_date, t_only, t_sd, t_limits, t_leak = (
    T(17, "three things", 0.5), T(17, "checks tags", 2.0), T(17, "It signs", 3.8), T(17, "up to date", 4.6),
    T(17, "only the withdrawal", 7.0), T(17, "System Design", 9.0), T(17, "limits who can", 11.0), T(17, "must not leak", 13.4))
figs["SafeSigner"] = join(
    g("up", 0.2, rect(8, 14, 118, 60, P, 10, MID) + txt(67, 40, "withdrawal", 13, LW, weight=600) + txt(67, 58, "service", 13, LW, weight=600)),
    g("up", t_three, rect(204, 8, 148, 194, MID, 14, LW) + txt(278, 30, "signer", 15, LW, weight=600)),
    g("fade", t_checks17, rect(214, 44, 128, 62, P, 8, LIME) + txt(278, 62, "1. check the tag", 12, LIME, weight=600)
      + "".join(rect(224 + i * 14, 70, 11, 14, LIME, 2) for i in range(8)) + txt(278, 98, "library compare", 12, MUT)),
    g("fade", t_lib17, rect(214, 116, 128, 62, P, 8, LIME) + txt(278, 136, "2. sign", 12, LIME, weight=600)
      + txt(278, 156, "constant time", 12, LW)),
    g("pop", t_date, txt(278, 172, "library, kept new", 12, MUT)),
    g("fade", t_only, drawn("M128 44 H200 m-8 -6 l8 6 l-8 6", t_only, LIME, 3) + txt(165, 34, "only door", 12, LIME)),
    g("up", t_only + 0.4, mallory(46, 150) + line("M76 144 L190 116", CORAL, 3, True)),
    g("pop", t_only + 0.8, cross(150, 126, 9)),
    g("fade", t_sd, txt(8, 218, "3. narrow door: System Design, signing services", 12, MUT, "start")),
    g("pop", t_limits, rect(8, 232, 164, 32, P, 8, MUT) + txt(90, 253, "limits who can time", 12, LW)),
    g("pop", t_leak, rect(188, 232, 164, 32, P, 8, CORAL) + txt(270, 253, "code must not leak", 12, CORAL, weight=600)),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written")
