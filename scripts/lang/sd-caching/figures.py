"""Generate the sd-caching short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-caching/figures.py src/components/shorts/figures/sd-caching
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-caching/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-caching"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402
import _herd  # noqa: E402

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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


HIT, STALE, STAMP, TRAP = read("hitrate.out"), read("stale.out"), read("stampede.out"), read("trap.out")
AVG = {int(h): v for h, v in find(HIT, r"avg (\d+) ([\d.]+)")}
M90, M95, M99 = find(HIT, r"misses per 1000 at 90 (\d+) at 95 (\d+) at 99 (\d+)")[0]
FASTER_90_99 = find(HIT, r"faster 90 to 99 ([\d.]+)")[0][0]
LOAD_X = find(HIT, r"database load 99 to 95 x(\d+)")[0][0]
WORST = find(STALE, r"ttl (\d+) worst stale seconds (\d+)")[0]
READS = find(STALE, r"database reads in 120 s: ttl 10 (\d+) ttl 30 (\d+) ttl 60 (\d+)")[0]
HERD = find(STAMP, r"database fetches without coalescing (\d+)")[0][0]
ONE = find(STAMP, r"database fetches with coalescing (\d+)")[0][0]
LONGEST = find(STAMP, r"longest wait (\d+) ms")[0][0]
PEAK0 = find(STAMP, r"same ttl: peak misses a second (\d+) over (\d+) seconds")[0]
PEAK10 = find(STAMP, r"ten percent jitter: peak misses a second (\d+) over (\d+) seconds")[0]
OUT_TWO, LEDGER_NEG = find(TRAP, r"cached check approved 2 withdrawals, total out (\d+), ledger balance (-\d+)")[0]
assert AVG[90] == "5.9" and AVG[99] == "1.49" and ONE == "1" and OUT_TWO == "20" and LEDGER_NEG == "-10"
CMS, SMS = _facts.CACHE_MS, _facts.SOURCE_MS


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


# ---------- the one scene every card reuses: Alice, the cache, the database ----------
BY, BH = 96, 72                       # box top and height
XA, XC, XD = 12, 142, 272             # box lefts
BW = 76
CA_, CC_, CD_ = XA + BW / 2, XC + BW / 2, XD + BW / 2        # box centres
TOP, BOT = 76, 188                    # rails: requests run along TOP, answers along BOT


def rails(t=0.2):
    top = f"M{CA_:g} {BY} V{TOP} H{CD_:g} V{BY}"
    bot = f"M{CA_:g} {BY + BH} V{BOT} H{CD_:g} V{BY + BH}"
    return g("fade", t, line(top, MID, 3) + line(bot, MID, 3))


def node(x, label, border=MID, y=BY, h=BH):
    return rect(x, y, BW, h, P, 10, border) + txt(x + BW / 2, y + 20, label, 13, LW, weight=600)


def scene(cache_rows=None, db_val="10", cache_val=None, rail=True, border_c=LIME, y=BY, h=BH, lbl=("Alice", "cache", "database")):
    """Static boxes. cache_val / db_val are drawn by the caller when they animate: pass None to skip them."""
    out = [node(XA, lbl[0], LW, y, h), node(XC, lbl[1], border_c, y, h), node(XD, lbl[2], MUT, y, h)]
    if rail:
        out.insert(0, rails())
    return join(*out)


def val(x, s, fill=LW, y=BY + 54, fs=22):
    return txt(x + BW / 2, y, s, fs, fill, weight=600)


def dot(x, y, fill=LIME, r=9, label=None, ink=G):
    out = circle(x, y, r, fill)
    if label is not None:
        out += txt(x, y + 4.5, label, 12, ink, weight=600)
    return out


def fly(pts, t0, step=0.55, fill=LIME, r=9, label=None, ink=G, stay=False, hold=0.5):
    """A dot that starts at pts[0] at time t0 and visits each point; leaves after the last one unless stay."""
    inner = dot(pts[-1][0], pts[-1][1], fill, r, label, ink)
    for i in range(len(pts) - 1, 0, -1):
        inner = move(t0 + step * (i - 1), pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1], inner)
    t_end = t0 + step * (len(pts) - 1) + hold
    return g("fade", t0, inner) if stay else during(t0, t_end, inner)


AT, CT, DT = (CA_, TOP), (CC_, TOP), (CD_, TOP)       # points on the request rail
AB, CB, DB_ = (CA_, BOT), (CC_, BOT), (CD_, BOT)       # points on the answer rail

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    scene(),
    g("up", 0.3, val(XC, "10", CORAL)),
    g("up", 0.5, val(XD, "5", LIME)),
    g("fade", 0.9, rect(XC - 4, BY - 4, BW + 8, BH + 8, "none", 12, CORAL, 3, True)),
    g("pop", 1.2, txt(180, 226, "≠", 34, CORAL, weight=600)),
    g("fade", 1.0, dot(CA_, TOP, LIME) + dot(CC_, TOP, LIME)),
    cap("fast, until it lies", 1.5, y=276),
)

# ---------- 2 the puzzle: Alice's balance goes back in time ----------
t_send, t_refresh, t_still, t_again, t_where = (T(2, "sends five", 1.4), T(2, "refreshes the app", 3.6), T(2, "still says", 5.0),
                                              T(2, "sends again", 7.6), T(2, "Where did", 9.8))
figs["StaleBalance"] = join(
    scene(),
    val(XC, "10"),
    swap(t_send + 0.7, val(XD, "10"), val(XD, "5", LIME)),
    fly([AT, DT], t_send, 0.9, LIME, 11, "5"),
    fly([AT, CT], t_refresh, 0.8, MUT, 9),
    g("fade", t_still, fly([CB, AB], t_still, 0.7, CORAL, 11, "10", INK, stay=True)),
    g("fade", t_still + 0.9, pill(12, 206, 76, 30, "shows 10", P, CORAL, CORAL, 13)),
    g("pop", t_again, pill(12, 22, 100, 34, "send again", P, CORAL, CORAL, 14)),
    g("pop", t_where, rect(150, 22, 60, 34, CORAL, 9) + txt(180, 46, "Why?", 16, INK, weight=600)),
    cap("the cache still says ten", t_still + 1.4, y=276, color=CORAL),
)

# ---------- 4 a hit and a miss ----------
t_hit, t_miss, t_copy = T(4, "A hit answers", 3.0), T(4, "A miss goes", 5.4), T(4, "leaves a copy", 9.0)
figs["HitMiss"] = join(
    scene(),
    txt(CC_, BY + 42, "Alice: 10", 13, LIME, weight=600),
    swap(t_copy, txt(CC_, BY + 62, "Bob: none", 13, MUT), txt(CC_, BY + 62, "Bob: 7", 13, LIME, weight=600)),
    fly([AT, CT], t_hit, 0.5, MUT, 8),
    fly([CB, AB], t_hit + 0.6, 0.5, LIME, 10),
    g("fade", t_hit + 1.3, tick(CA_ - 22, 212) + txt(CA_ + 18, 217, f"{CMS} ms", 14, LIME, weight=600)),
    fly([AT, CT, DT], t_miss, 0.55, MUT, 8),
    fly([DB_, CB, AB], t_miss + 1.4, 0.55, CORAL, 10),
    g("fade", t_miss + 2.5, cross(CA_ + 62, 212, 6) + txt(CA_ + 128, 217, f"{SMS} ms", 14, CORAL, weight=600)),
    cap("a hit is quick, a miss is slow", t_miss + 3.4, y=268),
)

# ---------- 5 hit rate ----------
t_r90, t_r99, t_fmt = T(5, "ninety percent", 6.0), T(5, "ninety nine", 8.4), T(5, "Misses fell", 10.5)
rows = []
for i, h in enumerate(_facts.HIT_RATES):
    y = 30 + 44 * i
    w = float(AVG[h]) / float(AVG[50]) * 196
    key = h in (90, 99)
    tt = {90: t_r90, 99: t_r99}.get(h, 1.0 + 0.4 * i)
    rows.append(g("up", 0.3 + 0.15 * i, txt(14, y + 23, f"{h}%", 16, LIME if key else MUT, "start", weight=600)
                  + rect(66, y + 4, w, 28, LIME if key else MID, 6)
                  + txt(66 + w + 8, y + 24, f"{AVG[h]} ms", 15, LIME if key else MUT, "start", weight=600)))
    if key:
        rows.append(g("fade", tt, rect(8, y - 1, 344, 38, "none", 9, LIME, 2.5)))
figs["HitRate"] = join(
    *rows,
    g("fade", 0.6, txt(180, 262, f"toy numbers: cache {CMS} ms, database {SMS} ms", 13, MUT)),
    cap(f"misses fell {int(M90) // int(M99)} times, the wait {FASTER_90_99} times", t_fmt, y=286, fs=14),
)

# ---------- 6 four places ----------
STOPS = [("phone copy", "one per user"), ("CDN", "one per region"), ("service memory", "one per server"), ("shared cache", "one for all")]
cues6 = [T(6, "phone can keep", 1.0), T(6, "So can a CDN", 3.4), T(6, "service can keep", 8.0), T(6, "shared cache", 5.8)]
parts = []
for i, (name, note) in enumerate(STOPS):
    y = 14 + 54 * i
    t = cues6[i]
    parts.append(g("up", 0.2 + 0.1 * i, rect(14, y, 184, 40, P, 10, MID) + txt(106, y + 26, name, 15, LW, weight=600)))
    parts.append(g("fade", t, rect(14, y, 184, 40, "none", 10, LIME, 3) + txt(214, y + 25, note, 13, LIME, "start", weight=600)))
y = 14 + 54 * 4
parts.append(g("up", 0.6, rect(14, y, 184, 40, P, 10, MUT) + txt(106, y + 26, "database", 15, MUT, weight=600)))
parts.append(drawn("M338 214 V50 m-8 12 l8 -12 l8 12", T(6, "The closer", 11.0), LIME, 3))
parts.append(g("fade", T(6, "The closer", 11.0), txt(262, 250, "closer to Alice", 13, LIME, weight=600)))
figs["FourPlaces"] = join(*parts, cap("closer is faster, with more copies", T(6, "more copies", 13.0), y=282, fs=14))

# ---------- 7 a cache does not know ----------
t_s7, t_now, t_hold, t_told, t_read, t_stale = (T(7, "sends five", 1.0), T(7, "now says five", 2.6), T(7, "still holds ten", 4.0),
                                               T(7, "nobody told", 5.4), T(7, "next read", 7.0), T(7, "Stale means", 9.4))
figs["CanLie"] = join(
    scene(),
    val(XC, "10"),
    swap(t_s7 + 0.7, val(XD, "10"), val(XD, "5", LIME)),
    fly([AT, DT], t_s7, 0.9, LIME, 11, "5"),
    g("fade", t_now, rect(XD - 4, BY - 4, BW + 8, BH + 8, "none", 12, LIME, 3)),
    g("fade", t_hold, rect(XC - 4, BY - 4, BW + 8, BH + 8, "none", 12, CORAL, 3, True)),
    g("fade", t_told, line(f"M{XD:g} {BY + 36} H{XC + BW:g}", MUT, 3, True) + cross((XD + XC + BW) / 2, BY + 36, 6)),
    fly([AT, CT], t_read, 0.6, MUT, 8),
    fly([CB, AB], t_read + 0.7, 0.6, CORAL, 11, "10", INK, stay=True),
    g("pop", t_stale, pill(112, 206, 136, 34, "stale", P, CORAL, CORAL, 16)),
    cap("fast, and wrong", t_stale + 0.6, y=276, color=CORAL),
)

# ---------- 8 expiry ----------
t_ttl, t_drop, t_most, t_short = T(8, "Give every copy", 0.8), T(8, "dropped", 4.2), T(8, "at most the TTL", 6.8), T(8, "A short TTL", 9.4)
w10, w30, w60 = [int(x) for x in READS]
mx = max(w10, w30, w60)
bars = []
for i, (ttl, n) in enumerate([(10, w10), (30, w30), (60, w60)]):
    y = 176 + 30 * i
    bars.append(g("fade", t_short + 0.3 * i, txt(14, y + 18, f"TTL {ttl} s", 14, LW, "start", weight=600)
                  + rect(90, y + 2, 4 + n / mx * 190, 22, CORAL if i == 0 else (MID if i == 2 else LIME), 5)
                  + txt(98 + n / mx * 190, y + 19, f"{n} reads", 13, MUT, "start")))
figs["Expiry"] = join(
    g("up", 0.2, rect(14, 18, 150, 76, P, 10, LIME) + txt(89, 40, "cached copy", 13, LW, weight=600)),
    swap(t_drop, txt(89, 72, "Alice: 10", 18, LW, weight=600), txt(89, 72, "gone", 18, MUT, weight=600)),
    g("fade", t_ttl, rect(26, 82, 126, 6, MID, 3)),
    g("shrink", t_ttl, rect(26, 82, 126, 6, LIME, 3)),
    g("fade", t_drop + 0.5, drawn("M170 56 H218 m-9 -8 l9 8 l-9 8", t_drop + 0.5, LIME, 3) + pill(224, 36, 122, 40, "fetch fresh", P, LIME, LIME, 14)),
    g("pop", t_most, pill(14, 112, 332, 36, f"stale for under {WORST[0]} s at TTL {WORST[0]}", P, CORAL, CORAL, 14)),
    *bars,
    g("fade", t_short, txt(180, 270, "120 seconds, database reads", 12, MUT)),
)

# ---------- 9 fix the cache on a write ----------
t_one, t_del, t_refill, t_wt = T(9, "One way", 1.2), T(9, "deletes the key", 2.8), T(9, "refills it", 5.6), T(9, "write through", 8.8)
t_both = T(9, "together", 11.0)
figs["OnWrite"] = join(
    scene(),
    during(0.3, t_wt, pill(88, 10, 184, 32, "delete on write", P, LIME, LIME, 14)),
    g("fade", t_wt, pill(88, 10, 184, 32, "write-through", P, LIME, LIME, 14)),
    # step one: delete
    g("out", t_del, val(XC, "10")),
    g("out", t_one + 0.7, val(XD, "10")),
    during(t_one + 1.0, t_wt + 1.4, val(XD, "5", LIME)),
    fly([AT, DT], t_one, 0.9, LIME, 11, "5"),
    during(t_del + 0.3, t_refill + 1.4, txt(CC_, BY + 54, "deleted", 14, CORAL, weight=600)),
    fly([DT, CT], t_del, 0.5, CORAL, 9),
    fly([CT, DT], t_refill, 0.5, MUT, 8),
    fly([DB_, CB], t_refill + 0.6, 0.5, LIME, 9, "5"),
    during(t_refill + 1.4, t_wt + 1.4, val(XC, "5", LIME)),
    # step two: write-through
    fly([AT, CT], t_wt + 0.4, 0.8, LIME, 11, "3"),
    fly([AT, DT], t_wt + 0.4, 0.8, LIME, 11, "3"),
    g("fade", t_wt + 1.7, val(XD, "3", LIME)),
    g("fade", t_wt + 1.7, val(XC, "3", LIME)),
    cap("write to the source, then fix the copy", t_both, y=276, fs=14),
)

# ---------- 10 the herd ----------
def grid(x0, y0, i):
    return x0 + 14 + 16 * (i % 4), y0 + 36 + 14 * (i // 4)


t_hot, t_exp, t_every, t_count, t_name = (T(10, "hot key", 0.8), T(10, "key expires", 3.0), T(10, "Every request", 5.6),
                                         T(10, "In our toy model", 8.0), T(10, "thundering herd", 11.2))
parts = [
    rails(),
    node(XA, "requests", LW), node(XC, "cache", LIME), node(XD, "database", MUT),
    g("fade", 0.4, "".join(circle(*grid(XA, BY, i), 5, MUT) for i in range(12))),
    during(t_hot, t_exp, txt(CC_, BY + 54, "hot key", 16, LIME, weight=600)),
    g("fade", t_exp, txt(CC_, BY + 54, "expired", 16, CORAL, weight=600) + rect(XC - 4, BY - 4, BW + 8, BH + 8, "none", 12, CORAL, 3, True)),
]
for i in range(12):
    (x0, y0), (x1, y1) = grid(XA, BY, i), grid(XD, BY, i)
    t = t_every + 0.12 * i
    parts.append(during(t, t + 1.0, move(t, x0 - x1, y0 - y1, circle(x1, y1, 5, CORAL))))
    parts.append(g("fade", t + 0.5, circle(x1, y1, 5, CORAL)))
parts += [
    g("pop", t_count, rect(XD - 4, BY - 4, BW + 8, BH + 8, "none", 12, CORAL, 3)),
    g("up", t_count, txt(180, 226, f"{HERD} queries, one answer", 17, CORAL, weight=600)),
    g("pop", t_name, pill(88, 20, 184, 34, "thundering herd", P, CORAL, CORAL, 15)),
]
figs["Herd"] = join(*parts)

# ---------- 11 coalescing and leases ----------
t_co, t_one11, t_wait, t_lease, t_paper = (T(11, "Coalescing lets", 0.6), T(11, "one request ask", 2.0), T(11, "wait for its answer", 3.6),
                                           T(11, "lease", 8.0), T(11, "seventeen thousand", 11.0))
OY = -40
Y1 = BY + OY
parts = [
    g("fade", 0.1, line(f"M{CA_:g} {Y1} V{TOP + OY} H{CD_:g} V{Y1}", MID, 3) + line(f"M{CA_:g} {Y1 + BH} V{BOT + OY} H{CD_:g} V{Y1 + BH}", MID, 3)),
    node(XA, "requests", LW, Y1), node(XC, "cache", LIME, Y1), node(XD, "database", MUT, Y1),
    g("fade", 0.2, "".join(circle(*grid(XA, Y1, i), 5, MUT) for i in range(12))),
    g("out", t_wait + 1.0, txt(CC_, Y1 + 54, "expired", 15, CORAL, weight=600)),
    fly([(CA_, TOP + OY), (CC_, TOP + OY), (CD_, TOP + OY)], t_one11, 0.55, LIME, 9),
    g("fade", t_wait, txt(CC_, Y1 + BH + 16, "the rest wait", 12, MUT)),
    fly([(CD_, BOT + OY), (CC_, BOT + OY), (CA_, BOT + OY)], t_wait + 0.4, 0.55, LIME, 9, hold=0.2),
    g("fade", t_wait + 1.3, txt(CC_, Y1 + 54, "5", 22, LIME, weight=600)),
    g("fade", t_wait + 1.6, tick(CA_, Y1 + BH + 28)),
    g("pop", t_one11 + 1.2, txt(CD_, Y1 + 54, f"{ONE} query", 15, LIME, weight=600)),
]
wa = _facts.PAPER_PEAK_WITHOUT / _facts.PAPER_PEAK_WITH
parts += [
    g("fade", t_lease, txt(14, 192, "lease token: once per key every ten seconds", 13, LW, "start", weight=600)),
    g("fade", t_paper, txt(14, 220, "peak, queries a second, from the paper", 12, MUT, "start")),
    g("up", t_paper, rect(14, 228, 300, 18, CORAL, 5) + txt(322, 242, "17,000", 13, CORAL, "start", weight=600)),
    g("up", t_paper + 0.5, rect(14, 252, 300 / wa, 18, LIME, 5) + txt(14 + 300 / wa + 8, 266, "1,300", 13, LIME, "start", weight=600)),
]
figs["Coalescing"] = join(*parts)

# ---------- 12 jitter ----------
t_many, t_tog, t_jit, t_k, t_ten, t_hotkey = (T(12, "many keys", 0.8), T(12, "together too", 3.0), T(12, "random jitter", 4.6),
                                              T(12, "one thousand keys", 6.8), T(12, "ten percent", 9.6), T(12, "one hot key", 12.4))
c0, c10 = _herd.expiry_counts(0), _herd.expiry_counts(0.10)
SC = 120 / _herd.KEYS
base = 224
parts = [
    g("fade", 0.2, line(f"M14 {base} H166", MUT, 2.5) + line(f"M194 {base} H346", MUT, 2.5)),
    g("fade", t_many, txt(90, 28, "same TTL", 15, CORAL, weight=600)),
    g("fade", t_jit, txt(270, 28, "10% jitter", 15, LIME, weight=600)),
]
(sec0, n0), = c0.items()
parts.append(g("up", t_tog, rect(84, base - n0 * SC, 12, n0 * SC, CORAL, 3)))
parts.append(g("fade", t_k, txt(90, 48, f"{n0} at once", 14, CORAL, weight=600)))
lo, hi = min(c10), max(c10)
step = 152 / (hi - lo + 1)
for i, s in enumerate(range(lo, hi + 1)):
    n = c10.get(s, 0)
    hgt = max(n * SC, 1)
    parts.append(g("up", t_jit + 0.12 * i, rect(194 + i * step + 1, base - hgt, step - 2, hgt, LIME, 2)))
parts.append(g("fade", t_ten, txt(270, 48, f"at most {max(c10.values())}", 14, LIME, weight=600)))
parts.append(g("fade", t_ten, txt(270, 242, f"spread over {len(c10)} seconds", 12, MUT)))
parts.append(g("fade", t_k, txt(90, 242, "one second", 12, MUT)))
parts.append(g("fade", 0.3, txt(180, 262, "1000 keys, misses each second", 12, MUT)))
parts.append(cap("one hot key still needs coalescing", t_hotkey, y=288, fs=14))
figs["Jitter"] = join(*parts)

# ---------- 13 the walk ----------
STEPS = [("read: miss", T(13, "opens the app", 0.6)), ("read: hit", T(13, "second read", 7.0)), ("write", T(13, "sends five coins", 9.6)),
         ("delete the key", T(13, "key is deleted", 12.2)), ("read: miss", T(13, "next read", 14.4))]
t_empty, t_copy13, t_five = T(13, "cache is empty", 1.8), T(13, "copy of ten", 5.0), T(13, "fetches five", 16.0)
labels = []
for i, (s, t) in enumerate(STEPS):
    t_next = STEPS[i + 1][1] if i + 1 < len(STEPS) else t + 6
    labels.append(g("fade", t, pill(104, 12, 152, 32, s, P, LIME if "miss" not in s else CORAL, LW, 14)) if i == len(STEPS) - 1
                  else during(t, t_next - 0.1, pill(104, 12, 152, 32, s, P, LIME if "miss" not in s else CORAL, LW, 14)))
t_w, t_d, t_r3 = STEPS[2][1], STEPS[3][1], STEPS[4][1]
figs["Walk"] = join(
    scene(),
    *labels,
    # database 10 -> 5
    swap(t_w + 0.9, val(XD, "10"), val(XD, "5", LIME)),
    # cache: empty, 10, then deleted, then 5
    g("out", t_copy13, txt(CC_, BY + 54, "empty", 15, MUT)),
    during(t_copy13 + 0.3, t_d + 0.3, val(XC, "10", LIME)),
    during(t_d + 0.3, t_five, txt(CC_, BY + 54, "deleted", 14, CORAL, weight=600)),
    g("fade", t_five, val(XC, "5", LIME)),
    # read 1: miss
    fly([AT, CT, DT], STEPS[0][1], 0.5, MUT, 8),
    fly([DB_, CB, AB], STEPS[0][1] + 1.4, 0.5, LIME, 10, "10"),
    # read 2: hit
    fly([AT, CT], STEPS[1][1], 0.5, MUT, 8),
    fly([CB, AB], STEPS[1][1] + 0.6, 0.5, LIME, 10, "10"),
    # write
    fly([AT, DT], t_w, 0.8, LIME, 11, "5"),
    fly([DT, CT], t_d, 0.5, CORAL, 9),
    # read 3: miss
    fly([AT, CT, DT], t_r3, 0.5, MUT, 8),
    fly([DB_, CB, AB], t_r3 + 1.4, 0.5, LIME, 10, "5"),
    g("fade", t_five + 0.8, g("pop", 0, pill(12, 206, 76, 30, "shows 5", P, LIME, LIME, 13))),
    cap("right again", t_five + 1.2, y=276),
)

# ---------- 14 never approve money from a copy ----------
t_ten, t_twice, t_yes, t_out, t_neg, t_src = (T(14, "ten coins", 0.8), T(14, "twice", 2.6), T(14, "says yes", 6.0),
                                             T(14, "Twenty coins", 7.8), T(14, "minus ten", 10.0), T(14, "at the source", 12.0))
figs["TrustCopy"] = join(
    scene(),
    g("fade", 0.3, val(XC, "10")),
    g("fade", t_twice, txt(CA_, 214, "withdraw 10", 13, LW, weight=600)),
    fly([AT, CT], t_twice, 0.6, MUT, 8, "10", LW),
    fly([AT, CT], t_yes - 0.8, 0.6, MUT, 8, "10", LW),
    g("fade", t_yes, tick(CC_ - 14, 206)),
    g("fade", t_yes + 0.5, tick(CC_ + 16, 206)),
    g("out", t_out - 0.2, val(XD, "10", LW)),
    during(t_out + 0.1, t_neg, val(XD, "0", LW)),
    g("fade", t_neg + 0.3, val(XD, LEDGER_NEG, CORAL)),
    g("fade", t_out, rect(XD - 4, BY - 4, BW + 8, BH + 8, "none", 12, CORAL, 3, True)),
    g("fade", t_out, pill(12, 12, 150, 32, f"{OUT_TWO} coins out", P, CORAL, CORAL, 15)),
    g("pop", t_src, pill(14, 240, 332, 34, "check and subtract at the database", P, LIME, LIME, 14)),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
