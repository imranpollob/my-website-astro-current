"""Generate the solidity-signatures short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-signatures/figures.py src/components/shorts/figures/solidity-signatures
Code shown on the cards is read from the checked contracts in src/ (the lines between the
[card] and [end] comments). Addresses, hashes and signatures are read from cmd/facts.out, the
output of the checked test run. Animation timings come from the narration's word timings in
public/shorts/solidity-signatures/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-signatures"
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


def T(card, phrase, fallback, nth=0):
    """Start time of the nth occurrence of phrase in a card's body (card 1 is the cover)."""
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
    hits = [i for i in range(start, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    if len(hits) <= nth:
        raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")
    return c["words"][hits[nth]][0]


# ---------- checked facts ----------
FACTS = open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n")


def fact(prefix):
    line = next(l for l in FACTS if l.startswith(prefix))
    return line.split()[-1]


def short(h):
    return h[:6] + "\u2026" + h[-4:]


ALICE = short(fact("signer"))
STRANGER = short(fact("9 ether ->"))
HASH1 = short(fact("hash1"))
HASH9 = short(fact("hash9"))
SIG_R = short(fact("r 0x"))
ZERO = short(fact("junk ->"))
S1 = short(fact("v 27"))
S2 = short(fact("v2 28"))
PACKED = fact("packed1")
assert fact("1 ether ->") == fact("signer") == fact("first ->") == fact("twin  ->")
assert fact("packed2") == PACKED and STRANGER != ALICE and PACKED == "0x616263"


# ---------- snippets ----------
def snippet(name):
    lines = open(os.path.join(HERE, "src", name + ".sol")).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == "// [card]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    out = [l[cut:] for l in part]
    assert len(out) <= 9 and all(20 + 7.8 * len(l) <= 348 for l in out), (name, [len(l) for l in out])
    return out


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t, dx, dy, inner):
    """inner waits at offset (dx, dy) from its place, then slides home at time t."""
    return g("move", t, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=13, fill=P, code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def solid(x, y, w, h, s, fill=LIME, ink=G, fs=13, code=False):
    return rect(x, y, w, h, fill, 8) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def drawn(d_path, t, color=LW, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def head(x, y, way, color=LW):
    d = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
             d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, t, color=LW):
    way = ("r" if x2 > x1 else "l") if abs(x2 - x1) > abs(y2 - y1) else ("d" if y2 > y1 else "u")
    return drawn(f"M{x1} {y1} L{x2} {y2}", t, color) + g("fade", t + 0.4, head(x2, y2, way, color))


def cross(x, y, r=7, color=CORAL, w=4):
    return (f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def tick(x, y, color=LIME, w=4):
    return f'<path d="M{x - 8} {y} l5 6 l11 -13" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def squiggle(x, y, t=None, color=G):
    d = f"M{x} {y} q6 -18 11 -2 t10 1 q7 9 13 -9 t9 6 q6 6 13 -3 l14 -2"
    if t is None:
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
    return drawn(d, t, color, 2.5)


def coin(cx, cy, r=14):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{LIME}"/>' + txt(cx, cy + 5, "1", 14, G, weight=700)


def person(cx, y, name, color=LW):
    return (f'<circle cx="{cx}" cy="{y + 12}" r="12" fill="{color}"/>'
            f'<path d="M{cx - 20} {y + 48} q0 -22 20 -22 t20 22 z" fill="{color}"/>'
            + txt(cx, y + 66, name, 14, color, weight=600))


def caption(s, t, color=LIME, y=286, fs=14):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


# ---------- code windows ----------
KW = {"function", "returns", "return", "external", "public", "view", "require", "address", "bytes32", "uint8",
      "uint256", "uint", "bool", "bytes", "mapping", "if"}


def colour_line(s, col=LW):
    parts = []
    for tok in re.findall(r'//.*|"[^"]*"|[A-Za-z_]\w*|\s+|.', s):
        c = MUT if tok.startswith(("//", '"')) else LIME if tok in KW else col
        if parts and (tok.isspace() or parts[-1][1] == c):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, c))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code_window(lines, y0=6, lh=20, hls=(), bad=(), d0=0.15):
    """hls: (line indexes, time in, time out or None, colour) highlights. CORAL is drawn as a wash."""
    h = len(lines) * lh + 30
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="24" cy="{y0 + 13}" r="3.5" fill="{CORAL}"/><circle cx="36" cy="{y0 + 13}" r="3.5" fill="{MUT}"/>'
           f'<circle cx="48" cy="{y0 + 13}" r="3.5" fill="{LIME}"/>']
    top = y0 + 24
    for idx, t_in, t_out, col in hls:
        wash = ' fill-opacity="0.4"' if col == CORAL else ""
        box = "".join(rect(12, top + i * lh, 336, lh, col, 4).replace("/>", wash + "/>") for i in idx)
        out.append(g("fade", t_in, box) if t_out is None else during(t_in, t_out, box))
    for i, l in enumerate(lines):
        lead = len(l) - len(l.lstrip())
        ink = CORAL if i in bad else LW
        out.append(f'<text class="code" x="{20 + 7.8 * lead:g}" y="{top + i * lh + lh - 6}" font-size="13">'
                   f'{colour_line(l.lstrip(), ink)}</text>')
    return "".join(out)


