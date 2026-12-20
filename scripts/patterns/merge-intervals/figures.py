"""Generate the merge-intervals short's figures (inner SVG only, no braces).

Run: python3 -I scripts/patterns/merge-intervals/figures.py src/components/shorts/figures/merge-intervals
Animation times on the walk cards come from public/shorts/merge-intervals/audio/manifest.json.
"""
import os, sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

EXAMPLE = [(7, 10), (1, 4), (12, 14), (3, 6), (8, 9)]   # input order
SORTED = sorted(EXAMPLE)                                 # (1,4) (3,6) (7,10) (8,9) (12,14)
MERGED = [(1, 6), (7, 10), (12, 14)]


def merge_ref(ivs):
    out = []
    for s, e in sorted(ivs):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(b) for b in out]


assert merge_ref(EXAMPLE) == MERGED


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def X(t):
    """Main timeline: hours 0..14 across x 24..332."""
    return 24 + 22 * t


def a(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=0.0):
    return f'<text{a(cls, d)} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


STYLE = {"meet": (LW, G), "block": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "ghost": (P, LW)}


def bar(s, e, y, h=18, state="meet", label=None, xf=X, cls="", d=0.0, fs=13, stroke=None):
    """A bar from hour s to hour e. The label goes inside when it fits, else beside it."""
    fill, ink = STYLE[state]
    x0, x1 = xf(s), xf(e)
    w = x1 - x0
    label = f"{s}–{e}" if label is None else label
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    parts = [f'<rect x="{x0:g}" y="{y}" width="{w:g}" height="{h}" rx="5" fill="{fill}"{st}/>']
    if label:
        lw = len(label) * fs * 0.56
        ty = y + h / 2 + fs * 0.36
        if lw + 4 <= w:
            parts.append(txt(x0 + w / 2, ty, label, fs, ink, extra=' font-weight="600"'))
        elif x1 + 5 + lw <= 352:
            parts.append(txt(x1 + 5, ty, label, fs, LW if state != "done" else MUT, anchor="start", extra=' font-weight="600"'))
        else:
            parts.append(txt(x0 - 5, ty, label, fs, LW, anchor="end", extra=' font-weight="600"'))
    return f'<g{a(cls, d)}>' + "".join(parts) + "</g>"


def axis(y, lo=0, hi=14, step=2, xf=X, cls="fade", d=0.1, label_y=None):
    label_y = label_y if label_y is not None else y - 8
    out = [f'<line x1="{xf(lo):g}" y1="{y}" x2="{xf(hi):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5"/>']
    for t in range(lo, hi + 1, step):
        out.append(f'<line x1="{xf(t):g}" y1="{y - 3}" x2="{xf(t):g}" y2="{y + 3}" stroke="{MUT}" stroke-width="1.5"/>')
        out.append(txt(xf(t), label_y, str(t), 12, MUT))
    return f'<g{a(cls, d)}>' + "".join(out) + "</g>"


def vline(x, y0, y1, color=LIME, dash=True, cls="fade", d=0.0, w=2):
    da = ' stroke-dasharray="4 4"' if dash else ""
    return f'<line{a(cls, d)} x1="{x:g}" y1="{y0}" x2="{x:g}" y2="{y1}" stroke="{color}" stroke-width="{w}"{da}/>'


