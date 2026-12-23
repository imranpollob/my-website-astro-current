"""Generate the os-tcp short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/os-tcp/figures.py src/components/shorts/figures/os-tcp
Every number comes from sims/*.out, which scripts/lang/check.py checks. Animation timings come from the
narration's word timings in public/shorts/os-tcp/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "os-tcp"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n")
              if re.match(r"  (- |  )title:", l)]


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
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    m = re.search(pattern, text)
    assert m, pattern
    return m.groups()


CALLS, SLOW, HOL, POOL, NAGLE = read("calls"), read("slowstart"), read("hol"), read("pool"), read("nagle")
ACK_BOUND = int(one(NAGLE, r"delayed ack bound: under (\d+) ms")[0])
SMALL = sum(int(x) for x in one(SLOW, r"small reply rounds \[([\d, ]+)\]")[0].split(","))
TCP_TRIPS = int(one(CALLS, r"TLS 1\.3: tcp (\d+)")[0])
RTT, WORK = map(int, one(CALLS, r"round trip (\d+) ms, server work (\d+) ms"))
NEW = int(one(CALLS, r"TLS 1\.3: .* -> (\d+) ms")[0])
NEW12 = int(one(CALLS, r"TLS 1\.2: .* -> (\d+) ms")[0])
WARM_CALL = int(one(CALLS, r"pooled call: (\d+) ms")[0])
N, T_NEW, T_POOL = map(int, one(CALLS, r"(\d+) calls: new each time (\d+) ms, pooled (\d+) ms"))
BYTES, SEGS, IW = map(int, one(SLOW, r"block: (\d+) bytes, (\d+) segments, initial window (\d+)"))
COLD = [int(x) for x in one(SLOW, r"cold rounds \[([\d, ]+)\]")[0].split(",")]
assert sum(COLD) == SEGS and COLD[0] == IW
LOST = int(one(HOL, r"lost (\d+)")[0])
FIRST_HELD, LAST_HELD = map(int, one(HOL, r"held (\d+) to (\d+)"))
BURSTS, WIDTH, KEEP, SMALL_HS, KEEP_BIG, BIG_HS = map(int, one(
    POOL, r"(\d+) bursts of (\d+) calls: keep (\d+) -> (\d+) handshakes, keep (\d+) -> (\d+)"))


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


def fly(t, dx, dy, inner):
    """inner appears at offset (dx, dy) at time t and flies home."""
    return g("fade", t, move(t + 0.15, dx, dy, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 3"'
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


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    """A line that draws from (x1, y1) to (x2, y2), then gets its head."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    head = " ".join(f"L{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f} M{x2:g} {y2:g}" for s in (0.5, -0.5))
    head = f"M{x2:g} {y2:g} {head}"
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.55, line(head, color, w))


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, r=7, color=LIME, w=3.5):
    return line(f"M{x - r:g} {y:g} l{r * .6:g} {r * .7:g} l{r * 1.3:g} {-r * 1.4:g}", color, w)


def clock(x, y, r=13, color=CORAL):
    return circle(x, y, r, P, color, 2.5) + line(f"M{x:g} {y - r + 5:g} V{y:g} H{x + r - 5:g}", color, 2.5)


def pkt(x, y, label, w=34, h=28, fill=LW, ink=G, stroke=None, fs=14):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, code=True, weight=700)


# ---------- the two ends, the same picture card after card ----------
NYX, LDX = 62, 298          # lifelines


def ends(y=8, h=40):
    return (rect(8, y, 108, h, P, 10, LW) + txt(62, y + 18, "wallet", 14, LW, weight=700) + txt(62, y + 33, "New York", 12, MUT)
            + rect(244, y, 108, h, P, 10, LIME) + txt(298, y + 18, "provider", 14, LW, weight=700) + txt(298, y + 33, "London", 12, MUT))


def lifelines(y0, y1):
    return line(f"M{NYX} {y0} V{y1}", MID, 2, True) + line(f"M{LDX} {y0} V{y1}", MID, 2, True)


def seconds(ms):
    return f"{ms / 1000:.1f} s"


figs = {}

