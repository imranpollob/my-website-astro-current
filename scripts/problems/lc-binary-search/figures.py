"""Generate the lc-binary-search short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-binary-search/figures.py src/components/shorts/figures/lc-binary-search
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_scan, trace_jump, trace_search  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-binary-search"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [-8, -3, 1, 6, 11, 15, 20, 27, 34, 42, 58, 71]
N = len(NUMS)
FOUND, MISSING = 27, 9
assert solution.search(NUMS, FOUND) == 7 and solution.search(NUMS, MISSING) == -1

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, occ=1, default=1.0):
    """Start time of the occ-th spoken run of phrase on the card whose narration starts with title.

    Without a manifest the default is used. With one, a missed cue fails loudly.
    """
    if not MAN:
        return default
    c = next(c for c in MAN if c["text"].startswith(title))
    toks = [norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (title, len(toks), len(c["words"]))
    p = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (title, phrase, occ, hits)
    return c["words"][hits[occ - 1]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def cell(x, y, w, h, v, state="on", fs=13, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "hid": (P, MUT)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


CW, CH, STEP = 26, 40, 28
X0 = (360 - (N * CW + (N - 1) * (STEP - CW))) / 2


def X(i):
    return X0 + i * STEP


def CX(i):
    return X(i) + CW / 2


def row(y, states=None, vals=NUMS, h=CH):
    states = states or {}
    return "".join(cell(X(i), y, CW, h, v, states.get(i, "on")) for i, v in enumerate(vals))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = (f' class="{cl}"' if cl else "") + (f' style="--d:{d:.2f}s"' if d is not None else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def idx_labels(y):
    return "".join(txt(CX(i), y, str(i), 12, MUT) for i in range(N))


def caption(text, d, y=282, color=LIME, fs=15):
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def walk(inner, hops):
    """Wrap inner (drawn at its final place) so it starts away and steps in.
    hops: (delay, dx) in time order; dx is the offset before that hop."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fills=None, code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        el = txt(x, y, v, fs, fills[k] if fills else LW, bold=True, code=code, cls="fade", d=t)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "".join(parts)


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-7 10 h14 z" fill="{color}"/>' + txt(x, y + 25, label, 13, color, bold=True))


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-7 -10 h14 z" fill="{color}"/>' + txt(x, y - 15, label, 13, color, bold=True))


def ring(i, y, h=CH, color=LIME, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<rect x="{X(i) - 3:g}" y="{y - 3:g}" width="{CW + 6}" height="{h + 6}" rx="8" fill="none" '
            f'stroke="{color}" stroke-width="2.5"{da}/>')


def bracket_under(i0, i1, y, color, d, label=""):
    x1, x2 = X(i0), X(i1) + CW
    out = (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y - 6} V{y} H{x2:g} V{y - 6}" fill="none" '
           f'stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
    if label:
        out += txt((x1 + x2) / 2, y + 17, label, 13, color, bold=True, cls="fade", d=d + 0.2)
    return out


def panel(x, y, w, h, d, stroke=None, cls="up"):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


figs = {}

# ---------- Cover (its final state is the thumbnail) ----------
figs["Cover"] = "\n".join([
    txt(180, 46, "sorted list, target 27", 15, MUT, cls="fade", d=0.1),
    g("up", 0.2, row(92, {7: "hit"})),
    g("fade", 0.5, idx_labels(150)),
    g("pop", 1.0, ptr_up(CX(7), 158, "here")),
    g("pop", 1.5, txt(180, 248, "answer: 7", 30, LIME, bold=True, code=True)),
])