def walk(inner, hops):
    """Start len(hops) positions away and step into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:0px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def box(y, h=40, d=0.2, x=30, w=300):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + fs * 0.6 * sum(len(t) for t, _ in parts)
        assert width <= 344, (width, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def check_code(lines, fn):
    """The code on a card must match the tested function line for line."""
    src = open(os.path.join(HERE, "merge_intervals.py")).read().split("\n\n\n")
    body = next(b for b in src if b.startswith(f"def {fn}(")).strip().splitlines()
    shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]
    assert shown == body, "\n".join(f"{x!r}\n{y!r}" for x, y in zip(shown, body) if x != y)


K, W = LIME, LW
figs = {}

# ---------- Cover: sorted meetings above, merged blocks below ----------
cov = [axis(40, d=0.1)]
for r, (s, e) in enumerate(SORTED):
    cov.append(bar(s, e, 52 + r * 24, cls="up", d=0.2 + 0.12 * r))
cov.append(txt(24, 192, "merged", 13, MUT, anchor="start", cls="fade", d=0.9))
for k, (s, e) in enumerate(MERGED):
    cov.append(bar(s, e, 200, 24, "block", cls="pop", d=1.0 + 0.2 * k))
cov.append(caption("Sort by start. Sweep once.", 1.7, y=262))
figs["Cover"] = "\n".join(cov)

# ---------- The question: five meetings in input order ----------
q = []
for k, (s, e) in enumerate(EXAMPLE):
    x = 14 + k * 68
    q.append(f'<g class="pop" style="--d:{0.2 + 0.12 * k:.2f}s"><rect x="{x}" y="12" width="60" height="30" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
             f'<text x="{x + 30}" y="32" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{LW}">{s}–{e}</text></g>')
q.append(axis(82, d=0.8, label_y=74))
for r, (s, e) in enumerate(EXAMPLE):
    q.append(bar(s, e, 92 + r * 24, cls="up", d=1.0 + 0.25 * r))
q.append(txt(180, 232, "start hour – end hour", 13, MUT, cls="fade", d=2.4))
q.append(caption("When is the room busy?", 2.7, y=266))
figs["TheQuestion"] = "\n".join(q)

# ---------- Overlap: synced to card 3 ----------
ov = [axis(36, d=0.1, label_y=26),
      bar(1, 4, 48, cls="up", d=0.4),
      bar(3, 6, 72, cls="up", d=0.7),
      # the shared hour, on "because three comes before four"
      f'<rect class="fade" style="--d:6.30s" x="{X(3):g}" y="44" width="{X(4) - X(3):g}" height="50" rx="3" fill="{LIME}" opacity=".35"/>',
      vline(X(3), 44, 98, LIME, d=6.3),
      vline(X(4), 44, 98, LIME, d=6.3),
      txt(X(6) + 10, 86, "3 ≤ 4: overlap", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=6.6),
      txt(24, 118, "merged", 13, MUT, anchor="start", cls="fade", d=8.1),
      bar(1, 6, 124, 22, "block", cls="pop", d=8.2),
      bar(7, 10, 124, 22, cls="up", d=10.5),
      f'<rect class="fade" style="--d:12.00s" x="{X(6) + 2:g}" y="132" width="{X(7) - X(6) - 4:g}" height="6" rx="2" fill="{CORAL}"/>',
      txt(X(10) + 8, 140, "7 > 6: gap", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=12.0),
      # touching meetings, on "If two meetings only touch"
      f'<line class="fade" style="--d:13.70s" x1="16" y1="164" x2="344" y2="164" stroke="{MID}" stroke-width="2"/>',
      txt(24, 186, "touching", 13, MUT, anchor="start", cls="fade", d=13.8),
      bar(5, 8, 174, cls="up", d=14.0),
      bar(8, 11, 198, cls="up", d=14.2),
      vline(X(8), 170, 220, LIME, d=14.5),
      txt(24, 238, "merged", 13, MUT, anchor="start", cls="fade", d=15.4),
      bar(5, 11, 226, 22, "block", cls="pop", d=15.5),
      txt(X(11) + 8, 242, "8 ≤ 8", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=15.5),
      caption("Next start ≤ current end: overlap.", 16.0, y=280)]
assert merge_ref([(5, 8), (8, 11)]) == [(5, 11)] and merge_ref([(1, 4), (3, 6), (7, 10)]) == [(1, 6), (7, 10)]
figs["Overlap"] = "\n".join(ov)

# ---------- Every pair ----------
pairs = [(i, j) for i in range(5) for j in range(i + 1, 5)]
assert len(pairs) == 10
chips = []
for n, (i, j) in enumerate(pairs):
    col, r = i, j - i - 1
    x, y = 8 + col * 86, 14 + r * 36
    assert len(f"{EXAMPLE[i][0]}–{EXAMPLE[i][1]}, {EXAMPLE[j][0]}–{EXAMPLE[j][1]}") * 12 * 0.6 + 4 <= 84
    (s1, e1), (s2, e2) = EXAMPLE[i], EXAMPLE[j]
    hit = s1 <= e2 and s2 <= e1
    fill, ink = (LIME, G) if hit else (P, LW)
    chips.append(f'<g class="pop" style="--d:{0.2 + n * 0.12:.2f}s"><rect x="{x}" y="{y}" width="84" height="28" rx="6" fill="{fill}"/>'
                 f'<text x="{x + 42}" y="{y + 19}" text-anchor="middle" class="code" font-size="12" fill="{ink}">{s1}–{e1}, {s2}–{e2}</text></g>')
assert sum(1 for i, j in pairs if EXAMPLE[i][0] <= EXAMPLE[j][1] and EXAMPLE[j][0] <= EXAMPLE[i][1]) == 2
figs["EveryPair"] = "\n".join(chips + [
    txt(352, 196, "5 meetings: 10 pairs", 14, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=1.7),
    txt(352, 222, "100,000 meetings:", 13, MUT, anchor="end", cls="fade", d=2.1),
    txt(352, 246, "about 5 billion pairs", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=2.3),
    txt(8, 196, "lime: overlap", 13, LIME, anchor="start", cls="fade", d=1.7),
])

# ---------- Sort first: bars slide from input order to start order (card 5) ----------
RH, RY = 26, 52
T_SORT = 2.85
sf = [axis(40, d=0.1, label_y=30)]
for k, (s, e) in enumerate(EXAMPLE):
    r_final = SORTED.index((s, e))
    dy = (k - r_final) * RH
    inner = bar(s, e, RY + r_final * RH)
    sf.append(f'<g class="up" style="--d:{0.3 + 0.15 * k:.2f}s"><g class="move" style="--d:{T_SORT + 0.18 * k:.2f}s;--dx:0px;--dy:{dy}px">{inner}</g></g>')
sf.append(swap_text(180, 200, ["input order", "start order"], [0.9, T_SORT + 0.6], fs=15, fill=MUT, final_fill=LIME, code=False))
# overlapping neighbours, on "overlap sit next to each other"
for (s, e, r0, r1, pad) in [(1, 6, 0, 1, 4), (7, 10, 2, 3, 12)]:
    sf.append(f'<rect class="fade" style="--d:6.20s" x="{X(s) - 4:g}" y="{RY + r0 * RH - 4}" width="{X(e) - X(s) + 4 + pad:g}" height="{(r1 - r0) * RH + 26}" rx="8" fill="none" stroke="{LIME}" stroke-width="2"/>')
sf.append(txt(180, 226, "overlaps sit side by side", 14, LW, extra=' font-weight="600"', cls="fade", d=6.8))
sf.append(caption("Which one must a new meeting check?", 8.3, y=266))
figs["SortFirst"] = "\n".join(sf)

# ---------- The idea: only the last block (card 7) ----------
lb = [axis(40, d=0.1, label_y=30),
      txt(24, 66, "blocks", 13, MUT, anchor="start", cls="fade", d=2.3),
      bar(1, 6, 72, 24, "block", cls="pop", d=2.4),
      bar(7, 10, 72, 24, "block", cls="pop", d=2.7),
      # earlier ends before the last begins, on "end before the last one begins"
      f'<rect class="fade" style="--d:6.40s" x="{X(6) + 2:g}" y="81" width="{X(7) - X(6) - 4:g}" height="6" rx="2" fill="{MUT}"/>',
      swap_text(X(3.5), 116, ["earlier", "never checked again"], [5.2, 10.2], fs=13, fill=MUT, code=False),
      txt(X(8.5), 116, "last block", 13, LIME, extra=' font-weight="600"', cls="fade", d=7.1),
      f'<g class="fade" style="--d:7.10s"><rect x="{X(7) - 3:g}" y="69" width="{X(10) - X(7) + 6:g}" height="30" rx="7" fill="none" stroke="{LW}" stroke-width="2"/></g>',
      # the new meeting, on "So a new meeting"
      txt(24, 146, "new", 13, MUT, anchor="start", cls="fade", d=8.5),
      bar(12, 14, 136, cls="up", d=8.5),
      vline(X(10), 64, 162, LIME, d=9.8),
      vline(X(12), 64, 162, LW, d=9.8),
      box(186, 44, d=11.3, x=40, w=280),
      swap_text(180, 214, ["start 12 ≤ end 10 ?", "no: a new block"], [12.6, 14.3], fs=16, final_fill=LIME),
      caption("One comparison per meeting.", 14.6, y=266)]
figs["LastBlock"] = "\n".join(lb)

# ---------- Two moves: stretch or start new (card 8) ----------
tm = [axis(40, d=0.1, label_y=30),
      txt(24, 66, "meeting", 13, MUT, anchor="start", cls="fade", d=0.4),
      f'<g class="out" style="--d:9.00s">{bar(3, 6, 72, cls="up", d=0.5)}</g>',
      bar(7, 10, 72, cls="up", d=9.2),
      txt(24, 118, "blocks", 13, MUT, anchor="start", cls="fade", d=0.7),
      bar(1, 4, 124, 24, "block", label="", cls="pop", d=0.8),
      f'<rect class="grow" style="--d:7.30s" x="{X(4) - 8:g}" y="124" width="{X(6) - X(4) + 8:g}" height="24" rx="5" fill="{LIME}"/>',
      f'<g class="out" style="--d:7.25s">{txt(X(2.5), 141, "1–4", 13, G, extra=' font-weight="600"', cls="fade", d=0.9)}</g>',
      txt(X(3.5), 141, "1–6", 13, G, extra=' font-weight="600"', cls="fade", d=7.9),
      f'<g class="out" style="--d:9.00s">{vline(X(3), 66, 152, LIME, d=4.1)}</g>',
      vline(X(7), 66, 152, CORAL, d=9.9),
      f'<rect class="fade" style="--d:10.00s" x="{X(6) + 2:g}" y="133" width="{X(7) - X(6) - 4:g}" height="6" rx="2" fill="{CORAL}"/>',
      txt(X(3.5), 170, "finished", 13, MUT, cls="fade", d=11.7),
      bar(7, 10, 124, 24, "block", cls="pop", d=12.7),
      box(190, 44, d=3.9, x=40, w=280),
      swap_text(180, 218, ["3 ≤ 4: overlap", "stretch the end to 6", "7 > 6: a gap", "new block 7–10"], [4.1, 7.2, 9.9, 12.7], fs=15, final_fill=LIME),
      caption("Stretch, or start a new block.", 14.2, y=266)]
# the "1-4" label sits in the middle of the bar; after the stretch it reads "1-6" over the wider bar
figs["TwoMoves"] = "\n".join(tm)

# ---------- Keep the larger end (card 9), zoomed timeline 6..11 ----------
def XZ(t):
    return 30 + 60 * (t - 6)

le = [axis(34, 6, 11, 1, xf=XZ, d=0.1, label_y=24),
      txt(8, 64, "block", 13, MUT, anchor="start", cls="fade", d=0.3),
      bar(7, 10, 48, 24, "block", xf=XZ, cls="pop", d=0.4),
      txt(8, 98, "new", 13, MUT, anchor="start", cls="fade", d=2.0),
      bar(8, 9, 82, 24, xf=XZ, cls="up", d=2.1),
      f'<g class="fade" style="--d:3.10s">{vline(XZ(8), 44, 112, LW, cls="")}{vline(XZ(9), 44, 112, LW, cls="")}</g>',
      txt(XZ(9) + 10, 99, "inside", 13, LW, anchor="start", cls="fade", d=3.1),
      # the wrong way, on "If you copy the new end"
      txt(8, 136, "copy the new end", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=5.0),
      bar(7, 9, 144, 24, "bad", xf=XZ, cls="up", d=5.2),
      f'<rect class="fade" style="--d:7.70s" x="{XZ(9) + 1:g}" y="145" width="{XZ(10) - XZ(9) - 2:g}" height="22" rx="5" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>',
      txt(XZ(10) + 10, 161, "lost ✗", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=8.0),
      # the right way, on "So keep the larger of the two ends"
      txt(8, 198, "keep the larger end", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=9.4),
      bar(7, 10, 206, 24, "block", xf=XZ, cls="up", d=9.6),
      txt(XZ(10) + 10, 223, "10 ✓", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=12.3),
      f'<text class="fade code" style="--d:10.60s" x="180" y="268" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">end = max(10, 9) = 10</text>']
figs["LargerEnd"] = "\n".join(le)

# ---------- The walk (card 10), synced to the narration ----------
# "Start"@2.52 "Three"@4.22 "stretch"@5.70 "Seven"@7.09 "Eight"@9.76 "ten stays"@11.15 "Twelve"@12.40 "Three blocks"@14.90
T = [2.5, 4.2, 7.1, 9.75, 12.4]     # the sweep reaches meeting k
T_STRETCH, T_STAYS, T_END = 5.7, 11.1, 14.9
BY, BH, BS = 48, 16, 21              # bar rows
LY = 178                             # blocks lane
wk = [axis(36, d=0.1, label_y=26),
      txt(352, 12, "sorted by start", 12, MUT, anchor="end", cls="fade", d=0.2)]
for r, (s, e) in enumerate(SORTED):
    wk.append(bar(s, e, BY + r * BS, BH, fs=12, cls="up", d=0.3 + 0.12 * r))
# current meeting outline: on at T[k], off at T[k+1]
for k, (s, e) in enumerate(SORTED):
    el = f'<rect class="fade" style="--d:{T[k]:.2f}s" x="{X(s) - 3:g}" y="{BY + k * BS - 3}" width="{X(e) - X(s) + 6:g}" height="{BH + 6}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    wk.append(el if k == 4 else f'<g class="out" style="--d:{T[k + 1] - 0.05:.2f}s">{el}</g>')
# the sweep line: steps to each start
starts = [s for s, _ in SORTED]
hops = [(T[k], X(starts[k - 1]) - X(starts[k])) for k in range(1, 5)]
line = f'<line x1="{X(starts[-1]):g}" y1="40" x2="{X(starts[-1]):g}" y2="{LY + 26}" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
wk.append(f'<g class="fade" style="--d:{T[0]:.2f}s">{walk(line, hops)}</g>')
# the blocks lane
wk.append(txt(352, LY - 6, "blocks", 12, MUT, anchor="end", cls="fade", d=T[0]))
wk.append(bar(1, 4, LY, 22, "block", label="", cls="pop", d=T[0] + 0.1))
wk.append(f'<rect class="grow" style="--d:{T_STRETCH:.2f}s" x="{X(4) - 8:g}" y="{LY}" width="{X(6) - X(4) + 8:g}" height="22" rx="5" fill="{LIME}"/>')
wk.append(f'<g class="out" style="--d:{T_STRETCH - 0.05:.2f}s">' + txt(X(2.5), LY + 16, "1–4", 13, G, extra=' font-weight="600"', cls="fade", d=T[0] + 0.2) + "</g>")
wk.append(txt(X(3.5), LY + 16, "1–6", 13, G, extra=' font-weight="600"', cls="fade", d=T_STRETCH + 0.6))
wk.append(bar(7, 10, LY, 22, "block", cls="pop", d=T[2] + 0.9))
wk.append(f'<g class="out" style="--d:{T[4] - 0.05:.2f}s"><rect class="fade" style="--d:{T_STAYS:.2f}s" x="{X(10) - 2:g}" y="{LY - 3}" width="4" height="28" rx="2" fill="{LW}"/></g>')
wk.append(bar(12, 14, LY, 22, "block", cls="pop", d=T[4] + 0.9))
# verdicts
wk.append(box(218, 38, d=T[0] - 0.2, x=30, w=300))
verd = ["1–4: first block", "3 ≤ 4: stretch to 6", "7 > 6: new block", "8 ≤ 10: end stays 10", "12 > 10: new block", "3 blocks ✓"]
wk.append(swap_text(180, 243, verd, T + [T_END], fs=15, final_fill=LIME))
wk.append(caption("Five meetings, one pass.", T_END + 0.4, y=282))
figs["Trace"] = "\n".join(wk)

# ---------- Cost, bars to scale, n = 100,000 ----------
n = 100_000
every, nlogn = n * (n - 1) // 2, 1_660_964   # n log2 n
full = 328
w_sort = max(3, round(full * nlogn / every))
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 100,000 meetings", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "every pair", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="{full}" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 150, "sort, n log n", 13, MUT, anchor="start", cls="fade", d=1.4),
    f'<rect class="grow" style="--d:1.5s" x="16" y="158" width="{w_sort}" height="24" rx="2" fill="{MUT}"/>',
    txt(28, 176, "about 1,700,000", 14, MUT, anchor="start", extra=' font-weight="600"', cls="fade", d=1.7),
    txt(16, 210, "sweep, n", 13, MUT, anchor="start", cls="fade", d=1.9),
    f'<rect class="grow" style="--d:2s" x="16" y="218" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 236, "100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=2.2),
    caption("Bars drawn to scale.", 2.6, y=280, color=MUT),
])

# ---------- Code: merge ----------
merge_lines = [
    (0, [("def ", K), ("merge(intervals):", W)]),
    (1, [("out = []", W)]),
    (1, [("for ", K), ("start, end ", W), ("in ", K), ("sorted(intervals):", W)]),
    (2, [("if ", K), ("out ", W), ("and ", K), ("start <= out[-1][1]:", W)]),
    (3, [("out[-1][1] = max(out[-1][1], end)", LIME)]),
    (2, [("else", K), (":", W)]),
    (3, [("out.append([start, end])", LIME)]),
    (1, [("return ", K), ("out", W)]),
]
check_code(merge_lines, "merge")
figs["CodeMerge"] = code_window(merge_lines, y0=14, hl=(4, 6)) + "\n" + "\n".join([
    txt(180, 248, "out[-1] is the last block", 14, MUT, cls="fade", d=1.6),
    caption("Sort once, then one pass.", 2.0, y=278)])

# ---------- Second shape: insert 5-10 into sorted blocks (card 13) ----------
BLOCKS = [(1, 2), (4, 6), (8, 9), (11, 13)]
NEW = (5, 10)
assert merge_ref(BLOCKS + [NEW]) == [(1, 2), (4, 10), (11, 13)]
# "blocks are already sorted"@3.33 "A new meeting"@6.44 "Copy"@9.24 "Absorb"@11.81
# "keeping"@13.70 "largest end"@15.22 "Then copy the rest"@16.43
TI = [9.25, 11.8, 15.0, 16.4]     # pointer at block k: stays on 4-6 through "smallest start"
T_START4, T_END10, T_FINAL = 14.1, 15.2, 17.4
ins = [axis(36, d=0.1, label_y=26),
       txt(24, 62, "new", 13, MUT, anchor="start", cls="fade", d=6.4),
       bar(*NEW, 52, 18, cls="up", d=6.5),
       txt(24, 94, "sorted", 13, MUT, anchor="start", cls="fade", d=3.3)]
ins.append(f'<g class="up" style="--d:3.40s">' + "".join(bar(s, e, 100, 20) for s, e in BLOCKS) + "</g>")
# absorbed blocks dim as they are absorbed
for k, (s, e) in enumerate(BLOCKS):
    if k in (1, 2):
        ins.append(f'<g class="fade" style="--d:{TI[k] + 0.4:.2f}s">{bar(s, e, 100, 20, "done")}</g>')
# the pointer under the blocks
mids = [X((s + e) / 2) for s, e in BLOCKS]
pt = (f'<path d="M{mids[-1]:g} 126 l-7 11 h14 z" fill="{LIME}"/>'
      f'<text x="{mids[-1]:g}" y="152" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">i</text>')
ins.append(f'<g class="fade" style="--d:{TI[0]:.2f}s">{walk(pt, [(TI[k], mids[k - 1] - mids[k]) for k in range(1, 4)])}</g>')
# the result lane
RL = 172
ins.append(txt(24, RL - 6, "result", 13, MUT, anchor="start", cls="fade", d=TI[0]))
ins.append(bar(1, 2, RL, 22, "block", cls="pop", d=TI[0] + 0.4))
# the growing new block: 5-10 in outline, widens to 4-10, then turns solid
def outline(s, e, t_in, t_out):
    r = (f'<rect x="{X(s):g}" y="{RL}" width="{X(e) - X(s):g}" height="22" rx="5" fill="{P}" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 3"/>'
         + txt(X((s + e) / 2), RL + 16, f"{s}–{e}", 13, LIME, extra=' font-weight="600"'))
    return f'<g class="out" style="--d:{t_out:.2f}s"><g class="fade" style="--d:{t_in:.2f}s">{r}</g></g>'


ins.append(outline(5, 10, TI[1] + 0.3, T_START4 - 0.05))
ins.append(outline(4, 10, T_START4, T_FINAL - 0.65))
ins.append(bar(4, 10, RL, 22, "block", cls="pop", d=T_FINAL - 0.6))
ins.append(bar(11, 13, RL, 22, "block", cls="pop", d=TI[3] + 0.5))
ins.append(box(214, 38, d=TI[0] - 0.2, x=24, w=312))
iv = ["1–2 ends before 5: copy", "4–6 overlaps: absorb", "start becomes 4", "8–9 inside: end stays 10", "11 > 10: copy the rest", "1–2, 4–10, 11–13 ✓"]
ins.append(swap_text(180, 239, iv, [TI[0], TI[1], T_START4, T_END10, TI[3], T_FINAL], fs=14, final_fill=LIME))
ins.append(caption("Copy, absorb, copy.", T_FINAL + 0.4, y=280))
figs["InsertWalk"] = "\n".join(ins)

# ---------- Code: insert, with its three phases marked ----------
insert_lines = [
    (0, [("def ", K), ("insert(ivs, new):", W)]),
    (1, [("start, end = new", W)]),
    (1, [("out, i, n = [], 0, len(ivs)", W)]),
    (1, [("while ", K), ("i < n ", W), ("and ", K), ("ivs[i][1] < start:", W)]),
    (2, [("out.append(ivs[i])", W)]),
    (2, [("i += 1", W)]),
    (1, [("while ", K), ("i < n ", W), ("and ", K), ("ivs[i][0] <= end:", W)]),
    (2, [("start = min(start, ivs[i][0])", LIME)]),
    (2, [("end = max(end, ivs[i][1])", LIME)]),
    (2, [("i += 1", W)]),
    (1, [("out.append([start, end])", W)]),
    (1, [("return ", K), ("out + ivs[i:]", W)]),
]
check_code(insert_lines, "insert")
ci = [code_window(insert_lines, y0=8, lh=20, h=284)]
for k, line_i in enumerate([3, 6, 10]):
    y = 8 + 44 + line_i * 20 - 5
    ci.append(f'<g class="pop" style="--d:{1.8 + 0.3 * k:.2f}s"><circle cx="336" cy="{y}" r="9" fill="{LIME}"/>'
              f'<text x="336" y="{y + 4.5}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{k + 1}</text></g>')
figs["CodeInsert"] = "\n".join(ci)

# ---------- Where it shows up: three panels ----------
def XM(t):
    return 40 + 14 * t


def panel(y, title, body, d):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="86" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 22}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


def mini(s, e, y, fill):
    return f'<rect x="{XM(s) + 1:g}" y="{y}" width="{XM(e) - XM(s) - 2:g}" height="10" rx="3" fill="{fill}"/>'


sys.path.insert(0, HERE)
from merge_intervals import intersect as _intersect  # tested in test_merge_intervals.py


def intersect(A, B):
    return [tuple(p) for p in _intersect(A, B)]


A, B = [(1, 3), (5, 9)], [(2, 6), (8, 10)]
AB = intersect(A, B)
assert AB == [(2, 3), (5, 6), (8, 9)]
U = [(1, 4), (3, 6), (8, 10)]
covered = sum(e - s for s, e in merge_ref(U))
assert covered == 7
EV = [(1, 4), (2, 3), (3, 5), (5, 7), (6, 8)]
picked, cur = [], -1
for s, e in sorted(EV, key=lambda v: v[1]):   # USACO: earliest end first, start >= current end
    if s >= cur:
        picked.append((s, e)); cur = e
assert picked == [(2, 3), (3, 5), (5, 7)]


def lbl(x, y, s, fill=MUT):
    return f'<text x="{x}" y="{y}" font-size="12" fill="{fill}">{esc(s)}</text>'


def p1(y):
    return (lbl(22, y + 46, "A") + "".join(mini(s, e, y + 37, LW) for s, e in A) + lbl(22, y + 61, "B")
            + "".join(mini(s, e, y + 52, LW) for s, e in B) + lbl(22, y + 76, "both", LIME) + "".join(mini(s, e, y + 67, LIME) for s, e in AB)
            + lbl(200, y + 54, "walk both lists") + lbl(200, y + 76, "3 overlaps", LIME))


def p2(y):
    return ("".join(mini(s, e, y + 37 + 15 * (k % 2), LW) for k, (s, e) in enumerate(U))
            + "".join(mini(s, e, y + 67, LIME) for s, e in merge_ref(U))
            + lbl(200, y + 54, "sort the end points") + lbl(200, y + 76, f"{covered} hours covered", LIME))


def p3(y):
    return ("".join(mini(s, e, y + 37 + 15 * (1 if (s, e) in picked else 0), LIME if (s, e) in picked else MID) for s, e in EV)
            + lbl(200, y + 54, "sort by end instead") + lbl(200, y + 76, f"{len(picked)} events fit", LIME))


figs["Variants"] = "\n".join([
    panel(6, "Intersect two sorted lists", p1(6), 0.2),
    panel(100, "Total time covered", p2(100), 0.9),
    panel(194, "Most events you can attend", p3(194), 1.6),
])

# ---------- Spot it ----------
items = ["Start and end pairs", "Schedules or bookings", "The word overlap"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 54
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.6s"><rect x="8" y="196" width="344" height="64" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="221" text-anchor="middle" font-size="13" fill="{G}">sort by start, then ask</text>'
          f'<text x="180" y="245" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Does it start before the block ends?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "—" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
