"""Generate the os-cpu-caches short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/os-cpu-caches/figures.py \
           src/components/shorts/figures/os-cpu-caches
Toy numbers come from sims/, timings on one machine from measured/order.out.
Animation times come from the narration's word timings in
public/shorts/os-cpu-caches/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import _toy  # noqa: E402
    import guess  # noqa: E402,F401
    import layout  # noqa: E402
    import orders  # noqa: E402
    import sharing  # noqa: E402

OUT = sys.argv[1]
SLUG = "os-cpu-caches"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- the measured run ----------
def measured():
    rows = dict()
    for line_ in open(os.path.join(HERE, "measured", "order.out")):
        head, _, rest = line_.strip().partition(" ")
        if head in ("large", "small", "layout", "sharing"):
            rows[head] = dict((k, float(v)) for k, v in (p.split("=") for p in rest.split()))
        else:
            k, _, v = line_.strip().partition("=")
            rows[k] = v
    return rows


M = measured()
L, S, LAY, SH = M["large"], M["small"], M["layout"], M["sharing"]
# The narration says these rounded values. A new run that drifts must fail here.
assert L["balances"] == 16_000_000 and S["balances"] == 2000
assert 8 <= L["ratio"] <= 11                       # "about nine times as long"
assert 12 <= L["account_order_ms"] <= 17           # "about fifteen milliseconds"
assert 120 <= L["hash_order_ms"] <= 145            # "about a hundred and thirty"
assert 0.9 <= S["ratio"] <= 1.2                    # "about the same time"
assert 5.4 <= LAY["ratio"] <= 6.6                  # "about six times faster"
assert 2.2 <= SH["ratio"] <= 2.9                   # "about two and a half times"
assert LAY["record_bytes"] == _toy.RECORD
assert M["line_bytes"].startswith(str(_toy.LINE) + " ")  # line size of the measured machine
assert int(M["cpu0_siblings"].split(",")[0]) == 0 and M["cpu0_siblings"] != M["cpu1_siblings"]

# Sourced constants: Drepper's table for a Pentium M.
NEAR_CYCLES, FAR_CYCLES = 3, 240

FIRST = list(_toy.hash_order()[:8])
WHERE = [(i, i // _toy.PER_LINE, i % _toy.PER_LINE) for i in FIRST]
LINES = _toy.ACCOUNTS * _toy.SLOT // _toy.LINE
SEQ_F, HASH_F = orders.a.fetched, orders.h.fetched
assert (layout.records.fetched, layout.column.fetched) == (1_000_000, 125_000)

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
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def fly(d, dx, dy, inner):
    """inner (drawn at its final place) appears at time d offset by dx, dy, then slides home."""
    return fade(d, g("move", d + 0.1, inner, f";--dx:{dx:.0f}px;--dy:{dy:.0f}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -8 h10 z" fill="{color}"/>'


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-8 -5 v10 z" fill="{color}"/>'


def head_l(x, y, color):
    return f'<path d="M{x:g} {y:g} l8 -5 v10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def cross(x, y, color=CORAL, r=7, w=3.5):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def num(v):
    return f"{v:,}"


# ---------- the props: core (worker), tray (cache), line of eight cells ----------
def core(cx, cy, name="core", color=LW):
    return (f'<circle cx="{cx:g}" cy="{cy - 8:g}" r="10" fill="{color}"/>'
            + f'<path d="M{cx - 17:g} {cy + 22:g} a17 18 0 0 1 34 0 z" fill="{color}"/>'
            + txt(cx, cy + 38, name, 12, MUT, weight=600))


def tray(x, y, w, h, label="tray: the cache"):
    return rect(x, y, w, h, P, 10, LIME, 2) + txt(x + 8, y + 15, label, 12, LIME, "start", weight=600)


CW, CH = 34, 30


def cells(x, y, labels, fill=P, ink=MUT, stroke=MID, w=CW, h=CH, fs=12):
    s = ""
    for k, lab in enumerate(labels):
        s += cell(x + k * w, y, lab, fill, ink, stroke, w, h, fs)
    return s


def cell(x, y, lab, fill=P, ink=MUT, stroke=MID, w=CW, h=CH, fs=12):
    s = rect(x + 1, y, w - 2, h, fill, 4, stroke, 1.5)
    if lab != "":
        s += txt(x + w / 2, y + h / 2 + fs * 0.36, lab, fs, ink, weight=600)
    return s


def frame(x, y, n=8, w=CW, h=CH, color=LW, sw=2.5):
    return rect(x - 2, y - 3, n * w + 4, h + 6, "none", 7, color, sw)


figs = {}

# ---------- cover ----------
c = [txt(24, 36, "in order", 16, LIME, "start", weight=600)]
x0, bw = 24, 26
for k in range(12):
    c.append(rect(x0 + k * bw + 2, 70, bw - 4, 34, P, 4, MID, 1.5))
for k in range(12):
    c.append(pop(0.3 + 0.1 * k, rect(x0 + k * bw + 2, 70, bw - 4, 34, LIME, 4)))
c.append(drawn(f"M{x0 + 6} 58 H{x0 + 12 * bw - 10}", 0.3, LIME, 3) + fade(1.5, head_r(x0 + 12 * bw - 2, 58, LIME)))
c.append(txt(24, 152, "by hash", 16, CORAL, "start", weight=600))
for k in range(12):
    c.append(rect(x0 + k * bw + 2, 204, bw - 4, 34, P, 4, MID, 1.5))
HOPS = [2, 9, 4, 11, 0, 7, 5]
for i, (a, b) in enumerate(zip(HOPS, HOPS[1:])):
    xa, xb = x0 + a * bw + bw / 2, x0 + b * bw + bw / 2
    c.append(drawn(f"M{xa} 200 Q{(xa + xb) / 2:g} {200 - 16 - abs(xb - xa) * 0.16:g} {xb} 200", 1.6 + 0.25 * i, CORAL, 2.5))
for i, k in enumerate(HOPS):
    c.append(pop(1.5 + 0.25 * i, rect(x0 + k * bw + 2, 204, bw - 4, 34, CORAL, 4)))
c.append(txt(180, 280, "same sum, different order", 17, LW, weight=600, cls="h"))
figs["Cover"] = "".join(c)

# ---------- 2: the same sum twice ----------
t_hold = T(2, "holds", 0.3)
t_first = T(2, "First account", 4.0)
t_then = T(2, "Then in the order", 6.0)
t_same = T(2, "Same loop", 9.0)
t_on = T(2, "On one machine", 11.0)
t_nine = T(2, "nine times", 13.0)
c = [fade(0.5, rect(16, 14, 328, 36, P, 8, MID, 1.5) + txt(30, 38, "for i in list:  total += balance[i]", 14, LW, "start", True))]
c.append(fade(t_first, txt(16, 76, "list A: account order", 13, LIME, "start", weight=600)
              + "".join(cell(16 + k * 41, 84, str(k), P, LW, LIME, 41, 28) for k in range(8))))
c.append(fade(t_then, txt(16, 134, "list B: hash order", 13, CORAL, "start", weight=600)
              + "".join(cell(16 + k * 82, 142, num(a), P, LW, CORAL, 82, 28) for k, a in enumerate(FIRST[:4]))))
c.append(fade(t_same, txt(344, 134, "same total ✓", 13, LIME, "end", weight=600)))
BAR = 250
c.append(fade(t_on, txt(16, 196, f"time, measured on one machine", 12, MUT, "start")))
wa = BAR * L["account_order_ms"] / L["hash_order_ms"]
c.append(fade(t_on, txt(16, 219, "A", 14, LIME, "start", weight=600) + txt(16, 251, "B", 14, CORAL, "start", weight=600)))
c.append(g("grow", t_on + 0.3, rect(36, 206, wa, 18, LIME, 3)))
c.append(fade(t_on + 0.8, txt(44 + wa, 220, f"{L['account_order_ms']:.0f} ms", 14, LIME, "start", True, 600)))
c.append(g("grow", t_nine - 0.4, rect(36, 238, BAR, 18, CORAL, 3)))
c.append(fade(t_nine + 0.3, txt(36 + BAR + 8, 252, f"{L['hash_order_ms']:.0f} ms", 14, CORAL, "start", True, 600)))
c.append(caption(f"About {L['ratio']:.0f} times as long. Why?", t_nine + 0.6, LW, 288, 15))
figs["SameSum"] = "".join(c)

# ---------- 4: near and far ----------
t_part = T(4, "Part six", 0.3)
t_worker = T(4, "worker", 4.0)
t_desk = T(4, "desk", 5.5)
t_tray = T(4, "small tray", 9.0)
t_three = T(4, "three", 13.0)
t_far = T(4, "two hundred and forty", 16.0)
t_cool = T(4, "cools the caches", 5.0)
c = [fade(0.4, core(44, 74) + tray(78, 44, 92, 74, "tray: cache"))]
# Part six in one picture: a switch of threads, and the tray's warm contents are gone
c.append(during(t_part, t_cool + 0.3, cells(84, 76, ["", "", ""], LIME, G, None, 27, 24)))
c.append(during(t_cool - 0.4, t_worker - 0.4, txt(124, 34, "thread switch: tray cools", 13, CORAL, weight=600)))
c.append(fade(t_tray, cells(84, 76, ["", "", ""], LIME, G, None, 27, 24)))
c.append(fade(t_desk, rect(236, 44, 108, 74, LW, 8) + txt(290, 70, "desk:", 14, G, weight=600) + txt(290, 90, "memory", 14, G, weight=600)))
c.append(fade(t_tray + 0.4, drawn("M66 132 H122 V122", t_tray + 0.4, LIME, 3)))
c.append(fade(t_desk + 0.4, drawn("M44 142 V158 H290 V126", t_desk + 0.4, CORAL, 3)))
c.append(fade(t_tray + 0.8, txt(122, 148, "near", 13, LIME, weight=600)) + fade(t_desk + 0.8, txt(230, 176, "far", 13, CORAL, weight=600)))
c.append(fade(t_three - 0.6, txt(16, 204, "clock cycles, Intel Pentium M (older)", 12, MUT, "start")
              + txt(16, 228, "tray", 13, LIME, "start", weight=600) + txt(16, 256, "desk", 13, CORAL, "start", weight=600)))
c.append(g("grow", t_three, rect(58, 216, 240 * NEAR_CYCLES / FAR_CYCLES, 14, LIME, 0)))
c.append(fade(t_three + 0.3, txt(68, 228, f"about {NEAR_CYCLES}", 13, LIME, "start", True, 600)))
c.append(g("grow", t_far, rect(58, 244, 240, 14, CORAL, 3)))
c.append(fade(t_far + 0.6, txt(346, 256, f"~{FAR_CYCLES}", 13, CORAL, "end", True, 600)))
c.append(caption(f"About {FAR_CYCLES // NEAR_CYCLES} times farther.", t_far + 1.2, LIME, 290, 14))
figs["NearFar"] = "".join(c)

# ---------- 5: the whole line comes ----------
t_never = T(5, "never carries", 0.5)
t_block = T(5, "whole block", 3.0)
t_line = T(5, "cache line", 6.0)
t_64 = T(5, "sixty four bytes", 8.0)
t_ask = T(5, "asking for one", 12.0)
t_eight = T(5, "eight balances", 14.0)
LX = (360 - 8 * CW) / 2
c = [core(34, 40), tray(78, 16, 266, 82, "tray: the cache")]
c.append(txt(LX, 172, "desk: memory", 12, MUT, "start"))
c.append(cells(LX, 180, list(range(8))))
c.append(fade(t_never, cell(LX + 3 * CW, 180, 3, LW, G, None)) + fade(t_never + 0.4, txt(LX + 3.5 * CW, 232, "ask for account 3", 13, LW, weight=600)))
c.append(fade(t_block, frame(LX, 180)))
TX = 89
c.append(fly(t_block + 0.6, 0, 180 - 46, cells(TX, 46, list(range(8)), P, LW, LIME, 31, 30) + cell(TX + 3 * 31, 46, 3, LIME, G, None, 31)))
c.append(fade(t_line, txt(LX + 8 * CW, 172, "one cache line", 13, LIME, "end", weight=600)))
c.append(fade(t_64, drawn(f"M{LX} 244 V252 H{LX + 8 * CW} V244", t_64, LIME, 2) + txt(180, 270, f"{_toy.LINE} bytes", 15, LIME, weight=600)))
c.append(fade(t_eight, txt(180, 120, f"{_toy.PER_LINE} balances for one trip", 15, LW, weight=600)))
c.append(caption(f"{_toy.PER_LINE} × {_toy.SLOT} bytes = {_toy.LINE} bytes", t_eight + 0.6, MUT, 291, 13))
figs["WholeLine"] = "".join(c)

# ---------- 6: in order ----------
t_add = T(6, "Add balances", 0.3)
t_miss = T(6, "misses", 3.0)
t_comes = T(6, "comes to the tray", 4.5)
t_next = T(6, "next seven", 6.5)
t_hits = T(6, "hits", 8.5)
t_ninth = T(6, "ninth", 10.0)
t_brings = T(6, "next line", 12.0)
W6 = 38
X6 = (360 - 8 * W6) / 2
c = [txt(X6, 24, "tray: the cache", 12, LIME, "start", weight=600), txt(X6, 154, "desk: memory", 12, MUT, "start")]
c.append(cells(X6, 164, list(range(8)), w=W6) + cells(X6, 200, list(range(8, 16)), w=W6))
c.append(rect(X6 - 4, 32, 8 * W6 + 8, 84, "none", 10, LIME, 2, True))
# line 0 flies up, then each cell is read
c.append(fly(t_comes, 0, 164 - 40, cells(X6, 40, list(range(8)), P, LW, LIME, W6)))
c.append(fly(t_brings, 0, 200 - 78, cells(X6, 78, list(range(8, 16)), P, LW, LIME, W6)))
c.append(fade(t_miss, cell(X6, 164, 0, CORAL, INK, None, W6)))
c.append(during(t_miss + 0.3, t_ninth, txt(X6, 250, "1 miss", 13, CORAL, "start", weight=600)))
c.append(pop(t_comes + 0.7, cell(X6, 40, 0, CORAL, INK, None, W6)))
step = max((t_hits - t_next) / 7, 0.16)
for k in range(1, 8):
    c.append(pop(t_next + step * (k - 1), cell(X6 + k * W6, 40, k, LIME, G, None, W6)))
c.append(fade(t_hits, txt(X6 + 4.5 * W6, 250, f"{_toy.PER_LINE - 1} hits", 14, LIME, weight=600)))
c.append(fade(t_ninth, cell(X6, 200, 8, CORAL, INK, None, W6)))
c.append(fade(t_ninth + 0.25, txt(X6, 250, "2 misses", 13, CORAL, "start", weight=600)))
c.append(pop(t_brings + 0.7, cell(X6, 78, 8, CORAL, INK, None, W6)))
c.append(during(t_comes + 0.2, t_brings, txt(346, 135, "trips to the desk: 1", 14, LW, "end", weight=600)))
c.append(fade(t_brings + 0.25, txt(346, 135, "trips to the desk: 2", 14, LW, "end", weight=600)))
c.append(caption("One trip pays for eight.", t_brings + 0.9, LIME, 290))
figs["InOrder"] = "".join(c)

# ---------- 7: prefetch ----------
t_watch = T(7, "watches", 0.5)
t_march = T(7, "march forward", 4.0)
t_fetch = T(7, "starts fetching", 5.0)
t_ask = T(7, "before you ask", 7.0)
t_name = T(7, "hardware prefetching", 9.0)
t_edge = T(7, "edge", 12.0)
t_rand = T(7, "random walk", 15.0)
BW7, BX7 = 40, 16
c = [txt(BX7, 30, "memory, line by line", 12, MUT, "start")]
for k in range(8):
    x = BX7 + k * BW7 + (10 if k >= 6 else 0)
    c.append(rect(x + 2, 92, BW7 - 4, 40, P, 5, MID, 1.5) + txt(x + BW7 / 2, 117, str(k), 13, MUT, weight=600))
for k, d in ((0, t_watch), (1, t_watch + 0.7)):
    x = BX7 + k * BW7
    c.append(fade(d, rect(x + 2, 92, BW7 - 4, 40, CORAL, 5) + txt(x + BW7 / 2, 117, str(k), 13, INK, weight=600)))
c.append(fade(t_watch + 0.4, txt(BX7 + BW7, 154, "misses", 13, CORAL, weight=600)))
c.append(drawn(f"M{BX7 + 2 * BW7} 72 H{BX7 + 6 * BW7 - 6}", t_march, LIME, 3) + fade(t_march + 0.5, head_r(BX7 + 6 * BW7 + 1, 72, LIME)))
c.append(fade(t_march + 0.2, txt(BX7 + 4 * BW7, 60, "fetch ahead", 14, LIME, weight=600)))
for i, k in enumerate(range(2, 6)):
    x = BX7 + k * BW7
    c.append(pop(t_fetch + 0.35 * i, rect(x + 2, 92, BW7 - 4, 40, LIME, 5) + txt(x + BW7 / 2, 117, str(k), 13, G, weight=600)))
c.append(fade(t_ask, txt(BX7 + 4 * BW7, 154, "already on the way", 13, LIME, weight=600)))
c.append(fade(t_name, txt(180, 180, "hardware prefetching", 16, LW, weight=600)))
wx = BX7 + 6 * BW7 + 5
c.append(fade(t_edge, line(wx, 74, wx, 138, CORAL, 4)) + fade(t_edge + 0.3, txt(BX7 + 7 * BW7 + 8, 60, "page edge", 12, CORAL, "end", weight=600)))
RY = 232
for k in range(8):
    c.append(fade(t_rand - 0.3, rect(BX7 + k * BW7 + 2, RY, BW7 - 4, 30, P, 5, MID, 1.5)))
for i, (a, b) in enumerate(((1, 6), (6, 3), (3, 7), (7, 0))):
    xa, xb = BX7 + a * BW7 + BW7 / 2, BX7 + b * BW7 + BW7 / 2
    c.append(drawn(f"M{xa} {RY - 2} Q{(xa + xb) / 2:g} {RY - 34} {xb} {RY - 2}", t_rand + 0.3 * i, CORAL, 2.5))
c.append(fade(t_rand + 0.8, txt(180, 286, "random walk: nothing to guess", 14, CORAL, weight=600)))
figs["GuessAhead"] = "".join(c)

# ---------- 8: hashed list scatters ----------
t_keeps = T(8, "keeps balances", 0.5)
t_list = T(8, "list of accounts", 3.0)
t_hash = T(8, "hash of each address", 4.5)
t_scatter = T(8, "scatters", 9.0)
t_lands = T(8, "lands somewhere", 11.0)
t_disk = T(8, "Databases short", 14.0)
c = [txt(16, 26, "list, sorted by hash", 12, MUT, "start"), txt(344, 26, "memory: by account", 12, MUT, "end")]
c.append(fade(t_keeps, rect(272, 36, 56, 220, P, 6, MID, 1.5) + txt(266, 48, "0", 12, MUT, "end") + txt(266, 256, num(LINES), 12, MUT, "end")
              + txt(300, 276, "line number", 12, MUT)))
MEMY = lambda ln: 36 + 220 * ln / LINES
for k in range(5):
    acct, ln, slot = WHERE[k]
    y = 44 + k * 40
    c.append(fade(t_list + 0.15 * k, pill(16, y, 108, 28, f"account {num(acct)}", P, LW, LW, 12)))
for k in range(5):
    acct, ln, slot = WHERE[k]
    y = 58 + k * 40
    my = MEMY(ln)
    d = t_lands + 0.4 * k - 0.4
    c.append(drawn(f"M126 {y} C190 {y} 200 {my:g} 266 {my:g}", d, CORAL, 2))
    c.append(pop(d + 0.35, rect(274, my - 3, 52, 6, CORAL, 2)))
c.append(fade(t_hash, txt(16, 264, "keccak256(address)", 13, CORAL, "start", True, 600)))
c.append(caption("Next on the list, far away in memory.", t_lands + 1.8, LIME, 294, 13))
figs["ScatteredList"] = "".join(c)

# ---------- 9: the walk by hash ----------
t_follow = T(9, "Follow", 0.3)
t_one = T(9, "first account", 1.5)
t_two = T(9, "next is in another", 4.0)
t_three = T(9, "and the next in", 5.5)
t_each = T(9, "Each trip", 7.5)
t_uses = T(9, "uses just one", 9.5)
t_full = T(9, "tray is full", 12.0)
t_thrown = T(9, "thrown out", 13.5)
W9 = 30
X9 = 98
c = [txt(16, 22, "lines fetched into the tray", 12, LIME, "start", weight=600)]
TIMES = [t_one, t_two, t_three, t_each, t_each + 0.8]
for k in range(5):
    acct, ln, slot = WHERE[k]
    y = 34 + k * 38
    row = txt(16, y + 20, f"line {num(ln)}", 12, LW, "start", weight=600)
    row += cells(X9, y, [""] * 8, P, MUT, MID, W9, 28)
    row += cell(X9 + slot * W9, y, "✓", LIME, G, None, W9, 28, 14)
    if k == 0:
        c.append(out(t_thrown, fade(TIMES[k], row)))
        c.append(fade(t_thrown + 0.3, rect(X9, y, 8 * W9, 28, "none", 5, CORAL, 2, True) + txt(X9 + 4 * W9, y + 19, "thrown out", 13, CORAL, weight=600)
                      + txt(16, y + 20, f"line {num(ln)}", 12, MUT, "start")))
    elif k == 1:
        c.append(out(t_thrown + 0.6, fade(TIMES[k], row)))
        c.append(fade(t_thrown + 0.9, rect(X9, y, 8 * W9, 28, "none", 5, CORAL, 2, True) + txt(X9 + 4 * W9, y + 19, "thrown out", 13, CORAL, weight=600)
                      + txt(16, y + 20, f"line {num(ln)}", 12, MUT, "start")))
    else:
        c.append(fade(TIMES[k], row))
c.append(fade(t_uses, txt(180, 244, f"1 used of {_toy.PER_LINE} brought", 16, LW, weight=600)))
c.append(fade(t_full, txt(180, 268, "tray full: the oldest lines go", 13, CORAL, weight=600)))
c.append(caption(f"{_toy.PER_LINE - 1} of {_toy.PER_LINE} were never used.", t_thrown + 1.0, CORAL, 292))
figs["HashWalk"] = "".join(c)

# ---------- 10: the trips counted ----------
t_toy = T(10, "toy has", 0.3)
t_tray = T(10, "tray of", 2.0)
t_acct = T(10, "one hundred and twenty five thousand", 6.0)
t_hash = T(10, "nearly a million", 9.0)
t_eight = T(10, "eight times", 12.0)
FULL = 312
c = [txt(16, 26, f"toy model: {num(_toy.ACCOUNTS)} balances", 13, LW, "start", weight=600)]
c.append(fade(t_tray, txt(16, 48, f"tray: {_toy.CACHE_LINES} lines", 13, LIME, "start", weight=600)))
c.append(fade(t_acct - 0.3, txt(16, 96, "account order: trips", 14, LIME, "start", weight=600) + rect(16, 106, FULL, 30, P, 6, MID, 1.5)))
c.append(g("grow", t_acct, rect(16, 106, FULL * SEQ_F / HASH_F, 30, LIME, 4)))
c.append(fade(t_acct + 0.6, txt(24 + FULL * SEQ_F / HASH_F, 126, num(SEQ_F), 15, LIME, "start", True, 600)))
c.append(fade(t_hash - 0.3, txt(16, 170, "hash order: trips", 14, CORAL, "start", weight=600) + rect(16, 180, FULL, 30, P, 6, MID, 1.5)))
c.append(g("grow", t_hash, rect(16, 180, FULL, 30, CORAL, 4)))
c.append(fade(t_hash + 0.9, txt(172, 200, num(HASH_F), 16, INK, "middle", True, 600)))
c.append(pop(t_eight, pill(120, 232, 120, 36, f"{HASH_F / SEQ_F:.0f} × trips", LW, LW, G, 16)))
c.append(caption("The same sum, the same answer.", t_eight + 0.7, MUT, 292, 13))
figs["TripsCount"] = "".join(c)

# ---------- 11: fits or not ----------
t_time = T(11, "We timed", 0.3)
t_big = T(11, "sixteen million", 2.0)
t_a = T(11, "account order took", 4.5)
t_h = T(11, "Hash order took", 7.0)
t_small = T(11, "two thousand", 10.0)
t_same = T(11, "about the same", 14.0)
NS = 210
top = L["hash_order_ns"]
c = [txt(16, 22, "measured on one machine", 12, MUT, "start"), txt(344, 22, "ns per balance", 12, MUT, "end")]


def bar(y, label, ns, color, d, w_override=None):
    w = NS * ns / top
    return (fade(d, txt(16, y + 14, label, 12, color, "start", weight=600)) + g("grow", d + 0.1, rect(78, y, max(w, 6), 18, color, 3))
            + fade(d + 0.7, txt(84 + w, y + 14, f"{ns:.2f}", 13, color, "start", True, 600)))


c.append(fade(t_big, txt(16, 52, f"{num(int(L['balances']))}: far bigger than the cache", 13, LW, "start", weight=600)))
c.append(bar(64, "account", L["account_order_ns"], LIME, t_a))
c.append(bar(90, "hash", L["hash_order_ns"], CORAL, t_h))
c.append(fade(t_h + 1.1, txt(344, 132, f"{L['account_order_ms']:.0f} ms vs {L['hash_order_ms']:.0f} ms", 13, MUT, "end", True)))
c.append(line(16, 148, 344, 148, MID, 2))
c.append(fade(t_small, txt(16, 176, f"{num(int(S['balances']))}: they fit in the cache", 13, LW, "start", weight=600)))
c.append(bar(188, "account", S["account_order_ns"], LIME, t_small + 1.2))
c.append(bar(214, "hash", S["hash_order_ns"], CORAL, t_small + 1.5))
c.append(pop(t_same, pill(98, 244, 164, 30, "about the same", P, LIME, LIME, 14)))
c.append(caption("Order bites past the cache.", t_same + 0.7, LIME, 294, 13))
figs["FitsOrNot"] = "".join(c)

# ---------- 12: layout ----------
t_acct = T(12, "stores more", 0.3)
t_rec = T(12, "sixty four byte record", 5.0)
t_drag = T(12, "drags", 8.0)
t_col = T(12, "packed array", 11.0)
t_eight = T(12, "holds eight", 13.0)
t_six = T(12, "six times", 16.0)
W12 = 38
X12 = (360 - 8 * W12) / 2
c = [fade(0.4, txt(X12, 22, "one toy record = one line", 12, MUT, "start"))]
for r in range(3):
    y = 30 + r * 32
    row = cell(X12, y, "bal", P, LW, MID, W12, 26) + cell(X12 + W12, y, "other fields", P, MUT, MID, 7 * W12, 26, 12)
    c.append(fade(t_acct if r == 0 else t_rec + 0.25 * (r - 1), row))
    c.append(fade(t_drag + 0.2 * r, cell(X12, y, "bal", LIME, G, None, W12, 26)))
c.append(fade(t_drag + 0.6, txt(346, 142, f"{_toy.LINE // _toy.RECORD} balance per trip", 13, CORAL, "end", weight=600)))
c.append(fade(t_col, txt(X12, 164, "packed balances only", 12, MUT, "start") + cells(X12, 172, ["bal"] * _toy.PER_LINE, LIME, G, None, W12, 26)))
c.append(fade(t_eight, txt(346, 216, f"{_toy.PER_LINE} balances per trip", 13, LIME, "end", weight=600)))
c.append(fade(t_six - 0.6, txt(X12, 244, "records", 13, CORAL, "start", weight=600) + txt(X12, 268, "packed", 13, LIME, "start", weight=600)))
c.append(g("grow", t_six - 0.4, rect(92, 232, 210, 14, CORAL, 3)) + g("grow", t_six, rect(92, 256, 210 / LAY["ratio"], 14, LIME, 3)))
c.append(fade(t_six + 0.4, txt(344, 244, f"{LAY['record_ms']:.0f} ms", 12, CORAL, "end", True, 600)
              + txt(100 + 210 / LAY["ratio"], 268, f"{LAY['column_ms']:.1f} ms", 12, LIME, "start", True, 600)))
c.append(caption("Measured on one machine.", t_six + 0.9, MUT, 292, 12))
figs["PackedColumn"] = "".join(c)

# ---------- 13: false sharing ----------
t_two = T(13, "Two workers", 0.3)
t_both = T(13, "both variables", 3.0)
t_must = T(13, "must have", 6.0)
t_bounce = T(13, "bounces", 9.0)
t_no = T(13, "share no data", 11.5)
t_name = T(13, "false sharing", 13.0)
c = [fade(t_two, core(60, 54, "core 1") + core(300, 54, "core 2", LIME))]
c.append(fade(t_two + 0.3, tray(14, 112, 140, 70, "tray 1") + tray(206, 112, 140, 70, "tray 2")))
LW13 = 14


def shared_line(x, y):
    s = cell(x, y, "A", LW, G, None, LW13 * 1.6, 26) + cell(x + LW13 * 1.6, y, "B", LIME, G, None, LW13 * 1.6, 26)
    for k in range(6):
        s += cell(x + LW13 * 3.2 + k * LW13, y, "", P, MUT, MID, LW13, 26)
    return s + frame(x, y, 1, LW13 * 9.2, 26, LW, 2)


WIDTH = LW13 * 9.2
left_x, right_x = 14 + (140 - WIDTH) / 2, 206 + (140 - WIDTH) / 2
c.append(during(t_both, t_must, txt(180, 222, "one line: A and B side by side", 13, LW, weight=600)
                + shared_line(180 - WIDTH / 2, 234)))
hops = [t_must, t_bounce, t_bounce + 0.7, t_bounce + 1.4, t_bounce + 2.1]
for i, d in enumerate(hops):
    x = left_x if i % 2 == 0 else right_x
    other = right_x if i % 2 == 0 else left_x
    body = fly(d, other - x if i else 0, 0 if i else 234 - 144, shared_line(x, 144))
    c.append(out(hops[i + 1], body) if i + 1 < len(hops) else body)
for i, d in enumerate(hops):
    x = 60 if i % 2 == 0 else 300
    lab = txt(x, 204, "writes " + ("A" if i % 2 == 0 else "B"), 13, CORAL, weight=600)
    c.append(out(hops[i + 1], fade(d + 0.2, lab)) if i + 1 < len(hops) else fade(d + 0.2, lab))
c.append(fade(t_bounce + 0.2, txt(180, 40, "the line", 13, CORAL, weight=600) + txt(180, 58, "bounces", 13, CORAL, weight=600)
              + drawn("M136 74 H224", t_bounce + 0.3, CORAL, 3) + head_r(230, 74, CORAL) + head_l(130, 74, CORAL)))
c.append(fade(t_name, txt(180, 272, "false sharing", 19, CORAL, weight=600, cls="h")))
c.append(fade(t_no, txt(180, 240, "no shared data, only a shared line", 14, LW)))
figs["FalseSharing"] = "".join(c)

# ---------- 14: own line ----------
t_pad = T(14, "Padding puts", 0.3)
t_toy = T(14, "toy", 3.0)
t_shared = T(14, "shared line two thousand", 7.0)
t_apart = T(14, "separate lines only twice", 9.0)
t_one = T(14, "On one machine", 11.0)
t_cost = T(14, "costs memory", 14.0)
c = [core(34, 40, "core 1"), core(34, 108, "core 2", LIME)]
for k, (lab, color, y) in enumerate((("A", LW, 24), ("B", LIME, 92))):
    row = cell(84, y, lab, color, G, None, 40, 30, 14) + "".join(cell(124 + i * 26, y, "", P, MUT, MID, 26, 30) for i in range(7))
    row += frame(84, y, 1, 222, 30, color, 2) + txt(346, y + 20, "pad", 12, MUT, "end")
    c.append(fade(t_pad + 0.4 * k, row))
c.append(fade(t_toy, txt(16, 164, f"toy: line moves for {num(2 * sharing.WRITES)} writes", 13, MUT, "start")))
c.append(fade(t_shared, txt(16, 188, "same line", 13, CORAL, "start", weight=600) + txt(344, 188, num(sharing.shared), 15, CORAL, "end", True, 600)))
c.append(fade(t_apart, txt(16, 210, "separate lines", 13, LIME, "start", weight=600) + txt(344, 210, num(sharing.apart), 15, LIME, "end", True, 600)))
c.append(fade(t_one, txt(16, 238, f"measured: {int(SH['same_line_ms'])} ms vs {int(SH['separate_lines_ms'])} ms", 13, LW, "start", weight=600)
              + txt(344, 238, f"{SH['ratio']:.1f} ×", 14, LIME, "end", True, 600)))
c.append(pop(t_cost, pill(60, 252, 240, 34, "pad only the busy data", P, LIME, LIME, 14)))
figs["OwnLine"] = "".join(c)

# ---------- 15: counting steps ----------
t_both = T(15, "Both passes", 0.3)
t_equal = T(15, "look equal", 4.0)
t_small = T(15, "small set", 5.5)
t_nodiff = T(15, "no difference", 8.0)
t_real = T(15, "real thing", 10.5)
t_measure = T(15, "measure first", 13.0)
c = [fade(t_both, pill(16, 22, 156, 46, "account: n steps", P, LIME, LIME, 14) + pill(188, 22, 156, 46, "hash: n steps", P, CORAL, CORAL, 14))]
c.append(pop(t_equal, txt(180, 100, "on paper: equal", 17, LW, weight=600)))
c.append(fade(t_small, rect(16, 118, 328, 56, P, 10, MID, 1.5) + txt(30, 141, f"test: {num(int(S['balances']))} balances", 14, LW, "start", weight=600)
              + txt(30, 162, "fits in the cache", 12, MUT, "start")))
c.append(pop(t_nodiff, txt(330, 154, f"{S['ratio']:.2f} ×", 20, LIME, "end", True, 600)))
c.append(fade(t_real, rect(16, 184, 328, 56, P, 10, CORAL, 2) + txt(30, 207, f"real: {int(L['balances']) // 1_000_000} million balances", 14, LW, "start", weight=600)
              + txt(30, 228, "does not fit", 12, MUT, "start")))
c.append(pop(t_real + 0.6, txt(330, 220, f"{L['ratio']:.1f} ×", 20, CORAL, "end", True, 600)))
c.append(caption("Measure at the real size.", t_measure, LIME, 272, 16))
figs["SmallTest"] = "".join(c)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