# ---------- cover: three round trips before an answer ----------
parts = [ends(10, 42), lifelines(58, 232)]
y = 62
for i, (label, color) in enumerate((("TCP hello", MUT), ("TLS hello", LW), ("balance", LIME))):
    parts.append(line(f"M{NYX} {y} L{LDX} {y + 28} L{NYX} {y + 56}", color, 3))
    parts.append(circle(LDX, y + 28, 4.5, color) + circle(NYX, y + 56, 4.5, color))
    parts.append(txt(180, y + 34, label, 13, color, weight=600))
    y += 56
parts.append(pill(30, 244, 300, 40, f"{WORK} ms of work, {NEW} ms of waiting", CORAL, None, INK, 16))
figs["Cover"] = "\n".join(parts)

# ---------- card 2: the puzzle ----------
t_open = T(2, "opens her wallet", 0.4)
t_ask = T(2, "asks a provider", 2.5)
t_work = T(2, "needs", 6.0)
t_wait = T(2, "waits a hundred", 8.0)
t_every = T(2, "every single call", 10.5)
t_where = T(2, "Where does", 12.5)
parts = [ends(8, 42)]
parts.append(g("pop", t_open, pill(12, 62, 100, 30, "Alice", P, MUT, LW, 13)))
parts.append(line("M62 112 H298", MID, 3, True))
parts.append(txt(180, 104, "an ocean", 12, MUT))
parts.append(fly(t_ask, -200, 0, pill(230, 118, 118, 28, "balance?", LW, None, G, 13)))
parts.append(g("pop", t_work, pill(244, 154, 108, 28, f"work: {WORK} ms", P, LIME, LIME, 13)))
parts.append(g("fade", t_wait, txt(16, 208, "the backend's wait", 13, LW, "start", weight=600) + txt(344, 208, f"{NEW} ms", 18, CORAL, "end", True, 700)))
slice_w = 328 * WORK / NEW
parts.append(g("grow", t_wait + 0.2, rect(16, 218, 328, 26, CORAL, 4)))
parts.append(g("fade", t_wait + 1.2, rect(16, 218, slice_w + 1, 26, LIME, 2) + txt(20, 262, "work", 12, LIME, "start", weight=600)))
parts.append(g("fade", t_every, txt(344, 262, "on every call", 13, LW, "end", weight=600)))
parts.append(g("fade", t_where, txt(182, 237, "? ? ?", 17, INK, weight=700) + txt(180, 290, "Where does the rest go?", 16, LIME, weight=600)))
figs["WaitPuzzle"] = "\n".join(parts)

# ---------- card 4: a round trip ----------
t_msg = T(4, "A message", 0.4)
t_reply = T(4, "its reply", 1.6)
t_rt = T(4, "one round trip", 2.6)
t_hpbn = T(4, "High Performance", 4.0)
t_56 = T(4, "fifty six", 7.0)
t_wide = T(4, "however wide", 10.5)
t_count = T(4, "count the trips", 12.5)
parts = [rect(8, 24, 76, 92, P, 10, LW) + txt(46, 66, "New", 14, LW, weight=700) + txt(46, 84, "York", 14, LW, weight=700),
         rect(276, 24, 76, 92, P, 10, LIME) + txt(314, 74, "London", 14, LW, weight=700)]
parts.append(arrow(90, 48, 270, 48, t_msg, LW, 3))
parts.append(g("fade", t_msg + 0.6, txt(180, 40, f"message: {RTT // 2} ms", 13, LW)))
parts.append(arrow(270, 94, 90, 94, t_reply, LIME, 3))
parts.append(g("fade", t_reply + 0.6, txt(180, 86, f"reply: {RTT // 2} ms", 13, LIME)))
parts.append(g("pop", t_56, pill(92, 108, 176, 34, f"round trip: {RTT} ms", P, LIME, LIME, 15)))
for i, (label, h) in enumerate((("thin link", 8), ("fat link", 30))):
    cy = 174 + i * 46
    parts.append(g("fade", t_wide - 0.3, txt(14, cy + 4, label, 13, LW, "start") + rect(90, cy - h / 2, 222, h, MID, 4)))
    dot = circle(300, cy, 4, LIME)
    parts.append(g("fade", t_wide, move(t_wide + 0.3, -198, 0, dot)))
    parts.append(g("fade", t_wide + 1.4, txt(348, cy + 4, "same", 12, MUT, "end")))
