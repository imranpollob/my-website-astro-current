"""Generate the ds-retries-idempotency short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-retries-idempotency/figures.py src/components/shorts/figures/ds-retries-idempotency
Every count comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/ds-retries-idempotency/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-retries-idempotency"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"(  - |    )title:", l)]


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


GEN, CHN, COI, STM = (read(n + ".out") for n in ("general", "chain", "coins", "storm"))
ADD = one(GEN, r"each add is (\d+) points")[0]
TWICE = one(GEN, r"add five, sent twice, points (\d+)")[0]
SET = one(GEN, r"set to five, sent twice, points (\d+)")[0]
KEYED = one(GEN, r"add five with one key, sent twice, points (\d+) both replies \d+")[0]
N1, N2, AMT = one(CHN, r"story nonces (\d+) (\d+) amount (\d+)")
FRESH_BOB = one(CHN, r"fresh nonce on retry, Bob gets (\d+)")[0]
SAME_BOB = one(CHN, r"same bytes on retry, Bob gets (\d+)")[0]
TEN_BOB = one(CHN, r"ten copies, Bob gets (\d+)")[0]
WAITING = one(CHN, r"same bytes while waiting: (.*)")[0]
MINED = one(CHN, r"same bytes after mined: (.*)")[0]
COUNT, ONE_IN = one(CHN, r"withdrawals (\d+) replies lost 1 in (\d+)")
FRESH_PAID = int(one(CHN, r"fresh nonce paid (\d+) lost \d+")[0])
SAME_PAID = int(one(CHN, r"same bytes paid (\d+) lost \d+")[0])
COIN_SAME = one(COI, r"retry with the same coin: rejected, Bob has (\d+)")[0]
COIN_OTHER = one(COI, r"retry with another coin: accepted, Bob has (\d+)")[0]
CLIENTS, CAPACITY, BREAKS, OUTAGE, WATCHED, CAPW = (int(x) for x in one(
    STM, r"wallets (\d+) capacity (\d+) breaks above (\d+) outage seconds (\d+) watched seconds (\d+) cap (\d+)"))
LOAD = {k: [int(x) for x in one(STM, k + r" load ([\d ]+)")[0].split()] for k in ("fixed", "backoff", "jitter")}
SUM = {}
for k in ("fixed", "backoff", "jitter"):
    served, requests, peak, last = one(STM, k + r" served (\d+) requests (\d+) peak after recovery (\d+) last served at (\w+)")
    SUM[k] = (int(served), int(requests), int(peak), last)
TRIES, F10_REQ, F10_SERVED, F10_GAVE = (int(x) for x in one(STM, r"fixed with (\d+) tries: requests (\d+) served (\d+) gave up (\d+)"))
J10_REQ, J10_SERVED = (int(x) for x in one(STM, r"jitter with \d+ tries: requests (\d+) served (\d+) gave up \d+"))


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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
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


def head(x1, y1, x2, y2):
    """Arrow head path at (x2, y2) for a line from (x1, y1)."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 9 * ux - 5 * uy, y2 - 9 * uy + 5 * ux)
    b = (x2 - 9 * ux + 5 * uy, y2 - 9 * uy - 5 * ux)
    return f"M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}"


def msg(x1, y1, x2, y2, t, color=LIME, label=None, lfill=None, dur=0.55):
    """A message crossing from (x1, y1) to (x2, y2): the line draws, a head appears, a label rides above."""
    out = drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", t, color)
    out += g("fade", t + dur, line(head(x1, y1, x2, y2), color))
    if label:
        out += g("fade", t + 0.1, txt((x1 + x2) / 2, (y1 + y2) / 2 - 7, label, 13, lfill or color, weight=600))
    return out


def lost(x1, y1, x2, y2, t, label="reply lost", frac=0.5):
    """A reply that leaves (x1, y1) for (x2, y2) and dies part way."""
    mx, my = x1 + (x2 - x1) * frac, y1 + (y2 - y1) * frac
    out = g("fade", t, line(f"M{x1:g} {y1:g} L{mx:g} {my:g}", CORAL, 3, True))
    out += g("pop", t + 0.45, cross(mx, my, 7))
    if label:
        out += g("fade", t + 0.45, txt(mx, my - 12, label, 13, CORAL, weight=600))
    return out