# ---------- the figures ----------
def cover():
    paper = (rect(16, 40, 178, 130, "#fff", 10) + txt(105, 70, "Note", 15, G, weight=700)
             + txt(105, 98, "pay Bob 1 ETH", 15, G, code=True, weight=600)
             + squiggle(60, 140) + f'<path d="M36 152 H174" stroke="{G}" stroke-width="1.5"/>')
    box = (rect(232, 60, 112, 90, P, 12, LW) + txt(288, 88, "contract", 14, LW, weight=600)
           + txt(288, 114, "recover", 13, LIME, code=True, weight=600) + txt(288, 134, "signer", 13, MUT, code=True))
    return "\n".join([
        g("up", 0.15, paper),
        g("fade", 0.5, box),
        arrow(198, 105, 228, 105, 0.7),
        arrow(288, 154, 288, 188, 1.1),
        g("pop", 1.5, solid(196, 196, 148, 34, ALICE, code=True) + txt(270, 250, "it is Alice", 14, LIME, weight=600)),
        g("pop", 1.9, f'<circle cx="80" cy="220" r="30" fill="{LIME}"/>' + tick(80, 220, G, 7)),
        g("fade", 2.1, txt(180, 280, "Signed, then carried by anyone", 14, MUT)),
    ])


def carried_note():
    c = 2
    t_sign, t_pay = T(c, "Alice signs", 0.3), T(c, "pay Bob", 1.2)
    t_no, t_carry = T(c, "no transaction", 2.8), T(c, "Bob carries", 4.0)
    t_con, t_chk, t_cheque = T(c, "contract", 5.0), T(c, "checks", 6.2), T(c, "cheque", 7.8)
    paper = (rect(232, 130, 116, 70, "#fff", 8) + txt(290, 150, "pay Bob", 13, G, code=True, weight=600)
             + txt(290, 166, "1 ETH", 13, G, code=True, weight=600))
    return "\n".join([
        g("up", 0.1, person(52, 26, "Alice")),
        g("fade", t_carry - 0.2, person(180, 26, "Bob", MUT)),
        g("fade", t_con, rect(262, 24, 86, 72, P, 10, LW) + txt(305, 56, "contract", 13, LW, weight=600)
          + txt(305, 76, "vault", 13, MUT)),
        g("fade", t_sign, move(t_carry + 0.1, -220, 0, paper + g("fade", t_sign + 0.2, squiggle(256, 193, t_sign + 0.2)))),
        g("fade", t_no, rect(8, 214, 154, 32, P, 8, CORAL) + cross(28, 230, 6) + txt(96, 235, "no transaction", 13, CORAL, weight=600)),
        arrow(206, 56, 256, 56, t_con + 0.2, MUT),
        g("pop", t_chk, f'<circle cx="334" cy="114" r="14" fill="{LIME}"/>' + tick(334, 114, G, 4)),
        caption("Like a signed cheque", t_cheque, y=280),
    ])