parts.append(cap("Count the trips", t_count, 276, LIME, 17))
figs["FarAndBack"] = "\n".join(parts)

# ---------- card 5: the three way handshake, two kernels as desk clerks ----------
t_agree = T(5, "kernels agree", 2.0)
t_c1 = T(5, "Can we talk", 4.5)
t_c2 = T(5, "Yes I hear", 6.5)
t_c3 = T(5, "Good", 8.5)
t_three = T(5, "three way handshake", 10.0)
t_one = T(5, "one whole round", 12.0)
t_first = T(5, "first byte", 13.5)
parts = []
for x, who, stroke in ((8, "wallet side", LW), (238, "provider side", LIME)):
    parts.append(rect(x, 8, 114, 40, MID, 10, stroke) + txt(x + 57, 26, "kernel", 14, LW, weight=700) + txt(x + 57, 41, who, 12, MUT))
parts.append(lifelines(54, 250))
parts.append(g("fade", t_agree, txt(180, 30, "the clerks", 12, MUT)))
parts.append(arrow(NYX, 62, LDX, 90, t_c1, LW, 3) + g("fade", t_c1 + 0.3, txt(190, 66, "SYN: can we talk?", 13, LW, weight=600)))
parts.append(arrow(LDX, 100, NYX, 128, t_c2, LIME, 3) + g("fade", t_c2 + 0.3, txt(164, 104, "SYN-ACK: I hear you", 13, LIME, weight=600)))
parts.append(arrow(NYX, 138, LDX, 166, t_c3, LW, 3) + g("fade", t_c3 + 0.3, txt(198, 143, "ACK: good", 13, LW, weight=600)))
parts.append(g("pop", t_one, line("M34 62 H26 V128 H34", CORAL, 2.5) + txt(20, 98, TCP_TRIPS, 17, CORAL, weight=700)))
parts.append(g("fade", t_one + 0.3, txt(62, 236, f"{TCP_TRIPS} round trip", 13, CORAL, weight=600)))
parts.append(arrow(NYX, 182, LDX, 210, t_first, WHITE, 3) + g("fade", t_first + 0.3, txt(210, 188, "the request", 13, WHITE, weight=600)))
parts.append(cap("Three way handshake", t_three, 280, LIME, 16))
figs["ThreeHellos"] = "\n".join(parts)

# ---------- card 6: TLS adds a trip ----------
t_https = T(6, "set up encryption", 1.5)
t_13 = T(6, "With TLS one point three", 5.0)
t_12 = T(6, "older TLS one point two", 8.5)
t_then = T(6, "Only then", 11.0)
parts = [ends(6, 40), lifelines(50, 250)]
trips = (("TCP hello", MUT, 0.3, RTT), ("TLS 1.3 keys", LW, t_13, 2 * RTT), ("balance", LIME, t_then, NEW))
y = 54
for label, color, t, total in trips:
    parts.append(arrow(NYX, y, LDX, y + 27, t, color, 3))
    parts.append(arrow(LDX, y + 29, NYX, y + 56, t + 0.6, color, 3))
    parts.append(g("fade", t + 0.2, rect(118, y + 19, 124, 20, G, 6) + txt(180, y + 33, label, 13, color, weight=600)))
    parts.append(g("pop", t + 1.2, rect(1, y + 45, 58, 22, P, 6, color) + txt(30, y + 60, f"{total} ms", 12, LW, code=True, weight=600)))
    y += 62
parts.append(g("pop", t_https, pill(134, 12, 92, 28, "HTTPS", P, LIME, LIME, 13)))
parts.append(g("fade", t_12, pill(20, 252, 320, 34, f"TLS 1.2, one trip more: {NEW12} ms", P, CORAL, LW, 14)))
figs["SecureTrip"] = "\n".join(parts)

# ---------- card 7: the pool ----------
t_keep = T(7, "a few connections", 1.0)
t_borrow = T(7, "borrows one", 4.0)
t_send = T(7, "sends", 5.2)
t_ans = T(7, "gets the answer", 6.2)
t_back = T(7, "puts it back", 7.4)
t_no = T(7, "No handshake", 8.8)
t_58 = T(7, "fifty eight", 10.5)
t_go = T(7, "In Go", 14.0)
parts = [ends(8, 42)]
ys = (84, 128, 172)
for i, ly in enumerate(ys):
    parts.append(g("fade", t_keep + 0.25 * i, drawn(f"M66 {ly} H294", t_keep + 0.25 * i, LIME if i != 1 else LIME, 4)
                 + circle(66, ly, 6, LIME) + circle(294, ly, 6, LIME)))
