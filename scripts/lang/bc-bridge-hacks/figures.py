"""Generate the bc-bridge-hacks short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-bridge-hacks/figures.py src/components/shorts/figures/bc-bridge-hacks
Every number comes from sims/*.out, which scripts/lang/check.py compares with real runs. Animation
timings come from the narration's word timings in public/shorts/bc-bridge-hacks/audio/manifest.json;
without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-bridge-hacks"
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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(name, pattern):
    found = [m.groups() for m in (re.fullmatch(pattern, l) for l in read(name)) if m]
    assert len(found) == 1, (name, pattern, found)
    return found[0]


A, B, C = map(int, one("vault.out", r"locked alice (\d+) bob (\d+) carol (\d+) vault \d+ wrapped \d+")[:3])
FULL = A + B + C
LEFT = int(one("vault.out", r"mallory redeems \d+ vault (\d+) wrapped \d+")[0])
NKEYS, NEED = map(int, one("keys.out", r"keys (\d+) need (\d+)"))
SKY = int(one("keys.out", r"sky mavis alone (\d+) passes False")[0])
WITH = int(one("keys.out", r"with old allowlist (\d+) passes True")[0])
HITS_BUNCHED = int(one("keys.out", r"break ins when one owner reaches five (\d+)")[0])
HITS_SPREAD = int(one("keys.out", r"break ins when nine owners hold one each (\d+)")[0])
DAYS = int(one("keys.out", r"days unnoticed (\d+)")[0])
THEFT, FOUND = map(int, one("keys.out", r"theft day (\d+) found day (\d+)"))
assert FOUND - THEFT == DAYS
RAISED = int(one("keys.out", r"same keys against need (\d+) passes False")[0])
ETH, USDC_M = one("keys.out", r"taken eth (\d+) usdc millions ([\d.]+)")
ETH, USDC_M = int(ETH), float(USDC_M)
GUARD, SIGN = map(int, one("badge.out", r"guardians (\d+) need (\d+)"))
assert one("badge.out", r"fake record 13 old (\w+) fixed (\w+)") == ("True", "False")
MINTED, REDEEMED = map(int, one("badge.out", r"minted (\d+) redeemed on ethereum (\d+)"))
assert one("zero_root.out", r"never proven honest (\w+) broken (\w+)") == ("False", "True")
assert one("zero_root.out", r"same message again broken (\w+)") == ("False",)
assert one("zero_root.out", r"old check with zero trusted, never proven (\w+)") == ("False",)
COPIES = [m[0] for m in (re.findall(r"^copy (\w+) honest False broken True$", l) for l in read("zero_root.out")) if m]
VAULT, BUCKET, REFILL = map(int, one("limit.out", r"vault (\d+) bucket (\d+) refill per hour (\d+)"))
QUICK = int(one("limit.out", r"limit and pause after 3 hours taken (\d+) steps .+")[0])
STEPS = [int(x) for x in one("limit.out", r"limit and pause after 3 hours taken \d+ steps (.+)")[0].split()]
SLOW = int(one("limit.out", r"limit and nobody looks for 24 hours taken (\d+)")[0])

# The narration says these numbers, so they must stay as they are.
assert (A, FULL, NKEYS, NEED, SKY, WITH, DAYS, GUARD) == (4, 10, 9, 5, 4, 5, 6, 19)
assert (ETH, MINTED, REDEEMED) == (173600, 120000, 93750)
assert (HITS_BUNCHED, HITS_SPREAD, THEFT, FOUND, RAISED) == (1, 5, 23, 29, 8)
assert (VAULT, BUCKET, QUICK) == (1000, 100, 120)
assert 3 * SIGN > 2 * GUARD and COPIES == ["dan", "eve", "frank"]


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


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 4"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, way, color=LW, w=2.5):
    pts = dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
               d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]
    return line(pts, color, w)


def arrow(path, tip, d, color=LW, w=2.5):
    return drawn(path, d, color, w) + g("fade", d + 0.45, head(*tip, color, w))


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def stamp(x, y, s, good=True, w=None, fs=13):
    w = w or len(s) * fs * 0.6 + 22
    fill, ink = (LIME, G) if good else (CORAL, INK)
    return rect(x - w / 2, y - 14, w, 28, fill, 8) + bold(x, y + fs * 0.36, s, fs, ink)


def coin(x, y, r=9, fill=LIME, ink=G):
    return circle(x, y, r, fill) + circle(x, y, r * 0.55, "none", ink, 1.6)


def key(x, y, color=LW):
    """A small key, centred on (x, y), about 26 wide."""
    return (circle(x - 6, y, 6.5, "none", color, 3) + line(f"M{x + 0.5:g} {y:g} H{x + 13:g} M{x + 8:g} {y:g} V{y + 6:g} M{x + 13:g} {y:g} V{y + 6:g}", color, 3))


def keybox(x, y, bad=False, w=30, h=30):
    fill, edge, ink = (CORAL, CORAL, INK) if bad else (P, MID, LW)
    return rect(x - w / 2, y - h / 2, w, h, fill, 7, edge) + key(x - 1, y - 2, ink)


def vault(x, y, w, h, label=None, edge=LW):
    """A safe: the box, two feet and an optional label above it."""
    out = rect(x, y, w, h, P, 12, edge, 3)
    out += rect(x + 12, y + h, 16, 7, edge, 2) + rect(x + w - 28, y + h, 16, 7, edge, 2)
    if label:
        out += bold(x + w / 2, y - 8, label, 13, MUT)
    return out


def dial(x, y, r=14, color=LW):
    return circle(x, y, r, G, color, 3) + line(f"M{x - r * .6:g} {y:g} H{x + r * .6:g} M{x:g} {y - r * .6:g} V{y + r * .6:g}", color, 2.5)


def envelope(x, y, w=46, h=30, fill=LW, ink=G):
    return rect(x, y, w, h, fill, 5) + line(f"M{x + 3:g} {y + 4:g} L{x + w / 2:g} {y + h * .58:g} L{x + w - 3:g} {y + 4:g}", ink, 2)


def eye(x, y, color=CORAL):
    return (f'<path d="M{x - 13:g} {y:g} Q{x:g} {y - 12:g} {x + 13:g} {y:g} Q{x:g} {y + 12:g} {x - 13:g} {y:g} Z" fill="{P}" stroke="{color}" stroke-width="2.2"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="4.5" fill="{color}"/>')


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- card 1: cover ----------
pile = "".join(coin(x, y, 11) for x, y in ((152, 160), (178, 164), (204, 160), (165, 141), (191, 141), (178, 121)))
figs["Cover"] = both(
    g("up", 0.1, vault(112, 66, 132, 118)),
    g("fade", 0.4, dial(178, 92, 15)),
    g("pop", 0.6, pile),
    g("slide", 1.0, g("fade", 1.0, stamp(66, 40, "stolen keys", False, 108))),
    arrow("M70 56 C74 90 86 96 106 100", (108, 101, "r"), 1.4, CORAL),
    g("slide2", 1.5, stamp(291, 40, "fake record", False, 108)),
    arrow("M288 56 C286 90 272 96 250 100", (248, 101, "l"), 1.9, CORAL),
    g("up", 2.0, stamp(178, 236, "bad default", False, 108)),
    arrow("M178 220 V198", (178, 194, "u"), 2.4, CORAL),
    cap("Three ways through the door.", 2.7),
)

# ---------- card 2: the puzzle ----------
t_lockmint, t_lock, t_get, t_never, t_back, t_cant, t_where = (
    T(2, "lock and mint", 0.6), T(2, "locks four", 2.2), T(2, "gets four", 4.0), T(2, "Nobody ever", 5.6),
    T(2, "comes back", 7.4), T(2, "cannot pay", 8.6), T(2, "Where did", 9.8))


def slot(i):
    """Place of coin i (0 to 9) inside the vault: two rows of five."""
    return 196 + (i % 5) * 29, 132 + (i // 5) * 32


# Bob's and Carol's coins start inside; Alice's move in. After the drain only LEFT coins stay.
keep = [8, 9]
assert len(keep) == LEFT and min(keep) >= A
gone = [i for i in range(FULL) if i not in keep]


def stored(i):
    if i >= A:
        return coin(*slot(i))
    t = t_lock + 0.15 + 0.12 * i
    return move(t_lock, t, 48 - slot(i)[0], 100 - slot(i)[1], coin(*slot(i)))


stay = "".join(stored(i) for i in keep)
leaving = "".join(g("out", t_back + 0.35 + 0.08 * k, stored(i)) for k, i in enumerate(gone))
flyers = "".join(
    during(t_back + 0.35 + 0.08 * k, t_back + 1.2 + 0.08 * k,
           g("move", t_back + 0.35 + 0.08 * k, coin(348, 62 + (k % 4) * 6, 8, CORAL, INK),
             f";--dx:{slot(i)[0] - 348}px;--dy:{slot(i)[1] - 62 - (k % 4) * 6}px"))
    for k, i in enumerate(gone))
figs["VaultShort"] = both(
    g("fade", 0.2, rect(8, 68, 80, 58, P, 10, LW) + bold(48, 92, "Alice", 15)),
    g("fade", 0.2, vault(172, 108, 172, 84, "vault on chain A")),
    g("fade", 0.3, stay + leaving), flyers,
    g("pop", t_get, rect(8, 138, 80, 44, LIME, 10) + bold(48, 157, f"{A} wrapped", 13, G) + bold(48, 174, "ether", 13, G)),
    g("pop", t_never, stamp(48, 204, "wallet safe", True, 88, 12)),
    g("out", t_lock + 0.5, bold(258, 224, f"{FULL - A} ether", 16, LW)),
    during(t_lock + 0.75, t_back + 1.1, bold(258, 224, f"{FULL} ether", 16, LW)),
    g("fade", t_back + 1.35, bold(258, 224, f"{LEFT} ether left", 16, CORAL)),
    arrow("M92 160 C120 160 140 150 166 150", (168, 150, "r"), t_back, MID, 3),
    g("pop", t_cant, stamp(131, 122, "\u2717 can't pay", False, 82, 12)),
    g("pop", t_where, bold(128, 236, "?", 44, CORAL)),
    cap("Where did it go?", t_where + 0.2, color=CORAL),
)

# ---------- card 4: a vault that obeys messages ----------
t_see, t_open, t_burn, t_dep, t_door, t_rich = (
    T(4, "cannot see", 0.5), T(4, "opens when", 2.0), T(4, "wrapped coins", 3.2), T(4, "Everyone's", 4.6),
    T(4, "one door", 5.6), T(4, "rich target", 8.0))
pile4 = "".join(coin(236 + c * 22, 170 - r * 20, 9) for r, n in ((0, 5), (1, 4), (2, 3)) for c in [x + r * 0.5 for x in range(n)])
figs["VaultDoor"] = both(
    bold(58, 30, "chain B", 14, MUT), bold(276, 30, "chain A", 14, MUT),
    g("fade", 0.2, rect(8, 42, 100, 170, P, 12, MID)),
    g("fade", 0.2, vault(196, 48, 156, 156, edge=LW)),
    g("fade", t_see, line("M150 42 V212", CORAL, 3, True) + eye(150, 62) + line("M136 74 L164 50", CORAL, 3)),
    g("fade", t_dep, pile4) + g("fade", t_dep, bold(274, 196, "everyone's coins", 12, LIME)),
    g("fade", t_burn, coin(58, 92, 17, CORAL, INK) + bold(58, 130, "wrapped coin", 12, LW) + bold(58, 146, "burned", 12, CORAL)),
    move(t_burn + 0.4, t_burn + 0.6, -178, 0, envelope(211, 64)),
    g("pop", max(t_open, t_burn) + 1.4, stamp(274, 107, "\u2713 message ok", True, 112, 12)),
    g("fade", 0.3, dial(326, 80, 13)),
    g("pop", t_door, circle(326, 80, 22, "none", LIME, 3)),
    g("pop", t_rich, eye(34, 240)) + g("pop", t_rich + 0.2, eye(180, 240)) + g("pop", t_rich + 0.4, eye(326, 240)),
    cap("One door guards the whole pile.", t_rich + 0.3, color=CORAL),
)

# ---------- card 5: five of nine ----------
t_serve, t_nine, t_five, t_march, t_ctl, t_two, t_eth, t_more = (
    T(5, "served", 0.5), T(5, "Nine validators", 2.2), T(5, "any five", 3.6), T(5, "In March", 5.4),
    T(5, "controlled five", 6.8), T(5, "Two forged", 8.4), T(5, "took one hundred", 9.6), T(5, "and more", 12.5))
KX = [28 + 38 * i for i in range(NKEYS)]
keys5 = "".join(g("pop", t_nine + 0.08 * i, keybox(x, 66) + bold(x, 100, f"V{i + 1}", 12, MUT)) for i, x in enumerate(KX))
bad5 = "".join(g("pop", t_ctl + 0.22 * i, keybox(KX[i], 66, True)) for i in range(NEED))
SX = [108 + 36 * i for i in range(NEED)]
slots5 = "".join(rect(x - 15, 130, 30, 22, "none", 5, LW, 2, True) for x in SX)
fill5 = "".join(g("pop", t_ctl + 0.22 * i + 0.15, rect(x - 15, 130, 30, 22, CORAL, 5) + bold(x, 146, str(i + 1), 13, INK)) for i, x in enumerate(SX))
figs["FiveKeys"] = both(
    g("fade", t_serve, bold(180, 30, "Ronin bridge validators", 15, LW)),
    keys5, bad5,
    g("fade", t_five, slots5 + bold(46, 146, "need", 13, MUT) + bold(316, 146, f"of {NKEYS}", 13, MUT)),
    fill5,
    g("fade", t_two - 0.3, vault(20, 196, 100, 56, "Ronin vault")) + g("fade", t_two - 0.3, coin(50, 224) + coin(70, 224) + coin(90, 224)),
    arrow("M126 212 H196", (198, 212, "r"), t_two, CORAL),
    arrow("M126 240 H196", (198, 240, "r"), t_two + 0.3, CORAL),
    g("pop", t_eth, stamp(274, 212, f"{ETH:,} ETH", False, 138, 14)),
    g("pop", t_more, stamp(274, 244, f"+ {USDC_M:g}M USDC", False, 138, 14)),
    cap("Five signatures: the vault obeys.", t_eth + 0.6, color=CORAL),
)

# ---------- card 6: nine keys, not nine owners ----------
t_sky, t_phish, t_reach, t_four, t_months, t_help, t_perm, t_fifth = (
    T(6, "ran four", 0.8), T(6, "Phishing", 2.4), T(6, "reach them", 4.2), T(6, "Four keys", 5.4),
    T(6, "Earlier", 6.8), T(6, "help ended", 9.6), T(6, "permission stayed", 10.6), T(6, "signature five", 12.4))
sx = [34, 70, 106, 142]
others6 = "".join(keybox(x, 212, False) for x in (112, 157, 203, 248))
figs["FifthKey"] = both(
    g("fade", 0.2, rect(10, 50, 160, 86, P, 12, LW) + bold(90, 72, "Sky Mavis", 15)),
    g("fade", t_sky, "".join(keybox(x, 108) for x in sx)),
    g("fade", 0.2, rect(254, 50, 96, 86, P, 12, MID) + bold(302, 72, "Axie DAO", 14) + keybox(302, 108)),
    g("fade", 0.2, others6 + bold(180, 248, "four other validators", 12, MUT)),
    move(t_phish, t_phish + 0.2, -10, 46, envelope(20, 4, 40, 28, CORAL, INK)) + g("fade", t_phish + 0.3, bold(68, 24, "phishing", 13, CORAL, "start")),
    "".join(g("pop", t_reach + 0.2 * i, keybox(x, 108, True)) for i, x in enumerate(sx)),
    g("fade", t_months, line("M254 112 H176", MUT, 2.5, True) + head(174, 112, "l", MUT)),
    g("pop", t_months + 0.3, rect(176, 76, 72, 28, LW, 6) + bold(212, 95, "may sign", 12, G)),
    g("pop", t_help, rect(172, 116, 80, 28, MID, 8) + bold(212, 135, "help ended", 12, LW)),
    g("fade", t_perm, line("M254 112 H176", CORAL, 3.5) + head(174, 112, "l", CORAL, 3.5)),
    g("pop", t_perm + 0.2, rect(174, 148, 76, 26, CORAL, 6) + bold(212, 166, "not revoked", 12, INK)),
    g("pop", t_fifth, keybox(302, 108, True)),
    swap(t_fifth + 0.1, g("fade", t_four, stamp(90, 160, f"{SKY} of {NEED}: one short", True, 138)), stamp(90, 160, f"{WITH} of {NEED}: enough", False, 138)),
    cap("One intruder, five signatures.", t_fifth + 0.6, color=CORAL),
)

# ---------- card 7: six days ----------
t_theft, t_found, t_user, t_track, t_fbi = (
    T(7, "March twenty third", 1.0), T(7, "March twenty ninth", 3.6), T(7, "user could not", 5.4),
    T(7, "nothing tracked", 7.4), T(7, "FBI", 9.4))
DX = [26 + 44 * i for i in range(DAYS + 1)]
days = "".join(rect(x, 68, 40, 46, P, 8, MID) + bold(x + 20, 98, str(THEFT + i), 16, LW) for i, x in enumerate([x - 16 for x in DX]))
ticks = "".join(
    g("fade", t_theft + 0.3 + (t_found - t_theft - 0.3) * i / DAYS, rect(DX[i] - 16, 68, 40, 46, CORAL, 8) + bold(DX[i] + 4, 98, str(THEFT + i), 16, INK))
    for i in range(1, DAYS))
figs["SixDays"] = both(
    g("fade", 0.2, bold(180, 30, "March 2022", 15, LW) + days),
    g("pop", t_theft, rect(10, 68, 40, 46, CORAL, 8) + bold(30, 98, str(THEFT), 16, INK)),
    g("fade", t_theft + 0.2, bold(30, 136, "theft", 13, CORAL)),
    ticks,
    g("pop", t_found, rect(DX[DAYS] - 16, 68, 40, 46, LIME, 8) + bold(DX[DAYS] + 4, 98, str(FOUND), 16, G)),
    g("fade", t_found + 0.2, bold(DX[DAYS] + 4, 136, "found", 13, LIME)),
    g("fade", t_found, bold(180, 56, f"{DAYS} days unnoticed", 13, CORAL)),
    g("up", t_user, rect(194, 152, 156, 44, LW, 10) + bold(272, 171, "user: I cannot", 13, G) + bold(272, 188, "withdraw", 13, G)),
    g("up", t_track, rect(10, 152, 172, 44, P, 10, CORAL) + bold(96, 171, "outflow alarm", 13, LW) + bold(96, 188, "none", 13, CORAL)),
    g("up", t_fbi, rect(40, 212, 280, 46, P, 10, LW) + bold(180, 231, "FBI: Lazarus Group", 14, LW) + bold(180, 249, "hackers tied to North Korea", 12, MUT)),
    cap("A vault needs someone watching.", t_fbi + 0.8),
)

# ---------- card 8: the wrong record ----------
t_msgs, t_two3, t_sol, t_read, t_checked, t_never8, t_real = (
    T(8, "message bridge", 0.6), T(8, "two thirds", 2.0), T(8, "On Solana", 5.0), T(8, "system record", 6.6),
    T(8, "those checks", 7.8), T(8, "never asked", 9.4), T(8, "was real", 11.4))
dots = [(36 + 32 * (i % 10) if i < 10 else 52 + 32 * (i - 10), 44 if i < 10 else 72) for i in range(GUARD)]
guard_dots = "".join(circle(x, y, 11, P, MID, 2) for x, y in dots)
signed = "".join(g("pop", t_two3 + 0.09 * i, circle(x, y, 11, LIME)) for i, (x, y) in enumerate(dots[:SIGN]))
figs["WrongRecord"] = both(
    g("fade", t_msgs, guard_dots),
    signed,
    g("fade", t_two3 + 0.6, bold(180, 102, f"{SIGN} of {GUARD} Guardians must sign", 13, LIME)),
    g("fade", t_sol, rect(100, 116, 160, 40, LW, 10) + bold(180, 141, "Solana contract", 14, G)),
    g("up", t_read, rect(10, 192, 156, 64, P, 10, LIME, 2.5) + bold(88, 212, "system record", 13, LW) + txt(88, 232, "written by chain", 12, MUT)),
    g("fade", t_checked, bold(88, 249, "\u2713 checked", 13, LIME)),
    g("out", t_never8 + 0.3, arrow("M140 158 L100 186", (97, 188, "l"), t_read + 0.3, LIME)),
    g("fade", t_never8, bold(302, 140, "which one?", 14, CORAL) + bold(302, 158, "never asked", 13, CORAL)),
    g("up", t_never8 + 0.2, rect(194, 192, 156, 64, P, 10, CORAL, 2.5) + bold(272, 212, "a lookalike", 13, CORAL) + txt(272, 232, "made by anyone", 12, MUT)),
    g("fade", t_real, bold(272, 249, "\u2713 checked", 13, CORAL)),
    arrow("M220 158 L260 186", (263, 188, "r"), t_never8 + 0.5, CORAL),
    cap("It trusted whatever it was handed.", t_real + 0.5, color=CORAL),
)

# ---------- card 9: unbacked mint ----------
t_made, t_noguard, t_bel, t_mint, t_nothing, t_sent, t_real9, t_jump = (
    T(9, "faked that", 1.8), T(9, "No Guardian", 3.8), T(9, "yet the contract", 5.0), T(9, "minted", 6.0),
    T(9, "Nothing was locked", 8.6), T(9, "Ninety three", 9.8), T(9, "for real ether", 12.6), T(9, "A backer", 14.2))
figs["UnbackedMint"] = both(
    bold(84, 22, "Solana", 14, MUT), bold(276, 22, "Ethereum", 14, MUT),
    g("fade", 0.2, line("M180 14 V256", MID, 2, True)),
    g("up", t_made, rect(12, 34, 144, 44, P, 10, CORAL, 2.5) + bold(84, 53, "fake record", 13, CORAL) + txt(84, 70, "made by attacker", 12, MUT)),
    g("pop", t_bel, stamp(84, 98, "\u2713 accepted", False, 100)),
    g("pop", t_noguard, stamp(84, 132, f"signed: 0 of {GUARD}", False, 126)),
    g("fade", 0.3, vault(204, 122, 144, 76, "Portal vault")),
    g("fade", 0.4, "".join(coin(232 + 22 * i, 148) for i in range(5)) + "".join(coin(232 + 22 * i, 171) for i in range(5))),
    g("pop", t_mint, rect(12, 154, 144, 58, CORAL, 10) + bold(84, 178, f"+{MINTED:,}", 18, INK) + bold(84, 199, "wrapped ether", 13, INK)),
    g("pop", t_nothing, bold(276, 56, "locked for it:", 13, MUT) + bold(276, 80, "nothing", 18, CORAL)),
    arrow("M158 172 H198", (200, 172, "r"), t_sent, CORAL, 3),
    g("fade", t_sent + 0.3, bold(84, 236, f"{REDEEMED:,} sent", 13, CORAL) + bold(84, 253, "to Ethereum", 13, CORAL)),
    during(t_real9, t_jump + 0.3, "".join(circle(232 + 22 * i, y, 9, P, CORAL, 2, True) for i in range(1, 5) for y in (148, 171))),
    during(t_real9, t_jump, bold(276, 222, "real ether gone", 13, CORAL)),
    g("fade", t_jump, "".join(coin(232 + 22 * i, y) for i in range(1, 5) for y in (148, 171))),
    g("pop", t_jump + 0.2, stamp(276, 247, "refilled", True, 80)),
    cap("Coins minted from nothing.", t_jump + 0.8, color=CORAL),
)

# ---------- card 10: the zero root ----------
t_acc, t_roots, t_never10, t_setup, t_june, t_any = (
    T(10, "proven under", 0.8), T(10, "Merkle roots", 2.8), T(10, "never proven", 4.0), T(10, "At setup", 6.2),
    T(10, "June", 8.2), T(10, "any new message", 11.0))
figs["ZeroRoot"] = both(
    g("fade", 0.2, bold(96, 30, "message", 13, MUT) + bold(96, 46, "proven under", 13, MUT)),
    g("fade", 0.2, bold(286, 30, "trusted", 13, MUT) + bold(286, 46, "roots", 13, MUT)),
    g("up", t_acc, rect(10, 58, 172, 36, P, 8, MID) + txt(20, 81, "pay bob", 13, LW, "start", True) + txt(172, 81, "0x9a3f", 13, LIME, "end", True)),
    g("fade", t_roots, rect(226, 58, 120, 36, P, 8, MID) + txt(286, 81, "0x9a3f \u2713", 14, LIME, code=True)),
    g("up", t_never10 - 0.4, rect(10, 126, 172, 36, P, 8, CORAL) + txt(20, 149, "pay mallory", 13, LW, "start", True)),
    g("fade", t_never10 + 0.3, bold(96, 180, "never proven", 12, CORAL)),
    g("pop", t_never10 + 0.5, txt(172, 149, "0x00", 14, CORAL, "end", True, 600)),
    g("pop", t_setup, rect(226, 126, 120, 36, LW, 8) + txt(286, 149, "0x00 \u2713", 14, G, code=True, weight=600)),
    g("fade", t_setup + 0.3, bold(286, 180, "set at setup", 12, LW)),
    g("pop", t_june, stamp(180, 214, "June 2022 upgrade", False, 148)),
    arrow("M184 144 H218", (222, 144, "r"), t_june + 0.6, CORAL, 3.5),
    g("pop", t_any, stamp(180, 251, "\u2713 pay mallory runs", False, 168, 14)),
    cap("Missing meant trusted.", t_any + 0.6, color=CORAL),
)

# ---------- card 11: the crowd ----------
t_first, t_nokey, t_copy, t_addr, t_send, t_same, t_new, t_hund, t_back = (
    T(11, "used the flaw", 2.0),
    T(11, "No key", 6.4), T(11, "copied that theft", 3.0), T(11, "own address", 4.4), T(11, "sent it", 5.6),
    T(11, "same message", 6.6), T(11, "new address makes", 8.2), T(11, "Hundreds", 10.4), T(11, "sent funds back", 12.6))


def msg(x, y, who, w=104, bad=True):
    fill, edge = (P, CORAL) if bad else (P, MID)
    return rect(x, y, w, 30, fill, 7, edge) + txt(x + w / 2, y + 20, "pay " + who, 13, LW, code=True)


cx = [10, 128, 246]
copies = "".join(
    move(t_copy + 0.35 * i, t_addr + 0.25 * i, 128 - x, 58 - 126, msg(x, 126, who))
    for i, (x, who) in enumerate(zip(cx, COPIES)))
ticks11 = "".join(g("pop", max(t_new, t_send + 0.6) + 0.2 * i, stamp(x + 52, 174, "\u2713 runs", False, 76, 12)) for i, x in enumerate(cx))
crowd = "".join(g("pop", t_hund + 0.02 * i, circle(16 + 13 * (i % 26), 208 + 16 * (i // 26), 5, CORAL)) for i in range(52))
figs["CopyCrowd"] = both(
    g("fade", t_nokey, bold(180, 24, "no key needed", 13, MUT)),
    g("up", t_first, msg(128, 58, "thief") + bold(180, 50, "the first theft", 12, CORAL)),
    g("pop", t_first + 0.6, stamp(262, 73, "\u2713 runs", False, 60, 12)),
    copies, ticks11,
    g("shake", t_same + 0.3, g("fade", t_same, stamp(76, 73, "replay: no", True, 88, 12))),
    crowd,
    arrow("M250 252 H116", (112, 252, "l"), t_back, LIME, 3),
    g("fade", t_back, bold(303, 257, "some returned", 13, LIME)),
    g("fade", t_hund + 0.8, bold(56, 257, "vault", 14, LW)),
    cap("Each new address: a new message.", t_new + 0.6, y=286, color=CORAL, fs=14),
)

# ---------- card 12: audit and watchers ----------
t_risky, t_audit, t_watch, t_key, t_nosig, t_quiet, t_sol12 = (
    T(12, "risky change", 0.4), T(12, "audit was running", 1.8), T(12, "Watchers", 3.8), T(12, "signing key", 5.4),
    T(12, "needed no signature", 7.0), T(12, "stayed quiet", 8.8), T(12, "Solidity short", 10.0))
figs["MissedWatch"] = both(
    g("fade", t_audit, rect(10, 46, 250, 40, P, 10, LIME) + bold(72, 71, "audit running", 13, LIME)),
    move(t_risky, t_risky + 0.4, -90, 0, rect(150, 53, 100, 26, CORAL, 6) + bold(200, 71, "the change", 13, INK)),
    g("fade", t_audit + 0.6, bold(72, 32, "May, June 2022", 12, MUT)),
    arrow("M264 66 H290", (292, 66, "r"), t_audit + 0.8, CORAL),
    g("pop", t_audit + 1.2, stamp(322, 66, "live", False, 46, 13)),
    g("up", t_watch, rect(10, 112, 340, 70, P, 12, MID) + eye(46, 147, LIME) + bold(46, 174, "Watchers", 12, MUT)),
    g("fade", t_key, keybox(130, 143, w=40, h=34) + bold(130, 174, "signing key", 12, LW) + drawn("M62 147 H106", t_key, LIME, 2.5)),
    g("pop", t_key + 0.6, stamp(200, 143, "\u2713 safe", True, 66, 13)),
    g("fade", t_nosig, bold(284, 174, "no signature", 12, CORAL)),
    move(t_nosig, t_nosig + 0.2, -250, 0, envelope(260, 128, 48, 30, CORAL, INK)),
    g("pop", t_quiet, bold(284, 120 - 2, "bug", 13, CORAL)),
    g("pop", t_quiet + 0.2, stamp(180, 208, "no alarm", False, 92, 13)),
    g("up", t_sol12, rect(30, 232, 300, 28, P, 8, LW) + bold(180, 251, "Solidity: What breaks smart contracts?", 12, LW)),
    cap("Each check had a blind spot.", t_sol12 + 0.6, y=284),
)

# ---------- card 13: separate owners ----------
t_part, t_count, t_one, t_prot, t_sep, t_fiveb, t_raise, t_added = (
    T(13, "several keys", 0.8), T(13, "count the owners", 2.8), T(13, "one break in", 4.4), T(13, "protects nothing", 6.2),
    T(13, "Nine separate", 7.8), T(13, "five break ins", 9.4), T(13, "eight of nine", 11.6), T(13, "added validators", 13.4))
kx = [30 + 37.5 * i for i in range(NKEYS)]
top = "".join(keybox(x, 70) for x in kx)
bottom = "".join(g("fade", t_sep + 0.08 * i, rect(x - 17, 154, 34, 40, "none", 8, LW, 2) + keybox(x, 174)) for i, x in enumerate(kx))
figs["SeparateHands"] = both(
    g("fade", t_part, top),
    g("fade", t_count, rect(kx[0] - 18, 49, kx[WITH - 1] - kx[0] + 36, 42, "none", 10, LW, 2.5, True) + bold((kx[0] + kx[WITH - 1]) / 2, 40, "one owner reaches five", 13, LW)),
    arrow(f"M{(kx[0] + kx[WITH - 1]) / 2:g} 118 V96", ((kx[0] + kx[WITH - 1]) / 2, 94, "u"), t_one, CORAL, 3),
    "".join(g("pop", t_one + 0.5 + 0.08 * i, keybox(kx[i], 70, True)) for i in range(WITH)),
    g("pop", t_prot, stamp(284, 114, f"{HITS_BUNCHED} break in: \u2717", False, 118)),
    bottom,
    "".join(g("pop", t_fiveb + 0.3 * i, line(f"M{kx[i]:g} 219 V201", CORAL, 3) + head(kx[i], 198, "u", CORAL, 3)) for i in range(HITS_SPREAD)),
    g("pop", t_fiveb + 1.5, stamp(284, 214, f"{HITS_SPREAD} break ins", True, 112)),
    g("fade", t_fiveb, bold(kx[2], 238, "each one separate", 12, CORAL)),
    g("up", t_raise, rect(30, 250, 140, 34, P, 8, LIME) + bold(100, 272, f"need {RAISED} of {NKEYS}", 13, LIME)),
    g("up", t_added, rect(190, 250, 140, 34, P, 8, LIME) + bold(260, 272, "more validators", 13, LIME)),
)

# ---------- card 14: light client ----------
t_light, t_cons, t_group, t_ibc, t_drop, t_bug = (
    T(14, "light client", 0.4), T(14, "own consensus", 1.6), T(14, "small group's", 3.4), T(14, "protocol called", 5.8),
    T(14, "drops the committee", 7.6), T(14, "code can still", 9.0))
heads = "".join(
    g("fade", 0.4 + 0.2 * i, rect(12 + 62 * i, 52, 48, 42, P, 8, LW) + bold(36 + 62 * i, 78, f"#{i + 1}", 14, LW)
      + (line(f"M{60 + 62 * (i - 1):g} 73 H{12 + 62 * i:g}", MID, 3) if i else ""))
    for i in range(3))
votes = "".join(g("pop", t_cons + 0.15 * i, circle(24 + 62 * (i // 3) + 12 * (i % 3), 106, 5, LIME)) for i in range(9))
figs["LightClient"] = both(
    bold(96, 34, "the other chain", 13, MUT), bold(285, 34, "this chain", 13, MUT),
    heads, votes,
    g("fade", t_light, rect(232, 46, 108, 66, LW, 10) + bold(286, 72, "light client", 14, G) + txt(286, 94, "checks votes", 12, G)),
    arrow("M196 73 H226", (228, 73, "r"), t_cons + 0.3, LIME, 3),
    g("fade", t_group - 0.4, rect(12, 142, 176, 66, "none", 10, CORAL, 2, True) + bold(100, 162, "small committee", 13, CORAL)
      + "".join(keybox(40 + 40 * i, 186, False, 28, 26) for i in range(4))),
    g("pop", t_group + 0.6, stamp(232, 176, "not enough", False, 112, 12)),
    g("pop", t_ibc, stamp(266, 130, "IBC", True, 58, 15)),
    g("fade", t_drop, line("M22 208 L178 144", CORAL, 5)),
    g("pop", t_bug, rect(232, 222, 108, 36, P, 10, CORAL) + bold(286, 245, "code bugs?", 13, CORAL)),
    g("fade", t_bug + 0.3, line("M320 220 V116", CORAL, 2.5, True) + head(320, 115, "u", CORAL)),
    cap("No committee. Still check code.", t_bug + 0.8, y=284),
)

# ---------- card 15: a speed limit ----------
t_bucket, t_big, t_toy, t_holds, t_pause, t_gone, t_nobody = (
    T(15, "bucket that", 0.6), T(15, "bigger than", 2.8), T(15, "toy bridge", 5.0), T(15, "holds one hundred", 6.6),
    T(15, "Pause it", 8.0), T(15, "one hundred twenty", 9.8), T(15, "nobody looks", 11.6))
BASE, SC = 232, 0.34   # y of the chart's floor, pixels per coin
hx = [66, 108, 150]
bars = "".join(
    g("up", t_pause - 0.9 + 0.3 * i, rect(x, BASE - max(v * SC, 4), 30, max(v * SC, 4), CORAL, 3)
      + bold(x + 15, BASE - max(v * SC, 4) - 7, str(v), 13, LW) + txt(x + 15, BASE + 16, f"hr {i + 1}", 12, MUT))
    for i, (x, v) in enumerate(zip(hx, STEPS)))
figs["SpeedLimit"] = both(
    g("fade", t_bucket, f'<path d="M20 38 L32 112 H108 L120 38" fill="{P}" stroke="{LW}" stroke-width="3" stroke-linejoin="round"/>'
      + "".join(coin(x, y, 9) for x, y in ((48, 98), (70, 98), (92, 98), (59, 80), (81, 80)))
      + bold(70, 30, f"bucket: {BUCKET}", 13, LIME) + txt(70, 132, f"+{REFILL} an hour", 12, MUT)),
    g("fade", t_toy, vault(248, 46, 96, 70, "vault") + bold(296, 88, f"{VAULT:,}", 18, LW)),
    move(t_big, t_big + 0.2, 90, 0, stamp(178, 68, f"take {VAULT:,}", False, 96, 13)),
    g("shake", t_big + 1.0, g("fade", t_big + 0.8, stamp(178, 104, "refused", True, 92, 13))),
    g("fade", t_holds, line(f"M58 {BASE} H190", MID, 2)),
    bars,
    g("pop", t_pause, stamp(216, 214, "pause", True, 58, 13)),
    g("pop", t_gone, rect(252, 142, 96, 56, P, 10, LIME) + bold(300, 165, f"{QUICK} gone", 15, LIME) + txt(300, 186, "after 3 hours", 12, MUT)),
    g("pop", t_nobody, rect(252, 206, 96, 56, P, 10, CORAL) + bold(300, 229, f"{SLOW} gone", 15, CORAL) + txt(300, 250, "after 24 hours", 12, MUT)),
    cap("It buys time. Someone must use it.", t_nobody + 0.7, y=286, fs=14),
)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures")
