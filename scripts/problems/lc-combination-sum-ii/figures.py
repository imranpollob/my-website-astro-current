"""Generate the lc-combination-sum-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-combination-sum-ii/figures.py src/components/shorts/figures/lc-combination-sum-ii
Walk timings come from public/shorts/lc-combination-sum-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (calls, combination_sum2, combination_sum2_every_choice, combination_sum2_forward,  # noqa: E402
                      combination_sum2_skip_past_zero, groups_up_to, trace)

OUT = sys.argv[1]
SLUG = "lc-combination-sum-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS, TARGET = [3, 1, 5, 3, 4], 7
SNUMS = sorted(NUMS)
assert SNUMS == [1, 3, 3, 4, 5]
assert combination_sum2(NUMS, TARGET) == combination_sum2_forward(NUMS, TARGET) == [[1, 3, 3], [3, 4]]
assert combination_sum2_every_choice(NUMS, TARGET) == [[1, 3, 3], [3, 4]]
assert combination_sum2_skip_past_zero(NUMS, TARGET) == [[3, 4]]
ONES, ONES_T = [1] * 10, 5
N_CHOICE, N_FWD, N_SKIP = (calls(ONES, ONES_T, r) for r in ("choice", "forward", "skip"))
assert (N_CHOICE, N_FWD, N_SKIP) == (2047, 638, 6)
BOUND = groups_up_to(30)
assert BOUND == 28_629
assert calls(NUMS, TARGET, "skip") == 11
EV = trace(NUMS, TARGET)


# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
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


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def chip(cx, y, v, state="on", w=40, h=36, fs=18, cls="", d=None):
    return cell(cx - w / 2, y, w, h, v, state, fs, cls, d)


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


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls); a negative t_in means already there. Gone at t_out (negative: not drawn)."""
    if t_out is not None and t_out < 0:
        return ""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)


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


def swap_list(x, y, items, fs=15, anchor="middle"):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'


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


def panel(x, y, w, h, stroke=None, fill=P, rx=10, cls="", d=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'
    return g(cls, d, r) if cls else r


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "break"}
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


figs = {}
CX = [60, 120, 180, 240, 300]   # the five places in a full row


def nchip(k, y, v, state="on", cls="", d=None, w=44, h=40, fs=20):
    return chip(CX[k], y, v, state, w=w, h=h, fs=fs, cls=cls, d=d)


def mini(x, y, mask, cls="", d=None, w=26, h=26, step=30, fs=14):
    """The list as five small cells, with the taken places lit."""
    body = "".join(cell(x + step * k, y, w, h, v, "hit" if k in mask else "off", fs) for k, v in enumerate(NUMS))
    return g(cls, d, body) if cls else body


# ---------- Cover ----------
cv = [txt(180, 26, "each place used once", 13, MUT)]
for k, v in enumerate(NUMS):
    cv.append(nchip(k, 36, v))
cv.append(panel(110, 94, 140, 40, LIME, rx=12))
cv.append(bold(180, 121, "target 7", 18, LW))
for r, grp in enumerate([(1, 3, 3), (3, 4)]):
    y = 152 + 50 * r
    for k, v in enumerate(grp):
        cv.append(chip(104 + 40 * k, y, v, "hit", w=34, h=34, fs=17))
    cv.append(bold(228, y + 24, "= 7", 17, LW, anchor="start"))
cv.append(caption("Two groups, each listed once", 0.3, y=276, fs=17))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: pick numbers that make seven ----------
C = card("Pick numbers that add")
tc = [at(C, "three one five three and four", w) for w in (0, 1, 2, 3, 5)]
t_pill = at(C, "so they add up to seven")
t_a = [at(C, "three and four work", w) for w in (0, 2)]
t_aok = at(C, "three and four work", 3)
t_b = [at(C, "do one three and three", w) for w in (1, 2, 4)]
q = [txt(16, 22, "the list", 13, MUT, anchor="start", cls="fade", d=0.1)]
for k, v in enumerate(NUMS):
    q.append(nchip(k, 34, v, cls="pop", d=tc[k]))
# rings on the places each answer uses
for places, ts, out in (((0, 4), t_a, t_b[0] - 0.2), ((1, 0, 3), t_b, None)):
    for k, t in zip(places, ts):
        q.append(life(ring(CX[k] - 22, 34, 44, 40, LIME, 3), t, out, cls="pop"))
q.append(g("pop", t_pill, panel(110, 96, 140, 36, LIME, rx=12) + bold(180, 120, "target 7", 17, LW)))
for r, (grp, ts, tok) in enumerate([((3, 4), t_a, t_aok), ((1, 3, 3), t_b, t_b[2] + 0.5)]):
    y = 154 + 56 * r
    q.append(panel(12, y - 4, 336, 46, None, P, rx=10, cls="fade", d=ts[0] - 0.1))
    run, vals = 0, []
    for k, v in enumerate(grp):
        q.append(chip(48 + 46 * k, y, v, "hit", w=40, h=38, fs=19, cls="pop", d=ts[k]))
        run += v
        vals.append(str(run))
    q.append(swap_text(262, y + 27, vals, ts, fs=19, fill=LW, final_fill=LIME))
    q.append(g("pop", tok, bold(318, y + 28, "✓", 20, LIME)))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: once each place, once each group ----------
