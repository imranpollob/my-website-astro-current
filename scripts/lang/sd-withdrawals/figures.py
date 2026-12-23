"""Generate the sd-withdrawals short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-withdrawals/figures.py src/components/shorts/figures/sd-withdrawals
Every amount, fee, count and size comes from sims/*.out, which scripts/lang/check.py checks against real
runs. Animation timings come from the narration's word timings in
public/shorts/sd-withdrawals/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-withdrawals"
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
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402


def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


EST, STK, REL, BAT, WLK, DBL = (read(n + ".out") for n in ("estimates", "stuck", "release", "batch", "walk", "double"))
PER_DAY = int(one(EST, r"per day (\d+)")[0])
AVG = one(EST, r"average per second ([\d.]+)")[0]
PEAKX = one(EST, r"peak factor (\d+)")[0]
PEAK = one(EST, r"peak per second ([\d.]+)")[0]
SLOT = one(EST, r"slot seconds (\d+)")[0]
PER_BLOCK = int(one(EST, r"per block (\d+)")[0])
BEHIND = one(EST, r"waiting after 60 seconds (\d+)")[0]
BASE_A, BASE_B = one(STK, r"base fee (\d+) then (\d+)")
OLD_MAX, OLD_TIP = one(STK, r"old 5 max (\d+) tip (\d+)")
SIX_MAX = one(STK, r"six seven max (\d+) tip \d+")[0]
NEW_MAX, NEW_TIP = one(STK, r"new 5 max (\d+) tip (\d+): ok.*")
BACK, GOT, LOST = one(REL, r"release on timeout: balance (\d+) wallet (\d+), exchange lost (\d+)")
SEP = int(one(BAT, r"five alone (\d+)")[0])
BATCHED = int(one(BAT, r"five batched (\d+)")[0])
ONE = int(one(BAT, r"one payment (\d+)")[0])
EACH = one(BAT, r"each in batch (\d+)")[0]
KEY, AMT = one(WLK, r"request key (\S+) amount (\d+)")
NONCE = one(WLK, r"nonce (\d+), saved hash A")[0]
AFTER = one(WLK, r"hash B final: posted, balance (\d+) available \d+")[0]
BAL, AVAIL = one(WLK, r"held: balance (\d+) available (\d+)")
NONCES, TWICE = one(DBL, r"first design, reply lost: nonces (.*) paid (\d+)")
N1, N2 = NONCES.split()                       # the lost reply: the first nonce and the fresh one
C1, C2, C3 = one(read("counter.out"), r"counter: handed out (\d+) and (\d+), next is (\d+), both run")
S1, S2, S3 = one(STK, r"new 5 max \d+ tip \d+: ok, next block takes (\d+) (\d+) (\d+)")
LOCK, BUMP = _facts.ADDRESS_LOCK_HOURS, _facts.GETH_PRICE_BUMP


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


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


def env(x, y, w, h, top, sub=None, fill=LW, ink=G):
    """A signed transaction drawn as an envelope; (x, y) is its top left corner."""
    out = rect(x, y, w, h, fill, 7) + line(f"M{x + 4:g} {y + 4:g} L{x + w / 2:g} {y + 15:g} L{x + w - 4:g} {y + 4:g}", ink, 1.8)
    out += txt(x + w / 2, y + (h - 17 if sub else h - 8), top, 13, ink, weight=600)
    if sub:
        out += txt(x + w / 2, y + h - 4, sub, 12, ink)
    return out


def join(*parts):
    return "\n".join(parts)


# ---------- the one diagram: five stations ----------
SX = [8 + 70 * i for i in range(5)]
FINAL = ["gate", "hold", "sign", "send", "settle"]
FIRST = ["check", None, "sign", "send", "subtract"]


def strip(names, built, lit=(), y=8):
    """names per slot; slots in built are solid, the rest dashed. lit is [(slot, time)]."""
    out = []
    for i, x in enumerate(SX):
        if i < 4:
            out.append(line(f"M{x + 62} {y + 16} H{x + 70}", MID, 3))
        if i in built:
            out.append(rect(x, y, 62, 32, P, 8, MID) + txt(x + 31, y + 21, names[i], 13, LW, weight=600))
        else:
            out.append(rect(x, y, 62, 32, "none", 8, MID, 2, True))
            if names[i]:
                out.append(txt(x + 31, y + 21, names[i], 13, MUT))
    for i, t in lit:
        out.append(g("fade", t, rect(SX[i], y, 62, 32, LIME, 8) + txt(SX[i] + 31, y + 21, names[i], 13, G, weight=600)))
    return join(*out)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(106, 14, 148, 42, LIME, 12) + txt(180, 41, "Withdraw " + AMT, 17, G, weight=600)),
    drawn("M180 58 V78 m-7 -7 l7 7 l7 -7", 0.6, LIME, 3),
    g("fade", 0.8, strip(FINAL, range(5), y=84)),
    g("up", 1.2, env(78, 150, 62, 46, f"nonce {S3}") + env(150, 150, 62, 46, f"nonce {S2}") + env(222, 150, 62, 46, f"nonce {S1}", fill=CORAL, ink=INK)),
    g("fade", 1.6, line("M292 140 V208", CORAL, 4) + rect(300, 148, 52, 52, P, 8, LW) + txt(326, 179, "block", 13, LW)),
    g("fade", 2.0, txt(180, 230, "one stuck payment stops the line", 14, MUT)),
    cap("send it once, and only once", 2.3, y=272, fs=17),
)

# ---------- 2 Alice taps Withdraw ----------
t_has, t_tap, t_wal, t_sign, t_chain, t_final, t_back = (
    T(2, "Alice has", 0.3), T(2, "She taps", 2.4), T(2, "own wallet", 4.4), T(2, "must sign", 6.2),
    T(2, "on a chain", 8.0), T(2, "final there", 9.4), T(2, "nobody can take", 10.6))
figs["AliceWithdraws"] = join(
    g("up", t_has, rect(10, 10, 160, 76, P, 12, LW) + txt(90, 34, "Alice at the exchange", 13, MUT)
      + txt(90, 70, BAL, 30, LW, weight=600)),
    g("up", t_has + 0.3, rect(32, 96, 116, 34, P, 9, LIME) + txt(90, 118, "Withdraw " + AMT, 14, LW, weight=600)),
    g("fade", t_tap, rect(32, 96, 116, 34, LIME, 9) + txt(90, 118, "Withdraw " + AMT, 14, G, weight=600)),
    g("up", t_wal, rect(190, 10, 160, 76, P, 12, MID) + txt(270, 34, "her own wallet", 13, MUT)),
    g("fade", t_chain + 0.8, txt(270, 70, AMT, 30, LIME, weight=600)),
    g("up", t_sign, rect(10, 160, 130, 50, LW, 10) + txt(75, 190, "exchange signs", 13, G, weight=600)),
    drawn("M90 132 V156 m-7 -8 l7 8 l7 -8", t_sign, LIME, 3),
    g("fade", t_chain - 0.2, line("M180 232 H350", MID, 3) + rect(180, 170, 50, 50, MID, 8) + rect(240, 170, 50, 50, MID, 8)
      + rect(300, 170, 50, 50, LW, 8) + txt(265, 248, "the chain", 13, MUT)),
    drawn("M142 185 H174 m-8 -7 l8 7 l-8 7", t_chain - 0.1, LIME, 3),
    g("pop", t_chain + 0.2, move(t_chain + 0.3, -240, -2, circle(325, 195, 18, LIME, G) + txt(325, 200, AMT, 14, G, weight=600))),
    g("pop", t_final, pill(292, 136, 58, 26, "final", LIME, LIME, G, 13)),
    g("pop", t_back, pill(16, 228, 124, 34, "undo", P, CORAL, CORAL, 14) + cross(122, 245, 7)),
    cap("money that leaves does not come back", t_back + 0.8),
)

# ---------- 3 four needs ----------
needs = [("only the real Alice asks", T(3, "Only the real Alice", 1.2)),
         ("never more than she has", T(3, "cannot send more", 3.0)),
         ("one request pays once", T(3, "One request pays", 4.8)),
         ("does not hang for hours", T(3, "should not hang", 6.6))]
t_safe = T(3, "Safety comes before", 8.6)
parts = []
for i, (s, t) in enumerate(needs):
    y = 14 + 52 * i
    safe = i < 3
    parts.append(g("up", t, rect(14, y, 332, 42, P, 10, MID) + circle(40, y + 21, 13, LIME if safe else MUT)
                   + txt(40, y + 26, i + 1, 14, G, weight=600) + txt(64, y + 26, s, 15, LW, "start", weight=600)))
    if safe:
        parts.append(g("fade", t_safe, rect(14, y, 332, 42, "none", 10, LIME, 3)))
parts += [g("pop", t_safe, pill(40, 228, 120, 32, "safety first", LIME, LIME, G, 14)),
          g("fade", t_safe + 0.4, txt(190, 249, "then", 14, MUT) + pill(220, 228, 100, 32, "speed", P, MUT, MUT, 14)),
          cap("the requirements", t_safe + 0.9, color=LIME)]
figs["FourNeeds"] = join(*parts)

# ---------- 4 one hot wallet ----------
t_made, t_day, t_one, t_peak, t_blk, t_wal = (
    T(4, "made up", 0.3), T(4, "withdrawals a day", 2.0), T(4, "about one a second", 4.0), T(4, "Say the peak", 5.6),
    T(4, "about seventy", 8.0), T(4, "one hot wallet", 12.0))
cells = []
for i in range(PER_BLOCK):
    cells.append(g("fade", t_blk + 0.02 * i, rect(19 + (i % 23) * 14, 136 + (i // 23) * 14, 11, 10, LW, 2)))
figs["OneWallet"] = join(
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_day, txt(180, 50, f"{PER_DAY:,} a day", 22, LW, weight=600)),
    g("up", t_one, txt(180, 80, f"about {AVG} a second", 16, LW)),
    g("up", t_peak, txt(180, 108, f"peak ×{PEAKX}: {PEAK} a second", 16, LIME, weight=600)),
    *cells,
    g("fade", t_blk + 0.5, txt(180, 194, f"{PER_BLOCK} arrive in one {SLOT} second block", 14, LW, weight=600)),
    drawn("M180 202 V220 m-7 -7 l7 7 l7 -7", t_wal - 0.3, LIME, 3),
    g("pop", t_wal, rect(100, 224, 160, 42, CORAL, 10) + txt(180, 251, "one hot wallet", 16, INK, weight=600)),
    cap("they all leave from one address", t_wal + 0.6),
)

# ---------- 5 the first design ----------
t_chk, t_sig, t_snd, t_low, t_fine = (T(5, "checks Alice's balance", 1.4), T(5, "signer signs", 3.2), T(5, "sends it to a node", 4.8),
                                      T(5, "lowers her balance", 6.4), T(5, "easy to build", 8.2))
nodebox = rect(212, 122, 100, 54, LW, 10) + txt(262, 146, "node", 15, G, weight=600) + txt(262, 166, "to the chain", 12, G)
bal = lambda t_swap, a, b: (rect(8, 212, 344, 44, P, 10, LW) + txt(24, 240, "Alice's balance", 14, MUT, "start")
                            + g("out", t_swap, txt(336, 242, a, 22, LW, "end", weight=600))
                            + g("fade", t_swap + 0.3, txt(336, 242, b, 22, LIME, "end", weight=600)))
ex = env(SX[3] + 2, 56, 58, 40, AMT)
ex = move(t_sig, SX[0] - SX[2], 0, move(t_snd, SX[2] - SX[3], 0, ex))
figs["FirstDesign"] = join(
    strip(FIRST, {0, 2, 3, 4}, [(0, t_chk), (2, t_sig), (3, t_snd), (4, t_low)]),
    g("fade", t_chk, ex),
    g("fade", t_snd - 0.2, nodebox),
    drawn("M249 98 V118 m-6 -6 l6 6 l6 -6", t_snd + 0.5, LIME, 3),
    g("fade", t_chk - 0.3, bal(t_low, BAL, AFTER)),
    g("fade", t_fine, txt(100, 156, "four steps", 16, LW, weight=600)),
    cap("fine on a quiet day", t_fine + 0.8),
)

# ---------- 6 a lost reply ----------
t_take, t_lost, t_again, t_new, t_both, t_run, t_sixty = (
    T(6, "node takes", 0.4), T(6, "reply is lost", 2.0), T(6, "tries again", 3.8), T(6, "fresh transaction", 5.2),
    T(6, "Both are valid", 9.6), T(6, "both run", 10.8), T(6, "sixty coins", 12.0))
figs["LostReply"] = join(
    strip(FIRST, {0, 2, 3, 4}, [(3, t_take)]),
    rect(212, 52, 100, 46, LW, 10), txt(262, 80, "node", 15, G, weight=600),
    g("out", t_new, g("fade", t_take, move(t_take + 0.1, -124, 0, env(144, 54, 62, 42, f"nonce {N1}")))),
    during(t_lost, t_new, line("M236 100 V112 H132 m10 -8 l-10 8 l10 8", CORAL, 3, True)),
    during(t_lost + 0.4, t_new, cross(172, 112, 8)),
    g("pop", t_lost + 0.4, txt(276, 116, "reply lost", 13, CORAL, weight=600)),
    g("pop", t_again, pill(8, 100, 112, 30, "try again", P, CORAL, LW, 13)),
    g("out", t_run - 0.2, g("fade", t_new + 0.3, move(t_new + 0.6, -124, 0, env(144, 54, 62, 42, f"nonce {N2}", fill=CORAL, ink=INK)))),
    g("up", t_both, rect(140, 128, 206, 92, P, 10, MID) + txt(243, 147, "one block", 13, MUT)),
    g("pop", t_run, env(154, 158, 84, 48, f"nonce {N1}", AMT + " coins") + env(250, 158, 84, 48, f"nonce {N2}", AMT + " coins", CORAL, INK)),
    g("up", t_run, rect(8, 228, 344, 40, P, 10, LW) + txt(24, 254, "Alice's wallet gets", 14, MUT, "start")),
    during(t_run + 0.2, t_sixty, txt(336, 256, AMT, 22, LW, "end", weight=600)),
    g("pop", t_sixty + 0.3, txt(336, 256, TWICE, 24, CORAL, "end", weight=600)),
    cap("one tap, paid twice", t_sixty + 0.9, color=CORAL),
)

# ---------- 8 the risk gate ----------
t_bef, t_lim, t_add, t_pwd, t_cry, t_kra, t_thief, t_react = (
    T(8, "Before any money", 0.3), T(8, "over her limit", 3.2), T(8, "a new address", 4.8), T(8, "password just change", 6.2),
    T(8, "Crypto.com", 7.6), T(8, "Kraken can hold", 11.0), T(8, "A thief", 13.6), T(8, "time to react", 15.2))


def ask(y, q, t, ans, col):
    return (g("up", t, rect(8, y, 344, 40, P, 9, MID) + txt(22, y + 25, q, 14, LW, "start", weight=600))
            + g("pop", t + 0.7, pill(264, y + 7, 78, 26, ans, col, col, G if col == LIME else INK, 13)))


figs["RiskGate"] = join(
    strip(FINAL, {0}, [(0, t_bef)]),
    g("up", t_bef + 0.3, pill(66, 48, 228, 30, f"Alice: {AMT} to a new address", LW, LW, G, 13)),
    ask(86, "over her limit?", t_lim, "no", LIME),
    ask(132, "a new address?", t_add, "yes", CORAL),
    ask(178, "password changed?", t_pwd, "no", LIME),
    g("fade", t_cry, rect(8, 132, 344, 40, "none", 9, CORAL, 3)),
    g("pop", t_cry + 0.5, rect(8, 228, 168, 40, CORAL, 10) + txt(92, 253, f"wait {LOCK} hours", 15, INK, weight=600)),
    g("fade", t_kra, txt(264, 244, "Crypto.com", 13, LW) + txt(264, 263, "Kraken, at times", 13, LW)),
    cap("a delay is a chance to notice", t_react),
)

# ---------- 9 hold and record ----------
t_hold, t_rec, t_each, t_crash, t_retry, t_find, t_none = (
    T(9, "holds the thirty", 0.8), T(9, "opens one record", 4.6), T(9, "Each later step", 8.0), T(9, "After a crash", 9.8),
    T(9, "app retries", 12.4), T(9, "finds the record", 14.2), T(9, "nothing new starts", 15.6))
cols = [(66, "balance"), (180, "held"), (294, "free")]
parts = [strip(FINAL, {0, 1}, [(1, t_hold)]),
         rect(8, 50, 344, 62, P, 12, LW) + "".join(txt(x, 70, s, 13, MUT) for x, s in cols),
         txt(66, 100, BAL, 24, LW, weight=600),
         g("out", t_hold, txt(180, 100, "0", 24, LW, weight=600) + txt(294, 100, BAL, 24, LW, weight=600)),
         g("fade", t_hold + 0.3, txt(180, 100, AMT, 24, CORAL, weight=600) + txt(294, 100, AVAIL, 24, LIME, weight=600)),
         g("up", t_rec, rect(8, 122, 344, 82, LW, 12) + txt(22, 144, "withdrawal record", 13, G, "start", weight=600)
           + txt(22, 170, "key " + KEY, 14, G, "start", code=True) + txt(22, 194, "amount " + AMT, 14, G, "start", code=True)),
         during(t_rec + 0.2, t_each + 0.6, pill(232, 160, 104, 30, "requested", P, P, LW, 13)),
         g("pop", t_each + 0.9, pill(232, 160, 104, 30, "held", LIME, G, G, 14)),
         g("fade", t_crash, rect(8, 122, 344, 82, "none", 12, LIME, 4)),
         g("up", t_retry, pill(14, 226, 172, 34, "retry: key " + KEY, P, LW, LW, 13)),
         drawn("M100 224 V208 m-6 7 l6 -7 l6 7", t_find, LIME, 3),
         g("pop", t_none, pill(200, 226, 152, 34, "nothing new", LIME, LIME, G, 14)),
         cap("one row per withdrawal", t_none + 0.8)]
figs["HoldRecord"] = join(*parts)

# ---------- 10 one counter ----------
t_valid, t_two, t_both, t_knock, t_instead, t_take, t_on = (
    T(10, "valid only when", 1.0), T(10, "two workers", 4.6), T(10, "hear five", 6.6), T(10, "could ever run", 8.0),
    T(10, "Instead the service", 9.6), T(10, "takes a number", 13.0), T(10, "counter moves on", 14.6))
t_take2 = t_on + 1.0
w = lambda x, s: rect(x, 52, 104, 38, P, 10, LW) + txt(x + 52, 76, s, 14, LW, weight=600)
figs["NonceCounter"] = join(
    strip(FINAL, {0, 1, 2}, [(2, t_valid)]),
    g("up", t_two, w(12, "worker one") + w(244, "worker two")),
    during(t_two + 0.4, t_instead, rect(122, 118, 116, 52, LW, 10) + txt(180, 141, "the node", 14, G, weight=600)
           + txt(180, 161, "next is " + C1, 13, G)),
    during(t_both - 0.6, t_instead, line("M64 90 L120 134", LW, 2.5, True) + line("M296 90 L240 134", LW, 2.5, True)),
    during(t_both, t_instead, pill(36, 182, 56, 32, C1, CORAL, CORAL, INK, 16) + pill(268, 182, 56, 32, C1, CORAL, CORAL, INK, 16)),
    during(t_knock, t_instead, cross(180, 196, 12) + txt(180, 232, "same nonce, only one runs", 14, CORAL, weight=600)),
    g("fade", t_instead + 0.3, rect(100, 112, 160, 76, LIME, 12) + txt(180, 134, "one counter", 14, G, weight=600)),
    during(t_instead + 0.5, t_on, txt(180, 174, "next: " + C1, 22, G, weight=600)),
    during(t_on + 0.35, t_take2 + 0.4, txt(180, 174, "next: " + C2, 22, G, weight=600)),
    g("fade", t_take2 + 0.75, txt(180, 174, "next: " + C3, 22, G, weight=600)),
    g("fade", t_take, line("M98 150 H64 V136 m-6 8 l6 -8 l6 8", LIME, 3)),
    g("pop", t_take + 0.3, pill(36, 100, 56, 30, C1, LIME, LIME, G, 16)),
    g("fade", t_take2, line("M262 150 H296 V136 m-6 8 l6 -8 l6 8", LIME, 3)),
    g("pop", t_take2 + 0.3, pill(268, 100, 56, 30, C2, LIME, LIME, G, 16)),
    g("fade", t_take2 + 0.9, txt(180, 248, "taken in one database step", 13, MUT)),
    cap("no two withdrawals share a number", t_take2 + 1.3),
)

# ---------- 11 save, then send ----------
t_sign, t_save, t_send, t_lost, t_rest, t_same, t_once, t_known = (
    T(11, "Sign once", 0.3), T(11, "Save the signed", 1.6), T(11, "only then send", 4.0), T(11, "reply is lost", 6.0),
    T(11, "service restarts", 7.2), T(11, "very same bytes", 9.0), T(11, "can run only once", 11.8), T(11, "already known", 13.6))
figs["SaveThenSend"] = join(
    strip(FINAL, {0, 1, 2, 3}, [(2, t_sign), (3, t_send)]),
    g("fade", 0.1, rect(8, 52, 150, 112, P, 12, LW) + txt(83, 72, "record", 13, MUT)),
    g("fade", t_sign, txt(83, 96, "nonce " + S1, 15, LW, weight=600)),
    g("pop", t_save + 0.2, env(40, 108, 86, 46, "saved")),
    g("fade", 0.2, rect(230, 52, 122, 112, LW, 12) + txt(291, 74, "node", 15, G, weight=600)),
    g("fade", t_send, move(t_send + 0.2, -198, 24, env(248, 84, 86, 42, "nonce " + S1, fill=LIME))),
    during(t_lost, t_same + 0.2, line("M224 148 H170 m8 -7 l-8 7 l8 7", CORAL, 3, True) + cross(196, 148, 8)),
    g("pop", t_rest, g("shake", t_rest, pill(20, 174, 126, 30, "restarted", CORAL, CORAL, INK, 13))),
    drawn("M164 134 H222 m-9 -8 l9 8 l-9 8", t_same, LIME, 3.5),
    g("pop", t_same + 0.3, txt(194, 122, "again", 13, LIME, weight=600)),
    g("pop", t_known, pill(232, 128, 118, 28, "already known", P, P, LW, 12)),
    g("up", t_once, rect(8, 216, 344, 50, P, 10, MID) + txt(24, 247, "on the chain", 14, MUT, "start")),
    g("pop", t_once + 0.3, env(248, 221, 86, 40, "one copy", fill=LIME)),
    cap("same bytes, one payment", t_known + 0.8),
)

# ---------- 12 the stuck line ----------
t_jump, t_no, t_six, t_wait, t_min, t_behind = (
    T(12, "Fees jump", 0.3), T(12, "no block can take", 2.6), T(12, "Six and seven", 4.6), T(12, "must wait", 6.2),
    T(12, "one minute stuck", 8.4), T(12, "waiting", 10.4))


def nx(x, n, mx, fill=LW, ink=G):
    return env(x, 110, 72, 56, f"nonce {n}", f"max {mx}", fill, ink)


pile = []
for i in range(30):
    pile.append(g("fade", t_min + 0.06 * i, rect(16 + (i % 10) * 17, 188 + (i // 10) * 15, 13, 11, MUT, 2)))
figs["StuckLine"] = join(
    strip(FINAL, {0, 1, 2, 3}, [(3, 0.2)]),
    rect(8, 52, 344, 40, P, 10, MID), txt(24, 77, "base fee", 14, MUT, "start"),
    g("out", t_jump + 0.2, txt(336, 79, BASE_A, 20, LW, "end", weight=600)),
    g("fade", t_jump + 0.5, txt(336, 79, BASE_B, 22, CORAL, "end", weight=600)),
    g("up", 0.3, nx(186, S1, OLD_MAX)),
    g("fade", t_no, g("shake", t_no, nx(186, S1, OLD_MAX, CORAL, INK))),
    g("up", t_six, nx(100, S2, SIX_MAX) + nx(14, S3, SIX_MAX)),
    g("fade", 0.3, line("M270 104 V172", LW, 4) + rect(286, 110, 66, 56, P, 9, LW)
      + txt(319, 143, "block", 14, LW)),
    g("pop", t_no + 0.3, cross(270, 138, 9)),
    g("fade", t_wait, txt(136, 182, "both wait too", 13, CORAL, weight=600)),
    *pile,
    g("fade", t_min, txt(352, 200, "after 1 minute", 13, MUT, "end")),
    g("pop", t_behind, txt(352, 226, f"about {round(int(BEHIND), -1)}", 18, CORAL, "end", weight=600) + txt(352, 246, "waiting", 14, CORAL, "end")
      + txt(352, 264, "made-up load", 12, MUT, "end")),
    cap("one stuck nonce stops the line", t_behind + 0.8, color=CORAL),
)

# ---------- 13 replace at the same nonce ----------
t_again, t_send, t_geth, t_lands, t_follow, t_two, t_keep, t_either = (
    T(13, "Sign number five", 0.3), T(13, "send it", 2.2), T(13, "Geth", 3.4), T(13, "Once five lands", 6.8),
    T(13, "six and seven follow", 8.0), T(13, "two hashes", 9.8), T(13, "keeps both", 11.4), T(13, "Either one", 12.8))
nq = lambda x, n, mx, fill=LW, ink=G: env(x, 92, 80, 56, f"nonce {n}", f"max {mx}", fill, ink)
figs["SameNonce"] = join(
    strip(FINAL, {0, 1, 2, 3}, [(3, 0.2)]),
    g("fade", 0.2, nq(22, S3, SIX_MAX) + nq(140, S2, SIX_MAX)),
    g("out", t_send + 0.2, nq(258, S1, OLD_MAX, CORAL, INK)),
    g("fade", t_send + 0.5, g("drop", t_send + 0.5, nq(258, S1, NEW_MAX, LIME))),
    g("fade", t_again, pill(234, 48, 118, 30, f"sign {S1} again", P, LIME, LW, 13)),
    g("pop", t_geth, rect(8, 46, 214, 36, P, 9, LW) + txt(115, 69, f"geth: both fees +{BUMP}% or more", 13, LW, weight=600)),
    g("pop", t_lands, circle(298, 163, 11, LIME) + tick(298, 163, G, 3)),
    g("pop", t_follow, circle(180, 163, 11, LIME) + tick(180, 163, G, 3)),
    g("pop", t_follow + 0.4, circle(62, 163, 11, LIME) + tick(62, 163, G, 3)),
    g("fade", t_lands, txt(352, 189, "in a block", 13, MUT, "end")),
    g("up", t_two, rect(8, 194, 344, 68, P, 12, LW) + txt(24, 214, "the record for number " + S1, 13, MUT, "start")),
    g("pop", t_two + 0.3, pill(24, 224, 146, 30, "old: hash A", P, MID, LW, 13)),
    g("pop", t_two + 0.7, pill(190, 224, 146, 30, "new: hash B", P, LIME, LW, 13)),
    g("fade", t_keep, rect(8, 194, 344, 68, "none", 12, LIME, 3.5)),
    cap("either hash may be the one that lands", t_either),
)

# ---------- 14 only the chain closes the hold ----------
t_watch, t_block, t_reorg, t_final, t_post, t_gone, t_fail = (
    T(14, "watches", 0.3), T(14, "In a block", 2.8), T(14, "reorg can", 4.6), T(14, "final and succeeded", 6.8),
    T(14, "becomes posted", 9.0), T(14, "is gone", 10.8), T(14, "If it failed", 12.2))
blk = lambda x, s, fill=LW, ink=G: rect(x, 52, 72, 46, fill, 9) + txt(x + 36, 80, s, 13, ink, weight=600)
figs["CloseHold"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(4, t_watch)]),
    g("fade", t_watch, pill(8, 60, 76, 30, "watch", P, LW, LW, 13)),
    g("pop", t_block, blk(96, "our tx", LIME)),
    g("pop", t_reorg, line("M168 75 H184", LW, 3) + blk(184, "+1", MID, LW)),
    g("pop", t_final - 0.3, line("M256 75 H272", LW, 3) + blk(272, "+2", MID, LW)),
    g("fade", t_final, pill(94, 106, 76, 28, "final", LIME, LIME, G, 14)),
    g("fade", 0.2, rect(8, 146, 344, 66, P, 12, LW) + txt(66, 168, "balance", 13, MUT) + txt(180, 168, "held", 13, MUT)
      + txt(294, 168, "record", 13, MUT)),
    g("out", t_post, txt(66, 198, BAL, 22, LW, weight=600) + txt(180, 198, AMT, 22, CORAL, weight=600)
      + txt(294, 196, "sent", 16, LW, weight=600)),
    g("fade", t_post + 0.35, txt(66, 198, AFTER, 22, LIME, weight=600) + txt(180, 198, "0", 22, LW, weight=600)
      + txt(294, 196, "posted", 16, LIME, weight=600)),
    g("up", t_fail, rect(8, 224, 344, 40, P, 10, CORAL) + txt(180, 249, f"failed: release the hold, keep {BAL}", 14, LW, weight=600)),
    cap("the chain decides, not a timer", t_fail + 1.0),
)

# ---------- 15 a timeout is not a no ----------
t_rule, t_give, t_exists, t_land, t_both, t_cancel, t_nonce, t_rel = (
    T(15, "no answer", 1.4), T(15, "give Alice", 3.2), T(15, "still exists", 5.4), T(15, "can land later", 6.8),
    T(15, "coins and the balance", 8.6), T(15, "To cancel", 10.4), T(15, "same nonce", 12.4), T(15, "only when that one", 14.4))
figs["TimeoutTrap"] = join(
    g("up", t_rule, pill(8, 10, 168, 34, "no answer: 10 min", P, CORAL, LW, 13)),
    g("up", t_give, pill(184, 10, 168, 34, "give it back?", CORAL, CORAL, INK, 13)),
    rect(8, 54, 168, 62, P, 10, LW), txt(92, 76, "Alice can spend", 13, MUT),
    g("out", t_give + 0.5, txt(92, 106, AVAIL, 24, LW, weight=600)),
    g("fade", t_give + 0.8, txt(92, 106, BACK, 24, CORAL, weight=600)),
    rect(184, 54, 168, 62, P, 10, LW), txt(268, 76, "Alice's wallet", 13, MUT),
    g("out", t_land + 0.3, txt(268, 106, "0", 24, LW, weight=600)),
    g("fade", t_land + 0.6, txt(268, 106, GOT, 24, CORAL, weight=600)),
    during(t_exists, t_land + 0.2, txt(180, 140, "the signed payment still exists", 14, CORAL, weight=600)),
    g("fade", t_both, txt(180, 140, f"the exchange lost {LOST}", 15, CORAL, weight=600)),
    g("fade", t_cancel - 0.2, line("M20 156 H340", MID, 2, True) + txt(180, 176, "the safe way", 13, LIME, weight=600)),
    g("up", t_cancel, env(14, 186, 112, 56, "send 0", "to ourselves")),
    g("pop", t_nonce, pill(136, 198, 92, 30, "nonce " + S1, P, LIME, LW, 14)),
    g("fade", t_rel - 0.4, line("M234 213 H252 m-7 -6 l7 6 l-7 6", LIME, 3)),
    g("pop", t_rel, rect(258, 190, 94, 48, LIME, 10) + txt(305, 210, "final:", 13, G, weight=600) + txt(305, 229, "release", 14, G, weight=600)),
    cap("release only on proof", t_rel + 0.8),
)

# ---------- 16 batching ----------
t_nonc, t_many, t_oneb, t_five, t_each, t_wait, t_hard = (
    T(16, "Bitcoin spends coins", 0.5), T(16, "pay many people", 1.8), T(16, "one payment takes", 4.6), T(16, "Five together", 7.4),
    T(16, "each", 9.8), T(16, "first payment waits", 11.4), T(16, "harder to speed up", 13.4))
SCALE = 328 / SEP
sep = []
for i in range(5):
    x = 16 + i * ONE * SCALE
    sep.append(g("pop", t_oneb + (0.25 * i if i else 0), rect(x, 74, ONE * SCALE - 3, 34, CORAL, 5)
                 + txt(x + ONE * SCALE / 2 - 1.5, 96, ONE, 13, INK, weight=600)))
figs["BatchPayments"] = join(
    g("fade", t_nonc, txt(16, 26, "Bitcoin: one transaction, many outputs", 14, LW, "start", weight=600)),
    g("fade", t_oneb, txt(16, 62, f"five paid one by one: {SEP} vbytes", 13, MUT, "start")),
    *sep,
    during(t_many, t_oneb - 0.4, rect(24, 100, 120, 80, LW, 12) + txt(84, 136, "one", 14, G, weight=600)
           + txt(84, 156, "transaction", 14, G, weight=600)
           + "".join(line(f"M148 140 L232 {y} m-10 -3 l10 3 l-6 8" if y >= 140 else f"M148 140 L232 {y} m-6 -8 l6 8 l-10 3", LIME, 3)
                     + pill(240, y - 15, 96, 30, who, P, LW, LW, 13) for y, who in ((88, "Alice"), (140, "Bob"), (192, "Carol")))),
    g("fade", t_five, txt(16, 140, f"five in one batch: {BATCHED} vbytes", 13, MUT, "start")),
    f'<rect class="grow" style="--d:{t_five + 0.2:.2f}s" x="16" y="150" width="{BATCHED * SCALE:.1f}" height="34" rx="5" fill="{LIME}"/>',
    g("pop", t_each, pill(16 + BATCHED * SCALE + 14, 152, 116, 30, f"{EACH} each", P, LIME, LIME, 14)),
    g("up", t_wait, rect(8, 204, 168, 60, P, 10, CORAL) + txt(92, 229, "first payment", 14, LW) + txt(92, 250, "waits", 15, CORAL, weight=600)),
    g("up", t_hard, rect(184, 204, 168, 60, P, 10, CORAL) + txt(268, 229, "harder to", 14, LW) + txt(268, 250, "speed up", 15, CORAL, weight=600)),
    cap("lower fees, more waiting", t_hard + 0.9),
)

# ---------- 17 the walk ----------
steps = [("gate passed", T(17, "gate passes", 0.8), 0, LIME),
         (f"hold {AMT}, record opens", T(17, "ledger holds", 2.4), 1, LIME),
         (f"counter gives nonce {NONCE}", T(17, "counter gives", 4.4), 2, LIME),
         ("sign, save, send", T(17, "Sign, save, send", 6.2), 3, LIME),
         ("reply lost: same bytes again", T(17, "reply is lost", 7.6), 3, CORAL),
         (f"fees jump: replace at {NONCE}", T(17, "Fees jump", 9.6), 3, CORAL),
         ("the new one lands, final", T(17, "new one lands", 11.6), 4, LIME),
         (f"posted: Alice has {AFTER}", T(17, "hold is posted", 13.4), 4, LIME)]
lit = {}
for _, t, slot, _ in steps:
    lit.setdefault(slot, t)
parts = [strip(FINAL, {0, 1, 2, 3, 4}, sorted(lit.items())),
         line("M28 62 V244", MID, 4)]
for i, (s, t, _, col) in enumerate(steps):
    y = 62 + 26 * i
    parts.append(g("up", t, circle(28, y, 9, col) + txt(48, y + 5, s, 15, LW, "start", weight=600)))
parts.append(cap("one tap, one payment", T(17, "Alice has", 14.8) + 0.8))
figs["WholeWalk"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
