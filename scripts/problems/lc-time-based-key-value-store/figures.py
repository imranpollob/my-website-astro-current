"""Generate the lc-time-based-key-value-store short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-time-based-key-value-store/figures.py src/components/shorts/figures/lc-time-based-key-value-store
Walk timings come from public/shorts/lc-time-based-key-value-store/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import inspect, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import TimeMap, most_looks, trace_by_key, trace_diary, trace_search  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-time-based-key-value-store"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example, checked against the tested code ----------
LINES = [(2, "mia", "home"), (3, "leo", "school"), (5, "mia", "bus"), (7, "leo", "pool"), (9, "mia", "work"),
         (12, "mia", "lunch"), (14, "leo", "cafe"), (16, "mia", "gym"), (21, "mia", "park"), (27, "mia", "bed")]
MIA = [(t, v) for t, k, v in LINES if k == "mia"]
LEO = [(t, v) for t, k, v in LINES if k == "leo"]
STORE = TimeMap()
for _t, _k, _v in LINES:
    STORE.set(_k, _v, _t)
assert [STORE.get("mia", t) for t in (7, 9, 11, 1, 18, 30, 3, 8)] == ["bus", "work", "work", "", "gym", "bed", "home", "bus"]
assert all(a[0] < b[0] for a, b in zip(LINES, LINES[1:])) and len(LINES) == 10 and len(MIA) == 7

# ---------- narration timings ----------
YAML_PATH = os.environ.get("YAML_PATH") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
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


def card(title):
    return TITLES[title]


def _ws(c):
    return WORDS_T.get(c) or [(w, 0.4 + 0.36 * i, 0.4 + 0.36 * i + 0.3) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, nth=1, end=False):
    """Start (or end) time of the nth occurrence of phrase in card c's narration."""
    ws = _ws(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + len(p) - 1][2] if end else ws[i][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def spread(t0, t1, n):
    return [t0 + k * (t1 - t0) / (n - 1) for k in range(n)]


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


STATE = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT), "panel": (P, LW)}


def chip(x, y, time, value, state="on", w=44, h=48, cls="", d=None):
    """One save: the time on top, the value under it."""
    fill, ink = STATE[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    assert len(value) * 7.2 <= w, (value, w)
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="7" fill="{fill}"{stroke}/>'
            + txt(x + w / 2, y + h * 0.42, str(time), 16, ink, bold=True, code=True)
            + txt(x + w / 2, y + h * 0.83, value, 12, ink, code=True) + "</g>")


def pill(x, y, w, h, s, fill=LIME, ink=G, fs=14, cls="", d=None, code=True):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    assert len(s) * fs * (0.6 if code else 0.55) <= w, s
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{min(h / 2, 14):g}" fill="{fill}"/>'
            + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, bold=True, code=code) + "</g>")