C = card("Use each place once")
o_once = at(C, "used only once")
o_two = at(C, "there are two threes")
o_both = at(C, "may hold both")
o_but = at(C, "three and four can")
o_either = at(C, "either three")
o_list = at(C, "list that group")
o = []
for k, v in enumerate(NUMS):
    o.append(nchip(k, 14, v))
    o.append(txt(CX[k], 72, "once", 12, MUT, cls="fade", d=o_once + 0.12 * k))
for k in (0, 3):
    o.append(g("pop", o_two, ring(CX[k] - 22, 14, 44, 40, LIME, 3)))
o.append(g("up", o_both, panel(60, 84, 240, 40, LIME, rx=12) + bold(180, 110, "1 + 3 + 3 uses both 3s ✓", 15, LW)))
for r, (mask, label, t) in enumerate([((0, 4), "left 3 and 4", o_but), ((3, 4), "right 3 and 4", o_either)]):
    y = 138 + 38 * r
    o.append(g("fade", t, mini(16, y, mask) + txt(174, y + 18, label, 13, LW, anchor="start")))
o.append(g("pop", o_list, panel(60, 226, 240, 48, None, LIME, rx=12) + bold(180, 256, "3 + 4, listed once", 17, G)))
figs["OnceEach"] = "\n".join(o)

# ---------- The rules ----------
C = card("All positive")
r_100 = at(C, "up to one hundred numbers")
r_50 = at(C, "from one to fifty")
r_30 = at(C, "target is at most thirty")
r_hold = at(C, "so a group holds")
r_past = at(C, "goes past the target")
r_more = at(C, "adding more never")
r = []
for k, (msg, t) in enumerate([("up to 100 numbers", r_100), ("each from 1 to 50", r_50), ("target at most 30", r_30), ("a group: at most 30 numbers", r_hold)]):
    y = 8 + 36 * k
    r.append(g("up", t, panel(16, y, 328, 30, None, P, rx=8) + bold(36, y + 21, "✓", 15, LIME, anchor="start") + bold(64, y + 21, msg, 15, LW, anchor="start")))
