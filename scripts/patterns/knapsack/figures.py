"""Generate the knapsack short's figures (inner SVG only, no braces).

Run: python3 -I scripts/patterns/knapsack/figures.py src/components/shorts/figures/knapsack
Walk timings come from public/shorts/knapsack/audio/manifest.json when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from knapsack import knapsack, knapsack_row, can_split  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

ITEMS = [("A", 2, 3), ("B", 3, 5), ("C", 4, 6)]
CAP = 6
assert knapsack([(w, v) for _, w, v in ITEMS], CAP) == 9 == knapsack_row([(w, v) for _, w, v in ITEMS], CAP)
assert can_split([2, 3, 5])


def build_table():
    rows, kinds = [[0] * (CAP + 1)], [None]
    for _, w, v in ITEMS:
        above, row, kind = rows[-1], [], []
        for c in range(CAP + 1):
            if w > c:
                row.append(above[c]); kind.append("nofit")
            else:
                s, t = above[c], above[c - w] + v
                row.append(max(s, t)); kind.append("take" if t > s else "skip")
        rows.append(row); kinds.append(kind)
    return rows, kinds


ROWS, KINDS = build_table()
assert ROWS[3] == [0, 0, 3, 5, 6, 8, 9]


# ---------- narration timings ----------
def load_words():
    path = os.path.join(ROOT, "public", "shorts", "knapsack", "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c:
            continue
        toks = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in c["text"].split()]
        if len(toks) != len(c["words"]):
            continue
        out[n] = list(zip(toks, [s for s, _ in c["words"]]))
    return out


WORDS = load_words()


def at(card, phrase, nth=1, default=0.0):
    """Start time of the nth occurrence of phrase (space separated words) in card's narration."""
    ws = WORDS.get(card)
    if not ws:
        return default
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i][1]
    raise SystemExit(f"card {card}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME):
    assert len(text) * 15 * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    """Fade body in at t_in, and fade it out again at t_out (if given)."""
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """inner is drawn at its final place. hops: (delay, dx) in time order; dx is the offset before that hop."""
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
    # end tangent of a quadratic curve points from the control point to the end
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


KW = {"def", "for", "in", "return", "if", "not", "else"}


def source_lines(func):
    """The lines of func in knapsack.py, coloured: keywords lime, the rest lime-white."""
    src = open(os.path.join(HERE, "knapsack.py")).read().split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    out = []
    for l in body:
        ind = (len(l) - len(l.lstrip())) // 4
        parts = []
        for tok in re.split(r"(\s+)", l.strip()):
            if not tok:
                continue
            col = LIME if tok in KW else LW
            if parts and parts[-1][1] == col:
                parts[-1] = (parts[-1][0] + tok, col)
            else:
                parts.append((tok, col))
        out.append((ind, parts))
    return out, [l.strip() for l in body]


CODE_SHOWN = {}


def code_card(func, **kw):
    lines, raw = source_lines(func)
    CODE_SHOWN[func] = raw
    return code_window(lines, **kw)


# ---------- the table ----------
X0, CW, CG = 84, 34, 4
Y0, RH, RG = 34, 26, 14


def colx(c):
    return X0 + c * (CW + CG)


def ccx(c):
    return colx(c) + CW / 2


def rowy(r):
    return Y0 + r * (RH + RG)


assert colx(CAP) + CW <= 352


def tcell(r, c, state="on", v=None, cls="", d=None):
    return cell(colx(c), rowy(r), CW, RH, ROWS[r][c] if v is None else v, state, 15, cls, d)


def empty(r, c):
    return f'<rect x="{colx(c)}" y="{rowy(r)}" width="{CW}" height="{RH}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'


def state_of(r, c):
    return "hit" if r and KINDS[r][c] == "take" else "on"


def frame(header_d=None, labels_d=None):
    """Column numbers, row labels and empty cells."""
    hd = f' class="fade" style="--d:{header_d:.2f}s"' if header_d is not None else ""
    ld = f' class="fade" style="--d:{labels_d:.2f}s"' if labels_d is not None else ""
    head = "".join(txt(ccx(c), 22, str(c), 13, MUT, extra=' font-weight="600"') for c in range(CAP + 1))
    head += txt(12, 22, "kg", 13, MUT, anchor="start")
    labels = txt(12, rowy(0) + 18, "none", 13, MUT, anchor="start")
    for r, (name, w, v) in enumerate(ITEMS, 1):
        labels += txt(12, rowy(r) + 18, "+" + name, 14, LIME, anchor="start", extra=' font-weight="600"')
        labels += txt(34, rowy(r) + 18, f"{w}kg ${v}", 13, MUT, anchor="start")
    cells = "".join(empty(r, c) for r in range(4) for c in range(CAP + 1))
    return f"<g{hd}>{head}</g><g{ld}>{labels}</g>{cells}"


def filled(rows_upto, skip=()):
    """Static values for rows 0..rows_upto."""
    return "".join(tcell(r, c, state_of(r, c)) for r in range(rows_upto + 1) for c in range(CAP + 1) if (r, c) not in skip)


def skip_arrow(r, c, color=LW):
    return arrow(ccx(c), rowy(r - 1) + RH + 2, ccx(c), rowy(r) - 1, color, 2.5, 6)


def take_arrow(r, c, w, color=LIME):
    return arrow(ccx(c - w) + 4, rowy(r - 1) + RH + 2, ccx(c) - 4, rowy(r) - 1, color, 2.5, 7)


def src_ring(r, c, color):
    return ring(colx(c), rowy(r), CW, RH, color)


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


figs = {}

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    frame(),
    filled(3),
    g("fade", 0.3, src_ring(2, 2, LIME) + take_arrow(3, 6, 4) + src_ring(2, 6, LW) + skip_arrow(3, 6)),
    g("pop", 0.6, ring(colx(6), rowy(3), CW, RH, LIME, 3)),
    txt(180, 222, "take it or skip it", 16, LW, extra=' font-weight="600"', cls="fade", d=0.2),
    caption("The best for 6 kg is $9.", 0.8, y=256),
])

