"""Generate the subsets short's figures (inner SVG only, no braces).
Walk timings come from the narration's word timings in public/shorts/subsets/audio/manifest.json
(fallback values are used before narration exists)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from subsets import subsets, subsets_with_dups  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
EX = [2, 5, 8]
DUP_IN = [5, 2, 5]
DUP = sorted(DUP_IN)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            d = hl_d[i] if hl_d else d0 + 0.15 * len(lines) + 0.3
            out.append(f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def move(inner, d, dx, dy):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'


def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, anchor="middle", weight="600"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else (fill[k] if isinstance(fill, list) else fill)
        t_el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            t_el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{t_el}</g>'
        parts.append(t_el)
    return "\n".join(parts)


def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


# ---------- Narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", "subsets", "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def at(title, phrase, nth=0, default=0.0, end=False):
    """Start time (or end time) of the nth occurrence of phrase in the card that starts with title."""
    for c in CARDS:
        if c["text"].startswith(title):
            toks = [norm(w) for w in c["text"].split()]
            if len(toks) != len(c["words"]):
                break
            p = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(toks) - len(p) + 1) if toks[i:i + len(p)] == p]
            if len(hits) > nth:
                i = hits[nth]
                return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]
            raise SystemExit(f"phrase not found: {title!r} {phrase!r} {nth}")
    return default


# ---------- Subset chips in a 4-column grid ----------
CW, CH, CGX, CGY, GX0 = 78, 40, 8, 12, 12


def lab(s):
    return "[" + ",".join(map(str, s)) + "]" if s else "[ ]"


def gpos(k, y0):
    return GX0 + (k % 4) * (CW + CGX), y0 + (k // 4) * (CH + CGY)


def chip(x, y, label, state="on", fs=14):
    return cell(x, y, CW, CH, label, state, fs)


def plan(nums, dups):
    """Replays the tested algorithm and records each round: (num, [(src, dst), ...]).
    The result is checked against the tested functions."""
    nums = sorted(nums) if dups else list(nums)
    result, rounds, new_start = [[]], [], 0
    for k, num in enumerate(nums):
        start = new_start if (dups and k > 0 and num == nums[k - 1]) else 0
        new_start = len(result)
        pairs = []
        for i in range(start, new_start):
            pairs.append((i, len(result)))
            result.append(result[i] + [num])
        rounds.append((num, pairs))
    assert result == (subsets_with_dups(nums) if dups else subsets(nums))
    return result, rounds


def grow(final, rounds, times, y0, first=0, t_start=None, skip_dim=False, prev_lime=True):
    """Animate rounds[first:] at times[k]. Chips made before round `first` are drawn from the start
    (or fade in at t_start). Each copy appears on its source, slides to its place, then the number joins it.
    The chips made in the latest round are lime until the next round starts."""
    born, src = {0: -1}, {}
    for r, (num, pairs) in enumerate(rounds):
        for s, d in pairs:
            born[d], src[d] = r, s
    # lime leaves when the next round starts; in a repeat round (copies start past 0) it stays until the copies land
    rep = {r: bool(rounds[r][1]) and rounds[r][1][0][0] > 0 for r in range(len(rounds))}
    nxt = {r: (times[r + 1] + (0.6 if rep[r + 1] else 0) if r + 1 < len(rounds) else None) for r in range(len(rounds))}
    out = []
    for k, s in enumerate(final):
        x, y = gpos(k, y0)
        r = born[k]
        if r < first:
            body = chip(x, y, lab(s))
            if prev_lime and r == first - 1 and r >= 0:  # newest before the animated rounds: lime until the next round
                lime = chip(x, y, lab(s), "hit")
                body += f'<g class="out" style="--d:{times[first] + (0.6 if rep[first] else 0):.2f}s">{lime}</g>' if first < len(rounds) else lime
            out.append(f'<g class="fade" style="--d:{t_start:.2f}s">{body}</g>' if t_start is not None else body)
            continue
        t = times[r]
        ta = t + 0.6
        old = final[src[k]]
        body = (f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" fill="{LW}"/>')
        lime = f'<rect class="fade" style="--d:{ta:.2f}s" x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" fill="{LIME}"/>'
        body += f'<g class="out" style="--d:{nxt[r]:.2f}s">{lime}</g>' if nxt[r] else lime
        body += swap_text(x + CW / 2, y + CH / 2 + 5, [lab(old), lab(s)], [t, ta], fs=14, fill=G)
        sx, sy = gpos(src[k], y0)
        out.append(f'<g class="fade" style="--d:{t:.2f}s">{move(body, t + 0.12, sx - x, sy - y)}</g>')
    if skip_dim:  # in a repeat round, dim the older chips that are skipped
        for r, (num, pairs) in enumerate(rounds):
            if r < first or not pairs or pairs[0][0] == 0:
                continue
            for k in range(pairs[0][0]):
                x, y = gpos(k, y0)
                dim = f'<rect class="fade" style="--d:{times[r]:.2f}s" x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" fill="{G}" opacity=".6"/>'
                out.append(f'<g class="out" style="--d:{times[r] + 1.6:.2f}s">{dim}</g>')
    return "\n".join(out)


def nums_row(vals, y, times=None, w=44, h=40, fs=18, d=None):
    """The input numbers. With times, the number being added turns lime, then dims once its round is done."""
    x0 = 180 - (len(vals) * w + (len(vals) - 1) * 8) / 2
    out = []
    for i, v in enumerate(vals):
        x = x0 + i * (w + 8)
        out.append(cell(x, y, w, h, v, "on", fs))
        if times:
            hit = cell(x, y, w, h, v, "hit", fs)
            if i + 1 < len(times):
                out.append(f'<g class="out" style="--d:{times[i + 1]:.2f}s"><g class="fade" style="--d:{times[i]:.2f}s">{hit}</g></g>')
                out.append(f'<g class="fade" style="--d:{times[i + 1]:.2f}s">{cell(x, y, w, h, v, "off", fs)}</g>')
            else:
                out.append(f'<g class="fade" style="--d:{times[i]:.2f}s">{hit}</g>')
    body = "\n".join(out)
    return f'<g class="fade" style="--d:{d:.2f}s">{body}</g>' if d is not None else body


figs = {}
K, W = LIME, LW
FULL, ROUNDS = plan(EX, False)
DFULL, DROUNDS = plan(DUP, True)
NAIVE, NROUNDS = plan(DUP, False)
assert len(FULL) == 8 and len(DFULL) == 6 and len(NAIVE) == 8

# Cover: the finished list for 2, 5, 8; the copies 8 made are lime.
figs["Cover"] = "\n".join([
    nums_row(EX, 22),
    txt(180, 90, "each number doubles the list", 13, MUT),
    "\n".join(chip(*gpos(k, 104), lab(s), "hit" if k >= 4 else "on") for k, s in enumerate(FULL)),
    txt(180, 230, "1 → 2 → 4 → 8", 20, LIME, extra=' font-weight="600" class="code"'),
])

# 2. The question: some subsets, and how many?
samples = [([2, 8], 0.9), ([5], 1.3), ([], 1.7), ([2, 5, 8], 2.1)]
q = [nums_row(EX, 20, d=0.2), txt(180, 84, "a subset picks some, all, or none", 13, MUT, cls="fade", d=0.5)]
for k, (s, d) in enumerate(samples):
    x, y = gpos(k, 100)
    q.append(f'<g class="pop" style="--d:{d:.2f}s">{chip(x, y, lab(s))}</g>')
q.append(f'<g class="pop" style="--d:2.7s"><rect x="70" y="164" width="220" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
         f'<text x="180" y="200" text-anchor="middle" font-size="20" font-weight="600" fill="{LW}">How many subsets<tspan fill="{LIME}">?</tspan></text></g>')
q.append(caption("None missing, none twice.", 3.3, y=262))
figs["TheQuestion"] = "\n".join(q)

# 3. The obvious way: one loop per size.
by = []
TB = "Picking by size needs"
sizes = [("1 loop", [[2], [5], [8]]), ("2 nested loops", [[2, 5], [2, 8], [5, 8]]), ("3 nested loops", [[2, 5, 8]])]
for k, (name, subs) in enumerate(sizes):
    y = 8 + k * 64
    d = [at(TB, "Pick the single", 0, 0.3), at(TB, "Pick the pairs", 0, 1.2), at(TB, "Triples", 0, 2.1)][k]
    bars = "".join(f'<rect x="{20 + 8 * j}" y="{y + 30 + 7 * j}" width="{40 - 8 * j}" height="4" rx="2" fill="{LIME}"/>' for j in range(k + 1))
    chips = "".join(cell(126 + i * 76, y + 12, 70, 34, lab(s), "on", 13) for i, s in enumerate(subs))
    by.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"/>'
              f'<text x="20" y="{y + 22}" font-size="13" font-weight="600" fill="{LW}">{esc(name)}</text>{bars}{chips}</g>')
by.append(f'<g class="up" style="--d:{at(TB, "With n", 0, 3.0):.2f}s"><rect x="8" y="202" width="344" height="44" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="180" y="230" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">n numbers: n nested loops ✗</text></g>')
by.append(caption("The code changes with n.", at(TB, "and you cannot", 0, 3.6), y=276, color=MUT))
figs["BySize"] = "\n".join(by)

# 4. Think first: the four subsets of 2 and 5, then 8 arrives.
four = subsets([2, 5])
TO = "What does one more number change?"
t_have, t_eight, t_new = at(TO, "Say you", 0, 0.4), at(TO, "Now eight", 0, 1.4), at(TO, "What new", 0, 2.0)
om = [txt(180, 26, "every subset of 2 and 5", 13, MUT, cls="fade", d=t_have)]
om += [f'<g class="up" style="--d:{t_have + 0.3 + 0.2 * k:.2f}s">{chip(*gpos(k, 40), lab(s))}</g>' for k, s in enumerate(four)]
om += [f'<g class="fade" style="--d:{t_new:.2f}s"><rect x="{gpos(k, 40)[0]}" y="{gpos(k, 40)[1]}" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="5 4"/>'
       f'<text x="{gpos(k, 40)[0] + CW / 2:g}" y="{gpos(k, 40)[1] + 26}" text-anchor="middle" font-size="16" font-weight="600" fill="{MUT}">?</text></g>' for k in range(4, 8)]
om.append(f'<g class="fade" style="--d:{t_eight:.2f}s"><g class="drop" style="--d:{t_eight:.2f}s">{cell(156, 160, 48, 48, 8, "hit")}</g></g>')
om.append(txt(180, 232, "eight arrives", 13, MUT, cls="fade", d=t_eight + 0.2))
om.append(caption("What new subsets can 8 make?", t_new + 0.6, y=270))
figs["OneMore"] = "\n".join(om)

# 5. The idea: copy the four and add 8.
TC = "Copy every subset"
t_copy, t_keep, t_dbl = at(TC, "Copy", 1, 1.0), at(TC, "Keep", 0, 0.6), at(TC, "The list doubles", 0, 3.0)
figs["CopyAdd"] = "\n".join([
    nums_row([2, 5, 8], 14, times=None),
    f'<g class="fade" style="--d:{t_copy:.2f}s">{cell(180 - 22 + 52, 14, 44, 40, 8, "hit")}</g>',
    grow(FULL, ROUNDS, [0, 0, t_copy], 74, first=2, prev_lime=False),
    txt(180, 210, "4 old subsets stay", 14, LW, extra=' font-weight="600"', cls="fade", d=t_keep),
    txt(180, 234, "4 copies get an 8", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_copy + 1.0),
    caption("4 becomes 8.", t_dbl, y=272),
])

# 6. Why it works: sort the 8 subsets into "no 8" and "has 8"; each one with 8 sits under its old one.
order = sorted(FULL, key=lambda s: (len(s), s))  # listed by size first
t_sort = at("A subset either has", "A subset without", 0, 1.0)
t_with = at("A subset either has", "A subset with", 0, 3.0)
ww = [f'<g class="out" style="--d:{t_sort:.2f}s">' + txt(180, 16, "all 8 subsets, by size", 13, MUT, cls="fade", d=0.1) + '</g>']
for i, s in enumerate(order):
    k = FULL.index(s)
    fx, fy = gpos(k % 4, 136 if 8 not in s else 210)
    ix, iy = gpos(i, 24)
    state = "hit" if 8 in s else "on"
    d = (t_sort if 8 not in s else t_with) + 0.1 * (k % 4)
    ww.append(f'<g class="fade" style="--d:{0.2 + 0.08 * i:.2f}s">{move(chip(fx, fy, lab(s), state), d, ix - fx, iy - fy)}</g>')
ww.append(txt(12, 128, "without 8: the old ones", 13, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_sort + 0.6))
for k in range(4):
    x = gpos(k, 0)[0] + CW / 2
    ww.append(f'<g class="fade" style="--d:{t_with + 0.7 + 0.1 * k:.2f}s"><path d="M{x:g} 180 V204 m-5 -6 l5 6 l5 -6" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round"/>'
              f'<text x="{x + 9:g}" y="197" font-size="13" font-weight="600" fill="{LIME}">+8</text></g>')
ww.append(txt(12, 268, "with 8: an old one plus 8", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_with + 0.6))
ww.append(caption("Each subset made exactly once.", t_with + 2.0, y=290))
figs["WithWithout"] = "\n".join(ww)

# 7. The walk: start with [ ], then 2, 5, 8 each double the list. Synced to the narration.
T = "Three numbers, three doublings."
tw = [at(T, "Start", 0, 1.0), at(T, "Two", 0, 3.0), at(T, "Five", 0, 4.6), at(T, "Eight", 0, 6.4)]
t_end = at(T, "Every subset", 0, 8.4)
figs["Trace"] = "\n".join([
    nums_row(EX, 14, times=tw[1:]),
    grow(FULL, ROUNDS, tw[1:], 74, t_start=tw[0]),
    f'<rect class="fade" style="--d:{tw[0] - 0.1:.2f}s" x="90" y="186" width="180" height="44" rx="12" fill="{P}"/>',
    swap_text(180, 215, ["1 subset", "2 subsets", "4 subsets", "8 subsets"], [tw[0], tw[1] + 0.6, tw[2] + 0.6, tw[3] + 0.6], fs=18, fill=LW, final_fill=LIME),
    caption("Every subset, none twice.", t_end, y=270),
])

# 8. Cost: 2 to the n, bars to scale.
co = [txt(180, 22, "subsets for n numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
BW, BG, BX0, BASE, HMAX = 30, 10, 22, 210, 160
for n in range(1, 9):
    v = 2 ** n
    hgt = max(2, HMAX * v / 256)
    x = BX0 + (n - 1) * (BW + BG)
    d = 0.3 + 0.25 * (n - 1)
    co.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="{BASE - hgt:g}" width="{BW}" height="{hgt:g}" rx="3" fill="{LIME}"/>'
              f'<text x="{x + BW / 2:g}" y="{BASE - hgt - 6:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{LW}">{v}</text>'
              f'<text x="{x + BW / 2:g}" y="{BASE + 18}" text-anchor="middle" font-size="13" fill="{MUT}">{n}</text></g>')
co.append(txt(180, 266, "n = 10: 1,024 subsets", 15, LW, extra=' font-weight="600"', cls="fade", d=at("Each new number doubles", "Ten", 0, 2.6)))
co.append(txt(180, 288, "n = 20: 1,048,576 subsets", 15, CORAL, extra=' font-weight="600"', cls="fade", d=at("Each new number doubles", "Twenty", 0, 3.2)))
co.append(txt(12, 44, "bars to scale", 12, MUT, anchor="start", cls="fade", d=0.2))
figs["Cost"] = "\n".join(co)


# ---------- Code cards: read straight from the tested file ----------
KW = re.compile(r"\b(def|while|if|else|for|in|return|and|not|None)\b")


def fn_lines(name):
    src = open(os.path.join(HERE, "subsets.py")).read().split("\n")
    start = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    return body


def colour(line):
    ind = (len(line) - len(line.lstrip())) // 4
    s, parts, last = line.strip(), [], 0
    for m in KW.finditer(s):
        if m.start() > last:
            parts.append((s[last:m.start()], W))
        parts.append((m.group(), K))
        last = m.end()
    if last < len(s):
        parts.append((s[last:], W))
    return ind, parts


sub_lines = fn_lines("subsets")
assert len(sub_lines) == 7 and sub_lines[3].strip() == "n = len(result)"
T = "One loop copies the list"
figs["CodeSubsets"] = code_window([colour(l) for l in sub_lines], y0=20, lh=24, h=210, fs=14,
                                  hl=(1, 2, 3, 5), hl_d={1: at(T, "Start", 0, 4.0), 2: at(T, "For each", 0, 5.0), 3: at(T, "note", 0, 6.0), 5: at(T, "copy", 0, 8.0)}) + "\n" + \
    caption("The copies go on the end of the list.", at(T, "append", 0, 9.5), y=266, color=MUT)

dup_lines = fn_lines("subsets_with_dups")
assert len(dup_lines) == 12 and dup_lines[1].strip() == "nums = sorted(nums)"
T = "A start index skips"
figs["CodeDups"] = code_window([colour(l) for l in dup_lines], y0=8, lh=20, h=280,
                               hl=(1, 6, 7, 5, 9), hl_d={1: at(T, "Sort", 0, 3.0), 6: at(T, "When", 0, 5.0), 7: at(T, "start copying", 0, 6.5), 5: at(T, "Otherwise", 0, 9.0), 9: at(T, "copy them all", 0, 10.0)})

# 10. A second shape: 5, 2, 5 sorted, then copying everything makes repeats.
T = "Repeated numbers make"
t_sort = at(T, "Sort", 0, 2.0)
t_copy = at(T, "Copying", 0, 4.5)
t_five = at(T, "five alone", 0, 6.5)
t_two = at(T, "two with five", 0, 8.0)
x0 = 180 - (3 * 44 + 16) / 2
re_ = [txt(180, 14, "5, 2, 5, then sorted", 13, MUT, cls="fade", d=0.2)]
# sorted cells: 2 came from index 1, the first 5 from index 0, the last 5 stays
for i, (v, frm) in [(1, (5, 0)), (2, (5, 2)), (0, (2, 1))]:  # the moving 2 is drawn last, on top
    re_.append(f'<g class="fade" style="--d:.3s">{move(cell(x0 + i * 52, 24, 44, 40, v), t_sort, (frm - i) * 52, 0)}</g>')
for k, s in enumerate(NAIVE):
    x, y = gpos(k, 84)
    re_.append(f'<g class="up" style="--d:{t_copy + 0.12 * k:.2f}s">{chip(x, y, lab(s))}</g>')
for k_orig, k_rep, t in [(2, 4, t_five), (3, 5, t_two)]:
    ox, oy = gpos(k_orig, 84)
    rx_, ry_ = gpos(k_rep, 84)
    re_.append(f'<rect class="fade" style="--d:{t:.2f}s" x="{ox - 3}" y="{oy - 3}" width="{CW + 6}" height="{CH + 6}" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    re_.append(f'<g class="pop" style="--d:{t + 0.2:.2f}s">{chip(rx_, ry_, lab(NAIVE[k_rep]), "bad")}</g>')
re_.append(txt(180, 222, "8 made, only 6 different", 15, CORAL, extra=' font-weight="600"', cls="fade", d=t_two + 0.8))
re_.append(caption("Making repeats wastes work.", t_two + 1.4, y=262, color=MUT))
figs["Repeats"] = "\n".join(re_)

# 11. The fix: the second 5 copies only the newest subsets.
T = "The second five copies only"
t1 = at(T, "The first five", 0, 1.0)
t2 = at(T, "The second five", 1, 3.5) if CARDS else 3.5
nw = [nums_row(DUP, 14, times=[0.0, t1, t2])]
nw.append(grow(DFULL, DROUNDS, [0.0, t1, t2], 84, first=1, t_start=0.2, skip_dim=True))
# bracket over the newest block (cells 2, 3) during the second round
bx = gpos(2, 0)[0]
nw.append(f'<g class="out" style="--d:{t2 + 0.7:.2f}s"><g class="fade" style="--d:{t2 - 0.4:.2f}s"><path d="M{bx} 78 v-6 H{bx + 2 * CW + CGX} v6" fill="none" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="{bx + CW + CGX / 2:g}" y="68" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">newest</text></g></g>')
nw.append(f'<g class="fade" style="--d:{t2 + 0.3:.2f}s"><g class="out" style="--d:{t2 + 1.6:.2f}s">'
          f'<text x="{gpos(0, 0)[0] + CW + CGX / 2:g}" y="68" text-anchor="middle" font-size="13" font-weight="600" fill="{MUT}">skipped</text></g></g>')
nw.append(txt(180, 222, "copies of the newest only", 15, LW, extra=' font-weight="600"', cls="fade", d=t2 + 1.2))
nw.append(caption("Older ones already got a 5.", at(T, "An older", 0, 6.0), y=262))
figs["NewestOnly"] = "\n".join(nw)

# 12. Why only the newest: [2] + 5 repeats, [5] + 5 and [2,5] + 5 are new.
T = "Older copies would repeat"
rows = [([2], [2, 5], False, at(T, "Copy two", 0, 1.0)),
        ([5], [5, 5], True, at(T, "Add the second five", 0, 5.0)),
        ([2, 5], [2, 5, 5], True, at(T, "two with two fives", 0, 7.0))]
wn = []
for k, (a, b, ok, t) in enumerate(rows):
    y = 14 + k * 74
    col = LIME if ok else CORAL
    mark = "new ✓" if ok else "already there ✗"
    wn.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="8" y="{y}" width="344" height="62" rx="10" fill="{P}"/>'
              f'{cell(20, y + 11, 70, 40, lab(a), "on", 14)}'
              f'<text x="110" y="{y + 37}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">+5</text>'
              f'<path d="M130 {y + 31} H150 m-6 -5 l6 5 l-6 5" fill="none" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
              f'{cell(160, y + 11, 80, 40, lab(b), "hit" if ok else "bad", 14)}</g>')
    wn.append(f'<g class="pop" style="--d:{t + 0.7:.2f}s"><text x="{344 if ok else 346}" y="{y + 37}" text-anchor="end" font-size="{14 if ok else 12}" font-weight="600" fill="{col}">{esc(mark)}</text></g>')
wn.append(caption("Only the newest hold a 5 already.", at(T, "Both are new", 0, 9.0), y=262))
figs["WhyNewest"] = "\n".join(wn)

# 13. The walk with repeats, synced to the narration.
T = "Six subsets, and no repeats."
td = [at(T, "Start", 0, 1.0), at(T, "Two", 0, 2.6), at(T, "The first five", 0, 4.0), at(T, "The second five", 0, 5.8)]
t_end = at(T, "six", 1, 8.0) if CARDS else 8.0
figs["TraceDups"] = "\n".join([
    nums_row(DUP, 14, times=td[1:]),
    grow(DFULL, DROUNDS, td[1:], 74, t_start=td[0], skip_dim=True),
    f'<rect class="fade" style="--d:{td[0] - 0.1:.2f}s" x="90" y="186" width="180" height="44" rx="12" fill="{P}"/>',
    swap_text(180, 215, ["1 subset", "2 subsets", "4 subsets", "6 subsets"], [td[0], td[1] + 0.6, td[2] + 0.6, td[3] + 0.6], fs=18, fill=LW, final_fill=LIME),
    caption("No repeats made at all.", t_end, y=270),
])


# 15. Where it shows up.
def panel(y, title, body, d, h=82):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 22}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


T = "The same growth solves"
perm = "".join(cell(22 + i * 82, 38, 74, 32, lab(p), "hit" if p.index(3) == i else "on", 13) for i, p in enumerate([[3, 1, 2], [1, 3, 2], [1, 2, 3]]))
bits = "".join(cell(22 + i * 34, 128, 28, 32, b, "hit" if b == "1" else "off", 15) for i, b in enumerate("101"))
bits += (f'<path d="M134 144 H156 m-6 -5 l6 5 l-6 5" fill="none" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
         f'{cell(166, 128, 78, 32, "[2,8]", "hit", 14)}<text x="256" y="149" font-size="13" fill="{MUT}">1 = in</text>')
bits += "".join(f'<text x="{36 + i * 34}" y="174" text-anchor="middle" font-size="12" fill="{MUT}">{v}</text>' for i, v in enumerate(EX))
py = (f'<text x="22" y="238" class="code" font-size="13" fill="{LW}">combinations(s, r)</text>'
      f'<text x="38" y="260" class="code" font-size="13" fill="{LW}"><tspan fill="{LIME}">for </tspan>r <tspan fill="{LIME}">in </tspan>range(len(s) + 1)</text>')
figs["Variants"] = "\n".join([
    panel(4, "Every order: put 3 in each spot of [1,2]", perm, at(T, "To list every order", 0, 0.3)),
    panel(96, "A counter: each bit says in or out", bits, at(T, "To list subsets with a counter", 0, 1.0)),
    panel(188, "Python's power set recipe: each size", py, at(T, "And", 0, 1.7), h=90),
])

# 16. Spot it.
items = ["Every subset or combination", "Every order of the items", "Few items, like 20 or less"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 54
    sp.append(f'<g class="up" style="--d:{0.2 + 0.4 * k:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:{at("Ask what one more", "Then ask", 0, 1.8):.2f}s"><rect x="8" y="196" width="344" height="62" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="220" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="244" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What does one more number add?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(synced)" if CARDS else "(fallback timings)")
