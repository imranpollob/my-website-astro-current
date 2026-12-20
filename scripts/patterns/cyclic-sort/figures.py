"""Generate the cyclic-sort short's figures (inner SVG only, no braces).
Walk timings are synced to public/shorts/cyclic-sort/audio/manifest.json word timings."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cyclic_sort import place_trace, find_error, missing_number  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
EX = [2, 3, 6, 5, 2, 1]
SECOND = [4, 0, 3, 1]
STEP = 56  # distance between cell centres


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW), "slot": (P, MID)}[state]
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return (f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def row(y, vals, states=None, x0=16, w=48, gap=8, h=48, fs=18):
    states = states or ["on"] * len(vals)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def cx(i, x0=16, w=48, gap=8):
    return x0 + i * (w + gap) + w / 2


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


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


def walk(inner, hops):
    """Wrap inner so it starts away and steps into place. hops: (delay, dx) in time order,
    each dx = position before that hop minus position after it, in px."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:0px">{out}</g>'
    return out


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


def arrow_arc(x1, x2, y, hgt, d, color=LIME, dash=False, cls="draw"):
    """Curved arrow above a row from x1 to x2, head at x2."""
    mx = (x1 + x2) / 2
    dsh = ' stroke-dasharray="4 4"' if dash else ""
    sgn = 1 if x2 > x1 else -1
    hy = 9 if hgt > 0 else -9
    return (f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} Q{mx:g} {y - hgt} {x2:g} {y}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"{dsh}/>'
            f'<path class="fade" style="--d:{d + 0.35:.2f}s" d="M{x2 - sgn * 7:g} {y - hy} L{x2:g} {y} L{x2 + sgn * 2:g} {y - hy - (2 if hy > 0 else -2)}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')


# ---------- Tokens that travel between cells ----------
ARC = 52  # how far a token lifts (or dips) while it swaps: clears the 48px row


def swap_groups(t, frm, to, inner):
    """One hop with an arc: lift at t, slide at t + .12, land by t + .8."""
    dx = (frm - to) * STEP
    s = -1 if to > frm else 1  # moving right goes over the top, moving left goes under
    # set both offsets on every group: custom properties inherit, so a missing one would copy the parent's
    g = f'<g class="move" style="--d:{t + 0.12:.2f}s;--dx:{dx:g}px;--dy:0px">{inner}</g>'
    g = f'<g class="move" style="--d:{t + 0.35:.2f}s;--dx:0px;--dy:{s * ARC}px">{g}</g>'
    return f'<g class="move" style="--d:{t:.2f}s;--dx:0px;--dy:{-s * ARC}px">{g}</g>'


def tokens(vals, swaps, y, x0=16, colour=None, fs=18):
    """vals: start values. swaps: list of (time, i, j). colour: token id -> [(time, state)].
    Tokens are tracked by identity (their start index), not by value."""
    pos = list(range(len(vals)))  # token id -> current cell
    at = list(range(len(vals)))   # cell -> token id
    hops = {k: [] for k in range(len(vals))}
    for t, i, j in swaps:
        a, b = at[i], at[j]
        hops[a].append((t, i, j)); hops[b].append((t, j, i))
        at[i], at[j] = b, a
        pos[a], pos[b] = j, i
    out = []
    for k, v in enumerate(vals):
        x = x0 + pos[k] * STEP
        inner = cell(x, y, 48, 48, v, "on", fs)
        for t, st in (colour or {}).get(k, []):
            inner += f'<g class="fade" style="--d:{t:.2f}s">{cell(x, y, 48, 48, v, st, fs)}</g>'
        for t, frm, to in hops[k][::-1]:
            inner = swap_groups(t, frm, to, inner)
        out.append(inner)
    return "\n".join(out), pos


def slots(y, n, x0=16, labels=None, ly=None, d=None):
    body = "\n".join(f'<rect x="{x0 + i * STEP}" y="{y}" width="48" height="48" rx="6" fill="{P}" stroke="{MID}" stroke-width="2"/>' for i in range(n))
    if labels:
        body += "\n" + "\n".join(txt(x0 + i * STEP + 24, ly, str(l), 13, MUT, extra=' font-weight="600"') for i, l in enumerate(labels))
    return f'<g class="fade" style="--d:{d}s">{body}</g>' if d is not None else body