# a running sum against a target of seven, 26px per unit
r.append(txt(16, 176, "say the target is 7", 13, MUT, anchor="start", cls="fade", d=r_past - 0.6))
r.append(f'<rect class="fade" style="--d:{r_past - 0.6:.2f}s" x="16" y="188" width="328" height="34" rx="6" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
r.append(g("fade", r_past - 0.5, line(198, 180, 198, 232, LIME, 3) + bold(198, 248, "7", 15, LIME)))
r.append(f'<rect class="grow" style="--d:{r_past - 0.3:.2f}s" x="18" y="190" width="76" height="30" rx="4" fill="{LIME}"/>')
r.append(bold(56, 211, "3", 15, G, cls="fade", d=r_past, code=True))
r.append(f'<rect class="grow" style="--d:{r_past + 0.1:.2f}s" x="96" y="190" width="128" height="30" rx="4" fill="{CORAL}"/>')
r.append(bold(160, 211, "+5 = 8", 15, INK, cls="fade", d=r_past + 0.4, code=True))
r.append(f'<rect class="grow" style="--d:{r_more + 0.2:.2f}s" x="226" y="190" width="102" height="30" rx="4" fill="{CORAL}"/>')
r.append(bold(277, 211, "+4 = 12", 15, INK, cls="fade", d=r_more + 0.6, code=True))
r.append(caption("Past the target? Stop there.", r_more + 1.4, y=282))
figs["Rules"] = "\n".join(r)

# ---------- Think first: two picks ----------
C = card("Can two different picks")
p_left = at(C, "the three on the left")
p_add1 = at(C, "and add four")
p_other = at(C, "the other three")
p_add2 = at(C, "and add four", 2, 2)
p_diff = at(C, "different places")
p_write = at(C, "write both picks")
p_tell = at(C, "can you tell")
tp = []
for k, v in enumerate(NUMS):
    tp.append(nchip(k, 34, v))
tp.append(life(ring(CX[0] - 22, 34, 44, 40, LIME, 3) + bold(CX[0], 22, "pick 1", 13, LIME), p_left, None, "pop"))
tp.append(life(ring(CX[4] - 22, 34, 44, 40, LIME, 3), p_add1, p_other - 0.2, "pop"))
tp.append(g("pop", p_other, ring(CX[3] - 22, 34, 44, 40, CORAL, 3) + bold(CX[3], 22, "pick 2", 13, CORAL)))
tp.append(g("pop", p_add2, ring(CX[4] - 22, 34, 44, 40, LW, 3)))
tp.append(bold(180, 106, "different places", 15, LW, cls="fade", d=p_diff))
for k in range(2):
    x = 30 + 170 * k
    tp.append(g("drop", p_write + 0.3 * k, f'<rect x="{x}" y="124" width="130" height="84" rx="8" fill="#fff"/>'
                + txt(x + 65, 148, f"pick {k + 1}", 13, G) + bold(x + 65, 188, "3 + 4", 24, G, code=True)))
tp.append(g("pop", p_tell, bold(180, 256, "can you tell them apart?", 18, LIME)))
figs["TwinPicks"] = "\n".join(tp)

# ---------- Think first: side by side ----------
C = card("What if equal numbers")
s_order = at(C, "put the numbers in order")
s_touch = at(C, "now touch")
s_first = at(C, "tried the first three")
s_second = at(C, "stand at the second")
s_check = at(C, "what could you check")
ORDER = [1, 0, 3, 4, 2]   # ORDER[k] is the old place of the number now at place k
assert [NUMS[i] for i in ORDER] == SNUMS
sb = [txt(16, 22, "the list", 13, MUT, anchor="start", cls="out", d=s_order),
      txt(16, 22, "in order", 13, LIME, anchor="start", cls="fade", d=s_order + 0.2)]
for k, old in enumerate(ORDER):
    body = nchip(k, 56, NUMS[old])
    sb.append(f'<g class="move" style="--d:{s_order + 0.2:.2f}s;--dx:{CX[old] - CX[k]}px">{body}</g>')
sb.append(g("pop", s_touch, ring(CX[1] - 22, 56, 104, 40, LIME, 3) + bold(150, 44, "touching", 14, LIME)))
sb.append(life(arrow(CX[1], 146, CX[1], 104, LW, 3, 8) + bold(CX[1], 164, "tried", 14, LW), s_first, s_second - 0.1, "fade"))
sb.append(g("fade", s_second, arrow(CX[2], 146, CX[2], 104, CORAL, 3, 8) + bold(CX[2], 164, "you are here", 14, CORAL)))
sb.append(g("fade", s_second, bold(CX[1], 122, "✓ tried", 13, MUT)))
sb.append(g("pop", s_check, f'<path d="M180 180 Q150 212 122 180" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
            + f'<path d="M120 176 L131 184 L121 189 Z" fill="{LIME}"/>' + bold(150, 232, "?", 36, LIME)))
sb.append(caption("What can you check here?", s_check + 0.8, y=276))
figs["SideBySide"] = "\n".join(sb)

# ---------- The obvious way: take or leave ----------
C = card("Take or leave")
k_take = at(C, "take it or leave it", 0, 1)
k_five = at(C, "five numbers give")
k_32 = at(C, "thirty two ways")
k_add = at(C, "add up each one")
k_keep = at(C, "keep the ones")
tl = []
for k, v in enumerate(NUMS):
    tl.append(nchip(k, 8, v))
    tl.append(g("pop", k_take + 0.18 * k, bold(CX[k], 66, "in / out", 12, LIME)))
for k in range(5):
    tl.append(bold(CX[k], 94, "2", 20, LW, cls="pop", d=k_five + 0.2 * k, code=True))
    if k < 4:
        tl.append(bold(CX[k] + 30, 93, "×", 16, MUT, cls="fade", d=k_five + 0.2 * k + 0.1))
tl.append(bold(180, 120, "= 32 ways", 17, LIME, cls="pop", d=max(k_32, k_five + 1.1)))
for row_, (mask, ok, t) in enumerate([((1, 2), False, k_add), ((0, 1, 2), False, k_add + 0.7), ((0, 4), True, k_keep)]):
    y = 134 + 42 * row_
    total = sum(NUMS[i] for i in mask)
    assert (total == TARGET) == ok
    tl.append(panel(12, y - 5, 336, 38, LIME if ok else None, P, rx=8, cls="fade", d=t))
    tl.append(mini(20, y, mask, cls="fade", d=t))
    tl.append(bold(218, y + 19, f"sum {total}", 15, LW, cls="fade", d=t + 0.25, code=True))
    tl.append(bold(304, y + 19, "keep ✓" if ok else "drop ✗", 14, LIME if ok else CORAL, cls="pop", d=t + 0.45))
tl.append(caption("3 of the 32 are shown", k_keep + 1.0, y=282, color=MUT, fs=13))
figs["TakeLeave"] = "\n".join(tl)

# ---------- The obvious way: drop the copy ----------
C = card("The same group shows up")
d_three = at(C, "three of those ways")
d_one = at(C, "one takes")
d_another = at(C, "another takes")
d_sort = at(C, "sort each group")
d_throw = at(C, "throw away")
d_two = at(C, "two groups remain")
dc = [txt(16, 22, "three ways make 7", 13, MUT, anchor="start", cls="fade", d=d_three)]
for row_, (mask, name, t) in enumerate([((0, 4), "3 + 4", d_one), ((3, 4), "3 + 4", d_another), ((0, 1, 3), "3 + 1 + 3", d_three + 0.4)]):
    y = 36 + 46 * row_
    body = panel(12, y - 6, 336, 40, None, P, rx=8) + mini(20, y, mask)
    body += bold(266, y + 19, name, 15, LW, code=True) if row_ < 2 else ""
    if row_ == 2:
        body += f'<g class="out" style="--d:{d_sort + 0.4:.2f}s">{bold(266, y + 19, name, 15, LW, code=True)}</g>'
        body += bold(266, y + 19, "1 + 3 + 3", 15, LW, cls="fade", d=d_sort + 0.6, code=True)
    row_body = g("up", d_three + 0.2 * row_, body)
    dc.append(g("gone", d_throw + 0.3, row_body) if row_ == 1 else row_body)
dc.append(g("pop", d_throw, bold(336, 101, "✗", 20, CORAL)))
dc.append(txt(180, 196, "keep one of each", 13, MUT, cls="fade", d=d_two - 0.4))
dc.append(g("pop", d_two, panel(24, 208, 140, 44, None, LIME, rx=12) + bold(94, 237, "3 + 4", 18, G, code=True)))
dc.append(g("pop", d_two + 0.35, panel(196, 208, 140, 44, None, LIME, rx=12) + bold(266, 237, "1 + 3 + 3", 18, G, code=True)))
dc.append(caption("Correct, but built and thrown away.", d_two + 1.3, y=282, color=MUT, fs=14))
figs["DropCopy"] = "\n".join(dc)

# ---------- The cost: doubling ----------
C = card("A hundred numbers make")
h_double = at(C, "each extra number doubles")
h_100 = at(C, "with a hundred numbers")
h_more = at(C, "more than a million")
h_most = at(C, "most of them")
h_rep = at(C, "repeat a group")
db = [txt(16, 22, "numbers, and ways to pick", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k in range(5):
    n, ways = k + 1, 2 ** (k + 1)
    x, hgt = 34 + 62 * k, ways * 3.2
    t = h_double + 0.3 * k
    db.append(g("up", t, f'<rect x="{x}" y="{146 - hgt:g}" width="44" height="{hgt:g}" rx="3" fill="{LIME if n < 5 else CORAL}"/>'
                + bold(x + 22, 138 - hgt, str(ways), 14, LW, code=True)))
    db.append(txt(x + 22, 164, str(n), 13, MUT, cls="fade", d=t))
big = f"{2 ** 100:,}"
db.append(panel(8, 178, 344, 74, CORAL, P, rx=12, cls="fade", d=h_100))
db.append(txt(180, 200, "100 numbers", 13, MUT, cls="fade", d=h_100 + 0.1))
db.append(bold(180, 234, big, 13, CORAL, cls="pop", d=h_more, code=True))
db.append(bold(96, 280, "too big", 15, CORAL, cls="pop", d=h_most + 0.3))
db.append(bold(264, 280, "found already", 15, CORAL, cls="pop", d=h_rep))
figs["Doubling"] = "\n".join(db)

# ---------- The key idea: move past each pick ----------
C = card("Build a group one pick")
m_sort = at(C, "sort first")
m_pick = at(C, "pick a number")
m_after = at(C, "from the numbers after")
m_stop = at(C, "stop when one")
m_pat = at(C, "this is the backtracking")
m_cs = at(C, "in combination sum")
m_here = at(C, "here you move past")
mp = [txt(16, 20, "sorted", 13, MUT, anchor="start", cls="fade", d=m_sort)]
for k, v in enumerate(SNUMS):
    mp.append(nchip(k, 30, v, cls="pop", d=m_sort + 0.12 * k))
mp.append(g("pop", m_pick, chip(CX[1], 30, 3, "hit", w=44, h=40, fs=20)))
mp.append(g("fade", m_after, line(CX[2] - 22, 82, CX[4] + 22, 82, LIME, 5) + bold(CX[3], 102, "next pick: from here", 13, LIME)))
mp.append(g("pop", m_stop, ring(CX[4] - 22, 30, 44, 40, CORAL, 3) + bold(CX[4], 124, "5 is too big", 13, CORAL)))
mp.append(txt(16, 102, "4 left", 15, LW, anchor="start", cls="fade", d=m_pick + 0.3))
mp.append(g("pop", m_pat, panel(40, 136, 280, 60, LIME, rx=14) + bold(180, 163, "backtracking", 21, LIME)
            + bold(180, 185, "Coding Patterns, part 18", 13, LW)))
for k, (title, sub, t, col) in enumerate([("Combination Sum", "next from i", m_cs, MUT), ("here", "next from i + 1", m_here, LIME)]):
    x = 12 + 172 * k
    mp.append(g("up", t, panel(x, 212, 164, 68, LIME if k else None, P, rx=12) + txt(x + 82, 236, title, 13, col)
                + bold(x + 82, 262, sub, 15, LW, code=True)))
figs["MovePast"] = "\n".join(mp)

# ---------- One problem left: twin branches ----------
C = card("Equal numbers grow")
b_first = at(C, "start with the first three")
b_4a = at(C, "then pick four", 2, 1)
b_second = at(C, "start with the second three")
b_4b = at(C, "then pick four", 2, 2)
b_same = at(C, "same group built twice")
b_ones = at(C, "with ten ones")
b_638 = at(C, "six hundred and thirty eight")
b_one = at(C, "just one group")


def tnode(x, y, label, fill=LW, ink=G, r=14, fs=14):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


tb = [tnode(180, 26, 7)]
for x, t1, t2, name in ((92, b_first, b_4a, "first 3"), (268, b_second, b_4b, "second 3")):
    side = -1 if x < 180 else 1
    tb.append(g("fade", t1, line(180 + 12 * side, 34, x, 76, MUT, 2)))
    tb.append(g("pop", t1, tnode(x, 76, 4) + bold(x + 34 * side, 50, name, 13, LW)))
    tb.append(g("fade", t2, line(x, 90, x, 118, MUT, 2)))
    tb.append(g("pop", t2, tnode(x, 132, 0, LIME) + bold(x + 16 * side, 110, "4", 14, LW)))
    tb.append(g("pop", t2 + 0.25, bold(x, 170, "3 + 4 ✓", 15, LIME)))
tb.append(g("pop", b_same, bold(180, 170, "=", 24, CORAL) + bold(180, 192, "same group, twice", 14, CORAL)))
tb.append(panel(12, 208, 336, 72, None, P, rx=12, cls="fade", d=b_ones))
tb.append(txt(180, 230, "ten 1s, target 5", 13, MUT, cls="fade", d=b_ones + 0.1))
tb.append(bold(100, 264, f"{N_FWD} calls", 22, CORAL, cls="pop", d=b_638))
tb.append(bold(264, 264, "1 group", 22, LIME, cls="pop", d=b_one))
figs["TwinBranches"] = "\n".join(tb)

# ---------- The fix: once per value at each step ----------
C = card("At each step")
f_step = at(C, "a step is one loop")
f_eq = at(C, "if a number equals")
f_skip = at(C, "skip it")
f_deep = at(C, "one step deeper")
f_ok = at(C, "still welcome")
ss = [txt(16, 20, "one step: pick the first number", 13, MUT, anchor="start", cls="fade", d=f_step)]
for k, v in enumerate(SNUMS):
    ss.append(nchip(k, 30, v, cls="pop", d=f_step + 0.18 * k))
for k in (0, 1, 3, 4):
    ss.append(g("pop", f_step + 1.1 + 0.15 * k, bold(CX[k], 92, "try", 14, LIME)))
ss.append(g("fade", f_eq, f'<path d="M{CX[2]} 100 Q150 128 {CX[1] + 4} 102" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
            + f'<path d="M{CX[1]} 98 L{CX[1] + 11} 104 L{CX[1] + 2} 111 Z" fill="{CORAL}"/>' + bold(150, 136, "same as before?", 14, CORAL)))
ss.append(g("pop", f_skip, chip(CX[2], 30, 3, "bad", w=44, h=40, fs=20) + bold(CX[2], 92, "skip", 14, CORAL)))
ss.append(line(16, 154, 344, 154, MID, 2))
ss.append(txt(16, 178, "one step deeper, after the first 3", 13, MUT, anchor="start", cls="fade", d=f_deep))
for k, v in enumerate(SNUMS):
    if k >= 2:
        ss.append(nchip(k, 190, v, cls="pop", d=f_deep + 0.15 * (k - 2)))
ss.append(g("fade", f_deep, chip(CX[0], 190, 1, "off", w=44, h=40, fs=20) + chip(CX[1], 190, 3, "panel", w=44, h=40, fs=20) + bold(CX[1], 250, "picked", 13, MUT)))
ss.append(g("pop", f_ok, chip(CX[2], 190, 3, "hit", w=44, h=40, fs=20) + bold(CX[2], 250, "try ✓", 14, LIME)))
ss.append(caption("Skip a twin only within one loop.", f_ok + 0.8, y=282))
figs["SameStep"] = "\n".join(ss)

# ---------- Why it works ----------
C = card("The second copy")
n_first = at(C, "after the first three")
n_345 = [at(C, "pick three four or five", w) for w in (1, 2, 4)]
n_second = at(C, "after the second three")
n_45 = [at(C, "only four or five", w) for w in (1, 3)]
n_all = at(C, "all the second could")
n_already = at(C, "the first already built")
n_loses = at(C, "loses nothing")
nn = [txt(16, 24, "after the first 3", 14, LW, anchor="start", cls="fade", d=n_first)]
for k, v, t in zip((2, 3, 4), (3, 4, 5), n_345):
    nn.append(nchip(k, 36, v, "hit", cls="pop", d=t))
nn.append(g("fade", n_first, chip(CX[1], 36, 3, "panel", w=44, h=40, fs=20) + txt(CX[1], 92, "picked", 12, MUT)))
second = [txt(16, 140, "after the second 3", 14, LW, anchor="start", cls="fade", d=n_second),
          g("fade", n_second, chip(CX[2], 152, 3, "panel", w=44, h=40, fs=20) + txt(CX[2], 208, "picked", 12, MUT))]
for k, v, t in zip((3, 4), (4, 5), n_45):
    second.append(nchip(k, 152, v, "on", cls="pop", d=t))
nn.append(g("gone", n_loses, "".join(second)))
nn.append(g("fade", n_all, f'<rect x="{CX[3] - 30}" y="146" width="120" height="52" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'))
nn.append(g("fade", n_already, f'<rect x="{CX[3] - 30}" y="30" width="120" height="52" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + arrow(CX[3] + 30, 142, CX[3] + 30, 88, CORAL, 3, 8)))
nn.append(bold(180, 244, "4 and 5 are both up there already", 15, LW, cls="fade", d=n_already + 0.6))
nn.append(caption("Skipping the second 3 loses nothing.", n_loses, y=278))
figs["NothingNew"] = "\n".join(nn)

# ---------- The walk ----------
# nodes are keyed by the places picked (in the sorted list)
POS = {(): (200, 36), (0,): (96, 100), (1,): (222, 100), (2,): (268, 100), (3,): (304, 100), (4,): (338, 100),
       (0, 1): (30, 148), (0, 2): (71, 148), (0, 3): (112, 148), (0, 4): (154, 148), (1, 2): (204, 148), (1, 3): (246, 148),
       (0, 1, 2): (30, 192)}
STYLE = {"on": (LW, G), "found": (LIME, G), "dead": (CORAL, INK)}


def pick_dot(x, y, v):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{P}" stroke="{MUT}" stroke-width="1.2"/>'
            f'<text x="{x:.1f}" y="{y + 4.2:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{LW}">{v}</text>')


def circ(x, y, label, state="on"):
    fill, ink = STYLE[state]
    return tnode(x, y, label, fill, ink, r=13)


def on_edge(path):
    (px, py), (x, y) = POS[path[:-1]], POS[path]
    f = 0.6 if len(path) == 1 else 0.52
    return px + (x - px) * f, py + (y - py) * f


def tree_scene(evs):
    """evs: (kind, path, rest, t); t < 0 means it already happened before this card starts."""
    place_t, rest_of, outcome, lit_out, skips = {}, {(): TARGET}, {}, {}, {}
    for kind, path, rest, t in evs:
        if kind == "place":
            place_t[path] = t
            rest_of[path] = rest
        elif kind in ("found", "dead"):
            outcome[path] = (kind, t)
        elif kind == "undo":
            lit_out[path] = t
        else:
            skips[path] = t
    out = []
    for path, t in place_t.items():
        (px, py), (x, y) = POS[path[:-1]], POS[path]
        out.append(life(line(px, py, x, y, MUT, 2), t))
        if t >= 0:
            lit = line(px, py, x, y, LIME, 4, "draw", t)
            out.append(g("out", lit_out[path], lit) if path in lit_out else lit)
    for path, t in skips.items():
        (px, py), (x, y) = POS[path[:-1]], POS[path]
        body = (line(px, py, x, y, CORAL, 2, dash="4 4")
                + f'<circle cx="{x}" cy="{y}" r="13" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
                + bold(x, y + 5.5, "✗", 15, CORAL))
        out.append(life(body, t))
        out.append(life(pick_dot(*on_edge(path), SNUMS[path[-1]]), t))
    out.append(circ(*POS[()], TARGET))
    for path, t in place_t.items():
        x, y = POS[path]
        o = outcome.get(path)
        if t < 0:
            out.append(circ(x, y, rest_of[path], o[0] if o else "on"))
            if o and o[0] == "found":
                out.append(bold(x, y + 29, "✓", 15, LIME))
        else:
            out.append(g("pop", t, circ(x, y, rest_of[path])))
            if o:
                out.append(g("fade", o[1], circ(x, y, rest_of[path], o[0])))
                if o[0] == "found":
                    out.append(g("pop", o[1], bold(x, y + 29, "✓", 15, LIME)))
        out.append(life(pick_dot(*on_edge(path), SNUMS[path[-1]]), t))
    return out


def thin(ms, gap=0.7):
    """Drop the less important of two messages that come closer than gap."""
    ms = [m[:] for m in ms]
    while True:
        close = [k for k in range(len(ms) - 1) if ms[k + 1][0] - ms[k][0] < gap]
        if not close:
            return [tuple(m[:3]) for m in ms]
        k = close[0]
        drop = k if ms[k][3] < ms[k + 1][3] else k + 1
        del ms[drop]


def walk_card(card_evs, times, static_evs=(), cap=None, cap_t=None):
    evs = [(k, p, r, -1) for k, p, r in static_evs] + [(k, p, r, t) for (k, p, r), t in zip(card_evs, times)]
    body = tree_scene(evs)
    msgs = []
    for (kind, path, rest), t in zip(card_evs, times):
        expr = " + ".join(str(SNUMS[i]) for i in path)
        if kind == "place":
            msgs.append([t, f"pick {SNUMS[path[-1]]}: {rest} left", LW, 1])
        elif kind == "found":
            msgs.append([t, f"0 left: a group, {expr}", LIME, 3])
        elif kind == "dead":
            msgs.append([t, f"{rest} left, nothing fits", CORAL, 2])
        elif kind == "skip":
            msgs.append([t, f"skip the second {SNUMS[path[-1]]}", CORAL, 3])
        else:
            msgs.append([t, "undo", MUT, 0])
    body.append(txt(10, 16, "circle: still to find", 12, MUT, anchor="start"))
    body.append(txt(10, 32, "dot: number picked", 12, MUT, anchor="start"))
    body.append(txt(350, 16, "✗: skipped", 12, MUT, anchor="end"))
    body.append(panel(8, 228, 344, 36, None, P, rx=10))
    body.append(swap_list(180, 251, thin(msgs), fs=15))
    if cap:
        body.append(caption(cap, cap_t, y=286))
    return "\n".join(body)


def event_times(c, mapping, evs):
    """mapping: (kind, path) -> (phrase, word); events without a phrase follow the one before."""
    ts = []
    for kind, path, rest in evs:
        key = (kind, path)
        ts.append(at(c, mapping[key][0], mapping[key][1]) if key in mapping else None)
    for k in range(len(ts)):
        if ts[k] is None:
            prev = max((t for t in ts[:k] if t is not None), default=0.3)
            ts[k] = prev + 0.3
    return increasing(ts, 0.2)


CUT = EV.index(("undo", (0,), 6))
EV_A, EV_B = EV[:CUT], EV[CUT:]
C = card("Start with one")
MAP_A = {("place", (0,)): ("six is left", 0), ("place", (0, 1)): ("and three is left", 1),
         ("place", (0, 1, 2)): ("zero is left", 0), ("found", (0, 1, 2)): ("that is a group", 0),
         ("undo", (0, 1, 2)): ("undo both threes", 0), ("undo", (0, 1)): ("undo both threes", 2),
         ("skip", (0, 2)): ("second three is skipped", 0),
         ("place", (0, 3)): ("four leaves two", 0), ("dead", (0, 3)): ("four leaves two", 2),
         ("place", (0, 4)): ("five leaves one", 0), ("dead", (0, 4)): ("neither can go on", 0)}
TA = event_times(C, MAP_A, EV_A)
figs["WalkOne"] = walk_card(EV_A, TA, cap="First group: 1 + 3 + 3", cap_t=at(C, "that is a group") + 0.5)

C = card("Then three")
MAP_B = {("undo", (0,)): ("undo the one", 0), ("place", (1,)): ("four is left", 0),
         ("place", (1, 2)): ("other three leaves one", 0), ("dead", (1, 2)): ("a dead end", 0),
         ("place", (1, 3)): ("four leaves zero", 0), ("found", (1, 3)): ("second group", 0),
         ("undo", (1, 3)): ("back at the start", 0), ("undo", (1,)): ("back at the start", 2),
         ("skip", (2,)): ("second three is skipped", 0),
         ("place", (3,)): ("four alone", 0), ("dead", (3,)): ("four alone", 1),
         ("place", (4,)): ("five alone", 0), ("dead", (4,)): ("get stuck", 0)}
TB = event_times(C, MAP_B, EV_B)
figs["WalkRest"] = walk_card(EV_B, TB, static_evs=EV_A, cap="2 groups in 11 calls", cap_t=at(C, "eleven calls"))

# ---------- The code ----------


def pick_lines():
    """The inner pick function of combination_sum2, as it is in solution.py."""
    src = SRC.split("\n")
    i0 = next(i for i, l in enumerate(src) if l.startswith("def combination_sum2("))
    start = next(i for i in range(i0, len(src)) if src[i].strip().startswith("def pick("))
    body = [src[start]]
    for l in src[start + 1:]:
        if not l.strip():
            break
        body.append(l)
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip()) - 4) // 4, colour_line(l)) for l in body]


C = card("Sort, then skip")
PICK = pick_lines()
assert len(PICK) == 12, len(PICK)
c_sort = at(C, "sort first")
c_zero = at(C, "at zero")
c_big = at(C, "a number bigger")
c_twin = at(C, "a copy of the number")
c_add = at(C, "otherwise add it")
Y0, LH = 6, 19
cd = [code_window(PICK, y0=Y0, lh=LH, fs=12, d0=0.2)]


def hl(i0, i1, t, t_out=None):
    y = Y0 + 44 + i0 * LH - 14
    body = f'<rect x="14" y="{y}" width="332" height="{(i1 - i0 + 1) * LH - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(body, t, t_out)


cd.append(hl(1, 3, c_zero, c_big - 0.1))
cd.append(hl(5, 6, c_big, c_twin - 0.1))
cd.append(hl(7, 8, c_twin, c_add - 0.1))
cd.append(hl(9, 11, c_add))
cd.append(caption("nums = sorted(candidates), then pick(0, target)", c_sort, y=288, color=MUT, fs=13))
figs["Code"] = "\n".join(cd)

# ---------- Watch out ----------
C = card("Compare with the start")
w_tempt = at(C, "it is tempting")
w_equal = at(C, "equals the one before")
w_deep = at(C, "even one step deeper")
w_lost = at(C, "is lost")
w_only = at(C, "skip only after")
ws_ = []
XS = [44, 88, 132, 176, 220]


def small_row(y, third, t_third):
    out = []
    for k, v in enumerate(SNUMS):
        out.append(chip(XS[k], y, v, "hit" if k < 2 else "on", w=34, h=30, fs=16))
    out.append(g("pop", t_third, chip(XS[2], y, 3, third, w=34, h=30, fs=16)))
    return "".join(out)


for k, (cond, third, good, t0, tv, res, tres) in enumerate([
        ("i > 0", "bad", False, w_tempt, w_deep, "answers: [[3, 4]]", w_lost),
        ("i > start", "hit", True, w_only, w_only + 0.9, "answers: [[1, 3, 3], [3, 4]]", w_only + 1.6)]):
    y = 8 + 138 * k
    col = LIME if good else CORAL
    body = panel(8, y, 344, 126, col, P, rx=12)
    body += f'<text class="code" x="22" y="{y + 26}" font-size="12" font-weight="600" fill="{col}">{esc(f"if {cond} and nums[i] == nums[i - 1]:")}</text>'
    ws_.append(g("fade", t0, body))
    ws_.append(g("fade", t0, small_row(y + 40, third, tv)))
    ws_.append(txt(XS[2], y + 86, "i = 2 = start" if good else "i = 2", 12, MUT, cls="fade", d=tv))
    ws_.append(bold(296, y + 60, "✓ picked" if good else "✗ skipped", 14, col, cls="pop", d=tv + 0.2))
    ws_.append(bold(180, y + 112, res, 14, col, cls="fade", d=tres, code=True))
ws_.append(caption("Here 1 and 3 are picked, at places 0 and 1.", w_equal, y=288, color=MUT, fs=13))
figs["TooMuchSkip"] = "\n".join(ws_)

# ---------- The cost ----------
C = card("From two thousand calls")
x_ten = at(C, "take ten ones")
x_choice = at(C, "take or leave makes")
x_fwd = at(C, "moving forward makes")
x_skip = at(C, "skipping copies makes")
x_bound = at(C, "within these limits")


def bw(v):
    return max(3, round(328 * v / N_CHOICE))


cs = [txt(180, 22, "ten 1s, target 5: calls", 14, LW, extra=' font-weight="600"', cls="fade", d=x_ten)]
for k, (name, v, t, col) in enumerate([("take or leave", N_CHOICE, x_choice, CORAL), ("moving forward", N_FWD, x_fwd, LW), ("skipping copies", N_SKIP, x_skip, LIME)]):
    y = 40 + 56 * k
    cs.append(txt(16, y + 12, name, 13, LW, anchor="start", cls="fade", d=t))
    cs.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 20}" width="{bw(v)}" height="22" rx="{1.5 if v < 50 else 5}" fill="{col}"/>')
    cs.append(bold(344, y + 13, f"{v:,}", 16, col, anchor="end", cls="fade", d=t + 0.6, code=True))
cs.append(panel(8, 212, 344, 62, LIME, P, rx=12, cls="fade", d=x_bound))
cs.append(txt(180, 234, "any list within the limits, skipping copies", 13, MUT, cls="fade", d=x_bound + 0.2))
cs.append(bold(180, 262, f"at most {BOUND:,} calls", 20, LIME, cls="pop", d=x_bound + 0.8))
cs.append(caption("Tiny bar is drawn at least 3 px wide.", x_bound + 1.6, y=290, color=MUT, fs=12))
figs["Cost"] = "\n".join(cs)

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

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
for s_ in ("nums = sorted(candidates)", "pick(0, target)", "if i > 0 and nums[i] == nums[i - 1]:", "if i > start and nums[i] == nums[i - 1]:"):
    assert s_ in SRC, s_
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
