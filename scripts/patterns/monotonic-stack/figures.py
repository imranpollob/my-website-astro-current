"""Generate the monotonic-stack short's figures (inner SVG only, no braces).

Walk timings are read from the narration's word timings
(public/shorts/monotonic-stack/audio/manifest.json) when it exists.
The code figures are built from monotonic_stack.py, so they match the tested file line for line.
"""
import json, os, re, sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS = [5, 2, 1, 4, 6, 3]
TEMPS = [70, 68, 66, 71, 69, 73]
BARS = [2, 4, 5, 3]


# ---------- narration timings ----------
def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

MANIFEST = os.path.join(ROOT, "public/shorts/monotonic-stack/audio/manifest.json")
_cards = json.load(open(MANIFEST))["cards"] if os.path.exists(MANIFEST) else []

class Clock:
    """Find when phrases are spoken on the card whose text starts with `title`."""
    def __init__(self, title):
        self.words, self.times = [], []
        for c in _cards:
            if c.get("text", "").startswith(title) and c.get("words"):
                self.words = [_norm(w) for w in c["text"].split()]
                self.times = [w[0] for w in c["words"]]
                self.pos = len(title.split())  # search the body, after the title
                break
        self.ok = bool(self.words) and len(self.words) == len(self.times)
        if not self.ok:
            print("no timings for:", title)
        self.last = 0.0

    def at(self, phrase, fallback):
        """Start time of the next occurrence of phrase, searching forward. fallback when no manifest."""
        if not self.ok:
            self.last = fallback
            return fallback
        ws = [_norm(w) for w in phrase.split()]
        for i in range(self.pos, len(self.words) - len(ws) + 1):
            if self.words[i:i + len(ws)] == ws:
                self.pos = i + 1
                self.last = self.times[i]
                return self.times[i]
        raise SystemExit(f"phrase not found after position: {phrase!r}")

    def end(self, phrase, fallback):
        """End time of the word phrase (last word)."""
        t = self.at(phrase, fallback)
        if not self.ok:
            return fallback
        return self.times[self.pos - 1 + len(phrase.split()) - 1] + 0.3


# ---------- helpers (from Part 1) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')

def row(y, vals=NUMS, states=None, x0=16, w=48, gap=8, h=48, fs=18):
    states = states or ["on"] * len(vals)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))

def cx(i, x0=16, w=48, gap=8):
    return x0 + i * (w + gap) + w / 2