def note_panel(notes, times, y=200, final_fill=None, fills=None, d=None):
    d = times[0] - 0.2 if d is None else d
    return (f'<rect class="fade" style="--d:{d:.2f}s" x="30" y="{y}" width="300" height="46" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + 29, notes, times, fs=15, fill=fills or LW, final_fill=final_fill))


figs = {}
K, W = LIME, LW

# Cover: every number home, the repeat in the missing number's cell.
figs["Cover"] = "\n".join([
    txt(180, 40, "cell", 13, MUT),
    "\n".join(txt(cx(i), 64, str(i + 1), 14, MUT, extra=' font-weight="600"') for i in range(6)),
    row(80, [1, 2, 3, 2, 5, 6], ["hit", "hit", "hit", "bad", "hit", "hit"]),
    arrow_arc(cx(0), cx(1), 150, -36, 0.3),
    arrow_arc(cx(0), cx(2), 150, -60, 0.6),
    arrow_arc(cx(0), cx(5), 150, -96, 0.9),
    arrow_arc(cx(3), cx(4), 150, -36, 1.2),
    txt(cx(3), 238, "4 is missing, 2 is repeated", 15, CORAL, extra=' font-weight="600"', cls="fade", d=1.5),
    caption("Swap each number home.", 1.8, y=272),
])

# 2. The question.
figs["TheQuestion"] = "\n".join([
    txt(180, 40, "six numbers, each from 1 to 6", 13, MUT, cls="fade", d=3.0),
    f'<g class="up" style="--d:3.2s">{row(60, EX)}</g>',
    f'<g class="pop" style="--d:6.4s"><rect x="40" y="140" width="280" height="44" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
    f'<text x="180" y="168" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">repeated: <tspan fill="{CORAL}" class="code">?</tspan></text></g>',
    f'<g class="pop" style="--d:8.0s"><rect x="40" y="194" width="280" height="44" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
    f'<text x="180" y="222" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">missing: <tspan fill="{CORAL}" class="code">?</tspan></text></g>',
    caption("Which two?", 9.2, y=272),
])

# 3. The obvious way: count each number, reading all six cells every time.
row_t = [3.25, 4.41, 5.19, 6.2, 6.85, 7.5]
se = [txt(16, 16, "count", 13, MUT, anchor="start", cls="fade", d=2.9), txt(300, 16, "found", 13, MUT, cls="fade", d=2.9)]
for k in range(6):
    v, y, d = k + 1, 26 + k * 28, row_t[k]
    cnt = EX.count(v)
    mini = "".join(cell(64 + i * 30, y, 26, 22, x, "hit" if x == v else "panel", 13) for i, x in enumerate(EX))
    col = CORAL if cnt != 1 else LW
    mark = {0: "0 ✗", 2: "2 ✗"}.get(cnt, "1")
    se.append(f'<g class="up" style="--d:{d:.2f}s">{txt(24, y + 16, f"{v}s", 14, LW, extra=" font-weight=\"600\"")}{mini}'
              f'{txt(300, y + 16, mark, 14, col, extra=" font-weight=\"600\"")}</g>')
se += [txt(180, 212, "6 × 6 = 36 looks", 15, LW, extra=' font-weight="600"', cls="fade", d=8.9),
       txt(180, 238, "100,000 numbers: 10,000,000,000 looks", 14, CORAL, extra=' font-weight="600"', cls="fade", d=10.6),
       txt(180, 270, "A set is faster, but needs a second table.", 13, MUT, cls="fade", d=13.4)]
figs["SearchEach"] = "\n".join(se)

# 4. Think first: six numbers, six cells.
figs["OnePerCell"] = "\n".join([
    txt(180, 30, "the numbers", 13, MUT, cls="fade", d=0.3),
    f'<g class="up" style="--d:.4s">{row(40, EX)}</g>',
    txt(180, 140, "the cells", 13, MUT, cls="fade", d=2.9),
    slots(150, 6, labels=range(1, 7), ly=180, d=3.0),
    f'<g class="pop" style="--d:5.4s"><rect x="268" y="100" width="76" height="24" rx="6" fill="{MID}"/>'
    f'<text x="306" y="117" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">1 to 6</text></g>',
    f'<g class="pop" style="--d:3.3s"><rect x="268" y="210" width="76" height="24" rx="6" fill="{MID}"/>'
    f'<text x="306" y="227" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">6 cells</text></g>',
    txt(120, 226, "one cell per number", 15, LIME, extra=' font-weight="600"', cls="fade", d=7.4),
    txt(180, 116, "?", 30, LIME, extra=' font-weight="600"', cls="pop", d=9.4),
    caption("Can the value pick the cell?", 10.0, y=274),
])

# 5. The idea: the value is the address.
figs["HomeCells"] = "\n".join([
    f'<g class="up" style="--d:.3s">{row(30, EX)}</g>',
    slots(170, 6, labels=[f"cell {k}" for k in range(1, 7)], ly=240, d=0.3),
    # three: index 1 -> cell 3
    f'<rect class="fade" style="--d:2.75s" x="{16 + STEP - 3}" y="27" width="54" height="54" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>',
    f'<path class="draw" style="--d:2.85s" pathLength="1" d="M{cx(1):g} 84 L{cx(2):g} 162" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>',
    cell(16 + 2 * STEP, 170, 48, 48, 3, "hit", cls="pop", d=3.9),
    # six: index 2 -> cell 6
    f'<rect class="fade" style="--d:4.75s" x="{16 + 2 * STEP - 3}" y="27" width="54" height="54" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>',
    f'<path class="draw" style="--d:4.85s" pathLength="1" d="M{cx(2):g} 84 L{cx(5):g} 162" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>',
    cell(16 + 5 * STEP, 170, 48, 48, 6, "hit", cls="pop", d=6.0),
    caption("The value is the address.", 6.95, y=276),
])

# 6. One swap: 2 goes home, 3 lands in cell 1.
sw6 = 5.6
tk, _ = tokens(EX, [(sw6, 0, 1)], 70, colour={0: [(7.4, "hit")]})
figs["OneSwap"] = "\n".join([
    "\n".join(txt(cx(i), 40, str(i + 1), 14, MUT, extra=' font-weight="600"') for i in range(6)),
    txt(16, 20, "cell", 13, MUT, anchor="start"),
    tk,
    f'<g class="fade" style="--d:4.06s">{txt(cx(1), 40, "2", 14, LIME, extra=' font-weight="600"')}</g>',
    f'<g class="pop" style="--d:2.55s">{ptr(cx(0), 128, "i")}</g>',
    f'<rect class="fade" style="--d:9.2s" x="13" y="67" width="54" height="54" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/>',
    note_panel(["cell 1 holds 2", "2 lives in cell 2", "swap cells 1 and 2", "2 is home for good", "3 just landed in cell 1"],
               [2.55, 4.06, 5.6, 7.4, 9.15]),
    caption("Two is home for good.", 10.9, y=278),
])

# 8. The repeat: state after three swaps, cell 4 holds 5.
S8 = [1, 2, 3, 5, 2, 6]
sw8 = 4.6
tk, _ = tokens(S8, [(sw8, 3, 4)], 70,
               colour={0: [(0, "hit")], 1: [(0, "hit")], 2: [(0, "hit")], 5: [(0, "hit")], 3: [(5.4, "hit")], 4: [(10.0, "bad")]})
figs["Repeat"] = "\n".join([
    "\n".join(txt(cx(i), 40, str(i + 1), 14, MUT, extra=' font-weight="600"') for i in range(6)),
    txt(16, 20, "cell", 13, MUT, anchor="start"),
    tk,
    walk(f'<g class="pop" style="--d:2.9s">{ptr(cx(4), 128, "i")}</g>', [(12.05, -STEP)]),
    f'<rect class="fade" style="--d:7.7s" x="{16 + STEP - 3}" y="67" width="54" height="54" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/>',
    f'<g class="fade" style="--d:7.74s">{txt(cx(1), 40, "2", 14, CORAL, extra=' font-weight="600"')}</g>',
    note_panel(["cell 4 holds 5", "5 goes home", "2 lands in cell 4", "cell 2 already holds 2", "a repeat: leave it, step on"],
               [2.94, 4.6, 5.8, 7.74, 10.0], final_fill=CORAL),
    caption("A repeat never moves again.", 12.4, y=278),
])

# 9. The walk: the whole placement, synced to the narration.
ev, final = place_trace(EX)
assert final == [1, 2, 3, 2, 5, 6]
swap_t = [2.75, 3.6, 4.4, 9.95]                 # "Two", "three", "six", "five"
step_t = [6.33, 7.65, 8.2, 12.53, 13.45, 14.0]   # i moves on: "step on", "two", "three", "step on", "Five", "six"
swaps = [(t, e[1], e[2]) for t, e in zip(swap_t, [e for e in ev if e[0] == "swap"])]
assert [e[0] for e in ev].count("step") == len(step_t)
# token ids are start indexes: 0:2 1:3 2:6 3:5 4:2(repeat) 5:1
home_t = {0: 3.4, 1: 4.25, 2: 5.05, 5: 5.3, 3: 10.6}
col = {k: [(t, "hit")] for k, t in home_t.items()}
col[4] = [(11.85, "bad")]
tk, pos = tokens(EX, swaps, 70, colour=col)
assert [EX[k] for k in sorted(range(6), key=lambda k: pos[k])] == final
i_hops = [(t, -STEP) for t in step_t[:5]]  # the last step leaves the row, so the pointer stays on cell 6
figs["Trace"] = "\n".join([
    "\n".join(txt(cx(i), 40, str(i + 1), 14, MUT, extra=' font-weight="600"') for i in range(6)),
    txt(16, 20, "cell", 13, MUT, anchor="start"),
    txt(300, 20, "swaps", 13, MUT, anchor="end", cls="fade", d=2.6),
    swap_text(320, 20, ["0", "1", "2", "3", "4"], [2.6] + [t + 0.4 for t in swap_t], fs=14, fill=LW),
    tk,
    f'<g class="fade" style="--d:2.4s">{walk(ptr(cx(5), 128, "i"), i_hops)}</g>',
    note_panel(["2 → cell 2", "3 → cell 3", "6 → cell 6", "1 is home: step on", "cells 2 and 3 are fine", "5 → cell 5",
                "2 is a repeat: step on", "5 and 6 are home"],
               [2.75, 3.6, 4.4, 5.26, 7.22, 9.95, 11.32, 13.38],
               fills=[LW] * 6 + [CORAL, LIME]),
    caption("Four swaps, and every number is placed.", 14.4, y=278),
])

# 10. The scan.
scan_t = [4.61, 5.04, 5.35, 6.79]   # the pointer reaches cells 1..4
fin = find_error(list(EX))
assert fin == (2, 4)
sc = ["\n".join(txt(cx(i), 40, str(i + 1), 14, MUT, extra=' font-weight="600"') for i in range(6)),
      txt(16, 20, "should hold", 13, MUT, anchor="start"),
      row(70, final)]
for i, t in enumerate(scan_t[:3]):
    sc.append(f'<g class="fade" style="--d:{t + 0.25:.2f}s">{cell(16 + i * STEP, 70, 48, 48, final[i], "hit")}</g>')
sc.append(f'<g class="fade" style="--d:8.39s">{cell(16 + 3 * STEP, 70, 48, 48, 2, "bad")}</g>')
sc.append(f'<g class="shake" style="--d:8.45s"><g class="fade" style="--d:8.39s">'
          f'<rect x="{16 + 3 * STEP - 3}" y="67" width="54" height="54" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/></g></g>')
sc.append(f'<g class="fade" style="--d:4.4s">{walk(ptr(cx(3), 128, "scan"), [(scan_t[1], -STEP), (scan_t[2], -STEP), (scan_t[3], -STEP)])}</g>')
sc.append(f'<g class="pop" style="--d:9.26s"><rect x="30" y="184" width="140" height="56" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="100" y="206" text-anchor="middle" font-size="13" fill="{MUT}">missing</text>'
          f'<text x="100" y="230" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{CORAL}">{fin[1]}</text></g>')
sc.append(f'<g class="pop" style="--d:10.38s"><rect x="190" y="184" width="140" height="56" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="260" y="206" text-anchor="middle" font-size="13" fill="{MUT}">repeated</text>'
          f'<text x="260" y="230" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{CORAL}">{fin[0]}</text></g>')
sc.append(caption("The wrong cell holds the answer.", 11.0, y=278))
figs["Scan"] = "\n".join(sc)

# 11. Why it works: count swaps and steps on the example.
sw_list = [e for e in ev if e[0] == "swap"]
ct = ["\n".join(txt(cx(i), 156, str(i + 1), 13, MUT) for i in range(6)),
      row(98, final, ["hit", "hit", "hit", "bad", "hit", "hit"])]
for k, (_, i, j) in enumerate(sw_list):
    hgt = 18 + 12 * abs(j - i)
    ct.append(arrow_arc(cx(i), cx(j), 92, hgt, 0.4 + 0.45 * k))
    ct.append(txt((cx(i) + cx(j)) / 2, 92 - hgt / 2 - 6, str(k + 1), 13, LW, extra=' font-weight="600"', cls="fade", d=0.6 + 0.45 * k))
ct += [f'<g class="pop" style="--d:3.9s"><rect x="40" y="166" width="280" height="2" fill="{MID}"/></g>',
       txt(180, 192, "4 swaps: fewer than n = 6", 15, LW, extra=' font-weight="600"', cls="fade", d=5.6),
       txt(180, 218, "6 steps forward: n", 15, LW, extra=' font-weight="600"', cls="fade", d=7.5),
       txt(180, 248, "10 in all: fewer than 2n = 12", 15, LIME, extra=' font-weight="600"', cls="fade", d=9.5),
       txt(180, 22, "each arrow sends one number home", 13, MUT, cls="fade", d=0.2),
       caption("Home is final.", 3.2, y=284, color=MUT)]
figs["Count"] = "\n".join(ct)

# 12. Cost bars, n = 100,000, drawn to scale (minimum 3px so the short bars show).
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "count each number", 13, MUT, anchor="start", cls="fade", d=4.6),
    f'<rect class="grow" style="--d:4.8s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "10,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=6.1),
    txt(16, 150, "any comparison sort", 13, MUT, anchor="start", cls="fade", d=7.7),
    f'<rect class="grow" style="--d:8.0s" x="16" y="158" width="4" height="24" rx="2" fill="{MUT}"/>',
    txt(28, 176, "over 1,000,000", 14, MUT, anchor="start", extra=' font-weight="600"', cls="fade", d=9.3),
    txt(16, 210, "cyclic sort, in place", 13, MUT, anchor="start", cls="fade", d=11.4),
    f'<rect class="grow" style="--d:11.6s" x="16" y="218" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 236, "under 200,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=12.6),
    caption("Bars drawn to scale.", 13.8, y=280, color=MUT),
])


