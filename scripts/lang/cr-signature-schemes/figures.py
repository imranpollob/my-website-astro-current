"""Generate the cr-signature-schemes short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-signature-schemes/figures.py src/components/shorts/figures/cr-signature-schemes
Every number, byte and address comes from sims/ (the same functions sims/*.py assert on). Animation timings come
from the narration's word timings in public/shorts/cr-signature-schemes/audio/manifest.json;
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
SLUG = "cr-signature-schemes"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _toy as T  # noqa: E402
import _vectors as V  # noqa: E402
import _wallet as W  # noqa: E402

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


# ---------- checked values (from sims) ----------
J, AP, EC = T.joint(), T.apart(), T.ecdsa_joint()
assert T.schnorr_ok(J["s"], J["r"], J["key"], J["e"]) and not T.schnorr_ok(AP["s"], J["r"], J["key"], J["e"])
assert EC["sum"] != EC["real"]
assert J["sa"] == (T.A_NONCE + J["e"] * T.A_KEY) % T.N and J["sb"] == (T.B_NONCE + J["e"] * T.B_KEY) % T.N

E1, E2 = W.ecdsa_random(1), W.ecdsa_random(2)
D1 = W.ecdsa_derived()
ED = W.ed_sign()
assert E1 != E2 and W.ecdsa_ok(E1) and W.ecdsa_ok(E2) and D1 == W.ecdsa_derived() and ED == W.ed_sign()

SCH = W.schnorr_sign(bytes(32))
VRS = W.eth_sign()
ETH = W.eth_bytes(VRS)
TWIN = W.twin(VRS)
ADDR = W.eth_recover(VRS)
STRANGER = W.eth_recover(VRS, b"withdraw 9 coin to Bob")
_name, _sk, _pk, _msg, _sig = V.ED25519[1]                        # RFC 8032 section 7.1, TEST 2
_key = W.eddsa.import_private_key(bytes.fromhex(_sk))
ED_VEC = W.eddsa.new(_key, "rfc8032").sign(bytes.fromhex(_msg))
assert ED_VEC.hex() == _sig and ED_VEC == W.eddsa.new(_key, "rfc8032").sign(bytes.fromhex(_msg))
assert ADDR == W.eth_address() == W.eth_recover(TWIN) and STRANGER != ADDR
assert len(SCH) == 64 and len(ETH) == 65 and len(ED) == 64
ID1, ID2 = (W.keccak256(W.MESSAGE + W.eth_bytes(x))[:4].hex() for x in (VRS, TWIN))
assert ID1 != ID2

# the derived-nonce trap on the toy curve (sims/reuse.py)
R2B = T.add(J["ra"], T.mul(4))
E_2 = T.challenge(R2B, J["key"], T.MSG)
S_2 = T.schnorr_part(T.A_NONCE, E_2, T.A_KEY)
assert (J["sa"] - S_2) * pow(J["e"] - E_2, -1, T.N) % T.N == T.A_KEY and E_2 != J["e"]   # two answers leak the key


def hx(b, n=4):
    return b[:n].hex() + "…"


def short_addr(a):
    return a[:6] + "…" + a[-4:]


def pt(p):
    return f"({p[0]},{p[1]})"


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


def down(x, y1, y2, d, color=LIME, w=2.5):
    return drawn(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", d, color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def key_icon(x, y, color=LIME):
    """A small key; (x, y) is the centre of its ring."""
    return circle(x, y, 6, "none", color, 2.5) + line(f"M{x + 6:g} {y:g} H{x + 22:g} M{x + 17:g} {y:g} v6 M{x + 22:g} {y:g} v6", color, 2.5)


def join(*parts):
    return "\n".join(parts)


figs = {}


# ---------- three signing machines (cover and card 5) ----------
def machine(x, name, color):
    return (rect(x, 0, 108, 0, P) if False else "") + rect(x, 36, 108, 172, P, 12, color) + txt(x + 54, 58, name, 16, LW, weight=600)


COLS = (8, 126, 244)
NAMES = ("ECDSA", "Schnorr", "EdDSA")

cover_parts = [txt(180, 24, "same job: sign with a private key", 13, MUT)]
for i, (x, name) in enumerate(zip(COLS, NAMES)):
    inner = machine(x, name, LIME)
    inner += pill(x + 10, 70, 88, 26, "key", MID, MID, LW) + pill(x + 10, 102, 88, 26, "message", MID, MID, LW)
    nonce_fill = LIME
    inner += rect(x + 10, 134, 88, 30, "none", 8, nonce_fill, 2.5, True) + txt(x + 54, 154, "nonce ?", 14, nonce_fill, weight=600)
    inner += down(x + 54, 168, 182, 0.6 + i * 0.3)
    inner += txt(x + 54, 200, "signature", 13, LW, weight=600)
    cover_parts.append(g("up", 0.2 + i * 0.3, inner))
cover_parts.append(cap("why so many?", 1.6, y=252, fs=22))
figs["Cover"] = join(*cover_parts)

# ---------- 2 the puzzle ----------
t_sends, t_key, t_same, t_not, t_why = (
    At(2, "sends coins", 0.6), At(2, "private key", 3.0), At(2, "same each time", 5.0), At(2, "signing code", 6.5), At(2, "Why not", 9.0))
parts = [g("up", 0.2, rect(92, 16, 176, 62, P, 12, LW) + txt(180, 40, "exchange signer", 15, LW, weight=600))]
parts.append(g("pop", t_key, key_icon(136, 60) + txt(206, 65, "private key", 13, LIME, weight=600)))
for i, (x, chain) in enumerate(zip(COLS, ("Bitcoin", "Ethereum", "Solana"))):
    d = t_sends + i * 0.35
    parts.append(g("fade", d, drawn(f"M{180 + (i - 1) * 50} 82 L{x + 54} 138", d, LW, 2.5)))
    parts.append(g("up", d + 0.2, rect(x, 144, 108, 84, P, 12, MID) + txt(x + 54, 168, chain, 15, LW, weight=600)))
    scheme = ("ECDSA, Schnorr", "ECDSA", "EdDSA")[i]
    parts.append(g("pop", t_not + i * 0.3, rect(x + 4, 182, 100, 34, MID, 8, LIME) + txt(x + 54, 204, scheme, 12 if i == 0 else 14, LIME, weight=600)))
parts.append(g("pop", t_same, pill(108, 98, 144, 28, "same job", G, LIME, LIME, 14)))
parts.append(g("pop", t_why, txt(180, 270, "why not just one?", 20, CORAL, weight=600)))
figs["ThreeWays"] = join(*parts)

# ---------- 4 a signature names one signer ----------
t_signs, t_anyone, t_change, t_fail, t_tag = (
    At(4, "signs a message", 0.6), At(4, "Anyone with", 3.5), At(4, "Change one word", 6.0), At(4, "check fails", 7.0), At(4, "Part two's", 8.5))
figs["OneSigner"] = join(
    g("up", 0.2, person(30, 34, "Alice") + person(330, 34, "Bob")),
    g("up", t_signs, rect(84, 14, 192, 60, P, 10, LW) + txt(160, 40, "pay Bob", 15, LW, "end", weight=600)),
    swap(t_change, txt(166, 40, "1", 16, LW, "start", True, 600), g("pop", t_change + 0.25, rect(163, 24, 18, 22, CORAL, 4) + txt(172, 41, "9", 16, INK, code=True, weight=600))),
    g("pop", t_signs + 0.5, rect(118, 48, 124, 20, LIME, 10) + txt(180, 63, "signed by Alice", 12, G, weight=600)),
    g("pop", t_change, txt(236, 40, "edited", 13, CORAL, weight=600)),
    g("up", t_anyone, rect(58, 96, 244, 36, P, 8, LIME) + txt(166, 119, "check with public key", 14, LW, weight=600)),
    down(180, 76, 94, t_anyone - 0.2),
    g("fade", t_anyone + 0.3, swap(t_fail, tick(282, 114), g("pop", t_fail + 0.2, cross(282, 114)))),
    g("fade", t_tag, line("M8 148 H352", MID, 2, True)),
    g("up", t_tag, rect(8, 162, 166, 90, P, 10, MID) + txt(91, 182, "shared-secret tag", 13, MUT, weight=600)
      + txt(91, 210, "Alice or Bob", 15, LW, weight=600) + txt(91, 232, "could make it", 13, MUT)),
    g("up", t_tag + 0.8, rect(186, 162, 166, 90, P, 10, LIME) + txt(269, 182, "signature", 13, LIME, weight=600)
      + txt(269, 210, "only Alice", 15, LW, weight=600) + txt(269, 232, "could make it", 13, MUT)),
    cap("anyone checks, one can sign", t_tag + 1.6, y=282),
)

# ---------- 5 the three machines, where the nonce comes from ----------
t_all, t_nonce, t_leak, t_where = (
    At(5, "All three", 0.4), At(5, "a secret number", 3.0), At(5, "Leak it", 5.0), At(5, "Where it comes", 8.0))
sources = (("fresh random", "(or derived)"), ("key, message", "+ fresh random"), ("key and", "message only"))
parts = [txt(180, 22, "three signing machines", 13, MUT)]
for i, (x, name) in enumerate(zip(COLS, NAMES)):
    parts.append(g("up", t_all + i * 0.3, machine(x, name, LW) + pill(x + 10, 70, 88, 24, "key", MID, MID, LW)
                   + pill(x + 10, 98, 88, 24, "message", MID, MID, LW) + down(x + 54, 182, 192, t_all + i * 0.3 + 0.4)
                   + txt(x + 54, 204, "signature", 13, LW, weight=600)))
    parts.append(g("pop", t_nonce + i * 0.2, rect(x + 6, 130, 96, 48, G, 8, LIME)))
    parts.append(swap(t_where + i * 0.45, g("fade", t_nonce + i * 0.2, txt(x + 54, 159, "nonce", 15, LIME, weight=600)),
                      txt(x + 54, 150, sources[i][0], 12, LIME, weight=600) + txt(x + 54, 168, sources[i][1], 12, LIME, weight=600)))
parts.append(g("pop", t_leak, pill(56, 222, 248, 32, "leaked or repeated: key at risk", CORAL, CORAL, INK, 13)))
parts.append(cap("first difference: the nonce", t_where + 1.6, y=282))
figs["ThreeMachines"] = join(*parts)

# ---------- 6 ECDSA: fresh each time ----------
t_draw, t_diff, t_both, t_det, t_same6 = (
    At(6, "Draw the nonce", 2.5), At(6, "signs differently", 5.0), At(6, "Both signatures", 7.0),
    At(6, "Deterministic ECDSA", 8.5), At(6, "always signs", 12.0))


def sigrow(y, n, sig, color=LW):
    return (rect(16, y, 290, 30, P, 8, color) + txt(28, y + 20, f"signature {n}", 13, MUT, "start")
            + txt(204, y + 20, f"r {hx(sig)}", 13, color, code=True))


figs["EcdsaFresh"] = join(
    g("up", 0.3, txt(180, 20, "same key, same message, twice", 14, LW, weight=600)),
    g("fade", t_draw, txt(16, 48, "random nonce", 13, CORAL, "start", weight=600)),
    g("up", t_draw + 0.3, sigrow(56, 1, E1)),
    g("up", t_diff, sigrow(92, 2, E2)),
    g("pop", t_both, tick(330, 71)), g("pop", t_both + 0.3, tick(330, 107)),
    g("fade", t_det, line("M8 140 H352", MID, 2, True) + txt(16, 162, "nonce from key and message", 13, LIME, "start", weight=600)),
    g("up", t_det + 0.6, sigrow(170, 1, D1, LIME)),
    g("up", t_det + 1.0, sigrow(206, 2, D1, LIME)),
    g("pop", t_same6, pill(120, 244, 120, 28, "identical", LIME, LIME, G, 14) + tick(330, 221) + tick(330, 185)),
)

# ---------- 7 EdDSA: derived ----------
t_hash, t_split, t_half, t_same7, t_bad, t_make = (
    At(7, "hashes the private key", 0.6), At(7, "splits the result", 2.5), At(7, "One half", 4.0),
    At(7, "same message always", 7.0), At(7, "bad random", 10.0), At(7, "Making the key", 13.0))
figs["EddsaDerived"] = join(
    g("up", 0.2, pill(16, 10, 112, 30, "private key", P, LIME, LW)),
    drawn("M130 25 H160 m-8 -6 l8 6 l-8 6", t_hash, LIME),
    g("up", t_hash + 0.3, pill(164, 10, 70, 30, "hash", MID, LIME, LIME)),
    down(199, 42, 58, t_split - 0.3),
    g("up", t_split, pill(78, 62, 118, 30, "secret half", P, LW, LW) + pill(202, 62, 118, 30, "nonce half", P, CORAL, LW)),
    g("up", t_half, pill(202, 112, 118, 30, "message", MID, LW, LW) + txt(190, 133, "+", 20, LW, weight=600)
      + pill(78, 112, 100, 30, "nonce half", P, CORAL, LW)),
    down(199, 146, 162, t_half + 0.5),
    g("pop", t_half + 0.9, pill(156, 166, 86, 30, "nonce", G, LIME, LIME, 14)),
    g("up", t_same7, txt(80, 219, "RFC 8032 test, twice:", 13, MUT, "middle")
      + pill(160, 204, 186, 24, hx(ED_VEC, 6), P, LIME, LW, 13, True)),
    g("up", t_same7 + 0.6, pill(160, 232, 186, 24, hx(ED_VEC, 6), P, LIME, LW, 13, True) + txt(132, 249, "same", 13, LIME, weight=600)),
    g("pop", t_bad, rect(12, 62, 50, 80, P, 10, CORAL) + txt(37, 90, "dice", 13, MUT) + cross(37, 116, 12)),
    cap("the key itself still needs randomness", t_make, y=286, color=CORAL, fs=14),
)

# ---------- 8 Schnorr: one line ----------
k, e, d = T.A_NONCE, AP["ea"], T.A_KEY
s_one = AP["sa"]
assert (k + e * d) % T.N == s_one and e == T.challenge(J["ra"], J["pa"], T.MSG)
t_pick, t_hsh, t_plus, t_div, t_ed = (
    At(8, "picks a nonce", 0.6), At(8, "A hash of", 3.5), At(8, "the nonce, plus", 7.0), At(8, "divides", 11.0), At(8, "EdDSA", 13.0))
figs["SchnorrLine"] = join(
    g("up", t_pick, pill(8, 12, 108, 30, f"nonce k = {k}", P, LIME, LW) + drawn("M118 27 H142 m-7 -6 l7 6 l-7 6", t_pick + 0.3, LIME)
      + pill(146, 12, 140, 30, f"point R {pt(J['ra'])}", P, LW, LW)),
    g("up", t_hsh, rect(8, 56, 344, 40, P, 10, MID) + txt(180, 82, "e = hash(R, public key, message)", 14, LW, code=True)),
    g("up", t_plus, rect(8, 108, 344, 84, P, 12, LIME) + txt(24, 130, "Schnorr, toy numbers", 12, MUT, "start")
      + txt(180, 158, "s = k + e · d", 22, LIME, code=True, weight=600)
      + txt(180, 182, f"{s_one} = {k} + {e} · {d}   (mod {T.N})", 14, LW, code=True)),
    g("up", t_div, rect(8, 202, 344, 46, P, 12, LW) + txt(24, 230, "ECDSA", 13, MUT, "start")
      + txt(218, 232, "s = k⁻¹ · (z + r · d)", 17, LW, code=True, weight=600)),
    g("fade", t_div + 0.8, txt(180, 268, "it divides by the nonce", 13, LW, weight=600)),
    cap("EdDSA has the Schnorr shape too", t_ed, y=290, fs=14),
)

# ---------- 9 signing together ----------
t_first, t_add, t_one, t_half, t_sum, t_chk = (
    At(9, "nonce point", 1.5), At(9, "add the two", 3.5), At(9, "one challenge", 5.5), At(9, "computes a half", 8.0),
    At(9, "Add the halves", 10.5), At(9, "checks out", 12.0))


def side(x, name, key, pub, npt):
    return txt(x + 70, 18, f"{name}: key {key}", 14, LW, weight=600)


figs["SigningTogether"] = join(
    g("up", 0.2, side(0, "Alice", T.A_KEY, J["pa"], J["ra"]) + side(220, "Bob", T.B_KEY, J["pb"], J["rb"])),
    g("up", t_first, pill(8, 30, 128, 28, f"point {pt(J['ra'])}", P, LW, LW) + pill(224, 30, 128, 28, f"point {pt(J['rb'])}", P, LW, LW)),
    drawn("M72 60 L140 78 M288 60 L220 78", t_add - 0.2, LIME, 2),
    g("pop", t_add, pill(116, 76, 128, 30, f"R = {pt(J['r'])}", MID, LIME, LW, 14)),
    g("pop", t_one, pill(126, 118, 108, 30, f"e = {J['e']}", G, LIME, LIME, 15)),
    drawn("M126 134 H72 V152 m-5 -6 l5 6 l5 -6 M234 134 H288 V152 m-5 -6 l5 6 l5 -6", t_one + 0.5, LIME, 2),
    g("up", t_half, pill(8, 156, 164, 30, f"{T.A_NONCE} + {J['e']}·{T.A_KEY} → {J['sa']}", P, LW, LW, 13, True)
      + pill(188, 156, 164, 30, f"{T.B_NONCE} + {J['e']}·{T.B_KEY} → {J['sb']}", P, LW, LW, 13, True)),
    drawn("M90 188 L150 202 M270 188 L210 202", t_sum - 0.2, LIME, 2),
    g("pop", t_sum, pill(84, 204, 192, 32, f"{J['sa']} + {J['sb']} → {J['s']}", G, LIME, LIME, 15, True)),
    g("up", t_chk, rect(8, 244, 344, 28, LIME, 8) + txt(180, 263, f"valid for both keys added {pt(J['key'])}", 13, G, weight=600)),
    g("fade", t_chk + 0.4, txt(180, 291, f"toy curve: counting wraps at {T.N}", 12, MUT)),
)

# ---------- 10 finished signatures do not add ----------
t_sep, t_own, t_dif, t_nope, t_agree, t_rogue = (
    At(10, "sign separately", 0.6), At(10, "its own nonce point", 2.5), At(10, "challenges differ", 4.5),
    At(10, "does not check", 6.0), At(10, "agree on one", 8.5), At(10, "rogue keys", 11.0))


def finished(x, name, ch, s, t_ch):
    return (rect(x, 14, 160, 92, P, 12, LW) + txt(x + 80, 36, f"{name}'s signature", 14, LW, weight=600)
            + txt(x + 80, 92, f"s = {s}", 18, LW, code=True, weight=600)
            + g("pop", t_ch, pill(x + 38, 46, 84, 26, f"e = {ch}", MID, CORAL, LW)))


figs["FinishedSums"] = join(
    g("up", t_sep, finished(8, "Alice", AP["ea"], AP["sa"], t_own)),
    g("up", t_sep + 0.4, finished(192, "Bob", AP["eb"], AP["sb"], t_own + 0.3)),
    g("pop", t_dif, txt(180, 62, "≠", 26, CORAL, weight=600)),
    g("up", t_nope, txt(180, 134, f"add anyway (toy curve, wraps at {T.N})", 13, MUT) + pill(84, 144, 192, 32, f"{AP['sa']} + {AP['sb']} → {AP['s']}", P, LW, LW, 15, True)),
    g("pop", t_nope + 0.5, rect(58, 186, 244, 32, CORAL, 8) + txt(180, 207, "check fails", 15, INK, weight=600)),
    g("up", t_agree, rect(8, 228, 344, 30, P, 8, LIME) + txt(180, 248, f"together, one e: {J['sa']} + {J['sb']} → {J['s']}  ✓", 14, LIME, weight=600)),
    cap("real schemes also block rogue keys", t_rogue, y=286, color=MUT, fs=13),
)

# ---------- 11 ECDSA resists ----------
t_try, t_divs, t_noadd, t_split11, t_heavy = (
    At(11, "Try the same", 0.4), At(11, "divides by", 2.5), At(11, "do not add", 4.5), At(11, "still be split", 7.0), At(11, "heavier", 9.0))
figs["EcdsaResists"] = join(
    g("up", t_try, rect(8, 10, 344, 34, P, 8, MID) + txt(180, 33, "s = k⁻¹ · (z + r · d)", 16, LW, code=True, weight=600)),
    g("up", t_divs, txt(90, 66, f"Alice divides by {T.A_NONCE}", 13, MUT) + pill(30, 74, 120, 30, f"half {EC['sa']}", P, CORAL, LW, 14)
      + txt(270, 66, f"Bob divides by {T.B_NONCE}", 13, MUT) + pill(210, 74, 120, 30, f"half {EC['sb']}", P, CORAL, LW, 14)),
    g("up", t_noadd, pill(30, 122, 300, 32, f"added: {EC['sa']} + {EC['sb']} → {EC['sum']}", P, LW, LW, 15)),
    g("up", t_noadd + 0.6, pill(30, 162, 300, 32, f"needed, dividing by {T.A_NONCE} + {T.B_NONCE}: {EC['real']}", P, LIME, LW, 13)),
    g("pop", t_noadd + 1.1, cross(340, 138, 8)),
    g("up", t_split11, rect(30, 208, 300, 48, P, 10, LIME) + txt(180, 228, "split ECDSA is possible", 14, LIME, weight=600)),
    g("fade", t_heavy, txt(180, 247, "with a much heavier protocol", 13, MUT)),
    cap(f"toy curve: counting wraps at {T.N}", t_heavy + 0.8, y=284, color=MUT, fs=12),
)

# ---------- 12 Taproot ----------
t_since, t_coop, t_two, t_looks, t_custody = (
    At(12, "Since the Taproot", 0.4), At(12, "Signers who", 3.0), At(12, "two of three", 6.0), At(12, "looks like", 8.0), At(12, "Blockchain short", 10.0))
parts = [g("up", t_since, pill(92, 8, 176, 28, "Taproot: Schnorr too", P, LIME, LIME))]
for i, x in enumerate((30, 140, 250)):
    parts.append(g("up", t_since + 0.3 + i * 0.2, rect(x, 48, 80, 44, P, 10, LW) + key_icon(x + 17, 63, LW) + txt(x + 40, 86, f"key {i + 1}", 13, MUT)))
parts.append(g("fade", t_coop, rect(30, 48, 80, 44, "none", 10, LIME, 3.5) + rect(140, 48, 80, 44, "none", 10, LIME, 3.5)))
parts.append(drawn("M70 94 L150 128 M180 94 L170 128", t_coop + 0.4, LIME, 2.5))
parts.append(g("pop", t_coop + 1.0, rect(90, 130, 180, 34, LIME, 8) + txt(180, 152, f"one signature, {len(SCH)} bytes", 13, G, weight=600)))
parts.append(g("pop", t_two, pill(276, 116, 76, 26, "2 of 3", G, LIME, LIME)))
parts.append(g("up", t_looks, rect(8, 176, 344, 36, P, 10, LIME) + txt(96, 199, "on chain:", 13, MUT) + txt(214, 199, "1 key, 1 signature", 14, LW, weight=600)))
parts.append(g("up", t_custody, rect(8, 222, 344, 36, P, 10, MID) + txt(80, 245, "multisig:", 13, MUT) + txt(222, 245, "every signature shown", 14, MUT, weight=600)))
parts.append(cap("a group can look like one signer", t_custody + 0.9, y=286, fs=14))
figs["TaprootOne"] = join(*parts)

# ---------- 13 recovery ----------
t_nof, t_back, t_pub, t_addr, t_bit, t_chg, t_str = (
    At(13, "no sender", 1.5), At(13, "runs it backwards", 3.5), At(13, "Out comes", 6.0), At(13, "gives the address", 7.0),
    At(13, "One extra", 8.5), At(13, "Change the message", 11.0), At(13, "a stranger", 12.5))
figs["RecoverSender"] = join(
    g("up", 0.2, rect(8, 10, 344, 76, P, 12, LW) + txt(24, 31, "transaction", 12, MUT, "start")
      + pill(20, 42, 104, 32, "to, value", MID, MID, LW) + pill(132, 42, 120, 32, "r, s, v", MID, LIME, LIME)),
    g("pop", t_nof, rect(260, 42, 80, 32, "none", 8, CORAL, 2, True) + txt(300, 63, "from", 14, CORAL, weight=600) + line("M266 68 L334 48", CORAL, 2.5)),
    g("pop", t_bit, rect(132, 40, 120, 36, "none", 9, LIME, 3.5) + txt(192, 97, "v: picks the right key", 12, LIME, weight=600)),
    g("up", t_back, pill(8, 108, 156, 32, "signature + hash", P, LIME, LW) + drawn("M168 124 H194 m-8 -6 l8 6 l-8 6", t_back + 0.4, LIME)),
    g("up", t_pub, pill(198, 108, 154, 32, "public key", P, LW, LW)),
    down(275, 144, 166, t_addr - 0.3),
    g("up", t_addr, txt(130, 189, f"hash, last {len(bytes.fromhex(ADDR[2:]))} bytes", 13, MUT) + pill(206, 170, 146, 30, short_addr(ADDR), LIME, LIME, G, 14, True)),
    g("up", t_chg, line("M8 214 H352", MID, 2, True) + pill(8, 228, 170, 32, "changed message", P, CORAL, CORAL)
      + drawn("M182 244 H202 m-8 -6 l8 6 l-8 6", t_chg + 0.4, CORAL)),
    g("pop", t_str, pill(206, 229, 146, 30, short_addr(STRANGER), CORAL, CORAL, INK, 14, True)),
    cap("no public key sent: it is worked out", t_str + 0.8, y=286, fs=14),
)

# ---------- 14 three routes ----------
t_req, t_btc, t_eth, t_sol, t_three = (
    At(14, "A withdrawal", 0.3), At(14, "For a Bitcoin", 2.5), At(14, "For Ethereum", 6.0), At(14, "For Solana", 9.5), At(14, "Each chain accepts", 19.0))
parts = [g("drop", 0.3, pill(100, 6, 160, 30, "send 1 coin to Bob", LW, LW, G, 14)),
         g("up", 0.6, pill(120, 48, 120, 30, "signer", P, LIME, LW, 14))]


def route(y, chain, scheme, blocks, total, d):
    out = drawn(f"M120 63 H18 V{y + 24} H28 m-8 -6 l8 6 l-8 6", d - 0.1, LIME, 2)
    body = rect(34, y, 318, 48, P, 10, LW) + txt(44, y + 20, chain, 14, LW, "start", weight=600) + txt(44, y + 39, scheme, 13, LIME, "start")
    x = 146
    for label, w in blocks:
        body += rect(x, y + 10, w, 28, MID, 5) + txt(x + w / 2, y + 29, label, 13, LW, code=True)
        x += w + 3
    body += txt(344, y + 29, f"{total} B", 14, LIME, "end", weight=600)
    return out + g("up", d + 0.3, body)


parts.append(route(96, "Bitcoin", "Schnorr", ((f"R {len(SCH) // 2}", 50), (f"s {len(SCH) // 2}", 50)), len(SCH), t_btc))
parts.append(route(150, "Ethereum", "ECDSA", ((f"r {len(ETH[:32])}", 50), (f"s {len(ETH[32:64])}", 50), ("v", 22)), len(ETH), t_eth))
parts.append(route(204, "Solana", "Ed25519", ((f"R {len(ED) // 2}", 50), (f"S {len(ED) // 2}", 50)), len(ED), t_sol))
parts.append(cap("each chain accepts only its own kinds", t_three, y=280, fs=14))
figs["ThreeRoutes"] = join(*parts)

# ---------- 15 the twin ----------
t_flip, t_both, t_hash15, t_miss, t_now, t_never = (
    At(15, "turn it into", 2.0), At(15, "same signer", 4.0), At(15, "change your transaction's hash", 6.0),
    At(15, "would miss", 8.0), At(15, "Ethereum transactions", 10.0), At(15, "Never use", 13.0))


def sigcard(x, name, s, v, color):
    return (rect(x, 10, 160, 92, P, 12, color) + txt(x + 80, 31, name, 14, LW, weight=600)
            + txt(x + 80, 51, f"r {hx(VRS[1].to_bytes(32, 'big'))}", 13, MUT, code=True)
            + txt(x + 80, 71, f"s {hx(s.to_bytes(32, 'big'))}", 13, color, code=True)
            + txt(x + 80, 91, f"v {v}", 13, color, code=True))


figs["TwinName"] = join(
    g("up", 0.3, sigcard(8, "signature", VRS[2], VRS[0], LW)),
    drawn("M170 56 H190 m-7 -6 l7 6 l-7 6", t_flip - 0.2, CORAL),
    g("up", t_flip, sigcard(192, "the twin", TWIN[2], TWIN[0], CORAL)),
    g("fade", t_flip + 0.7, txt(272, 120, "made without the key", 12, CORAL, weight=600)),
    g("up", t_both, txt(92, 146, "both recover", 13, MUT) + pill(146, 130, 156, 28, short_addr(ADDR), LIME, LIME, G, 13, True) + tick(326, 144)),
    g("up", t_hash15, txt(56, 183, "toy tx id", 13, MUT) + pill(104, 168, 110, 28, ID1, P, LW, LW, 13, True)
      + txt(230, 187, "≠", 20, CORAL, weight=600) + pill(248, 168, 104, 28, ID2, P, CORAL, CORAL, 13, True)),
    g("pop", t_miss, pill(92, 204, 176, 26, "waiting on the old id", CORAL, CORAL, INK)),
    g("up", t_now, rect(8, 236, 344, 28, P, 8, LIME) + txt(180, 255, "Ethereum tx: rejected. Bitcoin: not relayed.", 12, LIME, weight=600)),
    cap("never use the bytes as an id", t_never, y=288, color=CORAL),
)

# ---------- 16 derived nonces in shared signing ----------
t_safe, t_several, t_derives, t_twice, t_chal, t_nonce16, t_zk, t_fresh = (
    At(16, "suits one signer", 0.6), At(16, "not several", 2.5), At(16, "Alice makes", 4.5), At(16, "asks twice", 7.0),
    At(16, "The challenge changes", 9.5), At(16, "nonce does not", 11.0), At(16, "what that leaks", 13.5), At(16, "fresh one", 16.0))


def session(x, n, e_, s_, d, de, dk, da):
    return g("up", d, rect(x, 74, 160, 108, P, 12, LW) + txt(x + 80, 94, f"Mallory's request {n}", 13, LW, weight=600)
             + g("pop", de, pill(x + 36, 102, 88, 24, f"e = {e_}", MID, LIME, LW))
             + g("pop", dk, pill(x + 36, 130, 88, 24, f"k = {T.A_NONCE}", G, CORAL, CORAL))
             + g("pop", da, txt(x + 80, 173, f"answer {s_}", 14, LW, code=True)))


figs["SharedDanger"] = join(
    g("up", t_safe, pill(20, 10, 150, 28, "one signer: fine", P, LIME, LIME)),
    g("up", t_several, pill(190, 10, 150, 28, "several: danger", P, CORAL, CORAL)),
    g("fade", t_derives, txt(180, 60, "Alice: k = from key and message", 13, MUT)),
    session(8, 1, J["e"], J["sa"], t_derives + 0.6, t_chal, t_nonce16, t_nonce16 + 0.5),
    session(192, 2, E_2, S_2, t_twice, t_chal + 0.2, t_nonce16 + 0.2, t_nonce16 + 0.7),
    g("pop", t_zk, rect(40, 194, 280, 32, CORAL, 8) + txt(180, 215, "one k, two challenges: key leaks", 14, INK, weight=600)),
    g("up", t_fresh, rect(40, 236, 280, 32, LIME, 8) + txt(180, 257, "fresh k every session", 15, G, weight=600)),
    g("fade", t_fresh + 0.6, txt(180, 290, f"toy curve: counting wraps at {T.N}", 12, MUT)),
)


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
