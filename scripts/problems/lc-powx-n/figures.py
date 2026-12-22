"""Generate the lc-powx-n short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-powx-n/figures.py src/components/shorts/figures/lc-powx-n
An optional second argument names the YAML to read (default: src/content/shorts/lc-powx-n.yaml).
Walk timings come from public/shorts/lc-powx-n/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (halving_trace, loop_trace, pow_by_halving, pow_by_loop, pow_by_multiplying,  # noqa: E402
                      pow_half_twice)

OUT = sys.argv[1]
SLUG = "lc-powx-n"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- every number on a card comes from the tested code ----------
X, N = 2.0, 13
for f in (pow_by_multiplying, pow_by_halving, pow_by_loop, pow_half_twice):
    assert f(X, N) == 8192 and f(3.0, 4) == 81 and f(2.0, -3) == 0.125 and f(7.0, 0) == 1 and f(3.0, 6) == 729
HALVING = halving_trace(X, N)
assert HALVING == [(13, 8192), (6, 64), (3, 8), (1, 2), (0, 1)]
LOOP = loop_trace(X, N)
assert LOOP == [(13, True, 2, 4), (6, False, 2, 16), (3, True, 32, 256), (1, True, 8192, 65536)]
INT_MAX, INT_MIN = 2**31 - 1, -2**31
assert f"{-INT_MIN:,}" == "2,147,483,648"
NEAR_ONE = pow_by_loop(1.000001, 2_000_000)
assert round(NEAR_ONE, 2) == 7.39


def mults_halving(m):
    return 0 if m == 0 else mults_halving(m // 2) + (1 if m % 2 == 0 else 2)


def mults_twice(m):
    return 0 if m == 0 else 2 * mults_twice(m // 2) + (1 if m % 2 == 0 else 2)


assert mults_halving(N) == 7 and mults_twice(N) == 28
WORST = mults_halving(INT_MAX)
assert WORST == 62 == bin(INT_MAX).count("1") + INT_MAX.bit_length()
assert INT_MAX.bit_length() == 31

# ---------- narration timings ----------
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
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def attrs(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{attrs(cls, d)}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    c = " ".join(k for k in (cls, "code" if code else "") if k)
    a = (f' class="{c}"' if c else "") + (f' style="--d:{d:.2f}s"' if cls else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def span(body, t_in, t_out=None):
    """body shows from t_in, and is gone by t_out."""
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    assert len(values) == len(times), (values, times)
    assert all(b > a + 0.2 for a, b in zip(times, times[1:])), (values, times)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        el = txt(x, y, v, fs, f, anchor, True, code, "fade", t)
        if not last:
            # "out" takes 0.35s: the old value must be gone before the new one shows
            el = g("out", max(t + 0.15, times[k + 1] - 0.3), el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def panel(x, y, w, h, stroke=None, rx=10):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{P}"{s}/>'


def pw(x, y, base, exp, fs=20, fill=LW, anchor="middle", after="", cls="", d=None):
    """A power with a raised exponent, then optional text on the baseline."""
    es = max(12, round(fs * 0.66))
    rise = round(fs * 0.42)
    c = (cls + " code").strip()
    a = f' class="{c}"' + (f' style="--d:{d:.2f}s"' if cls else "")
    tail = f'<tspan dy="{rise}" font-size="{fs}">{esc(after)}</tspan>' if after else ""
    return (f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">'
            f'{esc(str(base))}<tspan dy="-{rise}" font-size="{es}">{esc(str(exp))}</tspan>{tail}</text>')


def formula(x, y, parts, fs=20, fill=LW, anchor="start"):
    """One text of (baseline text, raised exponent) pairs."""
    es, rise = max(12, round(fs * 0.66)), round(fs * 0.42)
    out, up = [], False
    for base, exp in parts:
        out.append(f'<tspan dy="{rise if up else 0}" font-size="{fs}">{esc(base)}</tspan>')
        up = bool(exp)
        if up:
            out.append(f'<tspan dy="-{rise}" font-size="{es}">{esc(exp)}</tspan>')
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" class="code" font-size="{fs}" font-weight="600" fill="{fill}">'
            + "".join(out) + "</text>")


def twos(y, count, x0, w, gap, state="on", d0=0.2, dt=0.06, h=28, fs=15, start=0, cls="pop"):
    return "".join(cell(x0 + (start + k) * (w + gap), y, w, h, 2, state, fs, cls, d0 + dt * k) for k in range(count))


figs = {}

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(130, 36, "x = 2", 17, MUT, bold=True, code=True),
    txt(230, 36, "n = 13", 17, MUT, bold=True, code=True),
    pw(180, 140, 2, 13, fs=80),
    g("fade", 0.3, arrow(180, 158, 180, 190, LIME, 3.5, 10)),
    g("pop", 0.6, f'<rect x="92" y="198" width="176" height="62" rx="14" fill="{LIME}"/>' + txt(180, 241, "8192", 38, G, bold=True, code=True)),
    caption("No built in power function.", 0.9, y=286, color=MUT),
])

# ---------- The problem: repeated multiplication ----------
C = card("Multiply one number")
tq = [at(C, "is three times", 1), at(C, "times three times", 1), at(C, "times three times three", 3), at(C, "times three that", 1)]
t81 = at(C, "that is eighty")
q = [g("pop", 0.3, panel(30, 14, 140, 42) + txt(100, 42, "x = 3", 18, LW, bold=True, code=True)),
     g("pop", 0.5, panel(190, 14, 140, 42) + txt(260, 42, "n = 4", 18, LW, bold=True, code=True))]
BW, BG, BX0 = 56, 26, 29
for k, t in enumerate(tq):
    bx = BX0 + k * (BW + BG)
    q.append(cell(bx, 96, BW, 50, 3, "on", 24, "pop", t))
    if k:
        q.append(txt(bx - BG / 2, 128, "×", 20, LW, bold=True, cls="fade", d=t))
        q.append(g("fade", t + 0.15, arrow(bx - BW / 2 - BG + 14, 176, bx + BW / 2 - 18, 176, MUT, 2, 6)))
    q.append(txt(bx + BW / 2, 182, str(3 ** (k + 1)), 18, LIME if k == 3 else LW, bold=True, code=True, cls="fade", d=t + 0.2))
q.append(txt(180, 208, "running product", 13, MUT, cls="fade", d=tq[0] + 0.3))
q.append(txt(180, 82, "4 copies of 3", 13, MUT, cls="fade", d=tq[-1] + 0.2))
q.append(g("pop", t81, f'<rect x="84" y="226" width="192" height="52" rx="12" fill="{LIME}"/>' + pw(180, 263, 3, 4, fs=26, fill=G, after=" = 81")))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: negative and zero ----------
C = card("A negative power")
tn_over, tn_eighth = at(C, "one over two"), at(C, "one eighth")
tn_zero = at(C, "a power of zero")
nz = [g("pop", 0.3, pw(62, 92, 2, "-3", fs=38)),
      txt(122, 90, "=", 26, LW, bold=True, cls="fade", d=tn_over),
      g("fade", tn_over, txt(214, 66, "1", 24, LW, bold=True, code=True)
        + f'<line x1="150" y1="80" x2="278" y2="80" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'
        + txt(214, 110, "2 × 2 × 2", 22, LW, bold=True, code=True)),
      g("pop", tn_eighth, f'<rect x="80" y="134" width="200" height="46" rx="12" fill="{LIME}"/>' + txt(180, 165, "1/8 = 0.125", 22, G, bold=True, code=True)),
      g("up", tn_zero, panel(40, 206, 280, 68) + pw(122, 250, 7, 0, fs=30, after=" = 1")
        + txt(250, 236, "power zero", 13, MUT) + txt(250, 256, "gives one", 13, MUT))]
figs["NegativeAndZero"] = "\n".join(nz)

# ---------- The rules ----------
C = card("The power can be over")
tr_x, tr_a, tr_h = at(C, "the number x"), at(C, "the answer stays"), at(C, "so a huge power")
rl = [g("up", 0.3, panel(8, 10, 344, 72, LIME)
        + txt(22, 32, "the power n", 13, MUT, "start")
        + formula(22, 66, [("-2", "31"), (" ≤ n ≤ 2", "31"), (" − 1", "")], fs=19)
        + txt(338, 32, "about 2.1 billion", 13, LIME, "end", True)),
      g("up", tr_x, panel(8, 90, 344, 56) + txt(22, 112, "the number x", 13, MUT, "start")
        + txt(22, 136, "-100 < x < 100", 17, LW, "start", True, True)),
      g("up", tr_a, panel(8, 154, 344, 56) + txt(22, 176, "the answer", 13, MUT, "start")
        + txt(22, 200, "within 10,000 of zero", 17, LW, "start", True)),
      g("up", tr_h, panel(8, 218, 344, 74, MID) + txt(22, 240, "huge power, small answer", 13, MUT, "start")
        + pw(22, 276, "1.000001", "2,000,000", fs=18, anchor="start", fill=LIME, after=" ≈ 7.39"))]
figs["Rules"] = "\n".join(rl)

# ---------- The obvious way ----------
C = card("Start at one, and multiply")
ob_start = 0.4
ob_first = at(C, "multiply by two")
ob_all = at(C, "thirteen times")
ob_end = at(C, "ends at eight", 2)
# the first three steps follow "two, four, eight"; the other ten run up to the last number
t3 = [at(C, "grows two four eight", 1), at(C, "grows two four eight", 2), at(C, "grows two four eight", 3)]
obt = [ob_first + 0.2 + 0.45 * k for k in range(3)] + [ob_first + 1.6 + (t3[0] - ob_first - 1.6) * k / 10 for k in range(10)]
assert all(b > a + 0.1 for a, b in zip(obt, obt[1:])), obt
ob = [g("fade", 0.3, panel(8, 8, 344, 36) + txt(180, 31, "result = 1, then result *= 2, n times", 13, LW, code=True))]
for k in range(13):
    col, row_ = (k, 0) if k < 7 else (k - 7, 1)
    x = 12 + col * 49 + (24 if row_ else 0)
    y = 58 + row_ * 46
    ob.append(cell(x, y, 42, 34, "×2", "panel", 15))
    ob.append(cell(x, y, 42, 34, "×2", "on", 15, "pop", obt[k]))
ob.append(txt(100, 172, "multiplications", 13, MUT, cls="fade", d=0.4))
ob.append(txt(262, 172, "result", 13, MUT, cls="fade", d=0.4))
ob.append(g("fade", 0.4, panel(40, 182, 120, 52) + panel(196, 182, 132, 52)))
ob.append(swap_text(100, 218, [str(k) for k in range(14)], [ob_start] + obt, fs=28))
ob.append(swap_text(262, 218, [str(2 ** k) for k in range(14)], [ob_start] + obt, fs=28, final_fill=LIME))
ob.append(caption("2 × 2 × ... 13 times = 8192", ob_end + 0.2, y=270))
figs["OneByOne"] = "\n".join(ob)

# ---------- The cost of the obvious way ----------
C = card("One multiplication for every")
sc13, sc_big, sc_rep = at(C, "a power of thirteen"), at(C, "but the largest"), at(C, "and it repeats")
sc_8, sc_first, sc_last = at(C, "in two to"), at(C, "the first four"), at(C, "and so do")
sc = [txt(16, 24, "n = 13", 14, LW, "start", True, True, "fade", 0.3),
      f'<rect class="grow" style="--d:{sc13 + 0.1:.2f}s" x="16" y="32" width="4" height="22" rx="1.5" fill="{LIME}"/>',
      txt(28, 48, "13 multiplications", 14, LIME, "start", True, cls="fade", d=sc13 + 0.3),
      pw(16, 80, "n = -2", "31", fs=14, anchor="start", cls="fade", d=sc_big),
      f'<rect class="grow" style="--d:{sc_big + 0.1:.2f}s" x="16" y="88" width="328" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 128, "2,147,483,648 multiplications", 14, CORAL, "end", True, cls="fade", d=sc_big + 0.8),
      g("fade", sc_rep, f'<line x1="16" y1="142" x2="344" y2="142" stroke="{MID}" stroke-width="2"/>'),
      pw(16, 170, "the same work twice, in 2", 8, fs=14, anchor="start", fill=MUT, cls="fade", d=sc_8)]
sc.append(twos(184, 4, 16, 34, 4, d0=sc_8 + 0.2, dt=0.06))
sc.append(twos(184, 4, 16 + 24, 34, 4, start=4, d0=sc_8 + 0.45, dt=0.06))
for k, (x0, t, col, label) in enumerate([(14, sc_first, LIME, "= 16"), (190, sc_last, CORAL, "= 16 again")]):
    sc.append(g("pop", t, f'<rect x="{x0}" y="180" width="152" height="36" rx="8" fill="none" stroke="{col}" stroke-width="2.5"/>'
                + txt(x0 + 76, 242, label, 17, col, bold=True, code=True)))
sc.append(caption("Same numbers, multiplied all over again.", sc_last + 0.8, y=280, color=CORAL))
figs["StepCost"] = "\n".join(sc)

# ---------- Think first ----------
C = card("Could one group")
tg_cut = at(C, "cut them")
tg_each, tg_know = at(C, "each side"), at(C, "if you know")
tg_other = at(C, "about the other")
tg = [txt(180, 40, "eight twos in a row", 14, MUT, cls="fade", d=0.2),
      twos(70, 4, 14, 34, 7, d0=0.3, dt=0.09, h=40, fs=18),
      twos(70, 4, 26, 34, 7, start=4, d0=0.66, dt=0.09, h=40, fs=18),
      g("fade", tg_cut, f'<line x1="180" y1="56" x2="180" y2="128" stroke="{CORAL}" stroke-width="3" stroke-dasharray="7 5" stroke-linecap="round"/>')]
for x0, t, col in [(12, tg_each, LW), (190, tg_each + 0.5, LW)]:
    tg.append(g("pop", t, f'<rect x="{x0}" y="124" width="158" height="30" rx="8" fill="{P}"/>' + txt(x0 + 79, 144, "four twos", 14, col, bold=True)))
tg.append(g("up", tg_know, panel(12, 168, 158, 58, LIME) + txt(91, 204, "16", 28, LIME, bold=True, code=True)))
tg.append(g("up", tg_other, panel(190, 168, 158, 58, LW) + txt(269, 206, "?", 30, LW, bold=True, code=True)))
tg.append(caption("What does one side tell you?", tg_other + 0.6, y=270))
figs["TwoGroups"] = "\n".join(tg)

# ---------- The key idea ----------
C = card("Work out half")
ho_even, ho_once, ho_self = at(C, "for an even"), at(C, "power once"), at(C, "multiply it by itself")
ho_ex, ho_16, ho_name = at(C, "two to the eighth"), at(C, "sixteen times sixteen"), at(C, "this is called")
ho_fast = at(C, "or fast power")
ho = [g("fade", ho_even, panel(8, 10, 344, 62, LIME) + formula(180, 52, [("x", "n"), (" = x", "n/2"), (" × x", "n/2")], fs=24, anchor="middle")),
      txt(180, 94, "when n is even", 13, MUT, cls="fade", d=ho_even),
      twos(108, 4, 14, 34, 7, d0=0.3, dt=0.05),
      span(twos(108, 4, 26, 34, 7, start=4, d0=0, dt=0.05, cls="fade"), 0.5, ho_self),
      g("pop", ho_once + 0.2, f'<rect x="12" y="104" width="160" height="36" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
      g("pop", ho_once + 0.3, txt(92, 164, "work it out once: 16", 13, LIME, bold=True)),
      g("pop", ho_self + 0.3, f'<rect x="190" y="104" width="160" height="36" rx="8" fill="{P}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 4"/>'
        + txt(270, 128, "16 again", 15, LIME, bold=True, code=True)),
      g("fade", ho_self + 0.5, arrow(172, 122, 188, 122, LIME, 2.5, 7)),
      g("up", ho_16, f'<rect x="60" y="176" width="240" height="46" rx="12" fill="{LW}"/>' + txt(180, 207, "16 × 16 = 256", 22, G, bold=True, code=True)),
      txt(180, 254, "exponentiation by squaring", 16, LIME, bold=True, cls="fade", d=ho_name + 0.4),
      txt(180, 280, "also called fast power", 13, MUT, cls="fade", d=ho_fast)]
figs["HalfOnce"] = "\n".join(ho)

# ---------- Why it works: the spare one ----------
C = card("An odd power")
sp_split, sp_one = at(C, "thirteen splits"), at(C, "one left over", 0)
sp_six2 = at(C, "six six and", 1)
sp_eq, sp_sq, sp_times = at(C, "so two to the thirteenth"), at(C, "squared"), at(C, "times two these")
sp_rules = at(C, "rules of powers")
W, GP = 22, 3


def spx(k):
    return 10 + k * (W + GP) + (8 if k >= 6 else 0) + (8 if k >= 12 else 0)


sp = [txt(180, 26, "13 twos", 14, MUT, cls="fade", d=0.2)]
for k in range(13):
    sp.append(cell(spx(k), 40, W, 34, 2, "on", 14, "pop", 0.3 + 0.05 * k))


def brace(a, b, y, color):
    x1, x2 = spx(a), spx(b) + W
    return f'<path d="M{x1} {y} v8 H{x2} v-8" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'


sp.append(g("fade", sp_split, brace(0, 5, 80, LW) + txt((spx(0) + spx(5) + W) / 2, 108, "6 twos", 14, LW, bold=True)))
sp.append(g("fade", sp_six2, brace(6, 11, 80, LW) + txt((spx(6) + spx(11) + W) / 2, 108, "6 more", 14, LW, bold=True)))
sp.append(g("pop", sp_one, cell(spx(12), 40, W, 34, 2, "hit", 14) + txt(spx(12) + W / 2, 106, "spare", 13, LIME, bold=True)))
sp.append(g("fade", sp_eq, panel(8, 128, 344, 68) + pw(24, 172, 2, 13, fs=24, anchor="start", after=" =")))
sp.append(g("pop", sp_eq + 0.9, pw(114, 172, "(2", 6, fs=24, anchor="start", after=")")))
sp.append(pw(174, 172, "", 2, fs=24, anchor="start", cls="pop", d=sp_sq))
sp.append(g("pop", sp_times, txt(206, 172, "× 2", 24, LIME, "start", True, True)))
sp.append(g("up", sp_times + 0.6, txt(180, 228, "64 × 64 × 2 = 8192", 20, LW, bold=True, code=True)))
sp.append("")
sp[-1] = g("fade", sp_rules, formula(180, 270, [("x", "a+b"), (" = x", "a"), (" × x", "b")], fs=18, fill=LIME, anchor="middle"))
assert (2 ** 6) ** 2 * 2 == 8192
figs["SpareOne"] = "\n".join(sp)

# ---------- The walk down ----------
C = card("Halve the power until")
wd = {13: 0.3, 6: at(C, "we need six", 2), 3: at(C, "we need three", 2), 1: at(C, "we need one", 2),
      0: at(C, "we need zero", 2)}
wd_zero, wd_big, wd_30 = at(C, "answer is one"), at(C, "even two billion"), at(C, "thirty halvings")
EXPS = [e for e, _ in HALVING]
assert EXPS == [13, 6, 3, 1, 0]
RY = [8 + 46 * i for i in range(5)]
down = []
for i, e in enumerate(EXPS):
    down.append(g("pop", wd[e], panel(30, RY[i], 120, 34, LW, 8) + pw(90, RY[i] + 24, 2, e, fs=18)))
    if i < 4:
        nxt = EXPS[i + 1]
        down.append(g("fade", wd[nxt] - 0.1, arrow(90, RY[i] + 35, 90, RY[i + 1] - 1, LIME, 2.5, 6)
                      + txt(168, RY[i] + 45, f"{e} // 2 = {nxt}", 14, MUT, "start", code=True)))
down.append(g("pop", wd_zero, f'<rect x="168" y="{RY[4] + 5}" width="132" height="30" rx="8" fill="{LIME}"/>' + txt(234, RY[4] + 25, "answer: 1", 15, G, bold=True)))
down.append(g("fade", wd_big, panel(8, 244, 344, 46)
              + txt(22, 273, f"{INT_MAX:,} → 0", 15, LW, "start", True, True)))
down.append(txt(338, 273, f"{INT_MAX.bit_length()} halvings", 15, LIME, "end", True, cls="pop", d=wd_30))
figs["WalkDown"] = "\n".join(down)

# ---------- The walk up ----------
C = card("Then climb back up")
up_at = {0: at(C, "zero gives one", 2), 1: at(C, "one squared times two is two", 6),
         3: at(C, "two squared times two is eight", 6), 6: at(C, "eight squared is sixty four", 3),
         13: at(C, "is eight thousand", 1)}
up_go = {0: at(C, "zero gives"), 1: at(C, "one is odd"), 3: at(C, "three is odd"), 6: at(C, "six is even"),
         13: at(C, "thirteen is odd")}
FORMULA = {0: ("", "1"), 1: ("1 × 1", " × 2"), 3: ("2 × 2", " × 2"), 6: ("8 × 8", ""), 13: ("64 × 64", " × 2")}
VALUE = dict((e, int(v)) for e, v in HALVING)
for e in (1, 3, 6, 13):
    assert VALUE[e] == VALUE[e // 2] ** 2 * (2 if e % 2 else 1)
wu = [txt(56, 18, "call", 13, MUT, cls="fade", d=0.2), txt(198, 18, "half × half", 13, MUT, cls="fade", d=0.2),
      txt(306, 18, "value", 13, MUT, cls="fade", d=0.2)]
for i, e in enumerate(EXPS):
    y = 28 + 46 * i
    wu.append(g("fade", 0.2 + 0.05 * i, panel(12, y, 88, 36, MID, 8) + pw(56, y + 25, 2, e, fs=17) + panel(264, y, 84, 36, MID, 8)))
    wu.append(span(f'<rect x="12" y="{y}" width="336" height="36" rx="8" fill="none" stroke="{LW}" stroke-width="2"/>',
                   up_go[e], None if e == 13 else up_go[EXPS[i - 1]] - 0.3))
    a, b = FORMULA[e]
    if e:
        extra = f'<tspan fill="{LIME}">{b}</tspan>' if b else ""
        wu.append(f'<text class="fade code" style="--d:{up_go[e] + 0.3:.2f}s" x="200" y="{y + 24}" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">{a}{extra}</text>')
        wu.append(txt(108 + 2, y + 23, "odd" if e % 2 else "even", 12, LIME if e % 2 else MUT, "start", cls="fade", d=up_go[e] + 0.1))
    else:
        wu.append(txt(200, y + 23, "nothing to multiply", 13, MUT, cls="fade", d=up_go[e] + 0.1))
    wu.append(cell(264, y, 84, 36, VALUE[e], "hit" if e == 13 else "on", 17, "pop", up_at[e]))
    if i < 4:
        wu.append(g("fade", up_go[e] - 0.05, arrow(322, y + 55 - 9, 322, y + 37, LIME, 2.5, 5)))
wu.append(caption("Each value is used twice, but worked out once.", up_at[13] + 0.6, y=276, fs=13))
figs["WalkUp"] = "\n".join(wu)

# ---------- Negative power ----------
C = card("For a negative power")
fl_half = at(C, "one half")
fl_flip, fl_pos = at(C, "turn x into"), at(C, "power positive")
fl_lang, fl_twin, fl_py = at(C, "in some languages"), at(C, "positive twin"), at(C, "python integers")
fl = [g("pop", 0.3, panel(14, 12, 120, 56) + pw(74, 52, 2, "-3", fs=28)),
      g("fade", fl_half, arrow(140, 40, 196, 40, LIME, 3, 9)),
      g("pop", fl_half, panel(204, 12, 142, 56, LIME) + pw(275, 52, "0.5", 3, fs=28)),
      g("up", fl_flip, txt(105, 94, "x = 2 → x = 1/2", 15, LW, bold=True, code=True)),
      g("up", fl_pos, txt(275, 94, "n = -3 → n = 3", 15, LW, bold=True, code=True)),
      txt(180, 124, "0.5 × 0.5 × 0.5 = 0.125 ✓", 16, LIME, bold=True, code=True, cls="fade", d=fl_pos + 0.7),
      g("fade", fl_lang, f'<line x1="16" y1="140" x2="344" y2="140" stroke="{MID}" stroke-width="2"/>'
        + txt(16, 164, "32 bit signed integers", 13, MUT, "start")),
      g("up", fl_lang + 0.3, panel(8, 172, 344, 34, None, 8) + txt(20, 194, "smallest", 13, MUT, "start") + txt(340, 194, f"{INT_MIN:,}", 16, LW, "end", True, True)),
      g("up", fl_twin - 0.3, panel(8, 212, 344, 34, None, 8) + txt(20, 234, "largest", 13, MUT, "start") + txt(340, 234, f"+{INT_MAX:,}", 16, LW, "end", True, True)),
      g("pop", fl_twin + 0.5, txt(180, 266, f"+{-INT_MIN:,} does not fit ✗", 15, CORAL, bold=True, code=True)),
      txt(180, 290, "Python: no size limit ✓", 14, LIME, bold=True, cls="fade", d=fl_py)]
figs["FlipFirst"] = "\n".join(fl)

# ---------- Code cards ----------
KW = {"def", "if", "return", "while", "for", "in"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = {}


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    body = [l for l in body if l.strip()]
    CODE_SHOWN[func] = body
    return body


def colour(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else (parts[-1][1] if tok.isspace() and parts else LW)
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def code_window(func, marks, lh, y0=8, fs=13):
    """marks: list of (first line, last line, time): a highlight that moves as the narration does."""
    lines = source_lines(func)
    h = len(lines) * lh + 34
    assert y0 + h <= 292, (func, y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    top = y0 + 40
    for k, (a, b, t) in enumerate(marks):
        r = f'<rect x="12" y="{top + a * lh - 13}" width="336" height="{(b - a + 1) * lh}" rx="4" fill="{MID}"/>'
        out.append(span(r, t, marks[k + 1][2] - 0.3 if k + 1 < len(marks) else None))
    for i, l in enumerate(lines):
        ind = (len(l) - len(l.lstrip())) // 4
        x = 18 + 26 * ind
        assert x + len(l.strip()) * fs * 0.6 <= 350, (func, l)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour(l))
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{x}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def line_no(func, text, nth=1):
    hits = [i for i, l in enumerate(source_lines(func)) if l.strip() == text]
    return hits[nth - 1]


C = card("The recursion is just")
F = "pow_by_halving"
ln = lambda s: line_no(F, s)
figs["HalvingCode"] = code_window(F, [
    (ln("if n < 0:"), ln("x, n = 1 / x, -n"), at(C, "flip first")),
    (ln("if m == 0:"), ln("return 1.0"), at(C, "a power of zero")),
    (ln("half = power(m // 2)"), ln("half = power(m // 2)"), at(C, "find the half")),
    (ln("return half * half"), ln("return half * half"), at(C, "square it")),
    (ln("return half * half * x"), ln("return half * half * x"), at(C, "if the power is odd")),
], lh=19) + "\n" + caption("pow_by_halving(2, 13) returns 8192", at(C, "one more time") + 0.6, y=291, color=MUT, fs=13)

C = card("The loop needs only")
F = "pow_by_loop"
figs["LoopCode"] = code_window(F, [
    (ln("if n < 0:"), ln("x, n = 1 / x, -n"), at(C, "flip first")),
    (ln("while n > 0:"), ln("while n > 0:"), at(C, "while the power")),
    (ln("if n % 2 == 1:"), ln("if n % 2 == 1:"), at(C, "check if it")),
    (ln("result *= base"), ln("result *= base"), at(C, "take the base")),
    (ln("base *= base"), ln("n //= 2"), at(C, "then square")),
], lh=19, y0=12) + "\n" + caption("result and base: no calls to wait on", at(C, "halve the power") + 0.6, y=282, color=MUT, fs=13)

# ---------- A loop: split 13 into powers of two ----------
C = card("A loop can do it")
bs_write = at(C, "write thirteen")
bs_b = {8: at(C, "as eight plus", 1), 4: at(C, "plus four plus", 1), 1: at(C, "plus four plus one", 3)}
bs_eq, bs_8, bs_4, bs_2 = at(C, "so two to"), at(C, "to the eighth"), at(C, "to the fourth"), at(C, "times two", 0, 2)
assert N == 8 + 4 + 1 and bin(N) == "0b1101"
assert 2 ** 8 * 2 ** 4 * 2 == 8192
bs = [g("fade", 0.3, txt(180, 24, "recursion: calls wait in a stack", 13, MUT))]
for k, e in enumerate([13, 6, 3, 1, 0]):
    bs.append(g("pop", 0.4 + 0.12 * k, panel(50 + 54 * k, 32, 44, 24, None, 6) + txt(72 + 54 * k, 49, str(e), 13, LW, bold=True, code=True)))
bs.append(txt(16, 96, "13 =", 22, LW, "start", True, True, "fade", bs_write))
BIT_X = {8: 82, 4: 150, 2: 218, 1: 286}
for v, x in BIT_X.items():
    bs.append(cell(x, 72, 58, 36, v, "off", 18, "fade", bs_write + 0.2))
    if v in bs_b:
        bs.append(cell(x, 72, 58, 36, v, "hit", 18, "pop", bs_b[v]))
    bs.append(txt(x + 29, 128, "1" if v in bs_b else "0", 16, LIME if v in bs_b else MUT, bold=True, code=True, cls="fade",
                  d=(bs_b[v] + 0.1) if v in bs_b else bs_b[1] + 0.3))
bs.append(txt(16, 128, "bits", 13, MUT, "start", cls="fade", d=bs_b[8]))
bs.append(g("fade", bs_eq, pw(180, 166, 2, 13, fs=22, after=" =")))
for k, (x, e, val, t) in enumerate([(62, 8, 256, bs_8), (180, 4, 16, bs_4), (298, 1, 2, bs_2)]):
    bs.append(g("pop", t, panel(x - 42, 180, 84, 66, LIME) + pw(x, 210, 2, e, fs=20) + txt(x, 237, str(val), 17, LIME, bold=True, code=True)))
    if k:
        bs.append(txt(x - 59, 219, "×", 18, LW, bold=True, cls="fade", d=t))
bs.append(caption("256 × 16 × 2 = 8192", bs_2 + 0.8, y=280))
figs["BitsSplit"] = "\n".join(bs)

# ---------- The loop walk ----------
C = card("Keep squaring a base")
lw0, lw_base = 0.4, 0.6
odd1, take1 = at(C, "thirteen is odd"), at(C, "takes two", 1)
sq1, hv1 = at(C, "base to four", 2), at(C, "halve to six", 2)
even2, sq2, hv2 = at(C, "six is even"), at(C, "base sixteen", 1), at(C, "power three", 1)
odd3, take3 = at(C, "odd so result is thirty"), at(C, "is thirty two", 1)
sq3, hv3 = at(C, "base two hundred", 1), at(C, "power one", 1)
odd4, take4 = at(C, "odd so result is eight"), at(C, "is eight thousand", 1)
lw = [txt(64, 20, "n", 13, MUT, cls="fade", d=0.2), txt(180, 20, "base", 13, MUT, cls="fade", d=0.2),
      txt(296, 20, "result", 13, MUT, cls="fade", d=0.2),
      g("fade", 0.3, panel(14, 28, 100, 56) + panel(124, 28, 112, 56) + panel(246, 28, 100, 56))]
lw.append(swap_text(64, 66, ["13", "6", "3", "1"], [lw0, hv1, hv2, hv3], fs=28))
lw.append(swap_text(180, 66, ["2", "4", "16", "256"], [lw_base, sq1, sq2, sq3], fs=28))
lw.append(swap_text(296, 66, ["1", "2", "32", "8192"], [lw0 + 0.3, take1, take3, take4], fs=28, final_fill=LIME))
# what happens at each step, one line per step
ROWS = [(13, odd1, take1, "1 × 2 = 2"), (6, even2, even2 + 0.5, "even: skip"), (3, odd3, take3, "2 × 16 = 32"),
        (1, odd4, take4, "32 × 256 = 8192")]
assert 1 * 2 == LOOP[0][2] and 2 * 16 == LOOP[2][2] and 32 * 256 == LOOP[3][2]
lw.append(txt(58, 108, "step at n", 13, MUT, cls="fade", d=0.4))
lw.append(txt(216, 108, "result", 13, MUT, cls="fade", d=0.4))
for i, (nv, t_in, t_do, what) in enumerate(ROWS):
    y = 118 + i * 36
    odd = LOOP[i][1]
    lw.append(g("up", t_in, panel(12, y, 336, 30, None, 8) + txt(24, y + 20, f"n = {nv}", 14, LW, "start", True, True)
                + txt(100, y + 20, "odd" if odd else "even", 13, LIME if odd else MUT, "start")))
    lw.append(txt(216, y + 20, what, 14, LIME if odd else MUT, bold=True, code=True, cls="pop", d=t_do))
lw.append(caption("Only the odd steps touch the result.", take4 + 0.8, y=282))
figs["LoopWalk"] = "\n".join(lw)

# ---------- The cost ----------
C = card("From two billion")
cs1, cs2, cs3, cs4 = at(C, "one at a time"), at(C, "squaring takes"), at(C, "both new versions"), at(C, "but the loop")
BIG = -INT_MIN
DEPTH = BIG.bit_length() + 1
assert DEPTH == 33 == len(halving_trace(1.0, BIG))
cs = [txt(180, 22, "multiplications at the largest power", 14, LW, bold=True, cls="fade", d=0.2),
      txt(16, 52, "one at a time", 13, MUT, "start", cls="fade", d=cs1),
      f'<rect class="grow" style="--d:{cs1 + 0.1:.2f}s" x="16" y="60" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 104, f"{BIG:,}", 15, CORAL, "end", True, True, "fade", cs1 + 0.9),
      txt(16, 128, "squaring, recursion or loop", 13, MUT, "start", cls="fade", d=cs2),
      f'<rect class="grow" style="--d:{cs2 + 0.1:.2f}s" x="16" y="136" width="{max(3, round(328 * WORST / BIG))}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 154, f"at most {WORST}", 15, LIME, "start", True, True, "fade", cs2 + 0.3),
      txt(344, 154, "(bar drawn 3 px wide)", 12, MUT, "end", cls="fade", d=cs2 + 0.5),
      g("fade", cs3, txt(16, 196, "extra memory", 13, MUT, "start")),
      g("up", cs3 + 0.2, panel(8, 206, 168, 62) + txt(92, 230, "recursion", 13, MUT) + txt(92, 256, f"up to {DEPTH} calls", 15, LW, bold=True)),
      g("up", cs4, panel(184, 206, 168, 62, LIME) + txt(268, 230, "loop", 13, MUT) + txt(268, 256, "a few variables", 15, LIME, bold=True))]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: the half twice ----------
C = card("Calling the half twice")
ht_twice = at(C, "works it out twice")
ht_below, ht_13 = at(C, "each level below"), at(C, "for thirteen")
ht_28, ht_more = at(C, "twenty eight"), at(C, "more than")
ht = [g("fade", 0.3, panel(8, 8, 344, 34, CORAL, 8) + txt(180, 30, "power(m // 2) * power(m // 2)", 14, LW, code=True))]
LY = [68, 112, 156, 200]
LV = [(13, 1), (6, 2), (3, 4), (1, 8)]
LT = [0.6, ht_twice - 0.2, ht_below, ht_below + 0.9]
pos = []
for i, ((e, cnt), y) in enumerate(zip(LV, LY)):
    xs = [8 + 272 * (k + 0.5) / cnt for k in range(cnt)]
    pos.append(xs)
    for k, x in enumerate(xs):
        if i:
            ht.append(g("fade", LT[i], f'<line x1="{pos[i - 1][k // 2]:.1f}" y1="{LY[i - 1] + 13}" x2="{x:.1f}" y2="{y - 13}" stroke="{MUT}" stroke-width="1.5"/>'))
        state = CORAL if k % 2 else LW
        ink = INK if k % 2 else G
        ht.append(g("pop", LT[i] + 0.05 * k, f'<circle cx="{x:.1f}" cy="{y}" r="13" fill="{state}"/>' + txt(x, y + 5, str(e), 13, ink, bold=True, code=True)))
# multiplications per level
per = [cnt * (2 if e % 2 else 1) for e, cnt in LV]
assert per == [2, 2, 8, 16] and sum(per) == 28
ht.append(txt(344, 52, "multiplies", 12, MUT, "end", cls="fade", d=ht_13))
for i, (v, y) in enumerate(zip(per, LY)):
    ht.append(txt(330, y + 5, f"+{v}", 15, LW, bold=True, code=True, cls="fade", d=ht_13 + 0.25 * i))
ht.append(g("pop", ht_28, f'<rect x="8" y="228" width="344" height="30" rx="8" fill="{CORAL}"/>' + txt(180, 248, "half twice: 28 multiplications", 15, INK, bold=True)))
ht.append(txt(96, 284, "one at a time: 13", 15, LW, bold=True, cls="fade", d=ht_more))
ht.append(txt(272, 284, "half once: 7", 15, LIME, bold=True, cls="fade", d=ht_more + 0.3))
figs["HalfTwice"] = "\n".join(ht)


# ---------- write ----------
def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(SHORT["cover"]["figure"])} | {pascal(c["figure"]) for c in SHORT["cards"] if "figure" in c}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f_:
        f_.write(body.strip() + "\n")

# the code cards must match the tested file line for line
for func, lines in CODE_SHOWN.items():
    block = SRC[SRC.index(f"def {func}("):].split("\n\n\n")[0]
    assert [l for l in block.split("\n") if l.strip()] == lines, func
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