parts.append(g("fade", t_keep + 0.9, txt(180, 68, "the pool: open lines", 13, LIME, weight=600)))
ly = ys[1]
parts.append(g("pop", t_borrow, rect(58, ly - 8, 244, 16, "none", 8, WHITE, 2.5)))
req = rect(232, ly - 13, 58, 26, WHITE, 6) + txt(261, ly + 5, "ask", 13, G, weight=700)
parts.append(during(t_borrow + 0.2, t_ans + 0.7, move(t_send, -162, 0, req)))
ans = rect(70, ly - 13, 70, 26, LIME, 6) + txt(105, ly + 5, "answer", 13, G, weight=700)
parts.append(fly(t_ans + 0.8, 150, 0, ans))
parts.append(g("fade", t_back, txt(180, 156, "line goes back to the pool", 13, LW)))
parts.append(g("fade", t_no, txt(100, 216, "handshake", 14, MUT) + line("M62 211 H138", CORAL, 2.5) + txt(182, 216, "none", 14, LIME, weight=700)))
parts.append(g("pop", t_58, pill(232, 198, 112, 30, f"{WARM_CALL} ms", P, LIME, LIME, 16)))
parts.append(g("fade", t_go, pill(30, 250, 300, 32, "Go: read and close each reply", P, MUT, LW, 13)))
figs["PooledLine"] = "\n".join(parts)

# ---------- card 8: a hundred calls ----------
t_each = T(8, "New connection each", 0.4)
t_three = T(8, "three round trips", 2.5)
t_pooled = T(8, "Pooled", 4.0)
t_first = T(8, "only the first", 5.0)
t_hund = T(8, "a hundred calls", 7.5)
t_17 = T(8, "seventeen seconds", 9.5)
t_6 = T(8, "about six", 11.0)
t_sd = T(8, "The System Design", 13.0)
parts = []
U = 34                                  # one round trip in this drawing
COL = {"d": (MUT, "dial"), "s": (LW, "TLS"), "a": (LIME, "ask")}


def strip(y, seq, t0, step):
    out, x = [], 14
    for i, k in enumerate(seq):
        color, label = COL[k]
        out.append(g("fade", t0 + step * i, rect(x, y, U - 3, 28, color, 4) + txt(x + (U - 3) / 2, y + 18, label, 12, G, weight=700)))
        x += U
    return "".join(out)


parts.append(g("fade", t_each, txt(14, 30, "new connection each call", 14, LW, "start", weight=600)))
parts.append(strip(40, "dsadsadsa", t_each + 0.2, 0.18))
parts.append(g("fade", t_each + 1.8, txt(346, 60, "...", 15, MUT, "end")))
for i in range(3):
    x = 14 + i * 3 * U
    parts.append(g("fade", t_three + 0.2 * i, line(f"M{x} 74 v6 h{3 * U - 3} v-6", CORAL, 2) + txt(x + 1.5 * U, 96, f"call {i + 1}", 12, CORAL)))
parts.append(g("fade", t_pooled, txt(14, 128, "pooled", 14, LW, "start", weight=600)))
parts.append(strip(138, "dsaaaaaaa", t_pooled + 0.2, 0.15))
parts.append(g("fade", t_first, line(f"M14 172 v6 h{3 * U - 3} v-6", CORAL, 2) + txt(14 + 1.5 * U, 194, "call 1", 12, CORAL)
              + line(f"M{14 + 3 * U} 172 v6 h{7 * U - 3} v-6", LIME, 2) + txt(14 + 6.5 * U, 194, "one trip each", 12, LIME)))
parts.append(g("fade", t_hund, txt(180, 218, f"{N} calls, one after another", 13, LW, weight=600)))
for i, (label, ms, t, color, y) in enumerate((("new", T_NEW, t_17, CORAL, 228), ("pooled", T_POOL, t_6, LIME, 254))):
    w = 190 * ms / T_NEW
    parts.append(g("fade", t, txt(64, y + 15, label, 13, LW, "end")) + g("grow", t, rect(72, y, w, 20, color, 4))
                 + g("fade", t + 0.8, txt(80 + w, y + 15, seconds(ms), 14, color, "start", True, 700)))
