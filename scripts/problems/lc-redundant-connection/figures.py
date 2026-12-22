"""Generate the lc-redundant-connection short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-redundant-connection/figures.py src/components/shorts/figures/lc-redundant-connection

The traces and counts come from the tested module solution.py. The timings come from the narration's
word timings (public/shorts/lc-redundant-connection/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (CABLES, LOOP_CABLES, N, WRONG, find_steps, join_the_computers_wrong,  # noqa: E402
                      redundant_connection, removal_steps, removal_trace, search_steps, search_trace,
                      trim_dead_ends, trim_rounds, union_trace, worst_for_removal, worst_for_search)

OUT = sys.argv[1]
SLUG = "lc-redundant-connection"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits, c["text"])
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def codet(x, y, s, fs=14, fill=LW, anchor="middle"):
    return f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}" font-weight="600">{esc(s)}</text>'


def caption(text, d, y=288, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def during(t0, t1, body):
    """Shown from t0 until t1."""
    return g("out", t1, g("fade", t0, body))


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def panel(x, y, w, h, stroke=None, fill=P, rx=12):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


# ---------- the computers and cables ----------
R = 17
ALL = list(range(1, N + 1))
# the card network: the loop 2-3-4-5 is the square, 6-1 and 7 hang off it
POS = {6: (59, 40), 1: (131, 40), 2: (209, 40), 3: (301, 40), 7: (131, 122), 5: (209, 122), 4: (301, 122)}
TREE_CABLES = [e for e in CABLES if e != [2, 5]]
ANSWER = redundant_connection([list(e) for e in CABLES])
assert ANSWER == [2, 5] == trim_dead_ends([list(e) for e in CABLES])


def node(c, state="on", pos=POS, r=R, fs=16):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "dim": (P, MUT, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "ring": (G, LW, LIME)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + fs * 0.34:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{c}</text>')


def nodes(state="on", pos=POS, r=R, fs=16, which=ALL):
    return "".join(node(c, state, pos, r, fs) for c in which)


def ring(c, pos=POS, color=LIME, pad=5, r=R):
    x, y = pos[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def cable(a, b, pos=POS, color=LW, width=3, cls="", d=None, dash=False):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    path = f'M{x1:g} {y1:g} L{x2:g} {y2:g}'
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" stroke-linecap="round"/>')
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    da = ' stroke-dasharray="6 5"' if dash else ""
    return f'<path{a_} d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'


def cables(es=CABLES, pos=POS, color=LW, width=3):
    return "".join(cable(a, b, pos, color, width) for a, b in es)


def cut(a, b, pos=POS):
    """A taken-out cable: paint over the solid line, then a coral dashed one."""
    return cable(a, b, pos, G, 7) + cable(a, b, pos, CORAL, 2.5, dash=True)


def rl(e):
    return f"[{e[0]},{e[1]}]"


def chip(x, y, label, state="panel", w=46, h=26, fs=13):
    fill, ink, stroke = {"panel": (P, LW, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL), "off": (G, MUT, MID),
                         "loop": (MID, LIME, LIME)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.35:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text>')


def chx(i):
    return 10 + 49 * i


def chips(y, state="panel"):
    return "".join(chip(chx(i), y, rl(e), state) for i, e in enumerate(CABLES))


def verdict(x, y, w, h, word, sub, ok=True, d=0.0):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    return g("pop", d, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}"/>'
             + bold(x + w / 2, y + h / 2 - 2, word, 20, ink) + txt(x + w / 2, y + h / 2 + 18, sub, 13, ink))


figs = {}

# ---------- Cover ----------
cv = [cables(TREE_CABLES), cable(2, 5, color=CORAL, width=4, dash=True), nodes()]
cv.append(txt(10, 172, "cables, in list order", 13, MUT, anchor="start"))
for i, e in enumerate(CABLES):
    cv.append(g("fade", 0.3 + 0.1 * i, chip(chx(i), 182, rl(e), "bad" if e == ANSWER else "panel")))
cv.append(verdict(70, 224, 220, 62, "take out [2,5]", "a tree again", True, 1.2))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: a tree ----------
C = 2
t_nums = at(C, "Seven computers", default=0.2)
t_six = at(C, "Six cables", default=2.6)
t_any = at(C, "Any computer can", default=4.5)
t_noloop = at(C, "And there is no loop", default=7.0)
t_route = at(C, "only one route", default=8.5)
t_tree = at(C, "is called a tree", default=11.0)
p = []
for k, (a, b) in enumerate(TREE_CABLES):
    p.append(cable(a, b, POS, LW, 3, "draw", t_six + 0.3 * k))
p.append(during(t_any, t_noloop - 0.3, cables([[1, 6], [1, 2], [2, 3], [3, 4]], color=LIME, width=6)))
p.append(during(t_route, t_tree - 0.2, cables([[5, 7], [4, 5], [3, 4], [2, 3]], color=LIME, width=6)))
for k, c in enumerate(ALL):
    p.append(g("pop", t_nums + 0.12 * k, node(c)))
p.append(during(t_any, t_noloop - 0.3, node(6, "hit") + node(4, "hit") + bold(180, 190, "6 can reach 4", 16, LIME)))
p.append(during(t_route, t_tree - 0.2, node(7, "hit") + node(2, "hit") + bold(180, 190, "7 to 2: just one route", 16, LIME)))
p.append(g("up", t_any, panel(8, 212, 168, 44) + bold(92, 240, "all connected", 15, LIME)))
p.append(g("up", t_noloop, panel(184, 212, 168, 44) + bold(268, 240, "no loop", 15, LIME)))
p.append(g("fade", t_tree, caption("That is a tree.", 0, y=284)))
figs["TheTree"] = "\n".join(p)

# ---------- Card 3: the extra cable ----------
C = 3
t_add = at(C, "A seventh cable", default=0.3)
t_loop = at(C, "Now there is a loop", default=3.0)
t_on = at(C, "Take out a cable of", default=5.0)
t_again = at(C, "it is a tree again", default=7.0)
t_off = at(C, "Take out a cable outside", default=9.0)
t_cutoff = at(C, "a computer is cut off", default=11.5)
x3 = [cables(TREE_CABLES)]
x3.append(cable(2, 5, POS, CORAL, 3.4, "draw", t_add + 0.3))
x3.append(during(t_loop, t_on - 0.2, cables(LOOP_CABLES, color=LIME, width=6)))
x3.append(during(t_on + 0.2, t_off - 0.2, cut(3, 4)))
x3.append(g("fade", t_off + 0.3, cut(1, 6)))
x3.append(nodes())
x3.append(during(t_loop, t_on - 0.2, "".join(node(c, "hit") for c in (2, 3, 4, 5)) + bold(255, 86, "loop", 15, LIME)))
x3.append(g("fade", t_cutoff, node(6, "bad")))
x3.append(during(t_on + 0.2, t_off - 0.2, panel(8, 166, 344, 58) + bold(180, 190, "take out [3,4], on the loop", 15, LW)
                 + g("fade", t_again, bold(180, 214, "all 7 still connected, no loop", 14, LIME))))
x3.append(g("fade", t_off + 0.3, panel(8, 166, 344, 58) + bold(180, 190, "take out [1,6], off the loop", 15, LW)
            + g("fade", t_cutoff, bold(180, 214, "6 is cut off", 14, CORAL))))
x3.append(g("fade", t_add + 0.8, chip(154, 242, "[2,5]", "bad", 52)) + g("fade", t_add + 0.8, txt(146, 260, "the extra cable", 13, MUT, anchor="end")))
figs["TheExtra"] = "\n".join(x3)

# ---------- Card 4: the rules ----------
C = 4
t_list = at(C, "The cables come", default=0.2)
t_from1 = at(C, "numbered from one", default=2.0)
t_four = at(C, "Four cables", default=4.0)
t_any4 = at(C, "Any of them", default=6.5)
t_rule = at(C, "The rule is", default=8.5)
t_here = at(C, "Here that is", default=11.0)
t_big = at(C, "There can be", default=13.5)
r4 = [cables(), nodes()]
r4.append(txt(10, 172, "the list:", 13, MUT, anchor="start", cls="fade", d=t_list))
for i, e in enumerate(CABLES):
    r4.append(g("up", t_list + 0.1 * i, chip(chx(i), 180, rl(e))))
seq = [e for e in CABLES if e in LOOP_CABLES]
for k, e in enumerate(seq):
    t = t_four + 0.35 * k
    r4.append(g("fade", t, cable(*e, POS, LIME, 5)))
    r4.append(g("pop", t, chip(chx(CABLES.index(e)), 180, rl(e), "loop")))
r4.append(nodes())
r4.append(g("fade", t_any4, txt(180, 227, "4 cables on the loop", 14, LIME)))
r4.append(g("pop", t_here, chip(chx(CABLES.index(ANSWER)), 180, rl(ANSWER), "bad") + cable(2, 5, POS, CORAL, 5)
            + node(2) + node(5)))
r4.append(g("pop", t_rule, panel(8, 240, 168, 46, LIME) + bold(92, 260, "return the one", 13, LW) + bold(92, 278, "listed last", 15, LIME)))
r4.append(g("up", t_big, panel(184, 240, 168, 46) + bold(268, 260, "up to 1,000 cables", 13, LW) + txt(268, 278, "labels start at 1", 13, MUT)))
figs["TheRules"] = "\n".join(r4)

# ---------- Card 5: plug them in one at a time ----------
C = 5
t_forget = at(C, "Forget", default=0.2)
t_plug = at(C, "Plug the cables", default=2.5)
t_first = at(C, "At first", default=5.0)
t_some = at(C, "At some point", default=7.0)
t_which = at(C, "Which cable", default=9.0)
step = max((t_some - t_plug) / 4, 0.6)
o5 = []
for k, e in enumerate(CABLES[:4]):
    o5.append(cable(*e, POS, LW, 3, "draw", t_plug + step * k))
o5.append(nodes())
for i, e in enumerate(CABLES):
    o5.append(chip(chx(i), 182, rl(e), "off"))
    if i < 4:
        o5.append(g("pop", t_plug + step * i, chip(chx(i), 182, rl(e), "hit")))
o5.append(txt(10, 172, "cables, in list order", 13, MUT, anchor="start"))
o5.append(g("fade", t_first, txt(108, 232, "4 cables in: no loop", 14, LIME)))
o5.append(g("fade", t_some, txt(276, 232, "3 still waiting", 14, MUT)))
o5.append(g("pop", t_which, f'<rect x="8" y="246" width="344" height="40" rx="10" fill="{LIME}"/>' + bold(180, 272, "which cable makes a loop?", 16, G)))
figs["ThinkOrder"] = "\n".join(o5)

# ---------- Card 7: take out one cable, and check ----------
C = 7
t_end = at(C, "Start from the end", default=0.2)
t_a = at(C, "Take out five to seven", default=2.0)
t_a_r = at(C, "Seven is never", default=6.0)
t_b = at(C, "Take out one to six", default=8.0)
t_b_r = at(C, "six is lost", default=10.0)
t_c = at(C, "Take out two to five", default=11.5)
t_c_r = at(C, "Every computer is", default=13.0)
t_tree7 = at(C, "that is the answer", default=16.0)
tries = removal_trace(CABLES)
assert [(CABLES[i], lost) for i, lost in tries] == [([5, 7], [7]), ([1, 6], [6]), ([2, 5], [])]
T7 = [(t_a, t_a_r, t_b - 0.15), (t_b, t_b_r, t_c - 0.15), (t_c, t_c_r, None)]
r7 = [cables()]
for (idx, lost), (t0, tr, t1) in zip(tries, T7):
    body = cut(*CABLES[idx])
    r7.append(during(t0, t1, body) if t1 else g("fade", t0, body))
r7.append(nodes())
for (idx, lost), (t0, tr, t1) in zip(tries, T7):
    reached = [c for c in ALL if c not in lost]
    body = "".join(g("fade", tr - 0.9 + 0.12 * k, node(c, "hit")) for k, c in enumerate(reached))
    body += g("fade", tr, "".join(node(c, "bad") for c in lost))
    r7.append(g("out", t1, body) if t1 else body)
r7.append(txt(10, 160, "try from the end of the list", 13, MUT, anchor="start", cls="fade", d=t_end))
for i, e in enumerate(CABLES):
    r7.append(chip(chx(i), 168, rl(e)))
for (idx, lost), (t0, tr, t1) in zip(tries, T7):
    mark = chip(chx(idx), 168, rl(CABLES[idx]), "bad")
    r7.append(during(t0, t1, mark) if t1 else g("fade", t0, mark))
rows = [("without [5,7]: 7 not reached", False), ("without [1,6]: 6 not reached", False), ("without [2,5]: all 7 reached", True)]
for k, ((label, ok), (t0, tr, t1)) in enumerate(zip(rows, T7)):
    y = 204 + 28 * k
    r7.append(g("up", tr, panel(8, y, 344, 25, LIME if ok else None, rx=7)
                + bold(20, y + 17, "✓" if ok else "✗", 14, LIME if ok else CORAL, anchor="start")
                + bold(42, y + 17, label, 14, LW, anchor="start")))
r7.append(g("pop", t_tree7, bold(332, 279, "answer", 13, LIME, anchor="end")))
figs["TryRemove"] = "\n".join(r7)

# ---------- Card 8: the cost of trying every cable ----------
C = 8
t_each = at(C, "Each try lists", default=0.2)
t_put = at(C, "Put the loop", default=4.0)
t_tried = at(C, "almost every cable", default=6.0)
t_thou = at(C, "With a thousand", default=9.0)
WR = worst_for_removal(1000)
NTRIES = len(removal_trace(WR))
TOTAL1 = removal_steps(WR)
assert (NTRIES, TOTAL1) == (998, 1_497_499)
# the shape of the worst input: a triangle, then a long tail
TP = {1: (30, 30), 2: (30, 86), 3: (76, 58), 4: (122, 58), 5: (168, 58), 6: (214, 58), 7: (322, 58)}
r8 = [g("fade", t_put, cable(1, 2, TP, LIME, 3) + cable(2, 3, TP, LIME, 3) + cable(1, 3, TP, LIME, 3)
        + cable(3, 4, TP) + cable(4, 5, TP) + cable(5, 6, TP) + cable(6, 7, TP, MID, 3, dash=True))]
for c, lab in [(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5"), (6, "6"), (7, "1000")]:
    x, y = TP[c]
    r8.append(g("fade", t_put, f'<circle cx="{x}" cy="{y}" r="{21 if c == 7 else 14}" fill="{LW}"/>' + bold(x, y + 5, lab, 13 if c == 7 else 14, G)))
r8.append(g("fade", t_put + 0.5, txt(30, 118, "loop first", 13, LIME, anchor="start") + txt(214, 118, "then a long tail", 13, MUT)))
bars = [("try 1", t_each), ("try 2", t_each + 0.8), ("try 3", t_tried), (f"try {NTRIES}", t_tried + 1.2)]
for k, (lab, t) in enumerate(bars):
    y = 130 + 25 * k + (14 if k == 3 else 0)
    r8.append(g("fade", t, txt(8, y + 14, lab, 13, MUT, anchor="start")))
    r8.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="70" y="{y}" width="282" height="18" rx="4" fill="{CORAL}"/>')
    r8.append(g("fade", t + 0.5, bold(211, y + 14, "walk the whole network", 13, INK)))
r8.append(g("fade", t_tried + 0.8, bold(211, 209, "…", 16, MUT)))
r8.append(g("up", t_thou + 0.6, panel(8, 246, 344, 42, CORAL) + bold(180, 273, f"{TOTAL1:,} steps", 20, CORAL)))
figs["TryCost"] = "\n".join(r8)

# ---------- Card 9: search before plugging in ----------
C = 9
t_plug = at(C, "Now plug", default=0.2)
t_before = at(C, "Before each one", default=2.5)
t_four = at(C, "Four cables find", default=6.0)
t_two = at(C, "For two to five", default=9.0)
t_exists = at(C, "a route already exists", default=10.5)
t_via = at(C, "through three and four", default=12.0)
t_close = at(C, "That cable closes", default=13.5)
t_ret = at(C, "Return it", default=15.0)
ST = search_trace(CABLES)
assert [r for *_, r in ST][-1] == [2, 3, 4, 5]
gap = max((t_two - t_before) / 4, 0.9)
s9 = []
for k in range(4):
    s9.append(cable(*CABLES[k], POS, LW, 3, "draw", t_before + gap * k + gap * 0.45))
s9.append(g("fade", t_two, cable(2, 5, POS, LIME, 3, dash=True)))
for a, b in [(2, 3), (3, 4), (4, 5)]:
    s9.append(g("fade", t_exists + 0.4, cable(a, b, POS, LIME, 6)))
s9.append(g("fade", t_close, cable(2, 5, POS, CORAL, 4)))
s9.append(nodes())
for k in range(4):
    t0 = t_before + gap * k
    a, b = CABLES[k]
    s9.append(during(t0, t0 + gap - 0.1, ring(a) + ring(b)))
order = ST[4][2]
assert order == [2, 1, 3, 4, 5]
for j, c in enumerate(order):
    t = t_two + 0.3 + (t_exists + 0.5 - t_two) / len(order) * j
    s9.append(g("fade", t, node(c, "hit")))
s9.append(g("fade", t_two, ring(5, color=CORAL)))
s9.append(g("fade", t_close, node(2, "bad") + node(5, "bad")))
for i, e in enumerate(CABLES[:5]):
    t = t_before + gap * i if i < 4 else t_two
    s9.append(g("up", t, chip(chx(i), 160, rl(e))))
    if i < 4:
        s9.append(g("fade", t + gap * 0.5, chip(chx(i), 160, rl(e), "hit") + txt(chx(i) + 23, 204, "none", 12, MUT) + txt(chx(i) + 23, 220, "add", 13, LIME)))
s9.append(g("fade", t_close, chip(chx(4), 160, rl(ANSWER), "bad")))
s9.append(g("fade", t_exists, txt(chx(4) + 23, 204, "route", 13, CORAL)))
s9.append(g("fade", t_via, bold(180, 246, "route 2 - 3 - 4 - 5", 17, LIME)))
s9.append(g("pop", t_ret, f'<rect x="8" y="256" width="344" height="32" rx="10" fill="{CORAL}"/>' + bold(180, 278, "return [2,5]", 17, INK)))
figs["SearchFirst"] = "\n".join(s9)

# ---------- Card 10: the cost of searching ----------
C = 10
t_one = at(C, "It is one pass", default=0.2)
t_walk = at(C, "each search walks", default=2.0)
t_line = at(C, "On one long line", default=6.0)
t_half = at(C, "half a million", default=9.0)
t_ask = at(C, "All we ask", default=11.0)
WS = worst_for_search(1000)
TOTAL2 = search_steps(WS)
assert TOTAL2 == 500_500
c10 = []
SQ, SG = 22, 3
for k in range(5):
    y = 14 + k * 26
    t = t_one + 0.4 * k if k < 2 else t_walk + 0.5 * (k - 2)
    c10.append(txt(8, y + 16, f"search {k + 1}", 13, MUT, anchor="start", cls="fade", d=t))
    for j in range(k + 1):
        new = j == k
        c10.append(g("up", t + 0.04 * j, f'<rect x="{82 + j * (SQ + SG)}" y="{y}" width="{SQ}" height="{SQ}" rx="4" fill="{LIME if new else CORAL}"/>'))
c10.append(g("fade", t_walk + 0.6, txt(352, 30, "new", 13, LIME, anchor="end") + txt(352, 48, "walked before", 13, CORAL, anchor="end")))
c10.append(g("up", t_line, panel(8, 152, 344, 58, CORAL) + txt(180, 174, "a line of 1,000 computers", 13, MUT)))
c10.append(g("fade", t_half, bold(180, 199, f"{TOTAL2:,} visits", 21, CORAL)))
c10.append(g("pop", t_ask + 0.3, panel(8, 222, 344, 62, None, LIME) + bold(180, 248, "the only question:", 14, G)
             + bold(180, 272, "already connected?", 19, G)))
figs["SearchCost"] = "\n".join(c10)


# ---------- parent arrows ----------
def arrow(a, b, pos, color=LW, width=2.4, r=R):
    """A directed arrow a -> b, from circle edge to circle edge (a computer points to its parent)."""
    (x1, y1), (x2, y2) = pos[a], pos[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * (r + 2), y1 + uy * (r + 2)
    ex, ey = x2 - ux * (r + 3), y2 - uy * (r + 3)
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    return (f'<path d="M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/>')


# ---------- Card 11: the key idea ----------
C = 11
t_uf = at(C, "This is the union-find", default=0.2)
t_ptr = at(C, "Each computer points", default=5.0)
t_self = at(C, "One that points to itself", default=8.0)
t_names = at(C, "it names its group", default=10.0)
t_same = at(C, "Two computers with", default=11.5)
# the state after the first three cables of the walk
ST3 = union_trace(CABLES)[2]["parent"]
assert ST3[1:] == [1, 1, 1, 4, 4, 6, 7]
KP = {1: (92, 70), 2: (46, 158), 3: (138, 158), 4: (268, 70), 5: (268, 158)}
k11 = []
for c in (2, 3, 5):
    k11.append(g("fade", t_ptr + 0.2, arrow(c, ST3[c], KP)))
for c in KP:
    k11.append(g("pop", 0.2 + 0.1 * c, node(c, "on", KP)))
for c in (1, 4):
    x, y = KP[c]
    k11.append(g("fade", t_self, ring(c, KP) + bold(x, y - 32, "root", 14, LIME)))
k11.append(g("fade", t_names, txt(92, 196, "group 1", 14, LW) + txt(268, 196, "group 4", 14, LW)))
k11.append(during(t_same, t_same + 2.6, ring(2, KP, LIME, 9) + ring(3, KP, LIME, 9)))
k11.append(g("up", t_same, panel(8, 212, 344, 48) + bold(180, 242, "2 and 3: both root 1, connected", 15, LIME)))
k11.append(caption("Union-find, Coding Patterns part 23.", t_uf + 0.8, y=284, color=MUT))
figs["KeyIdea"] = "\n".join(k11)

# ---------- Card 12: why it works ----------
C = 12
t_one = at(C, "One extra cable", default=0.2)
t_last = at(C, "That loop appears", default=2.6)
t_every = at(C, "Every cable before", default=6.0)
t_first = at(C, "So the first cable", default=9.0)
SQP = {2: (132, 34), 3: (228, 34), 4: (228, 116), 5: (132, 116)}
w12 = []
for a, b in LOOP_CABLES:
    w12.append(cable(a, b, SQP, MID, 3, dash=True))
w12.append("".join(node(c, "on", SQP) for c in SQP))
step = max((t_every - t_last) / 4, 0.7)
loop_t = []
for k, e in enumerate(LOOP_CABLES):
    t = t_last + step * k
    loop_t.append(t)
    w12.insert(len(LOOP_CABLES) + k, g("fade", t, cable(*e, SQP, CORAL if k == 3 else LIME, 5)))
counts = [bold(302, 70, f"{k}/4", 24, CORAL if k == 4 else LIME) for k in range(5)]
w12.append(staged(counts, [None] + loop_t))
w12.append(txt(302, 94, "loop cables", 13, MUT) + txt(302, 110, "plugged in", 13, MUT))
w12.append(g("fade", t_one, bold(58, 70, "one loop", 15, LW) + txt(58, 92, "only", 13, MUT)))
w12.append(txt(10, 170, "read in list order", 13, MUT, anchor="start"))
for i, e in enumerate(CABLES):
    w12.append(chip(chx(i), 178, rl(e), "panel"))
    if e in LOOP_CABLES:
        t = loop_t[LOOP_CABLES.index(e)]
        w12.append(g("fade", t, chip(chx(i), 178, rl(e), "bad" if e == ANSWER else "loop")))
w12.append(g("fade", t_every + 0.4, txt(chx(0) + 23, 232, "joins", 12, MUT) + "".join(
    txt(chx(i) + 23, 232, "joins", 12, MUT) for i in (1, 2, 3))))
w12.append(g("fade", t_first, txt(chx(4) + 23, 232, "repeat", 12.5, CORAL)))
w12.append(g("pop", t_first + 0.8, panel(8, 244, 344, 44, None, LIME) + bold(180, 263, "first repeated root", 14, G)
             + bold(180, 281, "= last listed cable of the loop", 14, G)))
figs["WhyLast"] = "\n".join(w12)

# ---------- Cards 13 and 14: the walks ----------
FP = {1: (98, 40), 6: (176, 40), 7: (236, 40), 2: (38, 118), 3: (98, 118), 4: (176, 118), 5: (176, 194)}
TRACE = union_trace(CABLES)
CW, CX0, CY = 40, 58, 252


def walk_scene(first, last, steps, pre_parent):
    """Cables first..last-1 of the trace. steps[k] has times: start, roots, join, halve.
    pre_parent: the parent list before the first of these cables."""
    out = []
    evs = TRACE[first:last]
    # arrows that stand before this card
    moved = {}                                          # child -> [(time, parent)]
    for c in ALL:
        moved[c] = [(None, pre_parent[c])]
    for st, ev in zip(steps, evs):
        for x, old, new in ev["halved"]:
            moved[x].append((st["halve"], new))
        for c in ALL:
            if ev["parent"][c] != moved[c][-1][1]:
                moved[c].append((st["join"], ev["parent"][c]))
    for c in ALL:
        hist = moved[c]
        for i, (t, par) in enumerate(hist):
            if par == c:
                continue
            body = arrow(c, par, FP, LIME if t is not None else LW)
            if t is not None:
                body = g("fade", t, body)
            if i + 1 < len(hist):
                body = g("out", hist[i + 1][0] - 0.3, body)
            out.append(body)
    out.append("".join(node(c, "on", FP) for c in ALL))
    # a lime ring on every root; it leaves when the computer gets a parent
    for c in ALL:
        if pre_parent[c] == c:
            gone = next((t for t, par in moved[c][1:] if par != c), None)
            out.append(g("out", gone, ring(c, FP, LIME, 4)) if gone else ring(c, FP, LIME, 4))
    # the list of cables down the right side
    out.append(txt(321, 14, "cables", 12, MUT))
    for i, e in enumerate(CABLES):
        y = 20 + i * 29
        out.append(chip(294, y, rl(e), "panel" if i >= first else "off", 54, 25))
        if i < first:
            out.append(txt(284, y + 17, "✓", 13, LIME))
    for k, (st, ev) in enumerate(zip(steps, evs)):
        i = first + k
        y = 20 + i * 29
        col = "bad" if ev["same"] else "hit"
        if ev["same"]:
            out.append(g("fade", st["start"], chip(294, y, rl(CABLES[i]), col, 54, 25)))
        else:
            nxt = steps[k + 1]["start"] if k + 1 < len(steps) else st["join"] + 1.2
            out.append(during(st["start"], nxt - 0.15, chip(294, y, rl(CABLES[i]), col, 54, 25)))
            out.append(g("fade", st["join"] + 0.2, txt(284, y + 17, "✓", 13, LIME)))
        t_out = steps[k + 1]["start"] - 0.2 if k + 1 < len(steps) else None
        a, b = ev["a"], ev["b"]
        rcol = CORAL if ev["same"] else LIME
        marks = ring(a, FP, rcol, 9) + ring(b, FP, rcol, 9)
        line = bold(150, 232, f"[{a},{b}]: roots {ev['ra']} and {ev['rb']}", 15, CORAL if ev["same"] else LW)
        if t_out:
            out.append(during(st["start"], t_out, marks))
            out.append(during(st["roots"], t_out, line))
        else:
            if not ev["same"]:
                out.append(during(st["start"], st["join"] + 1.0, marks))
            else:
                out.append(g("fade", st["start"], marks))
            out.append(g("fade", st["roots"], line))
    # the parent row
    out.append(txt(8, CY + 19, "parent", 12, MUT, anchor="start"))
    for c in ALL:
        x = CX0 + (c - 1) * CW
        out.append(txt(x + CW / 2, CY - 4, str(c), 12, MUT))
        out.append(f'<rect x="{x + 2}" y="{CY}" width="{CW - 4}" height="28" rx="6" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
        hist = moved[c]
        out.append(staged([codet(x + CW / 2, CY + 20, str(par), 15) for _, par in hist], [t for t, _ in hist]))
        for t, _ in hist[1:]:
            out.append(during(t, t + 0.9, f'<rect x="{x + 2}" y="{CY}" width="{CW - 4}" height="28" rx="6" fill="{LIME}" opacity=".55"/>'))
    return "\n".join(out)


START = list(range(N + 1))
C = 13
S13 = [dict(start=at(C, "Cable one to two", default=3.0), roots=at(C, "different roots", default=4.0), join=at(C, "so two points", default=5.0)),
       dict(start=at(C, "Four to five", default=6.5), roots=at(C, "Four to five", default=6.5) + 0.4, join=at(C, "five points", default=7.8)),
       dict(start=at(C, "Two to three", default=9.5), roots=at(C, "Two to three", default=9.5) + 0.4, join=at(C, "three points", default=10.8)),
       dict(start=at(C, "Then three to four", default=12.5), roots=at(C, "Their roots are", default=13.8), join=at(C, "so four points", default=16.5))]
for k in range(1, 4):
    assert not MAN or S13[k]["start"] >= S13[k - 1]["join"] + 0.3, ("walk too fast", k, S13)
w13 = walk_scene(0, 4, S13, START)
w13 += "\n" + during(at(C, "Every computer starts", default=0.2), S13[0]["start"] - 0.3, bold(150, 232, "every computer is a root", 15, LIME))
w13 += "\n" + during(at(C, "The smaller group", default=15.0), S13[3]["join"] + 1.6, txt(232, 160, "smaller", 13, LIME))
figs["WalkJoin"] = w13

C = 14
t_two = at(C, "Now cable two to five", default=0.2)
t_2 = at(C, "Two climbs to root one", default=2.0)
t_5 = at(C, "Five climbs to four", default=4.0)
t_51 = at(C, "then to one", default=5.5)
t_short = at(C, "its path gets shorter", default=6.5)
t_both = at(C, "Both roots are one", default=9.0)
t_ret = at(C, "Return two to five", default=12.0)
t_never = at(C, "The last two", default=14.0)
S14 = [dict(start=t_two, roots=t_both, join=t_both, halve=t_short + 0.4)]
pre = TRACE[3]["parent"]
w14 = walk_scene(4, 5, S14, pre)
assert TRACE[4]["climb_a"] == [2, 1] and TRACE[4]["climb_b"] == [5, 4, 1]


def hop(a, b, t0, t1):
    return during(t0, t1, arrow(a, b, FP, LIME, 5))


w14 += "\n" + hop(2, 1, t_2 + 0.3, t_5 - 0.2) + "\n" + hop(5, 4, t_5 + 0.3, t_short) + "\n" + hop(4, 1, t_51 + 0.2, t_short)
w14 += "\n" + during(t_2, t_5 - 0.2, ring(2, FP, LIME, 9) + bold(150, 232, "from 2: up to root 1", 15, LIME))
w14 += "\n" + during(t_5, t_short - 0.1, bold(150, 232, "from 5: 4, then 1", 15, LIME))
w14 += "\n" + during(t_short + 0.3, t_both - 0.2, bold(150, 232, "5 now points straight at 1", 15, LIME))
w14 += "\n" + g("fade", t_both, ring(1, FP, CORAL, 9))
w14 += "\n" + g("pop", t_ret, f'<rect x="4" y="162" width="124" height="40" rx="10" fill="{CORAL}"/>' + bold(66, 188, "return [2,5]", 15, INK))
w14 += "\n" + g("fade", t_never, "".join(txt(276, 20 + i * 29 + 17, "✗", 13, MUT) for i in (5, 6)) + txt(321, 233, "never read", 12, MUT))
figs["WalkLoop"] = w14

# ---------- Code cards: built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(first, last, after="def redundant_connection(edges):"):
    i = SRC.index(first, SRC.index(after))
    j = SRC.index(last, i)
    return [l_ for l_ in SRC[i:j + 1] if l_.strip()]


def colour(line):
    parts = re.split(r"(\s+)", line)
    merged = []
    for p_ in parts:
        c = K if p_ in KW else W
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + p_, c)
        else:
            merged.append((p_, c))
    return merged


def code_window(lines, y0=10, lh=24, hl=()):
    base = min(len(l_) - len(l_.lstrip()) for l_ in lines)
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 270, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, l_ in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 20 + 16 * ((len(l_) - len(l_.lstrip()) - base) // 4)
        s = l_.strip()
        assert x + 7.85 * len(s) <= 348, ("code line too wide", s, x + 7.85 * len(s))
        for i_hl, t in hl:
            if i == i_hl:
                out.append(f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y - 16}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour(s))
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="13" fill="{LW}">{spans}</text>')
    return "\n".join(out)


CF = src_slice("def redundant_connection(edges):", "        return x")
assert len(CF) == 8, CF
C = 15
figs["CodeFind"] = (code_window(CF, y0=12, lh=25, hl=[(1, at(C, "Every computer starts", default=0.5)),
                                                    (5, at(C, "On the way", default=8.0))])
                    + "\n" + caption("Each step also shortens the path.", at(C, "On the way", default=8.0) + 0.5, y=274, color=MUT))

CC = src_slice("    for a, b in edges:", "        size[ra] += size[rb]")
assert len(CC) == 8, CC
C = 16
figs["CodeCables"] = (code_window(CC, y0=12, lh=25, hl=[(2, at(C, "If they match", default=3.0)), (3, at(C, "If they match", default=3.0)),
                                                    (6, at(C, "Otherwise put", default=6.0))])
                      + "\n" + caption("Same root: that is the answer.", at(C, "If they match", default=3.0) + 0.6, y=274, color=MUT))

# ---------- Card 17: the cost ----------
C = 17
t_take = at(C, "Taking cables out", default=0.2)
t_srch = at(C, "Searching first", default=4.5)
t_uf = at(C, "Union-find needs", default=8.0)
t_two = at(C, "With the two shortcuts", default=11.0)
calls, follows = find_steps(WS)
TOTAL3 = calls + follows
assert (calls, follows, TOTAL3) == (2000, 999, 2999)
c17 = [txt(8, 20, "1,000 cables, on hard inputs", 13, MUT, anchor="start")]
for y, label, total, unit, col, t in [(34, "take out, then check", TOTAL1, "steps", CORAL, t_take),
                                      (96, "search before adding", TOTAL2, "visits", CORAL, t_srch),
                                      (158, "union-find", TOTAL3, "steps", LIME, t_uf)]:
    w = max(344 * total / TOTAL1, 3)
    c17.append(g("fade", t, txt(8, y + 12, label, 14, LW, anchor="start") + bold(352, y + 12, f"{total:,} {unit}", 14, col, anchor="end")))
    c17.append(f'<rect class="grow" style="--d:{t + 0.3:.2f}s" x="8" y="{y + 20}" width="{w:.1f}" height="24" rx="2" fill="{col}"/>')
c17.append(g("fade", t_uf + 0.6, txt(352, 208, f"{calls:,} finds + {follows:,} pointer hops", 12, MUT, anchor="end")))
c17.append(g("pop", t_two + 0.4, panel(8, 220, 344, 62, LIME) + bold(180, 246, "smaller under bigger, short paths", 14, LW)
             + bold(180, 270, "find: nearly constant on average", 14, LIME)))
figs["Cost"] = "\n".join(c17)

# ---------- Card 18: cut the dead ends ----------
C = 18
t_dead = at(C, "A computer with one cable", default=0.2)
t_67 = at(C, "Six and seven go", default=4.0)
t_1 = at(C, "Now one has", default=6.0)
t_left = at(C, "What is left", default=9.0)
t_ret = at(C, "Return its last", default=11.0)
t_fast = at(C, "This is fast", default=13.0)
rounds, left = trim_rounds(CABLES)
assert rounds == [[6, 7], [1]] and left == [2, 3, 4, 5]
r18 = [cables()]
r18.append(g("fade", t_67 + 0.5, cut(1, 6) + cut(5, 7)))
r18.append(g("fade", t_1 + 1.3, cut(1, 2)))
r18.append(g("fade", t_left, cables(LOOP_CABLES, color=LIME, width=6)))
r18.append(g("fade", t_ret, cable(2, 5, POS, CORAL, 6)))
r18.append(nodes())
r18.append(during(t_dead + 0.8, t_67 + 0.3, ring(6, color=CORAL) + ring(7, color=CORAL)))
r18.append(g("fade", t_67 + 0.5, node(6, "dim") + node(7, "dim")))
r18.append(during(t_1, t_1 + 1.2, ring(1, color=CORAL)))
r18.append(g("fade", t_1 + 1.3, node(1, "dim")))
r18.append(g("fade", t_left, "".join(node(c, "hit") for c in left)))
r18.append(g("fade", t_ret, node(2, "bad") + node(5, "bad")))
r18.append(txt(10, 172, "loop cables, in list order", 13, MUT, anchor="start", cls="fade", d=t_left))
for i, e in enumerate(CABLES):
    r18.append(chip(chx(i), 180, rl(e), "off"))
    if e in LOOP_CABLES:
        r18.append(g("fade", t_left + 0.3, chip(chx(i), 180, rl(e), "loop")))
r18.append(g("pop", t_ret, chip(chx(CABLES.index(ANSWER)), 180, rl(ANSWER), "bad")))
r18.append(g("pop", t_ret + 0.6, f'<rect x="8" y="220" width="344" height="32" rx="10" fill="{CORAL}"/>' + bold(180, 242, "return [2,5]", 17, INK)))
r18.append(g("fade", t_fast, caption("Each cable is cut at most once.", 0, y=280, color=MUT)))
figs["TrimEnds"] = "\n".join(r18)

# ---------- Card 19: watch out ----------
C = 19
t_slip = at(C, "A common slip", default=0.2)
t_13 = at(C, "Cable one to three", default=3.0)
t_23 = at(C, "Cable two to three", default=6.0)
t_forget = at(C, "forgets one", default=8.0)
t_12 = at(C, "Then one to two", default=9.5)
t_missed = at(C, "the loop is missed", default=11.5)
t_right = at(C, "Always join root", default=13.0)
assert join_the_computers_wrong([list(e) for e in WRONG]) is None and redundant_connection([list(e) for e in WRONG]) == [1, 2]
WL = {1: (38, 82), 2: (138, 82), 3: (88, 156)}
WR_ = {c: (x + 176, y) for c, (x, y) in WL.items()}
w19 = [panel(4, 8, 172, 216, CORAL), panel(184, 8, 172, 216, LIME)]
w19.append(bold(90, 32, "join computers", 14, CORAL) + bold(270, 32, "join roots", 14, LIME))
w19.append(txt(180, 246, "cables: [1,3], [2,3], [1,2]", 14, LW, extra=' class="code"'))
# wrong side: parent[b] = a
w19.append(during(t_13 + 0.6, t_23 + 0.4, arrow(3, 1, WL, LW)))
w19.append(g("fade", t_forget + 0.2, cable(3, 1, WL, CORAL, 2.5, dash=True) + bold(58, 118, "✗", 17, CORAL)))
w19.append(g("fade", t_23 + 0.8, arrow(3, 2, WL, LW)))
w19.append(g("fade", t_12 + 0.8, arrow(2, 1, WL, LW)))
w19.append("".join(node(c, "on", WL) for c in WL))
w19.append(g("fade", t_missed, bold(90, 188, "[1,2] looks new", 13, LW) + bold(90, 208, "loop missed", 14, CORAL)))
# right side: join root to root
w19.append(g("fade", t_right, arrow(3, 1, WR_, LIME)))
w19.append(g("fade", t_right + 0.5, arrow(2, 1, WR_, LIME)))
w19.append("".join(node(c, "on", WR_) for c in WR_))
w19.append(g("fade", t_right + 1.0, bold(270, 188, "[1,2]: both root 1", 13, LW) + bold(270, 208, "loop found", 14, LIME)))
w19.append(g("fade", t_slip + 0.4, codet(90, 58, "parent[b] = a", 13, CORAL)))
w19.append(g("fade", t_right, codet(270, 58, "parent[rb] = ra", 13, LIME)))
w19.append(g("fade", t_right + 1.4, caption("Find both roots first.", 0, y=280)))
figs["WatchOut"] = "\n".join(w19)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[^>]+>", body):
        assert tag.count(" class=") <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
