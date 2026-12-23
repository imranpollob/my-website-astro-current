"""Generate the sd-rate-limiting short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-rate-limiting/figures.py src/components/shorts/figures/sd-rate-limiting
Every count comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/sd-rate-limiting/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-rate-limiting"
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
def read(name):
    return open(os.path.join(HERE, "sims", name)).read()


def find(text, pattern):
    m = re.search(pattern, text)
    assert m, pattern
    return m.groups()


BK, WN, SV, MT = read("bucket.out"), read("windows.out"), read("servers.out"), read("metering.out")
BURST, DRIP = map(int, find(BK, r"bucket size (\d+) drip (\d+)"))
SENT1, PASS1, REF1 = map(int, find(BK, r"at 0s: sent (\d+) passed (\d+) refused (\d+)"))
WAIT, RETRY = map(int, find(BK, r"next token in (\d+) ms, retry after (\d+)"))
SENT2, PASS2 = map(int, find(BK, r"at 1s: sent (\d+) passed (\d+)"))
NONSTOP = int(find(BK, r"for 60s, passed (\d+)")[0])
BY = {int(s): int(n) for s, n in re.findall(r"passed by (\d+)s: (\d+)", BK)}
LIMIT = int(find(WN, r"limit (\d+) a minute")[0])
FIX_A, FIX_B = map(int, find(WN, r"fixed: passed (\d+) then (\d+)"))
LOG_A, LOG_B = map(int, find(WN, r"log: passed (\d+) then (\d+)"))
EX = find(WN, r"example: (\d+) x ([\d.]+) \+ (\d+) = ([\d.]+)")
LATE, MOST = map(int, find(WN, r"at 90s passed (\d+), most in any 60s (\d+)"))
ALONE = int(find(SV, r"alone: passed (\d+)")[0])
SHARED = int(find(SV, r"shared count: passed (\d+)")[0])
EACH = int(find(SV, r"split (\d+) each, spread")[0])
STUCK = int(find(SV, r"all on one server: passed (\d+)")[0])
STORE_SAYS, REALLY = map(int, find(SV, r"read then write from 99: passed 2, store says (\d+), really let in (\d+)"))
NAIVE = int(find(MT, r"add every event: alice (\d+)")[0])
TRUEN = int(find(MT, r"skip seen ids: alice (\d+)")[0])
assert (BURST, DRIP, SENT1, PASS1, REF1, SENT2, PASS2, NONSTOP) == (10, 2, 15, 10, 5, 3, 2, 130)


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def arrive(t, dx, dy, inner):
    """Hidden until t, then slides in from the offset."""
    return g("fade", t, move(t, dx, dy, inner))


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


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


def token(x, y, r=11):
    return circle(x, y, r, LIME) + circle(x, y, r - 4, "none", G, 1.5)


def req(x, y, ok=True, s=24):
    """A small request square: lime with a tick, coral with a cross."""
    out = rect(x - s / 2, y - s / 2, s, s, LIME if ok else CORAL, 6)
    return out + (tick(x, y + 1, G, 3) if ok else cross(x, y, 5, INK, 3))


def bucket(x, y, w, h):
    """An open-topped bucket."""
    return line(f"M{x:g} {y:g} L{x + 8:g} {y + h:g} H{x + w - 8:g} L{x + w:g} {y:g}", LW, 4)


def bucket_slots(x, y, w, h, r=11):
    """Ten token places, bottom row first."""
    out = []
    for row in range(2):
        for col in range(5):
            out.append((x + w / 2 + (col - 2) * (2 * r + 2), y + h - r - 9 - row * (2 * r + 3)))
    return out


def server(x, y, w, h, name, fill=P, stroke=MID, ink=LW):
    return rect(x, y, w, h, fill, 10, stroke) + txt(x + w / 2, y + 20, name, 13, ink, weight=600)


figs = {}

# ---------- 1 cover ----------
BX, BY_, BW, BH = 112, 86, 136, 92
slots = bucket_slots(BX, BY_, BW, BH)
figs["Cover"] = join(
    g("fade", 0.1, bucket(BX, BY_, BW, BH) + "".join(token(x, y) for x, y in slots[:8])),
    g("fade", 0.3, rect(160, 14, 40, 18, LW, 5) + line("M180 32 V42", LW, 7)),
    g("drop", 0.6, token(180, 62, 10)),
    g("pop", 0.9, pill(10, 112, 80, 34, "request", P, LW, LW, 13)),
    drawn("M94 129 H108 m-7 -6 l7 6 l-7 6", 1.0, LW, 2.5),
    g("pop", 1.3, req(272, 112, True, 30) + txt(316, 117, "pass", 14, LIME, weight=600)),
    g("pop", 1.6, req(272, 160, False, 30) + txt(316, 165, "429", 16, CORAL, weight=600, code=True)),
    g("fade", 1.8, txt(180, 204, "one bucket per client", 13, MUT)),
    cap("count, then allow or refuse", 2.0, y=250),
)

# ---------- 2 the puzzle: one script floods the API ----------
t_bug, t_loop, t_thou, t_alice, t_wait, t_who = (T(2, "a script", 0.6), T(2, "in a loop", 2.4), T(2, "thousands of times", 3.6),
                                                 T(2, "Yet Alice", 6.0), T(2, "waits in line", 8.0), T(2, "Who should", 10.5))
parts = [
    g("up", 0.2, rect(254, 74, 98, 104, LW, 12) + txt(303, 118, "payments", 14, G, weight=600) + txt(303, 140, "API", 16, G, weight=600)),
    g("fade", 0.2, line("M8 100 H252", MID, 2, True) + line("M8 156 H252", MID, 2, True)),
    g("pop", t_bug, pill(8, 14, 118, 40, "Bob's script", CORAL, CORAL, INK, 14)),
    g("fade", t_loop, line("M140 24 C172 14 172 54 140 46 m9 -2 l-9 2 l4 8", CORAL, 3)),
    g("fade", t_thou, txt(182, 40, "thousands a minute", 13, CORAL, "start", weight=600)),
]
for i in range(9):
    x = 236 - i * 26
    if i == 6:
        continue
    d = t_loop + 0.2 + i * 0.22
    parts.append(arrive(d, 0, -60, rect(x - 11, 117, 22, 22, CORAL, 5) + txt(x, 133, "B", 13, INK, weight=600)))
parts += [
    arrive(t_alice, -50, 0, rect(68, 117, 24, 22, LIME, 5) + txt(80, 133, "A", 13, G, weight=600)),
    g("fade", t_wait, line("M80 144 V190", LIME, 2.5) + txt(80, 210, "Alice waits", 14, LIME, weight=600)
      + txt(80, 232, "to pay the rent", 13, MUT)),
    g("fade", t_wait + 0.6, txt(303, 204, "nothing crashed", 13, MUT)),
    g("pop", t_who, pill(116, 244, 128, 40, "say no to whom?", P, LIME, LIME, 13)),
]
figs["ScriptFlood"] = join(*parts)

# ---------- 4 a cap for every client ----------
t_lb, t_who, t_lim, t_door, t_tally, t_under, t_over, t_spoil = (
    T(4, "load balancer", 0.8), T(4, "Spreading alone", 2.6), T(4, "A rate limiter", 4.6), T(4, "Think of a doorman", 5.6),
    T(4, "tally", 6.8), T(4, "Under the limit", 8.4), T(4, "Over it", 10.0), T(4, "One client cannot", 12.0))
ROWS = [("Alice", 52), ("Bob", 118), ("Carol", 184)]
TOY_CAP = 5
parts = [
    g("up", 0.2, rect(284, 30, 68, 190, LW, 12) + txt(318, 120, "the", 14, G, weight=600) + txt(318, 140, "service", 14, G, weight=600)),
    during(t_lb, t_lim - 0.2, rect(132, 30, 108, 190, P, 12, MID) + txt(186, 116, "load", 14, LW, weight=600)
           + txt(186, 136, "balancer", 14, LW, weight=600)),
    during(t_who, t_lim - 0.2, txt(186, 248, "who sent too many?", 14, CORAL, weight=600)),
    g("fade", t_lim, rect(132, 30, 108, 190, P, 12, LIME) + txt(186, 22, "rate limiter", 14, LIME, weight=600)),
]
for name, y in ROWS:
    parts.append(g("fade", 0.3, txt(8, y + 5, name, 14, LW, "start", weight=600)))
for name, y in ROWS:
    n = {"Alice": 2, "Bob": TOY_CAP, "Carol": 1}[name]
    parts.append(g("fade", t_tally, txt(186, y - 8, f"{name}'s tally", 12, MUT)))
    steps = [t_under + 0.35 * i for i in range(n)]
    parts.append(during(t_tally, steps[0] + 0.2, txt(186, y + 16, f"0 of {TOY_CAP}", 16, LW, code=True, weight=600)))
    for i, t in enumerate(steps):
        value = txt(186, y + 16, f"{i + 1} of {TOY_CAP}", 16, CORAL if i + 1 == TOY_CAP else LIME, code=True, weight=600)
        if i + 1 < n:
            parts.append(during(t + 0.25, steps[i + 1] + 0.2, value))
        else:
            parts.append(g("fade", t + 0.25, value))
    parts.append(arrive(t_under, -80, 0, req(92, y, True, 24)))
    parts.append(g("fade", t_under + 0.5, line(f"M246 {y} H278 m-7 -6 l7 6 l-7 6", LIME, 3)))
parts += [
    arrive(t_over, -60, 0, req(122, 118, False, 24)),
    g("pop", t_over + 0.6, txt(64, 148, "turned away", 13, CORAL, weight=600)),
    g("fade", t_spoil, txt(180, 250, "one client cannot spoil it", 14, LW, weight=600)),
    cap("a toy limit of five each", t_spoil + 0.5, y=278, color=MUT, fs=13),
]
figs["CapEachClient"] = join(*parts)

# ---------- 5 token bucket ----------
t_hold, t_drip, t_full, t_spend, t_no, t_size, t_pace = (
    T(5, "holds ten tokens", 0.8), T(5, "drip in every second", 2.8), T(5, "full bucket takes", 4.4), T(5, "Each request spends", 6.2),
    T(5, "No token", 8.0), T(5, "The size is", 9.6), T(5, "The drip is", 12.2))
BX, BY_, BW, BH = 100, 90, 160, 112
slots = bucket_slots(BX, BY_, BW, BH, 13)
parts = [
    g("fade", 0.2, bucket(BX, BY_, BW, BH)),
    g("fade", t_drip - 0.3, rect(158, 8, 44, 18, LW, 5) + line("M180 26 V36", LW, 8)),
    g("fade", t_drip, txt(214, 22, f"{DRIP} a second", 14, LIME, "start", weight=600)),
]
for i, (x, y) in enumerate(slots):
    parts.append(g("out", t_no - 0.3, g("pop", t_hold + 0.08 * i, token(x, y, 12))) if i < 9 else "")
x9, y9 = slots[9]
parts.append(arrive(t_drip + 0.3, 180 - x9, 52 - y9, g("out", t_spend + 0.5, token(x9, y9, 12))))
parts += [
    during(t_full, t_spend - 0.2, move(t_full + 0.4, -96, -26, token(276, 80, 12)) + txt(308, 112, "spills", 13, CORAL, weight=600)),
    arrive(t_spend, -50, 0, pill(8, 118, 76, 30, "request", P, LW, LW, 13)),
    g("fade", t_spend + 0.4, line("M262 154 H292 m-7 -6 l7 6 l-7 6", LIME, 3)),
    arrive(t_spend + 0.6, -130, 30, req(322, 154, True, 30) + token(322, 120, 10)),
    g("pop", t_no, pill(286, 192, 66, 30, "429", CORAL, CORAL, INK, 15, True) + txt(319, 240, "when empty", 13, CORAL, weight=600)),
    *[g("pop", t_size + 0.05 * i, token(x, y, 12)) for i, (x, y) in enumerate(slots)],
    g("pop", t_size, txt(180, 232, f"size {BURST}: the burst", 15, LW, weight=600)),
    g("pop", t_pace, txt(180, 258, f"drip {DRIP} a second: the pace", 15, LIME, weight=600)),
    g("fade", 0.3, txt(180, 286, "toy numbers", 12, MUT)),
]
figs["TokenBucket"] = join(*parts)

# ---------- 6 the walk: a burst ----------
t_full, t_fif, t_take, t_ref, t_one, t_two, t_three, t_get = (
    T(6, "bucket is full", 1.0), T(6, "fifteen requests", 2.8), T(6, "Ten take", 4.6), T(6, "Five find", 6.2),
    T(6, "One second later", 8.0), T(6, "two tokens have dripped", 9.0), T(6, "Three more", 10.8), T(6, "two get through", 12.0))
BX, BY_, BW, BH = 8, 40, 136, 92
slots = bucket_slots(BX, BY_, BW, BH)
parts = [g("fade", 0.1, bucket(BX, BY_, BW, BH) + txt(76, 26, "Alice's bucket", 13, MUT))]
take = [t_take + 0.12 * i for i in range(PASS1)]
for i, (x, y) in enumerate(slots):
    parts.append(g("out", take[PASS1 - 1 - i], g("pop", t_full + 0.04 * i, token(x, y))))
for i, (x, y) in enumerate(slots[:PASS2]):
    parts.append(g("out", t_get + 0.2 + 0.2 * (PASS2 - 1 - i), g("drop", t_two + 0.2 * i, g("fade", t_two + 0.2 * i, token(x, y)))))
POS = [(192 + 34 * (i % 5), 46 + 34 * (i // 5)) for i in range(SENT1)]
for i, (x, y) in enumerate(POS):
    parts.append(g("fade", t_fif + 0.05 * i, rect(x - 13, y - 13, 26, 26, P, 6, LW)))
    if i < PASS1:
        parts.append(g("pop", take[i], req(x, y, True, 26)))
    else:
        parts.append(g("pop", t_ref + 0.14 * (i - PASS1), req(x, y, False, 26)))
parts += [
    g("fade", t_take + 1.2, txt(76, 154, f"{PASS1} passed", 15, LIME, weight=600)),
    g("fade", t_ref + 0.7, txt(260, 154, f"{REF1} refused", 15, CORAL, weight=600)),
    g("fade", t_one, line("M8 176 H352", MID, 2, True) + txt(14, 200, "one second later", 14, LW, "start", weight=600)),
]
for i, x in enumerate([192, 226, 260]):
    parts.append(g("fade", t_three + 0.1 * i, rect(x - 13, 214, 26, 26, P, 6, LW)))
    parts.append(g("pop", (t_get + 0.2 * i) if i < PASS2 else t_get + 0.6, req(x, 227, i < PASS2, 26)))
parts += [
    g("fade", t_get + 0.8, txt(290, 232, f"{PASS2} of {SENT2}", 15, LW, "start", weight=600)),
    cap("it can never hold more than ten", t_get + 1.2, y=276),
]
figs["BurstWalk"] = join(*parts)

# ---------- 7 over time ----------
t_non, t_ten, t_saved, t_only, t_130, t_any = (
    T(7, "never stops", 0.8), T(7, "ten requests a second", 1.6), T(7, "The saved tokens", 4.2), T(7, "only what drips", 6.0),
    T(7, "one hundred thirty", 8.2), T(7, "Over any stretch", 10.6))


def px(s):
    return 48 + s * 4.9


def py(n):
    return 204 - n * 1.2


path = f"M{px(0):g} {py(BY[0]):g} L{px(1):g} {py(BY[1]):g} L{px(5):g} {py(BY[5]):g} L{px(30):g} {py(BY[30]):g} L{px(60):g} {py(BY[60]):g}"
assert BY[60] == NONSTOP
figs["RateWins"] = join(
    g("fade", 0.2, line("M48 24 V204 H344", MUT, 2) + txt(48, 222, "0s", 13, MUT) + txt(px(30), 222, "30s", 13, MUT)
      + txt(px(60) - 6, 222, "60s", 13, MUT) + txt(14, 20, "passed", 13, MUT, "start")),
    drawn(f"M{px(0):g} {py(0):g} L{px(14.5):g} {py(145):g}", t_ten, CORAL, 3),
    g("fade", t_ten + 0.8, txt(px(14.5) + 8, 34, "sent: 10 a second", 13, CORAL, "start", weight=600)),
    drawn(path, t_saved, LIME, 4),
    g("fade", t_saved + 0.4, circle(px(1), py(BY[1]), 5, LIME) + txt(px(9), 197, "the saved ten", 13, LW, "start")),
    g("fade", t_only, txt(px(34), py(BY[30]) + 26, f"+{DRIP} a second", 14, LIME, weight=600)),
    g("pop", t_130, circle(px(60), py(NONSTOP), 6, LIME) + txt(px(60) - 10, py(NONSTOP) - 10, f"{NONSTOP} passed", 16, LIME, "end", weight=600)),
    g("up", t_any, rect(30, 232, 300, 32, P, 9, LW) + txt(180, 253, f"size + drip × time = {BURST} + {DRIP} × 60", 14, LW, weight=600)),
    g("fade", t_any + 0.8, txt(180, 286, "toy model, at most", 12, MUT)),
)

# ---------- 8 say no ----------
t_clear, t_429, t_hdr, t_half, t_one, t_good, t_longer, t_rand = (
    T(8, "clear answer", 0.8), T(8, "four twenty nine", 2.6), T(8, "retry after header", 5.0), T(8, "half a second", 8.0),
    T(8, "says one second", 9.6), T(8, "good client waits", 11.0), T(8, "waits longer", 12.8), T(8, "little randomness", 14.0))
parts = [
    g("up", 0.2, rect(8, 8, 344, 108, P, 12, MID) + circle(26, 26, 4, CORAL) + circle(40, 26, 4, MUT) + circle(54, 26, 4, LIME)
      + txt(344, 30, "the answer", 12, MUT, "end")),
    g("fade", t_429, txt(24, 60, "HTTP/1.1 429 Too Many Requests", 14, CORAL, "start", code=True, weight=600)),
    g("fade", t_hdr, txt(24, 86, f"Retry-After: {RETRY}", 14, LIME, "start", code=True, weight=600)),
    g("fade", t_half, txt(24, 108, f"next token in {WAIT} ms, so say {RETRY}", 13, MUT, "start")),
    g("fade", t_one, rect(18, 71, 140, 21, "none", 6, LIME, 2)),
    g("fade", t_good - 0.3, line("M18 186 H342", MID, 4)),
]
TRIES = [(34, "refused", CORAL, t_good), (102, "wait 1s", CORAL, t_good + 0.8), (190, "wait 2s", CORAL, t_longer), (326, "wait 4s", LIME, t_longer + 0.9)]
for i, (x, label, colour, t) in enumerate(TRIES):
    parts.append(g("pop", t, req(x, 186, colour == LIME, 28)))
    if i:
        prev = TRIES[i - 1][0]
        parts.append(g("fade", t - 0.2, txt((prev + x) / 2, 164, label, 13, LW, weight=600)))
parts += [
    g("fade", t_rand, txt(180, 222, "plus a little random delay", 14, LW, weight=600)),
    g("fade", t_longer + 1.2, txt(180, 244, "example waits", 12, MUT)),
    cap("refuse clearly, say when", t_rand + 0.6, y=280),
]
figs["SayNo"] = join(*parts)

# ---------- 9 fixed window ----------
t_counts, t_zero, t_allow, t_last, t_more, t_every, t_200 = (
    T(9, "counts each minute", 1.0), T(9, "starts again", 2.6), T(9, "Allow one hundred", 4.0), T(9, "last second", 6.0),
    T(9, "a hundred more", 8.2), T(9, "Every one passes", 9.8), T(9, "two hundred in two", 11.0))
figs["WindowSeam"] = join(
    g("fade", 0.2, line("M8 196 H352", MUT, 2) + txt(94, 218, "minute one", 13, MUT) + txt(266, 218, "minute two", 13, MUT)),
    g("fade", t_counts, rect(8, 60, 170, 134, P, 8, MID) + rect(182, 60, 170, 134, P, 8, MID)),
    g("fade", t_zero, line("M180 40 V200", CORAL, 3, True) + txt(180, 32, "count resets", 13, CORAL, weight=600)),
    g("fade", t_allow, line("M8 92 H352", LIME, 2, True) + txt(14, 84, f"limit {LIMIT} a minute", 13, LIME, "start", weight=600)),
    g("up", t_last, rect(142, 92, 32, 102, LIME, 4) + txt(158, 140, FIX_A, 15, G, weight=600)),
    g("fade", t_last + 0.4, txt(158, 236, "0:59", 14, LW, code=True, weight=600)),
    g("up", t_more, rect(186, 92, 32, 102, LIME, 4) + txt(202, 140, FIX_B, 15, G, weight=600)),
    g("fade", t_more + 0.4, txt(202, 236, "1:00", 14, LW, code=True, weight=600)),
    g("pop", t_every, tick(100, 130, LIME, 5) + tick(264, 130, LIME, 5)),
    g("fade", t_200, rect(136, 88, 88, 110, "none", 8, CORAL, 3)),
    cap(f"{FIX_A + FIX_B} in two seconds, limit {LIMIT}", t_200 + 0.3, y=270, color=CORAL),
)

# ---------- 10 sliding log ----------
t_never, t_write, t_count, t_second, t_inside, t_ref, t_no60, t_mem = (
    T(10, "never reset", 0.6), T(10, "Write down", 1.8), T(10, "count the last", 4.4), T(10, "second hundred", 6.4),
    T(10, "still inside", 8.0), T(10, "is refused", 9.0), T(10, "No sixty seconds", 10.4), T(10, "price is memory", 13.0))
parts = [
    g("fade", 0.2, line("M8 120 H352", MUT, 2) + line("M180 56 V126", MID, 3, True) + txt(180, 48, "old seam", 12, MUT)),
    g("up", t_write - 0.3, rect(148, 72, 26, 46, LIME, 4) + txt(161, 64, "100", 14, LIME, weight=600)),
    g("fade", t_write, txt(161, 147, "0:59", 13, LW, code=True)),
    g("fade", t_count, move(t_count + 0.4, -90, 0, rect(100, 80, 122, 50, "none", 10, LW, 3)) + txt(161, 166, "last 60 seconds", 13, LW, weight=600)),
    arrive(t_second, 80, 0, rect(186, 72, 26, 46, MID, 4, CORAL) + txt(199, 147, "1:00", 13, LW, code=True)),
    g("fade", t_inside, rect(144, 68, 34, 54, "none", 6, LIME, 3)),
    g("pop", t_ref, cross(199, 95, 10) + txt(232, 100, "refused", 14, CORAL, "start", weight=600)),
    g("fade", t_no60, txt(180, 186, f"any 60 seconds: at most {LIMIT}", 15, LIME, weight=600)),
    g("fade", t_mem, txt(180, 214, "the log: one time per request", 13, MUT)),
]
for i in range(LIMIT):
    x, y = 82 + 10 * (i % 20), 226 + 9 * (i // 20)
    parts.append(g("fade", t_mem + 0.2 + 0.008 * i, rect(x, y, 7, 6, LW, 1)))
parts.append(g("fade", t_mem + 1.2, txt(180, 288, f"{LOG_A} stored times for one client", 13, CORAL, weight=600)))
figs["SlidingLog"] = join(*parts)

# ---------- 11 two counts ----------
t_two, t_weigh, t_add, t_even, t_cf, t_worst, t_150 = (
    T(11, "two counts", 1.0), T(11, "Weigh last minute", 3.0), T(11, "add this one", 5.6), T(11, "assumes last", 7.0),
    T(11, "Cloudflare found", 9.0), T(11, "toy worst case", 12.0), T(11, "one hundred fifty", 14.0))
PREV, SHARE, CUR, EST = EX
t_swap = t_worst - 0.3
example = join(
    g("up", t_two, rect(8, 40, 168, 70, P, 10, MID) + txt(92, 64, "last minute", 13, MUT) + txt(92, 96, PREV, 26, LW, weight=600)),
    g("up", t_two + 0.3, rect(184, 40, 168, 70, P, 10, LW) + txt(268, 64, "this minute", 13, MUT) + txt(268, 96, CUR, 26, LIME, weight=600)),
    g("fade", t_weigh, rect(50, 116, 126, 14, LIME, 3) + rect(8, 116, 42, 14, MID, 3) + txt(113, 148, "3/4 still in view", 13, LIME, weight=600)),
    g("fade", t_weigh + 0.4, rect(184, 116, 42, 14, LIME, 3) + txt(268, 148, "15s gone", 13, MUT)),
    g("up", t_add, rect(30, 168, 300, 44, P, 10, LIME) + txt(180, 197, f"{PREV} × {SHARE} + {CUR} = {EST}", 19, LW, code=True, weight=600)),
    g("fade", t_even, txt(180, 238, "guess: spread evenly", 14, MUT)),
    g("fade", t_cf, txt(180, 262, "Cloudflare's example, limit 50", 13, MUT)),
)
worst = join(
    txt(180, 30, f"toy worst case, limit {LIMIT} a minute", 14, LW, weight=600),
    line("M8 190 H352", MUT, 2) + line("M148 46 V196", MID, 3, True),
    g("up", t_swap + 0.6, rect(108, 90, 34, 98, LIME, 4) + txt(125, 82, LIMIT, 15, LIME, weight=600) + txt(125, 212, "0:59", 13, LW, code=True)),
    g("up", t_swap + 1.3, rect(250, 139, 34, 49, LIME, 4) + txt(267, 131, LATE, 15, LIME, weight=600) + txt(267, 212, "1:30", 13, LW, code=True)),
    g("fade", t_150 - 0.4, rect(100, 60, 192, 136, "none", 10, CORAL, 3) + txt(196, 56, "within 60 seconds", 13, CORAL, weight=600)),
    g("pop", t_150, txt(180, 258, f"{LIMIT} + {LATE} = {MOST}", 24, CORAL, code=True, weight=600)),
    g("fade", t_150 + 0.6, txt(180, 286, "cheap, but only an estimate", 14, MUT)),
)
figs["TwoCounts"] = join(g("out", t_swap, example), g("fade", t_swap + 0.3, worst))

# ---------- 12 four servers ----------
t_alone, t_400, t_store, t_trip, t_quart, t_one, t_25, t_envoy = (
    T(12, "counts alone", 1.2), T(12, "four hundred", 3.2), T(12, "shared store", 5.2), T(12, "makes a trip", 7.0),
    T(12, "give each server", 8.8), T(12, "on one server", 11.4), T(12, "only twenty five", 12.6), T(12, "Envoy can", 14.4))
XS = [8 + 88 * i for i in range(4)]
parts = [g("fade", 0.1, txt(180, 26, "Bob's limit: 100 a minute", 14, LW, weight=600))]
for i, x in enumerate(XS):
    parts.append(g("up", 0.2 + 0.1 * i, server(x, 42, 80, 68, f"server {i + 1}")))
for i, x in enumerate(XS):
    parts.append(during(t_alone + 0.1 * i, t_store - 0.2, txt(x + 40, 92, "100", 22, LIME, weight=600)))
    parts.append(during(t_quart + 0.1 * i, t_one - 0.1, txt(x + 40, 92, EACH, 22, LIME, weight=600)))
    parts.append(g("fade", t_one + 0.1, txt(x + 40, 92, EACH, 22, LIME if i == 0 else MUT, weight=600)))
parts += [
    during(t_400, t_store - 0.2, txt(180, 156, f"100 × 4 = {ALONE}", 24, CORAL, code=True, weight=600)
           + txt(180, 184, "four times the limit", 14, CORAL)),
    during(t_store, t_quart - 0.2, rect(112, 170, 136, 48, LW, 10) + txt(180, 190, "shared store", 14, G, weight=600)
           + txt(180, 209, f"count: {SHARED}", 14, G, code=True)
           + "".join(line(f"M{x + 40} 114 L{150 + 20 * i} 166", MUT, 2) for i, x in enumerate(XS))),
    during(t_trip, t_quart - 0.2, txt(180, 244, "a trip on every request", 14, MUT)),
    during(t_quart + 0.5, t_one - 0.1, txt(180, 164, f"{EACH} × 4 = {SHARED}", 22, LIME, code=True, weight=600)
           + txt(180, 190, "no trip to a store", 14, MUT)),
    g("fade", t_one, g("out", t_envoy - 0.2, line("M48 176 V118 m-8 9 l8 -9 l8 9", CORAL, 3.5)
                       + txt(48, 196, "all of Bob", 13, CORAL, weight=600))),
    during(t_25, t_envoy - 0.2, txt(212, 164, f"only {STUCK} pass", 22, CORAL, weight=600)),
    g("up", t_envoy, rect(8, 196, 150, 50, P, 10, LIME) + txt(83, 218, "local bucket", 14, LW, weight=600) + txt(83, 237, "on each server", 12, MUT)),
    g("fade", t_envoy + 0.4, line("M162 221 H194 m-8 -7 l8 7 l-8 7", LIME, 3)),
    g("up", t_envoy + 0.6, rect(202, 196, 150, 50, P, 10, LIME) + txt(277, 218, "shared limit", 14, LW, weight=600) + txt(277, 237, "across servers", 12, MUT)),
    cap("decide where the count lives", t_envoy + 1.2, y=282),
]
figs["FourServers"] = join(*parts)

# ---------- 13 the race ----------
t_says, t_read, t_let, t_write, t_101, t_step = (
    T(13, "says ninety nine", 1.2), T(13, "Two servers read", 3.2), T(13, "Both let", 5.4), T(13, "both write", 6.8),
    T(13, "One hundred and one", 8.4), T(13, "single step", 11.0))
race = join(
    g("up", 0.3, server(8, 130, 108, 64, "server A")),
    g("up", 0.4, server(244, 130, 108, 64, "server B")),
    g("fade", t_read, line("M62 126 L130 76", LW, 2.5) + line("M298 126 L230 76", LW, 2.5)),
    g("fade", t_read + 0.3, txt(62, 176, "sees 99", 15, LW, code=True) + txt(298, 176, "sees 99", 15, LW, code=True)),
    g("pop", t_let, req(62, 216, True, 30) + req(298, 216, True, 30)),
    g("fade", t_write, txt(78, 90, "write 100", 14, LIME, "end", weight=600) + txt(282, 90, "write 100", 14, LIME, "start", weight=600)),
    g("pop", t_101, txt(180, 222, f"let in: {REALLY}", 22, CORAL, weight=600) + txt(180, 248, f"store says {STORE_SAYS}", 13, MUT)),
)
fixed = join(
    server(8, 130, 108, 64, "server A"),
    server(244, 130, 108, 64, "server B"),
    line("M62 126 L130 76", LIME, 2.5) + line("M298 126 L230 76", LW, 2.5),
    txt(62, 176, "add, gets 100", 13, LIME, code=True),
    txt(298, 176, "add, gets 101", 13, CORAL, code=True),
    req(62, 216, True, 30),
    req(298, 216, False, 30),
    txt(180, 224, "let in: 100", 20, LIME, weight=600),
)
store_box = rect(118, 14, 124, 62, LW, 10) + txt(180, 36, "shared count", 13, G, weight=600)
figs["ReadRace"] = join(
    g("up", 0.2, store_box),
    g("out", t_101, g("fade", t_says, txt(180, 64, "99 of 100", 18, G, code=True, weight=600))),
    during(t_101 + 0.3, t_step, txt(180, 64, "100 of 100", 18, G, code=True, weight=600)),
    g("out", t_step, race),
    g("fade", t_step + 0.3, fixed + txt(180, 64, "one step each", 16, G, weight=600)),
    cap("check and add in one step", t_step + 0.8, y=282),
)

# ---------- 14 the store dies ----------
t_leans, t_down, t_ref, t_let, t_stripe, t_switch, t_choose = (
    T(14, "leans on", 1.0), T(14, "goes down", 2.6), T(14, "refuse everyone", 3.8), T(14, "let everyone in", 5.0),
    T(14, "failing open", 7.6), T(14, "off switch", 10.0), T(14, "Choose on purpose", 11.6))
figs["StoreDown"] = join(
    g("up", 0.2, pill(8, 36, 78, 42, "requests", P, LW, LW, 13)),
    g("fade", 0.3, line("M88 57 H118 m-8 -7 l8 7 l-8 7", LW, 3) + line("M238 57 H268 m-8 -7 l8 7 l-8 7", LW, 3)),
    g("up", 0.3, rect(122, 30, 114, 54, P, 10, LW) + txt(179, 62, "limiter", 15, LW, weight=600)),
    g("up", 0.4, rect(272, 30, 80, 54, LW, 10) + txt(312, 63, "API", 16, G, weight=600)),
    g("fade", t_leans, line("M179 88 V112", LW, 2.5)),
    g("out", t_down, g("up", t_leans, rect(119, 114, 120, 40, LW, 9) + txt(179, 139, "shared store", 13, G, weight=600))),
    g("fade", t_down + 0.3, rect(119, 114, 120, 40, P, 9, CORAL, 2, True) + txt(179, 139, "store down", 13, CORAL, weight=600)),
    g("pop", t_down + 0.3, cross(256, 134, 10)),
    g("up", t_ref, rect(8, 172, 166, 66, P, 10, CORAL) + txt(91, 198, "fail closed", 14, CORAL, weight=600) + txt(91, 222, "refuse everyone", 13, LW)),
    g("up", t_let, rect(186, 172, 166, 66, P, 10, MID) + txt(269, 198, "fail open", 14, LIME, weight=600) + txt(269, 222, "let requests in", 13, LW)),
    g("fade", t_stripe, rect(182, 168, 174, 74, "none", 12, LIME, 3)),
    g("fade", t_stripe + 0.3, txt(269, 258, "Stripe's advice", 12, MUT)),
    g("pop", t_switch, pill(12, 248, 74, 24, "off switch", P, LW, LW, 12) + pill(94, 248, 74, 24, "alerts", P, LW, LW, 12)),
    cap("decide before it happens", t_choose, y=292),
)

# ---------- 15 which key ----------
t_by, t_key, t_user, t_addr, t_office, t_many, t_acct = (
    T(15, "count by", 0.6), T(15, "API key", 2.4), T(15, "A user catches", 4.4), T(15, "An IP address stops", 6.4),
    T(15, "whole office", 8.4), T(15, "can use many", 10.6), T(15, "count failed logins", 12.0))
parts = [g("fade", t_by, txt(92, 22, "count by", 13, MUT) + txt(264, 22, "catches", 13, MUT))]
for i, (key, catches, t) in enumerate([("API key", "runaway script", t_key), ("user", "many keys, one person", t_user),
                                       ("IP address", "stranger, no account", t_addr)]):
    y = 34 + 48 * i
    parts.append(g("up", t, pill(8, y, 120, 38, key, P, LIME, LW, 14)))
    parts.append(g("fade", t + 0.4, line(f"M132 {y + 19} H162 m-7 -6 l7 6 l-7 6", LIME, 3) + txt(174, y + 24, catches, 14, LW, "start")))
parts += [
    g("up", t_office, rect(8, 184, 166, 56, P, 10, CORAL) + txt(91, 207, "one office,", 13, LW) + txt(91, 228, "one shared address", 13, CORAL, weight=600)),
    g("up", t_many, rect(186, 184, 166, 56, P, 10, CORAL) + txt(269, 207, "one attacker,", 13, LW) + txt(269, 228, "many addresses", 13, CORAL, weight=600)),
    g("pop", t_acct, rect(30, 250, 300, 38, LIME, 9) + txt(180, 274, "count failed logins on the account", 14, G, weight=600)),
]
figs["PickKey"] = join(*parts)

# ---------- 16 count each call once ----------
t_use, t_units, t_event, t_id, t_twice, t_skip, t_add, t_true = (
    T(16, "charge by use", 0.8), T(16, "compute units", 3.6), T(16, "usage event", 7.6), T(16, "with an id", 8.6),
    T(16, "arrive twice", 10.4), T(16, "skips any id", 11.8), T(16, "adding blindly", 13.6), T(16, "true count", 16.0))
parts = [
    g("up", t_use, server(8, 14, 98, 44, "server 1") + server(8, 70, 98, 44, "server 2") + server(8, 126, 98, 44, "server 3")),
    during(t_units, t_event - 0.2, txt(230, 60, "light call: few units", 14, LW) + rect(172, 68, 26, 14, LIME, 3)
           + txt(230, 118, "heavy call: more units", 14, LW) + rect(172, 126, 116, 14, LIME, 3)),
    g("up", t_event - 0.2, rect(256, 24, 96, 130, P, 10, LW) + txt(304, 46, "meter", 14, LW, weight=600) + txt(304, 66, "ids seen", 12, MUT)),
]
for i, (y, eid) in enumerate([(36, "call-7"), (92, "call-8"), (148, "call-9")]):
    parts.append(arrive(t_event + 0.3 * i, -70, 0, pill(132, y - 14, 76, 28, eid, P, LIME, LW, 13, True)))
    parts.append(g("fade", t_id + 0.3 * i, txt(304, 92 + 24 * i, eid, 13, LIME, code=True)))
parts += [
    g("out", t_skip + 0.5, arrive(t_twice, -70, 0, pill(148, 176, 76, 28, "call-7", P, CORAL, CORAL, 13, True))),
    during(t_twice + 0.3, t_skip + 0.5, txt(286, 195, "sent again", 13, CORAL, weight=600)),
    g("pop", t_skip + 0.5, cross(186, 190, 10) + txt(286, 195, "skipped", 14, CORAL, weight=600)),
    g("up", t_add, rect(8, 214, 166, 58, P, 10, CORAL, 2, True) + txt(91, 236, "add every event", 13, MUT) + txt(91, 262, f"{NAIVE:,}", 20, CORAL, weight=600)),
    g("up", t_true, rect(186, 214, 166, 58, LW, 10) + txt(269, 236, "skip seen ids", 13, G) + txt(269, 262, f"{TRUEN:,}", 20, G, weight=600)),
    g("fade", t_true + 0.4, txt(180, 292, "Alice's calls, toy model", 12, MUT)),
]
figs["CountOnce"] = join(*parts)

# ---------- 17 limits rough, bills exact ----------
t_google, t_quota, t_flood, t_exact, t_apart, t_late, t_ids, t_24 = (
    T(17, "Cloud Armor limits", 0.8), T(17, "strict quotas", 3.6), T(17, "holding back a flood", 5.2), T(17, "A bill must", 7.4),
    T(17, "apart from", 9.4), T(17, "Hold the bill", 11.0), T(17, "id is remembered", 14.0), T(17, "twenty four hours", 16.0))
figs["RoughExact"] = join(
    g("up", 0.3, rect(8, 10, 166, 108, P, 12, LIME) + txt(91, 34, "limit counters", 14, LW, weight=600)),
    g("fade", t_google, txt(91, 72, "≈", 34, LIME, weight=600) + txt(91, 102, "approximate", 13, MUT)),
    g("fade", t_quota, txt(91, 138, "not for strict quotas", 13, CORAL, weight=600)),
    g("fade", t_flood, txt(91, 158, "fine for floods", 13, LIME)),
    g("up", t_exact, rect(186, 10, 166, 108, LW, 12) + txt(269, 34, "billing events", 14, G, weight=600) + txt(269, 72, "=", 34, G, weight=600)
      + txt(269, 102, "exact, stored", 13, G)),
    g("fade", t_apart, line("M180 14 V160", CORAL, 3, True)),
    g("fade", t_late - 0.3, line("M20 214 H340", MUT, 3) + line("M222 196 V232", LW, 3) + txt(222, 250, "period ends", 12, LW)),
    g("fade", t_late, rect(224, 204, 82, 20, LIME, 4) + txt(265, 192, "bill held open", 13, LIME, weight=600)),
    arrive(t_late + 0.6, -90, 0, circle(268, 214, 7, G, LW, 2)),
    g("fade", t_late + 0.9, txt(14, 192, "late event", 13, LW, "start")),
    g("out", t_24 - 0.2, g("fade", t_ids, txt(180, 280, "how long are ids remembered?", 13, MUT))),
    g("pop", t_24, rect(58, 260, 244, 30, P, 8, LIME) + txt(180, 280, "ids remembered: 24 hours or more", 13, LW, weight=600)),
    )

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
