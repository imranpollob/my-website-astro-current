"""Generate the lc-encode-and-decode-strings short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-encode-and-decode-strings/figures.py src/components/shorts/figures/lc-encode-and-decode-strings
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (decode, encode, encode_escape, encode_plain, trace_decode, trace_encode,  # noqa: E402
                      trace_escape_decode)

SLUG = "lc-encode-and-decode-strings"
OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W, S = LIME, LW, MUT

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
WARN = []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, n=1, default=None, end=False):
    """Start (or end) time of the n-th spoken occurrence of a phrase on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(w) for w in c["text"].split()]
            if len(toks) != len(c["words"]):
                break
            p = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
            if len(hits) >= n:
                i = hits[n - 1]
                return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]
            break
    if default is None:
        raise KeyError((title, phrase, n))
    if MAN:
        WARN.append((title, phrase, n))
    return default


def speech_end(title, default=14.0):
    for c in MAN:
        if c["text"].startswith(title):
            return c["words"][-1][1]
    return default


# ---------- helpers (from the two-pointers, serialize-tree and lc-two-sum templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def life(inner, t_in, t_out=None, cls="fade"):
    out = cls_g(inner, cls, t_in)
    return cls_g(out, "out", t_out) if t_out is not None else out


def panel(y=232, h=40, d=0.3, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    keep = [k for k in range(len(values)) if k + 1 == len(values) or times[k + 1] - times[k] >= 0.7]
    values = [values[k] for k in keep]
    times = [times[k] for k in keep]
    fills = [fills[k] for k in keep] if fills else None
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def swap_code(x, y, values, times, fs=14, fill=LW, fills=None, anchor="middle"):
    """Like swap_text, in the code font, for values that are strings of the problem."""
    parts = []
    keep = [k for k in range(len(values)) if k + 1 == len(values) or times[k + 1] - times[k] >= 0.45]
    values = [values[k] for k in keep]
    times = [times[k] for k in keep]
    fills = [fills[k] for k in keep] if fills else None
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else fill
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LW, w=2.5, cls="", d=None):
    """A straight arrow with a small head at (x2, y2)."""
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 9 * math.cos(a - 0.45), y2 - 9 * math.sin(a - 0.45)
    hx2, hy2 = x2 - 9 * math.cos(a + 0.45), y2 - 9 * math.sin(a + 0.45)
    at_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{at_}><path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def code_window(lines, y0=10, h=None, fs=13, lh=24, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- characters of a line of text ----------
# light chip = a character of a string, lime chip = a count or an ending comma, outlined chip = a mark or a backslash
KIND = {"t": (LW, G, None), "n": (LIME, G, None), "m": (P, LIME, LIME), "bad": (CORAL, INK, None), "dim": (MID, LW, None)}


def ch(x, y, c, w=22, h=28, kind="t", fs=14):
    fill, ink, stroke = KIND[kind]
    st = f' stroke="{stroke}" stroke-width="1.6"' if stroke else ""
    return (f'<rect x="{x + 1:g}" y="{y:g}" width="{w - 2:g}" height="{h}" rx="4" fill="{fill}"{st}/>'
            f'<text class="code" x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(c)}</text>')


def chip(x, y, s, w=None, h=28, fill=LW, ink=G, fs=14, quote=True):
    """A whole string of the problem on a rounded chip, written with quotes so an empty string shows."""
    label = f'"{s}"' if quote else s
    w = w or max(36, 8.6 * len(label) + 18)
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="8" fill="{fill}"/>'
            f'<text class="code" x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text>'), w


def entry_kinds(text):
    """For each character of a length-prefix line: 'n' count, 'm' mark, 't' string. Uses the tested trace."""
    kinds = ["t"] * len(text)
    for i, j, n, s, nxt in trace_decode(text):
        for k in range(i, j):
            kinds[k] = "n"
        kinds[j] = "m"
    return kinds


def line_cells(x0, y, text, kinds, w, h=28, fs=14):
    """One svg string per character, so a caller can time each one."""
    return [ch(x0 + k * w, y, c, w, h, kinds[k], fs) for k, c in enumerate(text)]


