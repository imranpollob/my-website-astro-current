"""Generate the cr-macs short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-macs/figures.py src/components/shorts/figures/cr-macs
Every tag and count comes from sims/ (the same functions sims/*.py assert on). Animation timings come from the
narration's word timings in public/shorts/cr-macs/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-macs"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _exchange as X  # noqa: E402
import _webhook as W  # noqa: E402
from _sha256 import extend  # noqa: E402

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
GOOD = X.body(X.NONCE)
TAG = X.sign(X.SECRET, X.PATH, GOOD)
EDITED = X.body(X.NONCE, amount=100)
NEED_EDIT = X.sign(X.SECRET, X.PATH, EDITED)
BUMPED = X.body(1002)
NEED_BUMP = X.sign(X.SECRET, X.PATH, BUMPED)
assert TAG != NEED_EDIT and TAG != NEED_BUMP
_ex = X.Exchange()
assert _ex.handle(EDITED, TAG) == "bad tag" and _ex.handle(GOOD, TAG) == "ok" and _ex.handle(GOOD, TAG) == "old nonce"
assert _ex.handle(BUMPED, TAG) == "bad tag" and GOOD == b"nonce=1001&to=bob&amount=1"

MSG = b"send 1 coin"
INNER, OUTER = X.two_hashes(X.SECRET, MSG)
SHORT = X.short_tag(MSG)
assert OUTER.hex()[:8] == SHORT

NAIVE = X.naive_sign(X.SECRET, X.PATH, GOOD)
SUFFIX = b"&nonce=1002&amount=100"
GLUE, FORGED_TAG = extend(NAIVE, len(X.SECRET) + len(GOOD), SUFFIX)
FORGED = GOOD + GLUE + SUFFIX
_naive = X.Exchange(scheme=X.naive_sign)
assert _naive.handle(GOOD, NAIVE) == "ok" and _naive.handle(FORGED, FORGED_TAG) == "ok" and _naive.paid[-1] == ("bob", 100)
assert X.Exchange().handle(FORGED, FORGED_TAG + bytes(32)) == "bad tag"

G1, G2 = X.short_tag(X.glued(12, 3)), X.short_tag(X.glued(1, 23))
S1, S2 = X.short_tag(X.separated(12, 3)), X.short_tag(X.separated(1, 23))
assert G1 == G2 and S1 != S2


# card 9: without a number rule, the request and two copies all pay
class _NoNumber(X.Exchange):
    def handle(self, data, tag, path=X.PATH):
        self.last_nonce = -1
        return super().handle(data, tag, path)


_twice = _NoNumber()
for _ in range(3):
    assert _twice.handle(GOOD, TAG) == "ok"
COINS = [sum(a for _, a in _twice.paid[: i + 1]) for i in range(len(_twice.paid))]

# cards 10 and 12: the number before and after the good request, the next one, and the junk one
START = X.Exchange().last_nonce
FIRST, NEXT, JUNK = X.NONCE, X.NONCE + 1, 9_999_999
_locked = X.Exchange(nonce_first=True)
assert _locked.handle(X.body(JUNK), bytes(64)) == "bad tag" and _locked.handle(GOOD, TAG) == "old nonce"
_late = X.Exchange()
assert _late.handle(X.body(NEXT), X.sign(X.SECRET, X.PATH, X.body(NEXT))) == "ok" and _late.handle(GOOD, TAG) == "old nonce"


def hx(b):
    """First four bytes of a tag, as two groups."""
    h = b.hex()
    return f"{h[:4]} {h[4:8]}"


def pair(s):
    return f"{s[:4]} {s[4:8]}"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    """old is visible until t, then new."""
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


def key(x, y, color=LIME):
    """A small key; (x, y) is its centre."""
    return circle(x - 8, y, 6, "none", color, 3) + line(f"M{x - 2:g} {y:g} H{x + 13:g} M{x + 7:g} {y:g} V{y + 6:g} M{x + 13:g} {y:g} V{y + 6:g}", color, 3)


def keypill(x, y, w, s="secret key", h=28):
    return rect(x, y, w, h, P, 8, LIME) + key(x + 20, y + h / 2) + txt(x + (w + 34) / 2, y + h / 2 + 4.5, s, 13, LIME, weight=600)


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def mallory(x, y, r=16):
    return person(x, y, "Mallory", CORAL, INK, r)


def tagpill(x, y, value, w=124, fill=LIME, ink=G, h=28):
    return rect(x, y, w, h, fill, 14) + txt(x + w / 2, y + h / 2 + 5, "tag " + value, 13, ink, code=True, weight=600)


def arrow_r(x1, x2, y, d, color=LW):
    return drawn(f"M{x1:g} {y:g} H{x2:g} m-8 -6 l8 6 l-8 6", d, color, 3)


def arrow_d(x, y1, y2, d, color=LW):
    return drawn(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", d, color, 3)


def request_card(y, amount_box, nonce="1001", tag_value=None, border=LW, head="POST /withdraw"):
    """The one request picture used on every blockchain card: x 8..352, 84 high."""
    out = rect(8, y, 344, 84, P, 12, border)
    out += txt(22, y + 21, head, 13, MUT, "start", code=True)
    out += txt(22, y + 49, f"nonce={nonce}&to=bob&", 15, LW, "start", code=True)
    out += amount_box
    if tag_value:
        out += txt(22, y + 73, "tag " + tag_value, 13, LIME, "start", code=True, weight=600)
    return out


def amount(y, s="amount=1", fill=MID, ink=LW):
    return rect(228, y + 31, 114, 26, fill, 6) + txt(285, y + 49, s, 14, ink, code=True, weight=600)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(30, 46, 220, 118, P, 14, LW) + txt(140, 72, "request", 13, MUT)
      + txt(140, 104, "send 1 coin", 20, LW, weight=600) + tagpill(78, 122, pair(SHORT), 124)),
    g("pop", 0.8, keypill(56, 196, 168, "secret key", 34)),
    drawn("M140 194 V170 m-6 7 l6 -7 l6 7", 1.0, LIME, 3),
    g("pop", 1.4, rect(268, 66, 76, 76, MID, 14, LIME) + tick(306, 104, LIME, 6) + txt(306, 160, "exchange", 13, MUT)),
    arrow_r(252, 264, 104, 1.2),
    cap("only a key holder can make the tag", 1.8, y=264, fs=17),
)

# ---------- 2 the puzzle ----------
t_runs, t_asks, t_server, t_log, t_reads, t_new = (
    T(2, "runs a small", 0.4), T(2, "asks an exchange", 1.8), T(2, "a server in between", 4.0), T(2, "keeps a log", 5.5),
    T(2, "can read it", 7.0), T(2, "something new", 9.0))
figs["CopiedRequest"] = join(
    g("up", 0.2, person(34, 36, "Alice")),
    g("up", 0.4, rect(264, 20, 88, 44, MID, 10, LW) + txt(308, 47, "exchange", 14, LW, weight=600)),
    g("fade", t_asks, move(t_asks + 0.2, -96, 0, pill(96, 24, 156, 36, "send 1 coin", LW, LW, G, 14))),
    arrow_r(58, 340, 84, t_asks + 0.4, MUT),
    g("up", t_server, rect(92, 100, 176, 80, P, 12, MID) + txt(180, 121, "server in between: log", 12, MUT)),
    g("fade", t_log, move(t_log, 0, -92, pill(102, 134, 156, 32, "copy: send 1 coin", P, CORAL, CORAL, 13))),
    g("fade", t_reads, mallory(40, 140) + arrow_r(62, 88, 140, t_reads + 0.2, CORAL)),
    g("pop", t_new, rect(40, 204, 280, 44, CORAL, 12) + txt(180, 232, "a new request, as Alice?", 16, INK, weight=600)),
    cap("can the exchange tell?", t_new + 1.0, y=280),
)

# ---------- 4 shared key and tag ----------
t_share, t_runs4, t_short, t_bob, t_arrived, t_same, t_mac = (
    T(4, "share a secret", 2.8), T(4, "feeds message", 4.6), T(4, "gets a tag", 6.4), T(4, "Bob does the same", 8.0),
    T(4, "what arrived", 9.6), T(4, "matching tag", 11.0), T(4, "message authentication code", 14.4))


def box_mac(x, y):
    return rect(x, y, 108, 32, MID, 8, LW) + txt(x + 54, y + 21, "MAC", 15, LW, weight=600)


figs["SharedKey"] = join(
    g("up", 0.2, person(70, 26, "Alice", r=15)), g("up", 0.4, person(290, 26, "Bob", r=15)),
    g("pop", t_share, keypill(10, 66, 120, "key", 28)), g("pop", t_share + 0.25, keypill(230, 66, 120, "key", 28)),
    g("up", t_runs4, pill(10, 104, 120, 30, "send 1 coin", LW, LW, G, 13)),
    arrow_d(70, 137, 146, t_runs4 + 0.4),
    g("up", t_runs4 + 0.4, box_mac(16, 150)),
    arrow_d(70, 185, 196, t_short - 0.2, LIME),
    g("pop", t_short, tagpill(8, 200, pair(SHORT), 124)),
    g("fade", t_bob, move(t_bob + 0.2, -220, 0, pill(230, 104, 120, 30, "send 1 coin", LW, LW, G, 13))),
    g("up", t_arrived, box_mac(236, 150)),
    arrow_d(290, 185, 196, t_arrived + 0.3, LIME),
    g("pop", t_arrived + 0.4, tagpill(228, 200, pair(SHORT), 124)),
    g("pop", t_same, badge(180, 214, True, 15) + txt(180, 246, "same", 13, LIME, weight=600)),
    cap("MAC: message authentication code", t_mac, y=282),
)

# ---------- 5 both sides can make it ----------
t_holds, t_made, t_conv, t_third, t_sig, t_private, t_later = (
    T(5, "holds the same key", 0.4), T(5, "could have made", 2.0), T(5, "convinces Bob", 3.6), T(5, "third person", 5.4),
    T(5, "digital signature", 7.6), T(5, "private key", 9.2), T(5, "A later part", 11.6))
figs["BothSides"] = join(
    g("up", 0.2, person(70, 26, "Alice", r=15) + keypill(10, 66, 120, "key", 28)),
    g("up", t_holds, person(290, 26, "Bob", r=15) + keypill(230, 66, 120, "key", 28)),
    g("pop", t_holds + 0.6, tagpill(8, 102, pair(SHORT), 124)),
    g("pop", t_made, tagpill(228, 102, pair(SHORT), 124)),
    g("fade", t_made + 0.4, txt(180, 121, "identical", 13, LIME, weight=600)),
    g("up", t_third, circle(180, 164, 17, MID) + txt(180, 170, "?", 17, LW, weight=600) + txt(180, 196, "judge", 12, MUT)),
    g("pop", t_third + 0.5, rect(212, 150, 138, 30, P, 8, CORAL) + txt(281, 170, "who made it?", 14, CORAL, weight=600)),
    g("pop", t_conv, rect(10, 150, 132, 30, P, 8, LIME) + txt(76, 170, "Bob is sure", 14, LIME, weight=600)),
    g("up", t_sig, rect(8, 204, 344, 58, P, 12, LIME) + txt(180, 226, "digital signature", 14, LIME, weight=600)),
    g("fade", t_private, key(48, 248) + txt(72, 249, "a private key that only one side holds", 12, LW, "start")),
    cap("a tag is not a signature", t_later, y=288),
)

# ---------- 6 HMAC: two hashes ----------
t_uses, t_first, t_hashes, t_then, t_with, t_lib = (
    T(6, "hashes twice", 3.0), T(6, "First the key", 4.8), T(6, "goes in with the message", 6.6), T(6, "Then the key", 9.0),
    T(6, "with that result", 11.0), T(6, "Use a library", 15.0))


def hash_box(y, s):
    return rect(196, y, 96, 40, MID, 8, LW) + txt(244, y + 25, s, 14, LW, weight=600)


figs["TwoHashes"] = join(
    g("out", t_first + 0.2, g("up", 0.3, pill(8, 130, 96, 36, "any data", LW, LW, G, 14))
      + arrow_r(108, 126, 148, 1.0) + g("pop", 1.3, rect(130, 126, 80, 44, MID, 8, LW) + txt(170, 153, "hash", 15, LW, weight=600))
      + arrow_r(214, 232, 148, 1.7) + g("pop", 2.0, pill(236, 130, 116, 36, "fingerprint", P, LIME, LIME, 14))),
    g("fade", t_uses, txt(244, 20, "one hash function, twice", 12, MUT)),
    g("up", t_first, keypill(8, 30, 104, "key", 30) + txt(124, 50, "+", 18, MUT) + pill(136, 30, 98, 30, "pattern 1", P, MID, MUT, 12)),
    g("up", t_first + 0.6, pill(8, 70, 172, 30, "send 1 coin", LW, LW, G, 13)),
    drawn("M234 45 H244 V72 m-6 -7 l6 7 l6 -7", t_hashes - 0.4, LW, 3),
    drawn("M182 85 H192 m-7 -6 l7 6 l-7 6", t_hashes - 0.4, LW, 3),
    g("up", t_hashes, hash_box(74, "hash")),
    arrow_d(244, 116, 128, t_hashes + 0.4, LIME),
    g("pop", t_hashes + 0.6, pill(186, 132, 116, 28, hx(INNER), P, LW, LW, 13, True)),
    g("up", t_then, keypill(8, 176, 104, "key", 30) + txt(124, 196, "+", 18, MUT) + pill(136, 176, 98, 30, "pattern 2", P, MID, MUT, 12)),
    g("up", t_with, hash_box(214, "hash")),
    drawn("M304 146 H326 V234 H298 m7 -6 l-7 6 l7 6", t_with - 0.3, LW, 3),
    drawn("M185 208 V224 H192 m-7 -6 l7 6 l-7 6", t_with - 0.3, LW, 3),
    g("pop", t_with + 0.6, tagpill(30, 220, pair(SHORT), 124)),
    drawn("M192 240 H160 m8 -6 l-8 6 l8 6", t_with + 0.3, LIME, 3),
    cap("HMAC: don't build it by hand", t_lib, y=284),
)

# ---------- 7 the secret never travels ----------
t_two, t_apikey, t_goes, t_stays, t_prog, t_path, t_number, t_body, t_kraken = (
    T(7, "two strings", 1.2), T(7, "An API key", 2.6), T(7, "goes with each request", 4.6), T(7, "A secret stays", 6.4),
    T(7, "program tags", 9.0), T(7, "the path", 9.8), T(7, "called a nonce", 11.0), T(7, "and the body", 12.6), T(7, "Kraken", 14.0))


def side(x, title):
    return rect(x, 10, 148, 96, P, 12, MID) + txt(x + 74, 30, title, 13, LW, weight=600)


figs["SecretStays"] = join(
    g("up", 0.2, side(8, "Alice's program")), g("up", 0.4, side(204, "the exchange")),
    g("pop", t_two, pill(18, 40, 128, 26, "API key", LW, LW, G, 13)),
    g("pop", t_two + 0.25, keypill(18, 72, 128, "secret", 26)),
    g("pop", t_two + 0.5, pill(214, 40, 128, 26, "API key", LW, LW, G, 13)),
    g("pop", t_stays, keypill(214, 72, 128, "secret", 26)),
    g("pop", t_goes, txt(180, 52, "travels", 12, LIME, weight=600) + line("M162 60 H198 m-7 -5 l7 5 l-7 5", LIME, 2.5)),
    g("pop", t_stays + 0.3, txt(180, 90, "stays", 12, CORAL, weight=600)),
    g("up", t_path, pill(8, 122, 176, 28, "/withdraw", P, LW, LW, 13, True)),
    g("up", t_number, pill(8, 156, 176, 28, "nonce=1001", P, LW, LW, 13, True)),
    g("up", t_body, pill(8, 190, 176, 28, "to=bob&amount=1", P, LW, LW, 13, True)),
    g("up", t_prog, rect(226, 148, 70, 42, MID, 8, LW) + txt(261, 174, "HMAC", 15, LW, weight=600)),
    drawn("M82 101 V112 H261 V144 m-6 -7 l6 7 l6 -7", t_prog + 0.2, LIME, 2.5),
    arrow_r(190, 222, 170, t_body + 0.4),
    arrow_d(261, 194, 206, t_body + 0.8, LIME),
    g("pop", t_body + 1.0, tagpill(199, 210, hx(TAG), 124)),
    g("fade", t_kraken, rect(8, 250, 344, 40, P, 10, LIME) + txt(180, 275, "as Kraken's Spot API documents", 14, LIME, weight=600)),
)

# ---------- 8 change the amount ----------
t_edits, t_keeps, t_looks, t_builds, t_match, t_refuse, t_without = (
    T(8, "edits one coin", 0.4), T(8, "keeps the old tag", 2.4), T(8, "looks up", 4.2), T(8, "builds the tag again", 6.4),
    T(8, "do not match", 8.6), T(8, "it refuses", 9.6), T(8, "Without the secret", 12.0))
figs["EditedAmount"] = join(
    g("up", 0.2, request_card(12, "", tag_value=hx(TAG))),
    swap(t_edits, amount(12), g("pop", t_edits + 0.25, amount(12, "amount=100", CORAL, INK))),
    g("fade", t_edits, mallory(32, 126, 13) + line("M58 120 L80 108 m-11 0 h11 v10", CORAL, 3)),
    g("pop", t_keeps, rect(212, 108, 130, 28, P, 8, CORAL) + txt(277, 127, "same old tag", 13, CORAL, weight=600)),
    g("up", t_looks, rect(8, 160, 344, 110, P, 12, MID) + txt(22, 182, "exchange", 13, MUT, "start")
      + key(204, 178) + txt(226, 182, "Alice's secret", 13, LIME, "start")),
    g("up", t_builds, txt(92, 208, "sent with request", 12, MUT) + pill(22, 214, 140, 30, hx(TAG), P, LW, LW, 14, True)
      + txt(268, 208, "built from arrival", 12, MUT) + pill(198, 214, 140, 30, hx(NEED_EDIT), P, LIME, LW, 14, True)),
    g("pop", t_match, badge(180, 229, False, 14)),
    g("pop", t_refuse, txt(180, 262, "refused", 15, CORAL, weight=600)),
    cap("no secret, no matching tag", t_without, y=290),
)

# ---------- 9 an exact copy ----------
t_sends, t_byte, t_match9, t_without9, t_again, t_every, t_replay = (
    T(9, "sends the copy", 0.5), T(9, "Every byte", 2.6), T(9, "tag matches", 4.0), T(9, "Without another rule", 5.4),
    T(9, "one coin again", 7.4), T(9, "every copy", 9.4), T(9, "replay attack", 11.0))


def counter(n, color):
    return rect(70, 216, 220, 34, color, 10) + txt(180, 238, f"sent to Bob: {n} coin{'s' if n > 1 else ''}", 15, INK if color == CORAL else G, weight=600)


figs["ExactCopy"] = join(
    g("up", 0.2, request_card(12, amount(12), tag_value=hx(TAG))),
    g("fade", t_sends, mallory(32, 126, 13)),
    g("fade", t_sends, move(t_sends, 0, -96, rect(64, 110, 278, 40, P, 10, CORAL)
      + txt(203, 135, "the same bytes, same tag", 13, CORAL, weight=600))),
    arrow_d(203, 153, 168, t_byte, CORAL),
    g("up", t_byte + 0.2, rect(8, 172, 344, 36, P, 10, MID) + txt(60, 195, "exchange", 13, MUT)),
    g("pop", t_match9, badge(130, 190, True, 12) + txt(150, 195, "tag matches", 14, LIME, "start", weight=600)),
    g("out", t_again - 0.25, g("fade", t_without9, counter(COINS[0], LIME))),
    g("out", t_every - 0.25, g("fade", t_again, counter(COINS[1], CORAL))),
    g("fade", t_every, counter(COINS[2], CORAL)),
    cap("replay attack", t_replay, y=282, color=CORAL, fs=18),
)

# ---------- 10 a higher number ----------
t_nonce, t_up, t_rem, t_copy, t_refused, t_toy, t_order, t_lower = (
    T(10, "carries a nonce", 1.0), T(10, "only goes up", 2.2), T(10, "remembers the highest", 4.0), T(10, "The copy", 6.4),
    T(10, "it is refused", 8.8), T(10, "toy server", 10.6), T(10, "arrives first", 14.0), T(10, "lower one", 15.0))


def memory(v):
    return txt(281, 76, v, 24, LIME, code=True, weight=600)


figs["HigherNumber"] = join(
    g("up", 0.2, rect(212, 14, 140, 76, P, 12, LIME) + txt(282, 36, "highest accepted", 12, MUT)),
    swap(t_rem, memory(str(START)), memory(str(FIRST))),
    g("up", t_nonce, pill(8, 22, 130, 30, f"nonce {FIRST}", LW, LW, G, 14)),
    arrow_r(144, 178, 37, t_up - 0.2),
    g("pop", t_rem, badge(195, 37, True)),
    g("up", t_copy, pill(8, 62, 130, 30, f"copy: {FIRST}", P, CORAL, CORAL, 14)),
    arrow_r(144, 178, 77, t_copy + 0.5, CORAL),
    g("pop", t_refused, badge(195, 77, False) + txt(8, 116, f"{FIRST} is not higher: refused", 14, CORAL, "start", weight=600)),
    g("up", t_toy, rect(8, 134, 344, 128, P, 12, MID) + txt(180, 156, "two sent side by side (toy server)", 13, MUT)),
    g("up", t_order, pill(20, 170, 110, 30, str(NEXT), LW, LW, G, 14, True) + txt(160, 190, "arrives first", 13, MUT, "start")),
    g("pop", t_order + 0.5, badge(312, 185, True)),
    g("up", t_order + 1.0, pill(20, 212, 110, 30, str(FIRST), LW, LW, G, 14, True) + txt(160, 232, "arrives late", 13, MUT, "start")),
    g("pop", t_lower, badge(312, 227, False)),
    cap("a counter, not Part 1's nonce", t_lower + 0.8, y=288, fs=14),
)

# ---------- 11 cannot raise the number ----------
t_changes, t_hoping, t_inside, t_nolonger, t_rule, t_any = (
    T(11, "changes the number", 0.6), T(11, "look new", 2.8), T(11, "inside the tag", 4.6), T(11, "no longer matches", 6.2),
    T(11, "That is the rule", 8.0), T(11, "goes inside the tag", 10.0))


def part(x, w, s, fill=LW, ink=G):
    return rect(x, 52, w, 32, fill, 6) + txt(x + w / 2, 73, s, 13, ink, code=True, weight=600)


figs["RaisedNumber"] = join(
    g("fade", 0.2, txt(180, 24, "what the copy claims", 13, MUT)),
    g("up", 0.2, part(14, 92, "/withdraw")),
    g("up", 0.3, part(236, 110, "bob, 1")),
    swap(t_changes + 0.6, part(114, 114, "nonce=1001"), g("pop", t_changes + 0.85, part(114, 114, "nonce=1002", CORAL, INK))),
    g("fade", t_changes, mallory(34, 120, 13) + line("M54 112 L106 94 m-11 -2 l11 2 l-6 9", CORAL, 3)),
    g("fade", t_inside, rect(8, 44, 344, 48, "none", 10, LIME, 3) + txt(262, 112, "all inside the tag", 13, LIME, weight=600)),
    g("up", t_nolonger - 0.6, txt(92, 172, "tag on the copy", 12, MUT) + pill(22, 180, 140, 32, hx(TAG), P, LW, LW, 14, True)
      + txt(268, 172, "tag for 1002", 12, MUT) + pill(198, 180, 140, 32, hx(NEED_BUMP), P, LIME, LW, 14, True)),
    g("pop", t_nolonger, badge(180, 196, False, 14)),
    g("up", t_any, rect(30, 232, 300, 34, LIME, 10) + txt(180, 254, "must not change? tag it", 15, G, weight=600)),
)

# ---------- 12 the walk ----------
t_picks, t_builds12, t_tags, t_finds, t_rebuild, t_compare, t_tagfirst, t_saves, t_sends12, t_junk = (
    T(12, "picks number", 0.5), T(12, "builds the body", 2.4), T(12, "tags it", 3.6), T(12, "finds the secret", 5.2),
    T(12, "rebuilds the tag", 7.0), T(12, "compares in constant", 8.2), T(12, "Tag first", 11.4), T(12, "saves the number", 13.4),
    T(12, "sends the coin", 15.0), T(12, "junk", 17.4))
STEPS = [
    ("Alice", f"number {FIRST}, build the body", t_picks),
    ("Alice", "tag it: " + hx(TAG), t_tags),
    ("exchange", "find the secret by API key", t_finds),
    ("exchange", "rebuild, compare: match", t_compare),
    ("exchange", f"{FIRST} is higher: save it", t_saves),
    ("exchange", "send 1 coin to Bob", t_sends12),
]
walk = []
for i, (who, what, t) in enumerate(STEPS):
    y = 8 + i * 36
    fill, ink = (LW, G) if who == "Alice" else (LIME, G)
    walk.append(rect(8, y, 344, 30, P, 8, MID))
    walk.append(g("fade", t, rect(8, y, 344, 30, fill, 8) + txt(20, y + 20, str(i + 1) + ". " + what, 13, ink, "start", weight=600)
                  + txt(340, y + 20, who, 12, ink, "end")))
figs["FullWalk"] = join(
    *walk,
    g("fade", t_tagfirst, rect(8, 116, 344, 66, "none", 10, CORAL, 3)),
    g("up", t_junk - 1.6, rect(8, 232, 344, 56, P, 10, CORAL) + txt(180, 254, "number saved before the tag check:", 13, CORAL, weight=600)
      + txt(180, 275, f"junk {JUNK} locks Alice out", 14, LW, weight=600)),
)

# ---------- 13 length extension ----------
t_why, t_followed, t_know, t_only, t_compute, t_pad, t_new13, t_hundred, t_pays, t_name = (
    T(13, "just hash the secret", 0.5), T(13, "followed by the body", 2.2), T(13, "anyone can", 4.0), T(13, "only the secrets length", 5.6),
    T(13, "keep hashing", 8.0), T(13, "adds padding", 9.6), T(13, "new number", 10.8), T(13, "one hundred", 12.0),
    T(13, "pays one hundred", 15.0), T(13, "length extension", 16.6))


def secret_box(y):
    return rect(44, y, 74, 30, P, 6, MUT, 2, True) + txt(81, y + 20, "secret ?", 13, MUT, weight=600)


figs["LengthExtension"] = join(
    g("fade", 0.3, txt(8, 16, "SHA-256( secret + body )", 13, LW, "start", code=True)),
    g("up", t_why + 0.3, secret_box(26)),
    g("up", t_followed, pill(126, 26, 226, 30, GOOD.decode(), MID, LW, LW, 13, True)),
    arrow_d(81, 60, 70, t_followed + 0.6, LIME),
    g("pop", t_followed + 0.8, tagpill(8, 74, hx(NAIVE), 124)),
    g("fade", t_know, mallory(180, 89, 13)),
    g("pop", t_only, rect(214, 74, 138, 28, P, 8, CORAL) + txt(283, 93, "secret: " + str(len(X.SECRET)) + " bytes", 13, CORAL, weight=600)),
    g("up", t_compute, secret_box(122) + pill(126, 122, 86, 30, "body", MID, LW, LW, 13)),
    g("up", t_pad, rect(220, 122, 132, 30, P, 6, CORAL, 2, True) + txt(286, 142, "padding, " + str(len(GLUE)) + " B", 13, CORAL)),
    g("up", t_new13, rect(44, 158, 308, 30, CORAL, 6) + txt(198, 178, SUFFIX.decode(), 14, INK, code=True, weight=600)),
    drawn("M22 104 V212 H60 m-8 -6 l8 6 l-8 6", t_compute + 0.4, CORAL, 3),
    g("pop", t_hundred + 0.6, tagpill(66, 198, hx(FORGED_TAG), 124, CORAL, INK) + txt(266, 217, "valid for all of it", 13, CORAL)),
    g("up", t_pays, rect(60, 236, 240, 32, CORAL, 10) + txt(180, 257, "toy server pays 100", 15, INK, weight=600)),
    cap("length extension", t_name, y=290, color=CORAL, fs=17),
)

# ---------- 14 the outer hash ----------
t_hashes14, t_second, t_nowhere, t_longer, t_2009, t_flickr, t_md5 = (
    T(14, "second hash", 0.6), T(14, "with the key", 2.0), T(14, "nowhere to continue", 3.8), T(14, "longer request", 5.6),
    T(14, "two thousand and nine", 8.0), T(14, "Flickr's", 10.0), T(14, "MD5", 12.0))
figs["OuterHash"] = join(
    g("up", t_second, rect(78, 14, 204, 116, P, 14, LIME) + txt(180, 36, "outer hash, with key", 13, LIME, weight=600)),
    g("up", 0.3, rect(98, 48, 164, 68, MID, 10, LW) + txt(180, 68, "inner hash, with key", 12, LW)
      + rect(120, 78, 120, 28, P, 6) + txt(180, 97, "body", 13, LW)),
    g("pop", t_second + 0.8, tagpill(118, 146, hx(TAG), 124)),
    arrow_d(180, 131, 142, t_second + 0.5, LIME),
    g("fade", t_nowhere, mallory(32, 56, 13)),
    g("fade", t_nowhere, line("M52 62 L72 70 m-10 2 l10 -2 l-5 -9", CORAL, 3)),
    g("pop", t_nowhere + 0.6, cross(77, 72, 8)),
    g("up", t_longer, rect(16, 186, 328, 34, CORAL, 10) + txt(180, 208, "the longer request: bad tag", 15, INK, weight=600)),
    g("up", t_2009, rect(8, 232, 344, 56, P, 10, LW) + txt(20, 254, "2009", 16, CORAL, "start", weight=600)),
    g("fade", t_flickr, txt(70, 254, "Flickr's API signatures", 14, LW, "start", weight=600)),
    g("fade", t_md5, txt(20, 276, "MD5( secret + arguments ): extendable", 13, MUT, "start", code=True)),
)

# ---------- 15 glued fields ----------
t_joined, t_twelve, t_one, t_fits, t_hmac, t_sep, t_exact = (
    T(15, "nothing between", 1.4), T(15, "Account twelve", 3.0), T(15, "So does account one", 5.6), T(15, "One tag fits both", 8.0),
    T(15, "even with HMAC", 9.2), T(15, "Put separators", 10.6), T(15, "exact bytes", 12.4))


def glued_row(y, account, coins, tag_value):
    return (rect(8, y, 150, 30, P, 8, LW) + txt(83, y + 20, f"to {account}, send {coins}", 13, LW, weight=600)
            + line(f"M162 {y + 15} H186 m-7 -5 l7 5 l-7 5", MUT, 2)
            + rect(190, y, 52, 30, CORAL, 6) + txt(216, y + 21, X.glued(account, coins).decode(), 15, INK, code=True, weight=600)
            + rect(250, y, 102, 30, LIME, 15) + txt(301, y + 20, pair(tag_value), 13, G, code=True, weight=600))


figs["GluedFields"] = join(
    g("fade", 0.3, txt(216, 22, "signed", 12, MUT) + txt(301, 22, "HMAC tag", 12, MUT)),
    g("out", t_twelve - 0.3, g("up", 0.3, pill(20, 40, 130, 34, "account", P, MID, LW, 14) + txt(180, 64, "+", 20, CORAL, weight=600)
      + pill(210, 40, 130, 34, "amount", P, MID, LW, 14) + g("fade", t_joined, txt(180, 100, "nothing between them", 13, CORAL, weight=600)))),
    g("up", t_twelve, glued_row(32, 12, 3, G1)),
    g("up", t_one, glued_row(70, 1, 23, G2)),
    g("pop", t_fits, rect(246, 28, 110, 76, "none", 14, CORAL, 3)),
    g("pop", t_hmac, txt(180, 128, "two requests, one valid tag", 15, CORAL, weight=600)),
    g("up", t_sep, rect(8, 148, 344, 106, P, 12, LIME) + txt(180, 170, "with separators", 13, LIME, weight=600)
      + txt(22, 200, X.separated(12, 3).decode(), 14, LW, "start", code=True) + txt(338, 200, pair(S1), 14, LIME, "end", code=True, weight=600)
      + txt(22, 232, X.separated(1, 23).decode(), 14, LW, "start", code=True) + txt(338, 232, pair(S2), 14, LIME, "end", code=True, weight=600)),
    cap("tag the exact bytes you act on", t_exact, y=282),
)

# ---------- 16 a time inside the tag ----------
t_calls, t_hook, t_puts, t_libs, t_older, t_within, t_save, t_apis = (
    T(16, "calls your server", 2.0), T(16, "a webhook", 4.4), T(16, "tags the time", 6.0), T(16, "libraries refuse", 8.6),
    T(16, "over five minutes", 9.8), T(16, "A quick copy", 12.6), T(16, "save each event", 14.6), T(16, "System Design", 16.4))
x_of = lambda minute: 40 + minute * 30
_tag = W.sign(W.SENT_AT, W.EVENT)
_r = W.Receiver()
assert _r.handle(W.SENT_AT, W.EVENT, _tag, W.SENT_AT) == "ok" and _r.handle(W.SENT_AT, W.EVENT, _tag, W.COPY_EARLY) == "seen"
assert _r.handle(W.SENT_AT, W.EVENT, _tag, W.COPY_LATE) == "too old"
WINDOW = W.TOLERANCE // 60
EARLY, LATE = (W.COPY_EARLY - W.SENT_AT) / 60, (W.COPY_LATE - W.SENT_AT) / 60
figs["TimeInside"] = join(
    g("up", 0.2, rect(8, 12, 98, 44, MID, 10, LW) + txt(57, 39, "provider", 14, LW, weight=600)),
    g("up", 0.4, rect(254, 12, 98, 44, MID, 10, LW) + txt(303, 39, "your server", 13, LW, weight=600)),
    arrow_r(112, 248, 34, t_calls),
    g("pop", t_hook, txt(180, 24, "webhook", 13, LIME, weight=600)),
    g("up", t_puts, rect(62, 68, 236, 50, P, 12, LIME) + txt(180, 89, f"tagged: time {W.clock(W.SENT_AT)} + {W.EVENT}", 13, LW, code=True)
      + txt(180, 109, "toy: change the time, the tag breaks", 12, MUT)),
    g("up", t_libs, line(f"M{x_of(0)} 190 H{x_of(10)}", MUT, 3)
      + "".join(line(f"M{x_of(m)} 184 V196", MUT, 2) for m in (0, WINDOW, 2 * WINDOW))
      + "".join(txt(x_of(m), 214, W.clock(W.SENT_AT + m * 60), 12, MUT) for m in (0, WINDOW, 2 * WINDOW))),
    g("fade", t_older, rect(x_of(0), 176, x_of(WINDOW) - x_of(0), 8, LIME, 4) + txt(x_of(WINDOW / 2), 142, "accepted", 13, LIME, weight=600)
      + rect(x_of(WINDOW), 176, x_of(2 * WINDOW) - x_of(WINDOW), 8, CORAL, 4) + txt(x_of(WINDOW * 1.5), 142, "too old", 13, CORAL, weight=600)),
    g("pop", t_older + 0.8, rect(x_of(LATE) - 30, 152, 60, 22, CORAL, 11) + txt(x_of(LATE), 168, "copy ✗", 13, INK, weight=600)),
    g("pop", t_within, rect(x_of(EARLY) - 34, 152, 68, 22, P, 11, CORAL) + txt(x_of(EARLY), 168, "copy ✓", 13, CORAL, weight=600)),
    g("up", t_save, rect(16, 228, 328, 34, P, 10, LIME) + txt(180, 250, f"{W.EVENT} seen already: skip it", 14, LIME, weight=600)),
    g("fade", t_apis, txt(180, 284, "repeats: System Design on APIs", 13, MUT)),
)


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