def box(x, y, w, h, title, sub=None, fill=P, stroke=LW, ink=LW):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub:
        out += txt(x + w / 2, y + h / 2 - 3, title, 14, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT if fill == P else ink)
    else:
        out += txt(x + w / 2, y + h / 2 + 5, title, 14, ink, weight=600)
    return out


def env(x, y, w, h, top, sub=None, fill=LW, ink=G):
    """A signed transaction drawn as an envelope; (x, y) is its top left corner."""
    out = rect(x, y, w, h, fill, 7) + line(f"M{x + 4:g} {y + 4:g} L{x + w / 2:g} {y + 15:g} L{x + w - 4:g} {y + 4:g}", ink, 1.8)
    out += txt(x + w / 2, y + (h - 17 if sub else h - 8), top, 13, ink, weight=600)
    if sub:
        out += txt(x + w / 2, y + h - 4, sub, 12, ink)
    return out


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, box(14, 24, 104, 56, "exchange")),
    g("up", 0.2, box(242, 24, 104, 56, "the chain")),
    msg(122, 38, 238, 38, 0.5, LIME, "send"),
    lost(238, 66, 122, 66, 1.0, None),
    g("fade", 1.45, txt(180, 90, "no reply", 13, CORAL, weight=600)),
    msg(122, 112, 238, 112, 1.6, CORAL, "send again"),
    drawn("M254 82 V150 m-7 -8 l7 8 l7 -8", 2.0, CORAL, 3),
    g("up", 2.1, rect(92, 156, 176, 82, LW, 14) + txt(180, 180, "Bob's wallet", 13, G)
      + circle(150, 210, 19, CORAL) + circle(210, 210, 19, CORAL)
      + txt(150, 215, "1", 17, INK, weight=600) + txt(210, 215, "1", 17, INK, weight=600)),
    cap("one request, two payments", 2.6, y=272, fs=17),
)

# ---------- 2 the reply never came ----------
t_send, t_wait, t_none, t_part, t_may, t_not, t_again = (
    T(2, "sends it", 0.6), T(2, "waits for", 3.6), T(2, "None comes", 5.0), T(2, "Part two", 6.4),
    T(2, "may have gone out", 10.0), T(2, "or not", 11.4), T(2, "try again", 13.6))
figs["NoReply"] = join(
    g("up", 0.3, box(8, 14, 110, 60, "exchange", "Alice asked")),
    g("up", 0.3, box(242, 14, 110, 60, "a node", "to the chain")),
    msg(122, 32, 238, 32, t_send + 0.3, LIME, AMT + " ether for Bob"),
    lost(238, 62, 122, 62, t_none, None),
    during(t_wait, t_none + 0.5, txt(180, 88, "waiting ...", 14, MUT)),
    g("fade", t_none + 0.5, txt(180, 88, "no reply", 14, CORAL, weight=600)),
    g("up", t_part, rect(8, 104, 344, 44, P, 10, LW) + txt(180, 131, "part two: a timeout is not an answer", 14, LW, weight=600)),
    g("up", t_may, box(8, 162, 168, 54, "it went out?", "Bob is paid", stroke=LIME)),
    g("up", t_not, box(184, 162, 168, 54, "it did not?", "Bob waits", stroke=CORAL)),
    g("pop", t_may + 0.6, txt(180, 240, "you cannot tell which", 14, MUT)),
    g("pop", t_again, pill(110, 252, 140, 36, "try again", LIME, LIME, G, 15)),
)

# ---------- 4 generic: a retry can do the work twice ----------
t_ask, t_does, t_lost, t_again, t_add, t_ten, t_only = (
    T(4, "asks server two", 0.5), T(4, "does it", 2.6), T(4, "reply is lost", 3.6), T(4, "asks again", 5.0),
    T(4, "adds five again", 6.4), T(4, "ten points", 8.4), T(4, "Nothing was broken", 10.4))


def lifeline(x, name, y1=60, y2=240):
    return box(x - 40, 12, 80, 36, name) + line(f"M{x} 50 V{y2}", MID, 3, True)


