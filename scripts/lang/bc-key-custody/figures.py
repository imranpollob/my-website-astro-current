"""Generate the bc-key-custody short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-key-custody/figures.py src/components/shorts/figures/bc-key-custody
Numbers come from the sims next to this file (sims/_share.py, sims/_toysig.py and sims/bybit.out).
Animation timings come from the narration's word timings in public/shorts/bc-key-custody/audio/manifest.json;
without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-key-custody"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "sims"))
from _share import FAN, NAMES, P as PRIME, SECRET, SHARES, SLOPE  # noqa: E402
from _toysig import PUB, SIGNERS, q, sign  # noqa: E402

BYBIT = open(os.path.join(HERE, "sims", "bybit.out")).read()
NEW = re.search(r"data: transfer\((0x\w+), 0\)", BYBIT).group(1)
TARGET = re.search(r"^to (0x\w+)$", BYBIT, re.M).group(1)
SELECTOR = re.search(r"selector (\w+)", BYBIT).group(1)
OPERATION = int(re.search(r"operation (\d)", BYBIT).group(1))


def short(a):
    return a[:6] + "\u2026" + a[-4:]


R, _E, PART, SIG = sign()
assert SIGNERS == (1, 3) and SIG[1] == (PART[1] + PART[3]) % q

G, PAN, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"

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
    return g("out", max(t_out, t_in + 0.6), g("fade", t_in, inner))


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


def pill(x, y, w, h, s, fill=PAN, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(x1, y1, x2, y2, color=MID, w=2.5, dash=False, cap_="round"):
    d = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap_}"{d}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]


def arrow(path, head, d, color=LW, w=2.5):
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


def cap(s, d, y=283, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def key(cx, cy, color=LIME, s=1.0):
    """A key, about 44 wide and 22 tall, centred on (cx, cy)."""
    body = (f'<circle cx="-13" cy="0" r="8" fill="none" stroke="{color}" stroke-width="5"/>'
            f'<path d="M-4 0 H21 M12 0 V9 M20 0 V8" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:g} {cy:g}) scale({s:g})">{body}</g>'


def envelope(x, y, w, h, color=LW, ink=G):
    body = rect(x, y, w, h, color, 5)
    return body + f'<path d="M{x + 3:g} {y + 3:g} L{x + w / 2:g} {y + h * 0.5:g} L{x + w - 3:g} {y + 3:g}" fill="none" stroke="{ink}" stroke-width="1.8" opacity=".55"/>'


def bug(cx, cy, color=CORAL):
    legs = "".join(f"M{cx - 7:g} {cy + a:g} l-8 {b:g} M{cx + 7:g} {cy + a:g} l8 {b:g} " for a, b in ((-4, -5), (1, 0), (6, 5)))
    return (f'<path d="{legs}" stroke="{color}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{cx:g}" cy="{cy + 1:g}" rx="8" ry="11" fill="{color}"/><circle cx="{cx:g}" cy="{cy - 11:g}" r="5" fill="{color}"/>')


def laptop(x, y, w, h, stroke=LW):
    return (rect(x, y, w, h, PAN, 8, stroke, 2.5)
            + f'<path d="M{x - 12:g} {y + h + 7:g} H{x + w + 12:g}" stroke="{stroke}" stroke-width="7" stroke-linecap="round"/>')


def device(x, y, w, h, stroke=LIME):
    """A small signing device: a body with a screen and two buttons."""
    return (rect(x, y, w, h, PAN, 12, stroke, 2.5) + rect(x + 10, y + 10, w - 20, h - 36, MID, 5)
            + f'<circle cx="{x + w / 2 - 14:g}" cy="{y + h - 13:g}" r="5" fill="{stroke}"/><circle cx="{x + w / 2 + 14:g}" cy="{y + h - 13:g}" r="5" fill="{stroke}"/>')


def lock(cx, y, color, opened=False):
    lift = 9 if opened else 0
    sh = f"M{cx - 10:g} {y + 2 - lift:g} v-8 a10 10 0 0 1 20 0 v{8 if not opened else 4:g}"
    return (f'<path d="{sh}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
            + rect(cx - 17, y, 34, 26, color, 6) + f'<circle cx="{cx:g}" cy="{y + 11:g}" r="3.5" fill="{G}"/>' + line(cx, y + 12, cx, y + 19, G, 3))


def eye(x, y, color=LW):
    return (f'<path d="M{x - 17:g} {y:g} Q{x:g} {y - 16:g} {x + 17:g} {y:g} Q{x:g} {y + 16:g} {x - 17:g} {y:g} Z" fill="{PAN}" stroke="{color}" stroke-width="2.2"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="5.5" fill="{color}"/>')


def coin(cx, cy, r=9):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{LIME}" stroke="{G}" stroke-width="2"/>'


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    g("up", 0.2, laptop(22, 76, 90, 66, CORAL) + key(67, 109, CORAL) + txt(67, 180, "hot", 16, CORAL, weight=600)),
    g("up", 0.6, device(138, 46, 84, 112) + key(180, 92) + txt(180, 180, "device", 16, LIME, weight=600)),
    g("up", 1.0, "".join(lock(x, 96, c, o) for x, c, o in ((252, LIME, True), (292, LIME, True), (332, MID, False)))
      + txt(292, 180, "2 of 3", 16, LW, weight=600)),
    g("fade", 1.5, rect(20, 214, 320, 52, PAN, 14, MID) + txt(180, 246, "Who can make it sign?", 18, LW, weight=600)),
)

# ---------- 2 the puzzle ----------
t_three, t_two, t_each, t_appr, t_mall, t_none, t_how = (T(2, "Alice Bob", 0.4), T(2, "needs two", 3), T(2, "each key sits", 5), T(2, "approve a", 8),
                                                         T(2, "Mallory gets", 10), T(2, "No key", 11.5), T(2, "How", 13))


def signer(x, name, d, approve):
    body = rect(x, 12, 96, 78, PAN, 10, MID) + txt(x + 48, 32, name, 14, LW, weight=600) + rect(x + 22, 40, 52, 42, "none", 8, MUT, 2)
    out = g("fade", d, body) + g("pop", t_each + 0.15 * (x // 120), key(x + 46, 60, LIME, 0.82))
    if approve:
        out += g("pop", t_appr + (0.0 if x < 100 else 0.5), f'<circle cx="{x + 88}" cy="14" r="12" fill="{LIME}"/>' + txt(x + 88, 19, "\u2713", 15, G, weight=600))
    return out


vault_coins = [(52, 176), (78, 176), (104, 176), (130, 176), (65, 156), (91, 156), (117, 156)]
figs["TwoYesVotes"] = both(
    signer(12, "Alice", t_three, True), signer(132, "Bob", t_three + 0.3, True), signer(252, "Carol", t_three + 0.6, False),
    g("fade", t_two, rect(24, 134, 158, 66, PAN, 12, LW, 2.5) + txt(103, 222, "treasury: 2 of 3", 14, LW, weight=600)),
    arrow("M60 92 V128", (60, 130, "d"), t_appr + 0.3, LIME),
    arrow("M168 92 V118 H140 V128", (140, 130, "d"), t_appr + 0.8, LIME),
    g("out", t_mall + 0.1, g("fade", t_two + 0.2, "".join(coin(x, y) for x, y in vault_coins))),
    g("fade", t_mall - 0.3, rect(232, 134, 116, 66, PAN, 12, CORAL, 2.5) + txt(290, 222, "Mallory", 14, CORAL, weight=600)),
    "".join(move(t_mall, t_mall + 0.1 + 0.07 * i, x - (x + 196 - (12 if i > 3 else 0)), 0,
                 coin(x + 196 - (12 if i > 3 else 0), y)) for i, (x, y) in enumerate(vault_coins)),
    g("fade", t_none, txt(180, 250, "all three keys still in place", 14, LIME, weight=600)),
    g("pop", t_how, txt(207, 180, "?", 34, CORAL, weight=600)),
    cap("So how did it leave?", t_how + 0.3, color=CORAL),
)

# ---------- 4 hot wallet ----------
t_words, t_hot, t_online, t_cash, t_mal, t_reach, t_small = (T(4, "few words", 1.5), T(4, "A hot wallet", 3.5), T(4, "online", 6), T(4, "cash in", 8),
                                                             T(4, "malware", 10), T(4, "reach them", 11.5), T(4, "small amounts", 13))
figs["HotKey"] = both(
    g("fade", 0.2, laptop(112, 112, 136, 90)),
    during(t_words, t_hot, rect(116, 30, 128, 34, PAN, 8, LIME) + txt(180, 52, "twelve words", 14, LW, weight=600)),
    g("pop", t_hot, key(180, 146, LIME, 1.3)),
    g("fade", t_hot, txt(180, 188, "hot wallet", 14, LW, weight=600)),
    g("fade", t_online, rect(8, 22, 100, 40, PAN, 20, LW) + txt(58, 47, "internet", 14, LW, weight=600)),
    drawn("M62 64 Q66 140 110 150", t_online + 0.2, MUT, 3),
    g("fade", t_cash, rect(240, 22, 112, 44, PAN, 10, LIME) + txt(296, 40, "like cash", 13, LIME, weight=600) + txt(296, 57, "in a pocket", 13, LIME, weight=600)),
    move(t_mal, t_mal + 0.3, -58, -74, bug(122, 150)),
    move(t_reach, t_reach + 0.1, -126, -86, key(314, 148, CORAL, 1.0)),
    g("fade", t_reach + 0.5, txt(314, 180, "a copy", 13, CORAL, weight=600) + txt(314, 197, "for Mallory", 13, CORAL, weight=600)),
    g("fade", t_small, pill(80, 228, 200, 30, "keep only small amounts", PAN, LIME, LW, 14)),
    cap("Online means reachable.", t_small + 0.7, color=CORAL),
)

# ---------- 5 cold storage walk ----------
t_off, t_write, t_sign, t_send, t_hack = (T(5, "no network", 1.5), T(5, "writes the", 3.5), T(5, "offline one signs", 5.5), T(5, "online one sends", 7.5), T(5, "hacked online", 9))
env = envelope(52, 148, 64, 40)
figs["ColdKey"] = both(
    g("fade", 0.2, rect(12, 40, 144, 176, PAN, 14, LW) + txt(84, 64, "online", 15, LW, weight=600)),
    g("fade", 0.6, rect(204, 40, 144, 176, PAN, 14, LIME) + txt(276, 64, "offline", 15, LIME, weight=600)),
    g("fade", t_off, line(180, 34, 180, 222, CORAL, 3, True) + txt(180, 24, "no network", 13, CORAL, weight=600)),
    g("pop", 1.0, key(276, 96, LIME, 1.3)),
    g("fade", 0.6, txt(276, 128, "key stays here", 13, MUT)),
    g("fade", t_write, g("move", t_sign, g("move", t_send, env, ";--dx:192px;--dy:0px"), ";--dx:-192px;--dy:0px")),
    during(t_write + 0.3, t_sign, txt(84, 208, "1. unsigned", 13, LW, weight=600)),
    g("pop", t_sign + 0.7, txt(276, 208, "2. signed \u2713", 14, LIME, weight=600)),
    g("pop", t_send + 0.7, txt(84, 208, "3. sent", 14, LIME, weight=600)),
    arrow("M84 140 V92", (84, 90, "u"), t_send + 0.7, LIME, 3),
    g("pop", t_hack, bug(34, 112) + txt(84, 240, "hacked? no key here", 13, CORAL, weight=600)),
    cap("The key never crosses the gap.", t_hack + 0.8),
)

# ---------- 6 hardware wallet ----------
t_dev, t_in, t_out, t_hsm, t_bad = (T(6, "small device", 1), T(6, "goes in", 3.5), T(6, "only the signature", 5), T(6, "bigger cousin", 7), T(6, "bad request", 10))
figs["SignsInside"] = both(
    g("fade", 0.2, device(122, 22, 116, 172) + txt(180, 212, "hardware wallet", 14, LIME, weight=600)),
    g("pop", 1.5, key(180, 80, LIME, 1.3)),
    g("fade", t_dev, txt(180, 112, "never leaves", 13, LW, weight=600)),
    move(t_in - 0.3, t_in, -70, 0, envelope(22, 72, 56, 36) + txt(50, 128, "payment", 13, LW)),
    arrow("M86 90 H114", (118, 90, "r"), t_in + 0.4, LW),
    arrow("M244 90 H272", (276, 90, "r"), t_out, LIME),
    move(t_out + 0.3, t_out + 0.4, -70, 0, pill(280, 72, 72, 36, "signature", LIME, LIME, G, 13) + txt(316, 128, "comes out", 13, LIME)),
    g("fade", t_hsm, rect(8, 228, 168, 34, PAN, 8, MUT) + "".join(f'<circle cx="{24 + 11 * i}" cy="245" r="3" fill="{LIME}"/>' for i in range(3))
      + txt(112, 250, "HSM, for servers", 13, LW, weight=600)),
    g("fade", t_bad, rect(186, 228, 166, 34, CORAL, 8) + txt(269, 250, "bad request? signed", 13, INK, weight=600)),
    cap("The key is safe. The request may not be.", t_bad + 0.6, y=285, fs=14),
)

# ---------- 7 multisig ----------
t_one, t_lose, t_multi, t_two, t_lost, t_stolen, t_chain = (T(7, "One key", 0.3), T(7, "Lose it", 2.2), T(7, "Multisig", 4), T(7, "two of three", 6.5),
                                                            T(7, "One lost key", 8), T(7, "One stolen", 10), T(7, "chain checks", 12))
XS = (70, 180, 290)


def holder(i, x):
    return rect(x - 48, 22, 96, 62, PAN, 10, MID) + txt(x, 42, NAMES[i], 14, LW, weight=600) + key(x - 1, 66, LIME, 0.85)


def vault(state, color, ink):
    return rect(40, 196, 280, 40, color, 10) + txt(180, 222, state, 15, ink, weight=600)


figs["TwoOfThree"] = both(
    during(0.4, t_multi, key(180, 130, LIME, 2.2) + txt(180, 180, "one key", 14, LW, weight=600)),
    during(t_lose, t_multi, line(150, 100, 215, 160, CORAL, 5) + txt(180, 206, "lost or leaked: all gone", 14, CORAL, weight=600)),
    "".join(g("up", t_multi + 0.2 * k, g("fade", t_multi + 0.2 * k, holder(i, x))) for k, (i, x) in enumerate(zip(NAMES, XS))),
    g("fade", t_multi + 0.6, "".join(lock(x, 132, MID) for x in XS)),
    g("fade", t_multi + 0.8, vault("vault: needs 2 of 3", PAN, LW)),
    # Alice and Bob turn their keys
    "".join(arrow(f"M{x} 88 V104", (x, 108, "d"), t_two + 0.3 * k, LIME) for k, x in enumerate(XS[:2])),
    "".join(g("fade", t_two + 0.5 + 0.3 * k, rect(x - 20, 108, 40, 54, G, 4) + lock(x, 132, LIME, True)) for k, x in enumerate(XS[:2])),
    during(t_two + 1.1, t_stolen, vault("\u2713 opens", LIME, G)),
    # Carol's key is lost: the other two still work
    during(t_lost, t_stolen, line(264, 30, 316, 76, CORAL, 5) + txt(290, 184, "lost", 14, CORAL, weight=600)),
    # one stolen key alone
    g("fade", t_stolen, rect(2, 85, 356, 105, G, 0) + "".join(lock(x, 132, MID) for x in XS[1:]) + lock(XS[0], 132, CORAL, True)
      + bug(70, 104) + txt(146, 108, "one stolen key", 14, CORAL, weight=600) + txt(70, 180, "1 of 2", 14, CORAL, weight=600)),
    g("pop", t_stolen, rect(46, 54, 48, 24, PAN, 4) + key(69, 66, CORAL, 0.85)),
    g("fade", t_stolen + 0.5, vault("\u2717 stays shut", CORAL, INK)),
    g("fade", t_chain, rect(8, 248, 344, 34, PAN, 8, LIME) + txt(180, 270, "on chain: each signature is checked", 14, LIME, weight=600)),
)

# ---------- 8, 9 the line ----------
OX, OY, UX, UY = 62, 228, 88, 2.1


def PT(x, y):
    return (OX + x * UX, OY - y * UY)


def axes():
    out = line(OX, 14, OX, OY, LW, 2.5) + line(OX, OY, 346, OY, LW, 2.5)
    for x in (1, 2, 3):
        out += line(PT(x, 0)[0], OY, PT(x, 0)[0], OY + 5, LW, 2) + txt(PT(x, 0)[0], OY + 19, str(x), 13, MUT)
    return out + txt(OX, OY + 19, "0", 13, MUT)


def through(secret, slope, xmax=3.0):
    a, b = PT(0, secret), PT(xmax, secret + slope * xmax)
    return f"M{a[0]:g} {a[1]:.1f} L{b[0]:g} {b[1]:.1f}"


def point(x, y, color, r=8):
    a = PT(x, y)
    return f'<circle cx="{a[0]:g}" cy="{a[1]:.1f}" r="{r}" fill="{color}" stroke="{G}" stroke-width="2"/>'


def ring(x, y, color=LIME, r=14):
    a = PT(x, y)
    return f'<circle cx="{a[0]:g}" cy="{a[1]:.1f}" r="{r}" fill="none" stroke="{color}" stroke-width="3"/>'


t_shamir, t_hide, t_line, t_give, t_any, t_find = (T(8, "Adi Shamir", 1.5), T(8, "Hide the", 3.5), T(8, "a line", 4.5), T(8, "Give Alice", 7),
                                                   T(8, "Any two", 9.5), T(8, "find the", 11.5))
sx, sy = PT(0, SECRET)
figs["ThreePoints"] = both(
    g("fade", 0.2, axes()),
    g("fade", t_shamir, txt(346, OY - 8, f"toy: numbers mod {PRIME}", 13, MUT, "end")),
    g("pop", t_hide, point(0, SECRET, CORAL, 9) + txt(sx - 18, sy + 6, str(SECRET), 16, CORAL, "end", weight=600)
      + txt(sx - 8, sy - 20, "secret", 13, CORAL, "end", weight=600)),
    drawn(through(SECRET, SLOPE, 3.15), t_line, MUT, 3),
    "".join(g("pop", t_give + 0.45 * k, point(x, y, LW) + txt(PT(x, y)[0] - 8, PT(x, y)[1] - 21, NAMES[x], 14, LW, weight=600)
              + txt(PT(x, y)[0] + (14 if x < 3 else -2), PT(x, y)[1] + 29, f"({x}, {y})", 13, MUT, code=True)) for k, (x, y) in enumerate(SHARES.items())),
    g("pop", t_any, ring(1, SHARES[1]) + ring(3, SHARES[3])),
    drawn(through(SECRET, SLOPE, 3), t_any + 0.4, LIME, 5),
    g("pop", t_find, ring(0, SECRET)),
    g("fade", t_find + 0.3, txt(180, 280, "Two points: one line, one secret.", 15, LIME, weight=600)),
)

t_steal, t_many, t_diff, t_likely, t_cut, t_third = (T(9, "steals", 0.8), T(9, "Many lines", 2.2), T(9, "different secret", 4.5),
                                                     T(9, "equally likely", 6), T(9, "Cut a key", 8), T(9, "gives away", 10))
bx, by = PT(2, SHARES[2])
figs["OnePoint"] = both(
    g("fade", 0.1, axes()),
    g("fade", 0.4, txt(346, 24, f"toy: numbers mod {PRIME}", 13, MUT, "end")),
    "".join(drawn(through(s, (SHARES[2] - s) // 2, 3), t_many + 0.35 * k, MUT if k % 2 else LW, 2.5)
            for k, s in enumerate(FAN)),
    g("pop", 0.4, point(2, SHARES[2], CORAL, 9)),
    g("fade", t_steal, txt(bx + 6, by - 34, "Bob's point,", 13, CORAL, weight=600) + txt(bx + 6, by - 18, "stolen", 13, CORAL, weight=600)),
    "".join(g("pop", t_diff + 0.2 * k, point(0, s, LW, 6) + txt(OX - 10, PT(0, s)[1] + 5, f"{s}?", 14, LW, "end", weight=600)) for k, s in enumerate(FAN)),
    g("fade", t_likely, rect(214, 176, 136, 40, PAN, 8, LIME) + txt(282, 193, "every secret", 13, LIME, weight=600) + txt(282, 209, "equally likely", 13, LIME, weight=600)),
    g("fade", t_cut, txt(12, 274, "cut in 3:", 13, LW, "start", weight=600)
      + "".join(rect(88 + 90 * i, 256, 84, 26, CORAL if i == 0 else MID, 5) for i in range(3))
      + txt(220, 274, "????", 14, MUT, code=True) + txt(310, 274, "????", 14, MUT, code=True)),
    g("fade", t_cut, txt(130, 274, "????", 14, INK, code=True)),
    g("fade", t_third, rect(88, 256, 84, 26, CORAL, 5) + txt(130, 274, "a3f9", 14, INK, code=True, weight=600)
      + txt(180, 297, "one piece leaks a third", 13, CORAL, weight=600)),
)

# ---------- 10 rebuilding ----------
t_bring, t_rebuild, t_signs, t_throw, t_moment, t_inside = (T(10, "bring their", 1), T(10, "rebuilds the", 3.5), T(10, "signs then", 4.8), T(10, "throws it", 5.8),
                                                            T(10, "that moment", 7.5), T(10, "inside that", 9.5))


def share_box(x, i):
    return rect(x, 24, 116, 40, PAN, 8, LW) + txt(x + 58, 50, f"{NAMES[i]}: {SHARES[i]}", 14, LW, code=True, weight=600)


figs["JoinedShares"] = both(
    g("fade", 0.2, txt(180, 49, "toy numbers", 13, MUT)),
    g("fade", 0.6, rect(70, 110, 220, 116, PAN, 14, LW, 2.5) + txt(180, 253, "one machine", 14, LW, weight=600)),
    g("fade", 0.2, share_box(8, 1) + share_box(236, 3)),
    move(t_bring, t_bring + 0.4, -78, -86, pill(86, 122, 90, 30, f"(1, {SHARES[1]})", LW, LW, G, 13, True)),
    move(t_bring + 0.15, t_bring + 0.55, 78, -86, pill(184, 122, 90, 30, f"(3, {SHARES[3]})", LW, LW, G, 13, True)),
    during(t_rebuild, t_throw, rect(92, 166, 176, 48, CORAL, 10) + key(130, 190, INK, 1.0) + txt(212, 196, f"whole key {SECRET}", 14, INK, weight=600)),
    during(t_signs, t_moment, pill(298, 154, 58, 30, "signed", PAN, LIME, LIME, 13)),
    g("fade", t_throw + 0.3, txt(180, 196, "key thrown away", 14, MUT, weight=600)),
    g("fade", t_moment, rect(62, 102, 236, 132, "none", 18, CORAL, 3, True) + txt(180, 92, "whole, in one place", 14, CORAL, weight=600)),
    g("pop", t_inside, bug(36, 172)),
    g("fade", t_inside + 0.4, key(36, 204, CORAL, 0.9) + txt(36, 232, "copied", 13, CORAL, weight=600)),
    cap("One weak moment is enough.", t_inside + 0.9, color=CORAL),
)

# ---------- 11 threshold signing walk ----------
t_work, t_private = T(11, "work together", 2), T(11, "without showing", 3)
t_mpc, t_alice, t_parts, t_add, t_whole, t_never, t_split = (T(11, "Multiparty", 0.5), T(11, "Alice and Carol", 4.5), T(11, "part of a", 6.5), T(11, "Add the parts", 8),
                                                             T(11, "whole signature", 9.5), T(11, "never put", 11), T(11, "already split", 13.5))


def party(x, i):
    return (rect(x, 14, 126, 92, PAN, 12, LW) + txt(x + 63, 36, NAMES[i], 15, LW, weight=600)
            + txt(x + 63, 58, f"share {SHARES[i]}", 14, MUT, code=True))


figs["NeverJoined"] = both(
    g("up", 0.3, g("fade", 0.3, party(14, 1))), g("up", 0.6, g("fade", 0.6, party(220, 3))),
    g("fade", t_mpc + 0.6, txt(180, 130, "toy numbers", 13, MUT)),
    during(t_work, t_parts, line(148, 44, 212, 44, LIME, 3, True) + txt(180, 34, "together", 13, LIME)),
    "".join(during(t_private + 0.25 * k, t_parts, rect(x, 68, 108, 26, "none", 8, MUT, 2, True) + txt(x + 54, 86, "kept private", 13, MUT)) for k, x in enumerate((23, 229))),
    during(t_alice, t_add, pill(110, 160, 140, 30, "pay Bob 1", PAN, LW, LW, 14)),
    g("pop", t_parts, pill(30, 68, 94, 28, f"part {PART[1]}", LIME, LIME, G, 14, True)),
    g("pop", t_parts + 0.4, pill(236, 68, 94, 28, f"part {PART[3]}", LIME, LIME, G, 14, True)),
    move(t_add, t_add + 0.1, -68, -84, pill(98, 152, 66, 30, str(PART[1]), LIME, LIME, G, 15, True)),
    move(t_add, t_add + 0.1, 68, -84, pill(196, 152, 66, 30, str(PART[3]), LIME, LIME, G, 15, True)),
    g("fade", t_add + 0.6, txt(180, 173, "+", 20, LW, weight=600) + txt(180, 204, f"mod {q}", 13, MUT)),
    g("pop", t_whole, rect(72, 214, 216, 36, LW, 8) + txt(180, 237, f"signature ({R}, {SIG[1]})", 14, G, code=True, weight=600)),
    g("pop", t_whole + 0.7, txt(326, 238, "\u2713", 22, LIME, weight=600)),
    g("fade", t_never, line(180, 16, 180, 108, CORAL, 3, True) + txt(180, 270, "the two shares are never added up", 14, LIME, weight=600)),
    g("fade", t_split, txt(180, 291, "some schemes create the key split", 13, MUT)),
)

# ---------- 12 one signer on chain ----------
t_res, t_ord, t_nobody, t_multi, t_lives = (T(12, "one public key", 1), T(12, "ordinary signature", 2.8), T(12, "nobody looking", 4.5),
                                            T(12, "Multisig shows", 7), T(12, "lives in", 10))


def chip(x, y, s, w=126):
    return pill(x, y, w, 30, s, LIME, LIME, G, 13)


figs["OneSignature"] = both(
    g("fade", 0.1, txt(12, 20, "what the chain sees", 14, LW, "start", weight=600)),
    g("fade", 0.3, txt(348, 20, "toy numbers", 13, MUT, "end")),
    g("fade", 0.3, rect(8, 30, 344, 96, PAN, 12, LIME) + txt(22, 52, "threshold", 14, LIME, "start", weight=600)),
    g("fade", t_res, key(52, 90, LW, 1.0) + txt(92, 95, f"public key {PUB}", 13, LW, "start", True)),
    g("pop", t_ord, chip(234, 75, "1 signature \u2713", 108)),
    g("pop", t_nobody, eye(218, 48) + txt(342, 53, "who signed?", 13, CORAL, "end", weight=600)),
    g("fade", t_multi, rect(8, 144, 344, 108, PAN, 12, LW) + txt(22, 166, "multisig", 14, LW, "start", weight=600) + txt(338, 166, "rule: 2 of 3", 13, LW, "end", True)),
    g("up", t_multi + 0.5, g("fade", t_multi + 0.5, chip(22, 182, "Alice signed \u2713", 150))),
    g("up", t_multi + 0.9, g("fade", t_multi + 0.9, chip(188, 182, "Carol signed \u2713", 150))),
    g("fade", t_multi + 1.3, txt(180, 238, "rule and signers are public", 13, MUT)),
    g("fade", t_lives, txt(180, 116, "2 of 3 lives in the shares", 13, LW, weight=600)),
    cap("Private, or visible: pick one.", t_lives + 0.8),
)

# ---------- 13 social recovery ----------
t_code, t_one, t_lose, t_guard, t_new, t_social, t_addr = (T(13, "run by code", 1.5), T(13, "you sign with", 3), T(13, "Lose it", 5),
                                                           T(13, "guardians", 7), T(13, "a new one", 8.5), T(13, "social recovery", 10), T(13, "address stays", 11.5))
figs["GuardianSwap"] = both(
    g("fade", 0.3, rect(66, 24, 228, 122, PAN, 14, LW, 2.5) + txt(180, 48, "smart wallet", 15, LW, weight=600)),
    g("fade", t_code, pill(98, 58, 164, 28, "address 0x7a\u2026e1", MID, MID, LW, 13, True)),
    during(t_one, t_new + 0.3, key(146, 116, LIME, 1.2)),
    during(t_one, t_lose, txt(222, 121, "old key", 14, LIME, weight=600)),
    during(t_lose + 0.3, t_new + 0.3, line(122, 98, 178, 134, CORAL, 5) + txt(222, 121, "lost", 15, CORAL, weight=600)),
    g("pop", t_new + 0.7, key(146, 116, LW, 1.2) + txt(222, 121, "new key", 14, LW, weight=600)),
    "".join(g("up", t_guard + 0.25 * i, g("fade", t_guard + 0.25 * i, f'<circle cx="{x}" cy="208" r="22" fill="{PAN}" stroke="{MUT}" stroke-width="2.5"/>'
              + txt(x, 214, f"G{i + 1}", 15, LW, weight=600))) for i, x in enumerate((70, 180, 290))),
    arrow("M84 188 L118 154", (121, 150, "u"), t_new - 0.2, LIME), arrow("M180 184 V154", (180, 150, "u"), t_new, LIME),
    g("fade", t_new, txt(70, 248, "\u2713 agrees", 13, LIME, weight=600) + txt(180, 248, "\u2713 agrees", 13, LIME, weight=600)),
    g("fade", t_social, txt(290, 248, "not needed", 13, MUT)),
    g("pop", t_addr, rect(92, 52, 176, 40, "none", 10, LIME, 3)),
    cap("New key, same address.", t_addr + 0.3),
)

# ---------- 14 Bybit ----------
t_when, t_move, t_app, t_shows, t_signed, t_left, t_fbi = (T(14, "February", 0.6), T(14, "cold storage", 4), T(14, "tampered", 6), T(14, "showed a", 8),
                                                           T(14, "What they signed", 10), T(14, "Over four", 12.5), T(14, "FBI", 15.5))
figs["RoutineScreen"] = both(
    g("fade", t_when, txt(12, 20, "Bybit, 21 February 2025", 14, LW, "start", weight=600)),
    g("fade", t_move, rect(12, 32, 92, 44, PAN, 10, LW) + txt(58, 59, "web app", 13, LW, weight=600)),
    g("pop", t_app, bug(122, 52) + txt(146, 49, "developer machine", 13, CORAL, "start") + txt(146, 66, "was compromised", 13, CORAL, "start")),
    g("fade", t_shows - 0.2, rect(12, 92, 164, 102, WHITE, 10) + txt(94, 114, "signers see", 13, "#355", weight=600)),
    g("fade", t_shows, txt(94, 144, "routine transfer", 14, G, weight=600) + txt(94, 166, "cold \u2192 hot wallet", 13, G)),
    g("pop", t_shows + 0.8, txt(94, 187, "\u2713 \u2713 \u2713 three sign", 13, "#2f6b12", weight=600)),
    g("fade", t_signed, rect(184, 92, 168, 102, CORAL, 10) + txt(268, 114, "keys signed", 13, INK, weight=600)
      + txt(268, 146, "hand over the", 15, INK, weight=600) + txt(268, 167, "wallet contract", 15, INK, weight=600)),
    g("fade", t_left, rect(12, 208, 340, 40, PAN, 10, CORAL) + txt(182, 233, "400,000+ ETH and stETH gone", 15, CORAL, weight=600)),
    g("fade", t_fbi, txt(180, 270, "FBI: North Korea was responsible", 13, LW, weight=600)),
)

# ---------- 15 borrowed code ----------
t_look, t_deleg, t_runs, t_swap, t_charge = (T(15, "token transfer", 1), T(15, "delegate call", 3), T(15, "runs someone", 4.2),
                                             T(15, "swapped the", 6.5), T(15, "in charge", 9.5))
figs["BorrowedCode"] = both(
    g("fade", t_look, rect(8, 10, 344, 54, PAN, 10, LW) + txt(20, 32, f"data: transfer({short(NEW)}, 0)", 13, LW, "start", True)
      + txt(20, 54, f"to: {short(TARGET)}", 13, MUT, "start", True)),
    g("pop", t_deleg, pill(210, 40, 134, 20, f"operation: {OPERATION}", CORAL, CORAL, INK, 13, True)),
    g("fade", 0.4, rect(8, 116, 208, 134, PAN, 14, LIME, 2.5) + txt(112, 138, "wallet contract", 14, LIME, weight=600)
      + txt(112, 208, "slot 0: logic pointer", 13, MUT)),
    g("fade", 0.6, rect(232, 116, 120, 80, PAN, 12, CORAL) + txt(292, 138, "attackers'", 13, CORAL, weight=600) + txt(292, 155, "code", 13, CORAL, weight=600)),
    g("fade", t_deleg, txt(230, 90, "delegatecall", 14, CORAL, weight=600)),
    move(t_runs, t_runs + 0.3, 136, 0, pill(56, 150, 112, 34, "\"transfer\"", CORAL, CORAL, INK, 13, True)),
    g("fade", t_runs, txt(292, 182, "runs inside \u2190", 13, LW)),
    during(0.9, t_swap, pill(30, 216, 164, 28, "real Safe logic", LIME, LIME, G, 13)),
    g("pop", t_swap + 0.6, pill(30, 216, 164, 28, short(NEW), CORAL, CORAL, INK, 13, True)),
    g("fade", t_charge, arrow("M220 230 H262", (266, 230, "r"), t_charge, CORAL, 3) + coin(284, 230) + coin(306, 230) + coin(328, 230)
      + txt(306, 256, "funds leave", 13, CORAL, weight=600)),
    cap("One changed pointer.", t_charge + 0.6, color=CORAL),
)

# ---------- 16 blind signing ----------
t_blind, t_hacked, t_signs, t_check, t_typed, t_inner = (T(16, "blind signing", 2), T(16, "hacked screen", 3.5), T(16, "signs another", 5.5),
                                                         T(16, "check the real", 7), T(16, "typed data", 11), T(16, "hidden inner", 13))
data = "a9059cbb" + "0" * 24 + NEW[2:].lower()
assert data[:8] == SELECTOR
rows = [data[0:14], data[14:28], data[28:42], data[42:56]]
figs["SecondScreen"] = both(
    g("fade", 1.0, laptop(14, 18, 138, 88, LW) + txt(83, 44, "your computer", 13, MUT)),
    g("fade", t_hacked, txt(83, 68, "routine transfer", 14, LW, weight=600) + txt(83, 90, "\u2713 looks fine", 13, LIME, weight=600)),
    g("pop", t_hacked + 0.4, bug(168, 36)),
    g("fade", 0.3, device(202, 12, 150, 114, MUT)),
    g("fade", 0.6, "".join(txt(277, 38 + 15 * i, r, 12, LW, code=True) for i, r in enumerate(rows))),
    g("pop", t_blind, txt(277, 148, "can't read it", 14, CORAL, weight=600)),
    arrow("M164 68 H194", (197, 68, "r"), t_signs, CORAL, 3),
    g("fade", t_check, rect(8, 162, 344, 72, PAN, 12, LIME, 2.5) + txt(22, 184, "second, trusted screen", 14, LIME, "start", weight=600)
      + txt(22, 206, "delegatecall to unknown code", 13, LW, "start", True)),
    g("pop", t_check + 1.0, txt(22, 225, "\u2717 stop, do not sign", 14, CORAL, "start", weight=600)),
    g("fade", t_typed, pill(8, 246, 168, 28, "typed data: named fields", PAN, LW, LW, 12)),
    g("fade", t_inner, pill(184, 246, 168, 28, "inner call: decode it", PAN, CORAL, CORAL, 12)),
    cap("Read it, or do not sign it.", t_inner + 0.7, y=294),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
