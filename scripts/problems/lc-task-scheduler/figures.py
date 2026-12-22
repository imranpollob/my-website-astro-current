"""Generate the lc-task-scheduler short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-task-scheduler/figures.py src/components/shorts/figures/lc-task-scheduler
Walk timings come from public/shorts/lc-task-scheduler/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys
from collections import Counter

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (first_ready_schedule, heap_trace, least_interval,  # noqa: E402
                      least_interval_every_choice, least_interval_heap)

OUT = sys.argv[1]
SLUG = "lc-task-scheduler"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

TASKS, N = "KKKKBBCCD", 2
ANSWER = 10
TRACE = heap_trace(TASKS, N)
SCHED = [r["ran"] for r in TRACE]
ABC = first_ready_schedule(TASKS, N)
assert least_interval(TASKS, N) == least_interval_heap(TASKS, N) == len(SCHED) == ANSWER
assert SCHED == ["K", "B", "C", "K", "B", "C", "K", "D", None, "K"]
assert ABC == ["B", "C", "D", "B", "C", "K", None, None, "K", None, None, "K", None, None, "K"]
STATS = {"calls": 0, "states": set()}
assert least_interval_every_choice(TASKS, N, STATS) == ANSWER
CALLS, STATES = STATS["calls"], len(STATS["states"])
assert (CALLS, STATES) == (805, 194)
WORST = least_interval(["Z"] * 10_000, 100)
assert WORST == 1_009_900

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):  # first draw: the YAML is added after its figures exist
    YAML_PATH = f"/tmp/claude-1000/problems-{SLUG}/{SLUG}.yaml"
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


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "or", "while"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    code, mark, note = l.strip().partition("#")
    if mark:
        return colour_line(code.rstrip()) + [("  # " + note.strip(), MUT)]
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




# ---------- task chips and time slots ----------
COL = {"K": LIME, "B": LW, "C": MUT, "D": "#fff", "P": LIME, "Q": LW, "S": LIME, "T": LW}
LIST = "KBCKDKBKC"   # the shuffled list, as the cover and the think card show it
assert sorted(LIST) == sorted(TASKS)


def chip(x, y, w, h, t, fs=17):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{COL[t]}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{G}">{t}</text>')


def idle(x, y, w, h, bad=False):
    stroke = CORAL if bad else MUT
    return (f'<rect x="{x + 1:g}" y="{y + 1:g}" width="{w - 2}" height="{h - 2}" rx="5" fill="{P}" stroke="{stroke}" stroke-width="1.6" stroke-dasharray="4 3"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{stroke}">–</text>')


def slot(x, y, w, h, t, bad=False, fs=17):
    return chip(x, y, w, h, t, fs) if t else idle(x, y, w, h, bad)


def hollow(x, y, w, h):
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'


def check_rest(seq, n):
    last = {}
    for i, t in enumerate(seq):
        if t and t != "_":
            assert t not in last or i - last[t] > n, (seq, t)
            last[t] = i


def bracket(x1, x2, y, label, d, color=LIME):
    """A bracket above slots, from x1 to x2, with a label."""
    return g("fade", d, f'<path d="M{x1:g} {y} v-8 H{x2:g} v8" fill="none" stroke="{color}" stroke-width="2"/>'
             + txt((x1 + x2) / 2, y - 14, label, 13, color, extra=' font-weight="600"'))


figs = {}

# ---------- Cover ----------
cv = [txt(180, 28, "9 tasks, one per time slot", 13, MUT)]
cv += [chip(16 + k * 37, 42, 32, 34, t) for k, t in enumerate(LIST)]
cv.append(f'<rect x="62" y="92" width="236" height="38" rx="11" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
cv.append(bold(180, 117, "same letter: rest 2 slots", 15, LW))
cv += [slot(12 + k * 34, 162, 30, 42, t) for k, t in enumerate(SCHED)]
cv += [txt(27 + k * 34, 222, str(k + 1), 12, MUT) for k in range(10)]
cv.append(caption("Fewest slots: 10", 0.3, y=266, fs=19))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: a letter must rest ----------
C = card("The same letter has to rest")
PQ = [r["ran"] for r in heap_trace("PPPQ", 2)]
assert PQ == ["P", "Q", None, "P", None, None, "P"] and least_interval("PPPQ", 2) == 7
t_three, t_after, t_two = at(C, "here are three"), at(C, "after a p"), at(C, "two slots must")
t_fill, t_idle, t_seven = at(C, "another task can"), at(C, "sits idle"), at(C, "seven slots")
PX = [15 + k * 48 for k in range(7)]
PY = 164
pr = [txt(16, 34, "tasks", 13, MUT, anchor="start", cls="fade", d=0.2)]
pr += [g("pop", t_three + 0.18 * k, chip(66 + k * 42, 16, 36, 32, t)) for k, t in enumerate("PPPQ")]
pr.append(bold(346, 37, "rest: 2", 15, LIME, anchor="end", cls="fade", d=at(C, "a rest of")))
pr.append(g("fade", 0.4, "".join(hollow(x, PY, 42, 44) for x in PX)))
pr.append(g("fade", 0.4, "".join(txt(x + 21, PY + 64, str(k + 1), 13, MUT) for k, x in enumerate(PX))))
when = [t_after, t_fill + 0.3, t_idle, t_idle + 0.6, t_idle + 1.0, t_idle + 1.4, t_seven]
when = [t_after, t_fill + 0.3, t_idle, t_idle + 0.5, t_seven - 0.9, t_seven - 0.6, t_seven - 0.3]
assert when == sorted(when), when
for k, (x, t) in enumerate(zip(PX, PQ)):
    pr.append(g("pop", when[k], slot(x, PY, 42, 44, t)))
pr.append(bracket(PX[1] + 2, PX[2] + 40, PY - 8, "rest 2", t_two))
pr.append(bracket(PX[4] + 2, PX[5] + 40, PY - 8, "rest 2", t_seven))
pr.append(txt(PX[2] + 21, PY + 84, "nothing can run", 13, MUT, cls="fade", d=t_idle + 0.2))
pr.append(caption("4 tasks, 7 slots", t_seven + 0.4, y=284, fs=17))
figs["TheProblem"] = "\n".join(pr)

# ---------- The problem: the order matters ----------
C = card("You choose the order")
ORD_A = ["S", None, None, "S", "T", None, None, "T"]
ORD_B = ["S", "T", None, "S", "T"]
for s in (ORD_A, ORD_B):
    check_rest(s, 2)
assert least_interval("SSTT", 2) == len(ORD_B) == 5
t_a, t_eight, t_b, t_five, t_goal = at(C, "run both s"), at(C, "eight slots"), at(C, "take turns"), at(C, "five slots"), at(C, "the goal is")
om = [txt(16, 30, "tasks", 13, MUT, anchor="start", cls="fade", d=0.2)]
om += [g("pop", 0.3 + 0.1 * k, chip(66 + k * 40, 12, 34, 30, t)) for k, t in enumerate("SSTT")]
om.append(bold(346, 33, "rest: 2", 15, LIME, anchor="end", cls="fade", d=0.7))
OX = [22 + k * 40 for k in range(8)]
om.append(bold(22, 84, "both S first", 14, CORAL, anchor="start", cls="fade", d=t_a, code=False))
for k, t in enumerate(ORD_A):
    om.append(g("pop", t_a + (t_eight - t_a) * k / 8, slot(OX[k], 94, 36, 40, t, bad=True)))
om.append(bold(338, 84, "8 slots", 15, CORAL, anchor="end", cls="fade", d=t_eight))
om.append(bold(22, 176, "take turns", 14, LIME, anchor="start", cls="fade", d=t_b, code=False))
for k, t in enumerate(ORD_B):
    om.append(g("pop", t_b + 0.3 + (t_five - t_b - 0.3) * k / 5, slot(OX[k], 186, 36, 40, t)))
om.append(bold(338, 176, "5 slots", 15, LIME, anchor="end", cls="fade", d=t_five))
om.append(g("pop", t_five + 0.3, ring(22, 186, 196, 40, LIME)))
om.append(caption("Find the fewest slots.", t_goal, y=274, fs=17))
figs["OrderMatters"] = "\n".join(om)

# ---------- The rules ----------
C = card("Ten thousand tasks")
rule_t = [at(C, "up to ten"), at(C, "the rest is"), at(C, "with a long rest"), at(C, "you return only")]
t_norest = at(C, "with no rest")
rules = [("1 to 10,000 tasks", "letters A to Z, so at most 26 kinds"),
         ("rest from 0 to 100 slots", "rest 0? answer = number of tasks"),
         ("a long rest", "can pass 1,000,000 slots"),
         ("return one number", "not the order itself")]
assert least_interval(TASKS, 0) == len(TASKS)
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>' + bold(24, y + 25, a, 15, LW, anchor="start")))
    rl.append(bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", cls="fade", d=t_norest if k == 1 else t + 0.6))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: the hardest letter ----------
C = card("Which letter is the hardest")
t_counts, t_k, t_bc, t_d, t_rest, t_q = (at(C, "only the counts"), at(C, "k appears four"), at(C, "b and c twice"),
                                          at(C, "d once"), at(C, "a rest of"), at(C, "which letter will"))
PILE_X = {"K": 30, "B": 116, "C": 202, "D": 288}
hl = [g("out", t_counts + 0.3, txt(180, 24, "the list, shuffled", 13, MUT, cls="fade", d=0.2))]
seen = {}
for i, t in enumerate(LIST):
    k = seen.get(t, 0)
    seen[t] = k + 1
    x, y = PILE_X[t], 206 - k * 36      # final pile position
    rx, ry = 16 + i * 37, 36            # where it stands in the list (32 wide on a 37 pitch)
    hl.append(f'<g class="move" style="--d:{t_counts + 0.07 * i:.2f}s;--dx:{rx - x - 4}px;--dy:{ry - y}px">{chip(x + 4, y, 32, 32, t)}</g>')
assert seen == {"K": 4, "B": 2, "C": 2, "D": 1}
hl.append(g("fade", t_counts + 0.5, f'<line x1="14" y1="244" x2="346" y2="244" stroke="{MID}" stroke-width="2"/>'))
for t, td in (("K", t_k), ("B", t_bc), ("C", t_bc + 0.25), ("D", t_d)):
    hl.append(bold(PILE_X[t] + 21, 262, f"{t}: {seen[t]}", 15, LW, cls="pop", d=td, code=True))
hl.append(bold(216, 110, "rest: 2", 15, LIME, anchor="start", cls="fade", d=t_rest))
hl.append(caption("Which letter waits the longest?", t_q, y=288))
figs["HardestLetter"] = "\n".join(hl)

# ---------- The obvious way: ABC order ----------
C = card("Running letters in ABC order")
t_bcd, t_bc2, t_thenk, t_only, t_rest, t_15 = (at(C, "b c and d run"), at(C, "then b and c"), at(C, "and then k"),
                                               at(C, "now only k"), at(C, "must rest"), at(C, "fifteen slots"))
idles = [at(C, "idle idle k", 0, n) for n in (1, 2, 3)]
idle2 = [at(C, "idle idle k", 1, n) for n in (1, 2, 3)]
ks = [at(C, "idle idle k", 2, n) for n in (1, 2, 3)]
when = [t_bcd, t_bcd + 0.35, t_bcd + 0.8, t_bc2, t_bc2 + 0.6, t_thenk + 0.3]
for a, b, c in zip(idles, idle2, ks):
    when += [a, b, c]
assert len(when) == 15 and when == sorted(when), when


def axy(i):
    return 14 + (i % 8) * 42, 84 if i < 8 else 160


ab = [bold(16, 24, "first ready letter, A to Z", 14, CORAL, anchor="start", cls="fade", d=0.3, code=False)]
left = Counter(TASKS)
ab.append(txt(16, 52, "left:", 13, MUT, anchor="start", cls="fade", d=0.3))
for j, t in enumerate("BCDK"):
    vals, times = [f"{t} {left[t]}"], [0.4]
    n_left = left[t]
    for i, ran in enumerate(ABC):
        if ran == t:
            n_left -= 1
            vals.append(f"{t} {n_left}")
            times.append(when[i] + 0.2)
    ab.append(swap_text(80 + j * 62, 52, vals, times, fs=16, fill=LW, final_fill=MUT))
for i, t in enumerate(ABC):
    x, y = axy(i)
    ab.append(g("fade", 0.3, hollow(x, y, 38, 40)))
    ab.append(g("pop", when[i], slot(x, y, 38, 40, t, bad=True)))
    ab.append(txt(x + 19, y + 58, str(i + 1), 12, MUT, cls="fade", d=0.3))
ab.append(g("fade", t_only, txt(16, 246, "only K is left, so it keeps waiting", 13, MUT, anchor="start")))
ab.append(caption(f"15 slots, {ABC.count(None)} of them idle", t_15, y=280, color=CORAL, fs=17))
figs["AbcOrder"] = "\n".join(ab)

# ---------- The obvious way: every choice ----------
C = card("Trying every choice")
t_all, t_each, t_same, t_ten, t_805, t_194, t_big = (at(C, "try them all"), at(C, "try every ready"), at(C, "the same way"),
                                                     at(C, "answers ten"), at(C, "eight hundred and"),
                                                     at(C, "a hundred and ninety"), at(C, "with ten thousand"))


def node(x, y, label, d, r=14):
    return g("pop", d, f'<circle cx="{x}" cy="{y}" r="{r}" fill="{COL.get(label, P)}"/>' + bold(x, y + 5, label, 14, G, code=True))


def edge(x1, y1, x2, y2, d, dash=False):
    extra = ' stroke-dasharray="2 3"' if dash else ""
    return f'<line class="fade" style="--d:{d:.2f}s" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUT}" stroke-width="1.5"{extra}/>'


ec = [g("pop", t_all, f'<rect x="150" y="10" width="60" height="24" rx="8" fill="{P}" stroke="{LW}" stroke-width="1.5"/>' + bold(180, 27, "start", 13, LW))]
L1 = dict(zip("BCDK", (50, 120, 190, 290)))
for j, (t, x) in enumerate(L1.items()):
    ec.append(edge(180, 34, x, 58, t_each + 0.15 * j))
    ec.append(node(x, 72, t, t_each + 0.15 * j))
L2 = dict(zip("BCD", (232, 290, 334)))   # after K
for j, (t, x) in enumerate(L2.items()):
    ec.append(edge(290, 86, x, 106, t_same + 0.12 * j))
    ec.append(node(x, 118, t, t_same + 0.12 * j, 12))
for j, (t, x) in enumerate(zip("CDK", (22, 50, 78))):   # after B
    ec.append(edge(50, 86, x, 106, t_same + 0.3 + 0.12 * j))
    ec.append(node(x, 118, t, t_same + 0.3 + 0.12 * j, 12))
for x in (22, 50, 78, 120, 190, 232, 290, 334):
    y0 = 86 if x in (120, 190) else 130
    for k, dx in enumerate((-9, 0, 9)):
        ec.append(edge(x, y0, x + dx, y0 + 18, t_same + 0.8, dash=True))
ec.append(bold(180, 172, "best order: 10 slots ✓", 15, LIME, cls="fade", d=t_ten, code=False))
BARW = 250
ec.append(txt(16, 198, "calls made", 13, MUT, anchor="start", cls="fade", d=t_805))
ec.append(f'<rect class="grow" style="--d:{t_805:.2f}s" x="16" y="204" width="{BARW}" height="20" rx="4" fill="{CORAL}"/>')
ec.append(bold(276, 219, str(CALLS), 16, CORAL, anchor="start", cls="fade", d=t_805 + 0.4, code=True))
ec.append(txt(16, 242, "different positions", 13, MUT, anchor="start", cls="fade", d=t_194))
ec.append(f'<rect class="grow" style="--d:{t_194:.2f}s" x="16" y="248" width="{BARW * STATES / CALLS:.1f}" height="20" rx="4" fill="{LW}"/>')
ec.append(bold(16 + BARW * STATES / CALLS + 10, 263, str(STATES), 16, LW, anchor="start", cls="fade", d=t_194 + 0.4, code=True))
ec.append(caption("10,000 tasks this way: hopeless.", t_big, y=290, color=CORAL, fs=14))
figs["EveryChoice"] = "\n".join(ec)


# ---------- the heap and the waiting line ----------
HEAP_XY = [(92, 58), (46, 110), (138, 110), (24, 162)]
WX = 196


def hnode(i, t, c, lime=False):
    x, y = HEAP_XY[i]
    ring_ = f'<circle cx="{x}" cy="{y}" r="26" fill="none" stroke="{LIME}" stroke-width="2.5"/>' if lime else ""
    return (ring_ + f'<circle cx="{x}" cy="{y}" r="22" fill="{COL[t]}"/>'
            + bold(x, y + 1, t, 16, G, code=True) + bold(x, y + 16, f"×{c}", 13, G, code=True))


def heap_shape(ready):
    out = []
    for i, (t, c) in enumerate(ready):
        if i:
            px, py = HEAP_XY[(i - 1) // 2]
            x, y = HEAP_XY[i]
            a = math.atan2(y - py, x - px)
            out.append(f'<line x1="{px + 22 * math.cos(a):.1f}" y1="{py + 22 * math.sin(a):.1f}" x2="{x - 22 * math.cos(a):.1f}" y2="{y - 22 * math.sin(a):.1f}" stroke="{MUT}" stroke-width="1.8"/>')
    out += [hnode(i, t, c) for i, (t, c) in enumerate(ready)]
    if not ready:
        out.append(f'<circle cx="92" cy="58" r="22" fill="{P}" stroke="{CORAL}" stroke-width="1.6" stroke-dasharray="4 3"/>' + txt(92, 100, "nothing ready", 13, CORAL, extra=' font-weight="600"'))
    return "".join(out)


def waiting_rows(cooling):
    out = []
    for k, (t, c, back) in enumerate(cooling):
        y = 40 + k * 40
        out.append(f'<rect x="{WX}" y="{y}" width="156" height="32" rx="8" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                   + chip(WX + 6, y + 4, 24, 24, t, 14)
                   + bold(WX + 38, y + 21, f"×{c}", 14, LW, anchor="start", code=True)
                   + txt(WX + 148, y + 21, f"back at {back}", 13, MUT, anchor="end"))
    return "".join(out)


def state_of(i):
    """(ready, cooling) after slot i; slot 0 is the start."""
    if i == 0:
        start = sorted(Counter(TASKS).items(), key=lambda p: (-p[1], p[0]))
        return [(t, c) for t, c in start], []
    r = TRACE[i - 1]
    return r["ready"], r["cooling"]


def returned_state(i):
    """The state in slot i after a rested count comes back, before anything runs."""
    r = TRACE[i - 1]
    ready, cooling = state_of(i - 1)
    back = [x for x in cooling if x[2] == i]
    assert len(back) == 1 and back[0][0] == r["back"]
    ready = sorted(ready + [(back[0][0], back[0][1])], key=lambda p: (-p[1], p[0]))
    return ready, [x for x in cooling if x[2] != i]


def all_done():
    return (f'<circle cx="92" cy="58" r="22" fill="{LIME}"/>' + bold(92, 65, "✓", 20, G)
            + txt(92, 100, "all done", 13, LIME, extra=' font-weight="600"'))


def states_anim(frames):
    """frames: list of (time, ready, cooling). Each shows from its time until the next."""
    out = []
    for k, (t, ready, cooling) in enumerate(frames):
        shape = heap_shape(ready) if ready or cooling else all_done()
        body = g("fade", t, shape + waiting_rows(cooling))
        out.append(body if k == len(frames) - 1 else g("out", frames[k + 1][0] - 0.2, body))
    return "\n".join(out)


TX = [12 + k * 34 for k in range(10)]
TY = 208


def timeline(done, when):
    out = [g("fade", 0.3, "".join(hollow(x, TY, 30, 36) for x in TX) + "".join(txt(x + 15, TY + 52, str(k + 1), 12, MUT) for k, x in enumerate(TX)))]
    out += [slot(TX[k], TY, 30, 36, SCHED[k]) for k in range(done)]
    out += [g("pop", t, slot(TX[k], TY, 30, 36, SCHED[k])) for k, t in sorted(when.items())]
    return "\n".join(out)


def walk_heads():
    return (txt(92, 20, "ready (max heap)", 13, MUT, cls="fade", d=0.2)
            + txt(274, 20, "waiting to rest", 13, MUT, cls="fade", d=0.2))


# ---------- The key idea ----------
C = card("Run the ready letter")
t_no, t_counts, t_top, t_pattern, t_ran, t_over = (at(C, "no need to"), at(C, "keep the counts"), at(C, "biggest on top"),
                                                   at(C, "this is the"), at(C, "a letter that"), at(C, "rest is over"))
start_ready, _ = state_of(0)
ml = [walk_heads()]
ml.append(g("out", t_ran + 1.1, g("pop", t_counts, heap_shape(start_ready))
            + g("pop", t_top, '<circle cx="92" cy="58" r="27" fill="none" stroke="' + LIME + '" stroke-width="3"/>')))
ml.append(g("fade", t_ran + 1.4, heap_shape(state_of(1)[0])))
ml.append(g("out", t_ran + 1.2, g("fade", t_ran, arrow(124, 56, 192, 56, LIME, 2.5, 7) + txt(158, 46, "runs", 13, LIME, extra=' font-weight="600"'))))
ml.append(g("up", t_ran + 0.4, waiting_rows([("K", 3, 4)])))
ml.append(g("fade", t_over, txt(274, 96, "then it returns", 13, MUT) + txt(274, 114, "to the heap", 13, MUT)))
ml.append(g("up", t_pattern, f'<rect x="8" y="200" width="344" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 224, "the pattern: top K elements", 15, LIME)
            + txt(180, 244, "Coding Patterns, Part 14", 13, MUT)))
ml.append(caption("Always take the biggest count.", t_over + 0.6, y=282))
figs["MostLeft"] = "\n".join(ml)

# ---------- Why it works ----------
C = card("A busy letter saved")
t_many, t_fill, t_once, t_abc, t_used, t_empty, t_start, t_spread = (
    at(C, "many gaps"), at(C, "other tasks can"), at(C, "only once"), at(C, "in abc order"),
    at(C, "used up early"), at(C, "empty gaps"), at(C, "starting k first"), at(C, "spreads the others"))


def strip(seq, y, d0, step, bad=False, w=20, x0=16):
    out = []
    for i, t in enumerate(seq):
        out.append(g("pop", d0 + step * i, slot(x0 + i * (w + 2), y, w, 30, t, bad=bad, fs=13)))
    return "".join(out)


wa = [txt(16, 26, "K alone needs gaps:", 13, MUT, anchor="start", cls="fade", d=0.4)]
demo = ["K", None, None, "K", None, None, "K", None, None, "K"]
wa.append(g("fade", 0.7, "".join(slot(16 + i * 22, 36, 20, 30, t, fs=13) for i, t in enumerate(demo))))
wa.append(bold(346, 56, "6 gaps", 13, MUT, anchor="end", cls="fade", d=t_fill, code=False))
wa.append(bold(16, 112, "A to Z order", 14, CORAL, anchor="start", cls="fade", d=t_abc, code=False))
wa.append(strip(ABC, 122, t_abc + 0.2, 0.08, bad=True))
tail_x = 16 + 6 * 22
wa.append(g("pop", t_used, ring(16, 122, 5 * 22 - 2, 30, MUT, 2)))
wa.append(txt(70, 172, "used up early", 13, MUT, cls="fade", d=t_used))
wa.append(g("pop", t_empty, ring(tail_x, 122, 9 * 22 - 2, 30, CORAL)))
wa.append(bold(tail_x + 99, 172, "empty gaps", 13, CORAL, cls="fade", d=t_empty, code=False))
wa.append(bold(16, 214, "K first", 14, LIME, anchor="start", cls="fade", d=t_start, code=False))
wa.append(strip(SCHED, 224, t_start + 0.2, max((t_spread - t_start) / 10, 0.1)))
wa.append(bold(346, 244, "10 slots", 14, LIME, anchor="end", cls="fade", d=t_spread + 0.4, code=False))
wa.append(caption("Start the busy letter early.", t_spread + 0.6, y=284))
figs["WaitsAlone"] = "\n".join(wa)

# ---------- The walk, slots 1 to 6 ----------
C = card("Take the top")
t1, t1w = at(C, "k runs first"), at(C, "goes to wait")
t2, t3 = at(C, "slot two"), at(C, "slot three")
t4a, t4b = at(C, "k has rested"), at(C, "beat the single")
t5, t6 = at(C, "slot five"), at(C, "slot six")
assert [r["ran"] for r in TRACE[:6]] == ["K", "B", "C", "K", "B", "C"] and TRACE[3]["back"] == "K"
r4 = returned_state(4)
assert r4[0] == [("K", 3), ("D", 1)]
frames = [(0.3, *state_of(0)), (t1w - 0.2, *state_of(1)), (t2 + 0.3, *state_of(2)), (t3 + 0.3, *state_of(3)),
          (t4a, *r4), (t4b + 0.3, *state_of(4)), (t5 + 0.3, *state_of(5)), (t6 + 0.3, *state_of(6))]
assert [f[0] for f in frames] == sorted(f[0] for f in frames), [f[0] for f in frames]
ws = [walk_heads(), states_anim(frames)]
ws.append(timeline(0, {0: t1 + 0.2, 1: t2 + 0.3, 2: t3 + 0.3, 3: t4b + 0.3, 4: t5 + 0.3, 5: t6 + 0.3}))
ws.append(swap_text(180, 284, ["slot 1: run K", "slot 2: run B", "slot 3: run C", "slot 4: K is back, ×3 beats ×1", "slot 5: run B", "slot 6: run C"],
                    [t1, t2, t3, t4a, t5, t6], fs=14, fill=LIME, code=False))
figs["WalkStart"] = "\n".join(ws)

# ---------- The walk, slots 7 to 10 ----------
C = card("When nothing is ready")
t7, t7b, t8, t9, t9b = at(C, "slot seven"), at(C, "one copy left"), at(C, "slot eight"), at(C, "slot nine"), at(C, "so the slot")
t10a, t10b, tend, tone = at(C, "k returns"), at(C, "and runs"), at(C, "ten slots"), at(C, "just one idle")
assert [r["ran"] for r in TRACE[6:]] == ["K", "D", None, "K"] and TRACE[9]["back"] == "K"
r7 = returned_state(7)
r10 = returned_state(10)
assert r10[0] == [("K", 1)] and state_of(9)[0] == [] and state_of(8)[0] == []
frames = [(0.3, *state_of(6)), (t7, *r7), (t7b, *state_of(7)), (t8 + 0.3, *state_of(8)),
          (t10a, *r10), (t10b + 0.2, *state_of(10))]
assert [f[0] for f in frames] == sorted(f[0] for f in frames), [f[0] for f in frames]
we = [walk_heads(), states_anim(frames)]
we.append(timeline(6, {6: t7b, 7: t8 + 0.3, 8: t9b, 9: t10b + 0.2}))
we.append(swap_text(180, 284, ["slot 7: run K", "slot 8: run D", "slot 9: nothing ready, idle", "slot 10: K is back, run it", "10 slots, only 1 idle"],
                    [t7, t8, t9, t10a, tend], fs=15, fill=LIME, code=False))
we.append(g("pop", tone, ring(TX[8], TY, 30, 36, CORAL)))
figs["WalkEnd"] = "\n".join(we)

# ---------- The cost: every slot ----------
C = card("The heap still walks")
t_26, t_visit, t_copies, t_mil, t_almost, t_len = (at(C, "twenty six letters"), at(C, "visits every slot"), at(C, "ten thousand copies"),
                                                   at(C, "over a million"), at(C, "almost all"), at(C, "need the length"))
busy, total = 10_000, WORST
idle_n = total - busy
assert idle_n == 999_900
cs = [bold(16, 30, "one step: at most 26 counts ✓", 14, LIME, anchor="start", cls="fade", d=t_26, code=False),
      bold(16, 68, "but every slot is one loop turn", 14, LW, anchor="start", cls="fade", d=t_visit, code=False)]
STRIP = ["K"] + [None] * 6 + ["…", "K"]
for i, t in enumerate(STRIP):
    x = 16 + i * 37
    body = bold(x + 16, 112, "…", 18, CORAL, code=False) if t == "…" else slot(x, 90, 32, 34, t, bad=True)
    cs.append(g("pop", t_visit + 0.2 + 0.1 * i, body))
cs.append(g("fade", t_copies + 0.6, f'<path d="M55 132 v6 H306 v-6" fill="none" stroke="{CORAL}" stroke-width="2"/>'
            + txt(180, 155, "rest 100: a hundred idle slots", 13, CORAL, extra=' font-weight="600"')))
cs.append(txt(16, 180, "10,000 × K, rest 100", 14, LW, anchor="start", cls="fade", d=t_copies, extra=' class="code"'))
cs.append(f'<rect class="grow" style="--d:{t_mil:.2f}s" x="16" y="190" width="328" height="30" rx="4" fill="{CORAL}"/>')
bw = 328 * busy / total
cs.append(f'<rect class="fade" style="--d:{t_mil + 0.5:.2f}s" x="16" y="190" width="{bw:.1f}" height="30" fill="{LIME}"/>')
cs.append(bold(16, 242, f"{total:,} slots", 17, LW, anchor="start", cls="fade", d=t_mil + 0.3, code=True))
cs.append(bold(344, 242, f"{idle_n:,} idle", 15, CORAL, anchor="end", cls="fade", d=t_almost, code=True))
cs.append(caption("We only need the length.", t_len, y=280, fs=17))
figs["IdleSlots"] = "\n".join(cs)


# ---------- the frame: one row per block ----------
FX0, FW, FH, FG = 92, 50, 38, 6


def fx(col):
    return FX0 + col * (FW + FG)


def fy(row, y0=16):
    return y0 + row * (FH + 10)


def block_labels(rows, y0, d, names):
    return "".join(txt(16, fy(r, y0) + 25, names[r], 13, MUT, anchor="start", cls="fade", d=d + 0.15 * r) for r in range(rows))


def frame_rows(rows):
    """rows as lists; flatten to the schedule."""
    return [t for row in rows for t in row]


BLOCK_NAMES = ["block 1", "block 2", "block 3", "last"]

# ---------- The frame ----------
C = card("The busiest letter builds")
t_gaps, t_two, t_lay, t_empty, t_last, t_nine, t_ten, t_short = (
    at(C, "three gaps"), at(C, "at least two"), at(C, "lay down three"), at(C, "two empty slots"),
    at(C, "the last k"), at(C, "three blocks of"), at(C, "ten slots"), at(C, "no schedule"))
fr = []
for r in range(4):
    fr.append(g("pop", 0.4 + 0.2 * r, chip(fx(0), fy(r), FW, FH, "K")))
for r in range(3):
    for c in (1, 2):
        fr.append(g("fade", t_gaps + 0.2 * r, idle(fx(c), fy(r), FW, FH)))
fr.append(txt(fx(2) + FW + 12, fy(0) + 17, "gap of", 13, LIME, anchor="start", cls="fade", d=t_two, extra=' font-weight="600"'))
fr.append(txt(fx(2) + FW + 12, fy(0) + 33, "2 slots", 13, LIME, anchor="start", cls="fade", d=t_two, extra=' font-weight="600"'))
for r in range(3):
    fr.append(g("fade", t_lay + 0.3 * r, ring(fx(0), fy(r), 3 * FW + 2 * FG, FH, LW, 1.6)))
fr.append(block_labels(3, 16, t_lay, BLOCK_NAMES))
fr.append(txt(16, fy(3) + 25, "last", 13, MUT, anchor="start", cls="fade", d=t_last))
fr.append(g("pop", t_last, ring(fx(0), fy(3), FW, FH, LIME)))
fr.append(bold(180, 240, "3 × 3 + 1 = 10", 20, LW, cls="fade", d=t_nine + 0.4, code=True))
fr.append(caption("No schedule can be shorter.", t_short, y=280, fs=16))
assert (4 - 1) * (N + 1) + 1 == ANSWER
figs["TheFrame"] = "\n".join(fr)

# ---------- Fill the frame ----------
C = card("The other letters drop")
t_pour, t_b, t_c, t_d, t_stay, t_apart, t_no, t_ten = (
    at(C, "pour in"), at(C, "the two b"), at(C, "so do the"), at(C, "d takes one"), at(C, "stays empty"),
    at(C, "whole block apart"), at(C, "no rest is"), at(C, "answer is ten"))
FILLED = [["K", "B", "C"], ["K", "B", "C"], ["K", "D", None], ["K"]]
assert frame_rows(FILLED) == SCHED


ff = [block_labels(4, 16, 0.3, BLOCK_NAMES)]
for r in range(4):
    ff.append(chip(fx(0), fy(r), FW, FH, "K"))
for r in range(3):
    for c in (1, 2):
        ff.append(idle(fx(c), fy(r), FW, FH))
ff.append(g("out", t_d + 0.2, txt(300, 34, "to place", 13, MUT, cls="fade", d=0.3)))
tray = [("B", 0, 0), ("B", 1, 0), ("C", 0, 1), ("C", 1, 1), ("D", 0, 2)]
dest = [(0, 1), (1, 1), (0, 2), (1, 2), (2, 1)]
when = [t_b + 0.3, t_b + 0.9, t_c + 0.3, t_c + 0.9, t_d + 0.2]
for (t, i, row), (r, c), w in zip(tray, dest, when):
    sx, sy = 278 + i * 36, 46 + row * 40
    x, y = fx(c), fy(r)
    assert FILLED[r][c] == t
    # the chip waits in the tray, then leaves it and appears in its block
    ff.append(g("out", w, g("fade", t_pour + 0.1 * row, chip(sx, sy, 30, 32, t, 15))))
    ff.append(f'<g class="fade" style="--d:{w:.2f}s"><g class="move" style="--d:{w:.2f}s;--dx:{sx - x}px;--dy:{sy - y}px">{chip(x, y, FW, FH, t)}</g></g>')
ff.append(g("pop", t_stay, ring(fx(2), fy(2), FW, FH, CORAL)))
ff.append(g("pop", t_apart, ring(fx(1), fy(0), FW, FH, LIME) + ring(fx(1), fy(1), FW, FH, LIME)))
ff.append(g("fade", t_apart + 0.3, txt(302, 72, "B to B:", 13, LIME, extra=' font-weight="600"') + txt(302, 90, "3 slots", 13, LIME, extra=' font-weight="600"')))
ff.append(caption("The frame holds everything: 10", t_ten, y=270, fs=16))
figs["FillFrame"] = "\n".join(ff)

# ---------- Ties ----------
C = card("Letters tied for the most")
t_both, t_once, t_every, t_lastp, t_three, t_plus, t_11 = (
    at(C, "k and b both"), at(C, "c once"), at(C, "every block holds"), at(C, "the last part"),
    at(C, "three blocks of"), at(C, "plus two tied"), at(C, "makes eleven"))
TIED = [["K", "B", "C"], ["K", "B", None], ["K", "B", None], ["K", "B"]]
tied_seq = frame_rows(TIED)
check_rest(tied_seq, 2)
assert Counter(t for t in tied_seq if t) == Counter("KKKKBBBBC") and len(tied_seq) == least_interval("KKKKBBBBC", 2) == 11
tl = [txt(300, 34, "rest: 2", 14, LIME, cls="fade", d=0.3, extra=' font-weight="600"'),
      bold(300, 64, "K ×4", 15, LW, cls="pop", d=t_both, code=True), bold(300, 88, "B ×4", 15, LW, cls="pop", d=t_both + 0.25, code=True),
      bold(300, 112, "C ×1", 15, LW, cls="pop", d=t_once, code=True),
      block_labels(4, 16, 0.3, BLOCK_NAMES)]
for r, row in enumerate(TIED):
    for c, t in enumerate(row):
        if r < 3:
            d = t_every + 0.3 * r + 0.1 * c
        else:
            d = t_lastp + 0.25 * c
        tl.append(g("pop", d, slot(fx(c), fy(r), FW, FH, t)))
tl.append(g("pop", t_lastp + 0.6, ring(fx(0), fy(3), 2 * FW + FG, FH, LIME)))
tl.append(swap_text(180, 240, ["3 × 3", "3 × 3 + 2 = 11"], [t_three, t_plus], fs=20, final_fill=LIME))
tl.append(caption("Tied letters all sit at the end.", t_11 + 0.4, y=280, fs=16))
figs["TiedLetters"] = "\n".join(tl)

# ---------- No waiting ----------
C = card("With enough other tasks")
t_k, t_bc, t_d, t_rest, t_five, t_eight, t_wide, t_only, t_ans, t_take = (
    at(C, "k appears three"), at(C, "b and c twice"), at(C, "d once"), at(C, "a rest of"), at(C, "only five slots"),
    at(C, "eight tasks"), at(C, "widen the blocks"), at(C, "adds rest"), at(C, "answer is eight"), at(C, "take the bigger"))
WIDE = [["K", "B", "C"], ["K", "B", "C", "D"], ["K"]]
wide_seq = frame_rows(WIDE)
check_rest(wide_seq, 1)
assert Counter(wide_seq) == Counter("KKKBBCCD") and len(wide_seq) == least_interval("KKKBBCCD", 1) == 8
assert (3 - 1) * 2 + 1 == 5
WX0, WW = 78, 46


def wx(c):
    return WX0 + c * (WW + 6)


nw = [bold(16, 24, "K ×3   B ×2   C ×2   D ×1", 14, LW, anchor="start", cls="fade", d=t_k, code=True),
      bold(344, 24, "rest: 1", 14, LIME, anchor="end", cls="fade", d=t_rest)]
for r, name in enumerate(["block 1", "block 2", "last"]):
    nw.append(txt(16, fy(r, 44) + 25, name, 13, MUT, anchor="start", cls="fade", d=t_five - 0.2))
    nw.append(g("pop", t_five - 0.2 + 0.15 * r, chip(wx(0), fy(r, 44), WW, FH, "K")))
    if r < 2:
        nw.append(g("out", t_wide + 0.2 * r, g("fade", t_five + 0.2 * r, idle(wx(1), fy(r, 44), WW, FH))))
extra = [(r, c, t) for r, row in enumerate(WIDE) for c, t in enumerate(row) if c]
for i, (r, c, t) in enumerate(extra):
    nw.append(g("fade", t_wide + 0.25 * i, g("drop", t_wide + 0.25 * i, chip(wx(c), fy(r, 44), WW, FH, t))))
nw.append(txt(180, 208, "a wider block only means more rest ✓", 13, MUT, cls="fade", d=t_only))
nw.append(swap_text(180, 244, ["frame = 5, tasks = 8", "max(5, 8) = 8"], [t_eight, t_ans], fs=20, final_fill=LIME))
nw.append(caption("Take the bigger of the two.", t_take, y=282, fs=16))
figs["NoWaiting"] = "\n".join(nw)


# ---------- code cards ----------
def code_marks(lines, marks, y0, fs, lh):
    """A code window with a highlight bar that moves along with the narration.

    marks: list of (first_line, last_line, start_time), in order.
    """
    body = code_window(lines, y0=y0, fs=fs, lh=lh, d0=0.2)
    parts = body.split("\n")
    head, rest = parts[:2], parts[2:]
    bars = []
    for k, (a, b, t) in enumerate(marks):
        bar = g("fade", t, f'<rect x="14" y="{y0 + 44 + a * lh - fs - 1}" width="332" height="{(b - a + 1) * lh}" rx="4" fill="{MID}"/>')
        bars.append(bar if k == len(marks) - 1 else g("out", marks[k + 1][2] - 0.2, bar))
    return "\n".join(head + bars + rest)


HEAP_LINES = source_lines("least_interval_heap")
assert len(HEAP_LINES) == 15
C = card("The heap code goes")
marks = [(1, 1, at(C, "count each letter")), (2, 3, at(C, "in a heap")), (7, 9, at(C, "bring back")),
         (10, 11, at(C, "take the biggest")), (12, 13, at(C, "send the rest")), (6, 6, at(C, "stop when"))]
figs["CodeHeap"] = code_marks(HEAP_LINES, marks, y0=2, fs=12, lh=17)

FRAME_LINES = source_lines("least_interval")
assert len(FRAME_LINES) == 6
C = card("Counting alone gives")
t_cnt, t_big, t_share, t_build, t_ret = (at(C, "count each letter"), at(C, "find the biggest"), at(C, "how many letters"),
                                         at(C, "build the frame"), at(C, "return the bigger"))
cf = [code_marks(FRAME_LINES, [(1, 1, t_cnt), (2, 2, t_big), (3, 3, t_share), (4, 4, t_build), (5, 5, t_ret)], y0=8, fs=13, lh=22)]
cf.append(txt(16, 206, "for our nine tasks:", 13, MUT, anchor="start", cls="fade", d=t_big))
cf.append(bold(16, 232, "most = 4", 15, LW, anchor="start", cls="fade", d=t_big + 0.4, code=True))
cf.append(bold(140, 232, "tied = 1", 15, LW, anchor="start", cls="fade", d=t_share + 0.4, code=True))
cf.append(bold(16, 258, "frame = 3 × 3 + 1 = 10", 15, LW, anchor="start", cls="fade", d=t_build + 0.4, code=True))
cf.append(bold(16, 284, "max(9, 10) = 10", 15, LIME, anchor="start", cls="fade", d=t_ret + 0.6, code=True))
figs["CodeFrame"] = "\n".join(cf)

# ---------- The cost: bars ----------
C = card("From a million slots")
t_mil, t_reads, t_26, t_mem, t_never = (at(C, "over a million"), at(C, "counting reads"), at(C, "no more than"),
                                        at(C, "only those totals"), at(C, "never builds"))
count_work = 10_000 + 26
cb = [txt(16, 28, "10,000 copies of one letter, rest 100", 13, MUT, anchor="start", cls="fade", d=0.3),
      bold(16, 68, "heap loop", 15, CORAL, anchor="start", cls="fade", d=t_mil, code=False),
      f'<rect class="grow" style="--d:{t_mil:.2f}s" x="16" y="80" width="328" height="30" rx="4" fill="{CORAL}"/>',
      bold(344, 134, f"{WORST:,} turns", 16, CORAL, anchor="end", cls="fade", d=t_mil + 0.5, code=True),
      bold(16, 170, "counting", 15, LIME, anchor="start", cls="fade", d=t_reads, code=False),
      f'<rect class="grow" style="--d:{t_reads:.2f}s" x="16" y="182" width="{328 * count_work / WORST:.1f}" height="30" fill="{LIME}"/>',
      bold(344, 236, "about 10,000 steps", 16, LIME, anchor="end", cls="fade", d=t_26, code=True),
      txt(16, 262, "memory: 26 totals at most", 14, LW, anchor="start", cls="fade", d=t_mem),
      caption("No schedule is ever built.", t_never, y=288, fs=15)]
figs["CostBars"] = "\n".join(cb)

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
    assert not l.strip() or l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