figs["TwiceDone"] = join(
    lifeline(52, "S1"), lifeline(308, "S2"),
    msg(56, 76, 304, 92, t_ask, LIME, "add " + ADD),
    lost(304, 118, 56, 134, t_lost),
    msg(56, 164, 304, 180, t_again, CORAL, "add " + ADD + ", again"),
    g("fade", t_does, pill(250, 98, 102, 28, "points: " + ADD, P, LIME, LIME, 13)),
    g("pop", t_add + 0.3, g("shake", t_add + 0.3, pill(248, 188, 106, 32, "points: " + TWICE, CORAL, CORAL, INK, 14))),
    g("pop", t_ten, txt(180, 222, f"{ADD} + {ADD} = {TWICE}", 20, CORAL, weight=600)),
    cap("one lost reply, work done twice", t_only, y=274, color=CORAL),
)

# ---------- 5 idempotent ----------
t_def, t_lift, t_press, t_one, t_set, t_addw = (
    T(5, "if doing it twice", 1.2), T(5, "Think of a lift", 5.0), T(5, "Press it again", 6.4), T(5, "still get one lift", 7.4),
    T(5, "Setting", 9.2), T(5, "Adding five is not", 11.6))


def press(t, x, y):
    return g("out", t + 0.45, g("pop", t, circle(x, y, 27, "none", LIME, 4)))


figs["TwiceOnce"] = join(
    g("up", t_def, rect(8, 10, 344, 36, P, 10, LW) + txt(180, 34, "twice has the effect of once", 15, LW, weight=600)),
    g("up", t_lift, rect(24, 58, 312, 84, P, 12, MID) + circle(70, 100, 20, LW) + txt(70, 108, "▲", 20, G, weight=600)
      + rect(250, 66, 62, 68, MID, 8)),
    press(t_lift + 0.5, 70, 100),
    press(t_press, 70, 100),
    g("fade", t_press + 0.1, txt(146, 96, "pressed twice", 13, MUT)),
    g("pop", t_one, move(t_one + 0.2, -38, 0, rect(256, 72, 50, 56, LIME, 6) + txt(281, 106, "lift", 13, G, weight=600))),
    g("fade", t_one + 0.6, txt(146, 122, "one lift comes", 13, LIME, weight=600)),
    g("up", t_set, rect(8, 154, 344, 48, P, 10, LIME) + txt(20, 183, "set points to " + ADD + ", twice", 14, LW, "start", weight=600)
      + txt(336, 186, SET, 24, LIME, "end", weight=600)),
    g("up", t_addw, rect(8, 210, 344, 48, P, 10, CORAL) + txt(20, 239, "add " + ADD + " points, twice", 14, LW, "start", weight=600)
      + txt(336, 242, TWICE, 24, CORAL, "end", weight=600)),
    cap("set is idempotent, add is not", t_addw + 0.8),
)

# ---------- 6 one key ----------
t_pick, t_save, t_rep, t_get, t_nothing, t_stripe = (
    T(6, "picks a unique key", 1.6), T(6, "saves the result", 3.8), T(6, "A repeat", 5.6), T(6, "saved result", 6.8),
    T(6, "nothing runs again", 7.8), T(6, "Stripe's", 10.0))
figs["OneKey"] = join(
    g("fade", 0.2, box(8, 12, 90, 46, "client")),
    g("fade", 0.2, box(262, 12, 90, 46, "server")),
    g("pop", t_pick, pill(8, 66, 108, 30, "key 7f3a", LIME, LIME, G, 14)),
    msg(102, 30, 258, 30, t_pick + 0.7, LIME, "add " + ADD + ", key 7f3a"),
    g("fade", t_save - 0.4, rect(164, 66, 188, 72, LW, 10) + txt(258, 86, "saved results", 13, G, weight=600)
      + line("M174 94 H342", G, 1.5)),
    g("up", t_save, txt(180, 118, "7f3a", 15, G, "start", weight=600, code=True) + txt(336, 118, "points " + KEYED, 14, G, "end", weight=600)),
    lost(258, 48, 102, 48, t_save + 0.9, None),
    g("fade", t_save + 1.35, txt(142, 66, "lost", 13, CORAL, weight=600)),
    msg(58, 188, 302, 188, t_rep, LIME, "add " + ADD + ", key 7f3a, again"),
    g("fade", t_rep + 0.5, rect(174, 102, 168, 24, "none", 6, G, 3)),
    g("pop", t_get, pill(40, 204, 280, 34, "reply: the saved points " + KEYED, P, LIME, LW, 14)),
    g("pop", t_nothing, txt(180, 258, "nothing runs again", 15, LIME, weight=600)),
    g("fade", t_stripe, txt(180, 284, "Stripe v1 API: the same key, the same reply", 13, MUT)),
)