def caption(text, d, y=270, color=LIME, x=180, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'

def walk(inner, hops):
    """Nest one move layer per hop. hops: (delay, dx) in time order; inner is drawn at its final place."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out

def fly(inner, d, dx, dy):
    """Fade in while sliding from an offset (dx, dy) to the drawn place."""
    return f'<g class="fade" style="--d:{d:.2f}s"><g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g></g>'

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, anchor="middle", fills=None, gap=0.25):
    """values[k] shows from times[k] until times[k + 1]."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="fade code" style="--d:{t + (gap if k else 0):.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def ptr_down(x, y, color=LIME):
    return f'<path d="M{x:g} {y + 12:g} l-8 -12 h16 z" fill="{color}"/>'

def ptr_up(x, y, color=LIME):
    return f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'

def arrow(d_path, d, color=LIME, w=2.5, cls="draw"):
    return f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

KW = {"def", "while", "for", "in", "if", "else", "return", "and", "not"}

def code_lines(func):
    src = open(os.path.join(HERE, "monotonic_stack.py")).read()
    m = re.search(rf"^def {func}\(.*?(?=^\S|\Z)", src, re.S | re.M)
    lines = [l for l in m.group(0).rstrip().split("\n")]
    out = []
    for l in lines:
        ind = (len(l) - len(l.lstrip())) // 4
        parts = []
        for tok in re.split(r"(\b(?:%s)\b)" % "|".join(KW), l.strip()):
            if tok:
                parts.append((tok, LIME if tok in KW else LW))
        out.append((ind, parts, l.strip()))
    return out

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    cw = fs * 0.6
    for i, (ind, parts, plain) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 16 * ind
        assert x + len(plain) * cw <= 344, f"code line too wide: {plain} ({x + len(plain) * cw:.0f})"
        if i in hl:
            hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - fs - 2}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{x}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

figs = {}

# ---------- stack drawing ----------
SLOT_H, SLOT_STEP, SLOT_BOTTOM = 32, 36, 252

def slot_y(k, bottom=SLOT_BOTTOM, step=SLOT_STEP):
    return bottom - k * step

def stack_item(v, k, cxs=86, width=None, bottom=SLOT_BOTTOM, step=SLOT_STEP, h=SLOT_H, fs=17, state="on", label=None):
    w = width(v) if width else 24 + 14 * v
    y = slot_y(k, bottom, step)
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "off": (MID, MUT)}[state]
    s = (f'<rect x="{cxs - w / 2:g}" y="{y}" width="{w:g}" height="{h}" rx="6" fill="{fill}"/>'
         f'<text x="{cxs:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    if label:
        s += f'<text x="{cxs + w / 2 - 6:g}" y="{y + h / 2 + 4:g}" text-anchor="end" font-size="12" fill="{G}">{esc(label)}</text>'
    return s

def container(x1, x2, top, bottom, d=0.1, label="stack", label_y=None):
    p = f'<path d="M{x1} {top} V{bottom} H{x2} V{top}" fill="none" stroke="{MID}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    lab = txt((x1 + x2) / 2, label_y or (top - 6), label, 13, MUT) if label else ""
    return g("fade", d, p + lab)


# ---------- Cover: arcs to the next bigger number ----------
def arc(i, j, y, hgt, d, color=LIME):
    x1, x2 = cx(i), cx(j)
    return arrow(f"M{x1:g} {y} C{x1:g} {y - hgt} {x2:g} {y - hgt} {x2:g} {y} m-6 -9 l6 9 l7 -8", d, color, 2.5)

ans = [6, 4, 4, 6, -1, -1]
figs["Cover"] = "\n".join([
    row(120),
    arc(2, 3, 114, 30, 0.5), arc(1, 3, 114, 58, 0.8), arc(3, 4, 114, 30, 1.1), arc(0, 4, 114, 96, 1.4),
    *[cell(16 + i * 56, 182, 48, 32, a if a > 0 else "-1", "hit" if a > 0 else "off", 16, cls="pop", d=1.7 + 0.1 * i) for i, a in enumerate(ans)],
    txt(180, 238, "next bigger number", 13, MUT, cls="fade", d=2.2),
    caption("Each number finds the next bigger one.", 2.4, y=274),
])

# ---------- The question ----------
ck = Clock("Find the next bigger number for each one.")
t_six = ck.at("that is six", 4.0)
t_four = ck.at("it is four", 5.4)
t_three = ck.at("three has nothing", 6.4)
t_minus = ck.at("minus one", 8.4)
q_vals = ["?"] * 6
parts = [txt(180, 26, "the first bigger number to the right", 13, MUT, cls="fade", d=0.3),
         row(120)]
for i in range(6):
    if i in (0, 1, 5):
        parts.append(g("out", {0: t_six, 1: t_four, 5: t_minus}[i] - 0.05, cell(16 + i * 56, 182, 48, 32, "?", "panel", 16)))
    else:
        parts.append(cell(16 + i * 56, 182, 48, 32, "?", "panel", 16))
parts.append(g("fade", 0.4, ""))
parts += [arc(0, 4, 114, 96, t_six), cell(16, 182, 48, 32, 6, "hit", 16, cls="pop", d=t_six + 0.2),
          arc(1, 3, 114, 58, t_four), cell(72, 182, 48, 32, 4, "hit", 16, cls="pop", d=t_four + 0.2),
          f'<g class="fade" style="--d:{t_three:.2f}s"><rect x="296" y="116" width="56" height="56" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/></g>',
          txt(352, 236, "3: nothing bigger", 13, CORAL, anchor="end", cls="fade", d=t_three + 0.2),
          cell(16 + 5 * 56, 182, 48, 32, "-1", "off", 16, cls="pop", d=t_minus),
          txt(16, 236, "answers", 13, MUT, anchor="start", cls="fade", d=0.5),
          caption("Six answers. Find them all.", t_minus + 0.8, y=274)]
figs["TheQuestion"] = "\n".join(parts)

# ---------- The obvious way: scan ahead ----------
ck = Clock("Scanning ahead from each number works, but slowly.")
ts = [ck.at("two", 3.8), ck.at("one", 4.2), ck.at("four", 4.6), ck.at("six", 5.2)]
t_fall = ck.at("on a falling list", 6.0)
t_end = ck.at("to the end", 7.4)
t_hund = ck.at("a hundred thousand", 8.2)
t_bil = ck.at("five billion", 9.6)
sc = [row(26, states=["hit", "on", "on", "on", "on", "on"], h=44)]
marks = ["✗", "✗", "✗", "✓"]
for k in range(4):
    col = LIME if k == 3 else CORAL
    sc.append(txt(cx(k + 1), 106, marks[k], 18, col, extra=' font-weight="600"', cls="pop", d=ts[k] + 0.1))
sc.append(g("fade", ts[0] - 0.5, walk(ptr_up(cx(4), 76, LW), [(ts[1] - 0.3, -56), (ts[2] - 0.3, -56), (ts[3] - 0.3, -56)])))
sc.append(txt(16, 132, "5 checks 4 numbers", 13, MUT, anchor="start", cls="fade", d=ts[3] + 0.5))
# falling list: each scan runs to the end
fall = [6, 5, 4, 3, 2, 1]
sc.append(txt(16, 158, "falling list", 13, MUT, anchor="start", cls="fade", d=t_fall))
sc.append(g("fade", t_fall, row(166, fall, x0=16, w=36, gap=6, h=32, fs=15)))
for i, n in enumerate([5, 4, 3, 2, 1, 0]):
    sc.append(txt(16 + i * 42 + 18, 218, str(n), 15, CORAL, extra=' font-weight="600"', cls="pop", d=t_end + 0.12 * i))
sc.append(txt(352, 188, "15 checks", 15, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=t_end + 0.9))
sc.append(txt(16, 252, "100,000 falling numbers:", 13, MUT, anchor="start", cls="fade", d=t_hund))
sc.append(txt(16, 278, "about 5,000,000,000 checks", 17, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_bil))
figs["ScanAhead"] = "\n".join(sc)

# ---------- Think first: who is waiting? ----------
ck = Clock("Who is still waiting when four arrives?")
t_wait = ck.at("they are waiting", 3.2)
t_order = ck.at("they fall", 4.8)
t_arr = ck.at("now four arrives", 6.6)
t_q = ck.at("which of them", 7.8)
U, BASE = 26, 216
def bar(x, v, w=56, fill=LW, ink=G):
    return (f'<rect x="{x}" y="{BASE - U * v}" width="{w}" height="{U * v}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{BASE - U * v + 22}" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{ink}">{v}</text>')
wt = [txt(180, 26, "no answer yet", 13, MUT, cls="fade", d=0.3)]
for k, (x, v) in enumerate([(24, 5), (88, 2), (152, 1)]):
    wt.append(g("up", 0.6 + 0.35 * k, bar(x, v)))
wt.append(txt(116, 240, "waiting", 14, LW, extra=' font-weight="600"', cls="fade", d=t_wait))
wt.append(arrow("M86 80 L150 158 L214 184 m-12 0 l12 0 l-4 -11", t_order, LIME, 2.5))
wt.append(txt(140, 100, "falls", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_order + 0.4))
wt.append(g("slide2", t_arr, bar(272, 4, fill=LIME)))
wt.append(txt(300, 240, "new", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_arr + 0.3))
wt.append(caption("Which ones does 4 answer?", t_q, y=278))
figs["Waiting"] = "\n".join(wt)

# ---------- The idea: a stack ----------
ck = Clock("Keep the waiting numbers on a stack.")
t_add = ck.at("you add to the top", 3.0)
t_take = ck.at("you take from the top", 4.5)
t_big = ck.at("the biggest at the bottom", 6.0)
t_small = ck.at("the smallest on top", 7.4)
t_fall = ck.at("only fall", 8.6)
t_mono = ck.at("that is what monotonic", 9.4)
SX = 100
si = [container(28, 172, 128, 290, d=0.2)]
for k, v in enumerate([5, 2, 1]):
    si.append(fly(stack_item(v, k, SX), t_add + 0.35 * k, 0, -60))
si.append(arrow("M236 96 V150 m-7 -9 l7 9 l7 -9", t_add, LIME, 3))
si.append(txt(236, 84, "push", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_add))
si.append(arrow("M296 150 V96 m-7 9 l7 -9 l7 9", t_take, LW, 3))
si.append(txt(296, 84, "pop", 15, LW, extra=' font-weight="600"', cls="fade", d=t_take))
si.append(txt(196, 274, "biggest at the bottom", 13, MUT, anchor="start", cls="fade", d=t_big))
si.append(txt(196, 202, "smallest on top", 13, MUT, anchor="start", cls="fade", d=t_small))
si.append(f'<path class="draw" style="--d:{t_small:.2f}s" pathLength="1" d="M192 197 H{SX + 32}" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>')
si.append(txt(100, 30, "values only fall", 16, LIME, extra=' font-weight="600"', cls="fade", d=t_fall))
si.append(txt(100, 52, "monotonic", 14, MUT, cls="fade", d=t_mono))
figs["StackIdea"] = "\n".join(si)

# ---------- Why it works: pop and answer ----------
ck = Clock("A bigger arrival pops and answers.")
t_arr = ck.at("four arrives", 0.4) + 0.1
t_c1 = ck.at("the top is one", 1.4)
t_p1 = ck.at("pop it", 3.0)
t_a1 = ck.at("its answer is four", 3.6)
t_c2 = ck.at("is two", 5.0)
t_p2 = ck.at("pop it", 6.2)
t_a2 = ck.at("is four too", 7.0)
t_c5 = ck.at("is now five", 8.2)
t_stop = ck.at("stop", 9.0)
t_push = ck.at("push four", 9.6)
pa = [container(14, 158, 128, 290, d=0.1)]
pa.append(g("out", t_p1, stack_item(1, 2)))
pa.append(g("out", t_p2, stack_item(2, 1)))
pa.append(stack_item(5, 0))
# 4 hovers above the stack, then drops into slot 1
hover_dy = 92 - slot_y(1)
four = stack_item(4, 1, state="hit")
pa.append(g("fade", t_arr, f'<g class="move" style="--d:{t_push:.2f}s;--dy:{hover_dy}px">{four}</g>'))
pa.append(f'<g class="out" style="--d:{t_push - 0.05:.2f}s">{txt(86, 84, "new", 13, LIME, cls="fade", d=t_arr)}</g>')
pa.append(f'<rect class="fade" style="--d:{t_c1 - 0.2:.2f}s" x="172" y="62" width="180" height="56" rx="12" fill="{P}"/>')
pa.append(swap_text(262, 98, ["4 > 1: pop", "4 > 2: pop", "4 < 5: stop", "push 4"], [t_c1, t_c2, t_c5, t_push], fs=19,
                    fills=[LW, LW, CORAL, LIME]))
pa.append(txt(180, 152, "answers", 13, MUT, anchor="start", cls="fade", d=t_a1 - 0.2))
pa.append(g("pop", t_a1, cell(180, 162, 76, 34, "1 → 4", "hit", 16)))
pa.append(g("pop", t_a2, cell(266, 162, 76, 34, "2 → 4", "hit", 16)))
pa.append(caption("The arrival answers them.", t_push + 0.5, y=240, x=262, fs=14))
figs["PopAnswer"] = "\n".join(pa)

# ---------- Why it works: stop early ----------
ck = Clock("Stop at the first top that is bigger.")
t_falls = ck.at("the stack falls", 0.5)
t_top = ck.at("if the top is bigger", 2.6)
t_all = ck.at("everything under it", 4.0)
t_none = ck.at("none of them", 5.8)
t_push = ck.at("push four", 7.4)
t_still = ck.at("still falls", 8.6)
STACK2 = [8, 7, 5]
se = [container(14, 158, 128, 290, d=0.1)]
for k, v in enumerate(STACK2):
    se.append(g("up", 0.2 + 0.2 * k, stack_item(v, k)))
se.append(arrow(f"M190 {slot_y(0) + 26} V{slot_y(2) + 6} m-7 9 l7 -9 l7 9", t_falls, MUT, 2))
se.append(txt(200, slot_y(1) + 20, "falls", 13, MUT, anchor="start", cls="fade", d=t_falls))
hover_dy = 92 - slot_y(3)
se.append(g("fade", 0.9, f'<g class="move" style="--d:{t_push:.2f}s;--dy:{hover_dy}px">{stack_item(4, 3, state="hit")}</g>'))
se.append(f'<rect class="fade" style="--d:{t_top - 0.2:.2f}s" x="172" y="62" width="180" height="48" rx="12" fill="{P}"/>')
se.append(swap_text(262, 93, ["4 < 5: stop", "push 4"], [t_top, t_push], fs=19, fills=[CORAL, LIME]))
# brace: everything under the top is bigger than 4
se.append(f'<path class="draw" style="--d:{t_all:.2f}s" pathLength="1" d="M236 {slot_y(2)} h8 V{slot_y(0) + SLOT_H} h-8" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
se.append(txt(254, slot_y(1) + 8, "all bigger", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_all + 0.3))
se.append(txt(254, slot_y(1) + 28, "than 4", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_all + 0.3))
se.append(txt(254, slot_y(0) + 24, "keep waiting", 13, MUT, anchor="start", cls="fade", d=t_none))
se.append(caption("Still falls: 8, 7, 5, 4.", t_still, y=134, x=262, fs=14))
figs["StopEarly"] = "\n".join(se)


# ---------- The stack walk (shared by the main walk and daily temperatures) ----------
def stack_walk(vals, events, width, answer_of, none_text, panel_texts, times, end_t, end_caption, fs_in=18, ring=False, row_y=34):
    """events: list of ('push', i) / ('pop', j, i) in order; times: same length; panel_texts: one per event."""
    W_ = width
    out = [row(row_y, vals, h=40, fs=fs_in)]
    out.append(container(14, 158, 140, 290, d=0.1, label="stack", label_y=134))
    # answer row
    out.append(txt(352, 128, "answers", 12, MUT, anchor="end", cls="fade", d=0.1))
    answered = {}
    for e, t in zip(events, times):
        if e[0] == "pop":
            answered[e[1]] = (t, answer_of(e[1], e[2]))
    for i in range(len(vals)):
        x = 16 + i * 56
        if i in answered:
            t, a = answered[i]
            out.append(g("out", t + 0.1, cell(x, 82, 48, 30, "?", "panel", 15)))
            out.append(cell(x, 82, 48, 30, a, "hit", 15, cls="pop", d=t + 0.15))
        else:
            out.append(g("out", end_t - 0.05, cell(x, 82, 48, 30, "?", "panel", 15)))
            out.append(cell(x, 82, 48, 30, none_text, "off", 15, cls="pop", d=end_t))
    # stack items: each push flies from its cell into its slot; a pop fades it out
    stack, pushes = [], []
    for e, t in zip(events, times):
        if e[0] == "push":
            k = len(stack)
            stack.append([e[1], k, t, None])
        else:
            item = stack.pop()
            assert item[0] == e[1]
            item[3] = t
            pushes.append(item)
    pushes += stack
    for i, k, t_in, t_out in pushes:
        sy = slot_y(k, bottom=254, step=34)
        it = stack_item(vals[i], k, 86, W_, bottom=254, step=34, h=30, fs=16)
        el = fly(it, t_in, cx(i) - 86, 54 - (sy + 15))
        out.append(g("out", t_out, el) if t_out is not None else el)
    # arrival pointer above the row: hops at the first event of each new index
    arr_t = {}
    for e, t in zip(events, times):
        i = e[1] if e[0] == "push" else e[2]
        arr_t.setdefault(i, t)
    hops = [(arr_t[i] - 0.25, -56) for i in range(1, len(vals))]
    last_x = cx(len(vals) - 1)
    mark = (f'<rect x="{last_x - 28:g}" y="{row_y - 4}" width="56" height="48" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
            if ring else ptr_down(last_x, 16))
    out.append(g("fade", arr_t[0] - 0.3, walk(mark, hops)))
    # panel
    out.append(f'<rect class="fade" style="--d:{times[0] - 0.3:.2f}s" x="172" y="146" width="180" height="64" rx="12" fill="{P}"/>')
    fills = [CORAL if s.startswith("end") else (LIME if "pop" in s else LW) for s in panel_texts]
    out.append(swap_text(262, 185, panel_texts + [end_caption[0]], list(times) + [end_t], fs=17, fills=fills + [MUT]))
    out.append(caption(end_caption[1], end_t + 0.4, y=250, x=262, fs=14))
    return "\n".join(out)

def ng_events(vals, strict_less=True):
    ev, st = [], []
    for i, x in enumerate(vals):
        while st and vals[st[-1]] < x:
            ev.append(("pop", st.pop(), i))
        st.append(i)
        ev.append(("push", i))
    return ev, st

def panel_for(vals, ev, fmt_pop):
    texts, st = [], []
    for e in ev:
        if e[0] == "push":
            i = e[1]
            texts.append(f"push {vals[i]}" if not st else f"{vals[i]} < {vals[st[-1]]}: push")
            st.append(i)
        else:
            st.pop()
            texts.append(fmt_pop(e[1], e[2]))
    return texts

# Main walk, synced to: "Push five, two and one. Four pops one and two, then goes on the stack.
# Six pops four and five, then goes on the stack. Push three. The list ends with six and three still waiting, ..."
ck = Clock("One pass answers every number.")
ev, left = ng_events(NUMS)
assert [(e[0], NUMS[e[1]]) for e in ev] == [("push", 5), ("push", 2), ("push", 1), ("pop", 1), ("pop", 2), ("push", 4),
                                          ("pop", 4), ("pop", 5), ("push", 6), ("push", 3)]
wt_ = [ck.at("push five", 1.0) + 0.1, ck.at("two", 1.6), ck.at("one", 2.2),
       ck.at("pops one", 3.4) + 0.1, ck.at("two", 4.2), ck.at("goes on the stack", 5.0),
       ck.at("pops four", 6.6) + 0.1, ck.at("five", 7.2), ck.at("goes on the stack", 8.0),
       ck.at("push three", 9.4) + 0.1]
t_end = ck.at("minus one", 13.0)
mw_texts = panel_for(NUMS, ev, lambda j, i: f"{NUMS[i]} > {NUMS[j]}: pop {NUMS[j]}")
mw_texts[2] = "1 < 2: push"
figs["Walk"] = stack_walk(NUMS, ev, lambda v: 24 + 14 * v, lambda j, i: NUMS[i], "-1", mw_texts, wt_, t_end,
                          ("end: -1 for both", "Every number answered."))

# Daily temperatures: same loop, the answer is the gap in days.
ck = Clock("Daily temperatures counts the days instead.")
dev, dleft = ng_events(TEMPS)
assert [(e[0], e[1]) for e in dev] == [("push", 0), ("push", 1), ("push", 2), ("pop", 2), ("pop", 1), ("pop", 0), ("push", 3),
                                     ("push", 4), ("pop", 4), ("pop", 3), ("push", 5)]
t_d0 = ck.at("how many days", 1.6)
t_gap = ck.at("pops an earlier day", 6.0)
t_71 = ck.at("seventy one pops", 9.0)
t_once = ck.at("at once", 10.4)
t_waits = ck.at("seventy waits", 11.2)
t_after = ck.end("three days", 12.2) + 0.2
dt = [t_d0, t_d0 + 0.7, t_d0 + 1.4,
      t_71 + 0.5, t_71 + 0.5 + (t_once - t_71) / 2, t_once, t_once + 0.5,
      t_waits + 0.6, t_waits + 1.1, t_waits + 1.6, t_waits + 2.1]
d_texts = panel_for(TEMPS, dev, lambda j, i: f"{TEMPS[i]} > {TEMPS[j]}: wait {i - j}")
figs["Daily"] = stack_walk(TEMPS, dev, lambda v: 20 + 12 * (v - 63), lambda j, i: i - j, "0", d_texts, dt, t_waits + 2.7,
                           ("end: 73 gets 0", "Answers in days."), fs_in=17, ring=True, row_y=30)
figs["Daily"] += "\n" + f'<rect class="fade" style="--d:{t_waits:.2f}s" x="13" y="79" width="54" height="36" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
# day numbers under the temperatures and the 'wait 3' highlight for seventy
figs["Daily"] += "\n" + "\n".join(txt(cx(i), 19, f"day {i}", 12, MUT, cls="fade", d=0.2) for i in range(6))


# ---------- Why it works: each number in once and out once ----------
ck = Clock("Each number goes in once and out once.")
t_inner = ck.at("the inner loop only pops", 2.6)
t_push = ck.at("is pushed once", 4.0)
t_pop = ck.at("popped at most once", 5.0)
t_2n = ck.at("two n stack moves", 7.4)
io = [row(30, NUMS, x0=72, w=40, gap=8, h=40)]
cxs = lambda i: 72 + i * 48 + 20
io.append(txt(20, 108, "in", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3))
io.append(txt(20, 148, "out", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3))
io.append(f'<rect class="fade" style="--d:.3s" x="64" y="86" width="288" height="34" rx="8" fill="{P}"/>')
io.append(f'<rect class="fade" style="--d:.3s" x="64" y="126" width="288" height="34" rx="8" fill="{P}"/>')
for i in range(6):
    io.append(f'<circle class="pop" style="--d:{t_push + 0.12 * i:.2f}s" cx="{cxs(i):g}" cy="103" r="8" fill="{LIME}"/>')
popped = [e[1] for e in ev if e[0] == "pop"]
for k, j in enumerate(popped):
    io.append(f'<circle class="pop" style="--d:{t_pop + 0.15 * k:.2f}s" cx="{cxs(j):g}" cy="143" r="8" fill="{LW}"/>')
for j in left:
    io.append(txt(cxs(j), 148, "–", 14, MUT, cls="fade", d=t_pop + 0.8))
io.append(txt(352, 190, "6 pushes + 4 pops = 10 moves", 15, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=t_pop + 1.0))
io.append(txt(352, 216, "never more than 2 × 6 = 12", 15, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_2n))
io.append(caption("A loop in a loop, still about n steps.", t_2n + 0.8, y=268))
figs["InOutOnce"] = "\n".join(io)

# ---------- The cost ----------
figs["Cost"] = "\n".join([
    txt(180, 28, "n = 100,000 numbers, falling order", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 70, "scan ahead from every number", 13, MUT, anchor="start", cls="fade", d=0.4),
    f'<rect class="grow" style="--d:.6s" x="16" y="80" width="328" height="26" rx="5" fill="{CORAL}"/>',
    txt(344, 130, "about 5,000,000,000 checks", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.4),
    txt(16, 176, "monotonic stack", 13, MUT, anchor="start", cls="fade", d=2.0),
    f'<rect class="grow" style="--d:2.2s" x="16" y="186" width="3" height="26" rx="1.5" fill="{LIME}"/>',
    txt(28, 205, "at most 200,000 pushes and pops", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=2.4),
    caption("Bars drawn to scale.", 3.0, y=268, color=MUT),
])

# ---------- Code: next greater ----------
L = code_lines("next_greater")
figs["CodeNext"] = code_window(L, y0=20, hl=(4, 5, 6)) + "\n" + caption("Positions on the stack, values in the answers.", 2.4, y=272, color=MUT, fs=14)


# ---------- Histogram ----------
def hbar(x, v, u, base, w, fill=LW, ink=G, fs=16):
    return (f'<rect x="{x:g}" y="{base - u * v}" width="{w}" height="{u * v}" rx="4" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{base - u * v + 20}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')

# Bars question
ck = Clock("Find the biggest rectangle under the bars.")
t_h = ck.at("with heights", 2.4)
t_fit = ck.at("a rectangle must fit", 5.0)
t_eight = ck.at("two tall and four wide", 7.0)
t_big = ck.at("can you find", 9.4)
BX, BW, BG, BU, BB = 60, 58, 2, 30, 226
bq = [f'<line x1="44" y1="{BB}" x2="316" y2="{BB}" stroke="{MID}" stroke-width="2"/>']
for i, v in enumerate(BARS):
    bq.append(g("up", 0.3 + 0.3 * i if t_h > 2 else 0.3, hbar(BX + i * (BW + BG), v, BU, BB, BW)))
bq.append(g("fade", t_fit, f'<rect x="{BX}" y="{BB - 2 * BU}" width="{4 * BW + 3 * BG}" height="{2 * BU}" rx="3" fill="{LIME}" opacity=".55" stroke="{LIME}" stroke-width="2.5"/>'))
bq.append(txt(180, 254, "2 tall × 4 wide = 8", 16, LIME, extra=' font-weight="600"', cls="fade", d=t_eight))
bq.append(txt(180, 30, "width 1 per bar", 13, MUT, cls="fade", d=0.4))
bq.append(caption("Can you beat 8?", t_big, y=284, color=LW))
figs["BarsQuestion"] = "\n".join(bq)

# Bars idea: pop of the 4 bar when 3 arrives
ck = Clock("This time the stack rises.")
t_short = ck.at("is the shortest", 1.4)
t_right = ck.at("stretches right", 3.6)
t_left = ck.at("and left", 5.6)
t_rise = ck.at("only rise", 9.0)
bi = [f'<line x1="44" y1="{BB}" x2="316" y2="{BB}" stroke="{MID}" stroke-width="2"/>']
for i, v in enumerate(BARS):
    xb = BX + i * (BW + BG)
    if i == 2:  # already popped: a ghost outline
        bi.append(f'<rect x="{xb}" y="{BB - BU * v}" width="{BW}" height="{BU * v}" rx="4" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="5 4"/>')
    else:
        bi.append(hbar(xb, v, BU, BB, BW, fill=[MUT, LW, MID, LW][i]))
x1 = BX + 1 * (BW + BG)
bi.append(g("fade", t_short, f'<rect x="{x1}" y="{BB - 4 * BU}" width="{2 * BW + BG}" height="{4 * BU}" rx="3" fill="{LIME}" opacity=".35" stroke="{LIME}" stroke-width="2.5"/>'))
bi.append(txt(x1 + BW + 1, BB - 5 * BU - 12, "popped: 4 tall, 2 wide", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_short + 0.2))
xr = BX + 3 * (BW + BG) + BW / 2
bi.append(txt(xr, 250, "popped it", 13, LW, extra=' font-weight="600"', cls="fade", d=t_right))
bi.append(f'<path class="draw" style="--d:{t_right:.2f}s" pathLength="1" d="M{x1 + 2 * BW + BG:g} {BB - 4 * BU - 6} V{BB + 12}" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="6 4"/>')
xl = BX + BW / 2
bi.append(txt(xl, 250, "under it", 13, MUT, extra=' font-weight="600"', cls="fade", d=t_left))
bi.append(f'<path class="draw" style="--d:{t_left:.2f}s" pathLength="1" d="M{x1:g} {BB - 4 * BU - 6} V{BB + 12}" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="6 4"/>')
bi.append(txt(180, 26, "3 arrives and pops 5, then 4", 13, MUT, cls="fade", d=0.3))
bi.append(caption("Heights on the stack only rise.", t_rise, y=284))
figs["BarsIdea"] = "\n".join(bi)

# Bars walk
ck = Clock("Each pop measures one rectangle.")
hb = [ck.at("push two", 1.0) + 0.1, ck.at("four", 1.6), ck.at("five", 2.2)]
t_arr3 = ck.at("three pops", 3.2)
t_pop5 = ck.at("five", 3.8)
t_a5 = ck.at("area five", 4.6)
t_pop4 = ck.at("then four", 5.6)
t_a4 = ck.at("area eight", 6.6)
t_zero = ck.at("a bar of height zero", 8.0)
t_pop3 = ck.at("three is three wide", 10.0)
t_a9 = ck.at("area nine", 11.0)
t_pop2 = ck.at("two is four wide", 12.0)
t_a8 = ck.at("area eight", 13.0)
t_best = ck.at("the best is nine", 14.0)
t_push3 = t_a4 + 0.7
# order of events (tested in test_histogram_trace)
X0, BW2, GP, U2, B2 = 16, 44, 4, 26, 196
bx = lambda i: X0 + i * (BW2 + GP)
bcx = lambda i: bx(i) + BW2 / 2
SC, SB, SS, SH = 307, 226, 32, 28   # stack centre x, bottom slot y, step, item height
bw_ = lambda v: 24 + 12 * v
bw = [f'<line x1="12" y1="{B2}" x2="252" y2="{B2}" stroke="{MID}" stroke-width="2"/>']
for i, v in enumerate(BARS):
    bw.append(hbar(bx(i), v, U2, B2, BW2, fs=15))
bw.append(container(262, 352, 124, 262, d=0.1, label="stack", label_y=118))
# stack items: (bar index, slot, t_in, t_out)
items = [(0, 0, hb[0], t_pop2), (1, 1, hb[1], t_pop4), (2, 2, hb[2], t_pop5), (3, 1, t_push3, t_pop3)]
for i, k, t_in, t_out in items:
    sy = SB - k * SS
    it = (f'<rect x="{SC - bw_(BARS[i]) / 2:g}" y="{sy}" width="{bw_(BARS[i])}" height="{SH}" rx="6" fill="{LW}"/>'
          f'<text x="{SC}" y="{sy + 20}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">{BARS[i]}</text>')
    bw.append(g("out", t_out, fly(it, t_in, bcx(i) - SC, (B2 - U2 * BARS[i] / 2) - (sy + SH / 2))))
# arrival pointer under the bars: 0, 1, 2, 3, then the zero bar at index 4
arr = [hb[0], hb[1], hb[2], t_arr3, t_zero]
bw.append(g("fade", hb[0] - 0.3, walk(ptr_up(bcx(4), B2 + 6), [(t - 0.2, -(BW2 + GP)) for t in arr[1:]])))
# the zero bar
bw.append(g("fade", t_zero, f'<rect x="{bx(4)}" y="{B2 - 3}" width="{BW2}" height="3" fill="{CORAL}"/>'
                             f'<text x="{bcx(4):g}" y="{B2 - 10}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">0</text>'))
# rectangles measured at each pop: (height, left, right, t_show, t_hide)
rects = [(5, 2, 2, t_pop5, t_pop4), (4, 1, 2, t_pop4, t_pop3), (3, 1, 3, t_pop3, None), (2, 0, 3, t_pop2, t_best)]
for h, l, r, t1, t2 in rects:
    best = h == 3
    el = (f'<rect class="fade" style="--d:{t1:.2f}s" x="{bx(l)}" y="{B2 - U2 * h}" width="{bx(r) + BW2 - bx(l)}" height="{U2 * h}" rx="3" '
          f'fill="{LIME}" opacity=".45" stroke="{LIME}" stroke-width="2.5"/>')
    bw.append(g("out", t2, el) if t2 else el)
bw.append(f'<rect class="fade" style="--d:{hb[0] - 0.3:.2f}s" x="16" y="218" width="236" height="40" rx="10" fill="{P}"/>')
bw.append(swap_text(134, 244, ["push 2", "push 4", "push 5", "pop 5: 1 × 5 = 5", "pop 4: 2 × 4 = 8", "push 3",
                               "pop 3: 3 × 3 = 9", "pop 2: 4 × 2 = 8"],
                    [hb[0], hb[1], hb[2], t_pop5, t_pop4, t_push3, t_pop3, t_pop2], fs=15,
                    fills=[LW, LW, LW, LIME, LIME, LW, LIME, LIME]))
bw.append(txt(262, 32, "best", 13, MUT, anchor="start", cls="fade", d=hb[0]))
bw.append(swap_text(340, 34, ["0", "5", "8", "9"], [hb[0], t_a5, t_a4, t_a9], fs=22, anchor="end", final_fill=LIME))
bw.append(caption("The best rectangle is 9.", t_best, y=286))
figs["BarsWalk"] = "\n".join(bw)

# Code: bars (12px so the longest line fits)
L = code_lines("largest_rectangle")
figs["CodeBars"] = code_window(L, y0=10, fs=12, lh=22, hl=(3, 4, 5, 6, 7))

# ---------- Where it shows up ----------
def panel(y, title, body, d, h=82):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

span_p, span_s = [30, 20, 25, 40], [1, 1, 2, 4]
near_v, near_s = [4, 6, 5, 7], ["–", "4", "4", "5"]
def pairs_row(vals, outs, y, title_out):
    s = ""
    for i, (v, o) in enumerate(zip(vals, outs)):
        x = 22 + i * 40
        s += cell(x, y, 36, 28, v, "on", 14)
    for i, o in enumerate(outs):
        x = 210 + i * 34
        s += cell(x, y, 28, 28, o, "hit", 14)
    s += f'<text x="194" y="{y + 19}" text-anchor="middle" font-size="15" fill="{MUT}">→</text>'
    return s
figs["Variants"] = "\n".join([
    panel(6, "Stock span: days in a row at or below today", pairs_row(span_p, span_s, 6 + 38, "span"), 0.2),
    panel(98, "Nearest smaller on the left: a rising stack", pairs_row(near_v, near_s, 98 + 38, "left"), 0.9),
    panel(190, "Also built on it", f'<text x="22" y="{190 + 50}" font-size="14" fill="{LW}">Trapping rain water</text>'
               f'<text x="22" y="{190 + 70}" font-size="14" fill="{LW}">Smallest number after removing digits</text>', 1.6, h=94),
])

# ---------- Spot it ----------
items_ = ["Next bigger or smaller item", "Previous bigger or smaller item", "How long until something bigger", "How far a bar can stretch"]
sp = []
for k, it in enumerate(items_):
    y = 10 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="216" width="344" height="66" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="242" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="266" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which waiting items does this answer?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
