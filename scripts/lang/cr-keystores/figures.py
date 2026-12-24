"""Generate the cr-keystores short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/cr-keystores/figures.py src/components/shorts/figures/cr-keystores
Every hex value and count is parsed from sims/*.out (checked by check.py); the timings of one guess come from
measured.json (measure.py, one machine). Animation timings come from the narration's word timings in
public/shorts/cr-keystores/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-keystores"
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


# ---------- checked values ----------
def out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def find(pattern, text):
    m = re.search(pattern, text)
    assert m, pattern
    return m.groups()


VEC, SALT, COST = out("vectors"), out("salt"), out("cost")
(DK, CK, MK) = find(r"right password: derived key (\w+) cipher key half (\w+) mac half (\w+)", VEC)
(CT, MAC, MAC2) = find(r"ciphertext (\w+) stored mac (\w+) computed (\w+)", VEC)
(PRIV, ADDR) = find(r"private key (\w+) address (\w+)", VEC)
(FSALT, FIV) = find(r"file salt (\w+) iv (\w+)", VEC)
(WPW, WDK, WMAC) = find(r"wrong password '(\w+)': derived key (\w+) computed mac (\w+)", VEC)
(IV0, IV1) = find(r"iv first byte (\w\w) -> (\w\w): MAC still matches", VEC)
(PRIV2,) = find(r"key opens with no error: \w+ -> (\w+),", VEC)
(ADDR2,) = find(r"address \w+ -> (\w+):", VEC)
assert MAC == MAC2 and WMAC != MAC
SALTS = re.findall(r"(\w+): password sunshine, salt (\w+) -> key (\w+)", SALT)
assert len(SALTS) == 2 and SALTS[0][2] != SALTS[1][2]
(STD_MIB, AT_ONCE) = find(r"standard: n=\d+, memory per guess (\d+) MiB, guesses at once in 16 GiB: (\d+)", COST)
(LIGHT_MIB,) = find(r"light: n=\d+, memory per guess (\d+) MiB", COST)
(B_PW, B_LIST) = find(r"about (\d+) bits; a list of a million words: about (\d+) bits", COST)
assert (STD_MIB, LIGHT_MIB, AT_ONCE) == ("256", "4", "64")

M = json.load(open(os.path.join(HERE, "measured.json")))
SHA_S, SLOW_S = M["sha256_seconds"], M["scrypt_standard_seconds"]
MILLION_FAST, MILLION_SLOW_DAYS = SHA_S * 1e6, SLOW_S * 1e6 / 86400
THOUSAND_MIN = SLOW_S * 1000 / 60
# the narration says these
assert SHA_S < 1e-6 and 0.4 <= SLOW_S <= 0.6 and MILLION_FAST < 1 and 5 < MILLION_SLOW_DAYS < 6.5 and 7 <= THOUSAND_MIN <= 9


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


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


def down(x, y1, y2, d, color=LW):
    """An arrow pointing down from y1 to y2."""
    return drawn(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", d, color, 2.8)


def right(x1, x2, y, d, color=LW):
    return drawn(f"M{x1:g} {y:g} H{x2:g} m-7 -6 l7 6 l-7 6", d, color, 2.8)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def lock(x, y, color=LW):
    return line(f"M{x - 5:g} {y - 2:g} V{y - 6:g} a5 5 0 0 1 10 0 V{y - 2:g}", color, 2.2) + rect(x - 8, y - 3, 16, 12, color, 3)


def person(x, y, name, fill=LW, ink=G, r=15):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 16, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def mallory(x, y, r=15):
    return person(x, y, "Mallory", CORAL, INK, r)


def key(x, y, color=LIME):
    """A key lying flat; (x, y) is the centre of its ring; it is about 46 wide."""
    return (circle(x, y, 9, "none", color, 4.5) + line(f"M{x + 9:g} {y:g} H{x + 34:g} m-10 0 v9 m9 -9 v7", color, 4.5))


def file_box(x, y, w, h, name, stroke=LW):
    """A file with a folded corner and a name on top."""
    path = f"M{x:g} {y + 8:g} a8 8 0 0 1 8 -8 H{x + w - 16:g} l16 16 V{y + h - 8:g} a8 8 0 0 1 -8 8 H{x + 8:g} a8 8 0 0 1 -8 -8 Z"
    return (f'<path d="{path}" fill="{P}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>'
            + line(f"M{x + w - 16:g} {y:g} V{y + 16:g} H{x + w:g}", stroke, 2) + txt(x + w / 2, y + 19, name, 12, MUT))


def mill(x, y, w, h, label="slow mill"):
    """The key mill: a funnel on a box. (x, y) is the top of the funnel."""
    cx = x + w / 2
    hop = f"M{cx - 26:g} {y:g} H{cx + 26:g} L{cx + 12:g} {y + 16:g} H{cx - 12:g} Z"
    return (f'<path d="{hop}" fill="{LW}"/>' + rect(x, y + 16, w, h - 16, P, 12, LW)
            + txt(cx, y + 36, label, 14, LW, weight=600) + rect(x + 10, y + h - 20, w - 20, 10, MID, 5))


def grind(x, y, w, h, t0, t1, n=8, color=LIME):
    """The mill's progress bar filling between t0 and t1 (same geometry as mill)."""
    bw = (w - 20) / n
    step = max(t1 - t0, 0.6) / n
    return "".join(g("fade", t0 + i * step, rect(x + 10 + i * bw, y + h - 20, bw - 1.5, 10, color, 2)) for i in range(n))


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, pill(36, 18, 130, 34, "password", LW, LW, G, 15) + pill(194, 18, 130, 34, "random salt", P, MUT, LW, 14)),
    down(130, 56, 82, 0.6), down(230, 56, 82, 0.6),
    g("up", 0.8, mill(100, 82, 160, 96)),
    grind(100, 82, 160, 96, 1.2, 2.2),
    down(180, 182, 204, 2.2, LIME),
    g("pop", 2.4, rect(118, 208, 124, 40, P, 10, LIME) + key(140, 228) + txt(212, 233, "key", 14, LIME, weight=600)),
    g("fade", 2.8, rect(262, 208, 78, 62, MID, 10, LW) + lock(301, 232) + txt(301, 260, "keystore", 12, LW)
      + right(244, 258, 228, 2.8, LIME)),
    cap("slow on purpose", 2.6, y=286, fs=18),
)

