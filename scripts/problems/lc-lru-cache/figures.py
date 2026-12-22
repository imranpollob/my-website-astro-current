"""Generate the lc-lru-cache short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-lru-cache/figures.py src/components/shorts/figures/lc-lru-cache
Walk timings come from public/shorts/lc-lru-cache/audio/manifest.json when it exists; before narration
they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import inspect, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import LRUCache, Node, run, trace_chain, trace_row, trace_writes  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-lru-cache"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


def put(k, v):
    return ("put", k, v)


def get(k):
    return ("get", k)


# ---------- the example, checked against the tested code ----------
CAP = 3
STORY = [put(1, 10), put(2, 20), put(3, 30), get(1), put(4, 40), get(1), put(5, 50), put(1, 15), get(3)]
TRACE = trace_chain(CAP, STORY)
ORDER = [keys for _, keys in TRACE]
assert ORDER == [[1], [1, 2], [1, 2, 3], [2, 3, 1], [3, 1, 4], [3, 4, 1], [4, 1, 5], [4, 5, 1], [4, 5, 1]]
assert [TRACE[i][0] for i in (3, 5, 8)] == [10, 10, -1]
WRITES = trace_writes(CAP, STORY)

# ---------- narration timings ----------
YAML_PATH = os.environ.get("YAML_PATH") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["figure"].split("/")[1]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]], [e for _, e in c["words"]]))
    return out


WORDS_T = load_words()
if WORDS_T:
    missing = [n for n in DISPLAY if n not in WORDS_T]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def _ws(c):
    return WORDS_T.get(c) or [(w, 0.4 + 0.34 * i, 0.4 + 0.34 * i + 0.3) for i, w in enumerate(toks(DISPLAY[c]))]


CARD = None


def card(name):
    global CARD
    CARD = TITLES[name]


def at(phrase, nth=1, end=False):
    """Start (or end) time of the nth occurrence of phrase in the current card's narration."""
    ws = _ws(CARD)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + len(p) - 1][2] if end else ws[i][1]
    raise SystemExit(f"card {CARD}: phrase {phrase!r} #{nth} not found")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = (f' class="{cl}"' if cl else "") + (f' style="--d:{d:.2f}s"' if d is not None else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def pill(x, y, w, h, s, fill=LIME, ink=G, fs=14, cls="", d=None, code=True):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    assert len(s) * fs * (0.6 if code else 0.55) <= w - 4, s
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{min(h / 2, 14):g}" fill="{fill}"/>'
            + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, bold=True, code=code) + "</g>")


def panel(x, y, w, h, d=0.2, cls="fade", stroke=None, fill=P):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="12" fill="{fill}"{s}/>'


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def increasing(times, gap=0.0):
    assert all(b - a >= gap for a, b in zip(times, times[1:])), times
    return times


def span(el, start=None, end=None, cls="fade"):
    """el appears at start (if given) and is gone from end (if given)."""
    if start is not None:
        el = g(cls, start, el)
    if end is not None:
        assert start is None or end - start >= 0.4, (start, end)
        el = g("out", end - 0.15, el)
    return el


def swap_text(x, y, values, times, fs=15, fills=None, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    increasing(times, 0.4)
    return "".join(span(txt(x, y, v, fs, fills[k] if fills else LW, anchor=anchor, bold=True, code=code),
                        times[k], times[k + 1] - 0.1 if k + 1 < len(values) else None)
                   for k, v in enumerate(values))


def swap_pill(x, y, w, h, values, times, fills=None, fs=15):
    increasing(times, 0.4)
    return "".join(span(pill(x, y, w, h, v, *(fills[k] if fills else (LW, G)), fs=fs), times[k],
                        times[k + 1] - 0.1 if k + 1 < len(values) else None, "pop")
                   for k, v in enumerate(values))


# ---------- chain pieces ----------
BW, BH, GW = 46, 40, 32
SLOT = [82, 147, 212, 277]  # box centres
OLD, NEW = 24, 336  # guard centres

STATE = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}


def box(cx, y, label, state="on", w=BW, h=BH, fs=14):
    fill, ink = STATE[state]
    assert len(label) * fs * 0.6 <= w - 2, label
    return (f'<rect x="{cx - w / 2:g}" y="{y:g}" width="{w}" height="{h}" rx="7" fill="{fill}"/>'
            + txt(cx, y + h / 2 + fs * 0.36, label, fs, ink, bold=True, code=True))


def guard(cx, y, label):
    return (f'<rect x="{cx - GW / 2:g}" y="{y:g}" width="{GW}" height="{BH}" rx="7" fill="{P}" stroke="{MUT}" '
            f'stroke-width="1.5" stroke-dasharray="4 3"/>' + txt(cx, y + 25, label, 12, MUT, bold=True))


def harrow(x0, x1, y, color=MUT, w=2.2):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * 6
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 4.5:g} L{bx:g} {y + 4.5:g} z" fill="{color}"/>')


def center(n):
    return OLD if n == "old" else NEW if n == "new" else SLOT[n]


def half(n):
    return GW / 2 if n in ("old", "new") else BW / 2


def fwd(a, b, y, color=MUT):
    """The next arrow of the box at place a, pointing at place b (a place is a slot number, "old" or "new")."""
    return harrow(center(a) + half(a) + 1, center(b) - half(b) - 1, y + 12, color)


def back(b, a, y, color=MUT):
    """The prev arrow of the box at place b, pointing back at place a."""
    return harrow(center(b) - half(b) - 1, center(a) + half(a) + 1, y + 28, color)


def links(places, y, color=MUT, both=True):
    out = []
    for a, b in zip(places, places[1:]):
        out.append(fwd(a, b, y, color))
        if both:
            out.append(back(b, a, y, color))
    return "".join(out)


def guards(y):
    return guard(OLD, y, "old") + guard(NEW, y, "new")


def skip_fwd(a, b, y, color=LIME):
    """a's next arrow, arching over the box between a and b."""
    x0, x1 = center(a) + 12, center(b) - 12
    return (f'<path d="M{x0:g} {y:g} C{x0 + 18:g} {y - 19:g} {x1 - 18:g} {y - 19:g} {x1 - 3:g} {y - 5:g}" stroke="{color}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x1:g} {y:g} l-9 -3 l6 -7 z" fill="{color}"/>')


def skip_back(b, a, y, color=LIME):
    """b's prev arrow, arching under the box between a and b."""
    x0, x1 = center(b) - 12, center(a) + 12
    y1 = y + BH
    return (f'<path d="M{x0:g} {y1:g} C{x0 - 18:g} {y1 + 19:g} {x1 + 18:g} {y1 + 19:g} {x1 + 3:g} {y1 + 5:g}" stroke="{color}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x1:g} {y1:g} l9 3 l-6 7 z" fill="{color}"/>')


# the table: one chip per key, at a fixed place whatever the chain order is
CHIP = {1: 118, 2: 170, 3: 222, 4: 274, 5: 326}


def table_panel(y, d=0.2):
    return panel(8, y, 344, 34, d) + txt(20, y + 22, "table", 13, MUT, anchor="start", bold=True)


def chip(key, y, state="on", x=None):
    fill, ink = STATE[state]
    x = CHIP[key] if x is None else x
    return (f'<rect x="{x - 18:g}" y="{y + 5:g}" width="36" height="24" rx="7" fill="{fill}"/>'
            + txt(x, y + 22, str(key), 14, ink, bold=True, code=True))