# ---------- The problem ----------
T = "Find a number, and say where it is."
t_look = at(T, "Look for twenty", default=2.8)
t_sits = at(T, "It sits", default=4.6)
t_ans = at(T, "so the answer", default=7.2)
t_nine = at(T, "Now look", default=9.0)
t_no = at(T, "It is not", default=10.8)
t_minus = at(T, "minus one", default=12.5)
p = [txt(180, 24, "looking for 27", 15, LW, bold=True, cls="fade", d=t_look),
     g("up", 0.3, row(36)),
     g("fade", 0.6, idx_labels(92)),
     cell(X(7), 36, CW, CH, 27, "hit", cls="pop", d=t_sits),
     g("pop", t_sits + 0.3, ptr_up(CX(7), 98, "spot 7")),
     g("pop", t_ans, txt(180, 150, "answer: 7", 22, LIME, bold=True, code=True)),
     txt(180, 186, "looking for 9", 15, LW, bold=True, cls="fade", d=t_nine),
     g("up", t_nine, row(198))]
for i in range(N):
    p.append(cell(X(i), 198, CW, CH, NUMS[i], "off", cls="fade", d=t_no + 0.07 * i))
p.append(g("pop", t_minus, txt(180, 278, "answer: -1", 22, CORAL, bold=True, code=True)))
figs["TheProblem"] = "\n".join(p)

# ---------- The rules: the list drawn as bars ----------
T = "Up to ten thousand numbers, sorted."
t_climb = at(T, "climb", default=1.0)
t_neg = at(T, "negative", default=3.2)
t_rep = at(T, "none repeats", default=4.6)
t_up = at(T, "There can", default=6.4)
t_log = at(T, "The answer", default=9.4)
t_all = at(T, "so we cannot", default=12.0)
BASE, SC = 138, 1.45                       # baseline and pixels per unit
assert max(NUMS) * SC < 110 and -min(NUMS) * SC < 20
r = [f'<path d="M{X0 - 4:g} {BASE} H{X(N - 1) + CW + 4:g}" stroke="{MUT}" stroke-width="1.5"/>']
for i, v in enumerate(NUMS):
    h = abs(v) * SC
    y = BASE - h if v > 0 else BASE
    r.append(f'<rect class="up" style="--d:{t_climb + 0.09 * i:.2f}s" x="{X(i):g}" y="{y:g}" width="{CW}" height="{h:g}" rx="3" fill="{LIME if v > 0 else MUT}"/>')
    r.append(txt(CX(i), BASE + 34, str(v), 13, LW, code=True, bold=True, cls="fade", d=t_climb + 0.09 * i))
r.append(f'<rect class="pop" style="--d:{t_neg:.2f}s" x="{X(0) - 3:g}" y="{BASE - 3}" width="{STEP * 2 + 4}" height="44" rx="6" fill="none" stroke="{MUT}" stroke-width="2"/>')
r.append(txt(X(0), BASE - 10, "negative", 12, MUT, anchor="start", bold=True, cls="fade", d=t_neg + 0.2))
for k, (lab, d, col) in enumerate([("no repeats", t_rep, LW), ("up to 10,000 numbers", t_up, LW),
                                    ("about log n steps", t_log, LIME)]):
    y = 190 + k * 30
    r.append(g("slide2", d, f'<rect x="66" y="{y}" width="228" height="25" rx="8" fill="{P}"/>'
                + txt(180, y + 17, lab, 14, col, bold=True)))
r.append(caption("Looking at every number is too slow.", t_all, y=292, color=CORAL, fs=14))
figs["TheRules"] = "\n".join(r)

