"""Generate the bc-hd-wallets short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-hd-wallets/figures.py src/components/shorts/figures/bc-hd-wallets
Every word, bit, key and address comes from the helpers and sims next to this file. Animation timings come from
the narration's word timings in public/shorts/bc-hd-wallets/audio/manifest.json; without it, placeholders are used.
"""
import hashlib
import hmac
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _hd  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-hd-wallets"
G_, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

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


# ---------- drawing helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def attr(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def g(cls, d, *body):
    return f"<g{attr(cls, d)}>" + "".join(body) + "</g>"


def mv(d, dx, dy, *body):
    """Starts offset by dx, dy and slides into place at d."""
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">' + "".join(body) + "</g>"


def during(t0, t1, *body):
    """Shown from t0 until t1."""
    return g("out", t1, g("fade", t0, *body))


def txt(x, y, s, fs=13, fill=LW, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=None):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += f' stroke-dasharray="{dash}"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def box(x, y, w, h, label, fill=P, ink=LW, stroke=None, fs=14, code=False, weight=600):
    return rect(x, y, w, h, fill, 9, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, "middle", code, weight)


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def path(d, color=LW, sw=3, dash=None):
    s = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def draw(d, color, t, sw=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def down(x, y0, y1, color=LW, sw=3):
    return path(f"M{x} {y0} V{y1} M{x - 6} {y1 - 7} L{x} {y1} L{x + 6} {y1 - 7}", color, sw)


def right(x0, x1, y, color=LW, sw=3):
    return path(f"M{x0} {y} H{x1} M{x1 - 7} {y - 6} L{x1} {y} L{x1 - 7} {y + 6}", color, sw)


def cap(s, t, y=286, color=LIME, fs=15):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


def short(h, a=6, b=4):
    return h[:a] + "…" + h[-b:]


def key_icon(x, y, color, k=1.0):
    """A small key, about 30 by 12 units times k."""
    return (circle(x, y, 5 * k, "none", color, 3 * k) + path(f"M{x + 5 * k} {y} H{x + 20 * k} M{x + 15 * k} {y} V{y + 5 * k} M{x + 20 * k} {y} V{y + 5 * k}", color, 3 * k))


def lock(x, y, color, opened=False):
    """A padlock with its body top-left at x, y (24 wide)."""
    arc = f"M{x + 5} {y} V{y - 7} a7 7 0 0 1 14 0 V{y}" if not opened else f"M{x + 5} {y} V{y - 9} a7 7 0 0 1 14 0 V{y - 6}"
    return path(arc, color, 4) + rect(x, y, 24, 19, color, 4) + circle(x + 12, y + 9, 3, G_)


def word_grid(words, x0, y0, cw, rh, cols=3, fill=WHITE, ink=G_, fs=13, nums=False):
    out = []
    for i, w in enumerate(words):
        x, y = x0 + (i % cols) * cw, y0 + (i // cols) * rh
        out.append(rect(x, y, cw - 6, rh - 5, fill, 5))
        label = f"{i + 1} {w}" if nums else w
        out.append(txt(x + (cw - 6) / 2, y + (rh - 5) / 2 + fs * 0.36, label, fs, ink, weight=600))
    return out


# ---------- numbers ----------
ENTROPY = bytes.fromhex("9e885d952ad362caeb4efe34a8e91bd2")
ENT, CS = _hd.bits_of(ENTROPY)
GROUPS = _hd.groups(ENTROPY)
WL = _hd.mnemonic(ENTROPY).split()
SENT = " ".join(WL)
SEED = _hd.seed(SENT)
M = _hd.master(SEED)
HASH = hashlib.sha256(ENTROPY).hexdigest()
LONG = [len(x) for x in _hd.bits_of(bytes(32))]  # the longest allowed: random bits, check bits


def addr(path_, phrase=""):
    return _hd.eth_address(_hd.master(_hd.seed(SENT, phrase)).path(path_).K)


BASE = "m/44'/60'/0'/0/"
ADDR = [addr(BASE + str(i)) for i in range(4)]
OTHER = addr("m/0'/0/0")  # BIP-32's own default wallet layout
PASS = [("(none)", ADDR[0]), ("river", addr(BASE + "0", "river")), ("River", addr(BASE + "0", "River"))]

CHAIN = M.path("m/44'/60'/0'/0")
CHILD = CHAIN.child(2)
TWEAK = int.from_bytes(hmac.new(CHAIN.chain, _hd.ser_p(CHAIN.K) + (2).to_bytes(4, "big"), hashlib.sha512).digest()[:32], "big")
assert (CHILD.k - TWEAK) % _hd.N == CHAIN.k
# what a server with only the extended public key computes
PUB = CHAIN.neuter()
assert [_hd.eth_address(PUB.child(i).K) for i in range(3)] == ADDR[:3]


def words_valid_swap(i, other):
    return _hd.valid(" ".join(WL[:i] + [other] + WL[i + 1:]))


assert not words_valid_swap(2, "grace") and words_valid_swap(2, "hat")
SWAPS = 12 * 2047
PASSED = sum(words_valid_swap(i, w) for i in range(12) for w in _hd.WORDS if w != WL[i])


def hx(n):
    return format(n, "064x")


figs = {}

# ---------- cover ----------
cover = [rect(22, 8, 316, 120, P, 12, LIME, 2)]
for i, c in enumerate(word_grid(WL, 34, 17, 100, 26, fs=14)):
    cover.append(g("fade", 0.2 + (i // 2) * 0.08, c))
root = (180, 160)
mids = [(72, 208), (180, 208), (288, 208)]
leaves = [(36, 262), (108, 262), (144, 262), (216, 262), (252, 262), (324, 262)]
cover.append(g("fade", 0.9, down(180, 130, 142, LIME)))
for i, m_ in enumerate(mids):
    cover.append(draw(f"M{root[0]} {root[1] + 12} L{m_[0]} {m_[1] - 12}", MUT, 1.3, 2.5))
    for j in (2 * i, 2 * i + 1):
        cover.append(draw(f"M{m_[0]} {m_[1] + 12} L{leaves[j][0]} {leaves[j][1] - 14}", MUT, 1.9, 2.5))
cover.append(g("pop", 1.0, circle(*root, 15, LIME) + key_icon(172, 160, G_, 0.85)))
for m_ in mids:
    cover.append(g("pop", 1.6, circle(*m_, 14, LW) + key_icon(m_[0] - 8, m_[1], G_, 0.8)))
for l_ in leaves:
    cover.append(g("pop", 2.2, circle(*l_, 16, LW) + key_icon(l_[0] - 9, l_[1], G_, 0.9)))
cover.append(g("fade", 2.6, txt(180, 293, "public test words: never use them", 12, CORAL)))
figs["Cover"] = "\n".join(cover)

# ---------- 2 the puzzle ----------
t_fall, t_paper, t_new, t_back, t_chain = (T(2, "falls in a river", 1), T(2, "paper with twelve", 3), T(2, "new phone", 5),
                                           T(2, "come back", 7), T(2, "Nothing was copied", 8.5))


def phone(x, y, color):
    return rect(x, y, 96, 134, WHITE, 14, color, 4) + rect(x + 34, y + 7, 28, 5, color, 2)


old = [phone(10, 140, MID)] + [txt(58, 182 + 24 * i, short(a, 5, 3), 12, G_, code=True) for i, a in enumerate(ADDR[:3])]
water = []
for i, yy in enumerate((246, 264, 282)):
    water.append(path(f"M8 {yy} q13 -9 26 0 t26 0 t26 0 t26 0", MUT if i == 0 else MID, 4))
paper = [rect(122, 14, 116, 168, P, 10, LIME, 2)]
for i, w in enumerate(WL):
    paper.append(txt(150 if i < 6 else 208, 40 + (i % 6) * 26, w, 13, LW, weight=600))
new = [phone(254, 14, LIME)]
figs["SameWallet"] = "\n".join([
    mv(t_fall + 0.2, 0, -126, g("gone", t_fall + 0.9, *old)),
    g("fade", 0.2, *water),
    g("pop", t_fall + 0.6, txt(62, 128, "splash", 13, CORAL, weight=600)),
    g("up", t_paper, g("fade", t_paper, *paper)),
    g("pop", t_new, *new),
    g("fade", t_new + 0.3, right(240, 252, 98, LIME)),
    *[g("pop", t_back + 0.35 * i, txt(302, 58 + 26 * i, short(a, 5, 3), 12, G_, code=True, weight=600)) for i, a in enumerate(ADDR[:3])],
    g("fade", t_back + 1.1, txt(302, 136, "✓ back", 14, G_, weight=600)),
    g("fade", t_chain, txt(232, 218, "Nothing copied", 16, LIME, weight=600) + txt(232, 242, "from the old phone", 14, MUT)),
])

# ---------- 4 random bits and checksum ----------
t_draw, t_hash, t_first, t_check = T(4, "draws", 0.8), T(4, "hashes them", 3), T(4, "first four bits", 6), T(4, "are a checksum", 9)
CW = 14.5
grid = [rect(22, 26, 16 * CW + 8, 8 * CW + 8, P, 8)]
for r in range(8):
    cells = "".join(rect(26 + c * CW + 1, 30 + r * CW + 1, CW - 2, CW - 2, LIME if ENT[r * 16 + c] == "1" else MID, 2) for c in range(16))
    grid.append(g("fade", t_draw + r * 0.16, cells))
check = []
for i, b in enumerate(CS):
    x = 274 + i * 19
    check.append(rect(x, 122, 17, 17, CORAL, 3) + txt(x + 8.5, 135, b, 13, INK, code=True, weight=600))
figs["RandomBits"] = "\n".join([
    g("fade", 0.3, txt(142, 18, f"{len(ENT)} random bits", 14, LW, weight=600)),
    *grid,
    g("fade", t_hash, down(90, 156, 176) + rect(30, 180, 120, 40, P, 20, LIME, 3) + txt(90, 205, "SHA-256", 15, LIME, weight=600)),
    g("fade", t_hash + 0.7, right(154, 180, 200) + txt(262, 196, short(HASH, 8, 4), 14, LW, code=True) + txt(262, 216, "its hash", 13, MUT)),
    g("fade", t_first, rect(262 - len(short(HASH, 8, 4)) * 4.2 - 2, 182, 12, 19, "none", 2, CORAL, 2) + txt(180, 244, f"first hex digit {HASH[0]} = bits {CS}", 14, CORAL, weight=600)),
    mv(t_first + 0.9, -62, 74, g("fade", t_first + 0.5, *check)),
    g("fade", t_first + 1.3, txt(311, 160, "checksum", 13, CORAL, weight=600)),
    cap(f"{len(ENT)} + {len(CS)} = {len(ENT) + len(CS)} bits", t_check + 0.3, y=280),
])

# ---------- 5 eleven bits, one word ----------
t_cut, t_num, t_pick, t_twelve, t_more = (T(5, "groups of eleven", 0.8), T(5, "Each group is a number", 3), T(5, "picks a word", 6),
                                          T(5, "Twelve groups", 9), T(5, "Start with more", 11))
strip = []
for i in range(12):
    x = 14 + i * 27.8
    strip.append(mv(t_cut, (5.5 - i) * 2.6, 0, rect(x, 10, 24, 16, LIME if i < 3 else MID, 3)))
rows = []
for i in range(3):
    y = 40 + i * 40
    n = int(GROUPS[i], 2)
    rows.append(g("up", t_cut + 0.5 + 0.25 * i, g("fade", t_cut + 0.5 + 0.25 * i, box(8, y, 118, 32, GROUPS[i], P, LW, LIME, 14, True))))
    rows.append(g("fade", t_num + 0.5 * i, right(130, 148, y + 16, MUT, 2.5) + box(152, y, 62, 32, str(n), MID, LW, fs=15, code=True)))
    rows.append(g("pop", t_pick + 0.5 * i, right(218, 236, y + 16, MUT, 2.5) + box(240, y, 112, 32, WL[i], WHITE, G_, fs=16)))
rest = []
for i, w in enumerate(WL[3:]):
    x, y = 8 + (i % 3) * 116, 176 + (i // 3) * 29
    rest.append(g("pop", t_twelve + 0.13 * i, box(x, y, 112, 25, w, WHITE, G_, fs=14)))
figs["ElevenBits"] = "\n".join([
    g("fade", 0.2, *strip),
    *rows,
    g("fade", t_num, txt(183, 164, f"0 to {len(_hd.WORDS) - 1}", 12, MUT)),
    *rest,
    g("fade", t_more, txt(180, 284, f"{LONG[0]} + {LONG[1]} bits = {sum(LONG) // 11} words", 15, LIME, weight=600)),
])

# ---------- 6 the checksum catches most typos ----------
t_last, t_swap, t_warn, t_try, t_still = (T(6, "last word holds", 0.5), T(6, "Swap in another", 3.6), T(6, "wallet can warn", 6.6),
                                          T(6, "We tried every", 8.6), T(6, "still passed", 11))
sent = []
for i, w in enumerate(WL):
    x, y = 8 + (i % 4) * 87, 10 + (i // 4) * 33
    if i == 2:
        sent.append(g("out", t_swap, box(x, y, 82, 28, w, WHITE, G_, fs=13)))
        sent.append(during(t_swap, t_still - 0.5, box(x, y, 82, 28, "grace", CORAL, INK, fs=13)))
        sent.append(g("fade", t_still - 0.5, box(x, y, 82, 28, "hat", CORAL, INK, fs=13)))
    else:
        sent.append(box(x, y, 82, 28, w, WHITE, G_, fs=13))
split = [rect(267, 74, 85, 31, "none", 8, LIME, 3)]
figs["CatchesTypos"] = "\n".join([
    *sent,
    g("fade", t_last, *split),
    g("up", t_last + 0.3, g("fade", t_last + 0.3, box(108, 118, 118, 32, GROUPS[11][:7], P, LW, MUT, 15, True)
      + box(232, 118, 70, 32, GROUPS[11][7:], CORAL, INK, fs=15, code=True)
      + txt(167, 166, "7 random bits", 13, MUT) + txt(267, 166, "4 check", 13, CORAL, weight=600)
      + path("M309 108 V130 H305", LIME, 2) + txt(56, 139, "word 12", 14, LIME, weight=600))),
    during(t_swap + 0.8, t_still - 0.5, box(30, 176, 300, 38, "✓ caught: you get a warning", P, LIME, LIME, 14)),
    g("fade", t_still - 0.4, box(30, 176, 300, 38, "✗ missed: wrong keys!", P, CORAL, CORAL, 14)),
    g("fade", t_try, txt(180, 240, f"all {SWAPS:,} one-word swaps tried", 14, LW, weight=600)),
    g("fade", t_try + 0.4, rect(30, 250, 300, 14, MID, 4)),
    g("grow", t_still, rect(30, 250, 300 * PASSED / SWAPS, 14, CORAL, 4)),
    cap(f"{PASSED:,} still pass: about 1 in {round(SWAPS / PASSED)}", t_still + 0.4, y=288, color=CORAL, fs=14),
])

# ---------- 7 the mill ----------
t_words, t_mill, t_rounds, t_out, t_every = (T(7, "as typed text", 0.8), T(7, "scrambles them", 3.4), T(7, "two thousand forty eight times", 4.6),
                                             T(7, "Out comes", 7), T(7, "Every key", 9.6))
steps = [1, 2, 3, 500, 1000, 1500, _hd.ROUNDS]
span = max(1.6, t_out - t_rounds - 0.2)
counts = []
for i, n in enumerate(steps):
    t = t_mill + 0.3 if i == 0 else t_rounds + (i - 1) * span / (len(steps) - 1)
    num = txt(180, 152, str(n), 30, LIME, code=True, weight=600)
    if i + 1 < len(steps):
        counts.append(during(t, t_rounds + i * span / (len(steps) - 1), num))
    else:
        counts.append(g("fade", t, num))
line1, line2 = " ".join(WL[:6]), " ".join(WL[6:])
figs["SeedMill"] = "\n".join([
    g("up", t_words, g("fade", t_words, rect(14, 8, 332, 52, WHITE, 10) + txt(180, 30, line1, 13, G_, weight=600)
      + txt(180, 50, line2, 13, G_, weight=600))),
    g("fade", t_words + 0.5, down(180, 64, 88, LIME)),
    g("fade", 0.3, rect(94, 92, 172, 100, P, 50, LIME, 3) + txt(180, 116, "PBKDF2 rounds", 13, MUT)),
    during(0.3, t_mill + 0.3, txt(180, 152, "0", 30, MUT, code=True, weight=600)),
    *counts,
    g("fade", t_rounds, txt(180, 178, "HMAC-SHA512", 12, MUT, code=True)),
    g("fade", t_out, down(180, 196, 214, LIME)),
    g("up", t_out, g("fade", t_out, rect(14, 218, 332, 46, LIME, 10) + txt(180, 237, f"seed: {len(SEED) * 8} bits", 14, G_, weight=600)
      + txt(180, 256, short(SEED.hex(), 14, 14), 13, G_, code=True))),
    cap("Every key grows from this.", t_every, y=288),
])

# ---------- 8 passphrase ----------
t_add, t_every8, t_capital, t_forget = T(8, "your own passphrase", 0.8), T(8, "Every passphrase", 3), T(8, "capital letter", 6.4), T(8, "Forget it", 9.6)
rows = [g("fade", 0.3, rect(40, 8, 280, 40, WHITE, 10) + txt(180, 33, "the same twelve words", 15, G_, weight=600)),
        g("fade", t_add, txt(62, 70, "+ passphrase", 13, MUT) + txt(264, 70, "first address", 13, MUT))]
times = [t_add + 0.4, t_every8 + 0.3, t_capital]
for i, ((phrase, a), t) in enumerate(zip(PASS, times)):
    y = 80 + i * 48
    color = [LIME, LW, CORAL][i]
    rows.append(g("up", t, g("fade", t, box(12, y, 100, 38, phrase, P, LW, color, 14, True) + right(118, 160, y + 19, color)
                              + box(166, y, 182, 38, short(a, 8, 6), color, G_ if i < 2 else INK, fs=13, code=True))))
figs["Passphrase"] = "\n".join(rows + [
    g("fade", t_every8 + 1.2, txt(180, 240, "All valid. No error, ever.", 16, LW, weight=600)),
    g("pop", t_forget, lock(32, 262, CORAL)),
    cap("Lose it, and the words are not enough.", t_forget + 0.4, y=279, color=CORAL, fs=14) .replace('x="180"', 'x="204"'),
])

# ---------- 9 master key and chain code ----------
t_one, t_split, t_left, t_right = T(9, "one more hash", 0.8), T(9, "split in half", 3), T(9, "left half", 4.6), T(9, "right half", 7)
figs["MasterKey"] = "\n".join([
    g("up", 0.3, rect(14, 10, 332, 46, LIME, 10) + txt(180, 30, "seed", 14, G_, weight=600) + txt(180, 49, short(SEED.hex(), 14, 14), 13, G_, code=True)),
    g("fade", t_one, down(180, 60, 76) + rect(70, 80, 220, 52, P, 26, LIME, 3) + txt(180, 102, "HMAC-SHA512", 15, LIME, weight=600)
      + txt(180, 121, "key: \"Bitcoin seed\"", 12, MUT, code=True)),
    g("fade", t_split, down(180, 136, 152)),
    mv(t_split + 0.7, 82, 0, g("fade", t_split, rect(10, 156, 164, 46, CORAL, 8) + txt(92, 184, short(hx(M.k), 8, 6), 13, INK, code=True, weight=600))),
    mv(t_split + 0.7, -82, 0, g("fade", t_split, rect(186, 156, 164, 46, LW, 8) + txt(268, 184, short(M.chain.hex(), 8, 6), 13, G_, code=True, weight=600))),
    g("fade", t_left, txt(92, 226, "master private key", 14, CORAL, weight=600) + txt(92, 246, "can spend", 13, MUT)),
    g("fade", t_right, txt(268, 226, "chain code", 14, LW, weight=600) + txt(268, 246, "helps make children", 13, MUT)),
    cap("Together: the root of the tree.", t_right + 1.4, y=282),
])

# ---------- 10 the tree ----------
t_mix, t_child, t_same, t_own, t_whole = (T(10, "Mix a parent key", 0.6), T(10, "get a child", 3.4), T(10, "same three inputs", 5),
                                          T(10, "children too", 7), T(10, "whole tree", 9))


def node(x, y, label, fill=LW, ink=G_, w=62):
    return rect(x - w / 2, y - 16, w, 32, fill, 16) + txt(x, y + 5, label, 13, ink, weight=600)


tree = [g("pop", 0.3, node(180, 28, "parent", LIME, w=82))]
tree.append(g("fade", t_mix, box(8, 58, 108, 30, "parent key", P, LW, CORAL, 13)))
tree.append(g("fade", t_mix + 0.5, box(126, 58, 108, 30, "chain code", P, LW, MUT, 13) + txt(121, 79, "+", 16, LW, weight=600)))
tree.append(g("fade", t_mix + 1.0, box(244, 58, 108, 30, "number 0, 1…", P, LW, LIME, 13) + txt(239, 79, "+", 16, LW, weight=600)))
kids = [(62, 134), (180, 134), (298, 134)]
for i, (x, y) in enumerate(kids):
    t = t_child + 0.35 * i
    tree.append(draw(f"M180 92 L{x} {y - 18}", MUT, t, 2.5))
    tree.append(g("pop", t + 0.25, node(x, y, f"child {i}", w=78)))
tree.append(g("fade", t_same, rect(139, 114, 82, 40, "none", 20, LIME, 3)))
tree.append(g("fade", t_same + 0.3, txt(180, 172, "again? the same child", 13, LIME, weight=600)))
for i, (x, y) in enumerate(kids):
    for j, dx in enumerate((-27, 27)):
        tree.append(draw(f"M{x + (0 if i != 1 else dx / 3)} {y + (18 if i != 1 else 44)} L{x + dx} 214", MUT, t_own + 0.2 * i, 2.5))
        tree.append(g("pop", t_own + 0.2 * i + 0.3, node(x + dx, 232, f"{i}.{j}", w=48)))
for i, (x, y) in enumerate(kids):
    for dx in (-27, 27):
        tree.append(g("fade", t_whole + 0.1 * i, path(f"M{x + dx} 250 v12 M{x + dx - 8} 266 h16", MUT, 2, "2 5")))
figs["KeyTree"] = "\n".join(tree + [cap("Save the seed, regrow the tree.", t_whole + 0.6, y=290, fs=14)])

# ---------- 11 the path ----------
t_route, t_44, t_60, t_acc, t_chainw, t_num, t_reach = (T(11, "agree on a route", 0.6), T(11, "Forty four", 2.6), T(11, "Sixty means", 4),
                                                        T(11, "the account", 5.6), T(11, "receiving or change", 6.6),
                                                        T(11, "address number", 8), T(11, "you reach", 10))
levels = [("m", "master key", t_route), ("44'", "this layout", t_44), ("60'", "ether", t_60), ("0'", "first account", t_acc),
          ("0", "receiving", t_chainw), ("0", "first address", t_num)]
walk = [g("fade", 0.3, path("M46 22 V214", MID, 4))]
for i, (part, meaning, t) in enumerate(levels):
    y = 8 + i * 38
    walk.append(g("fade", 0.3, box(20, y, 52, 30, part, P, MUT, MID, 14, True)))
    walk.append(g("pop", t, box(20, y, 52, 30, part, LIME, G_, fs=15, code=True)))
    walk.append(g("fade", t, txt(88, y + 20, meaning, 14, LW, "start", weight=600)))
    if i:
        walk.append(draw(f"M46 {y - 8} V{y}", LIME, t - 0.1, 4))
figs["PathWalk"] = "\n".join(walk + [
    g("fade", t_route + 0.6, box(206, 8, 148, 34, "m/44'/60'/0'/0/0", P, LW, LIME, 13, True) + txt(280, 62, "' means hardened", 12, MUT)),
    g("up", t_reach, g("fade", t_reach, rect(14, 240, 332, 48, LW, 10) + txt(180, 259, "Alice's first Ethereum address", 13, G_, weight=600)
      + txt(180, 279, short(ADDR[0], 12, 10), 14, G_, code=True, weight=600))),
    g("fade", t_reach, draw("M46 228 V240", LIME, t_reach, 4)),
])

# ---------- 12 the shop ----------
t_pair, t_name, t_server, t_fresh, t_spend = (T(12, "make child public keys", 1.4), T(12, "That pair", 3.6), T(12, "web server gets", 5),
                                              T(12, "fresh address", 7), T(12, "cannot spend", 9.6))
shop = [g("fade", 0.3, rect(8, 6, 148, 132, P, 10, CORAL, 3) + txt(82, 26, "kept offline", 13, MUT) + lock(70, 50, CORAL)
          + txt(82, 83, "private keys", 13, CORAL, weight=600)),
        g("fade", 0.3, rect(204, 6, 148, 132, P, 10, LIME, 3) + txt(278, 30, "web server", 14, LW, weight=600)),
        mv(t_server + 0.2, -196, 0, g("fade", t_pair, rect(218, 89, 120, 45, LW, 8) + txt(278, 108, "public key", 13, G_, weight=600)
           + txt(278, 126, "+ chain code", 13, G_, weight=600))),
        g("fade", t_name, txt(180, 156, "= extended public key", 14, LIME, weight=600))]
for i, a in enumerate(ADDR[:3]):
    y = 164 + i * 30
    t = t_fresh + 0.55 * i
    shop.append(g("up", t, g("fade", t, txt(24, y + 17, f"order {i + 1}", 13, MUT, "start") + box(92, y, 190, 25, short(a, 8, 6), MID, LW, fs=13, code=True))))
    shop.append(mv(t + 0.45, 46, 0, g("fade", t + 0.45, circle(304, y + 12.5, 12, LIME) + txt(304, y + 17, f"+{(1, 2, 1)[i]}", 13, G_, weight=600))))
figs["ShopServer"] = "\n".join(shop + [
    g("shake", t_spend + 0.2, g("fade", t_spend, box(60, 258, 240, 34, "✗ no key to spend with", CORAL, INK, fs=15))),
])

# ---------- 13 the leak ----------
t_plus, t_anyone, t_sub, t_now, t_sib = (T(13, "parent key plus", 1), T(13, "anyone with the parent", 3.6), T(13, "Mallory subtracts", 7.4),
                                         T(13, "they have the parent", 9.6), T(13, "every sibling", 11))
kids_x = [46, 134, 222, 310]
leak = [g("fade", 0.3, "".join(path(f"M180 56 L{x} 92", MUT, 2.5) for x in kids_x)),
        g("out", t_now, box(124, 20, 112, 36, "parent key", P, LW, LIME, 14) ),
        g("fade", t_now, box(124, 20, 112, 36, "parent key", CORAL, INK, fs=14)),
        g("out", t_now, lock(248, 30, LIME)), g("pop", t_now, lock(248, 30, CORAL, True))]
for i, x in enumerate(kids_x):
    leak.append(g("fade", 0.3, box(x - 36, 92, 72, 30, f"child {i}", MID, LW, fs=13)))
    if i == 2:
        leak.append(g("pop", t_plus - 0.4, box(x - 36, 92, 72, 30, "leaked", CORAL, INK, fs=13)))
    else:
        leak.append(g("fade", t_sib + 0.2 * i, box(x - 36, 92, 72, 30, f"child {i}", CORAL, INK, fs=13)))
leak += [
    g("up", t_plus, g("fade", t_plus, rect(8, 136, 344, 30, P, 8) + txt(180, 156, "child  =  parent  +  number", 14, LW, code=True, weight=600))),
    g("fade", t_anyone, box(8, 174, 214, 28, "parent public key + chain code", LW, G_, fs=12)
      + txt(230, 193, "→", 18, LIME, weight=600) + box(242, 174, 110, 28, short(hx(TWEAK), 6, 4), P, LIME, LIME, 12, True)),
    g("up", t_sub, g("fade", t_sub, rect(8, 212, 344, 74, P, 10, CORAL, 3)
      + txt(20, 232, "leaked child", 13, MUT, "start") + txt(340, 232, short(hx(CHILD.k), 8, 6), 13, LW, "end", code=True)
      + txt(20, 252, "minus number", 13, MUT, "start") + txt(340, 252, short(hx(TWEAK), 8, 6), 13, LW, "end", code=True))),
    g("fade", t_now, path("M20 260 H340", CORAL, 2) + txt(20, 277, "= parent key", 14, CORAL, "start", weight=600)
      + txt(340, 277, short(hx(CHAIN.k), 8, 6), 14, CORAL, "end", code=True, weight=600)),
]
figs["ChildLeak"] = "\n".join(leak)

# ---------- 14 hardened ----------
t_mix14, t_pubno, t_price, t_paths, t_below, t_past = (T(14, "mixes the parent private", 0.8), T(14, "Public data", 3.4),
                                                       T(14, "The price", 6), T(14, "Wallet paths harden", 8.4),
                                                       T(14, "Below the account", 11), T(14, "cannot climb past", 13))
lv = [("m", "master", True), ("44'", "layout", True), ("60'", "coin", True), ("0'", "account", True), ("0", "chain", False), ("2", "address", False)]
lad = [g("fade", 0.3, path("M42 30 V250", MID, 4))]
for i, (part, meaning, hard) in enumerate(lv):
    y = 14 + i * 45
    lad.append(g("fade", 0.3, box(16, y, 52, 32, part, P, LW, MID, 14, True) + txt(78, y + 21, meaning, 13, MUT, "start")))
    if hard and i:
        lad.append(g("pop", t_paths + 0.2 * (3 - i), lock(143, y + 11, LIME)))
# the climb from a leaked address key
leaky = [(5, t_below), (4, t_below + 0.9), (3, t_below + 1.8)]
for i, t in leaky:
    y = 14 + i * 45
    lab = lv[i][0]
    lad.append(g("pop", t, box(16, y, 52, 32, lab, CORAL, INK, fs=14, code=True)))
    if i < 5:
        lad.append(draw(f"M42 {y + 44} V{y + 34}", CORAL, t - 0.25, 5))
lad.append(g("fade", t_below, txt(130, 260, "leaked", 13, CORAL, "start", weight=600)))
lad.append(g("shake", t_past + 0.3, g("fade", t_past, path("M8 142 H112", LIME, 5) + txt(116, 124, "✓", 16, LIME, weight=600))))
lad += [
    g("up", t_mix14, g("fade", t_mix14, rect(174, 14, 178, 72, P, 10, LIME, 3) + txt(263, 36, "hardened number", 13, LIME, weight=600)
      + txt(263, 56, "needs the parent", 13, LW) + txt(263, 74, "PRIVATE key", 13, LW, weight=600))),
    g("fade", t_pubno, rect(174, 96, 178, 50, P, 10) + txt(263, 117, "public data only:", 13, MUT) + txt(263, 136, "✓ subtraction fails", 14, LIME, weight=600)),
    g("fade", t_price, rect(174, 156, 178, 50, P, 10) + txt(263, 177, "public key makes", 13, MUT) + txt(263, 196, "no hardened child", 13, CORAL, weight=600)),
    g("fade", t_below + 1.8, txt(263, 244, "account lost", 14, CORAL, weight=600)),
    g("fade", t_past + 0.4, txt(263, 266, "climb stops here", 14, LIME, weight=600)),
    g("fade", t_past + 0.6, txt(180, 292, "needs the account's public key too", 12, MUT)),
]
figs["Hardened"] = "\n".join(lad)

# ---------- 15 another path ----------
t_conv, t_other, t_empty, t_gone, t_look = (T(15, "a convention", 1), T(15, "another path", 3), T(15, "empty wallet", 6),
                                            T(15, "not gone", 8), T(15, "Look along the path", 9.4))


def wallet_box(x, title, pathtext, address, amount, color):
    return (rect(x, 58, 164, 112, P, 12, color, 3) + txt(x + 82, 80, title, 14, LW, weight=600)
            + txt(x + 82, 102, pathtext, 13, color, code=True, weight=600) + txt(x + 82, 124, short(address, 6, 4), 13, LW, code=True)
            + txt(x + 82, 156, amount, 20, color, weight=600))


figs["OtherPath"] = "\n".join([
    g("fade", 0.3, rect(40, 6, 280, 32, WHITE, 10) + txt(180, 27, "the same right words", 15, G_, weight=600)),
    g("fade", t_conv, draw("M140 40 L92 56", LW, t_conv, 3) + wallet_box(8, "Wallet one", "m/44'/60'/0'/0/0", ADDR[0], "5 ether", LIME)),
    g("fade", t_other, draw("M220 40 L268 56", LW, t_other, 3)),
    g("fade", t_other + 0.3, rect(188, 58, 164, 112, P, 12, MUT, 3) + txt(270, 80, "Wallet two", 14, LW, weight=600)
      + txt(270, 102, "m/0'/0/0", 13, CORAL, code=True, weight=600) + txt(270, 124, short(OTHER, 6, 4), 13, LW, code=True)),
    g("pop", t_empty, txt(270, 156, "0 ether", 20, CORAL, weight=600)),
    g("fade", t_gone, txt(92, 196, "Still on chain, under:", 13, MUT) + txt(92, 217, short(ADDR[0], 6, 4), 14, LW, code=True, weight=600)),
    g("up", t_look, g("fade", t_look, down(270, 174, 188, LIME) + rect(188, 192, 164, 62, LIME, 10) + txt(270, 214, "switch to 44'/60' path", 13, G_, weight=600)
      + txt(270, 240, "5 ether", 18, G_, weight=600))),
    cap("Wrong branch, not lost coins.", t_look + 0.8, y=284),
])

# ---------- 16 back up the words ----------
t_one16, t_later, t_read, t_brought, t_where = (T(16, "One paper copy", 0.6), T(16, "made later", 3), T(16, "anyone who reads", 5),
                                                T(16, "Keys you brought", 8), T(16, "A later part", 10.6))
paper = [rect(96, 8, 168, 92, WHITE, 8)]
for i, w in enumerate(WL):
    paper.append(txt(124 + (i % 3) * 56, 28 + (i // 3) * 22, w, 12, G_, weight=600))
keys = []
xs = [28, 76, 124, 172, 220]
for i, x in enumerate(xs):
    keys.append(draw(f"M180 102 L{x + 14} 136", MUT, t_one16 + 0.4 + 0.12 * i, 2))
    keys.append(g("pop", t_one16 + 0.7 + 0.12 * i, circle(x + 14, 156, 20, LW) + key_icon(x + 4, 156, G_, 1.0)))
keys.append(draw("M180 102 L282 136", LIME, t_later, 2))
keys.append(g("pop", t_later + 0.3, circle(282, 156, 20, LIME) + key_icon(272, 156, G_, 1.0) + txt(326, 161, "new", 13, LIME, weight=600)))
for i, x in enumerate(xs + [268]):
    keys.append(g("fade", t_read + 0.6 + 0.12 * i, circle(x + 14, 156, 20, CORAL) + key_icon(x + 4, 156, INK, 1.0)))
figs["BackUp"] = "\n".join([
    g("up", 0.3, *paper),
    *keys,
    g("pop", t_read, circle(40, 52, 26, CORAL) + txt(40, 59, "M", 20, INK, weight=600) + right(68, 92, 52, CORAL)),
    g("fade", t_read + 1.4, txt(180, 200, "reads the words = has every key", 14, CORAL, weight=600)),
    g("up", t_brought, g("fade", t_brought, rect(40, 214, 280, 40, P, 10, MUT, 2, "6 5") + circle(66, 234, 14, MID) + key_icon(58, 234, LW, 0.8)
      + txt(196, 239, "imported key: not covered", 14, LW, weight=600))),
    cap("Where to keep them: a later part.", t_where, y=282, color=MUT, fs=13),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures, timed from {'the narration' if CARDS else 'placeholders'}")