# ---------- The question ----------
U = 36  # px per kilogram
blocks = []
x = 10
for k, (name, w, v) in enumerate(ITEMS):
    wpx = w * U
    blocks.append(g("drop", 0.3 + 0.3 * k,
                    f'<rect x="{x}" y="58" width="{wpx}" height="64" rx="10" fill="{LW}"/>'
                    f'<text x="{x + wpx / 2:g}" y="84" text-anchor="middle" class="h" font-size="18" fill="{G}">{name}</text>'
                    f'<text x="{x + wpx / 2:g}" y="108" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{w} kg, ${v}</text>'))
    x += wpx + 8
assert x - 8 <= 352
slot_x = 180 - 3 * U
ticks = "".join(f'<line x1="{slot_x + k * U}" y1="176" x2="{slot_x + k * U}" y2="220" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 3"/>' for k in range(1, 6))
figs["TheQuestion"] = "\n".join([
    txt(180, 36, "three items, each taken whole or left", 13, MUT, cls="fade", d=0.1),
    *blocks,
    g("up", 1.3, f'<rect x="{slot_x}" y="176" width="{6 * U}" height="44" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2.5"/>' + ticks
      + txt(180, 242, "the bag holds 6 kg", 14, LW, extra=' font-weight="600"')),
    txt(180, 162, "?", 20, LIME, extra=' font-weight="600"', cls="pop", d=1.7),
    caption("Which items, for the most value?", 2.0, y=280),
])

# ---------- Every choice: a take/skip tree ----------
leaves = []
for a in (1, 0):
    for b in (1, 0):
        for cc in (1, 0):
            pick = (a, b, cc)
            w = sum(it[1] for it, p in zip(ITEMS, pick) if p)
            v = sum(it[2] for it, p in zip(ITEMS, pick) if p)
            leaves.append((pick, w, v))
fit = [l for l in leaves if l[1] <= CAP]
best = max(fit, key=lambda l: l[2])
assert best == ((1, 0, 1), 6, 9) and len(leaves) == 8 and len(fit) == 6
LX = [25 + 44 * i for i in range(8)]
LEV_Y = [26, 66, 106, 146]


def node_x(level, idx):
    span = 8 >> level
    xs = LX[idx * span:(idx + 1) * span]
    return sum(xs) / len(xs)