# ---------- 7 a new nonce ----------
t_count, t_send, t_lost, t_new, t_two, t_bob = (
    T(7, "counts its transactions", 2.0), T(7, "sends one ether", 5.6), T(7, "reply is lost", 7.4), T(7, "builds a new", 9.0),
    T(7, "two valid", 12.0), T(7, "Bob gets", 13.6))


def wallet(t_one, t_two_, y=214):
    out = rect(8, y, 344, 46, P, 10, LW) + txt(22, y + 29, "Bob's wallet", 14, MUT, "start")
    out += g("out", t_one, txt(336, y + 31, "0 ether", 20, LW, "end", weight=600))
    if t_two_ is None:
        out += g("fade", t_one + 0.3, txt(336, y + 31, SAME_BOB + " ether", 20, LIME, "end", weight=600))
    else:
        out += during(t_one + 0.3, t_two_, txt(336, y + 31, AMT + " ether", 20, LW, "end", weight=600))
        out += g("fade", t_two_ + 0.3, txt(336, y + 31, FRESH_BOB + " ether", 22, CORAL, "end", weight=600))
    return out


figs["NewNonce"] = join(
    box(8, 10, 104, 40, "exchange"),
    g("fade", t_count, pill(152, 14, 200, 32, "nonce counts its sends", P, MID, LW, 13)),
    g("fade", t_send, move(t_send + 0.2, -150, 0, env(172, 64, 80, 52, "nonce " + N1, AMT + " ether"))),
    lost(166, 136, 30, 136, t_lost, None),
    g("fade", t_lost + 0.45, txt(96, 157, "reply lost", 13, CORAL, weight=600)),
    g("fade", t_new, move(t_new + 0.2, -238, 0, env(260, 64, 80, 52, "nonce " + N2, AMT + " ether", CORAL, INK))),
    g("fade", t_new - 0.2, txt(64, 82, "new tx:", 13, CORAL, weight=600) + txt(64, 100, "next nonce", 13, CORAL, weight=600)),
    g("fade", t_two, rect(164, 56, 184, 68, "none", 10, LW, 2, True) + txt(256, 142, "chain: both valid", 13, LW, weight=600)),
    wallet(t_two, t_bob),
    cap("one withdrawal, two payments", t_bob + 0.9, color=CORAL),
)

# ---------- 8 the same nonce ----------
t_sign, t_save, t_again, t_only, t_key, t_ten, t_point = (
    T(8, "sign once", 0.6), T(8, "save the signed", 1.6), T(8, "send those again", 3.6), T(8, "Only one transaction", 5.4),
    T(8, "gives you the key", 9.0), T(8, "Ten copies", 11.0), T(8, "The System Design", 13.4))


def slot(x, n, filled=False):
    fill = LIME if filled else P
    ink = G if filled else LW
    return rect(x, 134, 62, 44, fill, 8, MID) + txt(x + 31, 154, "nonce", 12, ink) + txt(x + 31, 172, n, 16, ink, weight=600)


figs["SameNonce"] = join(
    g("up", t_sign, rect(8, 10, 140, 76, P, 10, LW) + txt(78, 30, "saved bytes", 13, MUT) + env(38, 36, 80, 44, "nonce " + N1)),
    g("fade", t_save, pill(176, 16, 176, 30, "sign once, keep it", P, LIME, LW, 13)),
    g("fade", 0.3, slot(16, str(int(N1) - 2), True) + slot(84, str(int(N1) - 1), True) + slot(152, N1) + slot(220, N2) + txt(183, 196, "the account's slots", 13, MUT)),
    g("fade", t_save + 0.6, move(t_save + 0.9, -100, -90, g("out", t_save + 1.9, env(152, 134, 62, 44, "copy 1")))),
    g("fade", t_save + 1.9, slot(152, N1, True) + tick(183, 124, LIME, 3.5)),
    g("fade", t_again, move(t_again + 0.2, -100, -90, g("out", t_only, env(188, 92, 72, 36, "copy 2", fill=CORAL, ink=INK)))),
    g("pop", t_only + 0.5, pill(232, 100, 120, 26, "slot taken", CORAL, CORAL, INK, 13)),
    g("pop", t_key, txt(183, 220, "the nonce is the key", 16, LIME, weight=600)),
    g("up", t_ten, rect(8, 232, 344, 34, P, 9, CORAL if False else LIME)
      + "".join(circle(30 + i * 17, 249, 6, LIME if i == 0 else MID, LW, 1.5) for i in range(10))
      + txt(338, 254, f"Bob: {TEN_BOB} ether", 14, LIME, "end", weight=600)),
    cap("ten copies, one payment", t_ten + 0.8),
)