def panel(x, y, w, h, d=0.2, cls="fade", stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


def ring(x, y, w, h, color=LIME, sw=3):
    return (f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="9" fill="none" '
            f'stroke="{color}" stroke-width="{sw}"/>')


def walk(inner, hops):
    """Wrap inner (drawn at its final place) so it starts away and steps in. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fills=None, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        el = txt(x, y, v, fs, fills[k] if fills else LW, anchor=anchor, bold=True, code=code, cls="fade", d=t)
        if not last:
            assert times[k + 1] - t >= 0.4, ("shown too briefly", v, times)
            el = g("out", times[k + 1] - 0.25, el)
        parts.append(el)
    return "".join(parts)


def ptr_down(x, y, label, color=LIME):
    return f'<path d="M{x:g} {y:g} l-7 -10 h14 z" fill="{color}"/>' + txt(x, y - 15, label, 13, color, bold=True)


def ptr_up(x, y, label, color=LIME):
    return f'<path d="M{x:g} {y:g} l-7 10 h14 z" fill="{color}"/>' + txt(x, y + 25, label, 13, color, bold=True)


# a row of chips, 7 across
def rx(i, x0=14, pitch=48):
    return x0 + i * pitch


def row(saves, y, state="on", x0=14, pitch=48, w=44, h=48):
    return "".join(chip(rx(i, x0, pitch), y, t, v, state, w, h) for i, (t, v) in enumerate(saves))


figs = {}


# ---------- the timeline of the first cards: time 0..12 ----------
def TX(t):
    return 30 + 25 * t


def stamp(t, v, y, state="on", cls="", d=None, axis=None):
    """A save chip hanging over its time on the axis."""
    body = chip(TX(t) - 28, y, t, v, state, 56, 50)
    if axis:
        body += (f'<path d="M{TX(t)} {y + 50} V{axis}" stroke="{MUT}" stroke-width="2"/>'
                 f'<circle cx="{TX(t)}" cy="{axis}" r="5" fill="{LW}"/>')
    return g(cls, d, body) if cls else body


def axis_line(y):
    return (f'<path d="M14 {y} H340" stroke="{MUT}" stroke-width="2"/>'
            f'<path d="M346 {y} l-9 -5 v10 z" fill="{MUT}"/>')


def probe(t, y, label, color=LIME):
    x = TX(t)
    return (f'<path d="M{x} {y + 6} l-7 11 h14 z" fill="{color}"/>'
            f'<path d="M{x} {y + 14} V{y + 30}" stroke="{color}" stroke-width="3"/>'
            + txt(x, y + 47, label, 14, color, bold=True, code=True))


# ---------- Cover (its final state is the thumbnail) ----------
AY = 148
figs["Cover"] = "\n".join(
    [txt(180, 30, "where was Mia, and when?", 15, MUT, bold=True),
     g("fade", 0.1, axis_line(AY))]
    + [stamp(t, v, 66, "hit" if v == "bus" else "on", "up", 0.3 + 0.3 * i, AY) for i, (t, v) in enumerate(MIA[:3])]
    + [g("pop", 1.4, probe(7, AY, "7")),
       g("fade", 1.8, f'<path d="M{TX(7) - 8} {AY + 30} Q{TX(5) + 6} {AY + 34} {TX(5)} {AY + 12}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'
         f'<path d="M{TX(5)} {AY + 7} l-6 10 h12 z" fill="{LIME}"/>'),
       pill(36, 226, 288, 50, 'get("mia", 7) → "bus"', LIME, G, 18, "pop", 2.2)]
)

# ---------- The problem ----------
c = card("Ask what a key held at any moment.")
t_home = at(c, "Mia is at home")
t_bus = at(c, "on the bus")
t_work = at(c, "at work")
t_ask = at(c, "Ask about seven")
t_ans = at(c, "the answer is bus")
t_new = at(c, "the newest")
t_set = at(c, "Set saves")
t_get = at(c, "Get asks")
AY = 150
pr = [panel(16, 8, 328, 40),
      swap_text(180, 34, ["set(key, value, time)", "get(key, time)", 'set("mia", "home", 2)', 'set("mia", "bus", 5)',
                          'set("mia", "work", 9)', 'get("mia", 7)'],
                [t_set, t_get, t_home, t_bus, t_work, t_ask], 15),
      g("fade", 0.3, axis_line(AY))]
for (t, v), d in zip(MIA[:3], (t_home + 0.2, t_bus + 0.2, t_work + 0.2)):
    pr.append(stamp(t, v, 68, "on", "up", d, AY))
pr.append(g("pop", t_ask + 0.3, probe(7, AY, "7")))
pr.append(g("fade", t_ans - 0.4, f'<path d="M{TX(7) - 8} {AY + 30} Q{TX(5) + 6} {AY + 34} {TX(5)} {AY + 12}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'
             f'<path d="M{TX(5)} {AY + 7} l-6 10 h12 z" fill="{LIME}"/>'))
pr.append(stamp(5, "bus", 68, "hit", "pop", t_ans))
pr.append(pill(100, 222, 160, 34, '→ "bus"', LIME, G, 18, "pop", t_ans + 0.3))
pr.append(caption("Newest save at or before 7.", t_new, y=284))
figs["TheProblem"] = "\n".join(pr)

# ---------- Three kinds of answer ----------
c = card("Exact, later, or too early.")
asks = [(9, at(c, "Ask at nine"), at(c, "you get work"), "work", "saved right then"),
        (11, at(c, "Ask at eleven"), at(c, "still get work"), "work", "after the last save"),
        (1, at(c, "Ask at one"), at(c, "you get empty"), "", "before any save")]
t_leo = at(c, "Leo's saves")
for t, _, _, v, _ in asks:
    assert STORE.get("mia", t) == v
AY = 92
ta = [txt(14, 20, "mia", 14, LW, anchor="start", bold=True, code=True), axis_line(AY)]
ta += [stamp(t, v, 28, "on", axis=AY) for t, v in MIA[:3]]
for k, (t, ta0, ta1, v, why) in enumerate(asks):
    color = LIME if v else CORAL
    body = probe(t, AY, str(t), color)
    if v:
        body += ring(TX(9) - 28, 28, 56, 50)
    el = g("pop", ta0, body)
    if k < 2:
        el = g("out", asks[k + 1][1] - 0.25, el)
    ta.append(el)
    y = 148 + k * 31
    ta.append(g("fade", ta0 + 0.2, f'<rect x="16" y="{y}" width="328" height="27" rx="8" fill="{P}"/>'
                + txt(28, y + 18, f"get at {t}", 13, LW, anchor="start", bold=True, code=True)
                + txt(232, y + 18, why, 12, MUT)))
    ta.append(txt(138, y + 18, f'"{v}"', 14, color, bold=True, code=True, cls="pop", d=ta1))
ta.append(g("up", t_leo, f'<rect x="16" y="246" width="328" height="40" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
            + txt(28, 271, "leo", 14, MUT, anchor="start", bold=True, code=True)
            + txt(206, 271, "its own saves, at 3 and 7", 13, MUT)))
figs["ThreeAnswers"] = "\n".join(ta)

# ---------- The rules ----------
c = card("Save times only ever go up.")
t_calls = at(c, "two hundred thousand")
t_every = at(c, "Every set")
t_new = at(c, "newest one")
t_keys = at(c, "Keys and values")
times = [2, 3, 5, 7, 9]
assert times == [t for t, _, _ in LINES[:5]]
ru = [g("up", t_calls, f'<rect x="16" y="10" width="328" height="64" rx="12" fill="{P}"/>'
        + txt(180, 42, "200,000", 24, LW, bold=True, code=True) + txt(180, 62, "calls at most, set and get together", 13, MUT)),
      txt(180, 108, "times of the sets, in the order they come", 13, MUT, bold=True, cls="fade", d=t_every)]
for i, t in enumerate(times):
    x = 24 + i * 68
    d = t_every + 0.3 + 0.45 * i
    ru.append(pill(x, 122, 40, 40, str(t), LW, G, 17, "pop", d))
    if i:
        ru.append(txt(x - 14, 148, "<", 17, LIME, bold=True, code=True, cls="fade", d=d))
ru.append(g("pop", t_new, f'<circle cx="{24 + 4 * 68 + 20}" cy="142" r="26" fill="none" stroke="{LIME}" stroke-width="3"/>'
            + txt(24 + 4 * 68 + 20, 190, "newest", 13, LIME, bold=True)))
ru.append(g("up", t_keys, f'<rect x="16" y="208" width="328" height="44" rx="12" fill="{P}"/>'
            + txt(180, 235, "keys and values: a to z, 0 to 9", 14, LW, bold=True)))
ru.append(caption("A new save is never in the past.", t_keys + 1.0, y=282))
figs["Rules"] = "\n".join(ru)

# ---------- Think first ----------
c = card("What do rising times give you for free?")
t_write = at(c, "Write each save")
t_never = at(c, "never shuffle")
t_look = at(c, "Look at the times")
t_say = at(c, "Now say")
t_after = at(c, "about the saves")
six = MIA[:6]
TW, TP, TX0 = 48, 55, 18
th = [txt(180, 24, "saves, in the order they arrived", 14, LW, bold=True, cls="fade", d=t_write)]
for i, (t, v) in enumerate(six):
    th.append(chip(rx(i, TX0, TP), 78, t, v, "on", TW, 50, "slide2", t_write + 0.35 * i + 0.2))
th.append(f'<path class="draw" style="--d:{t_look:.2f}s" pathLength="1" d="M22 148 H326" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round"/>')
th.append(g("fade", t_look + 0.8, f'<path d="M338 148 l-11 -6 v12 z" fill="{LIME}"/>' + txt(180, 170, "times only rise", 13, LIME, bold=True)))
th.append(txt(180, 56, "you ask about time 10", 14, LW, bold=True, cls="fade", d=t_say))
th.append(chip(rx(3, TX0, TP), 78, six[3][0], six[3][1], "bad", TW, 50, "pop", t_say + 0.9))
th.append(txt(rx(3, TX0, TP) + TW / 2, 196, "too late", 13, CORAL, bold=True, cls="fade", d=t_say + 1.0))
for k, i in enumerate((4, 5)):
    th.append(g("pop", t_after + 0.25 * k, ring(rx(i, TX0, TP), 78, TW, 50, LW)
                + txt(rx(i, TX0, TP) + TW / 2, 200, "?", 22, LW, bold=True, code=True)))
th.append(caption("What about these two?", t_after + 0.8, y=260))
figs["ThinkRising"] = "\n".join(th)

# ---------- The obvious way: one diary ----------
c = card("Keep one diary, and read all of it.")
t_set = at(c, "Set adds")
t_read = at(c, "Get reads")
t_last = at(c, "ends with gym")
t_ten = at(c, "all ten")
kept = trace_diary(LINES, "mia", 18)
assert kept[-1] == "gym"
read_t = spread(t_read, t_last - 0.3, len(LINES))
assert read_t[1] - read_t[0] >= 0.4, read_t
RH, Y0 = 22, 34
di = [panel(8, 8, 226, 262),
      txt(46, 26, "time", 12, MUT), txt(96, 26, "key", 12, MUT), txt(158, 26, "value", 12, MUT)]
for i, (t, k, v) in enumerate(LINES):
    y = Y0 + i * RH
    d = t_set + 0.1 * i
    hl = g("fade", read_t[i], f'<rect x="14" y="{y}" width="214" height="{RH - 2}" rx="5" fill="{MID}"/>')
    if i < len(LINES) - 1:
        hl = g("out", read_t[i + 1] - 0.15, hl)
    di.append(hl)
    col = LW if k == "mia" else MUT
    di.append(g("fade", d, txt(46, y + 15, str(t), 13, col, bold=True, code=True) + txt(96, y + 15, k, 13, col, code=True)
                + txt(158, y + 15, v, 13, col, code=True)))
    if k != "mia":
        mark, mc = "skip", MUT
    elif t > 18:
        mark, mc = "late", CORAL
    else:
        mark, mc = "✓", LIME
    di.append(txt(210, y + 15, mark, 12, mc, bold=True, cls="fade", d=read_t[i] + 0.15))
di.append(panel(242, 8, 110, 150))
di.append(txt(297, 32, "get mia", 14, LW, bold=True, code=True))
di.append(txt(297, 52, "at 18", 14, LW, bold=True, code=True))
di.append(txt(297, 90, "kept so far", 12, MUT))
vals, vt = [], []
for i, v in enumerate(kept):
    if not vals or vals[-1] != v:
        vals.append(v)
        vt.append(read_t[i] + 0.1)
di.append(swap_text(297, 126, vals, vt, fs=22, fills=[LW] * (len(vals) - 1) + [LIME]))
di.append(g("pop", t_last, ring(252, 102, 90, 34)))
di.append(g("pop", t_ten, f'<rect x="242" y="196" width="110" height="74" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(297, 232, "10 of 10", 16, CORAL, bold=True, code=True) + txt(297, 254, "lines read", 13, MUT)))
figs["OneDiary"] = "\n".join(di)

# ---------- The cost of the diary ----------
c = card("Every question reads every save.")
t_saves = at(c, "hundred thousand saves")
t_qs = at(c, "then a hundred")
t_bil = at(c, "ten billion")
t_other = at(c, "other keys'")
t_again = at(c, "same old lines")
N = 100_000
assert N * N == 10**10
dc = [txt(180, 22, "the diary: 100,000 saves", 14, LW, bold=True, cls="fade", d=t_saves)]
SEG = 41
for i in range(SEG):
    other = i % 4 == 1 or i % 7 == 3
    dc.append(f'<rect class="fade" style="--d:{t_saves + 0.02 * i:.2f}s" x="{16 + 8 * i}" y="32" width="6" height="22" rx="2" fill="{LW}"/>')
    if other:
        dc.append(f'<rect class="fade" style="--d:{t_other:.2f}s" x="{16 + 8 * i}" y="32" width="6" height="22" rx="2" fill="{CORAL}"/>')
dc.append(txt(180, 74, "red: other keys' saves, read anyway", 12, CORAL, bold=True, cls="fade", d=t_other + 0.3))
for k, label in enumerate(["question 1", "question 2", "question 3", "question 100,000"]):
    y = 92 + k * 29 + (14 if k == 3 else 0)
    d = t_qs + 0.55 * k
    dc.append(txt(16, y + 14, label, 12, MUT, anchor="start", cls="fade", d=d))
    dc.append(f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="136" y="{y + 3}" width="208" height="14" rx="4" fill="{MID}"/>')
    dc.append(txt(240, y + 14, "read all of it", 12, LW, cls="fade", d=d + 0.7))
dc.append(txt(70, 188, "· · ·", 16, MUT, bold=True, cls="fade", d=t_qs + 1.6))
dc.append(g("pop", t_bil, f'<rect x="16" y="222" width="328" height="42" rx="12" fill="{CORAL}"/>'
            + txt(180, 249, "10,000,000,000 lines read", 17, INK, bold=True, code=True)))
dc.append(caption("The same lines, over and over.", t_again, y=288, color=LW, fs=14))
figs["DiaryCost"] = "\n".join(dc)

# ---------- A better way: one list per key ----------
c = card("Give each key its own list.")
t_set = at(c, "Set adds")
t_order = at(c, "stays in time order")
t_for = at(c, "For Mia")
t_bed = at(c, "bed and park")
t_park = at(c, "park are too")
t_gym = at(c, "gym fits")
t_three = at(c, "Three reads")
t_leo = at(c, "Leo's saves")
assert trace_by_key(MIA, 18) == [27, 21, 16]
MY, LY = 84, 188
bk = [txt(14, 40, "mia", 15, LW, anchor="start", bold=True, code=True),
      txt(14, 180, "leo", 15, LW, anchor="start", bold=True, code=True)]
step_t = (t_order + 0.4 - t_set) / len(LINES)
t_newest = at(c, "newest first")
seen = {"mia": 0, "leo": 0}
for n, (t, k, v) in enumerate(LINES):
    i = seen[k]
    seen[k] += 1
    if k == "mia":
        bk.append(chip(rx(i), MY, t, v, "on", 44, 48, "slide2", t_set + step_t * n))
    else:
        bk.append(chip(rx(i, 14, 56), LY, t, v, "on", 52, 48, "slide2", t_set + step_t * n))
bk.append(txt(56, 40, "in time order ✓", 13, LIME, anchor="start", bold=True, cls="fade", d=t_order))
bk.append(pill(190, 18, 154, 30, 'get("mia", 18)', LW, G, 14, "pop", t_for))
bk.append(chip(rx(6), MY, 27, "bed", "bad", 44, 48, "pop", t_bed + 0.2))
bk.append(chip(rx(5), MY, 21, "park", "bad", 44, 48, "pop", t_park + 0.2))
bk.append(chip(rx(4), MY, 16, "gym", "hit", 44, 48, "pop", t_gym))
bk.append(g("fade", t_newest, walk(ptr_down(rx(4) + 22, MY - 4, "read"),
                                     [(t_bed + 0.7, 48), (t_gym - 0.35, 48)])))
bk.append(g("fade", t_leo, f'<rect x="10" y="{LY - 4}" width="174" height="56" rx="10" fill="{G}" opacity=".68"/>'))
bk.append(txt(200, LY + 30, "never read", 14, MUT, anchor="start", bold=True, cls="fade", d=t_leo + 0.3))
bk.append(caption("3 reads, not 10.", t_three, y=276))
figs["ListPerKey"] = "\n".join(bk)

# ---------- The cost: one busy key ----------
c = card("One busy key is still read one by one.")
t_ask = at(c, "Ask about")
t_walk = at(c, "get walks")
t_seven = at(c, "all seven")
t_one = at(c, "If one key")
t_bil = at(c, "ten billion")
t_each = at(c, "Each read")
t_order = at(c, "yet the times")
read = trace_by_key(MIA, 3)
assert len(read) == 7 and STORE.get("mia", 3) == "home"
MY = 70
rt = spread(t_walk, t_seven + 0.3, len(read))
assert rt[1] - rt[0] >= 0.4, rt
bz = [pill(16, 8, 154, 30, 'get("mia", 3)', LW, G, 14, "pop", t_ask),
      txt(262, 29, "reads:", 14, MUT, anchor="end", bold=True, cls="fade", d=t_walk),
      swap_text(282, 29, [str(k + 1) for k in range(len(read))], rt, fs=20, anchor="middle",
                fills=[CORAL] * 6 + [LIME]),
      row(MIA, MY)]
for k, t in enumerate(read):
    i = [s for s, _ in MIA].index(t)
    bz.append(chip(rx(i), MY, t, MIA[i][1], "hit" if t <= 3 else "bad", 44, 48, "pop", rt[k] + 0.1))
bz.append(walk(g("fade", t_walk - 0.1, ptr_up(rx(0) + 22, MY + 52, "read")), [(rt[k] - 0.1, 48) for k in range(1, 7)]))
bz.append(g("up", t_one, f'<rect x="16" y="162" width="328" height="78" rx="12" fill="{P}"/>'
            + txt(180, 188, "100,000 saves on one key", 14, LW, bold=True)
            + txt(180, 208, "100,000 early questions", 14, LW, bold=True)))
bz.append(txt(180, 231, "10,000,000,000 reads", 16, CORAL, bold=True, code=True, cls="pop", d=t_bil))
bz.append(txt(180, 262, "one read rules out one save", 14, LW, bold=True, cls="fade", d=t_each))
bz.append(caption("Can one look rule out more?", t_order, y=288))
figs["BusyKey"] = "\n".join(bz)

# ---------- The key idea ----------
c = card("Look in the middle of the times.")
t_name = at(c, "This is the")
t_mid = at(c, "look at the middle")
t_not = at(c, "If it is not")
t_left = at(c, "everything to its left")
t_late = at(c, "If it is too late")
t_right = at(c, "everything to its right")
t_half = at(c, "Either way")
MI = 3
assert MIA[MI] == (12, "lunch") and trace_search(MIA, 18)[0][0][1] == MI == trace_search(MIA, 8)[0][0][1]
ki = [txt(180, 20, "binary search on the times", 14, LIME, bold=True, cls="fade", d=t_name)]
for k, (q, y, cue, side_t, state, rng, label) in enumerate([
        (18, 66, t_not, t_left, "hit", range(0, MI + 1), "12 ≤ 18: these all fit"),
        (8, 184, t_late, t_right, "bad", range(MI, 7), "12 > 8: these are all too late")]):
    ki.append(g("fade", 0.4 if k == 0 else cue - 0.2,
                txt(14, y - 12, f"ask at {q}", 14, LW, anchor="start", bold=True, code=True) + row(MIA, y)))
    ki.append(g("pop", t_mid if k == 0 else cue + 0.3, ring(rx(MI), y, 44, 48, LW)
                + txt(rx(MI) + 22, y - 10, "middle", 13, LW, bold=True)))
    for j, i in enumerate(rng):
        ki.append(chip(rx(i), y, MIA[i][0], MIA[i][1], state, 44, 48, "pop", side_t + 0.15 * j))
    ki.append(txt(180, y + 70, label, 14, LIME if state == "hit" else CORAL, bold=True, code=True, cls="fade", d=side_t + 0.5))
ki.append(caption("One look settles about half.", t_half, y=288, color=LW))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: the split ----------
c = card("Saves that fit, then saves too late.")
t_two = at(c, "splits in two")
t_first = at(c, "First come")
t_later = at(c, "Then come")
t_ans = at(c, "The answer is")
t_find = at(c, "So find")
t_back = at(c, "step back one")
t_change = at(c, "Change the question")
t_move = at(c, "only the split")
assert trace_search(MIA, 18)[1] == 5 and trace_search(MIA, 8)[1] == 2
SY = 96
sp = [swap_text(180, 28, ["ask at 18", "ask at 8"], [0.3, t_change], fs=17),
      row(MIA, SY)]
for j, i in enumerate(range(0, 5)):
    sp.append(chip(rx(i), SY, *MIA[i], "hit", 44, 48, "pop", t_first + 0.15 * j))
for j, i in enumerate((5, 6)):
    sp.append(chip(rx(i), SY, *MIA[i], "bad", 44, 48, "pop", t_later + 0.2 * j))
for j, i in enumerate((2, 3, 4)):
    sp.append(chip(rx(i), SY, *MIA[i], "bad", 44, 48, "fade", t_move + 0.3 + 0.15 * j))


def split_x(n):
    return rx(n) - 2


sp.append(g("fade", t_two, walk(f'<path d="M{split_x(2):g} {SY - 26} V{SY + 62}" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>',
                                [(t_move, split_x(5) - split_x(2))])))
sp.append(txt(14, SY - 12, "fits", 14, LIME, anchor="start", bold=True, cls="fade", d=t_first))
sp.append(txt(346, SY - 12, "too late", 14, CORAL, anchor="end", bold=True, cls="fade", d=t_later))
sp.append(g("pop", t_ans, walk(ring(rx(1), SY, 44, 48, LW), [(t_move + 0.2, 3 * 48)])))
# "step back one": from the first late save to the one before it
sp.append(g("pop", t_find, walk(ptr_up(rx(2) + 22, SY + 56, "first late", CORAL), [(t_move + 0.2, 3 * 48)])))
sp.append(g("fade", t_back, walk(
    f'<path d="M{rx(2) + 18} {SY + 92} Q{rx(1) + 44} {SY + 116} {rx(1) + 22} {SY + 64}" fill="none" stroke="{LW}" stroke-width="2.5"/>'
    f'<path d="M{rx(1) + 22} {SY + 56} l-7 11 h14 z" fill="{LW}"/>', [(t_move + 0.2, 3 * 48)])))
sp.append(txt(180, 242, "answer: one step before the first late", 14, LW, bold=True, cls="fade", d=t_back + 0.4))
sp.append(caption("Find where late begins.", t_move + 1.0, y=278))
figs["TheSplit"] = "\n".join(sp)

# ---------- the two walk cards, driven by solution.trace_search ----------
WP, WW, WX0 = 43, 40, 9.5
RY = 66


def wx(i):
    return WX0 + i * WP


def wc(i):
    return wx(i) + WW / 2


def walk_base():
    out = [row(MIA, RY, "on", WX0, WP, WW, 48),
           f'<rect x="{wx(7):g}" y="{RY}" width="{WW}" height="48" rx="7" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>',
           txt(wc(7), RY + 29, "end", 12, MUT)]
    out += [txt(wc(i), RY + 65, str(i), 12, MUT, code=True) for i in range(8)]
    return out


def paint(i, state, d, cls="pop"):
    return chip(wx(i), RY, MIA[i][0], MIA[i][1], state, WW, 48, cls, d)


def readout():
    return panel(16, 176, 328, 70)


def walk_steps(steps, cues, q, low_hops, high_hops, lines, lt, lf, verdicts, vt, vf):
    """Draw the rings and colour changes; collect pointer hops and readout text."""
    parts = []
    low, high = 0, 7
    for (lo, mid, hi, fits), (t_ring, t_say, t_go) in zip(steps, cues):
        assert (lo, hi) == (low, high) and t_ring < t_say < t_go, (t_ring, t_say, t_go)
        parts.append(g("fade", t_ring, g("out", t_go + 0.3, ring(wx(mid), RY, WW, 48, LW))))
        time = MIA[mid][0]
        lines.append(f"middle: index {mid}, time {time}")
        lt.append(t_ring)
        lf.append(LW)
        verdicts.append(f"{time} ≤ {q}: fits, low = {mid + 1}" if fits else f"{time} > {q}: too late, high = {mid}")
        vt.append(t_say)
        vf.append(LIME if fits else CORAL)
        if fits:
            parts += [paint(i, "hit", t_go + 0.06 * (i - lo)) for i in range(lo, mid + 1)]
            low_hops.append((t_go, -(mid + 1 - low) * WP))
            low = mid + 1
        else:
            parts += [paint(i, "bad", t_go + 0.06 * (i - mid)) for i in range(mid, hi)]
            high_hops.append((t_go, (high - mid) * WP))
            high = mid
    return parts, low, high


c = card("Three looks find gym.")
steps, final = trace_search(MIA, 18)
assert final == 5 and len(steps) == 3
t_low = at(c, "Low starts")
t_high = at(c, "high just past")
cues = [(at(c, "The middle save"), at(c, "It fits"), at(c, "so low moves")),
        (at(c, "Next"), at(c, "is too late"), at(c, "so high moves")),
        (at(c, "Then sixteen"), at(c, "fits so low", 2), at(c, "so low moves", 2))]
t_meet = at(c, "Low meets")
t_back = at(c, "Step back")
t_gym = at(c, "answer is gym")
low_hops, high_hops, lines, lt, lf, verdicts, vt, vf = [], [], [], [], [], [], [], []
wg = [pill(100, 4, 160, 28, 'get("mia", 18)', LW, G, 14, "fade", 0.2)] + walk_base() + [readout()]
parts, low, high = walk_steps(steps, cues, 18, low_hops, high_hops, lines, lt, lf, verdicts, vt, vf)
assert low == high == 5
wg += parts
lines.append("low = high = 5"); lt.append(t_meet); lf.append(LW)
verdicts.append("5 saves fit: index 0 to 4"); vt.append(t_meet + 0.5); vf.append(LIME)
lines.append("step back: index 4"); lt.append(t_back); lf.append(LW)
verdicts.append('answer: "gym"'); vt.append(t_gym); vf.append(LIME)
wg.append(g("pop", t_back + 0.2, ring(wx(4), RY, WW, 48, LW)))
wg.append(g("fade", t_low, walk(ptr_up(wc(final), RY + 70, "low"), low_hops)))
wg.append(g("fade", t_high, walk(ptr_down(wc(final), RY - 4, "high", LW), high_hops)))
wg.append(swap_text(180, 202, lines, lt, fs=14, fills=lf))
wg.append(swap_text(180, 231, verdicts, vt, fs=15, fills=vf))
wg.append(caption("Left of low fits. From high on: too late.", t_meet, y=276, color=MUT, fs=13))
figs["WalkGym"] = "\n".join(wg)

c = card("Too early means empty text.")
steps, final = trace_search(MIA, 1)
assert final == 0 and len(steps) == 3 and STORE.get("mia", 1) == "" and STORE.get("mia", 30) == "bed"
steps30, final30 = trace_search(MIA, 30)
assert final30 == 7
cues = [(at(c, "Twelve is"), at(c, "is too late"), at(c, "so high moves")),
        (at(c, "Five is"), at(c, "too late", 2), at(c, "too late", 2, end=True) + 0.15),
        (at(c, "So is two"), at(c, "is two"), at(c, "is two", end=True) + 0.25)]
t_down = at(c, "High has come")
t_nothing = at(c, "Nothing sits")
t_empty = at(c, "return empty")
t_30 = at(c, "Ask at thirty")
t_runs = at(c, "low runs")
t_back = at(c, "One step back")
t_bed = at(c, "gives bed")
low_hops, high_hops, lines, lt, lf, verdicts, vt, vf = [], [], [], [], [], [], [], []
we = [g("out", t_30, pill(100, 4, 160, 28, 'get("mia", 1)', LW, G, 14)),
      pill(100, 4, 160, 28, 'get("mia", 30)', LIME, G, 14, "pop", t_30 + 0.25)] + walk_base() + [readout()]
parts, low, high = walk_steps(steps, cues, 1, low_hops, high_hops, lines, lt, lf, verdicts, vt, vf)
assert low == high == 0
we += parts
lines.append("low = high = 0"); lt.append(t_down); lf.append(LW)
verdicts.append("no save fits"); vt.append(t_nothing); vf.append(CORAL)
lines.append("nothing before index 0"); lt.append(t_empty - 0.2); lf.append(LW)
verdicts.append('answer: ""'); vt.append(t_empty + 0.3); vf.append(CORAL)
lines.append("ask at 30: every save fits"); lt.append(t_30); lf.append(LW)
verdicts.append("search again"); vt.append(t_30); vf.append(MUT)
verdicts.append("low = high = 7"); vt.append(t_runs + 0.3); vf.append(LIME)
lines.append("step back: index 6"); lt.append(t_back); lf.append(LW)
verdicts.append('answer: "bed"'); vt.append(t_bed); vf.append(LIME)
we += [paint(i, "on", t_30 + 0.1, "fade") for i in range(7)]
we += [paint(i, "hit", t_runs + 0.08 * i) for i in range(7)]
low_hops.append((t_runs, -7 * WP))
high_hops.append((t_30 + 0.1, -7 * WP))
we.append(g("pop", t_back + 0.2, ring(wx(6), RY, WW, 48, LW)))
we.append(walk(ptr_up(wc(7), RY + 70, "low"), low_hops))
we.append(walk(ptr_down(wc(7), RY - 4, "high", LW), high_hops))
we.append(swap_text(180, 202, lines, lt, fs=14, fills=lf))
we.append(swap_text(180, 231, verdicts, vt, fs=15, fills=vf))
we.append(caption("Nothing fits: empty. All fit: the newest.", t_bed + 0.5, y=276, color=MUT, fs=13))
figs["WalkEdges"] = "\n".join(we)


# ---------- code cards: solution.py line for line ----------
KW = re.compile(r"\b(from|import|class|def|for|in|while|if|else|return)\b")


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


whole = source(TimeMap)
cut = next(i for i, l in enumerate(whole) if l.strip().startswith("def get("))
head = whole[:cut]
while not head[-1]:
    head.pop()
src_lines = open(os.path.join(HERE, "solution.py")).read().splitlines()
assert "from collections import defaultdict" in src_lines
lines = ["from collections import defaultdict", ""] + head
assert len(lines) == 9 and lines[4] == "        self.saves = defaultdict(list)" and lines[8] == "        self.saves[key].append(pair)", lines
c = card("Saving just adds to the end of a list.")
hl = [((4, 4), at(c, "The store keeps")), ((0, 0), at(c, "default dictionary")),
      ((7, 7), at(c, "Set pairs")), ((8, 8), at(c, "adds the pair"))]
t_add = at(c, "adds the pair")
t_sort = at(c, "No sorting")
cs, bottom = code_window(lines, hl, y0=4, lh=17)
assert bottom <= 200, bottom
cs.append(txt(14, bottom + 24, 'saves["mia"]', 13, MUT, anchor="start", bold=True, code=True))
for i, (t, v) in enumerate(MIA[:5]):
    cs.append(chip(rx(i), bottom + 34, t, v, "on", 44, 44))
cs.append(chip(rx(5), bottom + 34, 21, "park", "hit", 44, 44, "slide2", t_add))
cs.append(txt(346, bottom + 24, 'set("mia", "park", 21)', 13, LIME, anchor="end", bold=True, code=True, cls="fade", d=t_add - 0.3))
assert bottom + 34 + 44 <= 292
cs.append(txt(rx(6) + 22, bottom + 61, "✓", 22, LIME, bold=True, cls="pop", d=t_sort))
figs["CodeSet"] = "\n".join(cs)

get_lines = source(TimeMap.get, 4)
assert get_lines[0] == "def get(self, key, timestamp):" and get_lines[-1] == "    return saves[low - 1][1]" and len(get_lines) == 12, get_lines
assert get_lines[9].strip() == "if low == 0:"
c = card("Get finds the first late save.")
hl = [((1, 1), at(c, "Take the key's")), ((2, 2), at(c, "Low starts")), ((3, 4), at(c, "While low")),
      ((5, 6), at(c, "If its time fits")), ((7, 8), at(c, "If not")), ((9, 10), at(c, "If that is zero")),
      ((11, 11), at(c, "Otherwise"))]
cg, bottom = code_window(get_lines, hl, y0=6, lh=18)
assert bottom <= 270, bottom
cg.append(caption("Same search as Python's bisect_right.", at(c, "Otherwise") + 1.2, y=bottom + 24, color=MUT, fs=13))
figs["CodeGet"] = "\n".join(cg)

# ---------- The cost ----------
c = card("Seventeen looks, not a hundred thousand.")
t_set = at(c, "Set takes")
t_get = at(c, "Get halves")
t_17 = at(c, "at most seventeen")
t_qs = at(c, "A hundred thousand questions")
t_17m = at(c, "one point seven")
t_bil = at(c, "instead of ten")
t_mem = at(c, "The memory")
sizes = [N >> i for i in range(most_looks(N))]
assert len(sizes) == 17 and sizes[-1] == 1 and N * len(sizes) == 1_700_000
co = [txt(180, 20, "set: 1 step, add at the end", 14, LW, bold=True, cls="fade", d=t_set),
      txt(180, 42, "get: saves left before each look", 13, MUT, bold=True, cls="fade", d=t_get)]
step_t = max(0.08, (t_17 + 0.6 - t_get - 0.4) / len(sizes))
for i, n in enumerate(sizes):
    x, y = 10 + (i % 6) * 57, 52 + (i // 6) * 29
    co.append(pill(x, y, 54, 24, f"{n:,}", P, LIME, 12, "pop", t_get + 0.4 + step_t * i))
co.append(txt(180, 152, "17 looks at most", 15, LIME, bold=True, code=True, cls="pop", d=t_17 + 0.7))
co.append(txt(180, 178, "100,000 questions", 14, LW, bold=True, cls="fade", d=t_qs))
BW = 328
for k, (label, n, shown, col, t) in enumerate([("halve the list", 1_700_000, "1,700,000", LIME, t_17m),
                                               ("read one by one", 10**10, "10,000,000,000", CORAL, t_bil)]):
    y = 200 + k * 36
    w = max(BW * n / 10**10, 2)  # true to scale, but never thinner than 2 pixels
    co.append(txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=t))
    co.append(txt(344, y, shown, 14, col, anchor="end", bold=True, code=True, cls="fade", d=t + 0.3))
    co.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 6}" width="{w:g}" height="13" fill="{col}"/>')
co.append(caption("Memory: one entry per save.", t_mem, y=284, color=MUT, fs=14))
figs["Cost"] = "\n".join(co)

# ---------- Watch out: stepping back from nothing ----------
c = card("Check before you step back.")
t_skip = at(c, "Skip the empty")
t_one = at(c, "Mia at one")
t_zero = at(c, "Low is zero")
t_minus = at(c, "is minus one")
t_last = at(c, "the last item")
t_bed = at(c, "answer is bed")
t_key = at(c, "For a key")
t_crash = at(c, "crashes")
assert solution.run(solution.TimeMapNoEmptyCheck, [("set", k, v, t) for t, k, v in LINES] + [("get", "mia", 1)]) == ["bed"]
MY = 74
ec = [pill(16, 6, 154, 28, 'get("mia", 1)', LW, G, 14, "fade", t_one),
      txt(346, 26, "no empty check", 14, CORAL, anchor="end", bold=True, cls="fade", d=t_skip),
      row(MIA, MY),
      g("fade", t_zero, ptr_up(rx(0) + 22, MY + 52, "low = 0", LW)),
      txt(180, 164, "saves[low - 1]", 17, LW, bold=True, code=True, cls="fade", d=t_zero + 0.5),
      txt(180, 190, "saves[-1]", 17, CORAL, bold=True, code=True, cls="fade", d=t_minus),
      f'<path class="draw" style="--d:{t_last:.2f}s" pathLength="1" d="M{rx(0) + 4} {MY - 4} C{rx(0) + 10} {MY - 40}, {rx(6) + 10} {MY - 40}, {rx(6) + 22} {MY - 14}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>',
      g("fade", t_last + 0.8, f'<path d="M{rx(6) + 22} {MY - 3} l-7 -11 h14 z" fill="{CORAL}"/>'),
      chip(rx(6), MY, 27, "bed", "bad", 44, 48, "pop", t_bed),
      txt(346, 138, 'returns "bed"', 14, CORAL, anchor="end", bold=True, code=True, cls="fade", d=t_bed + 0.3),
      txt(346, 156, "from time 27", 12, CORAL, anchor="end", cls="fade", d=t_bed + 0.7),
      g("up", t_key, f'<rect x="16" y="204" width="328" height="30" rx="9" fill="{P}"/>'
        + txt(28, 224, "unknown key: [][-1]", 13, LW, anchor="start", bold=True, code=True)),
      txt(330, 224, "crash ✗", 14, CORAL, anchor="end", bold=True, cls="pop", d=t_crash),
      g("up", t_crash + 0.7, f'<rect x="16" y="244" width="328" height="42" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
        + txt(180, 270, 'if low == 0: return ""', 15, LIME, bold=True, code=True))]
figs["EmptyCheck"] = "\n".join(ec)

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