def hash_recover():
    c = 3
    lines = snippet("Checker")
    t_hash, t_rec = T(c, "hashes", 0.8), T(c, "recover function", 3.0)
    t_fp, t_sig = T(c, "fingerprint", 2.0), T(c, "signature", 4.4)
    t_addr, t_if, t_exact = T(c, "address", 5.6), T(c, "If", 6.6), T(c, "exact", 8.5)
    return "\n".join([
        code_window(lines, 4, 20, hls=[((0,), t_hash, t_rec, MID), ((1,), t_rec, t_if, MID), ((2,), t_if, None, MID)]),
        g("fade", 0.3, pill(8, 104, 146, 34, "pay Bob 1 ETH", LW)),
        arrow(158, 121, 196, 121, t_hash),
        g("fade", t_hash, txt(177, 112, "hash", 12, MUT)),
        g("pop", t_fp, pill(200, 104, 152, 34, HASH1, LIME) + txt(264, 160, "fingerprint", 12, MUT, "end")),
        g("up", t_sig, pill(8, 174, 146, 34, "sig " + SIG_R, LW) + txt(81, 226, "signature", 12, MUT)),
        arrow(276, 142, 276, 170, t_sig + 0.2),
        arrow(158, 191, 196, 191, t_sig + 0.2),
        g("pop", t_rec, solid(200, 174, 152, 34, "recover", code=True)),
        arrow(276, 212, 276, 236, t_addr - 0.3),
        g("pop", t_addr, pill(200, 240, 152, 34, ALICE, LIME)),
        g("pop", t_if + 0.3, txt(276, 291, "it is Alice", 14, LIME, weight=700)),
        g("pop", t_exact, f'<circle cx="172" cy="256" r="15" fill="{LIME}"/>' + tick(172, 256, G, 4)),
    ])


def stranger():
    c = 4
    t_nine, t_keep = T(c, "nine", 0.8), T(c, "keep", 2.0)
    t_ret, t_str = T(c, "returns", 3.2), T(c, "stranger's", 4.2)
    t_nofail, t_cmp = T(c, "Nothing fails", 5.0), T(c, "Only the comparison", 6.4)

    def row(y, msg, h, addr, ok, t1, t2, t3):
        col = LIME if ok else CORAL
        return "\n".join([
            g("fade", t1, pill(8, y, 74, 34, msg, LW)),
            arrow(86, y + 17, 104, y + 17, t2),
            g("pop", t2, pill(108, y, 100, 34, h, LW)),
            arrow(212, y + 17, 230, y + 17, t3),
            g("pop", t3, pill(234, y, 118, 34, addr, col, col)),
        ])

    return "\n".join([
        g("fade", 0.2, txt(45, 66, "note", 12) + txt(158, 66, "fingerprint", 12) + txt(293, 66, "recovered", 12)),
        g("up", 0.3, pill(90, 14, 180, 32, "same signature", LIME, LW, 14, P, False)),
        g("fade", t_keep, rect(86, 10, 188, 40, "none", 10, LIME, 3)),
        row(76, "1 ETH", HASH1, ALICE, True, 0.3, 0.6, 0.9),
        g("fade", 1.2, txt(293, 128, "Alice", 13, LIME, weight=600)),
        row(146, "9 ETH", HASH9, STRANGER, False, t_nine, t_keep + 0.3, t_ret),
        g("pop", t_str, txt(293, 198, "a stranger", 13, CORAL, weight=600)),
        g("up", t_nofail, txt(100, 222, "no error, no revert", 13, MUT)),
        g("up", t_cmp, rect(24, 236, 312, 42, P, 8, CORAL)
          + txt(180, 262, "require(who == signer)", 14, LW, code=True, weight=600)),
        g("pop", t_cmp + 0.7, cross(320, 257, 7)),
    ])