# ---------- 9 the walk ----------
t_sign, t_lost, t_resend, t_known, t_block, t_late, t_low, t_hash, t_one = (
    T(9, "signs nonce seven", 0.6), T(9, "reply is lost", 3.0), T(9, "bytes go again", 4.4), T(9, "already known", 6.4),
    T(9, "in a block", 8.6), T(9, "a copy gets", 9.8), T(9, "nonce too low", 10.6), T(9, "by its hash", 12.4), T(9, "Either way", 14.0))
EX, ND, CH = 52, 182, 306
figs["NodeAnswers"] = join(
    box(EX - 46, 8, 92, 34, "exchange"), box(ND - 46, 8, 92, 34, "Geth node"), box(CH - 46, 8, 92, 34, "chain"),
    line(f"M{EX} 44 V250", MID, 2.5, True), line(f"M{ND} 44 V250", MID, 2.5, True), line(f"M{CH} 44 V250", MID, 2.5, True),
    msg(EX + 4, 66, ND - 4, 70, t_sign + 0.5, LIME, "nonce " + N1),
    lost(ND - 4, 92, EX + 4, 96, t_lost, None),
    g("fade", t_lost + 0.45, txt(88, 89, "lost", 13, CORAL, weight=600)),
    msg(EX + 4, 118, ND - 4, 122, t_resend, LIME, "same bytes"),
    msg(ND - 4, 144, EX + 4, 148, t_known, LW, WAITING),
    msg(ND + 4, 170, CH - 4, 174, t_block, LIME, "into a block"),
    msg(EX + 4, 194, ND - 4, 196, t_late, LIME, "a copy"),
    msg(ND - 4, 218, EX + 4, 222, t_low, LW, MINED),
    g("pop", t_hash, pill(214, 212, 138, 30, "look up the hash", P, LIME, LW, 13)),
    g("pop", t_one, rect(92, 244, 180, 26, LIME, 8) + txt(182, 262, f"Bob has {SAME_BOB} ether", 14, G, weight=600)),
    cap("an error can mean done", t_one + 0.8),
)

# ---------- 10 a thousand withdrawals ----------
t_toy, t_lost, t_fresh, t_same, t_diff = (
    T(10, "toy model", 0.4), T(10, "one reply in ten", 1.4), T(10, "Fresh nonces", 5.0), T(10, "Resending", 7.8),
    T(10, "only difference", 10.4))
