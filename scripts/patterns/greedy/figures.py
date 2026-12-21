"""Generate the greedy short's figures (inner SVG only, no braces).

Run: python3 -I scripts/patterns/greedy/figures.py src/components/shorts/figures/greedy
Animation times on the walk cards come from public/shorts/greedy/audio/manifest.json
(looked up by phrase with at(); the defaults are used before the narration exists).
"""
import itertools, json, os, re, sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# The example: six meetings (start hour, end hour), listed by start.
M = {"A": (1, 9), "B": (2, 4), "C": (3, 5), "D": (6, 8), "E": (7, 11), "F": (10, 12)}
BY_START = sorted(M, key=lambda k: M[k][0])      # A B C D E F
BY_END = sorted(M, key=lambda k: M[k][1])        # B C D A E F
PICKED = ["B", "D", "F"]
assert BY_END == ["B", "C", "D", "A", "E", "F"]

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", "greedy", "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, nth=None, default=0.0, end=False, last=False):
    """Start time of the nth occurrence of phrase in card's narration (end: its end; last: start of its last word). Card 1 is the cover."""
    if not CARDS:
        return default
    c = CARDS[card - 1]
    toks = [norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(ph)] == ph]
    if nth is None:
        assert len(hits) == 1, (card, phrase, hits)
        nth = 0
    assert len(hits) > nth, (card, phrase, hits)
    i = hits[nth]
    j = i + len(ph) - 1
    return c["words"][j][1] if end else c["words"][j][0] if last else c["words"][i][0]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def X(t):
    """Main timeline: hours 0..12 across x 30..330."""
    return 30 + 25 * t


def a(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=0.0):
    return f'<text{a(cls, d)} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=0.0):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


STYLE = {"meet": (LW, G), "pick": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "ghost": (P, LW)}


def lab(s, e):
    return f"{s}–{e}"


def bar(s, e, y, h=20, state="meet", label=None, cls="", d=0.0, fs=12, stroke=None):
    """A bar from hour s to hour e with its hours inside."""
    fill, ink = STYLE[state]
    x0, x1 = X(s), X(e)
    label = lab(s, e) if label is None else label
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    parts = [f'<rect x="{x0:g}" y="{y}" width="{x1 - x0:g}" height="{h}" rx="5" fill="{fill}"{st}/>']
    if label:
        parts.append(txt((x0 + x1) / 2, y + h / 2 + fs * 0.36, label, fs, ink, extra=' font-weight="600"'))
    return f'<g{a(cls, d)}>' + "".join(parts) + "</g>"


def mbar(k, y, **kw):
    s, e = M[k]
    return bar(s, e, y, **kw)


def lock(x, y, color=LIME, cls="", d=0.0):
    """A small padlock whose body's top-left corner is (x, y)."""
    return (f'<g{a(cls, d)}><path d="M{x + 2.5:g} {y} v-3 a3.5 3.5 0 0 1 7 0 v3" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<rect x="{x:g}" y="{y:g}" width="12" height="9" rx="2" fill="{color}"/></g>')


def axis(y, lo=0, hi=12, step=1, cls="fade", d=0.1, label_y=None):
    label_y = label_y if label_y is not None else y - 8
    out = [f'<line x1="{X(lo):g}" y1="{y}" x2="{X(hi):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5"/>']
    for t in range(lo, hi + 1, step):
        out.append(f'<line x1="{X(t):g}" y1="{y - 3}" x2="{X(t):g}" y2="{y + 3}" stroke="{MUT}" stroke-width="1.5"/>')
        out.append(txt(X(t), label_y, str(t), 12, MUT))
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


