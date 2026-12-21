"""Generate the lc-longest-increasing-subsequence short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-longest-increasing-subsequence/figures.py src/components/shorts/figures/lc-longest-increasing-subsequence
Set the environment variable LIS_YAML to read a draft YAML from another path (used before the YAML goes live).
Walk timings come from public/shorts/lc-longest-increasing-subsequence/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (bisect_probes, lis_memo, lis_plain, lis_subsets, lis_table, lis_tails,  # noqa: E402
                      lis_tails_wrong, plain_calls, table_trace, tails_trace)

OUT = sys.argv[1]
SLUG = "lc-longest-increasing-subsequence"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

EX = [6, 2, 5, 1, 7, 4, 8, 3]
N = len(EX)
DP, STEPS = table_trace(EX)
assert DP == [1, 1, 2, 1, 3, 2, 4, 2]
assert lis_table(EX) == lis_tails(EX) == lis_plain(EX) == lis_memo(EX) == lis_subsets(EX) == 4
CALLS = plain_calls(EX)
assert CALLS == [4, 11, 4, 7, 2, 2, 1, 1] and sum(CALLS) == 32
TSTEPS = tails_trace(EX)
assert TSTEPS[-1][4] == [1, 3, 7, 8]
assert 2**30 - 1 == 1_073_741_823 and 30 * 29 // 2 == 435 and 2500 * 2499 // 2 == 3_123_750 and len(str(2**2500)) == 753

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("LIS_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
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
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


# ---------- helpers (from the two-pointers and knapsack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def arc(x1, x2, y, h, color=LIME, w=2.5, head=6):
    """An arc above a row from x1 to x2 (arrow at x2), peaking h px above y."""
    mx = (x1 + x2) / 2
    cy = y - 2 * h
    a = math.atan2(y - cy, x2 - mx)
    bx, by = x2 - head * math.cos(a), y - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path d="M{x1:.1f} {y:.1f} Q{mx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def coin(x, y, v, state="on", r=None, fs=None):
    r = r or {1: 13, 4: 17, 5: 19}.get(v, 16)
    fs = fs or (14 if r < 16 else 16)
    fill, ink, stroke = {"on": (LW, G, MUT), "hit": (LIME, G, G), "bad": (CORAL, INK, INK), "off": (MID, MUT, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{stroke}" stroke-width="1" opacity=".5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def coin_r(v):
    return {1: 13, 4: 17, 5: 19}.get(v, 16)


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "from", "import"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]



# ---------- the row of eight numbers ----------
CW, CG, RH = 38, 4, 34
X0 = (360 - (N * (CW + CG) - CG)) / 2


def colx(i, x0=X0):
    return x0 + i * (CW + CG)


def ccx(i, x0=X0):
    return colx(i, x0) + CW / 2


def ncell(i, y, v, state="on", cls="", d=None, fs=16, h=RH):
    return cell(colx(i), y, CW, h, v, state, fs, cls, d)


def num_row(y, states=None, cls="", d0=None, dt=0.0, vals=None, h=RH):
    vals = vals or EX
    states = states or {}
    out = []
    for i, v in enumerate(vals):
        out.append(ncell(i, y, v, states.get(i, "on"), cls, None if d0 is None else d0 + dt * i, h=h))
    return "".join(out)


def climb_arc(i, j, y, color=LIME, w=2.4, base=8, per=8):
    return arc(ccx(i) + 2, ccx(j) - 2, y, base + per * abs(j - i), color, w)


def show_list(vals):
    return ", ".join(str(v) for v in vals)


figs = {}

# ---------- Cover ----------
PICKS = [1, 2, 4, 6]
assert [EX[i] for i in PICKS] == [2, 5, 7, 8]
CY = 92
cv = [txt(180, 30, "pick in order, each one bigger", 14, MUT)]
cv.append(num_row(CY, {i: "hit" if i in PICKS else "off" for i in range(N)}))
for a, b in zip(PICKS, PICKS[1:]):
    cv.append(climb_arc(a, b, CY - 2, LIME, 2.6, 10, 8))
for k, i in enumerate(PICKS):
    cv.append(txt(ccx(i), CY + RH + 20, str(k + 1), 15, LIME, extra=' font-weight="600"'))
cv.append(f'<rect x="70" y="190" width="220" height="56" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
cv.append(bold(180, 226, "2 < 5 < 7 < 8", 20, LW, code=True))
cv.append(caption("Longest climb: 4", 0.3, y=282, fs=20))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: pick a climb ----------
C = card("Find the longest climb")
tq_row, tq_pick, tq_skip = at(C, "take a row of numbers"), at(C, "pick some of them"), at(C, "and skip the rest")
tq_big = at(C, "each pick must be bigger")
tq_p = [at(C, "two five seven and eight", k) for k in (0, 1, 2, 4)]
tq_len = at(C, "its length four", 2)
QY = 70
qs = [num_row(QY, cls="pop", d0=tq_row, dt=0.1)]
qs.append(txt(180, 36, "pick some, keep the order", 14, MUT, cls="fade", d=tq_pick))
qs.append(g("fade", tq_skip, "".join(ncell(i, QY, EX[i], "off") for i in range(N) if i not in PICKS)))
for k, i in enumerate(PICKS):
    qs.append(ncell(i, QY, EX[i], "hit", "pop", tq_p[k]))
    qs.append(txt(ccx(i), QY + RH + 20, str(k + 1), 15, LIME, extra=' font-weight="600"', cls="fade", d=tq_p[k] + 0.15))
    if k:
        qs.append(g("fade", tq_p[k] + 0.1, climb_arc(PICKS[k - 1], i, QY - 2, LIME, 2.6, 10, 8)))
qs.append(readout_box(0.3, y=156, h=96))
qs.append(swap_text(180, 190, ["", "each pick bigger than the last", "2 < 5 < 7 < 8"], [0.3, tq_big, tq_p[3] + 0.3], fs=15, fill=LW))
qs.append(g("pop", tq_len, f'<rect x="96" y="204" width="168" height="38" rx="11" fill="{LIME}"/>' + bold(180, 230, "length 4", 18, G, code=True)))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The problem: equal numbers, falling rows, far-apart picks ----------
C = card("Equal numbers do not")
te_big, te_eq, te_fall = at(C, "strictly bigger"), at(C, "four four four holds"), at(C, "five four three two")
te_far, te_len = at(C, "far apart"), at(C, "you return the length")
EW = 34


def ecell(k, y, v, state, cls="", d=None):
    return cell(14 + k * (EW + 6), y, EW, 34, v, state, 16, cls, d)


er = []
rows = [([4, 4, 4], 0, 36, te_eq, "answer 1", "="), ([5, 4, 3, 2], 0, 118, te_fall, "answer 1", ">"), ([1, 9, 2, 8, 3], None, 200, te_far, "answer 3", None)]
for vals, one, y, t, label, sign in rows:
    far = one is None
    picks = [0, 2, 4] if far else [0]
    for k, v in enumerate(vals):
        er.append(ecell(k, y, v, "hit" if k in picks else "off", "pop", t + 0.12 * k))
    if far:
        for a, b in [(0, 2), (2, 4)]:
            xa, xb = 14 + a * (EW + 6) + EW / 2, 14 + b * (EW + 6) + EW / 2
            er.append(g("fade", t + 0.8, arc(xa + 2, xb - 2, y - 2, 12, LIME, 2.4)))
    else:
        for k in range(len(vals) - 1):
            er.append(txt(14 + k * (EW + 6) + EW + 3, y + 23, sign, 15, CORAL, extra=' font-weight="600"', cls="fade", d=t + 0.5))
    er.append(bold(346, y + 23, label, 16, LIME, anchor="end", cls="fade", d=t + 0.9))
er.append(txt(16, 22, "not strictly bigger: no climb", 13, CORAL, anchor="start", cls="fade", d=te_big))
er.append(txt(16, 104, "only falling: no climb", 13, CORAL, anchor="start", cls="fade", d=te_fall - 0.2))
er.append(txt(16, 172, "far apart is fine, order kept", 13, LIME, anchor="start", cls="fade", d=te_far - 0.2))
er.append(caption("Return the length only.", te_len, y=282))
figs["EdgeRows"] = "\n".join(er)

# ---------- The rules ----------
C = card("Up to twenty five hundred")
tr_n, tr_val = at(C, "the row holds one"), at(C, "each from minus")
tr_pair, tr_sub, tr_one = at(C, "checking every pair"), at(C, "trying every subset"), at(C, "at least one")
rl = [g("up", tr_n, f'<rect x="8" y="10" width="344" height="62" rx="10" fill="{P}"/>' + bold(24, 36, "1 to 2,500 numbers", 15, LW, anchor="start", code=False))]
rl.append(bold(24, 60, "→ one number alone is a climb", 14, LIME, anchor="start", cls="fade", d=tr_one, code=False))
rl.append(g("up", tr_val, f'<rect x="8" y="80" width="344" height="62" rx="10" fill="{P}"/>' + bold(24, 106, "each from -10,000 to 10,000", 15, LW, anchor="start", code=False)
            + bold(24, 130, "→ negatives are allowed", 14, LIME, anchor="start", code=False)))
rl.append(g("up", tr_pair, f'<rect x="8" y="150" width="344" height="84" rx="10" fill="{P}"/>'
            + bold(24, 178, "every pair: about 3 million steps ✓", 15, LIME, anchor="start", code=False)))
rl.append(bold(24, 214, "every subset: far too many ✗", 15, CORAL, anchor="start", cls="fade", d=tr_sub, code=False))
rl.append(caption("Pairs are fine. Subsets are not.", tr_sub + 0.8, y=270))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: the best climb ending here ----------
C = card("What is the best climb")
tk_look, tk_before, tk_es = at(C, "look at the seven"), at(C, "a number just before"), at(C, "earlier and smaller")
tk_build = at(C, "builds on the best climb")
KY = 70
SMALL = [0, 1, 2, 3]
assert all(EX[j] < EX[4] for j in SMALL)
tk = [num_row(KY, cls="fade", d0=0.2)]
tk.append(g("pop", tk_look, ring(colx(4), KY, CW, RH, LIME) + ncell(4, KY, 7, "hit")))
tk.append(txt(ccx(4), KY + RH + 22, "ends here", 13, LIME, extra=' font-weight="600"', cls="fade", d=tk_look))
for k, j in enumerate(SMALL):
    tk.append(g("fade", tk_before + 0.1 * k, climb_arc(j, 4, KY - 4, LW, 1.8, 6, 6)))
tk.append(g("fade", tk_es, "".join(ncell(i, KY, EX[i], "off") for i in (5, 6, 7))))
for k, j in enumerate(SMALL):
    tk.append(g("pop", tk_es + 0.2 * k, ring(colx(j), KY, CW, RH, LW, 2)))
    tk.append(txt(ccx(j), KY + RH + 22, "?", 18, LIME, extra=' font-weight="600"', cls="fade", d=tk_es + 0.2 * k + 0.1))
tk.append(txt(180, KY + RH + 50, "best climb ending at each?", 13, MUT, cls="fade", d=tk_es + 0.8))
tk.append(readout_box(0.3, y=176, h=84))
tk.append(swap_text(180, 206, ["", "a climb ending at 7", "its last step: earlier and smaller"], [0.3, tk_look, tk_before], fs=15, fill=LW, code=False))
tk.append(swap_text(180, 238, ["", "best(7) = 1 + the best of those"], [0.3, tk_build], fs=15, fill=LIME))
figs["EndsHere"] = "\n".join(tk)

# ---------- The obvious way: every subset ----------
C = card("Try every way")
ts_all, ts_keep, ts_rise = at(C, "tries every subset"), at(C, "keep or skip each"), at(C, "whether the picks rise")
ts_256, ts_dbl, ts_hope = at(C, "two hundred fifty six"), at(C, "doubles that"), at(C, "no hope")
SW = 32
SX = 14


def scell(i, y, v, state, cls="", d=None):
    return cell(SX + i * (SW + 4), y, SW, 28, v, state, 15, cls, d)


SUBSETS = [([0, 2, 4, 6], False), ([1, 2, 4, 6], True), ([3, 5, 6], True), ([0, 1, 3], False)]
for idx, ok in SUBSETS:
    vals = [EX[i] for i in idx]
    assert ok == all(a < b for a, b in zip(vals, vals[1:]))
sb = [g("fade", 0.2, "".join(scell(i, 16, EX[i], "on") for i in range(N)))]
sb.append(txt(SX + 8 * (SW + 4) + 6, 36, "row", 13, MUT, anchor="start", cls="fade", d=0.2))
for k, (idx, ok) in enumerate(SUBSETS):
    y = 62 + k * 40
    t = ts_keep + 0.55 * k
    body = "".join(scell(i, y, EX[i] if i in idx else "", ("hit" if ok else "bad") if i in idx else "panel", "") for i in range(N))
    sb.append(g("up", t, body))
    mark, col = ("✓", LIME) if ok else ("✗", CORAL)
    sb.append(bold(SX + 8 * (SW + 4) + 22, y + 21, mark, 18, col, cls="pop", d=max(t + 0.3, ts_rise if k == 0 else t + 0.3), code=False))
sb.append(readout_box(0.3, y=224, h=66))
sb.append(swap_text(180, 250, ["", "8 numbers: 256 subsets", "each new number doubles it"], [0.3, ts_256, ts_dbl], fs=15, fill=LW, code=False))
sb.append(swap_text(180, 276, ["", "2,500 numbers: no hope"], [0.3, ts_hope], fs=15, fill=CORAL, code=False))
figs["Subsets"] = "\n".join(sb)

# ---------- The obvious way: ask each number ----------
C = card("Ask each number")
tp_root, tp_kids, tp_fan = at(C, "for the eight"), at(C, "every earlier smaller"), at(C, "each of those asks")
tp_best, tp_plus, tp_all = at(C, "take the best answer"), at(C, "plus one"), at(C, "do this for every")
tp_big = at(C, "keep the largest")
KX = [36 + 56 * k for k in range(6)]
reads8 = STEPS[6][1]
assert [(j, v, d) for j, v, d in reads8] == [(0, 6, 1), (1, 2, 1), (2, 5, 2), (3, 1, 1), (4, 7, 3), (5, 4, 2)]
pr = [g("pop", 0.3, f'<circle cx="180" cy="34" r="20" fill="{LW}"/>' + bold(180, 41, "8", 20, G, code=True))]
for k, (j, v, d) in enumerate(reads8):
    x = KX[k]
    pr.append(g("fade", tp_kids + 0.12 * k, arrow(180 + (x - 180) * 0.12, 54, x + (180 - x) * 0.1, 92, LW, 2.0, 6)))
    pr.append(g("pop", tp_kids + 0.12 * k + 0.1, f'<circle cx="{x}" cy="112" r="17" fill="{LW}"/>' + bold(x, 118, str(v), 17, G, code=True)))
    fan = "".join(f'<line x1="{x}" y1="130" x2="{x + dx}" y2="150" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>' for dx in (-12, 0, 12))
    pr.append(g("fade", tp_fan + 0.12 * k, fan))
    pr.append(bold(x, 176, str(d), 17, LIME if d == 3 else LW, cls="fade", d=tp_fan + 0.12 * k + 0.4, code=True))
pr.append(txt(180, 198, "their best climbs", 13, MUT, cls="fade", d=tp_fan))
pr.append(g("pop", tp_best, f'<circle cx="{KX[4]}" cy="112" r="22" fill="none" stroke="{LIME}" stroke-width="3"/>'))
pr.append(readout_box(0.4, y=208, h=66))
pr.append(swap_text(180, 233, ["", "best(8) = 1 + max(1, 1, 2, 1, 3, 2)", "best(8) = 1 + 3 = 4"], [0.4, tp_best, tp_plus], fs=14, final_fill=LIME))
pr.append(swap_text(180, 259, ["", "do it for every number, keep the largest"], [0.4, tp_all], fs=13, fill=MUT, code=False))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same numbers asked again ----------
C = card("The same numbers are asked")
tc_7, tc_5, tc_4 = at(C, "the seven asks about"), at(C, "the five asks about"), at(C, "and so does the four")
tc_2, tc_32, tc_30 = at(C, "the two is asked"), at(C, "eight numbers make"), at(C, "thirty rising numbers")
BY = 204
BH = 13
cc = [txt(180, 24, "times each number is asked", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      num_row(BY + 6, cls="fade", d0=0.2)]
cc.append(f'<line x1="10" y1="{BY + 2}" x2="350" y2="{BY + 2}" stroke="{MID}" stroke-width="2"/>')
cc.append(flash(ring(colx(4), BY + 6, CW, RH, LIME) + "".join(ring(colx(j), BY + 6, CW, RH, LW, 2) for j in range(4)), tc_7, tc_5 - 0.05))
cc.append(flash(ring(colx(2), BY + 6, CW, RH, LIME) + ring(colx(1), BY + 6, CW, RH, CORAL), tc_5, tc_4 - 0.05))
cc.append(flash(ring(colx(5), BY + 6, CW, RH, LIME) + ring(colx(1), BY + 6, CW, RH, CORAL), tc_4, tc_2 - 0.05))
for i, c in enumerate(CALLS):
    t = tc_2 if i == 1 else tc_2 + 0.9 + 0.1 * i
    h = c * BH
    col = CORAL if i == 1 else MUT
    cc.append(f'<rect class="up" style="--d:{t:.2f}s" x="{colx(i) + 8}" y="{BY - h}" width="22" height="{h}" rx="3" fill="{col}"/>')
    cc.append(bold(ccx(i), BY - h - 6, str(c), 14, CORAL if i == 1 else LW, cls="fade", d=t + 0.2, code=True))
cc.append(swap_text(180, 286, ["", "8 numbers: 32 calls", "30 rising numbers: 1,073,741,823 calls"], [0.3, tc_32, tc_30], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["CallCounts"] = "\n".join(cc)

# ---------- The key idea: answer each number once ----------
C = card("Answer each number once")
tk_once, tk_write, tk_dp = at(C, "answer each one once"), at(C, "write it down"), at(C, "dynamic programming pattern")
tk_q, tk_cells = at(C, "the question is"), at(C, "one cell for each")
SY, DY = 26, 84
sv = [txt(16, SY - 8, "numbers", 13, MUT, anchor="start", cls="fade", d=0.2), num_row(SY, cls="fade", d0=0.2)]
sv.append(txt(180, DY + RH + 16, "best climb ending at each number", 13, MUT, cls="fade", d=tk_once))
sv += [g("fade", tk_once + 0.05 * i, ncell(i, DY, "", "panel")) for i in range(N)]
sv += [g("fade", tk_write + 0.04 * i, f'<line x1="{ccx(i):g}" y1="{SY + RH + 2}" x2="{ccx(i):g}" y2="{DY - 2}" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>') for i in range(N)]
sv.append(g("pop", tk_cells, "".join(ring(colx(i), DY, CW, RH, LIME, 2) for i in range(N))))
sv.append(g("up", tk_dp, f'<rect x="8" y="150" width="344" height="112" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(24, 176, "dynamic programming, Part 24", 15, LIME, anchor="start", code=False)))
sv.append(bold(24, 204, "state: best climb ending at a number", 13, LW, anchor="start", cls="fade", d=tk_q, code=False))
sv.append(bold(24, 226, "choice: stand on a smaller, earlier one", 13, LW, anchor="start", cls="fade", d=tk_q + 1.6, code=False))
sv.append(bold(24, 248, "order: left to right, one cell each", 13, LW, anchor="start", cls="fade", d=tk_cells, code=False))
sv.append(caption("Solve once. Look it up after.", tk_cells + 1.2, y=286))
figs["SaveIt"] = "\n".join(sv)

# ---------- Why it works: stand on the best earlier climb ----------
C = card("Stand on the best")
tw_stand, tw_6, tw_21 = at(C, "stand on one smaller"), at(C, "the six makes"), at(C, "the two or the one")
tw_5, tw_weak, tw_reuse = at(C, "the five makes"), at(C, "a weaker climb"), at(C, "reuse the best")
assert DP[4] == 3
STAND = [(0, tw_6), (1, tw_21), (3, tw_21 + 0.5), (2, tw_5)]


def best_chain(j):
    """The best climb ending at index j, as values (rebuilt from the trace)."""
    chain = [EX[j]]
    while STEPS[j][2] is not None:
        j = STEPS[j][2]
        chain.append(EX[j])
    return chain[::-1]


assert best_chain(2) == [2, 5] and best_chain(0) == [6] and best_chain(1) == [2] and best_chain(3) == [1]
sd = [txt(180, 22, "climbs ending at the 7", 14, MUT, extra=' font-weight="600"', cls="fade", d=tw_stand)]
for k, (j, t) in enumerate(STAND):
    y = 40 + k * 52
    chain = best_chain(j) + [7]
    best = j == 2
    body = bold(14, y + 23, f"on the {EX[j]}", 14, LIME if best else MUT, anchor="start", code=False)
    for m, v in enumerate(chain):
        last = m == len(chain) - 1
        state = "hit" if (best or last) else "on"
        body += cell(86 + m * 40, y, 34, 34, v, state, 16)
    body += bold(346, y + 23, f"= {len(chain)}", 17, LIME if best else LW, anchor="end", code=True)
    sd.append(g("up", t, body))
sd.append(g("pop", tw_weak, ring(8, 40 + 3 * 52, 344, 34, LIME, 2.5)))
sd.append(caption("Reuse the best earlier climb.", tw_reuse, y=282))
figs["StandOn"] = "\n".join(sd)

# ---------- The walk: fill the row ----------
C = card("Fill the row, one")
t_in = {0: at(C, "the six and the two"),
        2: at(C, "the five reads the two"), 3: at(C, "the one holds one"),
        4: at(C, "the seven reads four numbers"), 5: at(C, "the four reads the two and the one"),
        6: at(C, "the eight reads six numbers"), 7: at(C, "the three reads the two and the one")}
t_val = {0: at(C, "so each holds one", 1), 2: at(C, "so it holds two", 2), 3: at(C, "the one holds one", 2),
         4: at(C, "so it holds three", 2), 5: at(C, "and the one so two", 3, 1), 6: at(C, "so four"),
         7: at(C, "and the one so two", 3, 2)}
t_in[1] = t_val[0] + 0.15
t_val[1] = max(t_in[1] + 0.4, at(C, "so each holds one", 3))
for i in range(7):
    assert t_in[i + 1] > t_val[i] + 0.05, (i, t_in[i + 1], t_val[i])
    assert t_val[i] >= t_in[i] - 0.01
TNY, TDY = 34, 112
tw = [txt(16, TNY - 10, "numbers", 13, MUT, anchor="start", cls="fade", d=0.1), num_row(TNY, cls="fade", d0=0.1)]
tw += [cell(colx(i), TDY, CW, RH, "", "panel", 16) for i in range(N)]
tw.append(txt(180, TDY + RH + 18, "best climb ending at each number", 13, MUT, cls="fade", d=0.2))
tw.append(readout_box(0.3, y=190, h=72))
l1, t1s = [""], [0.3]
l2, t2s = [""], [0.3]
for i, reads, win, v in STEPS:
    a, b = t_in[i], (t_in[i + 1] - 0.05 if i < N - 1 else None)
    body = ring(colx(i), TNY, CW, RH, LIME)
    for j, val, d in reads:
        col = LIME if j == win else MUT
        body += arc(ccx(j) + 2, ccx(i) - 2, TDY - 3, 8 + 5 * (i - j), col, 2.6 if j == win else 1.6, 5)
        body += ring(colx(j), TDY, CW, RH, col, 2.2 if j == win else 1.4)
    tw.append(flash(body, a, b))
    tw.append(ncell(i, TDY, v, "hit" if i == 6 else "on", "pop", t_val[i]))
    if reads:
        line1 = f"{EX[i]}: smaller before it: {show_list([r[1] for r in reads])}"
        line2 = f"best cell {DP[win]} (the {EX[win]}): {DP[win]} + 1 = {v}"
    else:
        line1, line2 = f"{EX[i]}: nothing smaller before it", "so it holds 1"
    l1.append(line1)
    t1s.append(a)
    l2 += ["", line2]
    t2s += [a, t_val[i]]
tw.append(swap_text(180, 218, l1, t1s, fs=14))
tw.append(swap_text(180, 244, l2, t2s, fs=14, fill=LIME))
figs["TableWalk"] = "\n".join(tw)
TABLE_END = t_val[7]

# ---------- Watch out: the biggest cell ----------
C = card("The answer is the biggest")
tb_last, tb_ans, tb_any, tb_ret = at(C, "the last cell holds"), at(C, "but the answer is"), at(C, "a climb can end"), at(C, "return the biggest")
BNY, BDY = 40, 108
bg = [num_row(BNY, cls="fade", d0=0.2), "".join(ncell(i, BDY, DP[i], "on", "fade", 0.3) for i in range(N))]
bg.append(txt(16, BNY - 12, "numbers", 13, MUT, anchor="start", cls="fade", d=0.2))
bg.append(g("pop", tb_last, ring(colx(7), BDY, CW, RH, CORAL)))
bg.append(bold(352, BDY + RH + 24, "last cell: 2", 14, CORAL, cls="fade", d=tb_last + 0.1, code=False, anchor="end"))
bg.append(g("pop", tb_ans, ring(colx(6), BDY, CW, RH, LIME) + ncell(6, BDY, 4, "hit")))
bg.append(bold(352, BDY + RH + 46, "biggest cell: 4", 14, LIME, cls="fade", d=tb_ans + 0.1, code=False, anchor="end"))
bg.append(g("fade", tb_any, "".join(ncell(i, BNY, EX[i], "hit") for i in PICKS)
            + "".join(climb_arc(a, b, BNY - 2, LIME, 2.4, 8, 6) for a, b in zip(PICKS, PICKS[1:]))))
bg.append(g("pop", tb_ret, f'<rect x="60" y="214" width="240" height="44" rx="12" fill="{LIME}"/>' + bold(180, 243, "return max(dp) = 4", 18, G, code=True)))
figs["BiggestCell"] = "\n".join(bg)

# ---------- The code: the row ----------
code_lines = source_lines("lis_table")
assert len(code_lines) == 7
cd = [code_window(code_lines, y0=8, hl=(5, 6))]
cd += [ncell(i, 210, DP[i], "hit" if i == 6 else "on", "fade", 2.2, h=30) for i in range(N)]
cd.append(txt(180, 262, "the row it builds", 13, MUT, cls="fade", d=2.2))
cd.append(caption("returns 4 for 6, 2, 5, 1, 7, 4, 8, 3", 2.4, y=286, color=MUT, fs=14))
figs["CodeTable"] = "\n".join(cd)

# ---------- The cost: the table ----------
C = card("Fast enough")
cs_a, cs_b, cs_c = at(C, "thirty rising numbers made"), at(C, "the row makes only"), at(C, "at twenty five hundred")
cs_d, cs_q = at(C, "each number rereads", 0, 2), at(C, "can the row remember")
BIG = 2**30 - 1


def bar_w(v):
    return max(3, round(328 * v / BIG))


cs = [txt(180, 26, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 58, "plain recursion, 30 rising numbers", 13, MUT, anchor="start", cls="fade", d=cs_a),
      f'<rect class="grow" style="--d:{cs_a + 0.1:.2f}s" x="16" y="66" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 110, f"{BIG:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_a + 0.9),
      txt(16, 142, "the row, 30 numbers", 13, MUT, anchor="start", cls="fade", d=cs_b),
      f'<rect class="grow" style="--d:{cs_b + 0.1:.2f}s" x="16" y="150" width="{bar_w(435)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 168, "435 checks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_b + 0.3),
      txt(16, 202, "the row, 2,500 numbers", 13, MUT, anchor="start", cls="fade", d=cs_c),
      f'<rect class="grow" style="--d:{cs_c + 0.1:.2f}s" x="16" y="210" width="{bar_w(3_123_750)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 228, "3,123,750 checks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_c + 0.3),
      txt(344, 258, "tiny bars are drawn at least 3 px wide", 12, MUT, anchor="end", cls="fade", d=cs_c + 1.0),
      caption("Can the row remember less?", cs_q, y=286)]
figs["CostTable"] = "\n".join(cs)

# ---------- A faster way: the smallest ending for each length ----------
C = card("Keep the smallest ending")
tl_len, tl_small, tl_easy = at(C, "for each length of climb"), at(C, "the smallest number a climb"), at(C, "a smaller ending is easier")
tl_row, tl_lower, tl_add = at(C, "keep these in a row"), at(C, "lowers one ending"), at(C, "adds a longer length")
PREFIX = EX[:5]


def endings_by_length(prefix):
    import itertools
    out = {}
    for mask in range(1, 1 << len(prefix)):
        pick = [prefix[i] for i in range(len(prefix)) if mask >> i & 1]
        if all(a < b for a, b in zip(pick, pick[1:])):
            out.setdefault(len(pick), set()).add(pick[-1])
    return {k: sorted(v) for k, v in out.items()}


ENDS = endings_by_length(PREFIX)
assert ENDS == {1: [1, 2, 5, 6, 7], 2: [5, 7], 3: [7]}
assert [min(ENDS[k]) for k in (1, 2, 3)] == [1, 5, 7] == TSTEPS[4][4]
se = [txt(180, 22, "after reading 6, 2, 5, 1, 7", 13, MUT, cls="fade", d=tl_len)]
for k in (1, 2, 3):
    y = 36 + (k - 1) * 56
    t = tl_len + 0.35 * (k - 1)
    body = f'<rect x="8" y="{y - 4}" width="344" height="46" rx="10" fill="{P}"/>' + bold(16, y + 22, f"length {k}", 14, LW, anchor="start", code=False)
    for m, v in enumerate(ENDS[k]):
        body += cell(92 + m * 34, y, 30, 34, v, "off", 14)
    body += arrow(262, y + 17, 292, y + 17, MUT, 2.0, 5)
    se.append(g("up", t, body))
    se.append(g("pop", tl_small + 0.3 * (k - 1), cell(298, y, 44, 34, min(ENDS[k]), "hit", 17)))
se.append(txt(320, 22, "smallest", 13, LIME, cls="fade", d=tl_small))
se.append(g("fade", tl_easy, f'<rect x="8" y="204" width="344" height="30" rx="8" fill="{P}"/>' + bold(180, 224, "a smaller ending is easier to extend", 14, LW, code=False)))
se.append(txt(16, 258, "the row:", 14, MUT, anchor="start", cls="fade", d=tl_row))
se += [g("pop", tl_row + 0.15 * k, cell(88 + k * 48, 240, 42, 28, v, "hit", 15)) for k, v in enumerate([1, 5, 7])]
se.append(caption("A new number lowers one, or adds one.", tl_add, y=290, fs=14))
figs["SmallestEndings"] = "\n".join(se)

# ---------- The walk: the row of endings ----------
C = card("Each number lowers")
tt_in = [at(C, p) for p in ["the six starts the row", "the two is smaller", "the five is bigger than all", "the one replaces the two",
                            "the seven extends the row again", "the four takes the place of the five",
                            "the eight extends it to four numbers", "the three takes the place of the four"]]
tt_val = [at(C, p, 2) for p in ["the six starts the row", "so it replaces the six", "so it extends the row", "the one replaces the two",
                                "the seven extends the row again", "the four takes the place of the five",
                                "the eight extends it to four numbers", "the three takes the place of the four"]]
tt_end = at(C, "the row holds four endings")
for k in range(7):
    assert tt_in[k + 1] > tt_val[k] + 0.05, (k, tt_in[k + 1], tt_val[k])
TNY2, TTY = 34, 128
tt = [txt(16, TNY2 - 10, "numbers", 13, MUT, anchor="start", cls="fade", d=0.1), num_row(TNY2, cls="fade", d0=0.1)]
tt.append(txt(16, TTY + RH + 16, "row of endings", 13, MUT, anchor="start", cls="fade", d=0.2))
slot_vals = {s: [] for s in range(4)}
first_t = {}
l1, t1s, l2, t2s = [""], [0.3], [""], [0.3]
for k, (x, before, idx, act, after) in enumerate(TSTEPS):
    a, b = tt_in[k], (tt_in[k + 1] - 0.05 if k < N - 1 else tt_end - 0.05)
    slot_vals[idx].append((tt_val[k], x))
    if act == "append":
        first_t[idx] = tt_val[k]
    body = ring(colx(k), TNY2, CW, RH, LIME) + arrow(ccx(k), TNY2 + RH + 6, ccx(idx), TTY - 4, LIME, 2.2, 6)
    tt.append(flash(body, a, b))
    tt.append(g("fade", tt_val[k], ring(colx(idx), TTY, CW, RH, LIME, 2.5)) if False else flash(ring(colx(idx), TTY, CW, RH, LIME, 2.5), tt_val[k], tt_val[k] + 1.0))
    if not before:
        line1 = f"{x}: the row is empty, so add it"
    elif act == "append":
        line1 = f"{x}: bigger than every ending, so add it"
    else:
        line1 = f"{x}: first ending not smaller is {before[idx]}, replace it"
    l1.append(line1)
    t1s.append(a)
    l2 += ["", f"row: {show_list(after)}"]
    t2s += [a, tt_val[k]]
for s in range(4):
    tt.append(g("pop", first_t[s], cell(colx(s), TTY, CW, RH, "", "on")))
    vals = [v for _, v in slot_vals[s]]
    times = [t for t, _ in slot_vals[s]]
    tt.append(swap_text(ccx(s), TTY + RH / 2 + 6, [str(v) for v in vals], times, fs=16, fill=G, final_fill=G))
tt.append(readout_box(0.3, y=190, h=70))
tt.append(swap_text(180, 218, l1, t1s, fs=14))
tt.append(swap_text(180, 244, l2, t2s, fs=14, fill=LIME))
tt.append(g("pop", tt_end, f'<rect x="96" y="268" width="168" height="26" rx="8" fill="{LIME}"/>' + bold(180, 287, "answer: length 4", 15, G, code=True)))
figs["TailsWalk"] = "\n".join(tt)

# ---------- The halving search ----------
C = card("Halving finds the place")
th_order, th_place, th_mid = at(C, "always in order"), at(C, "to place the four"), at(C, "check the middle")
th_nb, th_left, th_small = at(C, "the four is not bigger"), at(C, "so look left"), at(C, "the one is smaller")
th_take, th_bs, th_12 = at(C, "takes the place of the five"), at(C, "this is modified binary search"), at(C, "twelve looks cover")
assert bisect_probes([1, 5, 7], 4) == ([1, 0], 1)
HX = [30, 148, 266]
HY, HW, HH = 98, 64, 44
hv = []
for s, v in enumerate([1, 5, 7]):
    hv.append(g("fade", 0.2, cell(HX[s], HY, HW, HH, v, "on", 20)))
    hv.append(txt(HX[s] + HW / 2, HY + HH + 18, f"slot {s}", 13, MUT, cls="fade", d=0.2))
hv.append(g("fade", th_order, arrow(HX[0] + 8, HY - 34, HX[2] + HW - 8, HY - 34, MUT, 2.0, 6) + txt(180, HY - 42, "in order, small to big", 13, MUT)))
hv.append(g("pop", th_place, f'<rect x="132" y="8" width="96" height="34" rx="10" fill="{LIME}"/>' + bold(180, 31, "place 4", 16, G, code=True)))
hv.append(flash(ring(HX[1], HY, HW, HH, LIME) + arrow(HX[1] + HW / 2, 70, HX[1] + HW / 2, HY - 6, LIME, 2.2, 6), th_mid, th_small - 0.05))
hv.append(flash(ring(HX[0], HY, HW, HH, LIME) + arrow(HX[0] + HW / 2, 70, HX[0] + HW / 2, HY - 6, LIME, 2.2, 6), th_small, th_take - 0.05))
hv.append(g("fade", th_left, cell(HX[2], HY, HW, HH, 7, "off", 20)))
hv.append(g("fade", th_small + 0.4, cell(HX[0], HY, HW, HH, 1, "off", 20)))
hv.append(g("out", th_take, g("fade", 0.2, cell(HX[1], HY, HW, HH, 5, "on", 20))))
hv.append(g("pop", th_take + 0.1, cell(HX[1], HY, HW, HH, 4, "hit", 20) + ring(HX[1], HY, HW, HH, LIME)))
hv.append(readout_box(0.3, y=178, h=64))
hv.append(swap_text(180, 206, ["", "5 is not smaller than 4: look left", "1 is smaller than 4: look right", "the 4 takes the place of the 5"],
                    [0.3, th_nb, th_small, th_take], fs=14, fill=LW, code=False))
hv.append(swap_text(180, 230, ["", "2 looks for 3 endings"], [0.3, th_take + 0.6], fs=13, fill=MUT, code=False))
hv.append(g("up", th_bs, f'<rect x="40" y="252" width="280" height="30" rx="9" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + bold(180, 272, "binary search, Part 12", 14, LIME, code=False)))
hv.append(caption("At most 12 looks for 2,500 numbers.", th_12, y=294, fs=13))
figs["Halving"] = "\n".join(hv)

# ---------- The code: the row of endings ----------
tails_code = [(0, colour_line("from bisect import bisect_left"))] + source_lines("lis_tails")
assert "from bisect import bisect_left" in SRC.split("\n")
CODE_SHOWN.append("from bisect import bisect_left")
assert len(tails_code) == 10
figs["CodeTails"] = code_window(tails_code, y0=8, hl=(4,)) + "\n" + caption("lis_tails([6, 2, 5, 1, 7, 4, 8, 3]) is 4", 2.4, y=288, color=MUT, fs=14)

# ---------- Watch out: equal numbers, and the row is not a climb ----------
C = card("Equal numbers replace")
tx_s, tx_eq = at(C, "search for the first ending"), at(C, "so an equal number")
tx_444, tx_past, tx_three = at(C, "with four four four"), at(C, "searching past equals"), at(C, "give three")
tx_wrong, tx_not = at(C, "which is wrong"), at(C, "the final row is not")
tx_1378, tx_after, tx_len = at(C, "one three seven eight"), at(C, "the three after the eight"), at(C, "only its length")
assert lis_tails([4, 4, 4]) == 1 and lis_tails_wrong([4, 4, 4]) == 3
wo = [txt(16, 20, "first ending not smaller: an equal one replaces it", 13, LIME, anchor="start", cls="fade", d=tx_s)]
wo.append(g("pop", tx_eq, cell(16, 30, 44, 34, 4, "hit", 17)))
wo.append(bold(76, 54, "row stays 4: length 1 ✓", 15, LIME, anchor="start", cls="fade", d=tx_444, code=False))
wo.append(txt(16, 92, "search past equals: an equal one extends it", 13, CORAL, anchor="start", cls="fade", d=tx_past))
for k in range(3):
    wo.append(g("pop", tx_past + 0.4 * k + 0.3, cell(16 + k * 50, 102, 44, 34, 4, "bad", 17)))
wo.append(bold(176, 126, "4, 4, 4: length 3 ✗", 15, CORAL, anchor="start", cls="fade", d=tx_wrong, code=False))
wo.append(f'<line class="fade" style="--d:{tx_not - 0.2:.2f}s" x1="14" y1="152" x2="346" y2="152" stroke="{MID}" stroke-width="2"/>')
wo.append(txt(16, 176, "the final row", 13, MUT, anchor="start", cls="fade", d=tx_not))
for k, v in enumerate([1, 3, 7, 8]):
    wo.append(g("pop", tx_1378 + 0.2 * k, cell(16 + k * 50, 186, 44, 34, v, "on", 17)))
wo.append(txt(16, 246, "in the input, 3 came after 8", 13, MUT, anchor="start", cls="fade", d=tx_after - 0.4))
wo.append(g("pop", tx_after, cell(16, 256, 40, 28, 8, "on", 15) + arrow(60, 270, 96, 270, CORAL, 2.4, 6) + cell(100, 256, 40, 28, 3, "bad", 15)))
wo.append(bold(346, 276, "not a climb", 15, CORAL, anchor="end", cls="fade", d=tx_after + 0.3, code=False))
wo.append(bold(346, 204, "length 4 ✓", 15, LIME, anchor="end", cls="fade", d=tx_len, code=False))
figs["WatchOut"] = "\n".join(wo)

# ---------- The cost: final ----------
C = card("From three million")
tf_a, tf_b, tf_c = at(C, "the table makes about"), at(C, "the row makes one search"), at(C, "about thirty thousand")
tf_d, tf_e = at(C, "trying every subset"), at(C, "too big to draw")
TABLE = 3_123_750
ROW = 2500 * 12
cf = [txt(180, 26, "2,500 numbers, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 58, "the table", 13, MUT, anchor="start", cls="fade", d=tf_a),
      f'<rect class="grow" style="--d:{tf_a + 0.1:.2f}s" x="16" y="66" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 110, f"{TABLE:,} checks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=tf_a + 0.9),
      txt(16, 142, "the row of endings", 13, MUT, anchor="start", cls="fade", d=tf_b),
      f'<rect class="grow" style="--d:{tf_b + 0.1:.2f}s" x="16" y="150" width="{max(3, round(328 * ROW / TABLE))}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(30, 168, f"{ROW:,} looks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=tf_c),
      txt(16, 206, "every subset", 13, MUT, anchor="start", cls="fade", d=tf_d),
      f'<rect class="grow" style="--d:{tf_d + 0.1:.2f}s" x="16" y="214" width="300" height="24" rx="5" fill="{CORAL}"/>',
      g("fade", tf_d + 0.9, f'<path d="M316 210 L330 220 L322 226 L334 232 L326 242 L316 242 Z" fill="{G}"/>'),
      txt(344, 258, "a number with 753 digits", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=tf_d + 0.9),
      caption("Too big to draw.", tf_e, y=288)]
figs["CostFinal"] = "\n".join(cf)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; table walk ends", round(TABLE_END, 2))