# ---------- Think first: one peek ----------
T = "If this number is too small, what else is?"
t_want = at(T, "you want", default=3.6)
t_peek = at(T, "you peek", default=5.2)
t_six = at(T, "It holds", default=6.8)
t_nomatch = at(T, "That is not", default=8.2)
t_sorted = at(T, "But the list", default=9.8)
t_think = at(T, "so think", default=11.4)
RY = 110
hidden = {i: "hid" for i in range(N)}
pk = [txt(180, 36, "looking for 27", 16, LW, bold=True, cls="fade", d=t_want),
      g("up", 0.3, row(RY, hidden, vals=["?"] * N)),
      g("pop", t_peek, ring(3, RY)),
      g("pop", t_peek + 0.1, ptr_down(CX(3), RY - 7, "peek")),
      cell(X(3), RY, CW, CH, 6, "on", cls="pop", d=t_six),
      g("fade", t_nomatch, txt(CX(3), RY + 70, "6 ≠ 27", 14, CORAL, bold=True, code=True)),
      f'<path class="draw" style="--d:{t_sorted:.2f}s" pathLength="1" d="M{X0:g} {RY + 88} H{X(N - 1) + CW:g} m-8 -6 l8 6 l-8 6" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>',
      txt(180, RY + 108, "sorted: smallest to largest", 13, LIME, cls="fade", d=t_sorted + 0.3)]
pk.append(bracket_under(0, 2, RY + CH + 8, LW, t_think, ""))
pk.append(bracket_under(4, N - 1, RY + CH + 8, LW, t_think + 0.6, ""))
pk.append(g("pop", t_think + 0.2, txt((X(0) + X(2) + CW) / 2, RY - 16, "these?", 15, LW, bold=True)))
pk.append(g("pop", t_think + 0.8, txt((X(4) + X(N - 1) + CW) / 2, RY - 16, "or these?", 15, LW, bold=True)))
pk.append(caption("Which other spots does it settle?", t_think + 1.6, y=272))
figs["PeekOnce"] = "\n".join(pk)

# ---------- The obvious way: scan ----------
T = "Check each spot from the left."
seen, ans = trace_scan(NUMS, FOUND)
assert seen == list(range(8)) and ans == 7
t_start = at(T, "Start at", default=2.0)
t_step = at(T, "so step", default=5.6)
t_keep = at(T, "Keep going", default=6.8)
t_eight = at(T, "eight looks", default=11.5)
look_t = [t_start + 0.6, t_step + 0.2] + [t_keep + 0.55 * k for k in range(6)]
assert look_t == sorted(look_t) and look_t[-1] < t_eight
RY = 78
sc = [txt(180, 34, "looking for 27", 15, LW, bold=True, cls="fade", d=0.2), row(RY), idx_labels(RY + 56)]
for i in seen[:-1]:
    sc.append(cell(X(i), RY, CW, CH, NUMS[i], "off", cls="fade", d=look_t[i + 1]))
sc.append(walk(ptr_up(CX(7), RY + 62, "look"), [(look_t[k], -STEP) for k in range(1, 8)]))
sc.append(g("up", t_start, f'<rect x="20" y="184" width="154" height="70" rx="12" fill="{P}"/>'
            f'<rect x="186" y="184" width="154" height="70" rx="12" fill="{P}"/>'))
sc.append(txt(97, 204, "this number", 13, MUT, cls="fade", d=t_start))
sc.append(txt(263, 204, "looks so far", 13, MUT, cls="fade", d=t_start))
sc.append(swap_text(97, 240, [str(NUMS[i]) for i in seen], look_t, fs=28, fills=[LW] * 7 + [LIME]))
sc.append(swap_text(263, 240, [str(i + 1) for i in seen], look_t, fs=28, fills=[LW] * 7 + [LIME]))
sc.append(cell(X(7), RY, CW, CH, 27, "hit", cls="pop", d=look_t[-1] + 0.2))
sc.append(caption("Found at spot 7, after 8 looks.", t_eight, y=282))
figs["ScanAll"] = "\n".join(sc)

# ---------- Its cost ----------
T = "Each look rules out just one spot."
t_10k = at(T, "In ten thousand", default=2.6)
t_yet = at(T, "Yet the list", default=7.0)
t_eleven = at(T, "One look", default=9.4)
t_every = at(T, "every spot", default=11.4)
RY = 52
cs = [txt(180, 24, "the scan: one look, one spot", 14, MUT, bold=True, cls="fade", d=0.1), row(RY)]
for i in seen:
    cs.append(g("pop", 0.3 + 0.16 * i, cell(X(i), RY, CW, CH, "✗" if NUMS[i] != FOUND else 27, "off" if NUMS[i] != FOUND else "hit")))
