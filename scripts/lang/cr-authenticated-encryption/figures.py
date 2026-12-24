"""Generate the cr-authenticated-encryption short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-authenticated-encryption/figures.py src/components/shorts/figures/cr-authenticated-encryption
Every byte, tag and count comes from sims/ (the same functions sims/*.py assert on). Animation timings come
from the narration's word timings in public/shorts/cr-authenticated-encryption/audio/manifest.json;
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
SLUG = "cr-authenticated-encryption"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _backup as B  # noqa: E402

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
CIPHER = B.stream_encrypt(B.RECORD)
EDITED = B.mallory_edit(CIPHER)
OPENED = B.stream_decrypt(EDITED)
STREAM = B.keystream(len(B.RECORD))
assert chr(B.RECORD[B.POS]) == "2" and chr(OPENED[B.POS]) == "3"

GC, GT = B.seal(B.RECORD, B.NONCE, b"backup")
GE = B.mallory_edit(GC)
_opened_gcm = bytes(a ^ b ^ c for a, b, c in zip(B.RECORD, GC, GE))
_need_c, NEED_T = B.seal(_opened_gcm, B.NONCE, b"backup")
assert _need_c == GE and NEED_T != GT and B.open_(GE, GT, B.NONCE, b"backup") is None
assert B.open_(GC, GT, B.NONCE, b"backup") == B.RECORD
N_FLIPS = int(re.search(r"rejected (\d+) of \1 single bit", open(os.path.join(HERE, "sims", "gcm.out")).read()).group(1))

A = B.backup(2, B.SHARE2, B.NONCE)
C3 = B.backup(3, B.SHARE3, B.NONCE2)
_, NEED2 = B.seal(B.SHARE3, B.NONCE2, B.wallet_aad(2))
assert B.restore(C3, 2) is None and NEED2 != C3["tag"] and B.restore(A, 2) == B.SHARE2
assert B.open_(C3["cipher"], C3["tag"], C3["nonce"], B.wallet_aad(C3["wallet"])) == B.SHARE3

OLD = B.backup(2, B.SHARE2, B.NONCE, version=1)
NEW = B.backup(2, B.SHARE2_NEW, B.NONCE3, version=2)
assert B.restore(NEW, 2, 2) and B.restore(OLD, 2, 2) is None


def hx(b, n=3):
    return " ".join(f"{x:02x}" for x in b[:n]) + " …"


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


def lock(x, y, color=LW):
    """A small padlock; (x, y) is its centre."""
    return line(f"M{x - 5:g} {y - 2:g} V{y - 6:g} a5 5 0 0 1 10 0 V{y - 2:g}", color, 2.2) + rect(x - 8, y - 3, 16, 12, color, 3)


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def mallory(x, y, r=16):
    return person(x, y, "Mallory", CORAL, INK, r)


def tag(x, y, label="tag", fill=LIME, ink=G, w=52):
    """A seal: (x, y) is its top left corner."""
    return (rect(x, y, w, 26, fill, 13) + circle(x + 13, y + 13, 4, ink) + txt(x + w / 2 + 7, y + 18, label, 13, ink, weight=600))


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(58, 56, 244, 130, P, 16, LW) + txt(180, 82, "backup file", 13, MUT)
      + rect(76, 100, 100, 44, MID, 8) + lock(96, 121) + txt(140, 127, "share", 15, LW, weight=600)
      + rect(186, 100, 98, 44, MID, 8) + txt(235, 127, hx(A["cipher"], 2), 13, MUT, code=True)),
    g("pop", 0.9, tag(152, 166, "tag", w=58)),
    g("fade", 1.3, mallory(30, 112) + line("M50 112 H74 m-8 -7 l8 7 l-8 7", CORAL, 3)),
    g("pop", 1.8, cross(326, 112, 12) + txt(326, 148, "caught", 13, CORAL, weight=600)),
    cap("any change is caught", 2.2, y=246, fs=19),
)

# ---------- 2 the puzzle ----------
t_keep, t_edit, t_read, t_month, t_open, t_three = (
    T(2, "encrypted backup", 0.6), T(2, "can edit", 3.0), T(2, "cannot read", 4.5), T(2, "Months later", 6.0),
    T(2, "opens it", 7.5), T(2, "Now it says", 9.0))
figs["WrongWallet"] = join(
    g("up", 0.2, txt(180, 22, "the exchange's backup", 13, MUT)
      + rect(62, 32, 236, 66, P, 12, LW)),
    g("out", t_keep, rect(76, 44, 96, 42, LW, 8) + txt(124, 71, "wallet 2", 15, G, weight=600)
      + rect(184, 44, 100, 42, LW, 8) + txt(234, 71, "share", 15, G, weight=600)),
    g("fade", t_keep + 0.2, rect(76, 44, 208, 42, MID, 8) + lock(98, 65) + txt(190, 70, hx(CIPHER, 6), 13, LW, code=True)),
    g("fade", t_edit, mallory(34, 130) + line("M46 114 L66 96 m-10 0 h10 v10", CORAL, 3)),
    g("pop", t_edit + 0.4, pill(64, 116, 74, 28, "edit: yes", P, CORAL, CORAL)),
    g("pop", t_read, pill(146, 116, 78, 28, "read: no", P, MID, MUT)),
    g("up", t_month, rect(62, 170, 236, 92, P, 12, MID) + txt(180, 192, "months later: restore", 13, MUT)),
    g("pop", t_open, pill(116, 200, 128, 28, "opens, no error", LIME, LIME, G)),
    g("fade", t_three, rect(76, 234, 96, 24, CORAL, 6) + txt(124, 251, "wallet 3", 14, INK, weight=600)
      + rect(184, 234, 100, 24, LW, 6) + txt(234, 251, "same share", 13, G, weight=600)),
    cap("nobody stole the key", t_three + 0.9, y=288, color=CORAL),
)


# ---------- 4 the secret stream ----------
def bitrow(y, byte, label, d, colors=None, first=0.0, x0=76):
    out = [g("fade", d, txt(x0 - 8, y + 19, label, 13, MUT, "end"))]
    for i, ch in enumerate(B.bits(byte)):
        x = x0 + i * 33
        fill, ink = colors[i] if colors else (LW, G)
        out.append(g("pop", d + first * i, rect(x, y, 30, 28, fill, 6) + txt(x + 15, y + 20, ch, 16, ink, code=True, weight=600)))
    return join(*out)


M, K, LOCKED = B.RECORD[B.POS], STREAM[B.POS], CIPHER[B.POS]
LAST = B.RECORD[B.POS] ^ OPENED[B.POS]
assert M ^ K == LOCKED and LAST == 1
t_digit, t_key, t_stream, t_where, t_bob, t_back = (
    T(4, "the digit two", 3.5), T(4, "From the key", 5.0), T(4, "secret stream", 7.0), T(4, "Where the stream", 9.0),
    T(4, "Bob makes", 11.0), T(4, "flips them back", 13.0))
ones = [(LIME, G) if b == "1" else (MID, MUT) for b in B.bits(K)]
locked_cols = [(LIME, G) if b == "1" else (LW, G) for b in B.bits(K)]
figs["SecretStream"] = join(
    txt(76, 18, "Alice", 14, LW, "start", weight=600),
    g("up", t_key, pill(164, 4, 184, 24, "shared key + nonce", P, LIME, LW, 13)),
    bitrow(34, M, "\"2\"", t_digit),
    drawn("M344 28 V84 H340 m5 -4 l-5 4 l5 4", t_stream - 0.5, LIME, 2),
    bitrow(70, K, "stream", t_stream, ones, 0.08),
    bitrow(106, LOCKED, "locked", t_where, locked_cols, 0.14),
    g("fade", t_where, txt(352, 148, "1 means flip", 12, LIME, "end", weight=600)),
    g("fade", t_bob - 0.3, line("M8 160 H352", MID, 2, True) + txt(76, 178, "Bob", 14, LW, "start", weight=600)),
    bitrow(188, K, "stream", t_bob, ones, 0.08),
    bitrow(226, M, "opened", t_back, None, 0.1),
    cap("same key and nonce, same stream", t_back + 1.0, y=284),
)

# ---------- 5 a bit flips ----------
t_stream5, t_cant, t_flip, t_same, t_three5, t_noerr = (
    T(5, "stream cipher", 0.8), T(5, "cannot read", 2.5), T(5, "Flip the last", 5.0), T(5, "the same bit", 6.5),
    T(5, "a three instead", 8.5), T(5, "Nothing reports", 10.0))
lk = B.bits(LOCKED)
ed = B.bits(EDITED[B.POS])
op = B.bits(OPENED[B.POS])


def cell8(i, y, ch, fill, ink):
    x = 88 + i * 33
    return rect(x, y, 30, 28, fill, 6) + txt(x + 15, y + 20, ch, 16, ink, code=True, weight=600)


row_lock = [txt(80, 55, "locked", 13, MUT, "end")] + [cell8(i, 36, ch, LW, G) for i, ch in enumerate(lk[:-1])]
row_lock.append(swap(t_flip, cell8(7, 36, lk[7], LW, G), g("pop", t_flip + 0.25, cell8(7, 36, ed[7], CORAL, INK))))
stream_cells = [txt(80, 119, "stream", 13, MUT, "end")] + [cell8(i, 100, ch, MID, LW) for i, ch in enumerate(B.bits(K))]
opened_cells = [txt(80, 183, "opened", 13, MUT, "end")] + [cell8(i, 164, ch, LW, G) for i, ch in enumerate(op[:-1])]
opened_cells.append(g("pop", t_same + 0.3, cell8(7, 164, op[7], CORAL, INK)))
figs["BitFlips"] = join(
    g("fade", t_stream5, txt(8, 18, "stream cipher", 13, MUT, "start")),
    join(*row_lock),
    g("fade", t_cant, mallory(34, 228, 14)),
    g("pop", t_flip, line("M334 4 V30 m-6 -8 l6 8 l6 -8", CORAL, 3)),
    g("fade", t_flip + 0.3, txt(324, 16, "Mallory flips", 13, CORAL, "end", weight=600)),
    g("up", t_flip + 0.7, join(*stream_cells)),
    g("up", t_same, join(*opened_cells)),
    g("up", t_three5, txt(110, 246, "sent", 13, MUT) + pill(132, 226, 44, 32, "2", LW, LW, G, 20)
      + line("M184 242 H214 m-8 -7 l8 7 l-8 7", CORAL, 3) + pill(222, 226, 44, 32, "3", CORAL, CORAL, INK, 20)
      + txt(296, 246, "opened", 13, MUT)),
    cap("no error at all", t_noerr, y=284, color=CORAL),
)

# ---------- 6 aimed edit ----------
t_start, t_locked, t_knows, t_guess, t_one, t_turn, t_share, t_key6 = (
    T(6, "starts with", 0.6), T(6, "all locked together", 2.0), T(6, "knows the layout", 3.0), T(6, "guesses the number", 4.5), T(6, "One flipped", 6.5),
    T(6, "turns it into", 8.0), T(6, "share comes", 9.5), T(6, "never needed", 11.0))


def record_row(y, num, num_fill, num_ink, share_fill=LW, share_ink=G, num_text=True):
    return (rect(72, y, 96, 36, share_fill, 6) + txt(120, y + 24, "wallet=", 14, share_ink, code=True, weight=600)
            + rect(174, y, 46, 36, num_fill, 6) + txt(197, y + 24, num, 16, num_ink, code=True, weight=600)
            + rect(226, y, 122, 36, share_fill, 6) + txt(287, y + 23, "share", 14, share_ink, weight=600))


def locked_row(y, num_byte, fill, ink):
    return (rect(72, y, 96, 36, MID, 6) + txt(120, y + 23, hx(CIPHER, 3), 13, LW, code=True)
            + rect(174, y, 46, 36, fill, 6) + txt(197, y + 23, f"{num_byte:02x}", 15, ink, code=True, weight=600)
            + rect(226, y, 122, 36, MID, 6) + txt(287, y + 23, hx(CIPHER[B.POS + 1:], 3), 13, LW, code=True))


figs["AimedEdit"] = join(
    g("up", t_start, txt(36, 42, "plain", 13, MUT) + record_row(18, "2", LW, G)),
    g("fade", t_knows, mallory(32, 72, 13) + line("M120 56 V66 M197 56 V66 M287 56 V66", CORAL, 2)),
    g("pop", t_guess, txt(197, 78, "guess: 2", 13, CORAL, weight=600)),
    g("up", t_locked, txt(36, 130, "locked", 13, MUT) + locked_row(108, CIPHER[B.POS], LW, G)),
    g("fade", t_one + 0.3, locked_row(108, EDITED[B.POS], CORAL, INK)),
    g("pop", t_one, txt(197, 100, "1 bit", 13, CORAL, weight=600) + line("M197 148 V160 m-5 -5 l5 5 l5 -5", CORAL, 2.5)),
    g("up", t_turn, txt(36, 190, "opened", 13, MUT) + record_row(168, "3", CORAL, INK)),
    g("fade", t_share, rect(226, 168, 122, 36, "none", 6, LIME, 3) + tick(270, 222) + txt(318, 227, "intact", 13, LIME, weight=600)),
    cap("Mallory never had the key", t_key6, y=272, color=CORAL, fs=17),
)

# ---------- 7 tag seal ----------
t_two, t_lock, t_tag, t_seal, t_only, t_aes, t_tls = (
    T(7, "two jobs", 1.0), T(7, "locks the message", 2.5), T(7, "makes a short tag", 4.0), T(7, "tamper seal", 6.0),
    T(7, "Only someone", 8.0), T(7, "AES in GCM", 10.5), T(7, "TLS", 13.0))
figs["TagSeal"] = join(
    g("up", 0.2, rect(8, 24, 96, 46, LW, 10) + txt(56, 53, "message", 14, G, weight=600)),
    g("up", t_two, rect(8, 92, 96, 46, P, 10, LIME) + txt(56, 121, "key, nonce", 14, LIME, weight=600)),
    g("up", t_two + 0.3, rect(138, 46, 66, 70, P, 12, LW) + lock(171, 82)),
    drawn("M106 47 H134 m-8 -6 l8 6 l-8 6", t_lock - 0.3, LW, 3),
    drawn("M106 115 H134 m-8 -6 l8 6 l-8 6", t_lock - 0.3, LW, 3),
    drawn("M206 64 H234 m-8 -6 l8 6 l-8 6", t_lock, LW, 3),
    g("up", t_lock + 0.2, rect(238, 40, 114, 48, MID, 10) + txt(295, 61, "locked bytes", 13, LW, weight=600)
      + txt(295, 79, hx(GC, 3), 12, MUT, code=True)),
    drawn("M206 100 H234 m-8 -6 l8 6 l-8 6", t_tag, LIME, 3),
    g("pop", t_tag + 0.2, tag(244, 90, "tag", w=64) + txt(276, 132, "16 bytes", 12, MUT)),
    g("fade", t_seal, rect(70, 150, 220, 52, P, 8, LW) + txt(130, 182, "the parcel", 13, MUT)
      + line("M196 150 V202", LIME, 10) + circle(196, 176, 15, LIME) + tick(196, 176, G)),
    g("fade", t_only, txt(180, 224, "no key, no new tag that fits", 14, CORAL, weight=600)),
    g("up", t_aes, pill(34, 236, 118, 28, "AES-GCM", P, LIME, LW) + pill(160, 236, 166, 28, "ChaCha20-Poly1305", P, LIME, LW)),
    cap("TLS 1.3 allows only AEAD ciphers", t_tls, y=288),
)

# ---------- 8 opening ----------
t_first, t_comp, t_match, t_share8, t_diff, t_early, t_until = (
    T(8, "works out", 0.8), T(8, "compares that", 3.0), T(8, "If they match", 5.0), T(8, "hands back the share", 6.0),
    T(8, "If they differ", 8.0), T(8, "Some libraries", 10.0), T(8, "Do not use", 12.0))
figs["OpenCheck"] = join(
    g("up", 0.2, rect(8, 14, 170, 62, P, 10, LW) + txt(93, 34, "backup file", 13, MUT)
      + rect(18, 42, 92, 26, MID, 6) + lock(32, 55) + txt(68, 60, "share", 13, LW, weight=600)
      + tag(118, 42, "tag", w=52)),
    g("up", t_first, txt(276, 34, "computed tag", 13, MUT) + pill(208, 42, 136, 30, hx(GT, 4), P, LIME, LW, 13, True)),
    drawn("M180 56 H202 m-8 -6 l8 6 l-8 6", t_first - 0.2, LIME, 3),
    g("fade", t_comp, txt(96, 108, "stored tag", 13, MUT) + pill(28, 116, 136, 30, hx(GT, 4), P, LW, LW, 13, True)
      + txt(180, 137, "=", 20, LIME, weight=600) + pill(196, 116, 136, 30, hx(GT, 4), P, LIME, LW, 13, True)
      + txt(264, 108, "computed", 13, MUT)),
    g("pop", t_match, circle(180, 98, 14, LIME) + tick(180, 98, G)),
    g("up", t_share8, pill(14, 160, 160, 36, "match: share", LIME, LIME, G, 14)),
    g("up", t_diff, pill(186, 160, 160, 36, "differ: FAIL", P, CORAL, CORAL, 14)),
    g("fade", t_early, rect(14, 208, 332, 48, P, 10, CORAL, 2, True) + txt(180, 228, "bytes handed out early", 13, MUT)
      + txt(180, 247, "not checked yet", 14, CORAL, weight=600)),
    cap("check first, then use", t_until, y=284, fs=17),
)

# ---------- 9 the same edit fails ----------
t_flip9, t_comp9, t_nomatch, t_nothing, t_look, t_every = (
    T(9, "flips that one bit", 0.5), T(9, "works out the tag", 2.5), T(9, "no longer matches", 4.5),
    T(9, "Nothing comes out", 6.0), T(9, "failure to look", 8.0), T(9, "every single bit", 11.0))
figs["EditFails"] = join(
    g("fade", 0.2, txt(180, 20, "AES-GCM: the wallet number's locked byte", 13, MUT)),
    rect(130, 32, 100, 38, P, 8, LW),
    swap(t_flip9, txt(180, 58, f"{GC[B.POS]:02x}", 18, LW, code=True, weight=600),
         g("pop", t_flip9 + 0.25, rect(134, 36, 92, 30, CORAL, 6) + txt(180, 57, f"{GE[B.POS]:02x}", 18, INK, code=True, weight=600))),
    g("fade", t_flip9, mallory(66, 44, 13) + line("M82 50 H124 m-8 -6 l8 6 l-8 6", CORAL, 3)),
    g("up", t_comp9, txt(96, 108, "stored tag", 13, MUT) + pill(20, 116, 152, 34, hx(GT, 4), P, LW, LW, 13, True)
      + txt(264, 108, "tag it needs now", 13, MUT) + pill(188, 116, 152, 34, hx(NEED_T, 4), P, LIME, LW, 13, True)),
    g("pop", t_nomatch, circle(180, 133, 15, CORAL) + cross(180, 133, 6, INK)),
    g("up", t_nothing, rect(20, 166, 320, 42, CORAL, 10) + txt(180, 193, "FAIL: nothing comes out", 16, INK, weight=600)),
    g("pop", t_look, pill(100, 216, 160, 30, "investigate", P, LIME, LIME, 14)),
    cap(f"toy file: {N_FLIPS} of {N_FLIPS} bit flips rejected", t_every, y=280, fs=15),
)

# ---------- 10 swapped files ----------
t_each, t_handed, t_correct, t_opens, t_wrong, t_proof = (
    T(10, "each file locks", 0.6), T(10, "is handed", 3.0), T(10, "Its tag is correct", 5.5), T(10, "So it opens", 8.0),
    T(10, "the wrong share", 9.0), T(10, "does not prove", 10.5))


def bfile(x, y, share, color, who=None):
    body = rect(x, y, 150, 62, P, 10, color) + rect(x + 10, y + 10, 130, 22, MID, 6) + txt(x + 75, y + 26, hx(share["cipher"], 4), 13, LW, code=True)
    body += tag(x + 50, y + 34, "tag", w=50)
    if who:
        body += txt(x + 75, y - 7, who, 13, MUT)
    return body


figs["SwappedFiles"] = join(
    txt(83, 20, "wallet 2's slot", 13, MUT), txt(277, 20, "wallet 3's slot", 13, MUT),
    # the two slots; files slide over each other when Mallory swaps them
    g("out", t_handed + 0.2, g("fade", t_each, bfile(8, 30, A, LW))),
    g("out", t_handed + 0.2, g("fade", t_each, bfile(202, 30, C3, LIME))),
    g("fade", t_handed + 0.2, move(t_handed + 0.4, 194, 0, bfile(8, 30, C3, LIME))),
    g("fade", t_handed + 0.2, move(t_handed + 0.4, -194, 0, bfile(202, 30, A, LW))),
    g("fade", t_handed, mallory(180, 112, 13)),
    drawn("M70 98 V150 m-7 -8 l7 8 l7 -8", t_handed + 1.0, LIME, 3),
    g("up", t_handed + 1.1, rect(8, 156, 150, 40, LW, 10) + txt(83, 181, "restore wallet 2", 14, G, weight=600)),
    g("pop", t_correct, circle(184, 176, 14, LIME) + tick(184, 176, G) + txt(290, 181, "tag correct", 14, LIME, weight=600)),
    g("up", t_opens, rect(8, 208, 150, 34, P, 8, LIME) + txt(83, 231, "opens", 14, LIME, weight=600)),
    g("up", t_wrong, rect(170, 208, 182, 34, CORAL, 8) + txt(261, 231, "wallet 3's share", 14, INK, weight=600)),
    cap("not edited, but not the right file", t_proof, y=278, color=CORAL),
)

# ---------- 11 bind the id ----------
t_ad, t_tag11, t_id, t_readable, t_open11, t_nomatch11 = (
    T(11, "Associated data", 0.3), T(11, "goes into the tag", 3.0), T(11, "the wallet id", 5.0), T(11, "stays readable", 6.5),
    T(11, "Open wallet", 8.5), T(11, "no longer matches", 11.0))
figs["BoundId"] = join(
    txt(180, 18, "wallet 3's file", 13, MUT),
    g("up", 0.2, rect(8, 28, 344, 62, P, 12, LW)),
    g("up", t_ad, rect(18, 40, 108, 38, LW, 8) + txt(72, 64, "wallet=3", 14, G, code=True, weight=600)),
    g("up", 0.3, rect(134, 40, 130, 38, MID, 8) + lock(148, 59) + txt(207, 64, hx(C3["cipher"], 3), 13, LW, code=True)),
    g("pop", t_tag11 + 0.2, tag(288, 46, "tag", w=54)),
    drawn("M72 80 V104 H312 V76", t_tag11, LIME, 3),
    drawn("M200 80 V104", t_tag11, LIME, 3),
    g("pop", t_id, txt(72, 126, "bound, not locked", 13, LIME, weight=600)),
    g("fade", t_readable, rect(16, 38, 112, 42, "none", 9, LIME, 3)),
    g("up", t_open11, rect(8, 144, 196, 36, LW, 10) + txt(106, 167, "restore wallet 2", 14, G, weight=600)
      + txt(280, 167, "asks for 2", 13, MUT)),
    g("up", t_open11 + 0.6, txt(96, 208, "tag in file", 13, MUT) + pill(20, 216, 152, 30, hx(C3["tag"], 4), P, LW, LW, 13, True)
      + txt(264, 208, "tag for wallet=2", 13, MUT) + pill(188, 216, 152, 30, hx(NEED2, 4), P, LIME, LW, 13, True)),
    g("pop", t_nomatch11, circle(180, 231, 14, CORAL) + cross(180, 231, 6, INK)),
    cap("FAIL: the swap is caught", t_nomatch11 + 0.5, y=280, color=CORAL, fs=17),
)

# ---------- 12 take the id from the request ----------
t_must, t_reads, t_out, t_asked, t_truth = (
    T(12, "must pass in", 0.4), T(12, "If it reads", 3.5), T(12, "checks out", 6.0), T(12, "You asked", 8.0), T(12, "answered truthfully", 9.5))
figs["AskTheRequest"] = join(
    g("up", t_must, rect(8, 10, 344, 116, P, 12, LIME) + txt(180, 32, "right: id from the request", 14, LIME, weight=600)
      + pill(20, 46, 108, 34, "request: 2", LW, LW, G, 13) + txt(224, 68, "file says wallet=3", 13, MUT)),
    drawn("M74 82 V102 H150 m-8 -6 l8 6 l-8 6", t_must + 0.6, LIME, 3),
    g("pop", t_must + 1.0, pill(156, 86, 112, 32, "tag check", P, LW, LW, 13) + cross(302, 102, 10) + txt(336, 107, "FAIL", 14, CORAL, "middle", weight=600)),
    g("up", t_reads, rect(8, 142, 344, 116, P, 12, CORAL) + txt(180, 164, "wrong: id from the file", 14, CORAL, weight=600)
      + pill(20, 178, 108, 34, "file: 3", LW, LW, G, 13) + txt(224, 200, "asked for wallet 2", 13, MUT)),
    drawn("M74 214 V234 H150 m-8 -6 l8 6 l-8 6", t_reads + 0.6, CORAL, 3),
    g("pop", t_out, pill(156, 218, 112, 32, "tag check", P, LW, LW, 13) + circle(302, 234, 12, CORAL) + tick(302, 234, INK)
      + txt(336, 239, "pass", 14, CORAL, weight=600)),
    g("fade", t_asked, rect(16, 174, 116, 42, "none", 10, CORAL, 3)),
    cap("the file cannot vouch for itself", t_truth, y=284),
)

# ---------- 13 old backup ----------
t_older, t_put, t_opens13, t_ver, t_keep13 = (
    T(13, "older backup", 0.4), T(13, "put it back", 3.0), T(13, "it opens", 4.5), T(13, "bind a version", 7.0),
    T(13, "keep the current", 9.0))


def vfile(x, y, name, b, color, ver_t):
    body = rect(x, y, 150, 66, P, 10, color) + txt(x + 75, y + 20, name, 14, LW, weight=600) + txt(x + 75, y + 38, "wallet 2", 13, MUT)
    body += tag(x + 8, y + 42, "tag", w=48)
    body += g("pop", ver_t, pill(x + 66, y + 43, 76, 22, f"version {b['version']}", MID, LIME, LW, 12))
    return body


figs["OldBackup"] = join(
    g("up", 0.2, vfile(8, 12, "old backup", OLD, LW, t_ver)),
    g("up", 0.4, vfile(202, 12, "new backup", NEW, LIME, t_ver + 0.2)),
    g("fade", t_put, mallory(34, 122, 13) + line("M84 82 V140 m-7 -8 l7 8 l7 -8", CORAL, 3)),
    g("up", t_put + 0.2, rect(62, 148, 236, 36, LW, 10) + txt(180, 171, "restore wallet 2", 14, G, weight=600)),
    g("out", t_ver - 0.2, g("pop", t_opens13, pill(96, 192, 168, 30, "old share opens", CORAL, CORAL, INK, 14))),
    g("up", t_keep13, pill(62, 232, 148, 30, "current: version 2", P, LIME, LW, 13) + lock(228, 247)),
    g("pop", t_keep13 + 1.0, pill(96, 192, 168, 30, "old file: FAIL", P, CORAL, CORAL, 14)),
    cap("keep it where Mallory cannot edit", t_keep13 + 1.6, y=286),
)

# ---------- 14 nonce twice ----------
t_same14, t_twice, t_comb, t_diff14, t_gcm, t_later = (
    T(14, "same key and nonce", 0.4), T(14, "same secret stream", 2.5), T(14, "Combining", 4.5), T(14, "messages differ", 6.5),
    T(14, "forge tags", 8.5), T(14, "A later part", 10.5))


def bar(y, label, stream_fill=MID, stream_ink=LW):
    return (rect(8, y, 70, 30, LW, 6) + txt(43, y + 20, label, 13, G, weight=600) + txt(92, y + 21, "XOR", 12, MUT)
            + rect(108, y, 118, 30, stream_fill, 6) + txt(167, y + 20, hx(B.keystream(3), 3), 13, stream_ink, code=True)
            + txt(240, y + 21, "=", 16, MUT) + rect(254, y, 98, 30, P, 6, LW) + txt(303, y + 20, "locked " + label[-1], 13, LW, weight=600))


figs["NonceTwice"] = join(
    g("up", t_same14, txt(180, 18, "key + nonce, used twice", 14, CORAL, weight=600) + bar(32, "msg A")),
    g("up", t_twice, bar(70, "msg B")),
    g("fade", t_twice + 0.5, rect(108, 32, 118, 30, "none", 6, CORAL, 3) + rect(108, 70, 118, 30, "none", 6, CORAL, 3)),
    g("up", t_comb, txt(180, 130, "locked A  XOR  locked B", 15, LW, weight=600)),
    drawn("M180 138 V156 m-6 -7 l6 7 l6 -7", t_comb + 0.6, LIME, 3),
    g("pop", t_diff14, pill(58, 162, 244, 36, "= msg A  XOR  msg B", P, CORAL, CORAL, 15)),
    g("fade", t_diff14 + 0.4, txt(180, 216, "the stream cancels out", 13, MUT)),
    g("up", t_gcm, rect(58, 228, 244, 32, CORAL, 8) + txt(180, 249, "GCM: tags can be forged", 14, INK, weight=600)),
    cap("a fresh nonce every time", t_later, y=286),
)


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