# ---------- Code cards: read straight from the tested file ----------
KW = re.compile(r"\b(def|while|if|else|for|in|return|and|not|None)\b")


def fn_lines(name):
    src = open(os.path.join(HERE, "cyclic_sort.py")).read().split("\n")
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


err_lines = fn_lines("find_error")
assert len(err_lines) == 11 and "".join(err_lines).count("nums[i] - 1") == 1
figs["CodeError"] = code_window([colour(l) for l in err_lines], y0=8, h=284, hl=(3, 5, 7),
                                hl_d={3: 5.0, 5: 9.9, 7: 10.8}) + "\n" + \
    f'<rect class="fade" style="--d:12.6s" x="14" y="{8 + 44 + 8 * 22 - 15}" width="332" height="21" rx="4" fill="none" stroke="{LIME}" stroke-width="1.5"/>'

miss_lines = fn_lines("missing_number")
assert len(miss_lines) == 12
figs["CodeMissing"] = code_window([colour(l) for l in miss_lines], y0=6, lh=21, h=286, hl=(3, 4),
                                  hl_d={3: 2.1, 4: 4.2}) + "\n" + \
    f'<rect class="fade" style="--d:10.1s" x="14" y="{6 + 44 + 11 * 21 - 15}" width="332" height="20" rx="4" fill="none" stroke="{LIME}" stroke-width="1.5"/>'