cs.append(txt(180, 120, "10,000 numbers: up to 10,000 looks", 15, CORAL, bold=True, cls="fade", d=t_10k + 0.8))
RY2 = 172
cs.append(txt(180, 156, "but the list is sorted", 14, LW, bold=True, cls="fade", d=t_yet))
cs.append(g("up", t_yet, row(RY2)))
cs.append(g("pop", t_eleven, ring(4, RY2)))
cs.append(g("pop", t_eleven + 0.2, ptr_up(CX(4), RY2 + 47, "one look")))
for i in range(4):
    cs.append(cell(X(i), RY2, CW, CH, NUMS[i], "bad", cls="pop", d=t_every + 0.12 * (3 - i)))
cs.append(cell(X(4), RY2, CW, CH, 11, "bad", cls="pop", d=t_every - 0.15))
cs.append(txt(180, 264, "11 < 27, so all five are too small", 14, LW, bold=True, code=True, cls="fade", d=t_every + 0.7))
cs.append(caption("The scan never uses this.", t_every + 1.4, y=290, color=CORAL, fs=14))
figs["ScanCost"] = "\n".join(cs)

# ---------- A better rung: jump ahead in blocks ----------
T = "Jump ahead, then walk one block."
jumps, walked, ans = trace_jump(NUMS, FOUND)
assert jumps == [2, 5, 8] and walked == [6, 7] and ans == 7
t_cut = at(T, "Cut the list", default=2.0)
t_j = [at(T, "One then", default=6.0), at(T, "then fifteen", default=6.9), at(T, "then thirty", default=8.0)]
t_big = at(T, "Thirty four is", default=9.2)
t_walk = at(T, "so walk", default=10.8)
t_w = [at(T, "Twenty then", default=12.0), at(T, "then twenty seven", default=13.0)]
t_five = at(T, "Five looks", default=14.2)
t_10k = at(T, "With ten", default=15.4)
t_two = at(T, "at most two", default=19.0)
RY = 78
jp = [txt(180, 26, "looking for 27", 15, LW, bold=True, cls="fade", d=0.2), row(RY)]
for k in range(4):
    jp.append(bracket_under(3 * k, 3 * k + 2, RY + CH + 10, MUT, t_cut + 0.25 * k))