def zero_signer():
    c = 5
    t_junk, t_zero = T(c, "junk", 0.5), T(c, "zero address", 1.5)
    t_stop, t_never = T(c, "without stopping", 2.8), T(c, "never set", 4.5)
    t_too, t_match = T(c, "zero too", 5.6), T(c, "matches", 6.8)
    t_in, t_rej = T(c, "gets in", 7.6), T(c, "reject", 8.8)
    lines = snippet("Gate")
    return "\n".join([
        code_window(lines, 4, 19, hls=[((5,), t_junk, t_never, MID), ((0,), t_never, t_match, MID), ((6,), t_match, None, MID)]),
        g("fade", t_junk, txt(82, 200, "who: junk sig", 13, MUT)),
        g("pop", t_zero, pill(14, 208, 136, 36, ZERO, CORAL, CORAL, 14)),
        g("fade", t_stop, txt(82, 262, "no revert", 12, MUT)),
        g("fade", t_never, txt(278, 200, "signer: never set", 13, MUT)),
        g("pop", t_too, pill(210, 208, 136, 36, ZERO, CORAL, CORAL, 14)),
        g("pop", t_match, txt(180, 233, "==", 20, CORAL, code=True, weight=700)),
        g("pop", t_in, solid(130, 248, 100, 28, "true: in!", CORAL, INK, 14)),
        caption("Fix: reject address zero", t_rej, y=292, fs=13),
    ])


def vault_footer(t_coins, bob_note=None):
    """The vault on the left with three coin places, Bob on the right. t_coins: when each coin leaves (None: stays)."""
    out = [rect(8, 224, 150, 66, P, 10, LW), txt(83, 241, "Alice's vault", 13, LW, weight=600),
           rect(202, 224, 150, 66, P, 10, MID), txt(277, 241, "Bob", 13, MUT, weight=600)]
    xs = (40, 83, 126)
    for i, (x, t) in enumerate(zip(xs, t_coins)):
        dest = 234 + 43 * i
        out.append(coin(x, 266) if t is None else move(t, x - dest, 0, coin(dest, 266)))
    return "".join(out)


def naive_vault():
    c = 6
    lines = snippet("NaiveVault")
    t_bel, t_hash = T(c, "belongs to Alice", 0.3), T(c, "hashes", 2.0)
    t_rec, t_pay = T(c, "recovers", 4.0), T(c, "pays", 5.0)
    t_claim, t_again = T(c, "claims", 6.5), T(c, "very same note", 8.5)
    return "\n".join([
        code_window(lines, 4, 20, hls=[((2, 3, 4), t_hash, t_rec, MID), ((5,), t_rec, t_pay, MID),
                                       ((6, 7), t_pay, t_again, MID), ((0, 1), t_again, None, MID)]),
        g("fade", 0.3, vault_footer((t_claim, None, None))),
        g("pop", t_again, solid(160, 251, 40, 30, "?", CORAL, INK, 20)),
    ])


def pay_again():
    c = 8
    lines = snippet("NaiveVault")
    t_send = T(c, "Bob sends", 0.6)
    t_rec, t_pays = T(c, "recovers Alice", 2.0), T(c, "pays", 3.2)
    t_nothing = T(c, "Nothing", 4.0)
    t_send2, t_pays2 = T(c, "same note", 5.6), T(c, "pays again", 6.8)
    t_third, t_empty, t_replay = T(c, "third time", 8.0), T(c, "empty", 9.4), T(c, "replay", 10.4)
    hls = [((0, 1), t_send, t_rec, MID), ((5, 6), t_rec, t_pays, MID), ((7,), t_pays, t_nothing, MID),
           ((0, 1), t_send2, t_pays2, MID), ((7,), t_pays2, t_third, MID),
           ((5, 6, 7), t_third, None, MID)]
    return "\n".join([
        code_window(lines, 4, 20, hls=hls),
        vault_footer((t_pays + 0.1, t_pays2 + 0.2, t_third + 0.5)),
        during(t_nothing, t_send2, solid(196, 180, 140, 28, "nothing saved", CORAL, INK)),
        g("pop", t_empty, txt(83, 271, "empty", 14, CORAL, weight=700)),
        g("pop", t_replay, solid(228, 180, 96, 28, "replay!", CORAL, INK, 15)),
    ])