# 14. A second shape: numbers 0..n, one missing. Synced to the narration.
X2 = 72  # four cells, centred
ev2, fin2 = place_trace(SECOND, base=0)
assert fin2 == [0, 1, 4, 3] and missing_number(list(SECOND)) == 2
sw2_t = [13.2, 14.9, 15.95]          # "Zero", "three", "one"
st2_t = [11.9, 14.3, 17.0]           # "step past it", (quiet skip of 4), "skipped again"; cell 3 is home, so i stays there
sw2 = [(t, e[1], e[2]) for t, e in zip(sw2_t, [e for e in ev2 if e[0] == "swap"])]
tk2, pos2 = tokens(SECOND, sw2, 70, x0=X2,
                   colour={1: [(13.9, "hit")], 2: [(15.6, "hit")], 3: [(16.6, "hit")], 0: [(10.65, "off"), (18.3, "bad")]})
cx2 = lambda i: X2 + i * STEP + 24  # noqa: E731
figs["ZeroToN"] = "\n".join([
    f'<g class="fade" style="--d:7.0s">' + "\n".join(txt(cx2(i), 44, str(i), 14, MUT, extra=' font-weight="600"') for i in range(4)) +
    txt(X2 - 12, 44, "cell", 13, MUT, anchor="end") + '</g>',
    f'<g class="up" style="--d:3.4s">{tk2}</g>',
    f'<g class="fade" style="--d:10.5s">{walk(ptr(cx2(3), 128, "i"), [(t, -STEP) for t in st2_t])}</g>',
    f'<rect class="fade" style="--d:18.2s" x="{X2 + 2 * STEP - 3}" y="67" width="54" height="54" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/>',
    note_panel(["4 has no cell: step past", "0 → cell 0", "3 → cell 3", "1 → cell 1", "4 is skipped again", "cell 2 holds 4", "2 is missing"],
               [10.65, 13.18, 14.88, 15.93, 16.61, 18.21, 19.7], final_fill=CORAL, d=10.45),
    txt(180, 280, "numbers 0 to 4, one missing", 13, MUT, cls="fade", d=3.4),
])