# ---------- 2 the puzzle ----------
t_keep, t_copy, t_guess, t_site, t_stand = (
    T(2, "keeps her private", 0.6), T(2, "copies that file", 3.5), T(2, "guess passwords", 5.5),
    T(2, "no website", 7.5), T(2, "What stands", 9.5))
kfile = file_box(70, 30, 92, 70, "locked file") + lock(116, 72)
figs["FileStolen"] = join(
    g("fade", 0.2, person(34, 58, "Alice")),
    g("up", t_keep, kfile),
    g("fade", t_copy, move(t_copy + 0.1, -132, 0, file_box(202, 30, 92, 70, "copy", CORAL) + lock(248, 72, CORAL))),
    g("fade", t_copy, mallory(326, 58)),
    g("up", t_guess, rect(70, 126, 282, 92, P, 12, CORAL) + txt(211, 146, "Mallory's own machine", 12, MUT)),
    g("pop", t_guess + 0.2, pill(82, 158, 80, 28, "123456?", MID, MID, LW, 13, True)),
    g("pop", t_guess + 0.7, pill(171, 158, 80, 28, "qwerty?", MID, MID, LW, 13, True)),
    g("pop", t_guess + 1.2, pill(260, 158, 80, 28, "love12?", MID, MID, LW, 13, True)),
    g("fade", t_guess + 1.7, txt(211, 208, "again, and again…", 12, MUT)),
    g("up", t_site, pill(128, 232, 166, 30, "try limit: none", P, MID, MUT)),
    cap("what stands in the way?", t_stand, y=288, color=CORAL, fs=17),
)

