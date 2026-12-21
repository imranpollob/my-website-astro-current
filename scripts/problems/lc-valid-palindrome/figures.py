"""Generate the lc-valid-palindrome short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-valid-palindrome/figures.py src/components/shorts/figures/lc-valid-palindrome
Walk timings come from the narration's word timings (public/shorts/lc-valid-palindrome/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

PHRASE = "Top, spot!"
MISS = "Top, pit!"
CLEAN = "".join(c.lower() for c in PHRASE if c.isalnum())  # "topspot"

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-valid-palindrome", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
    return default

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    if v == " ":  # a space: draw an open bracket so the cell is visibly a space
        mark = (f'<path d="M{x + w / 2 - 7:g} {y + h / 2 + 1:g} v5 h14 v-5" fill="none" stroke="{ink}" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
                f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

CW, GAP = 30, 4
STEP = CW + GAP

def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2

def cxn(i, n, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2

def row(y, vals, states=None, w=CW, gap=GAP, h=40, fs=18):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)  # highlight bars: above the panel, below the code text
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def walk(inner, hops):
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def arrow_h(x1, x2, y, d, color=LIME):
    head = "m-8 -7 l8 7 l-8 7" if x2 > x1 else "m8 -7 l-8 7 l8 7"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g} {head}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')

figs = {}
KEEP = [i for i, c in enumerate(PHRASE) if c.isalnum()]
NP = len(PHRASE)
raw_states = ["on" if c.isalnum() else "off" for c in PHRASE]

# ---------- Cover: the phrase and its answer, no technique ----------
figs["Cover"] = "\n".join([
    txt(180, 40, "the phrase", 13, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(52, PHRASE, raw_states)}</g>',
    f'<path class="draw" style="--d:.8s" pathLength="1" d="M180 104 V128 m-7 -8 l7 8 l7 -8" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',
    f'<g class="up" style="--d:1.1s">{row(140, CLEAN, ["hit"] * len(CLEAN))}</g>',
    txt(180, 206, "letters and digits only, lowercase", 13, MUT, cls="fade", d=1.4),
    f'<text class="pop code" style="--d:1.8s" x="180" y="254" text-anchor="middle" font-size="28" font-weight="600" fill="{LIME}">true ✓</text>',
])

# ---------- The problem: drop the noise, lowercase, read both ways ----------
T1 = "Clean it up, then read it both ways."
t_lower = at(T1, "lowercase", default=3.0)
t_drop = at(T1, "drop", default=4.0)
t_fly = at(T1, "Then", 2, default=6.5)
t_fwd = at(T1, "forwards", default=8.5)
t_back = at(T1, "backwards", default=9.2)
t_pass = at(T1, "passes", default=13.0)
ROW1, ROW2 = 40, 128
pr = [txt(180, 28, "the phrase", 13, MUT, cls="fade", d=0.1)]
# copies that fly down to the clean row: drawn first, so the phrase row covers them until they move
x0c = x0_for(len(CLEAN))
for k, i in enumerate(KEEP):
    dx = (x0_for(NP) + i * STEP) - (x0c + k * STEP)
    c = cell(x0c + k * STEP, ROW2, CW, 40, CLEAN[k], "hit")
    pr.append(f'<g class="move" style="--d:{t_fly + 0.07 * k:.2f}s;--dx:{dx:g}px;--dy:{ROW1 - ROW2}px">{c}</g>')
pr.append(row(ROW1, [" " if c == " " else "" for c in PHRASE]))
for i, ch in enumerate(PHRASE):  # letters: the T turns into t on "lowercase"
    x = cxn(i, NP)
    if ch == "T":
        pr.append(swap_text(x, ROW1 + 26, ["T", "t"], [0.0, t_lower], fs=18, fill=G))
        pr.append(f'<rect class="fade" style="--d:{t_lower:.2f}s" x="{x - 15:g}" y="{ROW1 + 42}" width="30" height="4" rx="2" fill="{LIME}"/>')
    elif ch != " ":
        pr.append(f'<text x="{x:g}" y="{ROW1 + 26}" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{G}">{esc(ch)}</text>')
for i, ch in enumerate(PHRASE):  # non-alphanumerics turn coral on "drop"
    if not ch.isalnum():
        pr.append(cell(x0_for(NP) + i * STEP, ROW1, CW, 40, ch, "bad", cls="fade", d=t_drop))
pr.append(txt(180, 112, "kept, in lowercase", 13, MUT, cls="fade", d=t_fly + 0.4))
xl, xr = x0c, x0c + len(CLEAN) * STEP - GAP
pr += [arrow_h(xl, xr, 196, t_fwd), txt(xl, 216, "forwards", 13, MUT, anchor="start", cls="fade", d=t_fwd),
       arrow_h(xr, xl, 232, t_back), txt(xr, 252, "backwards", 13, MUT, anchor="end", cls="fade", d=t_back),
       caption("Same both ways: true ✓", t_pass, y=284)]
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "Up to two hundred thousand characters."
rules = [("1 to 200,000 characters", "long input: aim for one pass", 0.3),
         ("any printable character", "spaces and punctuation everywhere", at(T2, "Any", default=2.6)),
         ("nothing left after cleaning", "the answer is true", at(T2, "nothing", default=9.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("An empty string reads the same both ways.", at(T2, "empty", default=11.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: mirror pairs on the cleaned letters ----------
T3 = "Which characters must match each other?"
t_first = at(T3, "first", default=4.0)
t_second = at(T3, "second", default=5.5)
t_mid = at(T3, "middle", default=8.0)
NC = len(CLEAN)
RY = 150
mp = [txt(180, 40, "cleaned letters", 13, MUT, cls="fade", d=0.1), row(RY, CLEAN, h=44, fs=20)]
for k, d in [(0, t_first), (1, t_second), (2, t_second + 0.9)]:
    a, b = cxn(k, NC), cxn(NC - 1 - k, NC)
    top = RY - 26 - (2 - k) * 26
    mp.append(f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{a:g} {RY - 6} V{top + 10} Q{a:g} {top} {a + 10:g} {top} H{b - 10:g} Q{b:g} {top} {b:g} {top + 10} V{RY - 6}" '
              f'fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
    mp.append(f'<g class="pop" style="--d:{d + 0.4:.2f}s"><rect x="170" y="{top - 11}" width="20" height="20" rx="5" fill="{G}"/>'
              f'<text x="180" y="{top + 5}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">=</text></g>')
    for i in (k, NC - 1 - k):
        mp.append(f'<rect class="fade" style="--d:{d + 0.3:.2f}s" x="{x0_for(NC) + i * STEP}" y="{RY + 48}" width="30" height="4" rx="2" fill="{LIME}"/>')
mp.append(f'<rect class="pop" style="--d:{t_mid:.2f}s" x="{x0_for(NC) + 3 * STEP - 4}" y="{RY - 4}" width="38" height="52" rx="9" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>')
mp.append(txt(180, RY + 80, "no partner", 13, MUT, cls="fade", d=t_mid + 0.2))
mp.append(caption("Mirror positions must be equal.", t_mid + 1.4, y=284))
figs["MirrorPairs"] = "\n".join(mp)

# ---------- The obvious way: clean copy, reversed copy, compare ----------
T4 = "Build a clean copy, then compare it with its reverse."
t_copy = at(T4, "Copy", 2, default=3.5)
t_rev = at(T4, "reversed", default=6.5)
t_eq = at(T4, "equal", default=8.0)
R1, R2, R3, H = 30, 110, 192, 34
cw = [txt(12, R1 - 8, "phrase", 13, MUT, anchor="start", cls="fade", d=0.1),
      txt(x0c, R2 - 8, "clean copy", 13, MUT, anchor="start", cls="fade", d=t_copy),
      txt(x0c, R3 - 8, "reversed copy", 13, MUT, anchor="start", cls="fade", d=t_rev)]
for k, i in enumerate(KEEP):  # clean copy flies down from the phrase
    dx = (x0_for(NP) + i * STEP) - (x0c + k * STEP)
    cw.append(f'<g class="move" style="--d:{t_copy + 0.08 * k:.2f}s;--dx:{dx:g}px;--dy:{R1 - R2}px">{cell(x0c + k * STEP, R2, CW, H, CLEAN[k], "on", 16)}</g>')
for k in range(NC):  # reversed copy: cell k comes from clean cell NC-1-k
    src = NC - 1 - k
    dx = (src - k) * STEP
    cw.append(f'<g class="move" style="--d:{t_rev + 0.06 * k:.2f}s;--dx:{dx:g}px;--dy:{R2 - R3}px">{cell(x0c + k * STEP, R3, CW, H, CLEAN[src], "on", 16)}</g>')
# the clean row is drawn again on top so the reversed copies start hidden under it
cw.append("\n".join(f'<g class="fade" style="--d:{t_copy + 0.08 * k + 0.45:.2f}s">{cell(x0c + k * STEP, R2, CW, H, CLEAN[k], "on", 16)}</g>' for k in range(NC)))
cw.append(f'<g class="fade" style="--d:.1s">{row(R1, PHRASE, raw_states, h=H, fs=16)}</g>')
for k in range(NC):
    cw.append(f'<text class="pop" style="--d:{t_eq + 0.08 * k:.2f}s" x="{cxn(k, NC):g}" y="{R3 + H + 22}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">✓</text>')
cw.append(caption("Equal, so true. Two new strings made.", t_eq + 1.0, y=284))
figs["CopyWay"] = "\n".join(cw)

# ---------- Cost of the copy way ----------
T5 = "It works, but it makes two copies."
t_mem = at(T5, "clean", default=5.0)
t_first5 = at(T5, "even", default=9.0)
figs["CopyCost"] = "\n".join([
    txt(180, 26, "a phrase of 200,000 characters", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 56, "the phrase (given)", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="62" width="328" height="18" rx="4" fill="{MUT}"/>',
    txt(16, 100, "clean copy", 13, MUT, anchor="start", cls="fade", d=t_mem),
    f'<rect class="grow" style="--d:{t_mem + 0.1:.2f}s" x="16" y="106" width="328" height="18" rx="4" fill="{CORAL}"/>',
    txt(16, 144, "reversed copy", 13, MUT, anchor="start", cls="fade", d=t_mem + 0.6),
    f'<rect class="grow" style="--d:{t_mem + 0.7:.2f}s" x="16" y="150" width="328" height="18" rx="4" fill="{CORAL}"/>',
    txt(344, 188, "up to 400,000 extra characters", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_mem + 1.3),
    f'<g class="up" style="--d:{t_first5:.2f}s"><rect x="8" y="204" width="344" height="52" rx="10" fill="{P}"/>'
    f'<text x="180" y="226" text-anchor="middle" font-size="14" fill="{LW}">first pair already differs?</text>'
    f'<text x="180" y="246" text-anchor="middle" font-size="14" font-weight="600" fill="{CORAL}">everything is still copied first</text></g>',
    caption("Time is fine. Memory is the waste.", t_first5 + 1.6, y=284),
])

# ---------- The key idea: two positions, skip the noise, move in ----------
T6 = "Compare the ends where they stand."
t_left = at(T6, "Left", default=6.0)
t_right = at(T6, "right", default=7.5)
t_skip = at(T6, "Skip", default=9.0)
t_in = at(T6, "move", default=12.0)
t_nocopy = at(T6, "No", default=13.5)
KY = 112
ky = [txt(180, 26, "the phrase, as it is", 13, MUT, cls="fade", d=0.1), row(KY, PHRASE, h=44)]
for i, ch in enumerate(PHRASE):
    if not ch.isalnum():
        ky.append(cell(x0_for(NP) + i * STEP, KY, CW, 44, ch, "off", cls="fade", d=t_skip))
ky.append(f'<g class="pop" style="--d:{t_left:.2f}s">{ptr_up(cxn(0, NP), KY + 50, "left")}</g>')
ky.append(f'<g class="pop" style="--d:{t_right:.2f}s">{ptr_down(cxn(NP - 1, NP), KY - 6, "right")}</g>')
ky.append(txt(180, 52, "skip what is not a letter or digit", 13, MUT, cls="fade", d=t_skip))
ky.append(arrow_h(cxn(1, NP) - 6, 150, KY + 112, t_in))
ky.append(arrow_h(cxn(NP - 2, NP) + 6, 210, KY + 112, t_in))
ky.append(caption("Two positions. No copy.", t_nocopy, y=284))
figs["KeyIdea"] = "\n".join(ky)

# ---------- Walks, driven by solution.trace ----------
def build_walk(phrase, title, cues, end_caption, ending):
    """cues[k] = (show time, move time) for trace event k. ending: (time, status, ok)."""
    events, ok = trace(phrase)
    n = len(phrase)
    x0 = x0_for(n)
    WY = 104
    parts = [txt(180, 22, f'"{phrase}"', 14, MUT, extra=' class="code"', cls="", d=None), row(WY, phrase, h=44)]
    status, st_t, st_fill = [], [], []
    l_hops, r_hops = [], []
    for k, (kind, l, r) in enumerate(events):
        if kind == "meet":
            continue
        show, move = cues[k]
        if kind == "skip-left":
            parts.append(cell(x0 + l * STEP, WY, CW, 44, phrase[l], "off", cls="fade", d=show))
            l_hops.append((move, -STEP))
            status.append(("space: skip" if phrase[l] == " " else f"{phrase[l]} is not a letter: skip")); st_fill.append(MUT)
        elif kind == "skip-right":
            parts.append(cell(x0 + r * STEP, WY, CW, 44, phrase[r], "off", cls="fade", d=show))
            r_hops.append((move, STEP))
            status.append(("space: skip" if phrase[r] == " " else f"{phrase[r]} is not a letter: skip")); st_fill.append(MUT)
        elif kind == "match":
            for i in (l, r):
                parts.append(cell(x0 + i * STEP, WY, CW, 44, phrase[i], "hit", cls="fade", d=show))
            l_hops.append((move, -STEP)); r_hops.append((move, STEP))
            same_case = phrase[l] == phrase[r]
            status.append(f"{phrase[l]} = {phrase[r]} ✓" + ("" if same_case else ", case ignored")); st_fill.append(LIME)
        elif kind == "mismatch":
            for i in (l, r):
                parts.append(f'<g class="fade" style="--d:{show:.2f}s"><g class="shake" style="--d:{show:.2f}s">'
                             f'{cell(x0 + i * STEP, WY, CW, 44, phrase[i], "bad")}</g></g>')
            status.append(f"{phrase[l]} ≠ {phrase[r]} ✗"); st_fill.append(CORAL)
        st_t.append(show)
    t_end, end_status, _ = ending
    status.append(end_status); st_t.append(t_end); st_fill.append(LIME if ok else CORAL)
    # pointers: end positions from the last event
    kind, l_end, r_end = events[-1]
    parts.append(walk(ptr_up(x0 + l_end * STEP + CW / 2, WY + 50, "left"), l_hops))
    parts.append(walk(ptr_down(x0 + r_end * STEP + CW / 2, WY - 6, "right"), r_hops))
    parts.append(f'<rect class="fade" style="--d:.3s" x="30" y="206" width="300" height="50" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, 237, status, st_t, fs=15, fills=st_fill))
    return parts, events, ok

T7 = "Skip, compare, move in."
w_t = dict(
    skip_r=at(T7, "skips", default=5.0),
    m1=at(T7, "matches", 1, default=6.5),
    m2=at(T7, "matches", 2, default=9.0),
    m3=at(T7, "matches", 3, default=10.2),
    comma=at(T7, "comma", default=12.0),
    space=at(T7, "space", default=13.0),
    meet=at(T7, "meet", default=14.0),
    true=at(T7, "true", default=15.5),
)
then7 = at(T7, "Then", default=w_t["m2"] - 0.8)
and7 = at(T7, "and", 1, default=w_t["m3"] - 0.4)
left7 = at(T7, "Left", default=w_t["comma"] - 1.0)
cues = [
    (w_t["skip_r"] - 0.9, w_t["skip_r"]),        # ! dims on "exclamation mark", right moves on "skips"
    (w_t["m1"] - 0.6, then7 - 0.3),              # T = t, both move before "Then"
    (w_t["m2"] - 0.4, and7 - 0.3),               # o = o, both move before "and"
    (at(T7, "p", 1, default=w_t["m3"] - 0.2), left7 - 0.1),  # p = p, both move before "Left"
    (w_t["comma"], w_t["comma"] + 0.45),         # , skip
    (w_t["space"], w_t["space"] + 0.45),         # space skip
]
wp, ev, ok = build_walk(PHRASE, T7, cues, None, (w_t["meet"], "left meets right: true ✓", True))
assert ok and [e[0] for e in ev] == ["skip-right", "match", "match", "match", "skip-left", "skip-left", "meet"]
mid = ev[-1][1]
wp.append(f'<rect class="pop" style="--d:{w_t["meet"]:.2f}s" x="{x0_for(NP) + mid * STEP - 4}" y="100" width="38" height="52" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
wp.append(caption("Every pair matched. No copy made.", w_t["true"] + 0.6, y=284))
figs["Walk"] = "\n".join(wp)

T8 = "One mismatch ends the walk early."
m_t = dict(
    skip_r=at(T8, "skips", default=4.5),
    m1=at(T8, "matches", default=6.0),
    then=at(T8, "Then", default=7.0),
    meets=at(T8, "meets", default=7.6),
    differ=at(T8, "differ", default=8.6),
    never=at(T8, "never", default=11.0),
)
cues_m = [
    (m_t["skip_r"] - 0.9, m_t["skip_r"]),
    (m_t["m1"] - 0.4, m_t["then"] - 0.2),
    (m_t["meets"] - 0.2, None),
]
mp_, ev_m, ok_m = build_walk(MISS, T8, cues_m, None, (m_t["differ"], "o ≠ i: return false", False))
assert not ok_m and [e[0] for e in ev_m] == ["skip-right", "match", "mismatch"]
_, l_m, r_m = ev_m[-1]
x0m = x0_for(len(MISS))
unread = list(range(l_m + 1, r_m))
mp_.append(f'<g class="fade" style="--d:{m_t["never"]:.2f}s">' + "".join(
    f'<rect x="{x0m + i * STEP}" y="104" width="30" height="44" rx="6" fill="{G}" opacity=".65"/>' for i in unread) + "</g>")
ux1, ux2 = x0m + unread[0] * STEP, x0m + unread[-1] * STEP + CW
mp_.append(f'<path class="draw" style="--d:{m_t["never"]:.2f}s" pathLength="1" d="M{ux1:g} 164 v6 H{ux2:g} v-6" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
mp_.append(txt((ux1 + ux2) / 2, 190, "never read", 13, MUT, cls="fade", d=m_t["never"]))
mp_.append(caption("False after only three turns.", m_t["never"] + 1.2, y=284, color=CORAL))
figs["WalkMismatch"] = "\n".join(mp_)

# ---------- The code: must match solution.is_palindrome line for line ----------
CODE = [
    (0, [("def ", K), ("is_palindrome(s):", W)]),
    (1, [("left, right = 0, len(s) - 1", W)]),
    (1, [("while ", K), ("left < right:", W)]),
    (2, [("a, b = s[left], s[right]", W)]),
    (2, [("if not ", K), ("a.isalnum():", W)]),
    (3, [("left += 1", W)]),
    (2, [("elif not ", K), ("b.isalnum():", W)]),
    (3, [("right -= 1", W)]),
    (2, [("elif ", K), ("a.lower() != b.lower():", W)]),
    (3, [("return ", K), ("False", CORAL)]),
    (2, [("else", K), (":", W)]),
    (3, [("left, right = left + 1, right - 1", LIME)]),
    (1, [("return ", K), ("True", LIME)]),
]
T9 = "Each turn of the loop does one thing."
cues9 = [((4, 5), at(T9, "skips", 1, default=5.5)), ((6, 7), at(T9, "skips", 2, default=7.0)),
         ((8, 9), at(T9, "returns", default=8.5)), ((10, 11), at(T9, "steps", default=10.5)),
         ((12, 12), at(T9, "When", default=12.0))]
Y0, LH = 6, 19
bars = []
for k, ((a, b), t) in enumerate(cues9):
    y = Y0 + 44 + a * LH - 15
    hgt = (b - a + 1) * LH - 1
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues9) - 1:
        rect = f'<g class="out" style="--d:{cues9[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 30, under=bars)

# ---------- The cost: old against new ----------
T10 = "Same time, almost no memory."
c_lin = at(T10, "linear", default=4.0)
c_copy = at(T10, "copy", default=5.5)
c_walk = at(T10, "walk", default=9.0)
c_stop = at(T10, "stops", default=11.0)
figs["Cost"] = "\n".join([
    txt(180, 26, "phrase of 200,000 characters", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    f'<g class="up" style="--d:{c_lin:.2f}s"><rect x="8" y="40" width="344" height="40" rx="10" fill="{P}"/>'
    f'<text x="24" y="65" font-size="14" fill="{MUT}">time</text>'
    f'<text x="336" y="65" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">both linear, about n steps</text></g>',
    txt(16, 110, "extra memory, copy way", 13, MUT, anchor="start", cls="fade", d=c_copy),
    f'<rect class="grow" style="--d:{c_copy + 0.1:.2f}s" x="16" y="118" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 162, "up to 400,000 characters", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_copy + 0.8),
    txt(16, 192, "extra memory, the walk", 13, MUT, anchor="start", cls="fade", d=c_walk),
    f'<rect class="grow" style="--d:{c_walk + 0.1:.2f}s" x="16" y="200" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 218, "2 positions", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_walk + 0.4),
    txt(344, 250, "and it stops at the first mismatch", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=c_stop),
    caption("Bars drawn to scale.", c_stop + 1.2, y=284, color=MUT),
])

# ---------- Watch out: edge cases ----------
T11 = "Digits count, and nothing left is true."
edge = [
    ("only punctuation", '", ."', '""', "true", LW, at(T11, "punctuation", default=3.5)),
    ("mixed case", '"Noon"', '"noon"', "true", LW, at(T11, "Upper", default=6.5)),
    ("digits are kept", '"1a2"', '"1a2"', "false", LW, at(T11, "Digits", 2, default=8.5)),
    ("bug: letters only", '"1a2"', '"a"', "true ✗", CORAL, at(T11, "Checking", default=11.0)),
]
ed = []
for k, (label, a, b, verdict, col, d) in enumerate(edge):
    y = 8 + k * 64
    bad = col == CORAL
    ed.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"' +
              (f' stroke="{CORAL}" stroke-width="2"' if bad else "") + "/>"
              f'<text x="22" y="{y + 20}" font-size="13" fill="{CORAL if bad else MUT}">{esc(label)}</text>'
              f'<text x="22" y="{y + 44}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="126" y="{y + 44}" font-size="16" fill="{MUT}">→</text>'
              f'<text x="152" y="{y + 44}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(b)}</text>'
              f'<text x="336" y="{y + 44}" text-anchor="end" class="code" font-size="16" font-weight="600" fill="{col if bad else LIME}">{esc(verdict)}</text></g>')
ed.append(caption("Keep digits. Nothing left means true.", edge[-1][5] + 2.0, y=284))
figs["EdgeCases"] = "\n".join(ed)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