def mark(x, y, ok, d, fs=17):
    col = LIME if ok else CORAL
    return cls_g(f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{"✓" if ok else "✗"}</text>', "pop", d)


def tri(cx, y, color=LIME):
    return f'<path d="M{cx:g} {y:g} L{cx - 6:g} {y + 11:g} L{cx + 6:g} {y + 11:g} Z" fill="{color}"/>'


def jump_arc(x1, x2, y, depth, color=LIME, d=0.0, w=2.5):
    mid = (x1 + x2) / 2
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y:g} Q{mid:g} {y + 2 * depth:g} {x2:g} {y:g}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def paper(x, y, w=88, h=74, lines=4, color=LW):
    """A sheet of text, its lines drawn as bars: the format is not shown."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{color}"/>']
    for i in range(lines):
        lw = w - 24 - (18 if i == lines - 1 else (i % 2) * 8)
        out.append(f'<rect x="{x + 12}" y="{y + 14 + i * 14}" width="{lw}" height="6" rx="3" fill="{MUT}"/>')
    return "".join(out)


# ---------- the examples ----------
OURS = ["no", "a,b", "", "1#"]
SAFE = ["tea", "go", "sun"]
LINE = encode(OURS)
assert LINE == "2#no3#a,b0#2#1#" and len(LINE) == 15
ROWS = trace_decode(LINE)
assert [r[3] for r in ROWS] == OURS == decode(LINE)
KINDS = entry_kinds(LINE)
PLAIN = encode_plain(OURS)
ESCL = encode_escape(OURS)
assert PLAIN == "no,a,b,,1#," and ESCL == "no,a\\,b,,1#,"
assert encode(SAFE) == "3#tea2#go3#sun"

figs = {}
T = {}  # card titles; checked against the YAML by check_yaml()
T["problem"] = "Pack a list into one line, then unpack it."
T["rules"] = "Any character can appear, even a comma."
T["think"] = "How does the reader find where each string ends?"
T["comma"] = "Put a comma after each string."
T["break"] = "A comma inside a string looks like an end."
T["escape"] = "Mark the commas that belong to a string."
T["escwalk"] = "The reader checks every character."
T["esccost"] = "It works, but it grows and it fiddles."
T["key"] = "Say how long it is, then skip over it."
T["why"] = "The first hash mark is always the mark."
T["enc"] = "Write the length, a hash mark, then the string."
T["dec1"] = "Read the length, then jump that far."
T["dec2"] = "A hash mark inside a string is skipped."
T["codeenc"] = "Encoding writes the length, a mark, then the string."
T["codedec"] = "Decoding finds a mark, then jumps."
T["cost"] = "Same speed, and much less growth."
T["watch"] = "Look for the hash mark from where you stand."

# =====================================================================================
# Cover: a list, one line, the same list
# =====================================================================================
cov = [bold(45, 52, "list", 13, MUT, cls="fade", d=0.1), bold(180, 52, "one line", 13, MUT, cls="fade", d=0.1), bold(315, 52, "same list", 13, MUT, cls="fade", d=0.1)]
for k, s in enumerate(SAFE):
    c, _ = chip(14, 66 + 38 * k, s, 62, 30, quote=False)
    cov.append(cls_g(c, "up", 0.2 + 0.15 * k))
    c, _ = chip(284, 66 + 38 * k, s, 62, 30, quote=False)
    cov.append(cls_g(c, "up", 1.5 + 0.15 * k))
cov += [arrow(82, 105, 116, 105, LIME, 2.5, "fade", 0.8),
        cls_g(paper(122, 70, 116, 70, 4), "pop", 1.0),
        arrow(244, 105, 278, 105, LIME, 2.5, "fade", 1.3),
        cls_g(f'<rect x="100" y="188" width="160" height="48" rx="24" fill="{LIME}"/>'
              f'<text x="180" y="220" text-anchor="middle" font-size="22" font-weight="600" fill="{G}" class="h">match ✓</text>', "pop", 2.0),
        caption("Pack it. Unpack it.", 2.4, y=278)]
figs["Cover"] = "\n".join(cov)

# =====================================================================================
# The problem: machine 1 -> one line -> machine 2
# =====================================================================================
t1 = T["problem"]
p_first = at(t1, "The first packs", 1, 3.0)
p_second = at(t1, "The second gets", 1, 6.5)
p_share = at(t1, "share nothing", 1, 11.0)
p_here = at(t1, "Here tea", 1, 13.0)
pr = [panel(y=14, h=50, d=0.2), bold(26, 44, "machine 1", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k, s in enumerate(SAFE):
    c, _ = chip(126 + 68 * k, 24, s, 60, 30, quote=False)
    pr.append(cls_g(c, "up", 0.5 + 0.2 * k))
pr += [arrow(180, 68, 180, 98, LIME, 2.5, "fade", p_first),
       bold(196, 88, "first function", 13, LIME, anchor="start", cls="fade", d=p_first + 0.2),
       cls_g(paper(116, 104, 128, 40, 2), "pop", p_first + 0.7),
       bold(180, 160, "one string, sent away", 13, MUT, cls="fade", d=p_first + 1.0),
       arrow(180, 170, 180, 198, LIME, 2.5, "fade", p_second),
       bold(196, 190, "second function", 13, LIME, anchor="start", cls="fade", d=p_second + 0.2),
       panel(y=204, h=50, d=p_second), bold(26, 234, "machine 2", 13, MUT, anchor="start", cls="fade", d=p_second + 0.2)]
for k, s in enumerate(SAFE):
    c, _ = chip(126 + 68 * k, 214, s, 60, 30, quote=False)
    pr.append(cls_g(c, "up", p_second + 0.9 + 0.2 * k))
pr += [cls_g(f'<path d="M8 160 H100 M260 160 H352" stroke="{MID}" stroke-width="2" stroke-dasharray="4 5"/>', "fade", p_share),
       caption("Nothing is shared but the line.", p_share + 0.4, y=282)]
figs["TheProblem"] = "\n".join(pr)

# =====================================================================================
# The rules: any character, empty strings, empty list, decode sees only the line
# =====================================================================================
t2 = T["rules"]
r_any = at(t2, "any character", 1, 2.5)
r_empty = at(t2, "can be empty", 1, 8.0)
r_list = at(t2, "list can be empty", 1, 10.0)
r_never = at(t2, "never sees the list", 1, 13.0)
r_marks = at(t2, "So whatever", 1, 17.0)
ru = []
y = 12
ru.append(cls_g(f'<rect x="8" y="{y}" width="344" height="76" rx="12" fill="{P}"/>', "up", r_any - 0.3))
ru.append(txt(20, y + 22, "any character", 13, MUT, anchor="start", cls="fade", d=r_any - 0.2))
xs = 20
for k, s in enumerate(["a,b", "1#", "x,y", "\\"]):
    c, w = chip(xs, y + 34, s, None, 28)
    ru.append(cls_g(c, "pop", r_any + 0.5 + 0.35 * k))
    xs += w + 10
y = 98
ru.append(cls_g(f'<rect x="8" y="{y}" width="344" height="76" rx="12" fill="{P}"/>', "up", r_empty - 0.3))
ru.append(txt(20, y + 22, "empty is allowed", 13, MUT, anchor="start", cls="fade", d=r_empty - 0.2))
c, w = chip(20, y + 34, "", 40, 28)
ru.append(cls_g(c, "pop", r_empty + 0.2))
ru.append(txt(70, y + 53, "a string", 13, MUT, anchor="start", cls="fade", d=r_empty + 0.3))
ru.append(cls_g(f'<rect x="170" y="{y + 34}" width="40" height="28" rx="8" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="4 4"/>', "pop", r_list))
ru.append(txt(220, y + 53, "the whole list", 13, MUT, anchor="start", cls="fade", d=r_list + 0.1))
y = 184
ru.append(cls_g(f'<rect x="8" y="{y}" width="344" height="76" rx="12" fill="{P}"/>', "up", r_never - 0.3))
ru.append(txt(20, y + 22, "the second function gets", 13, MUT, anchor="start", cls="fade", d=r_never - 0.2))
ru.append(cls_g(paper(20, y + 32, 70, 34, 2), "pop", r_never))
ru.append(bold(104, y + 56, "only the line", 15, LIME, anchor="start", cls="fade", d=r_never + 0.3))
ru.append(cls_g(bold(260, y + 56, "list", 15, LW, anchor="start") + f'<path d="M254 {y + 44} L300 {y + 64} M300 {y + 44} L254 {y + 64}" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>', "pop", r_never + 0.8))
ru.append(caption("Any content must be safe.", r_marks, y=284))
figs["TheRules"] = "\n".join(ru)

# =====================================================================================
# Think first: one long run of characters, where are the cuts?
# =====================================================================================
t3 = T["think"]
f_run = at(t3, "one long run", 1, 3.0)
f_side = at(t3, "side by side", 1, 6.0)
f_cannot = at(t3, "cannot tell", 1, 10.0)
f_what = at(t3, "What must", 1, 13.5)
th = []
for k, s in enumerate(SAFE):
    x0 = [28, 134, 214][k]
    c, _ = chip(x0, 20, s, 8.6 * len(s) + 22 if s != "tea" else 80, 30, quote=False)
    th.append(cls_g(c, "up", f_side - 0.3 + 0.35 * k))
RUN = "".join(SAFE)
assert RUN == "teagosun"
RW_, RX0, RY_ = 38, 28, 120
for k, c in enumerate(RUN):
    th.append(cls_g(ch(RX0 + k * RW_, RY_, c, RW_, 36, "t", 18), "pop", f_side + 1.2 + 0.1 * k))
th.append(arrow(180, 56, 180, 108, LIME, 2.5, "fade", f_side + 0.9))
th.append(bold(196, 88, "side by side", 13, MUT, anchor="start", cls="fade", d=f_side + 1.0))
for k in range(1, 8):
    th.append(cls_g(bold(RX0 + k * RW_, 112, "?", 15, CORAL), "pop", f_cannot + 0.12 * k))
th.append(cls_g(bold(180, 190, "where does tea stop?", 15, LW), "fade", f_cannot + 0.4))
th.append(caption("Where are the cuts?", f_what, y=250))
figs["ThinkEnds"] = "\n".join(th)

# =====================================================================================
# The obvious way: a comma after each string, cut at every comma
# =====================================================================================
t5 = T["comma"]
o_write = at(t5, "Write each string", 1, 1.5)
o_read = at(t5, "To read", 1, 5.0)
o_back = at(t5, "come out", 1, 9.0)
SAFEL = encode_plain(SAFE)
assert SAFEL == "tea,go,sun,"
CW, CX0, CY = 28, 26, 72
ob = [bold(180, 22, "write", 13, MUT, cls="fade", d=o_write - 0.2)]
spans = [(0, 3), (4, 6), (7, 10)]   # string cells, the comma follows each
pos = 0
for k, s in enumerate(SAFE):
    t = o_write + 0.2 + 0.9 * k
    cells = "".join(ch(CX0 + (pos + m) * CW, CY, c, CW, 32, "t", 16) for m, c in enumerate(s))
    ob.append(cls_g(cells, "pop", t))
    ob.append(cls_g(ch(CX0 + (pos + len(s)) * CW, CY, ",", CW, 32, "n", 16), "pop", t + 0.35))
    pos += len(s) + 1
# cut marks, then the three strings fall out
ob.append(bold(180, 138, "read: cut at every comma", 13, MUT, cls="fade", d=o_read - 0.2))
pos = 0
for k, s in enumerate(SAFE):
    cx = CX0 + (pos + len(s)) * CW + CW / 2
    ob.append(cls_g(f'<path d="M{cx:g} {CY - 8} V{CY + 42}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>', "fade", o_read + 0.2 + 0.45 * k))
    pos += len(s) + 1
for k, s in enumerate(SAFE):
    c, _ = chip([26, 118, 192][k], 170, s, 66 if s == "tea" else 60 if s == "sun" else 50, 30, quote=False)
    ob.append(cls_g(c, "up", o_read + 1.6 + 0.3 * k))
ob.append(cls_g(bold(180, 236, "tea, go, sun  ✓", 17, LIME), "pop", o_back))
figs["CommaWay"] = "\n".join(ob)

# =====================================================================================
# The cost of the comma: a comma inside a string looks like an end
# =====================================================================================
t6 = T["break"]
b_now = at(t6, "Now the second", 1, 2.0)
b_one = at(t6, "one comma too many", 1, 6.0)
b_cut = at(t6, "Cutting at every", 1, 9.0)
b_five = at(t6, "five", 1, 13.0)
b_cannot = at(t6, "cannot tell", 1, 16.0)
bk = []
# the list on top
xs = 14
for k, s in enumerate(OURS):
    c, w = chip(xs, 14, s, None, 28)
    bk.append(cls_g(c, "up", 0.2 + 0.15 * k))
    xs += w + 10
bk.append(txt(180, 62, "four strings, the second has a comma", 13, MUT, cls="fade", d=b_now))
# the written line: ending commas lime, the comma that belongs light with a coral ring
BCW, BX0, BY = 28, 26, 84
bad_idx = PLAIN.index(",a,b,") + 2     # the comma inside "a,b"
assert PLAIN[bad_idx] == "," and bad_idx == 4
ends = [k for k, c in enumerate(PLAIN) if c == "," and k != bad_idx]
for k, c in enumerate(PLAIN):
    kind = "n" if k in ends else "t"
    bk.append(cls_g(ch(BX0 + k * BCW, BY, c, BCW, 32, kind, 16), "pop", b_now + 0.6 + 0.07 * k))
bk.append(cls_g(f'<rect x="{BX0 + bad_idx * BCW - 1}" y="{BY - 4}" width="{BCW + 2}" height="40" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/>', "pop", b_one))
bk.append(cls_g(bold(BX0 + bad_idx * BCW + BCW / 2, BY + 62, "a comma that belongs", 12, CORAL), "fade", b_one + 0.3))
# cuts at every comma
for k, c in enumerate(PLAIN):
    if c == ",":
        bk.append(cls_g(f'<path d="M{BX0 + k * BCW + BCW / 2:g} {BY - 8} V{BY + 42}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>', "fade", b_cut + 0.3 + 0.2 * ends.index(k) if k in ends else b_cut + 0.5))
# the pieces
pieces = PLAIN.split(",")[:-1]
assert pieces == ["no", "a", "b", "", "1#"]
px = 14
for k, s in enumerate(pieces):
    c, w = chip(px, 190, s, None, 28, fill=LW if k not in (1, 2) else CORAL, ink=G if k not in (1, 2) else INK)
    bk.append(cls_g(c, "up", b_cut + 1.2 + 0.2 * k))
    px += w + 8
bk.append(cls_g(bold(180, 252, "5 pieces, not 4  ✗", 17, CORAL), "pop", b_five))
bk.append(caption("An ending and a comma look alike.", b_cannot, y=284))
figs["CommaBreaks"] = "\n".join(bk)

# =====================================================================================
# A better way: a backslash before every comma that belongs to a string
# =====================================================================================
t7 = T["escape"]
e_back = at(t7, "Put a backslash", 1, 1.5)
e_plain = at(t7, "Now a plain comma", 1, 6.0)
e_pair = at(t7, "A backslash and", 1, 8.5)
e_second = at(t7, "second one", 1, 15.0, end=True)
ECW, ECX0 = 27, 18
es = [bold(180, 20, "plain line", 13, MUT, cls="fade", d=0.2)]
for k, c in enumerate(PLAIN):
    es.append(cls_g(ch(ECX0 + k * ECW, 30, c, ECW, 30, "n" if k != 4 else "t", 15), "fade", 0.3 + 0.03 * k))
es.append(cls_g(f'<rect x="{ECX0 + 4 * ECW - 1}" y="26" width="{ECW + 2}" height="38" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/>', "pop", e_back + 0.3))
es.append(arrow(180, 70, 180, 100, LIME, 2.5, "fade", e_back + 0.8))
es.append(bold(196, 91, "backslash before it", 13, LIME, anchor="start", cls="fade", d=e_back + 0.9))
es.append(bold(180, 118, "escaped line", 13, MUT, cls="fade", d=e_back + 1.0))
ek = ["t", "t", "n", "t", "m", "t", "t", "n", "n", "t", "t", "n"]
assert len(ESCL) == 12 and ESCL[4] == "\\"
for k, c in enumerate(ESCL):
    tt = e_back + 1.2 + 0.05 * k
    el = ch(ECX0 + k * ECW, 128, c, ECW, 30, ek[k], 15)
    if k == 4:
        es.append(cls_g(el, "drop", e_back + 1.6))
    else:
        es.append(cls_g(el, "fade", tt))
es.append(cls_g(f'<rect x="{ECX0 + 4 * ECW - 1}" y="124" width="{2 * ECW + 2}" height="38" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>', "pop", e_pair))
es.append(bold(192, 184, "backslash + comma", 12, LIME, anchor="start", cls="fade", d=e_pair + 0.3))
es.append(bold(192, 200, "= a comma in the string", 12, LIME, anchor="start", cls="fade", d=e_pair + 0.4))
es.append(cls_g(bold(ECX0 + 2.5 * ECW, 184, "ends", 12, LIME), "fade", e_plain + 0.2))
# a backslash inside a string is doubled
es.append(panel(y=214, h=58, d=e_second - 3.2))
es.append(cls_g(txt(20, 238, "a backslash in a string:", 13, MUT, anchor="start"), "fade", e_second - 3.0))
es.append(cls_g(ch(206, 224, "\\", 28, 30, "t", 15), "pop", e_second - 2.6))
es.append(cls_g(bold(244, 244, "→", 15, LW), "fade", e_second - 2.0))
es.append(cls_g(ch(262, 224, "\\", 28, 30, "m", 15) + ch(290, 224, "\\", 28, 30, "t", 15), "pop", e_second - 1.4))
es.append(caption("Two kinds of comma, told apart.", e_second + 0.3, y=288))
figs["EscapeIdea"] = "\n".join(es)

# =====================================================================================
# The escape walk: the reader goes through the line, one character at a time
# =====================================================================================
t8 = T["escwalk"]
w_go = at(t8, "goes through", 1, 1.5)
w_plain = at(t8, "A plain character", 1, 5.0)
w_back = at(t8, "A backslash says", 1, 8.0)
w_comma = at(t8, "A plain comma", 1, 12.0)
w_end = speech_end(t8, 17.0)
EV = trace_escape_decode(ESCL)
assert len(EV) == 12
WCW, WX0, WY = 27, 18, 24
t_ev = [w_go + 0.3, w_plain + 0.2, w_plain + 1.4, w_plain + 2.1, w_back + 0.1, w_back + 1.6, w_back + 2.6,
        w_comma + 0.1, w_comma + 1.2, w_comma + 1.9, w_comma + 2.7, w_comma + 3.5]
assert all(t_ev[k] - t_ev[k - 1] >= 0.7 for k in range(1, len(t_ev))), t_ev
ew = [txt(180, 16, "the line", 12, MUT, cls="fade", d=0.2)]
for k, c in enumerate(ESCL):
    ew.append(cls_g(ch(WX0 + k * WCW, WY, c, WCW, 30, ek[k] if ek[k] != "t" else "t", 15), "fade", 0.3))
# the pointer steps along
cx_of = [WX0 + e[0] * WCW + WCW / 2 for e in EV]
# one move layer per step
inner = tri(cx_of[-1], 58)
for k in range(len(EV) - 1, 0, -1):
    dx = cx_of[k - 1] - cx_of[k]
    if dx:
        inner = f'<g class="move" style="--d:{t_ev[k]:.2f}s;--dx:{dx:.1f}px;--dy:0px">{inner}</g>'
ew.append(life(inner, t_ev[0] - 0.2, t_ev[-1] + 0.9))
ACT = {"add": "plain: add it", "esc": "backslash: take the next as it is", "lit": "added as it is", "end": "plain comma: the string ends"}
acol = {"add": LW, "esc": LIME, "lit": LIME, "end": LIME}
ew.append(swap_text(180, 96, [ACT[e[2]] for e in EV], t_ev, fs=14, fills=[acol[e[2]] for e in EV]))
# the string being built
ew.append(panel(y=108, h=44, d=0.3))
ew.append(txt(20, 135, "building", 13, MUT, anchor="start", cls="fade", d=0.4))
built = [e[3] for e in EV]
ew.append(swap_code(124, 136, ['"' + s + '"' for s in built], t_ev, fs=16, fill=LW, anchor="start"))
# the list so far
ew.append(txt(20, 178, "the list", 13, MUT, anchor="start", cls="fade", d=0.4))
px = 20
for k, s in enumerate(OURS):
    c, w = chip(px, 190, s, None, 30)
    end_idx = [i for i, e in enumerate(EV) if e[2] == "end"][k]
    ew.append(cls_g(c, "up", t_ev[end_idx] + 0.1))
    px += w + 10
ew.append(caption("Backslash first, then decide.", w_end - 0.5, y=262, color=LIME))
figs["EscapeWalk"] = "\n".join(ew)

# =====================================================================================
# The cost of escaping: it doubles, and the backslash trap
# =====================================================================================
t9 = T["esccost"]
x_every = at(t9, "Every character", 1, 1.5)
x_double = at(t9, "doubles", 1, 4.5)
x_ends = at(t9, "ends in a backslash", 1, 8.0)
x_swallow = at(t9, "swallows", 1, 12.0)
x_what = at(t9, "What if", 1, 15.0)
xc = []
xc.append(panel(y=10, h=108, d=0.2))
xc.append(txt(20, 32, "a string of only commas", 13, MUT, anchor="start", cls="fade", d=x_double - 0.3))
four = ",,,,"
XCW = 30
for k, c in enumerate(four):
    xc.append(cls_g(ch(20 + k * XCW, 42, c, XCW, 28, "t", 15), "pop", x_double - 0.2 + 0.1 * k))
xc.append(cls_g(bold(344, 62, "4 characters", 13, LW, anchor="end"), "fade", x_double))
for k in range(4):
    xc.append(cls_g(ch(20 + 2 * k * 24, 80, "\\", 24, 28, "m", 15) + ch(20 + (2 * k + 1) * 24, 80, ",", 24, 28, "t", 15), "pop", x_double + 0.8 + 0.2 * k))
xc.append(cls_g(bold(344, 100, "8: twice as long", 13, CORAL, anchor="end"), "pop", x_double + 1.6))
xc.append(panel(y=128, h=108, d=x_ends - 0.3))
xc.append(txt(20, 150, 'a string that ends in a backslash: x\\', 13, MUT, anchor="start", cls="fade", d=x_ends))
xc.append(txt(20, 176, "forgot to double it:", 13, MUT, anchor="start", cls="fade", d=x_swallow - 1.0))
bad_line = "x\\,"
for k, c in enumerate(bad_line):
    kind = ["t", "m", "bad"][k]
    xc.append(cls_g(ch(184 + k * 28, 160, c, 28, 28, kind, 15), "pop", x_swallow - 0.8 + 0.12 * k))
xc.append(cls_g(bold(344, 180, "✗", 17, CORAL, anchor="end"), "pop", x_swallow + 0.4))
xc.append(txt(20, 218, "the ending comma is eaten", 13, CORAL, anchor="start", cls="fade", d=x_swallow + 0.6))
xc.append(caption("Can the reader skip the inside?", x_what, y=268))
figs["EscapeCost"] = "\n".join(xc)

# =====================================================================================
# The key idea: the length first, then a mark, then the string; jump
# =====================================================================================
t10 = T["key"]
k_write = at(t10, "Write each string's", 1, 1.0)
k_then = at(t10, "then a hash mark", 1, 3.0)
k_str = at(t10, "then the string itself", 1, 4.5)
k_tea = at(t10, "Tea becomes", 1, 7.0)
k_jump = at(t10, "jumps over", 1, 12.0)
k_never = at(t10, "never looks inside", 1, 15.0)
k_name = at(t10, "Netstrings", 1, 18.0)
KW, KX0, KY = 44, 70, 56
ky = []
big = "3#tea"
bk_kind = ["n", "m", "t", "t", "t"]
tm = [k_write, k_then, k_str, k_str + 0.15, k_str + 0.3]
for k, c in enumerate(big):
    ky.append(cls_g(ch(KX0 + k * KW, KY, c, KW, 44, bk_kind[k], 22), "pop", tm[k]))
ky.append(bold(KX0 + KW / 2, 46, "length", 13, LIME, cls="fade", d=k_write + 0.2))
ky.append(bold(KX0 + 1.5 * KW, 46, "mark", 13, LIME, cls="fade", d=k_then + 0.2))
ky.append(bold(KX0 + 3.5 * KW, 46, "the string", 13, LW, cls="fade", d=k_str + 0.3))
ky.append(jump_arc(KX0 + 2 * KW + 4, KX0 + 5 * KW - 4, KY + 52, 18, LIME, k_jump, 3))
ky.append(bold(KX0 + 3.5 * KW, KY + 100, "jump 3, skip the inside", 14, LIME, cls="fade", d=k_jump + 0.5))
# the whole list written this way
L2 = encode(SAFE)
L2K = entry_kinds(L2)
LW2, LX0, LY = 24, 12, 188
for k, c in enumerate(L2):
    ky.append(cls_g(ch(LX0 + k * LW2, LY, c, LW2, 28, L2K[k], 14), "fade", k_never - 0.3 + 0.04 * k))
for (i, j, n, s, nxt), tt in zip(trace_decode(L2), [k_never, k_never + 0.6, k_never + 1.2]):
    if n:
        ky.append(jump_arc(LX0 + (j + 1) * LW2 + 3, LX0 + nxt * LW2 - 3, LY + 34, 9, LIME, tt, 2.5))
ky.append(cls_g(f'<rect x="60" y="256" width="240" height="30" rx="15" fill="{LIME}"/>'
                f'<text x="180" y="276" text-anchor="middle" font-size="15" font-weight="600" fill="{G}" class="h">length in front</text>', "pop", k_name))
figs["KeyIdea"] = "\n".join(ky)

# =====================================================================================
# Why it works: digits, the first hash mark, a jump, the next start
# =====================================================================================
t11 = T["why"]
y_stand = at(t11, "stands at", 1, 2.0)
y_first = at(t11, "first hash mark it", 1, 6.0)
y_jump = at(t11, "how far to jump", 1, 10.0)
y_lands = at(t11, "lands on", 1, 13.0)
y_inside = at(t11, "inside a string", 1, 15.5)
WX, WW_, WYY = 15, 22, 60
wy = []
for k, cc in enumerate(line_cells(WX, WYY, LINE, KINDS, WW_)):
    wy.append(cls_g(cc, "fade", 0.3))
starts = [r[0] for r in ROWS]
cxs = lambda k: WX + k * WW_ + WW_ / 2
wy.append(life(tri(cxs(0), WYY + 36), y_stand, y_first))
wy.append(life(bold(cxs(0) + 8, WYY + 62, "start", 12, LIME), y_stand + 0.2, y_first))
wy.append(cls_g(f'<path d="M{WX + 3} {WYY - 8} H{WX + WW_ - 3}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>', "fade", y_first - 1.6))
wy.append(cls_g(bold(WX + WW_ / 2 + 4, WYY - 16, "digits only", 12, LIME, anchor="start"), "fade", y_first - 1.5))
wy.append(cls_g(f'<rect x="{WX + WW_ - 1}" y="{WYY - 4}" width="{WW_ + 2}" height="36" rx="7" fill="none" stroke="{LIME}" stroke-width="3"/>', "pop", y_first))
wy.append(cls_g(bold(WX + WW_ * 1.5, WYY + 56, "the mark", 12, LIME), "fade", y_first + 0.3))
wy.append(jump_arc(WX + 2 * WW_ + 3, WX + 4 * WW_ - 3, WYY + 36, 14, LIME, y_jump, 3))
wy.append(cls_g(bold(WX + 3 * WW_, WYY + 78, "jump", 12, LIME), "fade", y_jump + 0.4))
for n_, k in enumerate(starts[1:], 1):
    wy.append(cls_g(tri(cxs(k), WYY + 36), "pop", y_lands + 0.25 * (n_ - 1)))
wy.append(cls_g(bold(cxs(starts[1]) + 4, WYY + 62, "next start", 12, LIME, anchor="start"), "fade", y_lands + 0.2))
hash_in = LINE.index("#", ROWS[-1][1] + 1)
assert hash_in == 14
wy.append(cls_g(f'<rect x="{WX + hash_in * WW_ - 1}" y="{WYY - 4}" width="{WW_ + 2}" height="36" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/>', "pop", y_inside))
wy.append(cls_g(bold(WX + hash_in * WW_ + 11, WYY - 14, "inside: skipped", 12, CORAL, anchor="end"), "fade", y_inside + 0.2))
wy.append(panel(y=176, h=100, d=y_first - 0.4))
wy.append(cls_g(bold(20, 202, "1. digits, then the first #", 14, LW, anchor="start"), "fade", y_first - 0.2))
wy.append(cls_g(bold(20, 228, "2. jump that many characters", 14, LW, anchor="start"), "fade", y_jump))
wy.append(cls_g(bold(20, 254, "3. you are at the next entry", 14, LIME, anchor="start"), "fade", y_lands))
figs["WhyWorks"] = "\n".join(wy)

# =====================================================================================
# The walks
# =====================================================================================
EW, EX0 = 22, 15
t12 = T["enc"]
w12_take = at(t12, "Take four", 1, 1.0)
w12_t = [at(t12, "The first", 1, 3.0), at(t12, "The second", 1, 7.5), at(t12, "The empty one", 1, 11.5), at(t12, "The last has", 1, 16.0)]
w12_join = at(t12, "Join them", 1, 21.0)
we = [txt(180, 22, "the strings", 13, MUT, cls="fade", d=0.2)]
span_of = [(r[0], r[4]) for r in ROWS]
we_cells = line_cells(EX0, 130, LINE, KINDS, EW, 30, 14)
for k, (s, n, piece) in enumerate(trace_encode(OURS)):
    a, b = span_of[k]
    t = w12_t[k]
    cx = EX0 + a * EW
    c, _ = chip(cx + 2, 52, s, (b - a) * EW - 4, 30, fill=LW)
    we.append(cls_g(c, "up", w12_take + 0.3 + 0.2 * k))
    ring_ = f'<rect x="{cx}" y="48" width="{(b - a) * EW}" height="38" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
    we.append(life(ring_, t, (w12_t[k + 1] - 0.1) if k < 3 else w12_join))
    # the length label
    we.append(cls_g(bold(cx + (b - a) * EW / 2, 108, f"length {n}", 12, LIME), "fade", t + 0.2))
    # the cells of this entry: count, mark, then the string
    j = ROWS[k][1]
    for m in range(a, b):
        if m < j:
            tt = t + 0.5
        elif m == j:
            tt = t + 1.1
        else:
            tt = t + 1.6 + 0.12 * (m - j - 1)
        we.append(cls_g(we_cells[m], "pop", tt))
we.append(swap_text(180, 190, ["count, mark, then the string"], [w12_t[0] + 0.4], fs=14, fill=MUT))
we.append(cls_g(f'<rect x="{EX0}" y="206" width="{15 * EW}" height="34" rx="8" fill="{P}"/>'
                f'<text class="code" x="180" y="229" text-anchor="middle" font-size="17" font-weight="600" fill="{LIME}">{esc(LINE)}</text>', "fade", w12_join))
we.append(caption("One line, any content inside.", w12_join + 0.6, y=272))
figs["WalkEncode"] = "\n".join(we)


def decode_walk(idx, times, done, tail=None, caps=None):
    """Entries idx are walked; entries in `done` are settled (dimmed). times[k] = dict of event times for entry idx[k]."""
    fy = 44
    out = []
    cells = line_cells(EX0, fy, LINE, KINDS, EW, 30, 14)
    for k, c in enumerate(cells):
        owner = next(n for n, r in enumerate(ROWS) if r[0] <= k < r[4])
        out.append(f'<g opacity="0.4">{c}</g>' if owner in done else c)
    # the list
    out.append(txt(20, 168, "the list", 13, MUT, anchor="start", cls="fade", d=0.3))
    px = 20
    chips_ = []
    for n, s in enumerate(OURS):
        c, w = chip(px, 182, s, None, 30)
        chips_.append((c, px, w))
        px += w + 10
    for n in done:
        out.append(chips_[n][0])
    for pos_, n in enumerate(idx):
        i, j, ln, s, nxt = ROWS[n]
        tm = times[pos_]
        t_next = times[pos_ + 1]["start"] if pos_ + 1 < len(idx) else tm["done"] + 1.6
        cx = EX0 + i * EW + EW / 2
        # pointer
        out.append(life(tri(cx, fy + 36) + bold(cx, fy + 62, "start", 12, LIME), tm["start"], t_next))
        # the digits and the mark
        out.append(life(f'<rect x="{EX0 + i * EW - 1}" y="{fy - 5}" width="{(j - i) * EW + 2}" height="40" rx="7" fill="none" stroke="{LIME}" stroke-width="3"/>', tm["len"], t_next))
        out.append(life(f'<rect x="{EX0 + j * EW - 1}" y="{fy - 5}" width="{EW + 2}" height="40" rx="7" fill="none" stroke="{LIME}" stroke-width="3"/>', tm["mark"], t_next, "pop"))
        out.append(life(bold(EX0 + (i + j + 1) / 2 * EW, fy - 12, f"length {ln}", 13, LIME), tm["len"], t_next))
        # the jump
        if ln:
            out.append(life(jump_arc(EX0 + (j + 1) * EW + 3, EX0 + nxt * EW - 3, fy + 36, 14, LIME, tm["jump"], 3), tm["jump"], t_next, "fade"))
            out.append(life(bold(EX0 + (j + 1 + nxt) / 2 * EW, fy + 78, f"jump {ln}", 12, LIME), tm["jump"] + 0.2, t_next))
        else:
            out.append(life(bold(EX0 + (j + 1) * EW, fy + 62, "jump 0", 12, LIME, anchor="start"), tm["jump"], t_next))
        # the string taken
        if ln:
            out.append(life(f'<rect x="{EX0 + (j + 1) * EW - 1}" y="{fy - 5}" width="{(nxt - j - 1) * EW + 2}" height="40" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>', tm["take"], t_next))
        out.append(cls_g(chips_[n][0], "up", tm["take"]))
    if caps:
        out.append(caps)
    if tail:
        out.append(tail)
    return "\n".join(out)


t13 = T["dec1"]
d1 = [dict(start=at(t13, "Start at", 1, 1.0), mark=at(t13, "Find the first", 1, 3.0), len=at(t13, "digits before", 1, 5.0),
           jump=at(t13, "Jump over two", 1, 8.0), take=at(t13, "that is the first", 1, 10.5, end=False)),
      dict(start=at(t13, "The next entry", 1, 12.5), mark=at(t13, "Its length", 1, 15.0) - 0.3, len=at(t13, "Its length", 1, 15.0),
           jump=at(t13, "so jump three", 1, 17.5), take=at(t13, "the second string", 1, 19.5))]
for k, tm in enumerate(d1):
    tm["done"] = tm["take"]
cap1 = swap_text(180, 150, ["find the first #", "read the length", "jump that far", "that is the string", "the next entry starts there", "read the length", "jump that far", "that is the string"], [d1[0]["mark"], d1[0]["len"], d1[0]["jump"], d1[0]["take"], d1[1]["start"], d1[1]["len"], d1[1]["jump"], d1[1]["take"]], fs=14, fill=LW)
figs["ReadFirst"] = decode_walk([0, 1], d1, [], None, cap1)

t14 = T["dec2"]
d2 = [dict(start=at(t14, "The next length", 1, 1.0), mark=at(t14, "The next length", 1, 1.0) + 0.5, len=at(t14, "is zero", 1, 2.5),
           jump=at(t14, "Zero characters", 1, 4.0), take=at(t14, "the empty string", 1, 6.0)),
      dict(start=at(t14, "The last entry", 1, 8.0), mark=at(t14, "The last entry", 1, 8.0) + 0.6, len=at(t14, "says two", 1, 9.5),
           jump=at(t14, "Jump over two", 1, 11.0), take=at(t14, "one and a hash", 1, 13.0))]
for tm in d2:
    tm["done"] = tm["take"]
d2_skip = at(t14, "That hash mark", 1, 15.0)
d2_end = at(t14, "The line ends", 1, 18.0)
skip_ = (f'<g class="pop" style="--d:{d2_skip:.2f}s"><rect x="{EX0 + 14 * EW - 1}" y="{44 - 5}" width="{EW + 2}" height="40" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/></g>'
         + cls_g(bold(EX0 + 14 * EW + EW, 44 + 62, "skipped", 12, CORAL, anchor="end"), "fade", d2_skip + 0.2)
         + cls_g(bold(180, 266, "End of the line: the list is back ✓", 15, LIME), "fade", d2_end + 0.3))
cap2 = swap_text(180, 150, ["zero: nothing to take", "read the length", "jump that far", "that is the string"], [d2[0]["len"], d2[1]["len"], d2[1]["jump"], d2[1]["take"]], fs=14, fill=LW)
figs["ReadLast"] = decode_walk([2, 3], d2, [0, 1], skip_, cap2)

# =====================================================================================
# The code: encode and decode
# =====================================================================================
ENC = [
    (0, [("def ", K), ("encode(strs):", W)]),
    (1, [("parts = []", W)]),
    (1, [("for ", K), ("s ", W), ("in ", K), ("strs:", W)]),
    (2, [("parts.append(str(len(s)) + ", W), ('"#"', S), (" + s)", W)]),
    (1, [("return ", K), ('""', S), (".join(parts)", W)]),
]
DEC = [
    (0, [("def ", K), ("decode(text):", W)]),
    (1, [("out, i = [], 0", W)]),
    (1, [("while ", K), ("i < len(text):", W)]),
    (2, [("j = text.index(", W), ('"#"', S), (", i)", W)]),
    (2, [("n = int(text[i:j])", W)]),
    (2, [("out.append(text[j + 1:j + 1 + n])", W)]),
    (2, [("i = j + 1 + n", W)]),
    (1, [("return ", K), ("out", W)]),
]
CY0, LH = 8, 26


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 17
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME):
    y = CY0 + 44 + i * LH
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


t15 = T["codeenc"]
c1_each = at(t15, "For each string", 1, 1.0) - 0.2
c1_list = at(t15, "Collect the pieces", 1, 6.0) - 0.2
c1_join = at(t15, "At the end", 1, 8.5) - 0.2
bars = [bar(2, 3, c1_each, c1_list - 0.05), bar(1, 1, c1_list, c1_join - 0.05), bar(4, 4, c1_join)]
enc_fig = (code_window(ENC, y0=CY0, lh=LH, under=bars) + "\n"
           + tag(1, "the pieces", c1_list + 0.1) + tag(4, "one line", c1_join + 0.1, LIME))
# a small worked line under the code
enc_fig += "\n" + panel(y=190, h=74, d=c1_each) + "\n" + txt(20, 214, '"no"', 14, LW, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=c1_each + 0.3)
enc_fig += "\n" + txt(90, 214, "→", 15, LW, cls="fade", d=c1_each + 0.5) + "\n" + txt(120, 214, "2#no", 14, LIME, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=c1_each + 0.6)
enc_fig += "\n" + txt(20, 244, '"a,b"', 14, LW, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=c1_list)
enc_fig += "\n" + txt(90, 244, "→", 15, LW, cls="fade", d=c1_list + 0.2) + "\n" + txt(120, 244, "3#a,b", 14, LIME, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=c1_list + 0.3)
figs["CodeEncode"] = enc_fig

t16 = T["codedec"]
c2_pos = at(t16, "Keep a position", 1, 1.0) - 0.2
c2_find = at(t16, "Find the next", 1, 3.0) - 0.2
c2_len = at(t16, "The digits before", 1, 5.5) - 0.2
c2_take = at(t16, "Take that many", 1, 8.0) - 0.2
c2_move = at(t16, "Then move", 1, 11.0) - 0.2
bars = [bar(1, 2, c2_pos, c2_find - 0.05), bar(3, 3, c2_find, c2_len - 0.05), bar(4, 4, c2_len, c2_take - 0.05), bar(5, 5, c2_take, c2_move - 0.05), bar(6, 6, c2_move)]
figs["CodeDecode"] = (code_window(DEC, y0=CY0, lh=LH, under=bars) + "\n" + tag(2, "position i", c2_pos + 0.1, MUT) + tag(3, "next # from i", c2_find + 0.1)
                      + tag(4, "the length", c2_len + 0.1) + tag(6, "start of the next", c2_move + 0.1))

# code on the cards must match solution.py, line for line
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip()]


assert shown(ENC) == block("encode"), (shown(ENC), block("encode"))
assert shown(DEC) == block("decode"), (shown(DEC), block("decode"))

# =====================================================================================
# The cost: size at the limits
# =====================================================================================
t17 = T["cost"]
q_time = at(t17, "handle each character", 1, 2.0)
q_size = at(t17, "The size differs", 1, 6.0)
q_hund = at(t17, "fifty strings", 1, 8.0)
q_esc = at(t17, "Escaping writes", 1, 12.0)
q_count = at(t17, "Counting first", 1, 15.0)
q_each = at(t17, "Each string only", 1, 19.0)
ESC_N, LEN_N = 10_050, 5_200
cost = [panel(y=10, h=44, d=0.2),
        cls_g(bold(20, 38, "time: each character once", 15, LW, anchor="start"), "fade", q_time),
        txt(180, 82, "fifty strings of a hundred commas", 13, MUT, cls="fade", d=q_hund),
        txt(16, 112, "escape the commas", 13, MUT, anchor="start", cls="fade", d=q_esc - 0.2),
        f'<rect class="grow" style="--d:{q_esc + 0.1:.2f}s" x="16" y="120" width="328" height="26" rx="5" fill="{CORAL}"/>',
        bold(340, 162, f"{ESC_N:,} characters", 15, CORAL, anchor="end", cls="fade", d=q_esc + 0.9),
        txt(16, 190, "length first", 13, MUT, anchor="start", cls="fade", d=q_count - 0.2),
        f'<rect class="grow" style="--d:{q_count + 0.1:.2f}s" x="16" y="198" width="{328 * LEN_N / ESC_N:.1f}" height="26" rx="5" fill="{LIME}"/>',
        bold(16, 240, f"{LEN_N:,} characters", 15, LIME, anchor="start", cls="fade", d=q_count + 0.9),
        panel(y=252, h=36, d=q_each - 0.3),
        cls_g(bold(180, 276, "each string adds a count and a mark: 4 at most", 13, LW), "fade", q_each)]
figs["Cost"] = "\n".join(cost)

# =====================================================================================
# Watch out: cutting the whole line at every hash mark
# =====================================================================================
t18 = T["watch"]
z_bug = at(t18, "The bug", 1, 1.0)
z_glued = at(t18, "glued", 1, 6.0)
z_instead = at(t18, "Instead", 1, 9.0)
z_jump = at(t18, "Then jump", 1, 13.0)
zz = [bold(180, 22, "the line", 12, MUT, cls="fade", d=0.2)]
for k, cc in enumerate(line_cells(EX0, 30, LINE, KINDS, EW, 28, 14)):
    zz.append(cls_g(cc, "fade", 0.3))
zz.append(txt(20, 98, "cut at every #:", 14, CORAL, anchor="start", cls="fade", d=z_bug))
parts = LINE.split("#")
assert parts == ["2", "no3", "a,b0", "2", "1", ""]
px = 20
for k, s in enumerate(parts):
    c, w = chip(px, 110, s, None, 28, fill=CORAL, ink=INK)
    zz.append(cls_g(c, "up", z_bug + 0.8 + 0.2 * k))
    px += w + 7
zz.append(cls_g(bold(344, 100, "✗", 17, CORAL, anchor="end"), "pop", z_glued))
zz.append(txt(20, 176, "search from where you stand:", 14, LIME, anchor="start", cls="fade", d=z_instead))
zz.append(cls_g(f'<rect x="12" y="186" width="336" height="40" rx="10" fill="{P}"/>'
                f'<text class="code" x="180" y="212" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">text.index("#", i)</text>', "up", z_instead + 0.3))
zz.append(cls_g(bold(344, 176, "✓", 17, LIME, anchor="end"), "pop", z_jump))
zz.append(caption("Find, jump, then find again.", z_jump + 0.3, y=266))
figs["WatchOut"] = "\n".join(zz)

# ---------- the YAML's titles must match what the figures were timed against ----------
def check_yaml():
    path = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
    if not os.path.exists(path):
        return
    y = open(path).read()
    for k, v in T.items():
        assert f"title: {v}" in y, ("YAML title missing", k, v)


check_yaml()

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "None" not in body and "nan" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN:
    print("WARNING: default used for", w, file=sys.stderr)