def nonce_deadline():
    c = 9
    t_nonce, t_count = T(c, "nonce", 1.0), T(c, "counts", 2.0)
    t_sec, t_next, t_nomatch = T(c, "second time", 3.8), T(c, "next number", 5.0), T(c, "no longer matches", 6.5)
    t_dead, t_exp = T(c, "deadline", 8.0), T(c, "expires", 10.0)
    note = (rect(206, 14, 136, 70, "#fff", 8) + txt(274, 38, "Alice's note", 13, G, weight=700)
            + txt(274, 66, "nonce 0", 15, G, code=True, weight=600))
    counter = rect(18, 14, 136, 70, P, 10, LW) + txt(86, 36, "contract counter", 12, MUT)
    zero = g("out", t_count, txt(86, 70, "0", 28, LW, code=True, weight=700))
    one = g("pop", t_count + 0.1, txt(86, 70, "1", 28, LIME, code=True, weight=700))
    return "\n".join([
        counter + zero + one,
        g("fade", t_nonce, note),
        g("up", t_count - 0.3, rect(18, 100, 324, 36, P, 8, LIME) + txt(32, 123, "1st: hashes with 0", 13, LW, "start")
          + txt(306, 123, "paid", 13, LIME, "end", weight=700) + tick(326, 118)),
        g("up", t_next, rect(18, 144, 324, 36, P, 8, CORAL) + txt(32, 167, "2nd: hashes with 1", 13, LW, "start")),
        g("pop", t_nomatch, txt(306, 167, "bad sig", 13, CORAL, "end", code=True, weight=700) + cross(326, 162, 6)),
        g("fade", t_dead, f'<path d="M24 236 H336" stroke="{MID}" stroke-width="5" stroke-linecap="round"/>'
          f'<path d="M238 218 V254" stroke="{LW}" stroke-width="3"/>' + txt(238, 211, "deadline", 13, LW, weight=600)),
        g("fade", t_dead, txt(120, 264, "still valid", 13, LIME)),
        g("fade", t_exp, rect(242, 232, 98, 8, CORAL, 4) + txt(292, 264, "expired", 13, CORAL, weight=700)),
        g("fade", t_dead, move(t_exp - 0.3, -216, 0, f'<circle cx="294" cy="236" r="9" fill="{LIME}"/>')),
        caption("A nonce is used once", t_exp + 0.4, y=292, fs=13),
    ])


def prefix_bytes():
    c = 10
    t_tx, t_pre = T(c, "transaction", 0.4), T(c, "fixed prefix", 2.0)
    t_msg, t_never = T(c, "your message", 3.2), T(c, "never be read", 4.8)
    t_add = T(c, "add the same prefix", 7.0)
    return "\n".join([
        g("fade", t_tx, rect(60, 8, 240, 34, P, 8, MID) + txt(180, 30, "transaction = signed bytes", 13, MUT)),
        g("up", t_pre, solid(18, 62, 58, 36, "0x19", LIME, G, 14, True)),
        g("up", t_pre + 0.35, pill(82, 62, 260, 36, "Ethereum Signed Message:\\n32", LIME, LW)),
        g("up", t_msg, pill(82, 106, 260, 36, "hash of your note", LW, LW)),
        g("fade", t_msg + 0.3, f'<path d="M14 150 v8 H346 v-8" fill="none" stroke="{MUT}" stroke-width="2"/>'
          + txt(180, 176, "hashed again, then signed", 13, MUT)),
        g("up", t_never, rect(40, 190, 280, 40, P, 8, CORAL) + txt(62, 215, "read as a transaction?", 13, LW, "start")
          + cross(296, 210, 8)),
        g("up", t_add, rect(8, 244, 344, 40, P, 8, LIME)
          + txt(180, 269, "h.toEthSignedMessageHash()", 13, LW, code=True, weight=600)),
    ])