for i in range(6):
    jp.append(cell(X(i), RY, CW, CH, NUMS[i], "off", cls="fade", d=t_j[i // 3] + 0.7))
for k, i in enumerate(jumps):
    jp.append(g("pop", t_j[k], ring(i, RY, color=CORAL if i == 8 else LIME)))
    jp.append(g("pop", t_j[k], txt(CX(i), RY - 12, f"{k + 1}", 14, LIME if i != 8 else CORAL, bold=True, code=True)))
jp.append(txt(180, RY - 34, "34 > 27: it is in this block", 14, CORAL, bold=True, cls="fade", d=t_big))
for i in range(9, 12):
    jp.append(cell(X(i), RY, CW, CH, NUMS[i], "off", cls="fade", d=t_big + 0.4))
jp.append(bracket_under(6, 8, RY + CH + 10, LIME, t_walk, "walk this block"))
for k, i in enumerate(walked):
    jp.append(g("pop", t_w[k], txt(CX(i), RY - 12, f"{k + 4}", 14, LIME, bold=True, code=True)))
jp.append(cell(X(7), RY, CW, CH, 27, "hit", cls="pop", d=t_w[1] + 0.2))
jp.append(txt(180, 176, "3 jumps + 2 steps = 5 looks", 15, LW, bold=True, code=True, cls="fade", d=t_five))
jp.append(panel(30, 190, 300, 74, t_10k))
jp.append(txt(180, 214, "10,000 numbers, blocks of 100", 14, MUT, cls="fade", d=t_10k + 0.2))
jp.append(txt(180, 248, "at most 200 looks", 22, LIME, bold=True, cls="pop", d=t_two))
jp.append(caption("Still one number at a time.", t_two + 1.2, y=290, color=CORAL, fs=14))
figs["JumpAhead"] = "\n".join(jp)

# ---------- The key idea ----------
T = "Look in the middle, and drop half."
t_mid = at(T, "Check the middle", default=5.5)
t_small = at(T, "If it is too small", default=7.0)
t_big = at(T, "If it is too big", default=11.0)
MI = (0 + N - 1) // 2
assert MI == 5 and NUMS[MI] == 15
ki = []
for k, (want, t_case, label, drop, rel) in enumerate([
        (27, t_small, "too small: drop it and the left", range(0, MI + 1), "15 < 27"),
        (6, t_big, "too big: drop it and the right", range(MI, N), "15 > 6")]):
    RY = 58 + k * 140
    t_row = 0.3 if k == 0 else t_big - 0.3
    ki.append(txt(16, RY - 28, f"looking for {want}", 14, MUT, anchor="start", bold=True, cls="fade", d=t_row))
    ki.append(g("up", t_row, row(RY)))
    d_ring = t_mid if k == 0 else t_big
    ki.append(g("pop", d_ring, ring(MI, RY) + txt(CX(MI), RY - 10, "mid", 13, LIME, bold=True)))
    ki.append(txt(344, RY - 28, rel, 14, LW, anchor="end", bold=True, code=True, cls="fade", d=t_case))
    for n, i in enumerate(drop):
        ki.append(cell(X(i), RY, CW, CH, NUMS[i], "off", cls="fade", d=t_case + 0.8 + 0.06 * n))
    a, b = drop[0], drop[-1]
    ki.append(bracket_under(a, b, RY + CH + 12, CORAL, t_case + 0.8, label))
figs["KeyIdea"] = "\n".join(ki)


# ---------- the two walks, driven by solution.trace_search ----------
def walk_card(target, cues, t_end, end_status, end_fill, extra_at=None):
    """cues: per look (show, verdict, move) times."""
    steps, ans, (lo_end, hi_end) = trace_search(NUMS, target)
    RY = 88
    parts = [txt(180, 24, f"looking for {target}", 16, LW, bold=True, cls="fade", d=0.2),
             row(RY), idx_labels(RY + CH + 14),
             f'<rect class="fade" style="--d:.3s" x="20" y="186" width="320" height="50" rx="12" fill="{P}"/>',
             txt(128, 262, "looks:", 14, MUT, anchor="end", cls="fade", d=0.4)]
    low, high = 0, N - 1
    low_hops, high_hops, st, st_t, st_f, counts = [], [], [], [], [], []
    for k, (lo, mid, hi, move_kind) in enumerate(steps):
        assert (lo, hi) == (low, high)
        show, verdict, move = cues[k]
        counts.append(show)
        if move_kind == "hit":
            parts.append(g("pop", show, ring(mid, RY)))
            st.append(f"mid is {NUMS[mid]}: a match")
            st_t.append(show)
            st_f.append(LW)
            break
        assert show < verdict < move
        parts.append(g("fade", show, g("out", move, ring(mid, RY))))
        if move_kind == "low":
            st += [f"middle: spot {mid} holds {NUMS[mid]}", f"{NUMS[mid]} < {target}: too small"]
            new_low, new_high, drop = mid + 1, high, range(low, mid + 1)
            low_hops.append((move, (low - new_low) * STEP))
        else:
            st += [f"middle: spot {mid} holds {NUMS[mid]}", f"{NUMS[mid]} > {target}: too big"]
            new_low, new_high, drop = low, mid - 1, range(mid, high + 1)
            high_hops.append((move, (high - new_high) * STEP))
        st_t += [show, verdict]
        st_f += [LW, CORAL]
        for i in drop:
            parts.append(cell(X(i), RY, CW, CH, NUMS[i], "off", cls="fade", d=move))
        low, high = new_low, new_high
    assert (low, high) == (lo_end, hi_end)
    st.append(end_status)
    st_t.append(t_end)
    st_f.append(end_fill)
    parts.append(walk(ptr_up(CX(low), RY + CH + 22, "low"), low_hops))
    parts.append(walk(ptr_down(CX(high), RY - 7, "high"), high_hops))
    if ans != -1:
        parts.append(cell(X(ans), RY, CW, CH, NUMS[ans], "hit", cls="pop", d=t_end))
    parts.append(swap_text(180, 217, st, st_t, fs=15, fills=st_f))
    parts.append(swap_text(146, 263, [str(k + 1) for k in range(len(counts))], counts, fs=18, fills=[LIME] * len(counts)))
    return parts, steps


T = "Four looks find twenty seven."
cues = [(at(T, "The middle is", default=4.4), at(T, "too small", 1, default=6.0), at(T, "moves", 1, default=7.2)),
        (at(T, "Next the", default=8.6), at(T, "too big", default=10.2), at(T, "moves", 2, default=11.4)),
        (at(T, "Then it is", default=13.0), at(T, "too small", 2, default=14.4), at(T, "moves", 3, default=15.6)),
        (at(T, "Now low", default=16.8), None, None)]
wf, steps = walk_card(FOUND, cues, at(T, "Found", default=21.0), "found: 27 is at spot 7 ✓", LIME)
assert len(steps) == 4
wf.append(caption("Four looks. The scan took eight.", at(T, "Found", default=21.0) + 1.4, y=292, fs=14))
figs["WalkFound"] = "\n".join(wf)

T = "When it is missing, the range runs out."
cues = [(at(T, "Fifteen is", default=3.6), at(T, "too big", 1, default=4.4), at(T, "moves", 1, default=5.4)),
        (at(T, "One is", default=6.6), at(T, "too small", 1, default=7.4), at(T, "moves", 2, default=8.4)),
        (at(T, "Six is", default=9.6), at(T, "too small", 2, default=10.4), at(T, "moves", 3, default=11.4)),
        (at(T, "Eleven is", default=12.8), at(T, "too big", 2, default=13.6), at(T, "moves", 4, default=14.6))]
t_passed = at(T, "has passed", default=16.0)
t_sits = at(T, "And low", default=18.6)
wm, steps = walk_card(MISSING, cues, t_passed, "low passed high: answer -1", CORAL)
assert len(steps) == 4
# where 9 would go: between spot 3 and spot 4, low's final spot
gx = X(4) - 1
# the search is over: clear the high pointer to make room for the marker
i_high = next(i for i, part in enumerate(wm) if ">high</text>" in part)
wm[i_high] = g("out", t_sits, wm[i_high])
wm.append(g("pop", t_sits + 0.6, f'<path d="M{gx:g} 84 v48" stroke="{LIME}" stroke-width="3" stroke-linecap="round" fill="none"/>'
            f'<rect x="{gx - 15:g}" y="38" width="30" height="24" rx="6" fill="{LIME}"/>'
            + txt(gx, 55, "9", 14, G, bold=True, code=True)
            + f'<path d="M{gx:g} 62 V80 m-5 -6 l5 6 l5 -6" stroke="{LIME}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'))
wm.append(caption("low = 4: the spot where 9 would go.", t_sits + 1.0, y=292, fs=14))
figs["WalkMissing"] = "\n".join(wm)

# ---------- The code: solution.search line for line ----------
lines = [l for l in inspect.getsource(solution.search).rstrip().splitlines() if not l.strip().startswith('"""')]
assert len(lines) == 11 and lines[0] == "def search(nums, target):" and lines[-1] == "    return -1", lines
KW = re.compile(r"\b(def|while|if|else|return)\b")
T = "Keep looking while a spot is left."
hl = [((1, 1), at(T, "Low starts", default=2.4)), ((2, 3), at(T, "While low", default=5.2)),
      ((4, 5), at(T, "Return it", default=7.6)), ((6, 7), at(T, "If it is too small", default=9.0)),
      ((8, 9), at(T, "Otherwise", default=11.4)), ((10, 10), at(T, "If the loop", default=13.6))]
Y0, LH = 10, 22
H = len(lines) * LH + 32
cd = [f'<rect x="8" y="{Y0}" width="344" height="{H}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 15}" r="4" fill="{LIME}"/>']
for k, ((a, b), t) in enumerate(hl):
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{Y0 + 44 + a * LH - 16}" width="332" height="{(b - a + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    if k < len(hl) - 1:
        rect = g("out", hl[k + 1][1] - 0.05, rect)
    cd.append(rect)
for i, l in enumerate(lines):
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
    body = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
    cd.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{24 + 20 * ind}" y="{Y0 + 44 + i * LH}" font-size="14" fill="{LW}">{body}</text>')
assert max(24 + 20 * ((len(l) - len(l.lstrip())) // 4) + 8.4 * len(l.strip()) for l in lines) < 350
figs["Code"] = "\n".join(cd)

# ---------- The cost ----------
T = "Fourteen looks, even for ten thousand."
c_scan = at(T, "Checking each", default=2.8)
c_jump = at(T, "Jumping", default=5.6)
c_half = at(T, "Halving", default=7.6)
c_every = at(T, "because every", default=9.6)
c_mem = at(T, "It only", default=13.0)
BW = 328
co = [txt(180, 22, "10,000 numbers, worst case", 14, LW, bold=True, cls="fade", d=0.1)]
for k, (label, n, col, t) in enumerate([("check each spot", 10_000, CORAL, c_scan),
                                        ("jump ahead", 200, LIME, c_jump),
                                        ("check the middle", 14, LIME, c_half)]):
    y = 46 + k * 46
    w = BW * n / 10_000                        # true to scale
    co.append(txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=t))
    co.append(txt(344, y, f"{n:,} looks", 14, col, anchor="end", bold=True, cls="fade", d=t + 0.4))
    co.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 7}" width="{w:.2f}" height="14" fill="{col}"/>')
# the fourteen looks: the most that can be left before each one
left = [10_000]
while left[-1] > 1:
    left.append(left[-1] // 2)
assert len(left) == 14 and left[:4] == [10000, 5000, 2500, 1250] and left[-1] == 1
co.append(txt(16, 190, "most numbers left before each look:", 13, MUT, anchor="start", cls="fade", d=c_every - 0.3))
for k, v in enumerate(left):
    x, y = 16 + (k % 7) * 47.3, 200 + (k // 7) * 30
    co.append(g("pop", c_every + 0.2 * k, f'<rect x="{x:g}" y="{y}" width="44" height="24" rx="6" fill="{P}"/>'
                + txt(x + 22, y + 17, str(v), 12 if v > 9999 else 13, LW, bold=True, code=True)))
co.append(caption("Memory: just low, high and mid.", c_mem, y=288, color=MUT, fs=14))
figs["Cost"] = "\n".join(co)

# ---------- Watch out 1: < misses the last spot ----------
T = "Check the last spot too."
assert solution.search_stops_early([5], 5) == -1 and solution.search([5], 5) == 0
assert solution.search_stops_early([-1, 0, 3, 5, 9, 12], 9) == 4 and solution.search_stops_early([-1, 0, 3, 5, 9, 12], 2) == -1
w_write = at(T, "Write low", default=1.8)
w_pass = at(T, "both sample", default=4.2)
w_take = at(T, "But take", default=6.0)
w_already = at(T, "Low already", default=8.8)
w_never = at(T, "so the loop", default=10.2)
w_ans = at(T, "It answers", default=11.6)
w_use = at(T, "Use less", default=13.2)
ls = [txt(180, 24, "looking for 5 in a list of one", 14, MUT, bold=True, cls="fade", d=w_take),
      cell(157, 36, 46, 42, 5, "on", fs=20, cls="up", d=w_take),
      g("pop", w_already, ptr_up(180, 82, "low, high", LW)),
      panel(14, 128, 332, 70, w_write, CORAL),
      txt(28, 154, "while low < high:", 15, LW, anchor="start", bold=True, code=True, cls="fade", d=w_write),
      txt(332, 154, "tests pass ✓", 13, LIME, anchor="end", cls="fade", d=w_pass),
      txt(28, 182, "0 < 0 is false", 14, CORAL, anchor="start", bold=True, code=True, cls="fade", d=w_never),
      txt(332, 182, "answer: -1 ✗", 15, CORAL, anchor="end", bold=True, code=True, cls="pop", d=w_ans),
      panel(14, 210, 332, 70, w_use, LIME),
      txt(28, 236, "while low <= high:", 15, LW, anchor="start", bold=True, code=True, cls="fade", d=w_use + 0.2),
      txt(28, 264, "0 <= 0 is true", 14, LIME, anchor="start", bold=True, code=True, cls="fade", d=w_use + 0.8),
      txt(332, 264, "answer: 0 ✓", 15, LIME, anchor="end", bold=True, code=True, cls="pop", d=w_use + 1.4)]
figs["LastSpot"] = "\n".join(ls)

# ---------- Watch out 2: low = mid never ends ----------
T = "Always move past the middle."
assert solution.search_stuck([3, 8], 8) is None and solution.search([3, 8], 8) == 1
s_take = at(T, "Take three", default=2.0)
s_mid = at(T, "The middle is", default=4.6)
s_set = at(T, "Set low onto", default=6.2)
s_next = at(T, "The next look", default=10.4)
s_forever = at(T, "forever", default=11.8)
s_past = at(T, "Moving past", default=13.0)
st = [txt(180, 24, "looking for 8", 15, LW, bold=True, cls="fade", d=s_take),
      txt(24, 52, "low = mid", 15, CORAL, anchor="start", bold=True, code=True, cls="fade", d=s_set)]
for k, t in enumerate([s_mid, s_next, s_next + 0.8]):
    y = 64 + k * 40
    st.append(g("up", t, f'<rect x="20" y="{y}" width="320" height="34" rx="8" fill="{P}"/>'
                + txt(32, y + 22, f"look {k + 1}", 13, MUT, anchor="start")
                + cell(82, y + 4, 34, 26, 3, "bad") + cell(120, y + 4, 34, 26, 8, "on")
                + txt(168, y + 22, "low 0, high 1, mid 0", 12, LW, anchor="start", code=True)))
st.append(txt(180, 202, "… forever", 20, CORAL, bold=True, cls="pop", d=s_forever))
st.append(panel(20, 216, 320, 54, s_past, LIME))
st.append(txt(32, 238, "low = mid + 1", 15, LIME, anchor="start", bold=True, code=True, cls="fade", d=s_past + 0.2))
st.append(cell(212, 228, 34, 30, 3, "off", cls="fade", d=s_past + 0.8))
st.append(cell(250, 228, 34, 30, 8, "hit", cls="pop", d=s_past + 1.6))
st.append(txt(32, 260, "next look is at spot 1", 13, LW, anchor="start", cls="fade", d=s_past + 1.2))
st.append(txt(312, 250, "✓", 18, LIME, bold=True, cls="pop", d=s_past + 1.8))
st.append(caption("Every look must shrink the range.", s_past + 2.2, y=292, fs=14))
figs["StuckLoop"] = "\n".join(st)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