tree = []
for level in range(3):
    d = 0.3 + 0.45 * level
    for idx in range(1 << level):
        x1, y1 = node_x(level, idx), LEV_Y[level]
        for side in (0, 1):
            x2, y2 = node_x(level + 1, idx * 2 + side), LEV_Y[level + 1]
            col, dash = (LIME, "") if side == 0 else (MUT, ' stroke-dasharray="4 3"')
            tree.append(f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1 + 5} L{x2:g} {y2 - 5}" fill="none" stroke="{col}" stroke-width="2"{dash}/>')
        tree.append(f'<circle class="pop" style="--d:{d - 0.1:.2f}s" cx="{x1:g}" cy="{y1}" r="5" fill="{LW}"/>')
    tree.append(txt(8, LEV_Y[level] + 28, ITEMS[level][0], 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=d))
for i, (pick, w, v) in enumerate(leaves):
    d = 1.75 + 0.12 * i
    heavy, top = w > CAP, (pick, w, v) == best
    fill, ink = (CORAL, INK) if heavy else (LIME, G) if top else (P, LW)
    tree.append(g("pop", d, f'<rect x="{LX[i] - 20}" y="{LEV_Y[3] - 6}" width="40" height="44" rx="7" fill="{fill}"/>'
                  f'<text x="{LX[i]}" y="{LEV_Y[3] + 12}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">${v}</text>'
                  f'<text x="{LX[i]}" y="{LEV_Y[3] + 30}" text-anchor="middle" class="code" font-size="13" fill="{ink}">{w}kg</text>'))
tree += [
    txt(352, 30, "take", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=0.2),
    txt(352, 48, "skip", 13, MUT, anchor="end", extra=' font-weight="600"', cls="fade", d=0.2),
    txt(180, 222, "3 items: 8 choices, 2 too heavy", 14, LW, extra=' font-weight="600"', cls="fade", d=2.9),
    txt(180, 248, "30 items: over 1,000,000,000", 15, CORAL, extra=' font-weight="600"', cls="fade", d=3.3),
    caption("Each item doubles the choices.", 3.7, y=280),
]
figs["EveryChoice"] = "\n".join(tree)

# ---------- Think first: smaller bags ----------
known = ROWS[2]
sb = []
sb.append(txt(180, 24, "best value with A and B, for each bag size", 13, MUT, cls="fade", d=0.1))
for c in range(CAP + 1):
    x = 16 + c * 48
    sb.append(txt(x + 21, 50, f"{c}kg", 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2))
    sb.append(cell(x, 58, 42, 36, f"${known[c]}" if known[c] else "0", "on", 14, "pop", 0.3 + 0.1 * c))
sb.append(g("drop", 1.2, f'<rect x="120" y="112" width="120" height="44" rx="10" fill="{LIME}"/>'
            f'<text x="180" y="140" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">C: 4 kg, $6</text>'))