def typed_data():
    c = 11
    t_bare, t_named = T(c, "bare hash", 0.3), T(c, "named fields", 2.4)
    t_amt, t_dl = T(c, "amount", 3.6), T(c, "deadline", 4.4)
    t_wal, t_app, t_same = T(c, "wallet", 5.4), T(c, "approve", 6.6), T(c, "same fields", 8.4)
    blind = (rect(10, 30, 130, 150, P, 12, CORAL) + txt(75, 56, "Sign this?", 14, LW, weight=600)
             + txt(75, 104, HASH1, 13, MUT, code=True) + txt(75, 150, "???", 22, CORAL, weight=700))
    phone = (rect(168, 8, 182, 212, "#fff", 18) + txt(259, 34, "Claim", 17, G, weight=700))

    def field(y, k, v, t):
        return g("up", t, txt(184, y, k, 13, "#0f5a4d", "start") + txt(336, y, v, 13, G, "end", True, 700))

    return "\n".join([
        g("up", t_bare, blind),
        g("fade", t_named - 0.3, phone),
        field(64, "to", "Bob", t_named),
        field(90, "amount", "1 ETH", t_amt),
        field(116, "nonce", "0", t_dl - 0.4),
        field(142, "deadline", "tomorrow", t_dl),
        g("pop", t_wal, txt(259, 164, "you can read it", 12, "#0f5a4d")),
        g("pop", t_app, solid(204, 176, 110, 32, "Sign", LIME, G, 15)),
        g("up", t_same, rect(20, 236, 320, 44, P, 8, LIME)
          + txt(180, 263, "contract hashes the same fields", 14, LW, weight=600)),
    ])


def domain_stamp():
    c = 12
    t_dom, t_app = T(c, "domain", 0.8), T(c, "app", 2.0)
    t_ver, t_chain, t_addr = T(c, "version", 2.6), T(c, "chain", 3.2), T(c, "contract address", 3.8)
    t_vault, t_other, t_print, t_fail = T(c, "second vault", 5.4), T(c, "another chain", 6.6), T(c, "fingerprint", 7.6), T(c, "claim fails", 8.8)

    def chip(x, y, w, k, v, t):
        return g("pop", t, rect(x, y, w, 44, P, 8, LIME) + txt(x + w / 2, y + 17, k, 12, MUT)
                 + txt(x + w / 2, y + 36, v, 13, LW, code=True, weight=600))

    def dest(y, name, chain, ok, t, t_mark):
        col = LIME if ok else CORAL
        mark = tick(322, y + 22) if ok else cross(322, y + 22, 7)
        note = "claim works" if ok else "bad sig"
        return (g("up", t, rect(18, y, 324, 44, P, 8, MID) + txt(30, y + 28, name, 14, LW, "start", weight=600)
                  + txt(120, y + 28, chain, 13, MUT, "start", True))
                + g("pop", t_mark, rect(18, y, 324, 44, "none", 8, col) + txt(300, y + 28, note, 13, col, "end", weight=700) + mark))

    return "\n".join([
        g("fade", t_dom, txt(180, 20, "the domain", 13, MUT)),
        chip(8, 30, 76, "name", "Vault", t_app),
        chip(90, 30, 70, "version", "1", t_ver),
        chip(166, 30, 76, "chain", "31337", t_chain),
        chip(248, 30, 104, "contract", "vault one", t_addr),
        dest(98, "vault one", "chain 31337", True, t_addr + 0.3, t_addr + 0.8),
        dest(152, "vault two", "chain 31337", False, t_vault, t_print),
        dest(206, "vault one", "chain 10", False, t_other, t_fail),
        caption("One domain, one place", t_fail + 0.3, y=282),
    ])


def safe_claim():
    c = 13
    lines = snippet("SafeVault")
    t_dl, t_non = T(c, "deadline", 0.6), T(c, "next nonce", 2.0)
    t_hash, t_dom = T(c, "Hash the claim", 3.8), T(c, "Add the domain", 5.4)
    t_rec, t_chk = T(c, "Recover", 6.4), T(c, "Check", 7.6)
    t_pay, t_undo = T(c, "Only then pay", 9.0), T(c, "failed check", 10.4)
    steps = [(0,), (1,), (2, 3, 4), (5,), (6,), (7,), (8,)]
    times = [t_dl, t_non, t_hash, t_dom, t_rec, t_chk, t_pay]
    hls = [(s, t, times[i + 1] if i + 1 < len(times) else t_undo, MID) for i, (s, t) in enumerate(zip(steps, times))]
    hls.append(((7,), t_undo, None, CORAL))
    return "\n".join([
        code_window(lines, 4, 20, hls=hls),
        g("fade", 0.3, rect(8, 220, 150, 56, P, 10, LW) + txt(83, 238, "nonce", 12, MUT)),
        g("out", t_non + 0.3, g("fade", 0.3, txt(83, 267, "0", 24, LW, code=True, weight=700))),
        g("pop", t_non + 0.4, txt(83, 267, "1", 24, LIME, code=True, weight=700)),
        g("fade", 0.3, rect(202, 220, 150, 56, P, 10, MID) + txt(277, 238, "Bob", 12, MUT)),
        g("fade", t_pay, g("move", t_pay + 0.2, coin(277, 258, 13), ";--dx:-150px;--dy:-60px")),
        during(t_undo, 99, solid(165, 233, 30, 30, "\u21ba", CORAL, INK, 20)),
        g("fade", t_undo + 0.3, txt(180, 292, "a revert undoes the nonce too", 12, CORAL)),
    ])