parts.append(g("fade", t_sd, txt(180, 294, "the provider's side: RPC gateway", 12, MUT)))
figs["HundredCalls"] = "\n".join(parts)


# ---------- card 9: slow start ----------
def block(x, y, n, per_row, size=12, gap=3, fill=LW):
    return "".join(rect(x + (i % per_row) * (size + gap), y + (i // per_row) * (size + gap), size, size, fill, 2) for i in range(n))


t_new = T(9, "does not know", 1.0)
t_care = T(9, "starts carefully", 3.0)
t_word = T(9, "waits for word", 4.8)
t_more = T(9, "lets it send more", 7.0)
t_dbl = T(9, "roughly doubles", 8.5)
t_name = T(9, "slow start", 10.5)
t_ten = T(9, "ten packets", 13.0)
parts = [g("fade", t_new, txt(180, 24, "how much can the road carry?", 14, LW, weight=600))]
rows = ((COLD[0], 40, t_care, 1), (COLD[1], 100, t_more, 2), (COLD[2], 175, t_dbl + 0.7, 3))
for count, y, t, trip in rows:
    parts.append(g("fade", t, txt(14, y + 11, f"trip {trip}", 13, MUT, "start")))
    lines_ = [g("fade", t + 0.03 * i, rect(62 + (i % 20) * 12.8, y + (i // 20) * 16, 10, 12, LW, 2)) for i in range(count)]
    parts += lines_
    parts.append(g("fade", t + 0.4, txt(350, y + 11, count, 14, LIME, "end", True, 700)))
for y, t in ((70, t_word), (148, t_dbl)):
    parts.append(g("fade", t, arrow(300, y, 68, y + 14, t, LIME, 2) + txt(186, y - 1, "got them", 12, LIME)))
parts.append(cap("Slow start", t_name, 240, LIME, 18))
parts.append(g("fade", t_ten, pill(52, 254, 256, 32, f"Linux starts with {IW} packets", P, MUT, LW, 13)))
figs["WindowGrows"] = "\n".join(parts)

# ---------- card 10: a big reply ----------
t_blk = T(10, "asks for a whole block", 0.8)
t_1 = T(10, "Ten packets", 3.8)
t_2 = T(10, "then twenty", 5.0)
t_3 = T(10, "forty", 6.0)
t_4 = T(10, "sixty seven", 7.2)
t_four = T(10, "Four trips", 8.8)
t_grown = T(10, "already grown", 11.0)
t_tiny = T(10, "balance reply", 13.5)
W = 230


def bar_w(n):
    return W * n / SEGS


parts = [g("fade", t_blk, txt(180, 22, f"one block: {BYTES:,} bytes = {SEGS} packets", 13, LW, weight=600))]
x0 = 62
for i, (count, t) in enumerate(zip(COLD, (t_1, t_2, t_3, t_4))):
    y = 36 + i * 34
    left = x0 + bar_w(sum(COLD[:i]))
    parts.append(g("fade", t, txt(54, y + 18, f"trip {i + 1}", 13, MUT, "end")))
    parts.append(g("grow", t, rect(left, y, bar_w(count), 26, LW, 3)))
    parts.append(g("fade", t + 0.3, txt(min(left + bar_w(count) + 6, 330), y + 18, count, 14, LIME, "start", True, 700)))
parts.append(g("pop", t_four, pill(88, 174, 184, 30, f"new: {len(COLD)} round trips", CORAL, None, INK, 14)))
parts.append(g("fade", t_grown, txt(54, 232, "warm", 13, LIME, "end", weight=600)) + g("grow", t_grown, rect(x0, 214, W, 26, LIME, 3)))
parts.append(g("fade", t_grown + 0.6, txt(x0 + W / 2, 232, f"all {SEGS} in one trip", 13, G, weight=700)))
parts.append(g("fade", t_tiny, txt(54, 272, "balance", 12, LW, "end") + rect(x0, 256, 14, 24, WHITE, 3)
              + txt(x0 + 24, 272, f"{SMALL} packet: no extra trip", 13, LW, "start")))
figs["BigReply"] = "\n".join(parts)

# ---------- card 11: a quiet connection goes cold ----------
t_open = T(11, "keeps the connection open", 0.6)
t_quiet = T(11, "quiet spell", 3.5)
t_shrink = T(11, "shrink the window", 5.0)
t_linux = T(11, "Linux does this", 8.0)
t_again = T(11, "four trips again", 10.5)
t_no = T(11, "no new handshake", 12.5)
parts = [ends(8, 42)]
parts.append(g("fade", t_open, line("M62 74 H298", LIME, 4) + circle(62, 74, 6, LIME) + circle(298, 74, 6, LIME) + txt(180, 66, "still open", 13, LIME, weight=600)))
parts.append(g("fade", t_open + 0.3, txt(14, 110, "send window", 13, LW, "start", weight=600)))
wide = rect(14, 118, 332, 32, LIME, 6) + txt(180, 139, f"{SEGS} packets", 14, G, weight=700)
parts.append(during(t_open + 0.5, t_shrink, wide))
small_w = 332 * IW / SEGS
parts.append(g("fade", t_shrink + 0.3, rect(14, 118, 332, 32, "none", 6, MID, 2, True) + rect(14, 118, small_w, 32, CORAL, 4)
              + txt(20 + small_w, 139, f"back to {IW}", 14, CORAL, "start", weight=700)))
parts.append(during(t_quiet, t_linux, clock(180, 184) + txt(204, 189, "quiet", 13, CORAL, "start", weight=600)))
parts.append(g("fade", t_linux, txt(180, 180, "Linux default, at the time of writing", 12, MUT)))
x = 14
for i, count in enumerate(COLD):
    w = 76
    parts.append(g("fade", t_again + 0.3 * i, rect(x, 200, w, 34, P, 6, LW) + txt(x + w / 2, 214, f"trip {i + 1}", 12, MUT)
                  + txt(x + w / 2, 230, count, 14, LW, code=True, weight=700)))
    x += 85
parts.append(g("fade", t_no, txt(180, 268, "no new handshake, still slow", 14, LIME, weight=600)))
figs["GoesCold"] = "\n".join(parts)

# ---------- card 12: one lost packet ----------
t_order = T(12, "strictly in order", 1.5)
t_lose = T(12, "Lose packet three", 3.5)
t_arrive = T(12, "four to eight", 5.0)
t_wait = T(12, "wait in the kernel", 6.5)
t_nothing = T(12, "sees nothing", 8.5)
t_again = T(12, "sent again", 10.5)
t_name = T(12, "head of line", 12.5)
SX = lambda i: 16 + i * 41.5
parts = [rect(8, 68, 344, 64, P, 10, MUT) + txt(20, 84, "kernel: the clerk's tray", 12, MUT, "start"),
         rect(8, 180, 344, 64, P, 10, LW) + txt(20, 196, "program", 12, MUT, "start")]
parts.append(g("fade", t_order, txt(180, 30, f"packets 1 to {LAST_HELD}, handed on in order", 13, LW, weight=600)))
t_rel = t_again + 1.0
for n in range(1, 9):
    x = SX(n - 1)
    if n < LOST:
        t_in = t_order + 0.3 * (n - 1)
        parts.append(fly(t_in, 0, -46, move(t_in + 0.9, 0, -112, pkt(x, 204, n, fill=LIME))))
    elif n == LOST:
        parts.append(during(t_lose, t_again, rect(x, 92, 34, 28, "none", 5, CORAL, 2, True) + cross(x + 17, 106, 7)))
        parts.append(fly(t_again, 0, -50, move(t_rel, 0, -112, pkt(x, 204, n, fill=LIME))))
    else:
        t_in = t_arrive + 0.22 * (n - FIRST_HELD)
        parts.append(fly(t_in, 0, -46, move(t_rel + 0.12 * (n - LOST), 0, -112, pkt(x, 204, n))))
parts.append(during(t_wait, t_rel, txt(180, 156, f"{FIRST_HELD} to {LAST_HELD} are here, but must wait", 14, CORAL, weight=600)))
parts.append(during(t_nothing, t_rel, clock(330, 156, 11)))
parts.append(g("fade", t_again, txt(180, 52, f"packet {LOST} is sent again", 13, LIME, weight=600)))
parts.append(cap("Head of line blocking", t_name, 280, LIME, 17))
figs["LostPacket"] = "\n".join(parts)

# ---------- card 13: many calls on one connection ----------
t_share = T(13, "share one connection", 1.0)
t_ride = T(13, "a balance", 4.0)
t_lost = T(13, "lost packet", 6.0)
t_two = T(13, "other two", 8.0)
t_sep = T(13, "separate connections", 10.5)
t_h2 = T(13, "does not fix", 13.5)
KIND = {"balance": WHITE, "block": LIME, "nonce": LW}
order = ["balance", "block", "nonce", "balance", "block", "nonce"]
parts = [g("fade", t_share, txt(14, 20, "one HTTP 2 connection", 14, LW, "start", weight=600) + rect(8, 30, 344, 42, P, 10, LW))]
for i, name in enumerate(order):
    x = 304 - i * 56
    if i == 1:
        parts.append(during(t_ride + 0.1 * i, t_lost, rect(x, 37, 40, 28, KIND[name], 5)))
        parts.append(g("fade", t_lost, rect(x, 37, 40, 28, "none", 5, CORAL, 2, True) + cross(x + 20, 51, 8)))
    else:
        parts.append(g("fade", t_ride + 0.1 * i, rect(x, 37, 40, 28, KIND[name], 5)))
for i, name in enumerate(("balance", "block", "nonce")):
    x = 8 + i * 118
    t = t_lost + 0.4 if name == "block" else t_two
    parts.append(g("fade", t_ride, rect(x + 4, 80, 14, 14, KIND[name], 3) + txt(x + 24, 92, name, 13, LW, "start")))
    parts.append(g("pop", t, pill(x, 100, 108, 28, "waits", CORAL, None, INK, 13)))
parts.append(g("fade", t_sep, txt(14, 156, "three connections", 14, LW, "start", weight=600)))
for i, name in enumerate(("balance", "block", "nonce")):
    y = 166 + i * 32
    lane = txt(14, y + 18, name, 13, LW, "start") + rect(80, y, 194, 26, P, 8, MID)
    lane += rect(230, y + 4, 36, 18, KIND[name], 4) if name != "block" else rect(230, y + 4, 36, 18, "none", 4, CORAL, 2, True) + cross(248, y + 13, 6)
    parts.append(g("fade", t_sep + 0.2 * i, lane))
    if name == "block":
        parts.append(g("pop", t_sep + 1.0, txt(286, y + 18, "waits", 13, CORAL, "start", weight=700)))
    else:
        parts.append(g("pop", t_sep + 1.2, tick(290, y + 13, 7) + txt(302, y + 18, "done", 13, LIME, "start", weight=700)))
parts.append(cap("HTTP 2 still runs on one TCP stream", t_h2, 284, LIME, 14))
figs["SharedLane"] = "\n".join(parts)

# ---------- card 14: two small writes wait on each other ----------
t_hold = T(14, "holds a small write", 1.5)
t_delay = T(14, "may delay that", 5.0)
t_reply = T(14, "needs the whole request", 9.0)
t_both = T(14, "Both wait", 11.0)
t_half = T(14, "half a second", 13.0)
t_fix = T(14, "in one write", 15.0)
t_off = T(14, "turn Nagle off", 17.0)
parts = [rect(8, 10, 120, 38, P, 10, LW) + txt(68, 34, "client", 14, LW, weight=700),
         rect(232, 10, 120, 38, P, 10, LIME) + txt(292, 34, "server", 14, LW, weight=700)]
head = pill(240, 62, 100, 32, "header", LW, None, G, 13)
parts.append(during(0.5, t_fix + 0.5, move(0.65, -220, 0, head)))
body = pill(20, 62, 100, 32, "body", P, CORAL, LW, 13)
parts.append(during(t_hold, t_fix, body))
parts.append(during(t_hold + 0.3, t_fix, txt(70, 116, "Nagle holds it", 13, CORAL, weight=600) + txt(70, 133, "until an ACK", 12, MUT)))
parts.append(during(t_delay, t_fix, clock(292, 126) + txt(292, 160, "ACK held back", 13, CORAL, weight=600)))
parts.append(during(t_reply, t_fix, txt(292, 178, "waiting for body", 12, MUT)))
parts.append(during(t_both, t_fix, line("M132 92 H222 m-8 -6 l8 6 l-8 6", CORAL, 2.5, True) + line("M222 126 H132 m8 -6 l-8 6 l8 6", CORAL, 2.5, True)
                    + txt(180, 114, "both wait", 14, CORAL, weight=700)))
parts.append(during(t_half, t_fix, txt(180, 210, f"under {ACK_BOUND} ms, says the standard", 13, LW)))
both = rect(232, 62, 112, 32, LIME, 8) + txt(288, 83, "header + body", 13, G, weight=700)
parts.append(fly(t_fix + 0.5, -212, 0, both))
parts.append(during(t_fix, t_fix + 1.6, txt(180, 130, "all at once", 13, LW)))
parts.append(fly(t_fix + 1.6, 220, 0, pill(20, 104, 100, 32, "reply", LIME, None, G, 13)))
parts.append(g("fade", t_fix + 0.4, pill(60, 164, 240, 34, "fix 1: one write", P, LIME, LIME, 15)))
parts.append(g("fade", t_off, pill(60, 208, 240, 34, "fix 2: Nagle off", P, LIME, LIME, 15) + txt(180, 260, "Go turns it off by default", 13, MUT)))
figs["SmallWrites"] = "\n".join(parts)

# ---------- card 15: a small pool keeps redialing ----------
t_each = T(15, "each call in flight", 3.5)
t_two = T(15, "two idle", 7.0)
t_toy = T(15, "bursts of ten", 10.0)
t_162 = T(15, "hundred and sixty two", 11.5)
t_ten = T(15, "instead of ten", 13.5)
t_size = T(15, "busiest moments", 15.0)
t_row = T(15, "takes a row", 17.5)
CX = lambda i: 22 + i * 35
parts = [txt(180, 22, f"{WIDTH} calls at once", 14, LW, weight=600)]
for i in range(WIDTH):
    parts.append(g("pop", t_each + 0.08 * i, circle(CX(i), 48, 13, WHITE) + txt(CX(i), 53, i + 1, 12, G, weight=700)))
    parts.append(g("fade", t_each + 0.08 * i, line(f"M{CX(i)} 66 V98", LIME, 3)))
    end = rect(CX(i) - 14, 102, 28, 26, LIME, 5)
    if i < KEEP:
        parts.append(g("fade", t_each + 0.08 * i, end))
    else:
        parts.append(during(t_each + 0.08 * i, t_two + 0.6, end))
        parts.append(g("fade", t_two + 0.9, rect(CX(i) - 14, 102, 28, 26, "none", 5, CORAL, 2, True) + cross(CX(i), 115, 6)))
parts.append(g("fade", t_two, line(f"M{CX(0) - 17} 134 v7 h{CX(KEEP - 1) - CX(0) + 34} v-7", LIME, 2.5) + txt(14, 160, f"pool keeps {KEEP}", 13, LIME, "start", weight=700)))
parts.append(g("fade", t_two + 0.9, txt(346, 160, f"{WIDTH - KEEP} closed, dialed again", 13, CORAL, "end", weight=600)))
parts.append(g("fade", t_two, txt(14, 177, "Go default, at the time of writing", 12, MUT, "start")))
parts.append(g("fade", t_toy, txt(180, 201, f"{BURSTS} bursts of {WIDTH}: handshakes", 13, LW, weight=600)))
for label, n, t, color, y in ((f"keep {KEEP}", SMALL_HS, t_162, CORAL, 210), (f"keep {KEEP_BIG}", BIG_HS, t_ten, LIME, 237)):
    w = 200 * n / SMALL_HS
    parts.append(g("fade", t, txt(72, y + 16, label, 13, LW, "end")) + g("grow", t, rect(80, y, w, 22, color, 4))
                 + g("fade", t + 0.6, txt(88 + w, y + 16, n, 14, color, "start", True, 700)))
parts.append(during(t_size, t_row, cap("Size the pool to the busiest moment", t_size, 280, LIME, 14)))
parts.append(g("fade", t_row, txt(180, 280, "but each one takes a descriptor row", 14, LW, weight=600)))
figs["SmallPool"] = "\n".join(parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures", "with narration timings" if CARDS else "with placeholder timings")