W = 328
SC = W / FRESH_PAID
extra = FRESH_PAID - SAME_PAID
figs["ThousandRuns"] = join(
    g("fade", t_toy, txt(180, 22, f"toy model: {int(COUNT):,} withdrawals of {AMT} ether", 14, LW, weight=600)),
    g("up", t_lost, "".join(circle(42 + i * 31, 54, 11, CORAL if i == 7 else P, LW, 1.8) for i in range(int(ONE_IN)))
      + txt(180, 90, f"1 reply in {ONE_IN} is lost", 14, CORAL, weight=600)),
    g("up", t_fresh, txt(16, 122, "a fresh nonce on each retry", 14, LW, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_fresh + 0.3:.2f}s" x="16" y="130" width="{SAME_PAID * SC:.1f}" height="30" rx="4" fill="{LW}"/>',
    g("fade", t_fresh + 1.3, rect(16 + SAME_PAID * SC + 2, 130, extra * SC - 2, 30, CORAL, 4)),
    g("pop", t_fresh + 1.6, txt(344, 184, f"{FRESH_PAID:,} ether paid", 19, CORAL, "end", weight=600)),
    g("up", t_same, txt(16, 210, "resend the same bytes", 14, LW, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_same + 0.3:.2f}s" x="16" y="218" width="{SAME_PAID * SC:.1f}" height="30" rx="4" fill="{LIME}"/>',
    g("pop", t_same + 1.3, txt(344, 270, f"{SAME_PAID:,} ether paid", 19, LIME, "end", weight=600)),
    g("fade", t_diff, line(f"M{16 + SAME_PAID * SC:.1f} 126 V164 M{16 + SAME_PAID * SC:.1f} 214 V252", MUT, 2, True)),
    g("pop", t_fresh + 1.7, txt(16, 184, f"{extra} ether extra", 14, CORAL, "start", weight=600)),
)

# ---------- 11 bitcoin ----------
t_no, t_coins, t_once, t_same, t_diff = (
    T(11, "no account nonce", 0.4), T(11, "spends coins", 2.0), T(11, "spent only once", 5.0), T(11, "the same coin", 7.0),
    T(11, "different coin", 10.4))


def coin(x, y, name, fill=LW, ink=G):
    return circle(x, y, 27, fill) + txt(x, y - 2, name, 13, ink, weight=600) + txt(x, y + 14, "1", 13, ink)


def spent(y, name):
    return circle(70, y, 27, MID, CORAL, 3) + txt(70, y - 2, name, 13, LW, weight=600) + txt(70, y + 14, "spent", 13, CORAL, weight=600)


figs["CoinOnce"] = join(
    g("fade", t_no, txt(180, 22, "Bitcoin: no account nonce", 15, LW, weight=600)),
    g("up", t_coins, coin(70, 70, "coin A") + coin(70, 148, "coin B") + g("out", t_diff + 0.7, txt(70, 196, "unspent", 13, MUT))),
    g("fade", t_coins + 0.4, box(250, 62, 98, 100, "Bob")),
    msg(100, 66, 246, 90, t_coins + 1.0, LIME, "pay 1"),
    g("fade", t_once, spent(70, "coin A")),
    g("fade", t_same, line("M104 84 L172 104", CORAL, 3, True)),
    g("pop", t_same + 0.6, cross(176, 106, 8)),
    g("fade", t_same + 0.7, txt(214, 118, "rejected", 13, CORAL, weight=600)),
    g("pop", t_same + 1.2, pill(236, 172, 116, 30, "Bob: " + COIN_SAME, P, LIME, LIME, 14)),
    msg(100, 150, 246, 142, t_diff, CORAL, "retry, coin B"),
    g("fade", t_diff + 0.7, spent(148, "coin B")),
    g("pop", t_diff + 0.9, pill(236, 172, 116, 30, "Bob: " + COIN_OTHER, CORAL, CORAL, INK, 15)),
    g("up", t_diff + 1.3, rect(8, 224, 344, 40, P, 10, MID) + txt(180, 249, "same coin, at most once", 14, LW, weight=600)),
    cap("a new coin is a new payment", t_diff + 1.7, color=CORAL),
)

# ---------- 12 keys expire ----------
t_keep, t_day, t_after, t_soon, t_check = (
    T(12, "cannot keep every key", 0.3), T(12, "removes keys", 4.0), T(12, "after that", 8.6), T(12, "retry soon", 11.6),
    T(12, "first check", 13.0))
figs["KeyExpires"] = join(
    g("fade", t_keep, txt(180, 22, "Stripe v1, at the time of writing", 13, MUT)),
    line("M20 130 H340", MID, 4),
    g("fade", t_keep, circle(40, 130, 9, LIME) + txt(40, 160, "first try", 13, LW)),
    g("fade", t_day - 0.5, circle(200, 130, 9, LW) + txt(200, 160, f"{_facts.STRIPE_KEY_HOURS} hours", 13, LW)),
    g("fade", t_keep + 0.3, g("out", t_day + 0.6, pill(10, 58, 96, 34, "key 7f3a", LIME, LIME, G, 14))),
    g("fade", t_day + 0.6, rect(10, 58, 96, 34, "none", 8, MID, 2, True) + txt(58, 80, "removed", 13, MUT)),
    g("pop", t_after, move(t_after + 0.2, -80, 0, pill(250, 58, 102, 34, "retry 7f3a", CORAL, CORAL, INK, 14))),
    g("fade", t_after + 0.6, circle(304, 130, 9, CORAL) + txt(304, 160, "later", 13, CORAL, weight=600)),
    g("up", t_after + 1.1, rect(92, 178, 176, 40, P, 10, CORAL) + txt(180, 203, "treated as new", 15, CORAL, weight=600)),
    g("up", t_soon, pill(16, 232, 156, 34, "retry soon", P, LIME, LW, 14)),
    g("up", t_check, pill(188, 232, 156, 34, "or check first", P, LIME, LW, 14)),
    cap("a key has a lifetime", t_check + 0.8),
)

# ---------- 13 to 15: the storm, one axis ----------
NSEC = 46
X0, XW = 42, 310 / NSEC
BASE_Y, HPER = 222, 140 / CLIENTS


def bar_x(t):
    return X0 + t * XW


def bars(load, t0, step, red_over=BREAKS, show=NSEC, lit_after=None):
    out = []
    for i, n in enumerate(load[:show]):
        if not n:
            continue
        h = max(n * HPER, 1.5)
        col = CORAL if i < OUTAGE or n > red_over else LIME
        out.append(g("fade", t0 + i * step, rect(bar_x(i), BASE_Y - h, XW - 1.4, h, col, 1)))
    return out


def axes(t_down, t_up=None, ymark=True):
    y_break = BASE_Y - BREAKS * HPER
    out = [line(f"M{X0 - 4} {BASE_Y} H352", MID, 2)]
    out.append(g("fade", t_down, rect(X0, 74, OUTAGE * XW, BASE_Y - 74, P, 4) + txt(X0 + OUTAGE * XW / 2, 68, "down", 13, CORAL, weight=600)))
    if t_up is not None:
        out.append(g("fade", t_up, txt(bar_x(OUTAGE) + 30, 68, "back up", 13, LIME, weight=600)))
    out.append(txt(X0 - 6, BASE_Y - CLIENTS * HPER + 4, f"{CLIENTS:,}", 12, MUT, "end") if ymark else "")
    for s in (0, 10, 20, 30, 40):
        out.append(txt(bar_x(s) + XW / 2, BASE_Y + 16, str(s), 12, MUT))
    out.append(txt(352, BASE_Y + 32, "second", 12, MUT, "end"))
    return out


def threshold():
    y_break = BASE_Y - BREAKS * HPER
    return (line(f"M{X0 - 4} {y_break:g} H352", LW, 1.8, True) + rect(240, y_break - 20, 112, 16, G, 3)
            + txt(348, y_break - 8, f"breaks above {BREAKS}", 12, LW, "end"))


def counter(t, s, color):
    return g("pop", t, txt(180, 268, s, 16, color, weight=600))


t_down, t_ten, t_retry, t_toy, t_never, t_storm = (
    T(13, "goes down", 2.4), T(13, "ten seconds", 3.0), T(13, "A thousand wallets", 4.4), T(13, "even after", 7.6),
    T(13, "serves nobody", 12.0), T(13, "retry storm", 14.6))
figs["RetryStorm"] = join(
    g("fade", 0.3, txt(180, 22, "requests arriving each second", 14, LW, weight=600) + txt(180, 40, "toy model", 12, MUT)),
    *axes(t_down, t_toy),
    *bars(LOAD["fixed"], t_retry, (t_never - t_retry) / NSEC),
    threshold(),
    counter(t_never, f"served: {SUM['fixed'][0]}", CORAL),
    cap("a retry storm", t_storm, color=CORAL),
)

t_dbl, t_one, t_lim, t_fail, t_wave, t_none = (
    T(14, "doubles the wait", 1.0), T(14, "One second", 5.0), T(14, "But these wallets", 8.0), T(14, "failed together", 8.6),
    T(14, "a thousand arrive", 12.0), T(14, "nobody is served", 14.0))
load = LOAD["backoff"]
waves = [i for i, n in enumerate(load[:NSEC]) if n]
wave_times = {0: t_dbl - 0.4}
# waves 0, 1, 3, 7, 15, 31: each arrives on its narration cue
cues = [t_one, t_one + 0.5, t_one + 1.0, t_one + 1.5, t_wave, t_wave + 0.6]
bars_back = []
for k, i in enumerate(waves):
    t = cues[k] if k < len(cues) else cues[-1]
    h = load[i] * HPER
    bars_back.append(g("fade", t, rect(bar_x(i), BASE_Y - h, XW - 1.4, h, CORAL, 1)))
gaps = []
for k in range(1, len(waves)):
    d = waves[k] - waves[k - 1]
    xa, xb = bar_x(waves[k - 1]) + XW / 2, bar_x(waves[k]) + XW / 2
    if d >= 4:
        gaps.append(g("fade", cues[k], line(f"M{xa + 2:g} 100 H{xb - 2:g}", LIME, 2) + txt((xa + xb) / 2, 95, f"{d} s", 12, LIME, weight=600)))
figs["BackoffWaves"] = join(
    g("fade", 0.3, txt(180, 22, "wait " + ", ".join(str(b - a) for a, b in zip(waves, waves[1:])) + " ... seconds", 14, LW, weight=600) + txt(180, 40, f"toy model, longest wait {CAPW}", 12, MUT)),
    *axes(0.3),
    *bars_back,
    threshold(),
    *gaps,
    counter(t_none, f"served: {SUM['backoff'][0]}", CORAL),
    cap("they fail together, return together", t_wave + 1.6, color=CORAL, fs=14),
)

t_rand, t_full, t_thin, t_served, t_after, t_under = (
    T(15, "adds randomness", 0.6), T(15, "With full jitter", 2.4), T(15, "crowd thins", 7.0), T(15, "served by second", 9.4),
    T(15, "no second", 12.6), T(15, "under the two hundred", 15.0))
figs["JitterSpread"] = join(
    g("fade", 0.3, txt(180, 22, "wait random(0, backoff)", 15, LW, weight=600, code=True) + txt(180, 40, "toy model, full jitter", 12, MUT)),
    *axes(0.3, t_thin),
    *bars(LOAD["jitter"], t_full + 0.6, max(0.05, (t_served - t_full) / NSEC)),
    threshold(),
    g("pop", t_served + 0.4, txt(180, 268, f"all {SUM['jitter'][0]:,} served by second {SUM['jitter'][3]}", 16, LIME, weight=600)),
    g("fade", t_after, line(f"M{bar_x(OUTAGE):g} {BASE_Y - SUM['jitter'][2] * HPER:g} H352", LIME, 1.5, True)
      + txt(352, BASE_Y - SUM["jitter"][2] * HPER + 16, f"peak {SUM['jitter'][2]}", 12, LIME, "end", weight=600)),
    cap("spread out, and it recovers", t_under + 0.5),
)

# ---------- 16 cap the tries ----------
t_lim, t_ten, t_req, t_old, t_nobody, t_dmg, t_jit = (
    T(16, "a limit on tries", 1.0), T(16, "With ten tries", 3.0), T(16, "ten thousand", 6.0), T(16, "instead of", 7.0),
    T(16, "nobody is served", 9.4), T(16, "limits the damage", 11.0), T(16, "jitter gets", 12.6))
NREQ = SUM["fixed"][1]
MAXW = 228
rows = [(f"no cap, every second", NREQ, SUM["fixed"][0], t_old, CORAL),
        (f"cap {TRIES} tries", F10_REQ, F10_SERVED, t_req, CORAL),
        (f"cap {TRIES} + full jitter", J10_REQ, J10_SERVED, t_jit, LIME)]
parts = [g("fade", 0.4, txt(180, 24, f"requests sent in {WATCHED} seconds (toy)", 14, LW, weight=600)),
         g("pop", t_lim, pill(90, 244, 180, 24, f"each wallet: {TRIES} tries", P, LW, LW, 13))]
for k, (name, req, served, t, col) in enumerate(rows):
    y = 54 + 66 * k
    w = max(req * MAXW / NREQ, 4)
    parts.append(g("fade", t_ten if k == 1 else t, txt(16, y, name, 14, LW, "start", weight=600)))
    parts.append(f'<rect class="grow" style="--d:{t + 0.2:.2f}s" x="16" y="{y + 8}" width="{w:.1f}" height="22" rx="4" fill="{col}"/>')
    parts.append(g("fade", t + 0.9, txt(16 + w + 8, y + 24, f"{req:,}", 14, col, "start", weight=600)))
    parts.append(g("pop", t_nobody if k < 2 else t + 1.4, txt(344, y, f"served {served:,}", 13, col, "end", weight=600)))
parts.append(cap("a cap limits damage, jitter gets through", t_jit + 1.8, fs=14, y=288))
figs["CapTries"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