def permit_flow():
    c = 14
    t_part, t_approve = T(c, "approve", 0.8), T(c, "Approve is", 2.4)
    t_gas, t_permit = T(c, "gas", 3.6), T(c, "Permit replaces", 4.6)
    t_some, t_no, t_only = T(c, "Someone else", 6.2), T(c, "no ether", 7.8), T(c, "Only tokens", 9.2)
    token = (rect(248, 40, 104, 236, P, 12, LW) + txt(300, 66, "token", 15, LW, weight=700))
    return "\n".join([
        g("fade", 0.2, token),
        g("fade", t_part, txt(10, 26, "Before: approve", 14, LW, "start", weight=600)),
        g("up", t_part, person(36, 40, "Alice")),
        arrow(62, 70, 244, 70, t_approve, CORAL),
        g("fade", t_approve, txt(153, 62, "approve transaction", 13, LW)),
        g("pop", t_gas, solid(105, 82, 96, 26, "costs gas", CORAL, INK)),
        g("fade", t_permit, f'<path d="M8 128 H240" stroke="{MID}" stroke-width="2" stroke-dasharray="5 5"/>'
          + txt(10, 152, "With permit", 14, LIME, "start", weight=600)),
        g("up", t_permit, person(36, 166, "Alice", LIME)),
        g("fade", t_permit + 0.3, move(t_some + 0.1, -74, 0, rect(140, 184, 60, 44, "#fff", 6) + txt(170, 201, "permit", 12, G, weight=700)
          + squiggle_small(146, 220))),
        g("up", t_some, rect(122, 234, 96, 30, P, 8, MUT) + txt(170, 254, "relayer", 13, LW)),
        arrow(204, 210, 244, 210, t_some + 0.6, LIME),
        g("fade", t_some + 0.8, txt(170, 284, "pays the gas", 12, MUT)),
        g("pop", t_no, solid(62, 190, 52, 26, "0 ETH", LIME, G, 12)),
        g("out", t_some + 1.0, g("fade", 0.4, txt(300, 180, "allowance", 12, MUT) + txt(300, 204, "0", 20, LW, code=True, weight=700))),
        g("pop", t_some + 1.1, txt(300, 180, "allowance", 12, MUT) + txt(300, 204, "50", 20, LIME, code=True, weight=700)),
        g("pop", t_only, solid(256, 232, 88, 28, "has permit", LIME, G, 12)),
    ])


def squiggle_small(x, y):
    return f'<path d="M{x} {y} q5 -12 9 -1 t8 0 q6 6 11 -6 t8 4 l12 -1" fill="none" stroke="{G}" stroke-width="2" stroke-linecap="round"/>'