# ---------- 4 a password is not a key ----------
t_key, t_short, t_eight, t_128, t_real, t_never = (
    T(4, "long block", 0.8), T(4, "A password is short", 3.0), T(4, "Eight random", 5.0), T(4, "one hundred twenty", 8.0),
    T(4, "Real passwords", 10.0), T(4, "So never", 12.0))
FULL = 328


def bar(y, label, bits, fill, d, note_fill=LW):
    w = FULL * bits / 128
    return (g("fade", d, txt(16, y - 8, label, 13, MUT, "start")) + rect(16, y, FULL, 24, P, 6)
            + g("grow", d, rect(16, y, w, 24, fill, 6))
            + g("fade", d + 0.8, txt(min(24 + w, 200) if w < 280 else 180, y + 17,
                                       f"{bits} bits" if w >= 280 else f"about {bits} bits", 13,
                                       G if w >= 280 else note_fill, "middle" if w >= 280 else "start", weight=600)))


figs["NotKey"] = join(
    txt(180, 22, "how many choices, counted in bits", 13, LW, weight=600),
    bar(66, "a key: random bytes", 128, LIME, t_key),
    bar(132, "8 random lowercase letters", int(B_PW), LW, t_eight),
    bar(198, "a word from a list of a million", int(B_LIST), CORAL, t_real),
    g("pop", t_never, pill(56, 240, 248, 34, "password is not the key", P, CORAL, CORAL, 15)),
)

# ---------- 5 the slow mill ----------
t_kdf, t_drop, t_turns, t_out, t_ident, t_here, t_once, t_mal = (
    T(5, "key derivation", 0.8), T(5, "drops in", 3.0), T(5, "turns for", 4.0), T(5, "full size key", 5.0),
    T(5, "password storage", 7.0), T(5, "Here it makes", 9.5), T(5, "turns the mill once", 11.0), T(5, "Mallory must", 12.5))
figs["SlowMill"] = join(
    g("fade", t_kdf, txt(180, 18, "key derivation function", 14, LIME, weight=600)),
    g("up", 0.3, person(34, 50, "Alice")),
    g("fade", t_drop, pill(66, 34, 106, 30, "password", LW, LW, G, 14)),
    g("up", 0.4, mill(100, 74, 160, 92)),
    drawn("M119 68 V74 H180 V80", t_drop + 0.2, LW, 2.5),
    grind(100, 74, 160, 92, t_turns, t_out),
    g("fade", t_out, right(262, 286, 130, t_out, LIME)),
    g("pop", t_out + 0.3, key(302, 130) + txt(320, 156, "key", 13, LIME, weight=600)),
    g("up", t_ident, pill(14, 180, 160, 30, "check a password", P, MID, MUT)),
    g("up", t_here, pill(186, 180, 160, 30, "make a key", P, LIME, LIME)),
    g("up", t_once, txt(62, 242, "Alice", 13, LW, weight=600) + rect(106, 228, 26, 20, LIME, 5)
      + txt(188, 242, "1 grind", 13, LIME, "start", weight=600)),
    g("fade", t_mal, txt(62, 276, "Mallory", 13, CORAL, weight=600)),
    join(*[g("pop", t_mal + 0.2 + i * 0.16, rect(106 + i * 30, 262, 26, 20, CORAL, 5)) for i in range(6)]),
    g("fade", t_mal + 1.2, txt(322, 276, "…", 18, CORAL, weight=600)),
)

# ---------- 6 the price of a guess ----------
t_timed, t_fast, t_slow, t_million, t_under, t_days = (
    T(6, "We timed", 0.3), T(6, "fast hash", 2.0), T(6, "with scrypt", 6.0), T(6, "A million", 9.0),
    T(6, "under a second", 11.0), T(6, "over five days", 13.0))