def move(inner, d, dx=0, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'


def out(inner, d):
    return f'<g class="out" style="--d:{d:.2f}s">{inner}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, code=False, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = out(el, times[k + 1] - 0.05)
        parts.append(el)
    return "\n".join(parts)


def box(y, h=40, d=0.2, x=30, w=300, stroke=None):
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{st}/>'


def outline(x0, y0, x1, y1, color=LIME, dash=False, cls="fade", d=0.0, w=2.5):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect{a(cls, d)} x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" rx="6" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


def coin(x, y, v, state="meet", r=19):
    fill, ink = {"meet": (LW, G), "pick": (LIME, G), "bad": (CORAL, INK), "done": (MID, MUT)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">{v}</text>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...]); an empty list is a blank line."""
    h = h or (len(lines) * lh + 34)
    o = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
         f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if not parts:
            continue
        width = 22 + 16 * ind + fs * 0.6 * sum(len(t) for t, _ in parts)
        assert width <= 344, (width, parts)
        if i in hl:
            o.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        o.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(o)


def check_code(lines, fns):
    """The code on a card must match the tested functions in greedy.py line for line (blank lines aside)."""
    blocks = open(os.path.join(HERE, "greedy.py")).read().split("\n\n\n")
    body = []
    for fn in fns:
        body += next(b for b in blocks if b.startswith(f"def {fn}(")).strip().splitlines()
    shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines if parts]
    assert shown == body, "\n".join(f"{x!r}\n{y!r}" for x, y in zip(shown, body) if x != y)


K, W = LIME, LW
figs = {}

# ---------- Cover: the three locked meetings ----------
cv = [axis(40, d=0.1, label_y=30)]
for r, k in enumerate(BY_START):
    st = "pick" if k in PICKED else "done"
    y = 56 + r * 30
    cv.append(mbar(k, y, h=22, state=st, cls="up", d=0.2 + 0.1 * r))
    if k in PICKED:
        cv.append(lock(X(M[k][1]) + 5, y + 9, cls="pop", d=1.0 + 0.2 * PICKED.index(k)))
cv.append(caption("Lock in the best choice. Never undo it.", 1.8, y=270))
figs["Cover"] = "\n".join(cv)

# ---------- The question (card 2) ----------
tq = [axis(40, d=0.1, label_y=30), txt(352, 12, "hours", 12, MUT, anchor="end", cls="fade", d=0.1)]
for r, k in enumerate(BY_START):
    tq.append(mbar(k, 56 + r * 30, h=22, cls="up", d=0.4 + 0.25 * r))
tq.append(bold(180, 250, "one room, one meeting at a time", 14, LW, cls="fade", d=2.2))
tq.append(caption("Pick the most, with no clashes.", 2.8, y=278))
figs["TheQuestion"] = "\n".join(tq)

# ---------- Every group (card 3) ----------
def fits(group):
    g = sorted((M[k] for k in group), key=lambda m: m[1])
    return all(g[i + 1][0] >= g[i][1] for i in range(len(g) - 1))


groups = [c for r in range(7) for c in itertools.combinations(BY_START, r)]
assert len(groups) == 64
best = max(len(g) for g in groups if fits(g))
assert best == 3
eg = []
for i, g in enumerate(groups):
    col, row_ = i % 16, i // 16
    x, y = 14 + col * 21, 16 + row_ * 21
    fill = LIME if fits(g) and len(g) == best else (LW if fits(g) else MID)
    eg.append(f'<rect class="pop" style="--d:{0.3 + 0.03 * i:.2f}s" x="{x}" y="{y}" width="18" height="18" rx="4" fill="{fill}"/>')
n_fit = sum(fits(g) for g in groups)
n_best = sum(fits(g) and len(g) == best for g in groups)
legend = [(LIME, f"{n_best} fit with 3 meetings"), (LW, "fit"), (MID, "clash")]
lx = [14, 200, 268]
for (c, s), x in zip(legend, lx):
    eg.append(f'<g class="fade" style="--d:2.4s"><rect x="{x}" y="118" width="12" height="12" rx="3" fill="{c}"/>{txt(x + 18, 129, s, 13, MUT, anchor="start")}</g>')
eg += [bold(180, 172, "6 meetings: 64 groups", 16, LW, cls="fade", d=2.8),
       txt(180, 204, "40 meetings:", 14, MUT, cls="fade", d=3.4),
       bold(180, 230, "over 1,000,000,000,000 groups", 16, CORAL, cls="fade", d=3.7),
       caption("Each new meeting doubles the groups.", 4.4, y=276)]
figs["EveryGroup"] = "\n".join(eg)

# ---------- The idea: lock in, never undo (card 4) ----------
li = []
cols = [70, 180, 290]
opts = [(4, 9, 6), (7, 2, 5), (3, 8, 1)]
oy = [44, 74, 104]
SY = 160
T_LOCK = [at(4, "one choice at a time", default=4.5), at(4, "takes the choice", default=6.5), at(4, "looks best", default=7.5)]
T_LOCK = [T_LOCK[0], max(T_LOCK[0] + 1.2, T_LOCK[1]), max(T_LOCK[0] + 2.4, T_LOCK[2] + 0.4)]
T_UNDO = at(4, "never goes back", default=9.0)
li.append(txt(180, 20, "at each step, take the best-looking option", 13, MUT, cls="fade", d=0.3))
for k, (cxk, vals) in enumerate(zip(cols, opts)):
    t = T_LOCK[k]
    bi = vals.index(max(vals))
    li.append(f'<rect class="fade" style="--d:.4s" x="{cxk - 34}" y="{SY}" width="68" height="34" rx="8" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="5 4"/>')
    li.append(txt(cxk, SY + 54, f"step {k + 1}", 13, MUT, cls="fade", d=0.4))
    for j, v in enumerate(vals):
        chip = (f'<rect x="{cxk - 30}" y="{{Y}}" width="60" height="26" rx="6" fill="{{F}}"/>'
                f'<text x="{cxk}" y="{{TY}}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{v}</text>')
        if j == bi:
            el = chip.replace("{Y}", str(SY + 4)).replace("{TY}", str(SY + 22)).replace("{F}", LIME)
            li.append(f'<g class="fade" style="--d:{0.6 + 0.2 * k:.2f}s">{move(el, t, 0, oy[j] - SY - 4)}</g>')
        else:
            el = chip.replace("{Y}", str(oy[j])).replace("{TY}", str(oy[j] + 18)).replace("{F}", LW)
            li.append(f'<g class="gone" style="--d:{t:.2f}s"><g class="fade" style="--d:{0.6 + 0.2 * k:.2f}s">{el}</g></g>')
    li.append(lock(cxk + 38, SY + 13, cls="pop", d=t + 0.5))
# never undo: a back arrow from step 3 to step 1, crossed out
li.append(f'<path class="draw" style="--d:{T_UNDO:.2f}s" pathLength="1" d="M290 {SY + 66} Q180 {SY + 110} 70 {SY + 66} m8 -2 l-8 2 l4 7" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="1 0" stroke-linecap="round"/>')
li.append(bold(180, SY + 102, "✗ never undo", 15, CORAL, cls="pop", d=T_UNDO + 0.6))
figs["LockIn"] = "\n".join(li)

# ---------- A first try: earliest start (card 5) ----------
T_A = at(5, "that is one to nine", default=5.0)
T_BUSY = at(5, "it holds the room", default=6.5)
T_F = at(5, "only ten to twelve", default=8.0)
T_TWO = at(5, "that makes two", default=9.5)
tr = [axis(40, d=0.1, label_y=30), txt(30, 12, "sorted by start", 12, MUT, anchor="start", cls="fade", d=0.1)]
RY = lambda r: 52 + r * 28
tr.append(f'<rect class="fade" style="--d:{T_BUSY:.2f}s" x="{X(1):g}" y="{RY(1) - 4}" width="{X(9) - X(1):g}" height="{RY(4) + 24 - RY(1) + 4}" rx="6" fill="{CORAL}" opacity=".18"/>')
tr.append(vline(X(9), 44, RY(5) + 24, CORAL, d=T_BUSY))
for r, k in enumerate(BY_START):
    if k == "A":
        tr.append(mbar(k, RY(r), cls="up", d=0.3))
    elif k == "F":
        tr.append(mbar(k, RY(r), cls="up", d=0.3 + 0.12 * r))
    else:
        tr.append(f'<g class="gone" style="--d:{T_BUSY + 0.6:.2f}s">{mbar(k, RY(r), cls="up", d=0.3 + 0.12 * r)}</g>')
tr.append(outline(X(1) - 3, RY(0) - 3, X(9) + 3, RY(0) + 23, LIME, d=T_A))
tr.append(mbar("A", RY(0), state="pick", cls="fade", d=T_A + 0.3))
tr.append(lock(X(9) + 6, RY(0) + 8, cls="pop", d=T_A + 0.5))
tr.append(bold(X(9) - 6, RY(5) + 16, "busy until 9", 13, CORAL, anchor="end", cls="fade", d=T_BUSY + 0.3))
tr.append(mbar("F", RY(5), state="pick", cls="fade", d=T_F + 0.2))
tr.append(lock(X(12) + 6, RY(5) + 8, cls="pop", d=T_F + 0.4))
tr.append(box(226, 34, d=T_TWO - 0.1, x=60, w=240))
tr.append(bold(180, 249, "2 meetings, yet 3 fit ✗", 15, CORAL, cls="fade", d=T_TWO))
tr.append(caption("Starting first is not safe.", T_TWO + 1.2, y=284))
figs["Trap"] = "\n".join(tr)

# ---------- Think first: what a choice leaves (card 6) ----------
T_19 = at(6, "one to nine leaves", default=4.0)
T_24 = at(6, "now look at", default=7.0)
rl = [axis(36, d=0.1, label_y=26),
      txt(16, 66, "pick", 13, MUT, anchor="start", cls="fade", d=0.3),
      bar(1, 9, 52, state="pick", cls="up", d=T_19),
      lock(X(9) + 6, 60, cls="pop", d=T_19 + 0.3),
      outline(X(9) + 20, 50, X(12) + 2, 74, LIME, dash=True, d=T_19 + 0.6, w=2),
      bar(10, 12, 84, cls="up", d=T_19 + 1.0),
      bold(16, 124, "room left: 1 more fits", 14, LW, anchor="start", cls="fade", d=T_19 + 1.4),
      f'<line class="fade" style="--d:{T_24 - 0.3:.2f}s" x1="16" y1="142" x2="344" y2="142" stroke="{MID}" stroke-width="2"/>',
      txt(16, 176, "pick", 13, MUT, anchor="start", cls="fade", d=T_24),
      bar(2, 4, 162, state="pick", cls="up", d=T_24),
      lock(X(4) + 4, 170, cls="pop", d=T_24 + 0.3),
      outline(X(4) + 20, 160, X(12) + 2, 184, LIME, dash=True, d=T_24 + 0.6, w=2),
      bold(16, 222, "room left: ?", 14, LW, anchor="start", cls="fade", d=T_24 + 1.2),
      caption("Where does the free time start?", T_24 + 2.0, y=272)]
figs["RoomLeft"] = "\n".join(rl)

# ---------- The idea: ends first (card 8) ----------
T_E4 = at(8, "two to four ends first", default=3.0)
T_ANY = at(8, "any meeting", default=5.0)
T_LK = at(8, "lock in two to four", default=10.0)
ef = [axis(36, d=0.1, label_y=26),
      mbar("B", 50, cls="up", d=0.3), txt(X(4) + 22, 65, "ends at 4", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_E4),
      mbar("A", 80, cls="up", d=0.5), txt(X(9) + 6, 95, "ends at 9", 13, MUT, anchor="start", cls="fade", d=T_E4 + 0.4),
      vline(X(4), 44, 108, LIME, d=T_E4), vline(X(9), 44, 108, CORAL, d=T_E4 + 0.4),
      txt(16, 140, "can follow 9", 13, MUT, anchor="start", cls="fade", d=T_ANY),
      txt(16, 200, "can follow 4", 13, MUT, anchor="start", cls="fade", d=T_ANY + 1.0)]
chips9 = ["10–12"]
chips4 = ["6–8", "7–11", "10–12"]
cxs = [130, 200, 286]
for j, s in enumerate(chips4):
    ef.append(f'<g class="pop" style="--d:{T_ANY + 1.2 + 0.25 * j:.2f}s"><rect x="{cxs[j] - 30}" y="184" width="60" height="24" rx="6" fill="{LW}"/>{bold(cxs[j], 201, s, 13, G)}</g>')
ef.append(f'<g class="pop" style="--d:{T_ANY + 0.2:.2f}s"><rect x="{cxs[2] - 30}" y="124" width="60" height="24" rx="6" fill="{LW}"/>{bold(cxs[2], 141, "10–12", 13, G)}</g>')
ef.append(f'<path class="draw" style="--d:{T_ANY + 2.2:.2f}s" pathLength="1" d="M{cxs[2]} 152 V178 m-6 -7 l6 7 l6 -7" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
ef.append(txt(cxs[2] - 38, 168, "also here", 13, LIME, anchor="end", cls="fade", d=T_ANY + 2.4))
ef.append(mbar("B", 50, state="pick", cls="fade", d=T_LK))
ef.append(lock(X(4) + 5, 58, cls="pop", d=T_LK + 0.2))
ef.append(caption("Ending first never leaves less room.", T_LK + 0.6, y=258))
figs["EndsFirst"] = "\n".join(ef)

# ---------- Why it works: the exchange (card 9) ----------
T_BEST = at(9, "take any best schedule", default=3.0)
T_SWAP = at(9, "swap its first meeting", default=7.0)
T_B24 = at(9, "for two to four", default=8.5, last=False)
T_EF = at(9, "which ends first", default=9.5)
T_EARLY = at(9, "it ends even earlier", default=10.0)
T_STAYS = at(9, "the count stays three", default=13.0)
LY = 120
ex = [axis(36, d=0.1, label_y=26),
      txt(16, LY - 12, "a best schedule", 13, MUT, anchor="start", cls="fade", d=T_BEST)]
for k in ["D", "F"]:
    ex.append(mbar(k, LY, h=24, cls="up", d=T_BEST + 0.3 + 0.3 * "DF".index(k)))
T_DROPIN = T_EF + 0.8
ex.append(out(mbar("C", LY, h=24, cls="up", d=T_BEST + 0.1), T_DROPIN - 0.05))
ex.append(out(outline(X(3) - 3, LY - 3, X(5) + 3, LY + 27, CORAL, d=T_SWAP), T_DROPIN - 0.05))
ex.append(out(txt(X(3), 62, "ends first", 13, LIME, cls="fade", d=T_EF), T_DROPIN))
ex.append(f'<g class="fade" style="--d:{T_B24 + 0.3:.2f}s">{move(mbar("B", LY, h=24, state="pick"), T_DROPIN, 0, 70 - LY)}</g>')
ex.append(lock(X(4) + 5, LY + 8, cls="pop", d=T_DROPIN + 0.5))
ex.append(f'<rect class="fade" style="--d:{T_EARLY:.2f}s" x="{X(4) + 2:g}" y="{LY + 32}" width="{X(6) - X(4) - 4:g}" height="6" rx="3" fill="{LIME}"/>')
ex.append(txt(X(5), LY + 58, "4 is before 6: no clash ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=T_EARLY + 0.4))
ex.append(box(206, 36, d=T_STAYS - 0.1, x=70, w=220))
ex.append(bold(180, 230, "still 3 meetings ✓", 15, LIME, cls="fade", d=T_STAYS))
ex.append(caption("The swap never hurts.", T_STAYS + 1.2, y=278))
figs["Exchange"] = "\n".join(ex)

# ---------- After one lock, the same problem (card 10) ----------
T_DROP = at(10, "drop every meeting", default=3.0)
T_LEFT = at(10, "what is left", default=5.5)
T_AGAIN = at(10, "so the same choice", default=8.0)
sp = [axis(36, d=0.1, label_y=26), txt(352, 12, "sorted by end", 12, MUT, anchor="end", cls="fade", d=0.1)]
RY2 = lambda r: 48 + r * 27
for r, k in enumerate(BY_END):
    if k == "B":
        sp.append(mbar(k, RY2(r), state="pick", cls="up", d=0.3))
        sp.append(lock(X(4) + 5, RY2(r) + 8, cls="pop", d=0.6))
    elif M[k][0] < 4:
        sp.append(f'<g class="gone" style="--d:{T_DROP + 0.6:.2f}s">{mbar(k, RY2(r), cls="up", d=0.3 + 0.1 * r)}</g>')
    else:
        sp.append(mbar(k, RY2(r), cls="up", d=0.3 + 0.1 * r))
sp.append(vline(X(4), 30, RY2(5) + 26, LIME, d=T_DROP))
sp.append(txt(16, RY2(5) + 15, "before 4: drop", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=T_DROP + 0.6))
sp.append(outline(X(6) - 6, RY2(2) - 6, X(12) + 6, RY2(5) + 26, LIME, dash=True, d=T_LEFT, w=2))
sp.append(bold(X(9), 228, "the same problem, smaller", 14, LIME, cls="fade", d=T_LEFT + 0.4))
sp.append(caption("The same choice is safe again.", T_AGAIN, y=272))
figs["SameProblem"] = "\n".join(sp)

# ---------- The walk (card 11), synced to the narration ----------
C = 11
T = [at(C, "two to four lock it", default=5.0), at(C, "three to five", default=6.5), at(C, "six to eight", default=8.5),
     at(C, "one to nine", default=9.5), at(C, "seven to eleven", default=10.5), at(C, "ten to twelve", default=12.5)]
# "lock" 0 is in the title; the body's locks are occurrences 1, 2 and 3
V = [at(C, "lock it", default=6.0), at(C, "skip", 0, default=7.5), at(C, "lock", 2, default=9.0),
     at(C, "skip", 1, default=10.0), at(C, "skip", 2, default=12.0), at(C, "lock", 3, default=13.0)]
assert V == sorted(V) and all(T[r] < V[r] for r in range(6))
T_SORT = at(C, "sort by end time", default=2.5)
T_DONE = at(C, "three meetings and none undone", default=14.0)
RW = lambda r: 50 + r * 26
wk = [axis(36, d=0.1, label_y=26),
      txt(16, 12, "sorted by end", 12, MUT, anchor="start", cls="fade", d=T_SORT)]
for r, k in enumerate(BY_END):
    wk.append(mbar(k, RW(r), cls="up", d=T_SORT + 0.1 * r))
# current meeting outline
for r, k in enumerate(BY_END):
    s, e = M[k]
    el = outline(X(s) - 3, RW(r) - 3, X(e) + 3, RW(r) + 23, LIME, d=T[r])
    wk.append(el if r == 5 else out(el, T[r + 1] - 0.05))
# verdicts on the bars
free = None
verd, times = [], []
for r, k in enumerate(BY_END):
    s, e = M[k]
    if free is None or s >= free:
        wk.append(mbar(k, RW(r), state="pick", cls="fade", d=V[r]))
        wk.append(lock(X(e) + 5, RW(r) + 7, cls="pop", d=V[r] + 0.1))
        verd.append(f"{lab(s, e)}: lock, free at {e}" if free is None else f"{s} ≥ {free}: lock, free at {e}")
        free = e
    else:
        wk.append(mbar(k, RW(r), state="done", cls="fade", d=V[r]))
        verd.append(f"{s} < {free}: clash, skip")
    times.append(T[r])
# the "free from" line: starts at hour 0, jumps to 4, 8, 12 on each lock
locks = [V[r] for r, k in enumerate(BY_END) if k in PICKED]
line = (f'<line x1="{X(12):g}" y1="42" x2="{X(12):g}" y2="{RW(5) + 26}" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
        + txt(X(12), RW(5) + 40, "free", 12, LIME, extra=' font-weight="600"'))
wk.append(f'<g class="fade" style="--d:{T_SORT + 0.6:.2f}s">{walk(line, [(locks[0] + 0.3, X(0) - X(4)), (locks[1] + 0.3, X(4) - X(8)), (locks[2] + 0.3, X(8) - X(12))])}</g>')
wk.append(box(224, 36, d=T[0] - 0.2, x=30, w=300))
wk.append(swap_text(180, 248, verd + ["3 meetings, none undone ✓"], times + [T_DONE], fs=15, final_fill=LIME))
wk.append(swap_text(352, 12, ["locked 0", "locked 1", "locked 2", "locked 3"], [T_SORT] + [t + 0.1 for t in locks], fs=12, fill=LIME, anchor="end"))
wk.append(caption("Six checks, one pass.", T_DONE + 1.0, y=284))
figs["Trace"] = "\n".join(wk)

# ---------- Cost (card 12): sort and sweep to scale, every group as a digit count ----------
nlogn, n = 1_660_964, 100_000
full = 328
w_sweep = round(full * n / nlogn)
figs["Cost"] = "\n".join([
    bold(180, 28, "steps for n = 100,000 meetings", 14, LW, cls="fade", d=0.1),
    txt(16, 62, "sort by end, n log n", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="70" width="{full}" height="24" rx="5" fill="{MUT}"/>',
    bold(344, 114, "about 1,700,000", 14, MUT, anchor="end", cls="fade", d=1.2),
    txt(16, 142, "sweep, n", 13, MUT, anchor="start", cls="fade", d=1.4),
    f'<rect class="grow" style="--d:1.5s" x="16" y="150" width="{w_sweep}" height="24" rx="3" fill="{LIME}"/>',
    bold(16 + w_sweep + 10, 168, "100,000", 14, LIME, anchor="start", cls="fade", d=1.8),
    txt(16, 210, "every group, 2 to the n", 13, MUT, anchor="start", cls="fade", d=2.2),
    bold(16, 236, "a number 30,103 digits long", 16, CORAL, anchor="start", cls="fade", d=2.5),
    caption("Sort and sweep bars drawn to scale.", 3.0, y=280, color=MUT),
])

# ---------- Code: pick meetings (card 13) ----------
code_m = [
    (0, [("def ", K), ("end_of(meeting):", W)]),
    (1, [("return ", K), ("meeting[1]", W)]),
    (0, []),
    (0, [("def ", K), ("pick_meetings(meetings):", W)]),
    (1, [("meetings = sorted(meetings, key=end_of)", W)]),
    (1, [("picked, free_at = [], float(", W), ('"-inf"', MUT), (")", W)]),
    (1, [("for ", K), ("start, end ", W), ("in ", K), ("meetings:", W)]),
    (2, [("if ", K), ("start >= free_at:", W)]),
    (3, [("picked.append((start, end))", LIME)]),
    (3, [("free_at = end", LIME)]),
    (1, [("return ", K), ("picked", W)]),
]
check_code(code_m, ["end_of", "pick_meetings"])
figs["CodeMeetings"] = code_window(code_m, y0=8, h=284, hl=(7, 8, 9))

# ---------- When greedy fails: coins (card 14) ----------
C = 14
T_C4 = at(C, "four then one", default=5.0)
T_C1 = at(C, "then one", 0, default=6.0, last=True)
T_C1b = at(C, "then one", 1, default=6.8, last=True)
T_3C = at(C, "that is three coins", default=7.5)
T_BEST2 = at(C, "but three plus three", default=9.0)
BANK = {4: 92, 3: 150, 1: 208}
BY_ = 62
TY = 150
SLOTS = [110, 160, 210]
co = [txt(180, 22, "make 6 with the fewest coins", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      txt(16, BY_ + 5, "coins", 13, MUT, anchor="start", cls="fade", d=0.3)]
for v, x in BANK.items():
    co.append(f'<g class="pop" style="--d:{0.4 + 0.15 * [4, 3, 1].index(v):.2f}s">{coin(x, BY_, v)}</g>')
co.append(box(36, 52, d=0.6, x=250, w=96))
co.append(txt(298, 54, "left", 12, MUT, cls="fade", d=0.6))
co.append(swap_text(298, 78, ["6", "2", "1", "0"], [0.8, T_C4 + 0.5, T_C1 + 0.5, T_C1b + 0.5], fs=18, final_fill=LIME))
co.append(txt(16, TY + 5, "greedy", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=T_C4 - 0.3))
for x in SLOTS:
    co.append(f'<circle class="fade" style="--d:{T_C4 - 0.3:.2f}s" cx="{x}" cy="{TY}" r="19" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>')
for t, v, slot in [(T_C4, 4, 0), (T_C1, 1, 1), (T_C1b, 1, 2)]:
    co.append(f'<g class="fade" style="--d:{t:.2f}s">{move(coin(SLOTS[slot], TY, v), t + 0.15, BANK[v] - SLOTS[slot], BY_ - TY)}</g>')
# after taking 4, only 2 is left: 4 and 3 are too big
for v in (4, 3):
    co.append(out(bold(BANK[v] + 16, BY_ - 14, "✗", 15, CORAL, cls="pop", d=T_C1 - 0.2), T_BEST2))
co.append(bold(250, TY + 6, "3 coins ✗", 15, CORAL, anchor="start", cls="fade", d=T_3C))
co.append(txt(16, 225, "best", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_BEST2))
for j, x in enumerate(SLOTS[:2]):
    co.append(f'<g class="pop" style="--d:{T_BEST2 + 0.3 + 0.3 * j:.2f}s">{coin(x, 220, 3, "pick")}</g>')
co.append(bold(250, 226, "2 coins ✓", 15, LIME, anchor="start", cls="fade", d=T_BEST2 + 1.0))
co.append(caption("Biggest first is not always fewest.", T_BEST2 + 1.8, y=280))
figs["Coins"] = "\n".join(co)

# ---------- One counterexample rules greedy out (card 15) ----------
C = 15
T_LEFT2 = at(C, "but it left two", default=4.0)
T_BACK = at(C, "greedy cannot go back", default=6.0)
T_TRY = at(C, "before you trust", default=8.5)
T_DP = at(C, "coins like these", default=11.5)


def chip(x, y, s, fill=LW, ink=G, w=None):
    w = w or (len(s) * 8 + 18)
    return f'<rect x="{x - w / 2:g}" y="{y - 14}" width="{w:g}" height="26" rx="7" fill="{fill}"/>' + bold(x, y + 4, s, 14, ink)


def arrow(x0, x1, y, color=MUT):
    return f'<path d="M{x0} {y} H{x1} m-6 -5 l6 5 l-6 5" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'


bk = [txt(16, 24, "greedy", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3),
      f'<g class="fade" style="--d:.4s">{chip(32, 48, "6")}{arrow(48, 70, 48)}</g>',
      f'<g class="fade" style="--d:.7s"><circle cx="88" cy="48" r="15" fill="{CORAL}"/>{bold(88, 54, "4", 15, INK)}</g>',
      lock(100, 28, CORAL, cls="pop", d=1.0),
      f'<g class="fade" style="--d:{T_LEFT2:.2f}s">{arrow(108, 130, 48)}{chip(168, 48, "2 left", fill=P, ink=LW)}{arrow(206, 226, 48)}</g>',
      f'<g class="fade" style="--d:{T_LEFT2 + 0.5:.2f}s">{chip(256, 48, "1 + 1")}</g>',
      bold(344, 53, "3 ✗", 15, CORAL, anchor="end", cls="fade", d=T_LEFT2 + 0.9),
      txt(16, 98, "best", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_BACK),
      f'<g class="fade" style="--d:{T_BACK:.2f}s">{chip(32, 122, "6")}{arrow(48, 70, 122)}</g>',
      f'<g class="fade" style="--d:{T_BACK + 0.2:.2f}s"><circle cx="88" cy="122" r="15" fill="{LIME}"/>{bold(88, 128, "3", 15, G)}{arrow(108, 130, 122)}{chip(168, 122, "3 left", fill=P, ink=LW)}{arrow(206, 226, 122)}{chip(256, 122, "3")}</g>',
      bold(344, 127, "2 ✓", 15, LIME, anchor="end", cls="fade", d=T_BACK + 0.6),
      # greedy cannot trade back: a crossed-out arrow from the 3 up to the locked 4
      f'<path class="draw" style="--d:{T_BACK + 0.9:.2f}s" pathLength="1" d="M88 104 V68 m-5 7 l5 -7 l5 7" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>',
      bold(100, 92, "no trade back", 13, CORAL, anchor="start", cls="fade", d=T_BACK + 1.2),
      f'<g class="up" style="--d:{T_TRY:.2f}s"><rect x="8" y="158" width="344" height="40" rx="10" fill="{P}"/>'
      + bold(24, 184, "1", 15, LIME, anchor="start") + txt(44, 184, "Try to break greedy with a small case.", 14, LW, anchor="start") + "</g>",
      f'<g class="up" style="--d:{T_DP:.2f}s"><rect x="8" y="206" width="344" height="40" rx="10" fill="{P}"/>'
      + bold(24, 232, "2", 15, LIME, anchor="start") + txt(44, 232, "It breaks? Use dynamic programming.", 14, LW, anchor="start") + "</g>",
      caption("One counterexample is enough.", T_DP + 1.4, y=280)]
figs["BreakIt"] = "\n".join(bk)

# ---------- A second shape: shortest task first (card 16) ----------
C = 16
TIMES, BUDGET = [5, 2, 7, 1, 3], 10
SORTED_T = sorted(TIMES)
T_SHORT = at(C, "take the shortest task", default=6.0)
T_TK = [at(C, "one then two", default=8.0), at(C, "then two", default=8.5, last=True), at(C, "then three", default=9.0, last=True)]
T_FIVE = at(C, "five more", default=10.5)
T_FIT = at(C, "three tasks fit", default=13.0)
U, LX0, LANE = 28, 30, 176
tk = [txt(16, 24, "tasks, in minutes", 13, MUT, anchor="start", cls="fade", d=0.2)]
CHX = lambda j: 46 + j * 58
for j, v in enumerate(TIMES):
    tk.append(f'<g class="up" style="--d:{0.3 + 0.12 * j:.2f}s"><rect x="{CHX(j) - 22}" y="34" width="44" height="28" rx="6" fill="{LW}"/>{bold(CHX(j), 53, str(v), 15, G)}</g>')
tk.append(txt(16, 92, "shortest first", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_SHORT))
for j, v in enumerate(SORTED_T):
    src = TIMES.index(v)
    el = f'<rect x="{CHX(j) - 22}" y="102" width="44" height="28" rx="6" fill="{LW}"/>{bold(CHX(j), 121, str(v), 15, G)}'
    tk.append(f'<g class="fade" style="--d:{T_SHORT:.2f}s">{move(el, T_SHORT + 0.1 + 0.1 * j, CHX(src) - CHX(j), 34 - 102)}</g>')
# the 10-minute lane
tk.append(txt(16, LANE - 10, "10 minutes", 13, MUT, anchor="start", cls="fade", d=T_SHORT))
tk.append(f'<rect class="fade" style="--d:{T_SHORT:.2f}s" x="{LX0}" y="{LANE}" width="{BUDGET * U}" height="28" rx="6" fill="none" stroke="{MUT}" stroke-width="2"/>')
used = 0
for j, v in enumerate(SORTED_T[:3]):
    t = T_TK[j]
    tk.append(f'<g class="pop" style="--d:{t:.2f}s"><rect x="{CHX(j) - 22}" y="102" width="44" height="28" rx="6" fill="{LIME}"/>{bold(CHX(j), 121, str(v), 15, G)}</g>')
    tk.append(f'<g class="grow" style="--d:{t + 0.1:.2f}s"><rect x="{LX0 + used * U + 1}" y="{LANE + 2}" width="{v * U - 2}" height="24" rx="4" fill="{LIME}"/>{bold(LX0 + used * U + v * U / 2, LANE + 19, str(v), 14, G)}</g>')
    used += v
assert used == 6
# five more would overflow
tk.append(f'<g class="pop" style="--d:{T_FIVE:.2f}s"><rect x="{CHX(3) - 22}" y="102" width="44" height="28" rx="6" fill="{CORAL}"/>{bold(CHX(3), 121, "5", 15, INK)}</g>')
tk.append(f'<rect class="fade" style="--d:{T_FIVE + 0.2:.2f}s" x="{LX0 + used * U}" y="{LANE + 2}" width="{5 * U}" height="24" rx="4" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>')
tk.append(vline(LX0 + BUDGET * U, LANE - 6, LANE + 34, CORAL, dash=False, d=T_FIVE + 0.2))
tk.append(f'<g class="fade" style="--d:{T_FIVE + 0.6:.2f}s"><rect x="{CHX(4) - 22}" y="102" width="44" height="28" rx="6" fill="{MID}"/>{bold(CHX(4), 121, "7", 15, MUT)}</g>')
tk.append(box(220, 34, d=T_TK[0] - 0.2, x=40, w=280))
tk.append(swap_text(180, 243, ["used 1 of 10", "used 3 of 10", "used 6 of 10", "6 + 5 = 11: stop", "3 tasks fit ✓"],
                    [T_TK[0] + 0.2, T_TK[1] + 0.2, T_TK[2] + 0.2, T_FIVE + 0.2, T_FIT], fs=15, final_fill=LIME))
tk.append(caption("Shortest first, until one does not fit.", T_FIT + 1.0, y=282))
figs["Tasks"] = "\n".join(tk)

# ---------- Code: most tasks (card 17) ----------
code_t = [
    (0, [("def ", K), ("most_tasks(times, budget):", W)]),
    (1, [("count = used = 0", W)]),
    (1, [("for ", K), ("t ", W), ("in ", K), ("sorted(times):", W)]),
    (2, [("if ", K), ("used + t > budget:", W)]),
    (3, [("break", CORAL)]),
    (2, [("used += t", LIME)]),
    (2, [("count += 1", LIME)]),
    (1, [("return ", K), ("count", W)]),
]
check_code(code_t, ["most_tasks"])
figs["CodeTasks"] = code_window(code_t, y0=26, hl=(3, 4)) + "\n" + caption("Every later task is longer, so stop.", 2.4, y=270, color=MUT)

# ---------- Where it shows up (card 18) ----------
def panel(y, title, sub, d, glyph=""):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="54" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 23}" font-size="15" font-weight="600" fill="{LIME}">{esc(title)}</text>'
            f'<text x="22" y="{y + 43}" font-size="13" fill="{MUT}">{esc(sub)}</text>{glyph}</g>')


def dots(y, pts, edges, color=LW):
    s = "".join(f'<line x1="{pts[i][0]}" y1="{y + pts[i][1]}" x2="{pts[j][0]}" y2="{y + pts[j][1]}" stroke="{color}" stroke-width="2"/>' for i, j in edges)
    return s + "".join(f'<circle cx="{x}" cy="{y + yy}" r="4" fill="{color}"/>' for x, yy in pts)


C = 18
vt = [at(C, "dijkstra's shortest paths", default=0.5), at(C, "prim's and kruskal's", default=3.5),
      at(C, "huffman coding", default=7.0), at(C, "knapsack is greedy", default=11.0)]
g1 = dots(0, [(270, 27), (300, 14), (300, 40), (334, 27)], [(0, 1), (1, 3)], LIME)
g2 = dots(62, [(270, 14), (300, 40), (320, 14), (338, 36)], [(0, 1), (1, 2), (1, 3)], LIME)
g3 = (f'<rect x="268" y="{124 + 12}" width="20" height="30" rx="3" fill="{LW}"/><rect x="292" y="{124 + 22}" width="20" height="20" rx="3" fill="{LIME}"/>'
      f'<rect x="316" y="{124 + 30}" width="20" height="12" rx="3" fill="{LIME}"/>')
figs["Variants"] = "\n".join([
    panel(8, "Dijkstra's algorithm", "shortest paths", vt[0], g1),
    panel(70, "Prim's and Kruskal's", "minimum spanning trees", vt[1], g2),
    panel(132, "Huffman coding", "builds a Huffman tree", vt[2], g3),
    panel(194, "Knapsack", "part of an item: greedy ✓   whole items: ✗", vt[3]),
    caption("Greedy, with a proof behind it.", vt[3] + 1.5, y=280),
])

# ---------- Spot it (card 19) ----------
items = ["The most or the fewest of something", "Built one choice at a time", "Sorted by the right thing first"]
sp2 = []
for k, it in enumerate(items):
    y = 14 + k * 52
    sp2.append(f'<g class="up" style="--d:{0.3 + 0.4 * k:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
               f'<text x="30" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
               f'<text x="56" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp2.append(f'<g class="pop" style="--d:2.0s"><rect x="8" y="190" width="344" height="80" rx="12" fill="{LIME}"/>'
           f'<text x="180" y="216" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
           f'<text x="180" y="240" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Can I swap my choice into</text>'
           f'<text x="180" y="260" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">any best answer without losing?</text></g>')
figs["SpotIt"] = "\n".join(sp2)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if CARDS else "(default timings)")