def twin_signature():
    c = 15
    lines = snippet("TwinVault")
    t_rem, t_flip = T(c, "remembers", 0.6), T(c, "flip", 3.0)
    t_key, t_raw = T(c, "without the key", 4.4), T(c, "Raw recover", 5.6)
    t_paid, t_lib, t_non = T(c, "paid too", 7.2), T(c, "library rejects", 8.6), T(c, "Rely", 10.4)

    def sig(x, name, v, s, color, t):
        return g("up", t, rect(x, 178, 168, 50, P, 8, color) + txt(x + 84, 196, name, 12, MUT)
                 + txt(x + 84, 218, f"v {v}  s {s}", 12, LW, code=True, weight=600))

    return "\n".join([
        code_window(lines, 4, 19, hls=[((0, 1, 2), t_rem, t_raw, MID), ((3, 4), t_raw, t_paid, MID),
                                       ((5, 6), t_paid, None, CORAL)]),
        sig(8, "Alice's signature", 27, S1, LIME, t_rem),
        sig(184, "flipped twin", 28, S2, CORAL, t_flip),
        g("pop", t_key, txt(268, 244, "no key needed", 12, CORAL, weight=600)),
        g("pop", t_raw, txt(92, 244, "recovers Alice", 12, LIME, weight=600)),
        g("pop", t_raw + 0.4, txt(268, 260, "recovers Alice", 12, LIME, weight=600)),
        during(t_paid, t_lib, solid(114, 266, 132, 28, "paid twice!", CORAL, INK, 14)),
        g("pop", t_lib, rect(8, 266, 344, 30, P, 8, LIME) + txt(180, 286, "OZ: ECDSAInvalidSignatureS", 13, LW, code=True, weight=600)),
        g("pop", t_non, tick(336, 281)),
    ])


def packed_blur():
    c = 16
    t_two, t_pack = T(c, "two pieces", 0.4), T(c, "no gaps", 2.0)
    t_move, t_same = T(c, "Move a letter", 3.4), T(c, "stay the same", 5.0)
    t_one, t_ord, t_keep = T(c, "one signature", 6.4), T(c, "ordinary encoding", 7.8), T(c, "which keeps", 9.0)

    def letter(x, y, ch, color=LW):
        return rect(x, y, 30, 34, color, 5) + txt(x + 15, y + 23, ch, 17, G, code=True, weight=700)

    def frame(x, y, w):
        return rect(x, y - 4, w, 42, "none", 8, MID, 2, True)

    return "\n".join([
        g("up", t_two, frame(12, 20, 40) + frame(66, 20, 72) + letter(17, 20, "a") + letter(71, 20, "b") + letter(103, 20, "c")),
        arrow(152, 37, 184, 37, t_pack),
        g("pop", t_pack, pill(192, 20, 160, 34, PACKED, LIME)),
        g("fade", t_move - 0.2, frame(12, 80, 72) + frame(98, 80, 40) + letter(17, 80, "a") + letter(103, 80, "c")),
        g("fade", t_move - 0.2, move(t_move + 0.3, 22, 0, letter(49, 80, "b", LIME))),
        arrow(152, 97, 184, 97, t_move + 0.9),
        g("pop", t_same, pill(192, 80, 160, 34, PACKED, CORAL, CORAL)),
        g("pop", t_one, txt(180, 140, "same bytes, so one signature fits both", 13, CORAL, weight=600)),
        g("up", t_ord, rect(8, 158, 344, 116, P, 10, LIME) + txt(180, 180, "abi.encode keeps the lengths", 13, LIME, weight=600)),
        g("fade", t_ord + 0.4, txt(30, 214, "len 1", 13, MUT, "start", True) + txt(84, 214, "a", 15, LW, "start", True, 700)
          + txt(150, 214, "len 2", 13, MUT, "start", True) + txt(204, 214, "bc", 15, LW, "start", True, 700)),
        g("fade", t_ord + 0.7, txt(30, 248, "len 2", 13, MUT, "start", True) + txt(84, 248, "ab", 15, LW, "start", True, 700)
          + txt(150, 248, "len 1", 13, MUT, "start", True) + txt(204, 248, "c", 15, LW, "start", True, 700)),
        g("pop", t_keep, txt(300, 232, "different", 13, LIME, weight=700)),
    ])


FIGS = dict(Cover=cover, CarriedNote=carried_note, HashRecover=hash_recover, Stranger=stranger, ZeroSigner=zero_signer,
            NaiveVault=naive_vault, PayAgain=pay_again, NonceDeadline=nonce_deadline, PrefixBytes=prefix_bytes,
            TypedData=typed_data, DomainStamp=domain_stamp, SafeClaim=safe_claim, PermitFlow=permit_flow,
            TwinSignature=twin_signature, PackedBlur=packed_blur)

os.makedirs(OUT, exist_ok=True)
for name, fn in FIGS.items():
    svg = fn()
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(f"{len(FIGS)} figures, {'synced to narration' if CARDS else 'placeholder times'}")