dots = join(*[g("fade", t_fast + i * 0.07, move(t_fast + i * 0.07, -(i * 17), 0, circle(34 + i * 17, 62, 6, CORAL)))
              for i in range(19)])
figs["GuessPrice"] = join(
    g("fade", t_timed, txt(180, 14, "measured on one machine", 12, MUT)),
    g("up", t_fast, txt(16, 42, "SHA-256, one hash", 13, LW, "start", weight=600)
      + txt(344, 42, f"{SHA_S * 1e6:.1f} µs a guess", 13, CORAL, "end", weight=600)),
    dots,
    g("up", t_slow, txt(16, 108, "scrypt, slow function", 13, LW, "start", weight=600)
      + txt(344, 108, f"{SLOW_S:.1f} s a guess", 13, LIME, "end", weight=600) + rect(16, 118, 328, 22, P, 6)),
    g("fade", t_slow + 0.2, g("grow", t_slow + 0.2, rect(16, 118, 112, 22, LIME, 6)) + txt(138, 134, "one guess…", 12, MUT, "start")),
    g("up", t_million, txt(180, 180, "one million guesses", 15, LW, weight=600)),
    g("up", t_under, rect(16, 196, 156, 62, P, 10, CORAL) + txt(94, 218, "SHA-256", 13, MUT)
      + txt(94, 244, f"{MILLION_FAST:.1f} seconds", 17, CORAL, weight=600)),
    g("up", t_days, rect(188, 196, 156, 62, P, 10, LIME) + txt(266, 218, "scrypt", 13, MUT)
      + txt(266, 244, f"{MILLION_SLOW_DAYS:.1f} days", 17, LIME, weight=600)),
    cap("on one core", t_days + 0.5, y=284, color=MUT, fs=13),
)

# ---------- 7 salt ----------
t_salt, t_into, t_both, t_keys, t_cannot, t_own = (
    T(7, "A salt", 0.3), T(7, "goes into", 3.0), T(7, "both pick", 5.5), T(7, "two unrelated", 7.0),
    T(7, "cannot grind", 9.0), T(7, "Each file", 12.0))


def side(x, name, salt_hex, key_hex, tb):
    return join(
        g("up", 0.2, person(x + 30, 30, name)),
        g("fade", t_both, pill(x + 62, 16, 90, 28, "sunshine", LW, LW, G, 13, True)),
        g("up", t_salt, rect(x + 6, 70, 146, 28, P, 8, MUT) + txt(x + 79, 89, "salt " + salt_hex[:6] + "…", 13, LW, code=True)),
        g("up", t_into, mill(x + 14, 108, 130, 76, "mill")),
        grind(x + 14, 108, 130, 76, t_both + 0.3, t_keys),
        g("fade", t_keys, down(x + 79, 186, 202, t_keys, LIME)),
        g("pop", t_keys + 0.2, rect(x + 6, 206, 146, 30, P, 8, LIME) + txt(x + 79, 226, "key " + key_hex[:6] + "…", 13, LIME, code=True)),
    )


figs["Salted"] = join(
    side(0, *SALTS[0], 0),
    side(202, *SALTS[1], 1),
    g("up", t_cannot, pill(36, 248, 288, 30, "one list for every file: no", P, CORAL, CORAL)),
    cap("each file pays its own grind", t_own, y=295, fs=13),
)

# ---------- 8 memory hard ----------
t_chips, t_fills, t_std, t_hold, t_hard, t_argon, t_old = (
    T(8, "side by side", 1.0), T(8, "fill a big block", 4.0), T(8, "two hundred fifty", 7.0), T(8, "Sixteen gigabytes", 10.0),
    T(8, "memory hard", 13.0), T(8, "Argon2", 14.0), T(8, "Older PBKDF2", 16.0))