def wire(key, ty, cx, by, color=MUT):
    """The table's pointer from a key's chip to its box."""
    return f'<path d="M{CHIP[key]:g} {ty + 29:g} L{cx:g} {by - 3:g}" stroke="{color}" stroke-width="1.6" stroke-dasharray="3 3" fill="none"/>' \
           f'<circle cx="{cx:g}" cy="{by - 3:g}" r="3.5" fill="{color}"/>'


def ring(cx, y, w=BW, h=BH, color=LIME, sw=3):
    return (f'<rect x="{cx - w / 2 - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="9" fill="none" '
            f'stroke="{color}" stroke-width="{sw}"/>')


figs = {}

# ---------- Cover (its final state is the thumbnail) ----------
cov = [txt(180, 28, "room for 3 keys", 16, MUT, bold=True)]
calls = ["put(1, 10)", "put(2, 20)", "put(3, 30)", "get(1)", "put(4, 40)"]
for i, c in enumerate(calls):
    x = 26 + (i % 3) * 108
    y = 44 + (i // 3) * 38
    cov.append(pill(x, y, 100, 30, c, LW, G, 13, "up", 0.2 + 0.2 * i))
assert ORDER[4] == [3, 1, 4]
cov.append(panel(14, 128, 242, 88, 1.0))
for i, k in enumerate((1, 4, 3)):
    cov.append(g("pop", 1.2 + 0.15 * i, box(56 + i * 78, 148, f"{k}:{k * 10}", "on", 64, 48, 16)))
cov.append(g("fade", 1.9, f'<rect x="270" y="148" width="74" height="48" rx="7" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/>'
             + txt(307, 177, "2:20", 16, CORAL, bold=True, code=True) + txt(307, 216, "thrown out", 13, CORAL, bold=True)))
assert run(LRUCache, CAP, STORY[:5] + [get(2)]) == [10, -1]
cov.append(pill(56, 238, 248, 46, "get(2) → -1", LIME, G, 20, "pop", 2.4))
figs["Cover"] = "\n".join(cov)

# ---------- The problem: put and get ----------
card("the-problem")
t_put = at("Put saves")
t_get = at("Get hands")
t_miss = at("minus one")
t_room = at("room for three")
t_lru = at("LRU means")
puts = increasing([t_put, t_put + 0.8, t_put + 1.6], 0.5)
pr = [panel(8, 6, 344, 42)]
pr.append(span(txt(180, 32, "a small store: room for 3", 15, MUT, bold=True), 0.3, t_put))
pr.append(swap_text(180, 33, ["put(1, 10)", "put(2, 20)", "put(3, 30)", "get(3)", "get(7)"],
                    puts + [t_get, t_miss - 0.1], fs=17))
assert run(LRUCache, CAP, STORY[:3] + [get(7)]) == [-1]
SX = [72, 180, 288]
for i, x in enumerate(SX):
    pr.append(f'<rect class="fade" style="--d:0.3s" x="{x - 48}" y="90" width="96" height="60" rx="10" fill="{P}" stroke="{MID}" stroke-width="2" stroke-dasharray="5 4"/>')
    pr.append(txt(x, 82, f"slot {i + 1}", 12, MUT, cls="fade", d=0.3))
    pr.append(g("drop", puts[i] + 0.15, g("fade", puts[i] + 0.15, box(x, 96, f"{i + 1}:{(i + 1) * 10}", "on", 84, 48, 18))))
pr.append(g("pop", t_room, "".join(ring(x, 90, 96, 60) for x in SX)))
# get hands back the value: a look-up of key 3 is shown, and it changes nothing yet (key 3 is already the newest)
assert trace_chain(CAP, STORY[:3] + [get(3)])[-1] == (30, [1, 2, 3])
pr.append(span(ring(SX[2], 96, 84, 48, LW), t_get, t_miss))
pr.append(span(pill(228, 164, 120, 32, "→ 30", LIME, G, 17), t_get + 0.3, t_miss, "pop"))
pr.append(pill(228, 164, 120, 32, "→ -1", CORAL, INK, 17, "pop", t_miss))
pr.append(txt(120, 185, "no such key:", 13, MUT, cls="fade", d=t_miss - 0.2))
pr.append(g("up", t_lru, f'<rect x="16" y="214" width="328" height="62" rx="12" fill="{P}"/>'
            + txt(180, 240, "LRU = Least Recently Used", 17, LIME, bold=True)
            + txt(180, 263, "when full, that one is thrown out", 13, MUT)))
figs["TheProblem"] = "\n".join(pr)

# ---------- The problem: who leaves ----------
card("who-leaves")
t_hold = at("holds keys one")
t_call = at("get one is")
t_fresh = at("fresh again")
t_four = at("put key four")
t_no = at("no room")
t_two = at("Key two was")
t_leaves = at("it leaves")
t_one = at("Key one came")
t_stays = at("it stays")
WX = [68, 180, 292]
wl = [panel(8, 6, 344, 42),
      swap_text(180, 33, ["call 1, 2, 3: three puts", "call 4: get(1) → 10", "call 5: put(4, 40)"],
                [t_hold, t_call, t_four], fs=15),
      txt(180, 186, "last used at call number", 13, MUT, cls="fade", d=t_hold + 0.6)]
for i, x in enumerate(WX):
    wl.append(f'<rect class="fade" style="--d:0.2s" x="{x - 46}" y="92" width="92" height="56" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>')
for i, x in enumerate(WX):
    k = i + 1
    el = box(x, 96, f"{k}:{k * 10}", "on", 84, 48, 18)
    end = t_leaves if k == 2 else None
    body = span(el, t_hold + 0.25 * i, end, "pop")
    wl.append(body)
tags = [(WX[0], ["1", "4"], [t_hold + 0.6, t_fresh]), (WX[1], ["2", "5"], [t_hold + 0.85, t_leaves + 0.6]),
        (WX[2], ["3"], [t_hold + 1.1])]
for x, vals, times in tags:
    wl.append(swap_text(x, 214, vals, times, fs=22, fills=[LW, LIME][: len(vals)]))
wl.append(span(box(WX[0], 96, "1:10", "hit", 84, 48, 18), t_fresh, None, "pop"))
wl.append(g("pop", t_no, f'<rect x="98" y="54" width="164" height="28" rx="10" fill="{CORAL}"/>'
            + txt(180, 73, "full: 3 of 3", 14, INK, bold=True)))
wl.append(span(box(WX[1], 96, "2:20", "bad", 84, 48, 18) + txt(WX[1], 168, "oldest use", 14, CORAL, bold=True),
               t_two, t_leaves + 0.3, "pop"))
# 2 falls out, 4 takes its place
wl.append(g("out", t_leaves + 1.1, walk(g("fade", t_leaves, box(WX[1], 236, "2:20", "bad", 84, 40, 18)), [(WX[1], 96), (WX[1], 236)], [t_leaves])))
wl.append(g("drop", t_leaves + 0.55, g("fade", t_leaves + 0.55, box(WX[1], 96, "4:40", "hit", 84, 48, 18))))
wl.append(g("pop", t_one, ring(WX[0], 96, 84, 48, LW) + txt(WX[0], 168, "first in", 14, LW, bold=True)))
wl.append(caption("Oldest use leaves, not oldest arrival.", t_stays, y=266, fs=15))
figs["WhoLeaves"] = "\n".join(wl)

# ---------- The rules ----------
card("rules")
t_keys = at("three thousand")
t_calls = at("two hundred thousand")
t_both = at("Both must")
t_getuse = at("A get counts")
t_putuse = at("So does a put")
t_change = at("changes the value")
t_nobody = at("nobody leaves")
ru = [g("up", t_keys, f'<rect x="8" y="6" width="166" height="66" rx="12" fill="{P}"/>'
        + txt(91, 38, "3,000", 24, LW, bold=True, code=True) + txt(91, 60, "keys at most", 13, MUT)),
      g("up", t_calls, f'<rect x="186" y="6" width="166" height="66" rx="12" fill="{P}"/>'
        + txt(269, 38, "200,000", 24, LW, bold=True, code=True) + txt(269, 60, "calls at most", 13, MUT)),
      pill(8, 82, 344, 34, "get, put: O(1) average time", LIME, G, 16, "pop", t_both)]
ru.append(g("fade", t_getuse, txt(16, 140, "get(k) counts as a use", 14, LW, anchor="start", bold=True)
            + txt(16, 164, "put(k, v) on an old key too", 14, LW, anchor="start", bold=True)))
assert run(LRUCache, CAP, [put(1, 10), put(1, 15), get(1)]) == [15]
ru.append(span(txt(180, 190, "put(1, 15)", 15, LIME, bold=True, code=True), t_putuse))
RX = [90, 180, 270]
for i, x in enumerate(RX):
    k = i + 1
    ru.append(span(box(x, 204, f"{k}:{k * 10}", "on", 76, 40, 15), t_putuse + 0.1 * i, t_change if k == 1 else None))
ru.append(span(box(RX[0], 204, "1:15", "hit", 76, 40, 15), t_change, None, "pop"))
ru.append(txt(180, 272, "same count: nobody leaves", 15, LIME, bold=True, cls="fade", d=t_nobody))
figs["Rules"] = "\n".join(ru)

# ---------- Think first ----------
card("think-order")
t_vals = at("values alone")
t_line = at("Line the keys")
t_left = at("next to leave")
t_right = at("safest on")
t_call = at("think about each")
t_which = at("Which key moves")
t_where = at("Where does it")
TXS = [88, 180, 272]
th = [txt(180, 24, "after put 1, put 2, put 3", 13, MUT, bold=True, cls="fade", d=t_vals)]
th.append(f'<path class="draw" style="--d:{t_line:.2f}s" pathLength="1" d="M30 132 H330" stroke="{MUT}" stroke-width="3" stroke-linecap="round" fill="none"/>')
for i, x in enumerate(TXS):
    th.append(g("pop", t_line + 0.3 * i + 0.2, box(x, 74, f"{i + 1}:{(i + 1) * 10}", "on", 72, 44, 16)))
th.append(txt(62, 154, "next to leave", 14, CORAL, bold=True, cls="fade", d=t_left))
th.append(txt(312, 154, "safest", 14, LIME, bold=True, cls="fade", d=t_right))
th.append(g("pop", t_call, pill(52, 180, 112, 34, "get(1) ?", LW, G, 16) + pill(196, 180, 112, 34, "put(2) ?", LW, G, 16)))
th.append(g("pop", t_which, ring(TXS[0], 74, 72, 44, LW) + ring(TXS[1], 74, 72, 44, LW)))
th.append(g("fade", t_where, f'<path d="M{TXS[0]} 68 C{TXS[0] + 20} 30, 290 30, 312 62" stroke="{LW}" stroke-width="2.5" stroke-dasharray="6 5" fill="none" stroke-linecap="round"/>'
            + txt(226, 66, "?", 24, LW, bold=True, code=True)))
th.append(caption("Which calls move a key, and to where?", t_where + 0.8, y=262))
figs["ThinkOrder"] = "\n".join(th)

# ---------- The obvious way: one row ----------
card("one-row")
assert trace_row(CAP, STORY[:5], 1) == ([3, 1], [4])
t_ask = at("Ask for key one")
t_read = at("Read along")
t_three = at("Three is not")
t_is = at("one is")
t_pull = at("Pull it out")
t_slide = at("four slides")
t_end = at("one goes to")
t_five = at("put five")
t_join = at("joins the end")
t_long = at("too long")
t_front = at("front pair leaves")
t_every = at("everyone slides")
RXS = [58, 138, 218, 298]
RY, DY = 96, 168
ro = [panel(8, 6, 344, 42)]
ro.append(span(txt(180, 32, "one row of pairs, room for 3", 15, MUT, bold=True), 0.3, t_ask))
ro.append(swap_text(180, 33, ["get(1)", "put(5, 50)"], [t_ask, t_five], fs=17))
ro.append(txt(20, 72, "oldest", 13, CORAL, anchor="start", bold=True, cls="fade", d=0.2))
ro.append(txt(340, 72, "newest", 13, LIME, anchor="end", bold=True, cls="fade", d=0.2))
for x in RXS[:3]:
    ro.append(f'<rect class="fade" style="--d:0.2s" x="{x - 34}" y="{RY - 4}" width="68" height="48" rx="9" fill="none" stroke="{MID}" stroke-width="2"/>')
ro.append(span(f'<rect x="{RXS[3] - 34}" y="{RY - 4}" width="68" height="48" rx="9" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/>'
               + txt(RXS[3], RY + 64, "too long", 13, CORAL, bold=True), t_long, t_every))
increasing([t_ask, t_read, t_three, t_is, t_pull, t_slide, t_end, t_five, t_join, t_long, t_front, t_every])
# 3:30 sits at the front until put(5, 50) pushes it out
ro.append(g("out", t_front + 0.3, walk(g("fade", 0.2, box(RXS[0], DY + 34, "3:30", "on", 60)), [(RXS[0], RY), (RXS[0], DY + 34)], [t_front])))
# 1:10 is read, pulled out, and dropped back at the end; it slides left when 3 leaves
ro.append(walk(g("fade", 0.3, box(RXS[1], RY, "1:10", "on", 60)) + span(ring(RXS[1], RY, 60), t_is, t_end + 0.6),
               [(RXS[1], RY), (RXS[1], DY), (RXS[2], DY), (RXS[2], RY), (RXS[1], RY)],
               [t_pull, t_end, t_end + 0.45, t_every]))
# 4:40 slides into the gap, then left again
ro.append(walk(g("fade", 0.4, box(RXS[0], RY, "4:40", "on", 60)),
               [(RXS[2], RY), (RXS[1], RY), (RXS[0], RY)], [t_slide, t_every]))
ro.append(g("drop", t_join, g("fade", t_join, walk(box(RXS[2], RY, "5:50", "hit", 60), [(RXS[3], RY), (RXS[2], RY)], [t_every]))))
# the read pointer
ptr = (f'<path d="M{RXS[1]} {RY + 50} l-7 11 h14 z" fill="{LW}"/>' + txt(RXS[1], RY + 76, "read", 13, LW, bold=True))
ro.append(span(walk(ptr, [(RXS[0], 0), (RXS[1], 0)], [t_is - 0.3]), t_read, t_pull))
ro.append(span(txt(RXS[0], RY + 92, "not 1", 13, CORAL, bold=True), t_three, t_pull))
steps = [("2 pairs read", t_is + 0.2), ("1 pair slid left", t_slide + 0.3)]
ro.append(span(txt(180, 248, steps[0][0] + " ...", 15, LW, bold=True, code=True), steps[0][1], steps[1][1]))
ro.append(span(txt(180, 248, "2 read + 1 slid = 3 steps", 15, LW, bold=True, code=True), steps[1][1], t_five))
ro.append(span(txt(180, 248, "3 leaves, the rest slide", 15, CORAL, bold=True, code=True), t_front))
ro.append(caption("The row is the order of use.", t_every + 0.5, y=284))
figs["OneRow"] = "\n".join(ro)

# ---------- The cost of the row ----------
card("row-cost")
t_three = at("three pairs")
t_thousand = at("three thousand")
t_steps = at("thousand steps")
t_end = at("A key near the end")
t_frontk = at("A key near the front")
t_calls = at("Two hundred thousand")
t_six = at("six hundred million")
N, CALLS = 3000, 200_000
assert N * CALLS == 600_000_000
CELLS = 40
co = [txt(180, 22, "a full row: 3,000 pairs", 15, LW, bold=True, cls="fade", d=t_thousand)]


def strip(y, read, d):
    """40 cells standing for 3,000 pairs: the first `read` are read, the rest slide."""
    out = []
    for i in range(CELLS):
        fill = LW if i < read else CORAL
        out.append(f'<rect class="pop" style="--d:{d + 0.025 * i:.2f}s" x="{16 + 8.2 * i:g}" y="{y}" width="6.4" height="24" rx="2" fill="{fill}"/>')
    return "".join(out)


for label, y, read, d in (("key near the end: long read", 58, 36, t_end), ("key near the front: long slide", 124, 4, t_frontk)):
    co.append(txt(16, y - 8, label, 13, MUT, anchor="start", bold=True, cls="fade", d=d))
    co.append(strip(y, read, d + 0.2))
    co.append(txt(344, y + 42, "3,000 steps", 14, LW, anchor="end", bold=True, code=True, cls="fade", d=d + 1.2))
    co.append(f'<g class="fade" style="--d:{d + 1.2:.2f}s"><rect x="16" y="{y + 32}" width="12" height="12" rx="2" fill="{LW}"/>'
              + txt(34, y + 42, "read", 12, MUT, anchor="start")
              + f'<rect x="76" y="{y + 32}" width="12" height="12" rx="2" fill="{CORAL}"/>' + txt(94, y + 42, "slid", 12, MUT, anchor="start") + "</g>")
co.append(txt(180, 204, "200,000 calls x 3,000 steps", 15, LW, bold=True, code=True, cls="fade", d=t_calls))
co.append(g("pop", t_six, f'<rect x="16" y="218" width="328" height="46" rx="12" fill="{CORAL}"/>'
            + txt(180, 249, "600,000,000 steps", 22, INK, bold=True, code=True)))
co.append(caption("Too much work for every call.", t_six + 1.0, y=290, color=MUT, fs=14))
figs["RowCost"] = "\n".join(co)

# ---------- A better way: a table for values, a row for the order ----------
card("table-row")
t_add = at("Add a lookup")
t_inst = at("Finding is instant")
t_miss = at("missing key")
t_row = at("row of keys")
t_newest = at("make key one")
t_walk = at("you walk to it")
t_pull = at("pull it out")
t_slide = at("slide the rest")
t_slow = at("Moving is still")
tr = [panel(8, 6, 344, 42), pill(108, 12, 144, 30, "get(1)", LW, G, 16, "pop", t_add + 0.6),
      txt(20, 78, "table: key → value", 13, MUT, anchor="start", bold=True, cls="fade", d=t_add)]
for i, k in enumerate((1, 3, 4)):
    x = 78 + i * 102
    tr.append(g("up", t_add + 0.25 * i + 0.2, f'<rect x="{x - 42}" y="86" width="84" height="36" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + txt(x, 110, f"{k} → {k * 10}", 15, LW, bold=True, code=True)))
tr.append(g("pop", t_inst, ring(78, 86, 84, 36) + txt(78, 142, "1 step ✓", 14, LIME, bold=True)))
tr.append(g("pop", t_miss, txt(280, 142, "no 7? -1, 1 step", 13, MUT, bold=True)))
increasing([t_add, t_inst, t_miss, t_row, t_newest, t_walk, t_pull, t_slide, t_slow])
KX, KY = [90, 180, 270], 178
tr.append(txt(20, 166, "row: order of use", 13, MUT, anchor="start", bold=True, cls="fade", d=t_row))
for i, x in enumerate(KX):
    tr.append(f'<rect class="fade" style="--d:{t_row:.2f}s" x="{x - 30}" y="{KY - 4}" width="60" height="44" rx="9" fill="none" stroke="{MID}" stroke-width="2"/>')
tr.append(g("fade", t_row, box(KX[0], KY, "3", "on", 52, 36, 17)))
tr.append(walk(g("fade", t_row + 0.15, box(KX[2], KY, "1", "on", 52, 36, 17)),
               [(KX[1], KY), (KX[1], KY + 54), (KX[2], KY + 54), (KX[2], KY)], [t_pull, t_slide + 0.45, t_slide + 0.9]))
tr.append(walk(g("fade", t_row + 0.3, box(KX[1], KY, "4", "on", 52, 36, 17)), [(KX[2], KY), (KX[1], KY)], [t_slide]))
ptr = f'<path d="M{KX[1]} {KY + 42} l-7 11 h14 z" fill="{CORAL}"/>' + txt(KX[1], KY + 68, "search", 13, CORAL, bold=True)
tr.append(span(walk(ptr, [(KX[0], 0), (KX[1], 0)], [t_walk + 0.4]), t_walk, t_pull))
tr.append(caption("Finding: 1 step. Moving: walk the row.", t_slow, y=272, color=LW, fs=14))
figs["TableRow"] = "\n".join(tr)

# ---------- The key idea ----------
card("key-idea")
t_own = at("own box")
t_point = at("table point at")
t_chain = at("Chain the boxes")
t_both = at("arrows both ways")
t_guard = at("guard box")
t_lift = at("lifts out")
t_join = at("neighbors join")
t_slides = at("nothing slides")
t_name = at("doubly linked list")
CY = 112
KEYS = ORDER[4]  # 3, 1, 4
ki = [table_panel(8)]
for i, k in enumerate(sorted(KEYS)):
    ki.append(g("pop", t_point + 0.15 * i, chip(k, 8)))
for i, k in enumerate(KEYS):
    ki.append(g("pop", t_own + 0.2 * i, box(SLOT[i], CY, f"{k}:{k * 10}")))
    ki.append(g("fade", t_point + 0.3 + 0.15 * i, wire(k, 8, SLOT[i], CY)))
places = ["old", 0, 1, 2, "new"]
for i, (a, b) in enumerate(zip(places, places[1:])):
    # arrows that touch a guard wait for the guard to appear
    end_pair = "old" in (a, b) or "new" in (a, b)
    ki.append(g("fade", t_guard + 0.2 if end_pair else t_chain + 0.2 * i, fwd(a, b, CY, LW)))
    ki.append(g("fade", t_guard + 0.4 if end_pair else t_both + 0.2 * i, back(b, a, CY, MUT)))
ki.append(g("pop", t_guard, guards(CY)))
ki.append(txt(16, 172, "oldest use", 13, CORAL, anchor="start", bold=True, cls="fade", d=t_chain))
ki.append(txt(344, 172, "newest use", 13, LIME, anchor="end", bold=True, cls="fade", d=t_chain))
# a small demonstration: lift the middle box, join its neighbours
ki.append(g("up", t_lift - 0.3, txt(16, 196, "lift one out:", 13, MUT, anchor="start", bold=True)))
DEMO = [96, 180, 264]
ky = 204
ki.append(g("fade", t_lift - 0.2, box(DEMO[0], ky, "3", "on", 40, 30) + box(DEMO[2], ky, "4", "on", 40, 30)))
ki.append(walk(g("fade", t_lift - 0.2, box(DEMO[1], ky + 34, "1", "hit", 40, 26)), [(DEMO[1], ky), (DEMO[1], ky + 34)], [t_lift]))
ki.append(g("fade", t_join, harrow(DEMO[0] + 23, DEMO[2] - 23, ky + 9, LIME, 2.5) + harrow(DEMO[2] - 23, DEMO[0] + 23, ky + 21, LIME, 2.5)))
ki.append(g("pop", t_slides, txt(326, 224, "no slide", 13, LIME, bold=True)))
ki.append(caption("Table + doubly linked list", t_name, y=288))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: two arrows ----------
card("two-arrows")
t_remove = at("To remove a box")
t_before = at("box before it")
t_fwd = at("With forward arrows")
t_cannot = at("cannot tell")
t_walk = at("walk from the")
t_with = at("With a back arrow")
t_knows = at("knows key three")
t_two = at("Change two")
t_out = at("it is out")
increasing([t_remove, t_before, t_fwd, t_cannot, t_walk, t_with, t_knows, t_two, t_out])
AY, BY = 44, 180
plc = ["old", 0, 1, 2, "new"]
ta = [txt(16, 16, "forward arrows only", 14, CORAL, anchor="start", bold=True, cls="fade", d=t_fwd)]
ta.append(g("fade", 0.2, guards(AY) + "".join(box(SLOT[i], AY, f"{k}:{k * 10}") for i, k in enumerate(KEYS))
            + links(plc, AY, MUT, both=False)))
ta.append(g("pop", t_remove, ring(SLOT[1], AY, BW, BH, LW)))
ta.append(g("pop", t_before, ring(SLOT[0], AY, BW, BH, CORAL)))
ta.append(txt(SLOT[1], AY - 8, "who points at me?", 13, LW, bold=True, cls="fade", d=t_cannot))
ptr = f'<path d="M{SLOT[0]} {AY + 46} l-7 11 h14 z" fill="{CORAL}"/>'
ta.append(g("fade", t_walk, walk(ptr, [(OLD, 0), (SLOT[0], 0)], [t_walk + 0.6])))
ta.append(txt(OLD - 8, AY + 75, "walk from the start", 13, CORAL, anchor="start", bold=True, cls="fade", d=t_walk))
ta.append(f'<path class="fade" style="--d:{t_with:.2f}s" d="M16 134 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>')
ta.append(txt(16, 164, "with back arrows", 14, LIME, anchor="start", bold=True, cls="fade", d=t_with))
ta.append(g("fade", t_with, guards(BY) + box(SLOT[0], BY, "3:30") + box(SLOT[2], BY, "4:40")
            + links(["old", 0], BY) + links([2, "new"], BY)))
ta.append(walk(g("fade", t_with, box(SLOT[1], BY + 50, "1:10")), [(SLOT[1], BY), (SLOT[1], BY + 50)], [t_two + 0.5]))
ta.append(g("out", t_two + 0.2, g("fade", t_with, links([0, 1, 2], BY))))
ta.append(span(harrow(SLOT[1] - BW / 2 - 1, SLOT[0] + BW / 2 + 1, BY + 28, LIME, 3.5), t_knows, t_two + 0.3))
ta.append(g("fade", t_two + 0.2, fwd(0, 2, BY, LIME)))
ta.append(g("fade", t_two + 0.6, back(2, 0, BY, LIME)))
ta.append(txt(300, BY + 74, "2 changes ✓", 14, LIME, bold=True, cls="pop", d=t_out))
figs["TwoArrows"] = "\n".join(ta)

# ---------- the three walks, checked arrow by arrow against solution.trace_writes ----------
TY, BX, DRY = 40, 112, 184


def write_line(w):
    name = lambda n: "guard" if n in ("old", "new") else str(n)
    return f"{name(w[0])}.{w[1]} = {name(w[2])}"


def step_line(writes, times, extra=()):
    """The readout line at the bottom: the arrow being changed, in code words."""
    vals = [write_line(w) for w in writes]
    return vals, times


def counter(x, y, n, t):
    return pill(x, y, 26, 24, str(n), LIME, G, 14, "pop", t)


# walk 1: get(1) on 3, 1, 4
card("walk-get")
t_ask = at("Ask for key one")
t_tbl = at("table points")
t_w1 = at("Key three now")
t_w2 = at("Key four points back")
t_out = at("Key one is out")
t_join = at("joins the new end")
t_w3 = at("points back to four")
t_w4 = at("on to the guard")
t_w5 = at("Four points on")
t_w6 = at("guard points back")
t_six = at("Six arrow")
t_ten = at("answer is ten")
w = WRITES[5]
assert w == [(3, "next", 4), (4, "prev", 3), (1, "prev", 4), (1, "next", "new"), (4, "next", 1), ("new", "prev", 1)]
wt = increasing([t_w1, t_w2, t_w3, t_w4, t_w5, t_w6], 0.35)
assert t_out >= t_w2 + 0.4 and t_join > t_out and t_w3 >= t_join + 0.4
# places before: 3 at slot 0, 1 at slot 1, 4 at slot 2; after: 3 at 0, 4 at 2, 1 at 3
wg = [swap_pill(108, 2, 144, 30, ["get(1)", "get(1) → 10"], [t_ask, t_ten], fills=[(LW, G), (LIME, G)])]
wg.append(table_panel(TY) + "".join(chip(k, TY) for k in (1, 3, 4)))
wg.append(wire(3, TY, SLOT[0], BX) + wire(4, TY, SLOT[2], BX))
wg.append(g("out", t_out, wire(1, TY, SLOT[1], BX)))
wg.append(span(chip(1, TY, "hit") + wire(1, TY, SLOT[1], BX, LIME), t_tbl, t_out + 0.1))
wg.append(span(chip(1, TY, "hit") + wire(1, TY, SLOT[3], BX, LIME), t_join + 0.7))
wg.append(guards(BX) + box(SLOT[0], BX, "3:30") + box(SLOT[2], BX, "4:40") + links(["old", 0], BX))
# arrows as they were, each removed when the code overwrites or detaches it
wg.append(g("out", t_w1, fwd(0, 1, BX)))
wg.append(g("out", t_w2, back(2, 1, BX)))
wg.append(g("out", t_out, back(1, 0, BX) + fwd(1, 2, BX)))
wg.append(g("out", t_w5, fwd(2, "new", BX)))
wg.append(g("out", t_w6, back("new", 2, BX)))
# the six writes
wg.append(span(skip_fwd(0, 2, BX), t_w1))
wg.append(span(skip_back(2, 0, BX), t_w2))
wg.append(span(back(3, 2, BX, LIME), t_w3))
wg.append(span(fwd(3, "new", BX, LIME), t_w4))
wg.append(span(fwd(2, 3, BX, LIME), t_w5))
wg.append(span(back("new", 3, BX, LIME), t_w6))
# the box itself: down, across, up
one = box(SLOT[3], BX, "1:10", "hit")
wg.append(span(box(SLOT[1], BX, "1:10"), None, t_tbl + 0.15))
mover = walk(g("fade", t_tbl, one), [(SLOT[1], BX), (SLOT[1], DRY), (SLOT[3], DRY), (SLOT[3], BX)],
             [t_out, t_join + 0.45, t_join + 0.95])
assert t_w3 >= t_join + 0.9
wg.append(mover)
wg.append(span(txt(SLOT[1] + 30, DRY + 25, "out of the chain", 13, LW, anchor="start", bold=True), t_out, t_join + 0.55))
wg.append(txt(20, 250, "arrow", 13, MUT, anchor="start", bold=True, cls="fade", d=t_w1))
wg.append(swap_text(160, 250, [write_line(x) for x in w], wt, fs=16, fills=[LIME] * 6))
wg.append(txt(304, 250, "changes", 13, MUT, anchor="end", bold=True, cls="fade", d=t_w1))
for i, t in enumerate(wt):
    wg.append(span(counter(314, 232, i + 1, t), None, wt[i + 1] - 0.05 if i < 5 else None))
wg.append(caption("The other boxes never moved.", t_six, y=284))
figs["WalkGet"] = "\n".join(wg)

# walk 2: put(5, 50) on 3, 4, 1
card("walk-put")
t_full = at("store is full")
t_put = at("Put five")
t_entry = at("new entry")
t_hang = at("hangs at the")
t_four = at("four keys")
t_old = at("oldest box sits")
t_three = at("holds key three")
t_join = at("Join the guard")
t_del = at("delete three")
t_none = at("Nothing was searched")
w = WRITES[6]
assert w == [(5, "prev", 1), (5, "next", "new"), (1, "next", 5), ("new", "prev", 5), ("old", "next", 4), (4, "prev", "old")]
assert ORDER[5] == [3, 4, 1] and ORDER[6] == [4, 1, 5]
wt = increasing([t_hang, t_hang + 0.51, t_hang + 1.02, t_hang + 1.53, t_join, t_join + 0.6], 0.5)
assert wt[3] + 0.4 <= t_four and t_four < t_old < t_three < t_join and wt[5] + 0.4 <= t_del < t_none
wp = [swap_pill(108, 2, 144, 30, ["put(5, 50)"], [t_put])]
wp.append(table_panel(TY) + chip(1, TY) + chip(4, TY))
wp.append(g("out", t_del + 0.3, chip(3, TY)))
wp.append(span(chip(3, TY, "bad"), t_del, t_del + 0.6))
wp.append(g("pop", t_entry, chip(5, TY, "hit")))
wp.append(wire(4, TY, SLOT[1], BX) + wire(1, TY, SLOT[2], BX))
wp.append(g("out", t_del, wire(3, TY, SLOT[0], BX)))
wp.append(span(wire(5, TY, SLOT[3], BX, LIME), t_hang))
wp.append(guards(BX) + box(SLOT[1], BX, "4:40") + box(SLOT[2], BX, "1:10"))
wp.append(links([1, 2], BX))
# box 3 drops out of the chain
wp.append(walk(box(SLOT[0], DRY, "3:30") + span(box(SLOT[0], DRY, "3:30", "bad"), t_three),
               [(SLOT[0], BX), (SLOT[0], DRY)], [t_join + 0.9]))
wp.append(g("out", t_join, fwd("old", 0, BX)))
wp.append(g("out", t_join + 0.6, back(1, 0, BX)))
wp.append(g("out", t_join + 0.9, back(0, "old", BX) + fwd(0, 1, BX)))
wp.append(g("out", wt[2], fwd(2, "new", BX)))
wp.append(g("out", wt[3], back("new", 2, BX)))
wp.append(g("drop", t_hang, g("fade", t_hang, box(SLOT[3], BX, "5:50", "hit"))))
wp.append(span(back(3, 2, BX, LIME), wt[0]))
wp.append(span(fwd(3, "new", BX, LIME), wt[1]))
wp.append(span(fwd(2, 3, BX, LIME), wt[2]))
wp.append(span(back("new", 3, BX, LIME), wt[3]))
wp.append(span(fwd("old", 1, BX, LIME), wt[4]))
wp.append(span(back(1, "old", BX, LIME), wt[5]))
wp.append(span(txt(180, 214, "4 keys, room for 3", 15, CORAL, bold=True), t_four, t_old))
wp.append(span(ring(SLOT[0], BX, BW, BH, CORAL), t_old, t_join + 0.9))
wp.append(span(txt(SLOT[0] + 30, DRY + 25, "oldest", 14, CORAL, anchor="start", bold=True), t_join + 1.0))
wp.append(txt(20, 262, "arrow", 13, MUT, anchor="start", bold=True, cls="fade", d=wt[0]))
wp.append(swap_text(180, 262, [write_line(x) for x in w], wt, fs=16, fills=[LIME] * 6))
wp.append(span(txt(230, 262 - 24, "del nodes[3]", 15, CORAL, bold=True, code=True), t_del))
wp.append(caption("No search: the oldest is by the guard.", t_none, y=288, fs=14))
figs["WalkPut"] = "\n".join(wp)

# walk 3: put(1, 15), then get(3)
card("walk-update")
t_put = at("Put key one")
t_lifts = at("old box lifts")
t_fresh = at("fresh box joins")
t_count = at("count stays three")
t_nobody = at("nobody leaves")
t_ask = at("Now ask for key three")
t_entry = at("no entry")
t_ans = at("answer minus one")
t_move = at("No arrow moves")
w = WRITES[7]
assert w == [(4, "next", 5), (5, "prev", 4), (1, "prev", 5), (1, "next", "new"), (5, "next", 1), ("new", "prev", 1)]
assert WRITES[8] == []
wt = increasing([t_lifts, t_lifts + 0.55, t_fresh + 0.2, t_fresh + 0.75, t_fresh + 1.3, t_fresh + 1.85], 0.5)
assert wt[5] + 0.4 <= t_count and t_count < t_nobody < t_ask < t_entry < t_ans < t_move
# places before: 4 at 0, 1 at 1, 5 at 2; after: 4 at 0, 5 at 2, 1 at 3
wu = [swap_pill(108, 2, 144, 30, ["put(1, 15)", "get(3)", "get(3) → -1"], [t_put, t_ask, t_ans], fills=[(LW, G), (LW, G), (CORAL, INK)])]
wu.append(table_panel(TY) + chip(1, TY) + chip(4, TY) + chip(5, TY))
wu.append(wire(4, TY, SLOT[0], BX) + wire(5, TY, SLOT[2], BX))
wu.append(g("out", t_fresh, wire(1, TY, SLOT[1], BX)))
wu.append(span(wire(1, TY, SLOT[3], BX, LIME), t_fresh + 0.2))
wu.append(span(f'<rect x="{CHIP[3] - 18}" y="{TY + 5}" width="36" height="24" rx="7" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
               + txt(CHIP[3], TY + 22, "3?", 14, CORAL, bold=True, code=True), t_entry, None, "pop"))
wu.append(guards(BX) + box(SLOT[0], BX, "4:40") + box(SLOT[2], BX, "5:50") + links(["old", 0], BX))
wu.append(g("out", wt[0], fwd(0, 1, BX)))
wu.append(g("out", wt[1], back(2, 1, BX)))
wu.append(g("out", t_lifts + 0.65, back(1, 0, BX) + fwd(1, 2, BX)))
wu.append(g("out", wt[4], fwd(2, "new", BX)))
wu.append(g("out", wt[5], back("new", 2, BX)))
old_box = walk(box(SLOT[1], DRY, "1:10") + span(box(SLOT[1], DRY, "1:10", "off"), t_lifts + 0.65),
               [(SLOT[1], BX), (SLOT[1], DRY)], [t_lifts + 0.65])
wu.append(g("out", t_count, old_box))
wu.append(g("drop", t_fresh, g("fade", t_fresh, box(SLOT[3], BX, "1:15", "hit"))))
wu.append(span(skip_fwd(0, 2, BX), wt[0]))
wu.append(span(skip_back(2, 0, BX), wt[1]))
wu.append(span(back(3, 2, BX, LIME), wt[2]))
wu.append(span(fwd(3, "new", BX, LIME), wt[3]))
wu.append(span(fwd(2, 3, BX, LIME), wt[4]))
wu.append(span(back("new", 3, BX, LIME), wt[5]))
wu.append(span(txt(SLOT[1] + 30, DRY + 25, "old box", 13, MUT, anchor="start", bold=True), t_lifts + 0.9, t_count))
wu.append(span(txt(20, 262, "arrow", 13, MUT, anchor="start", bold=True), wt[0], t_count))
wu.append(g("out", t_count - 0.1, swap_text(180, 262, [write_line(x) for x in w], wt, fs=16, fills=[LIME] * 6)))
wu.append(span(txt(180, 252, "3 keys: nobody leaves", 16, LIME, bold=True), t_count, t_ask, "pop"))
wu.append(span(txt(180, 252, "key 3 left earlier", 16, CORAL, bold=True), t_entry, None, "pop"))
wu.append(caption("A miss changes no arrow.", t_move, y=284, color=LW))
figs["WalkUpdate"] = "\n".join(wu)

# ---------- code cards: solution.py line for line ----------
KW = re.compile(r"\b(not in|from|import|class|def|for|in|not|is|if|else|return|del)\b")


def source(fn, dedent=0):
    return [l[dedent:] for l in inspect.getsource(fn).rstrip().splitlines() if not l.strip().startswith('"""')]


def code_window(lines, hl, y0=8, lh=18, fs=13):
    """hl: ((first, last), time) line ranges, lit one after another."""
    h = 36 + len(lines) * lh
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']

    def ly(i):
        return y0 + 42 + i * lh

    for k, ((a, b), t) in enumerate(hl):
        rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{ly(a) - 13}" width="332" height="{ly(b) - ly(a) + lh}" rx="4" fill="{MID}"/>'
        if k < len(hl) - 1:
            assert hl[k + 1][1] - t >= 0.5, (hl[k + 1][1], t)
            rect = g("out", hl[k + 1][1] - 0.15, rect)
        out.append(rect)
    for i, l in enumerate(lines):
        if not l:
            continue
        ind = (len(l) - len(l.lstrip())) // 4
        text = l.strip()
        spans, pos = [], 0
        for m in KW.finditer(text):
            if m.start() > pos:
                spans.append((text[pos:m.start()], LW))
            spans.append((m.group(0), LIME))
            pos = m.end()
        if pos < len(text):
            spans.append((text[pos:], LW))
        assert "".join(t for t, _ in spans) == text
        assert 24 + 18 * ind + fs * 0.6 * len(text) < 348, text
        body = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.05 * i:.2f}s" x="{24 + 18 * ind}" y="{ly(i)}" font-size="{fs}" fill="{LW}">{body}</text>')
    return out, y0 + h


SRC = open(os.path.join(HERE, "solution.py")).read()


def in_source(lines):
    """Every block of non-blank lines appears, line for line, in solution.py."""
    block = []
    for l in lines + [""]:
        if l:
            block.append(l)
        elif block:
            assert "\n".join(block) in SRC, block
            block = []


card("code-setup")
node_lines = source(Node)
cache_lines = source(LRUCache)
init = cache_lines[: next(i for i, l in enumerate(cache_lines) if l.strip().startswith("def unlink"))]
while not init[-1]:
    init.pop()
setup = node_lines + [""] + init
assert len(node_lines) == 4 and len(init) == 8 and init[3] == "        self.nodes = {}  # key -> node", init
in_source(node_lines)
in_source(init)
assert setup[8].strip().startswith("self.nodes") and setup[9].strip().startswith("self.old_end") and len(setup) == 13
cs, bottom = code_window(setup, [((8, 8), at("The table is")), ((9, 10), at("Two guard boxes")), ((11, 12), at("pointing at each"))],
                         y0=2, lh=16, fs=12)
assert bottom <= 248, bottom
y = bottom + 6
cs.append(g("fade", at("Two guard boxes"), guard(110, y, "old") + guard(250, y, "new")))
cs.append(g("fade", at("pointing at each"), harrow(127, 233, y + 13, LW) + harrow(233, 127, y + 27, LW)))
assert y + BH <= 294
figs["CodeSetup"] = "\n".join(cs)

card("code-moves")
unlink = source(LRUCache.unlink, 4)
newest = source(LRUCache.add_newest, 4)
in_source(["    " + l for l in unlink])
in_source(["    " + l for l in newest])
moves = unlink + [""] + newest
assert len(unlink) == 3 and len(newest) == 6, (unlink, newest)
t_un = at("Unlink joins")
t_add = at("Add newest")
t_two = at("sets the box's")
t_pts = at("then points")
t_fix = at("Each takes")
cm, bottom = code_window(moves, [((0, 2), t_un), ((4, 5), t_add), ((6, 7), t_two), ((8, 9), t_pts)], y0=4, lh=17)
assert bottom <= 230, bottom
y = bottom + 14
for i, x in enumerate((100, 180, 260)):
    cm.append(g("fade", 0.3, box(x, y, "abc"[i], "on", 36, 30, 14)) if i != 1 else
              walk(g("fade", 0.3, box(x, y + 34, "b", "on", 36, 30, 14)), [(x, y), (x, y + 34)], [t_un + 0.9]))
cm.append(g("out", t_un + 0.6, g("fade", 0.3, harrow(119, 161, y + 9) + harrow(161, 119, y + 21) + harrow(199, 241, y + 9) + harrow(241, 199, y + 21))))
cm.append(g("fade", t_un + 0.8, harrow(119, 241, y + 9, LIME, 2.5) + harrow(241, 119, y + 21, LIME, 2.5)))
cm.append(txt(322, y + 20, "b is out", 13, LIME, bold=True, cls="fade", d=t_un + 1.2))
assert y + 64 <= 296, y
figs["CodeMoves"] = "\n".join(cm)

card("code-get")
get_lines = source(LRUCache.get, 4)
in_source(["    " + l for l in get_lines])
assert len(get_lines) == 7 and get_lines[0] == "def get(self, key):", get_lines
t_if = at("If the key is not")
t_take = at("Otherwise take")
t_unl = at("Unlink it")
t_newest = at("add it as")
t_ret = at("return its value")
cg, bottom = code_window(get_lines, [((1, 2), t_if), ((3, 3), t_take), ((4, 4), t_unl), ((5, 5), t_newest), ((6, 6), t_ret)],
                         y0=8, lh=20, fs=14)
assert bottom <= 190, bottom
y = bottom + 16
for k, (label, t) in enumerate((("find", t_take), ("unlink", t_unl), ("add", t_newest), ("return", t_ret))):
    x = 8 + k * 88
    cg.append(pill(x, y, 80, 34, label, LW if k < 3 else LIME, G, 15, "pop", t))
    if k:
        cg.append(txt(x - 4, y + 22, "›", 18, MUT, bold=True, cls="fade", d=t))
cg.append(caption("Miss: -1, and no arrow moves.", t_ret + 0.8, y=y + 62, color=MUT, fs=14))
figs["CodeGet"] = "\n".join(cg)

card("code-put")
put_lines = source(LRUCache.put, 4)
in_source(["    " + l for l in put_lines])
assert len(put_lines) == 10 and put_lines[0] == "def put(self, key, value):", put_lines
cp, bottom = code_window(put_lines,
                         [((1, 2), at("If the key is already")), ((3, 4), at("Make a new box")), ((5, 5), at("add it as")),
                          ((6, 6), at("If the table now")), ((7, 8), at("unlink the box")), ((9, 9), at("delete its key"))],
                         y0=6, lh=19)
assert bottom <= 270, bottom
cp.append(caption("Update, add, then trim the oldest.", at("delete its key") + 0.8, y=bottom + 24, color=MUT, fs=14))
figs["CodePut"] = "\n".join(cp)

# ---------- The cost ----------
card("cost")
t_look = at("one lookup")
t_six = at("at most six")
t_calls = at("Two hundred thousand")
t_mil = at("one point two")
t_row = at("six hundred million")
t_mem = at("Memory is")
assert max(len(x) for x in WRITES) == 6 and 6 * CALLS == 1_200_000
BARW = 328
cc = [txt(16, 24, "one call, 3,000 keys", 14, LW, anchor="start", bold=True, cls="fade", d=0.3)]


def bar(y, label, value, shown, scale, col, d):
    w = max(BARW * value / scale, 2)  # true to scale, but never thinner than 2 pixels
    return (txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=d)
            + txt(344, y, shown, 14, col, anchor="end", bold=True, code=True, cls="fade", d=d + 0.2)
            + f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y + 7}" width="{w:g}" height="16" fill="{col}"/>')


cc.append(bar(52, "row: walk and slide", N, "3,000 steps", N, CORAL, 0.5))
cc.append(bar(94, "chain: 1 lookup, arrows", 6, "6 changes", N, LIME, t_six))
cc.append(g("pop", t_look, f'<rect x="200" y="6" width="144" height="26" rx="10" fill="{LIME}"/>'
            + txt(272, 24, "1 lookup", 14, G, bold=True, code=True)))
cc.append(f'<path class="fade" style="--d:{t_calls:.2f}s" d="M16 134 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>')
cc.append(txt(16, 162, "200,000 calls", 14, LW, anchor="start", bold=True, cls="fade", d=t_calls))
cc.append(bar(190, "row, up to", 600_000_000, "600,000,000 steps", 600_000_000, CORAL, t_row))
cc.append(bar(232, "chain, at most", 1_200_000, "1,200,000 changes", 600_000_000, LIME, t_mil))
cc.append(caption("Memory: one box + one entry per key.", t_mem, y=286, color=MUT, fs=14))
figs["Cost"] = "\n".join(cc)

# ---------- Watch out: the key stays in the table ----------
card("forgot-delete")
t_drop = at("Drop the oldest")
t_forget = at("forget the table")
t_listed = at("still listed")
t_ask = at("Ask for it")
t_twenty = at("you get twenty")
t_four = at("counts four keys")
t_update = at("even an update")
t_out = at("throws a key")
t_each = at("each box remembers")
increasing([t_drop, t_forget, t_listed, t_ask, t_twenty, t_four, t_update, t_out, t_each])


def forgetful(ops):
    cache = solution.ForgetfulCache(CAP)
    for op in ops:
        cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
    return solution.chain(cache), sorted(cache.nodes)


assert forgetful(STORY[:5]) == ([3, 1, 4], [1, 2, 3, 4])
assert forgetful(STORY[:5] + [get(2)]) == ([3, 1, 4, 2], [1, 2, 3, 4])
assert forgetful(STORY[:5] + [get(2), put(2, 25)]) == ([1, 4, 2], [1, 2, 3, 4])
assert run(solution.ForgetfulCache, CAP, STORY[:5] + [get(2)]) == [10, 20]
BY, DY2 = 92, 156
LOST = 180  # the dropped box, before it is asked for
t_back = t_twenty + 0.2
fd = [swap_pill(108, 0, 144, 30, ["put(4, 40)", "get(2) → 20", "put(2, 25)"], [0.3, t_ask, t_update],
                fills=[(LW, G), (CORAL, INK), (LW, G)])]
fd.append(table_panel(36))
for k in (1, 3, 4, 2):
    fd.append(chip(k, 36))
fd.append(span(chip(2, 36, "bad"), t_listed, None, "pop"))
fd.append(wire(1, 36, SLOT[1], BY) + wire(4, 36, SLOT[2], BY))
fd.append(g("out", t_out, wire(3, 36, SLOT[0], BY)))
# the table's pointer to key 2: first to the lost box, then to the new end of the chain
fd.append(span(f'<path d="M{CHIP[2]} 65 C{CHIP[2]} 90, {LOST} 100, {LOST} {DY2 - 3}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3" fill="none"/>'
               + f'<circle cx="{LOST}" cy="{DY2 - 3}" r="3.5" fill="{CORAL}"/>', t_listed, t_back))
fd.append(span(wire(2, 36, SLOT[3], BY, CORAL), t_back + 0.4))
fd.append(guards(BY) + box(SLOT[1], BY, "1:10") + box(SLOT[2], BY, "4:40") + links([1, 2], BY))
fd.append(g("out", t_out, box(SLOT[0], BY, "3:30") + links(["old", 0, 1], BY)))
fd.append(g("out", t_back + 0.4, links([2, "new"], BY)))
fd.append(span(links([2, 3, "new"], BY, CORAL), t_back + 0.4))
fd.append(span(links(["old", 1], BY, CORAL), t_out + 0.1))
# box 3 is thrown out by the update
fd.append(span(chip(3, 36, "bad"), t_out + 0.1, None, "pop"))
fd.append(span(box(SLOT[0], DY2, "3:30", "off") + txt(SLOT[0], DY2 + 58, "thrown out", 13, CORAL, bold=True), t_out + 0.1))
# box 2: dropped, then hooked back in
two = walk(g("fade", t_drop, box(SLOT[3], BY, "2:20", "bad")),
           [(LOST, DY2), (SLOT[3], BY)], [t_back])
fd.append(g("out", t_update, two))
fd.append(span(box(SLOT[3], BY, "2:25", "bad"), t_update + 0.1))
fd.append(span(txt(180, 214, "dropped, but still in the table", 14, CORAL, bold=True), t_forget, t_twenty))
fd.append(span(txt(180, 214, "and hooked back into the chain", 14, CORAL, bold=True), t_twenty, t_four))
fd.append(span(txt(222, 186, "4 keys listed, room for 3", 14, CORAL, bold=True), t_four))
fd.append(g("up", t_each, f'<rect x="16" y="228" width="328" height="58" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + txt(180, 252, "del self.nodes[oldest.key]", 15, LIME, bold=True, code=True)
            + txt(180, 274, "the box knows which entry to delete", 13, MUT)))
figs["ForgotDelete"] = "\n".join(fd)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)


def kebab(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


wanted = {SHORT["cover"]["figure"].split("/")[1]} | {c["figure"].split("/")[1] for c in SHORT["cards"] if "figure" in c}
assert wanted == {kebab(n) for n in figs}, wanted ^ {kebab(n) for n in figs}
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if WORDS_T else "(estimated timings)")