sb.append(f'<path class="draw" style="--d:1.7s" pathLength="1" d="M150 158 L92 190" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>')
sb.append(f'<path class="draw" style="--d:1.7s" pathLength="1" d="M210 158 L268 190" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
sb.append(g("up", 2.0, f'<rect x="14" y="194" width="158" height="58" rx="10" fill="{P}"/>'
            + txt(93, 216, "C stays out", 14, LW, extra=' font-weight="600"') + txt(93, 238, "needs: ?", 14, MUT)))
sb.append(g("up", 2.3, f'<rect x="188" y="194" width="158" height="58" rx="10" fill="{P}"/>'
            + txt(267, 216, "C goes in", 14, LIME, extra=' font-weight="600"') + txt(267, 238, "needs: ?", 14, MUT)))
sb.append(caption("Can the old row answer both?", 2.8, y=282))
figs["SmallerBags"] = "\n".join(sb)

# ---------- The idea: the table ----------
tt = [frame(0.2, 0.6)]
tt += [tcell(0, c, "on", cls="pop", d=1.1 + 0.08 * c) for c in range(CAP + 1)]
tt.append(g("pop", 1.9, src_ring(2, 5, LIME)))
tt.append(readout_box(1.9))
tt.append(txt(180, 218, "this cell: the best value for a 5 kg", 14, LW, extra=' font-weight="600"', cls="fade", d=2.1))
tt.append(txt(180, 240, "bag, using items A and B", 14, LW, extra=' font-weight="600"', cls="fade", d=2.1))
tt.append(caption("Rows add items. Columns are bag sizes.", 2.6, y=282))
figs["TheTable"] = "\n".join(tt)

# ---------- Skip ----------
figs["Skip"] = "\n".join([
    frame(), filled(2),
    g("pop", 0.5, src_ring(2, 5, LW)),
    g("fade", 1.0, skip_arrow(3, 5)),
    tcell(3, 5, "on", cls="pop", d=1.4),
    readout_box(0.3),
    txt(180, 218, "skip C: the bag is still 5 kg", 14, LW, extra=' font-weight="600"', cls="fade", d=0.6),
    txt(180, 240, "best with A and B = $8", 14, LW, extra=' font-weight="600"', cls="fade", d=1.2),
    caption("Skip: copy the cell above.", 1.9, y=282),
])

# ---------- Take ----------
figs["Take"] = "\n".join([
    frame(), filled(2),
    g("pop", 0.5, src_ring(2, 6, MUT)),
    g("pop", 1.2, src_ring(2, 2, LIME)),
    g("fade", 1.7, take_arrow(3, 6, 4)),
    tcell(3, 6, "hit", cls="pop", d=2.3),
    readout_box(0.3),
    txt(180, 218, "take C: 6 kg − 4 kg = 2 kg left", 14, LW, extra=' font-weight="600"', cls="fade", d=0.8),
    txt(180, 240, "$6 + $3 = $9", 15, LIME, extra=' font-weight="600"', cls="fade code", d=2.0),
    caption("Take: value plus the room left.", 2.6, y=282),
])

# ---------- The rule: keep the bigger (synced to card 9) ----------
C = 9
t6 = at(C, "at six", default=3.6)
t6v = at(C, "nine", default=6.0)
t5 = at(C, "at five", default=6.8)
t5v = at(C, "eight", 2, default=9.0)
tcopy = at(C, "when", default=9.8)
tend = at(C, "above", default=12.0) + 0.5
bg = [frame(), filled(2), readout_box(0.2)]
# six: both arrows, value nine
bg.append(flash(src_ring(2, 6, LW) + skip_arrow(3, 6) + src_ring(2, 2, LIME) + take_arrow(3, 6, 4), t6, t5 - 0.1))
bg.append(tcell(3, 6, "hit", cls="pop", d=t6v))
# five: take reads B1 (zero)
bg.append(flash(src_ring(2, 5, LIME) + skip_arrow(3, 5, LIME) + src_ring(2, 1, MUT) + take_arrow(3, 5, 4, MUT), t5, tcopy - 0.1))
bg.append(tcell(3, 5, "on", cls="pop", d=t5v))
# too heavy: copy 0..3
bg.append(flash("".join(skip_arrow(3, c) for c in range(4)), tcopy + 0.3, tend))
bg += [tcell(3, c, "on", cls="fade", d=tcopy + 0.5 + 0.15 * c) for c in range(4)]
bg.append(tcell(3, 4, "hit", cls="fade", d=tend))
bg.append(swap_text(180, 218, ["6 kg: skip $8, take $6 + $3", "5 kg: skip $8, take $6 + $0", "0 to 3 kg: C is too heavy"],
                    [t6, t5, tcopy], fs=14))
bg.append(swap_text(180, 240, ["keep $9", "", "keep $8", "", "copy the cell above"], [t6v, t5, t5v, tcopy, tcopy + 0.4], fs=14, fill=LIME))
bg.append(caption("Each cell keeps the bigger choice.", tend + 0.3, y=282))
figs["Bigger"] = "\n".join(bg)

# ---------- The walk (synced to card 10) ----------
C = 10
row_start = {1: at(C, "item a", default=3.5), 2: at(C, "item b", default=7.0), 3: at(C, "item c", default=10.5)}
pins = {
    1: {0: row_start[1], 2: at(C, "two", default=4.6), 6: at(C, "three", default=6.0)},
    2: {0: row_start[2], 3: at(C, "five", default=8.0), 5: at(C, "eight", default=9.2), 6: at(C, "eight", default=9.2) + 0.5},
    3: {0: row_start[3], 4: at(C, "six", default=11.6), 5: at(C, "skips", default=13.0), 6: at(C, "nine", default=14.4)},
}
times = {}
for r, pin in pins.items():
    ks = sorted(pin)
    for a_, b_ in zip(ks, ks[1:]):
        for c in range(a_, b_ + 1):
            times[(r, c)] = pin[a_] + (pin[b_] - pin[a_]) * (c - a_) / (b_ - a_)
order = [(r, c) for r in (1, 2, 3) for c in range(CAP + 1)]
for (p, q) in zip(order, order[1:]):
    assert times[q] > times[p] + 0.15, (p, q, times[p], times[q])
tr = [frame(), filled(0), readout_box(0.3)]
for k, (r, c) in enumerate(order):
    t = times[(r, c)]
    nxt = times[order[k + 1]] - 0.05 if k + 1 < len(order) else None
    _, w, v = ITEMS[r - 1]
    kind = KINDS[r][c]
    if kind == "nofit":
        body = src_ring(r - 1, c, LW) + skip_arrow(r, c)
    else:
        sc, tc = (LW, MID) if kind == "skip" else (MID, LIME)
        body = src_ring(r - 1, c, sc) + skip_arrow(r, c, sc) + src_ring(r - 1, c - w, tc) + take_arrow(r, c, w, tc)
    tr.append(flash(body, t - 0.05, nxt))
    tr.append(tcell(r, c, state_of(r, c), cls="pop", d=t + 0.12))
labels = [f"+{n}: {w} kg, ${v}" for n, w, v in ITEMS]
tr.append(swap_text(180, 216, labels, [row_start[1], row_start[2], row_start[3]], fs=14))
notes = ["fits from 2 kg: $3", "", "alone: $5", "", "with A: $5 + $3 = $8", "", "take: $6 + $0 = $6", "skip: keep $8", "take: $6 + $3 = $9"]
note_t = [pins[1][2], pins[1][6] + 0.3, pins[2][3], pins[2][3] + 0.8, pins[2][5], row_start[3], pins[3][4], pins[3][5], pins[3][6]]
tr.append(swap_text(180, 240, notes, note_t, fs=14, fill=LIME))
tr.append(caption("The best for 6 kg is $9.", pins[3][6] + 0.6, y=282))
figs["Trace"] = "\n".join(tr)
TRACE_END = pins[3][6]

# ---------- Cost ----------
choices, cells_n = 2 ** 30, 30 * 1001
bar_w = max(3, round(328 * cells_n / choices))
figs["Cost"] = "\n".join([
    txt(180, 28, "30 items, a bag of 1,000", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 70, "every choice: 2 to the 30", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="78" width="328" height="26" rx="5" fill="{CORAL}"/>',
    txt(344, 126, f"{choices:,}", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 166, "table: 30 rows × 1,001 columns", 13, MUT, anchor="start", cls="fade", d=1.5),
    f'<rect class="grow" style="--d:1.6s" x="16" y="174" width="{bar_w}" height="26" rx="1.5" fill="{LIME}"/>',
    txt(28, 193, f"{cells_n:,} cells", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.8),
    txt(180, 238, "needs whole-number weights", 13, MUT, cls="fade", d=2.2),
    caption("Bars drawn to scale.", 2.6, y=276, color=MUT),
])

# ---------- Code cards ----------
figs["CodeTable"] = code_card("knapsack", y0=8, hl=(4, 8))
figs["CodeRow"] = code_card("knapsack_row", y0=30, hl=(3,)) + "\n" + caption("Right to left: each item once.", 1.6, y=250)
figs["CodeSplit"] = code_card("can_split", y0=8, hl=(9,))

# ---------- One row, right to left (synced to card 13) ----------
C = 13
RX0, RW_, RGP = 14, 44, 4


def rcx(c):
    return RX0 + c * (RW_ + RGP) + RW_ / 2


assert RX0 + 6 * (RW_ + RGP) + RW_ <= 352
RY = 122
tdown = at(C, "biggest", default=5.5)
s6, s6v = at(C, "at six", default=7.0), at(C, "nine", default=9.0)
s5, s5v = at(C, "at five", default=10.0), at(C, "stays", default=10.8)
s4, s4v = at(C, "at four", default=11.5), at(C, "six", 2, default=12.6)
before = ROWS[2]
after = ROWS[3]
orow = [txt(180, 26, "one row, after items A and B", 13, MUT, cls="fade", d=0.1),
        g("fade", 0.3, f'<rect x="230" y="38" width="116" height="30" rx="8" fill="{LIME}"/>'
          + txt(288, 58, "C: 4 kg, $6", 14, G, extra=' font-weight="600"'))]
orow += [txt(rcx(c), RY - 8, f"{c}", 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2) for c in range(CAP + 1)]
orow += [f'<rect x="{RX0 + c * (RW_ + RGP)}" y="{RY}" width="{RW_}" height="40" rx="6" fill="{LW}"/>' for c in range(CAP + 1)]
changes = {6: s6v, 4: s4v}
for c in range(CAP + 1):
    if c in changes:
        orow.append(swap_text(rcx(c), RY + 27, [str(before[c]), str(after[c])], [0.3, changes[c]], fs=18, fill=G))
    else:
        orow.append(txt(rcx(c), RY + 27, str(before[c]), 18, G, extra=' font-weight="600" class="code"', cls="", d=None))
orow += [f'<rect class="fade" style="--d:{changes[c]:.2f}s" x="{RX0 + c * (RW_ + RGP)}" y="{RY + 36}" width="{RW_}" height="4" rx="2" fill="{LIME}"/>' for c in changes]
# reads: arcs above the row from c-4 to c
steps = [(6, s6, s5 - 0.1, LIME), (5, s5, s4 - 0.1, MUT), (4, s4, None, LIME)]
for c, t_in, t_out, col in steps:
    body = arc(rcx(c - 4), rcx(c), RY - 22, 14, col) + ring(RX0 + (c - 4) * (RW_ + RGP), RY, RW_, 40, col)
    orow.append(flash(body, t_in, t_out))
# the right-to-left direction arrow and the pointer
orow.append(g("fade", tdown, arrow(rcx(6), RY + 78, rcx(4) - 10, RY + 78, LW, 2.5, 8) + txt(rcx(2), RY + 83, "biggest first", 13, LW, extra=' font-weight="600"')))
ptr_el = (f'<path d="M{rcx(4):g} {RY + 46} l-8 12 h16 z" fill="{LIME}"/>')
orow.append(g("fade", s6, walk(ptr_el, [(s5, RW_ + RGP), (s4, RW_ + RGP)])))
orow.append(readout_box(0.4, y=226, h=36))
orow.append(swap_text(180, 250, ["", "6: old $3 + $6 = $9 > $8", "5: $0 + $6 = $6, $8 stays", "4: $0 + $6 = $6 > $5"],
                      [0.4, s6, s5, s4], fs=14, fill=LW, final_fill=LW))
orow.append(caption("Reads come from the left: old values.", s4v + 0.5, y=286))
figs["OneRow"] = "\n".join(orow)

# ---------- Left to right takes an item twice (synced to card 14) ----------
C = 14
l2, l4, lmore, ltwice, lright = (at(C, "at two", default=4.5), at(C, "at four", default=7.0), at(C, "more", default=9.0),
                                 at(C, "twice", 2, default=10.5), at(C, "right", 3, default=11.5))
l3 = (l2 + l4) / 2
lr = [txt(180, 26, "item A on a row of zeros, left to right", 13, MUT, cls="fade", d=0.1),
      g("fade", 0.3, f'<rect x="230" y="38" width="116" height="30" rx="8" fill="{LIME}"/>'
        + txt(288, 58, "A: 2 kg, $3", 14, G, extra=' font-weight="600"'))]
lr += [txt(rcx(c), RY - 8, f"{c}", 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2) for c in range(CAP + 1)]
lr += [f'<rect x="{RX0 + c * (RW_ + RGP)}" y="{RY}" width="{RW_}" height="40" rx="6" fill="{LW}"/>' for c in range(CAP + 1)]
lr.append(f'<rect class="fade" style="--d:{lmore:.2f}s" x="{RX0 + 4 * (RW_ + RGP)}" y="{RY}" width="{RW_}" height="40" rx="6" fill="{CORAL}"/>')
new_v = {2: (3, l2 + 0.5), 3: (3, l3 + 0.4), 4: (6, lmore)}
for c in range(CAP + 1):
    if c in new_v:
        v, t = new_v[c]
        lr.append(swap_text(rcx(c), RY + 27, ["0", str(v)], [0.3, t], fs=18, fill=G, final_fill=INK if c == 4 else None))
    else:
        lr.append(txt(rcx(c), RY + 27, "0", 18, G, extra=' font-weight="600" class="code"'))
lr.append(flash(arc(rcx(0), rcx(2), RY - 22, 14, LIME), l2, l3 - 0.1))
lr.append(flash(arc(rcx(1), rcx(3), RY - 22, 14, LIME), l3, l4 - 0.1))
lr.append(flash(arc(rcx(2), rcx(4), RY - 22, 14, CORAL) + ring(RX0 + 2 * (RW_ + RGP), RY, RW_, 40, CORAL), l4))
lr.append(g("fade", l2, walk(f'<path d="M{rcx(4):g} {RY + 46} l-8 12 h16 z" fill="{LIME}"/>', [(l3, -(RW_ + RGP)), (l4, -(RW_ + RGP))])))
lr.append(readout_box(0.4, y=196, h=58))
lr.append(swap_text(180, 220, ["", "2: $0 + $3 = $3", "3: $0 + $3 = $3", "4: reads the new $3"], [0.4, l2, l3, l4], fs=14))
lr.append(swap_text(180, 243, ["", "$3 + $3 = $6: A twice ✗"], [0.4, ltwice - 0.2], fs=14, fill=CORAL))
lr.append(caption("Right to left reads only old values.", lright, y=284))
figs["LeftToRight"] = "\n".join(lr)

# ---------- A second shape: equal halves ----------
NUMS = [2, 3, 5]
hv = [txt(180, 30, "split into two groups with equal sums", 13, MUT, cls="fade", d=0.1)]
chip = lambda x, y, v, st="on": cell(x, y, 52, 44, v, st, 20)
# start positions in one row, end positions in two groups
start_x = [96, 154, 212]
end_x = [36, 94, 262]
for k, v in enumerate(NUMS):
    dx, dy = start_x[k] - end_x[k], 52 - 150
    hv.append(f'<g class="pop" style="--d:{0.3 + 0.15 * k:.2f}s"><g class="move" style="--d:2.4s;--dx:{dx}px;--dy:{dy}px">{chip(end_x[k], 150, v)}</g></g>')
hv.append(txt(180, 120, "total 10, so each half is 5", 15, LW, extra=' font-weight="600"', cls="fade", d=1.2))
hv.append(g("fade", 2.9, f'<rect x="26" y="142" width="130" height="60" rx="12" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            f'<rect x="252" y="142" width="72" height="60" rx="12" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
hv.append(txt(91, 226, "2 + 3 = 5", 15, LIME, extra=' font-weight="600" class="code"', cls="fade", d=3.1))
hv.append(txt(288, 226, "5", 15, LIME, extra=' font-weight="600" class="code"', cls="fade", d=3.1))
hv.append(caption("Can some numbers make exactly half?", 3.4, y=274))
figs["Halves"] = "\n".join(hv)

# ---------- Split walk: a row of yes/no (synced to card 17) ----------
C = 17
SX0, SW, SG = 16, 48, 8


def scx(s):
    return SX0 + s * (SW + SG) + SW / 2


SY = 120
z0 = at(C, "zero", default=6.0)
n2, n2m = at(C, "yes", 2, default=6.4) + 0.3, at(C, "two", 2, default=7.6)
n3 = at(C, "three marks", default=8.4)
n3five, n3three = at(C, "five", 1, default=9.0), at(C, "three", 2, default=9.8)
n5, nworks = at(C, "five is", default=10.6), at(C, "works", default=12.0)
half = 5
# replay the walk the code does, with the times the narration gives
can = [True] + [False] * half
events = []   # (time, sum, read, ok, number)
plan = {2: (n2, n2m), 3: (n3, n3three), 5: (n5, n5 + 0.6)}
for x in NUMS:
    t_a, t_b = plan[x]
    sums = list(range(half, x - 1, -1))
    for k, s in enumerate(sums):
        t = t_a + (t_b - t_a) * k / max(1, len(sums) - 1)
        if x == 3:
            t = [n3five, (n3five + n3three) / 2, n3three][k]
        events.append((t, s, s - x, can[s - x], x))
        if can[s - x]:
            can[s] = True
assert can == [True, False, True, True, False, True]
for p, q in zip(events, events[1:]):
    assert q[0] > p[0] + 0.12, (p, q)
sw = [txt(180, 26, "can some of 2, 3, 5 make each sum?", 13, MUT, cls="fade", d=0.1)]
sw += [txt(scx(s), SY - 30, f"sum {s}" if s == 0 else str(s), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2) for s in range(half + 1)]
sw += [f'<rect x="{SX0 + s * (SW + SG)}" y="{SY}" width="{SW}" height="40" rx="6" fill="{P}" stroke="{MID}" stroke-width="1.5"/>' for s in range(half + 1)]
marked = {0: z0}
for t, s, rd, ok, x in events:
    if ok and s not in marked:
        marked[s] = t + 0.3
for s, t in marked.items():
    st = "hit"
    sw.append(cell(SX0 + s * (SW + SG), SY, SW, 40, "✓", st, 20, "pop", t))
# number chips, the current one lit
for k, x in enumerate(NUMS):
    cx_ = 150 + k * 50
    sw.append(cell(cx_ - 20, 44, 40, 32, x, "panel", 16, "fade", 0.3))
    t_on = plan[x][0]
    t_off = plan[NUMS[k + 1]][0] - 0.05 if k + 1 < len(NUMS) else None
    sw.append(flash(cell(cx_ - 20, 44, 40, 32, x, "hit", 16), t_on, t_off))
sw.append(txt(126, 66, "number", 13, MUT, anchor="end", cls="fade", d=0.3))
# reads: arcs above the row from s-x to s, one per event
for k, (t, s, rd, ok, x) in enumerate(events):
    t_out = events[k + 1][0] - 0.05 if k + 1 < len(events) else nworks - 0.1
    col = LIME if ok else MUT
    sw.append(flash(arc(scx(rd), scx(s), SY - 2, 10 + 3 * x, col, 2.2), t, t_out))
# pointer under the row walks the sums of each pass, from half down
hops, pos = [], half
for t, s, rd, ok, x in events:
    if s != pos:
        hops.append((t, (pos - s) * (SW + SG) * 1))
        pos = s
final_pos = pos
ptr_s = f'<path d="M{scx(final_pos):g} {SY + 46} l-8 12 h16 z" fill="{LW}"/>'
# walk() wants each hop's offset relative to the place after it: moving left from pos to s means the
# element was (pos - s) cells to the right before the hop
sw.append(g("fade", n2, walk(ptr_s, hops)))
sw.append(readout_box(0.4, y=192, h=56))
sw.append(swap_text(180, 216, ["0 is always yes", "number 2: 0 + 2 makes 2", "number 3: 2 + 3 = 5, 0 + 3 = 3", "number 5: 0 + 5 = 5"],
                    [z0, n2, n3, n5], fs=14))
sw.append(swap_text(180, 238, ["", "5 is reachable: the split works ✓"], [0.4, nworks], fs=14, fill=LIME))
sw.append(g("pop", nworks, ring(SX0 + 5 * (SW + SG), SY, SW, 40, LIME, 3)))
sw.append(caption("Two groups of five.", nworks + 0.5, y=282))
figs["SplitWalk"] = "\n".join(sw)
SPLIT_POS = final_pos

# ---------- Where it shows up ----------
def panel(y, title, body, d, h=60):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


figs["Variants"] = "\n".join([
    panel(6, "Subset sum: make a target", txt(22, 50, "can 2, 4, 7 make 11? yes, 4 + 7", 13, LW, anchor="start"), 0.2),
    panel(74, "Equal partition: two equal halves", txt(22, 118, "a subset sum with target half the total", 13, LW, anchor="start"), 0.7),
    panel(142, "Budgeting: pick projects", txt(22, 186, "cost is the weight, return is the value", 13, LW, anchor="start"), 1.2),
    panel(210, "Every total you can reach", txt(22, 254, "the yes or no row, read whole", 13, LW, anchor="start"), 1.7),
])

# ---------- Spot it ----------
items = ["Each item used at most once", "A limit: weight, money, a sum", "Best value, or a yes or no", "The limit is a small whole number"]
sp = []
for k, it in enumerate(items):
    y = 10 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="216" width="344" height="68" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="242" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Skip it, or take it and fill the rest?</text></g>')
figs["SpotIt"] = "\n".join(sp)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12 or float(m.group(1)) == 1, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
src = open(os.path.join(HERE, "knapsack.py")).read()
for func, lines in CODE_SHOWN.items():
    for l in lines:
        assert l in src, (func, l)
print(len(figs), "figures;", "timed" if WORDS else "default timings", "; trace ends", round(TRACE_END, 2))