cells = []
for r in range(4):
    for c in range(16):
        i = r * 16 + c
        cells.append(g("pop", t_hold + 0.5 + i * 0.018, rect(22 + c * 20, 98 + r * 22, 17, 19, LIME, 3)))
assert len(cells) == int(AT_ONCE)
tiny = join(*[g("pop", t_old + 0.3 + i * 0.012, rect(17 + (i % 41) * 8, 258 + (i // 41) * 7, 5.5, 5, CORAL, 1))
              for i in range(123)])
figs["MemoryHard"] = join(
    g("up", t_chips, txt(180, 18, "many guesses side by side", 13, LW, weight=600)
      + join(*[rect(52 + i * 66, 26, 54, 20, CORAL, 5) + txt(79 + i * 66, 41, "guess", 12, INK, weight=600) for i in range(4)])),
    g("up", t_fills, rect(12, 60, 336, 134, P, 12, LW) + txt(24, 83, "memory: 16 GiB", 15, MUT, "start")),
    g("pop", t_std, pill(198, 66, 142, 24, f"{STD_MIB} MiB each", MID, LIME, LIME, 15)),
    join(*cells),
    g("fade", t_hold + 1.6, txt(180, 213, f"only {AT_ONCE} at once: memory hard", 16, LIME, weight=600)),
    g("fade", t_std, txt(180, 231, "Geth standard, at the time of writing", 13, MUT)),
    g("fade", t_old, txt(180, 251, "PBKDF2: little memory per guess", 15, CORAL, weight=600)),
    tiny,
    g("fade", t_old + 1.6, txt(180, 294, "so far more fit at once", 15, CORAL, weight=600)),
)

# ---------- 9 the keystore file ----------
t_small, t_name, t_settings, t_cipher, t_locked, t_mac, t_missing, t_else, t_pbk = (
    T(9, "keystore", 1.5), T(9, "function's name", 4.0), T(9, "settings and salt", 6.0), T(9, "the cipher", 7.5),
    T(9, "locked key", 8.5), T(9, "a MAC", 10.0), T(9, "Only the password", 13.0), T(9, "Anyone with", 15.0),
    T(9, "may use PBKDF2", 18.0))


def row(y, k, v, t, color=LW):
    return g("up", t, txt(28, y, k, 15, MUT, "start", True) + txt(150, y, v, 15, color, "start", True))


figs["KeystoreFile"] = join(
    g("up", t_small, file_box(14, 10, 332, 230, "keystore.json")),
    row(52, "kdf", "scrypt", t_name, LIME),
    row(76, "kdfparams", "n, r, p, dklen", t_settings),
    row(96, "", "salt " + FSALT + "…", t_settings + 0.3),
    row(124, "cipher", "aes-128-ctr", t_cipher),
    row(144, "", "iv " + FIV + "…", t_cipher + 0.3),
    row(172, "ciphertext", CT[:6] + "… locked key", t_locked, LIME),
    row(200, "mac", MAC[:6] + "… tag", t_mac, LIME),
    g("fade", t_else, txt(180, 230, "all readable by anyone", 15, CORAL, weight=600)),
    g("pop", t_missing, rect(86, 246, 188, 30, P, 8, CORAL, 2, True) + txt(180, 267, "password: not here", 15, CORAL, weight=600)),
    g("fade", t_pbk, txt(180, 296, "kdf may also be pbkdf2", 14, MUT)),
)

# ---------- 10 two keys ----------
t_types, t_reads, t_grinds, t_bytes, t_first, t_last = (
    T(10, "types her", 0.5), T(10, "reads the settings", 2.5), T(10, "grinds out", 5.0), T(10, "thirty two bytes", 6.0),
    T(10, "first sixteen", 8.0), T(10, "last sixteen", 10.5))
figs["TwoKeys"] = join(
    g("up", t_types, person(34, 40, "Alice") + pill(62, 24, 110, 30, "password", LW, LW, G, 14)),
    g("up", t_reads, pill(196, 24, 150, 30, "settings + salt", P, MUT, LW)),
    g("up", 0.3, mill(110, 70, 140, 86)),
    down(130, 58, 70, t_types + 0.4), down(232, 58, 70, t_reads + 0.3),
    grind(110, 70, 140, 86, t_grinds, t_bytes),
    g("fade", t_bytes, down(180, 158, 172, t_bytes, LIME)),
    g("fade", t_bytes + 0.2, txt(180, 270, "32 bytes, from a published test vector", 12, MUT)),
    # one 32 byte strip that splits into two halves
    g("fade", t_bytes + 0.2, move(t_first, 8, 0, rect(14, 176, 162, 44, LW, 8) + txt(95, 204, DK[:8] + "…", 14, G, code=True, weight=600))),
    g("fade", t_bytes + 0.2, move(t_first, -8, 0, rect(184, 176, 162, 44, LW, 8) + txt(265, 204, MK[:8] + "…", 14, G, code=True, weight=600))),
    g("pop", t_first + 0.4, pill(30, 226, 130, 28, "cipher key", P, LIME, LIME)),
    g("pop", t_last, pill(200, 226, 130, 28, "tag key", P, LIME, LIME)),
)

# ---------- 11 check the tag ----------
t_hash, t_kec, t_equal, t_match, t_then, t_aes, t_priv = (
    T(11, "hashes the tag", 1.0), T(11, "Keccak", 4.0), T(11, "must equal", 6.0), T(11, "it matches", 8.0),
    T(11, "Only then", 9.5), T(11, "AES", 11.0), T(11, "private key", 13.0))
figs["TagCheck"] = join(
    g("up", t_hash, pill(14, 12, 150, 30, "tag key " + MK[:4] + "…", LW, LW, G, 13, True)
      + pill(196, 12, 150, 30, "locked " + CT[:4] + "…", P, LW, LW, 13, True)),
    down(89, 46, 60, t_hash + 0.3), down(271, 46, 60, t_hash + 0.3),
    g("up", t_kec, pill(60, 64, 240, 32, "Keccak-256", MID, LW, LW, 14)),
    g("fade", t_kec + 0.3, down(100, 98, 112, t_kec + 0.3)),
    g("up", t_kec + 0.4, txt(100, 128, "computed tag", 12, MUT) + pill(34, 134, 132, 30, MAC2[:8] + "…", P, LIME, LW, 13, True)),
    g("up", t_equal, txt(260, 128, "tag in the file", 12, MUT) + pill(194, 134, 132, 30, MAC[:8] + "…", P, LW, LW, 13, True)),
    g("pop", t_match, circle(180, 149, 12, LIME) + tick(180, 149, G)),
    g("up", t_then, pill(14, 184, 124, 30, "cipher key", LW, LW, G) + pill(14, 222, 124, 30, "locked key", P, LW, LW)),
    g("fade", t_aes, right(142, 164, 199, t_aes, LIME) + right(142, 164, 237, t_aes, LIME)),
    g("up", t_aes, rect(168, 184, 66, 68, MID, 10, LW) + txt(201, 224, "AES", 16, LW, weight=600)),
    g("fade", t_priv, right(238, 254, 218, t_priv, LIME)),
    g("pop", t_priv + 0.2, rect(258, 184, 94, 68, LIME, 10) + txt(305, 208, "private key", 12, G, weight=600)
      + txt(305, 236, PRIV[:6] + "…", 13, G, code=True, weight=600)),
    cap("check the tag, then decrypt", t_priv + 0.8, y=284),
)

# ---------- 12 wrong password ----------
t_try, t_still, t_back, t_wrong, t_nomatch, t_nothing, t_paid = (
    T(12, "tries test", 0.8), T(12, "still grinds", 3.0), T(12, "hands back", 4.5), T(12, "wrong one", 6.0),
    T(12, "does not match", 8.0), T(12, "nothing is decrypted", 9.5), T(12, "whole grind", 13.0))
figs["WrongPassword"] = join(
    g("up", 0.2, mallory(32, 34)),
    g("up", t_try, pill(58, 20, 136, 30, WPW, CORAL, CORAL, INK, 13, True)),
    g("up", 0.3, mill(222, 12, 130, 80)),
    right(198, 218, 45, t_try + 0.4, CORAL),
    grind(222, 12, 130, 80, t_still, t_back, color=CORAL),
    g("fade", t_back, down(287, 94, 108, t_back, CORAL)),
    g("pop", t_back + 0.2, pill(218, 112, 134, 30, "key " + WDK[:6] + "…", P, CORAL, LW, 13, True)),
    g("fade", t_wrong, txt(164, 132, "wrong key", 13, CORAL, "middle", weight=600)),
    g("up", t_nomatch - 0.6, txt(90, 168, "computed tag", 12, MUT) + pill(24, 176, 132, 30, WMAC[:8] + "…", P, CORAL, LW, 13, True)
      + txt(270, 168, "tag in the file", 12, MUT) + pill(204, 176, 132, 30, MAC[:8] + "…", P, LW, LW, 13, True)),
    g("pop", t_nomatch, circle(180, 191, 13, CORAL) + cross(180, 191, 5, INK, 3)),
    g("up", t_nothing, rect(24, 222, 312, 36, CORAL, 10) + txt(180, 246, "stop: nothing decrypted", 15, INK, weight=600)),
    cap("each wrong guess pays in full", t_paid, y=286),
)

# ---------- 13 weak password ----------
t_cost, t_add, t_say, t_th, t_eight, t_long = (
    T(13, "cost more", 1.0), T(13, "cannot add", 3.0), T(13, "number one thousand", 5.5), T(13, "At our test", 8.0),
    T(13, "eight minutes", 9.5), T(13, "long random", 12.0))


def lrow(y, num, word, t, fill=P, ink=LW):
    return g("up", t, rect(40, y, 200, 28, fill, 6) + txt(56, y + 19, num, 13, MUT if fill == P else INK, "start", True)
             + txt(130, y + 19, word, 13, ink, "start", True))


figs["WeakPassword"] = join(
    g("up", t_cost, txt(140, 24, "Mallory's guess list", 13, LW, weight=600)),
    lrow(36, "1", "123456", t_cost + 0.2),
    lrow(68, "2", "password", t_cost + 0.4),
    lrow(100, "3", "qwerty", t_cost + 0.6),
    g("fade", t_say - 0.3, txt(140, 148, "…", 18, MUT)),
    lrow(158, "1000", "sunshine", t_say, CORAL, INK),
    g("pop", t_th + 0.2, mallory(300, 68) + txt(300, 126, "1 guess:", 12, MUT) + txt(300, 144, f"{SLOW_S:.1f} s", 14, LW, weight=600)),
    g("pop", t_eight, pill(252, 156, 96, 34, f"{THOUSAND_MIN:.0f} min", P, CORAL, CORAL, 16)),
    g("fade", t_add, txt(180, 212, "slower guesses, same choices", 13, MUT)),
    g("up", t_long, pill(30, 228, 300, 32, "long random password", LIME, LIME, G, 15)),
    cap("slow only multiplies", t_long + 0.6, y=286, color=LIME),
)

# ---------- 14 light settings ----------
t_sit, t_std, t_light, t_fast, t_kind, t_mal = (
    T(14, "sit in the file", 0.8), T(14, "standard setting", 4.0), T(14, "light setting", 7.0),
    T(14, "ten times faster", 9.5), T(14, "kinder to", 11.5), T(14, "Mallory", 13.0))


def setting(y, name, mib, secs, color, t, w):
    return (g("fade", t, txt(16, y, name, 14, LW, "start", weight=600))
            + g("fade", t, txt(16, y + 24, "memory", 12, MUT, "start"))
            + g("grow", t + 0.2, rect(80, y + 12, w, 16, color, 4))
            + g("fade", t + 0.6, txt(86 + w if w < 200 else 344, y + 24 if w < 200 else y, f"{mib} MiB", 13, color,
                                     "start" if w < 200 else "end", weight=600))
            + g("fade", t + 0.6, txt(16, y + 46, "time", 12, MUT, "start") + txt(80, y + 46, secs, 13, LW, "start", weight=600)))


figs["LightSettings"] = join(
    g("fade", t_sit, txt(180, 20, "keystore says: how hard to guess", 13, MUT)),
    setting(56, "Geth standard", STD_MIB, "about 1 s", LIME, t_std, 264),
    setting(138, "Geth light", LIGHT_MIB, "about 0.1 s", CORAL, t_light, 6),
    g("fade", t_fast, txt(344, 184, "10x faster", 14, CORAL, "end", weight=600)),
    g("up", t_kind, pill(20, 214, 150, 34, "small device", P, LIME, LIME, 14)),
    g("up", t_mal, pill(190, 214, 150, 34, "Mallory", CORAL, CORAL, INK, 14)),
    cap("Geth source comments, at the time of writing", t_fast + 0.6, y=284, color=MUT, fs=14),
)

# ---------- 15 outside the tag ----------
t_covers, t_skips, t_flip, t_passes, t_out, t_geth, t_addr, t_one = (
    T(15, "covers only", 0.8), T(15, "It skips", 3.0), T(15, "Flip one bit", 6.0), T(15, "still passes", 7.5),
    T(15, "completely different", 9.0), T(15, "When Geth", 11.5), T(15, "checks the address", 14.0), T(15, "catches this", 16.0))
figs["OutsideTag"] = join(
    g("up", 0.2, rect(14, 34, 160, 40, P, 8, LW) + txt(94, 59, "locked " + CT[:6] + "…", 13, LW, code=True)),
    g("up", 0.3, rect(206, 34, 140, 40, P, 8, MUT)),
    g("out", t_flip, txt(276, 59, "iv " + IV0 + "…", 14, LW, code=True)),
    g("fade", t_flip + 0.2, rect(210, 38, 132, 32, CORAL, 6) + txt(276, 59, "iv " + IV1 + "…", 14, INK, code=True, weight=600)),
    g("fade", t_covers, line("M14 82 v8 H174 v-8", LIME, 3) + txt(94, 111, "tag covers this", 15, LIME, weight=600)),
    g("fade", t_skips, txt(276, 96, "not covered", 15, CORAL, weight=600)),
    g("fade", t_flip, txt(262, 20, "Mallory flips 1 bit", 15, CORAL, weight=600)),
    g("pop", t_passes, pill(30, 122, 130, 30, "tag: passes", LIME, LIME, G, 16)),
    g("up", t_out, txt(14, 180, "key", 13, MUT, "start") + txt(96, 180, PRIV[:8] + "…", 14, LW, "middle", True)
      + right(146, 184, 175, t_out + 0.2, CORAL) + rect(192, 162, 154, 28, CORAL, 6) + txt(269, 181, PRIV2[:8] + "…", 14, INK, code=True, weight=600)),
    g("up", t_geth, rect(14, 204, 332, 58, P, 10, LW) + txt(180, 224, "Geth: the right address?", 15, LW, weight=600)),
    g("up", t_addr, txt(92, 250, ADDR[:8] + "…", 15, LIME, code=True) + txt(268, 250, ADDR2[:8] + "…", 15, CORAL, code=True)
      + cross(180, 244, 6)),
    cap("the format has no tag on the iv", t_one, y=288, color=CORAL, fs=16),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body.strip() + "\n")
print(f"wrote {len(figs)} figures to {OUT}; narration {'found' if CARDS else 'missing (placeholder timings)'}")