# 16. Where it shows up.
def panel(y, title, body, d, h=82):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


V = [4, 1, 4, 1, 2]
_, vfin = place_trace(V)
wrong = [i for i in range(len(vfin)) if vfin[i] != i + 1]
assert vfin == [1, 2, 4, 4, 1] and wrong == [2, 4]


def mini_row(y, vals, states, x0=22):
    return "".join(cell(x0 + i * 36, y, 32, 32, v, s, 14) for i, (v, s) in enumerate(zip(vals, states))) + \
        "".join(txt(x0 + i * 36 + 16, y - 4, str(i + 1), 12, MUT) for i in range(len(vals)))


P3 = [3, 1, 2]
_, p3fin = place_trace(P3)
assert p3fin == [1, 2, 3]
figs["Variants"] = "\n".join([
    panel(4, "Every missing number: the wrong cells", mini_row(48, vfin, ["bad" if i in wrong else "on" for i in range(5)]) +
          f'<text x="216" y="70" font-size="14" font-weight="600" fill="{CORAL}">missing 3, 5</text>', 3.0),
    panel(96, "Every repeat: what those cells hold", mini_row(140, vfin, ["bad" if i in wrong else "on" for i in range(5)]) +
          f'<text x="216" y="162" font-size="14" font-weight="600" fill="{CORAL}">repeats 4, 1</text>', 7.3),
    panel(188, "Sort 1 to n in place: swaps only", mini_row(232, P3, ["on"] * 3) +
          f'<text x="138" y="254" font-size="18" font-weight="600" fill="{LIME}">→</text>' +
          "".join(cell(166 + i * 36, 232, 32, 32, v, "hit", 14) for i, v in enumerate(p3fin)), 11.0),
])

# 17. Spot it.
items = [("Numbers in a known range, like 1 to n", 2.4), ("Find what is missing or repeated", 5.2), ("No extra memory allowed", 7.5)]
sp = []
for k, (it, d) in enumerate(items):
    y = 20 + k * 54
    sp.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
              f'<text x="30" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="56" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:10.1s"><rect x="8" y="198" width="344" height="64" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="222" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="246" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Where does this number belong?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "class=\"" not in re.sub(r'class="[^"]*"', "", body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
