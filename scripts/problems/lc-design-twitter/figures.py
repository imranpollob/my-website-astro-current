"""Generate the lc-design-twitter short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-design-twitter/figures.py src/components/shorts/figures/lc-design-twitter
Walk timings come from the narration's word timings (public/shorts/lc-design-twitter/audio/manifest.json).
Before narration, times are estimated from the card text in the YAML.
"""
import json, os, re, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import LogTwitter, SortTwitter, Twitter, trace_heap, trace_log, trace_sort  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-design-twitter"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = "/tmp/claude-1000/problems-lc-design-twitter/draft.yaml"
YTXT = open(YAML_PATH).read()


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def card_text(title, n_title=1):
    ms = list(re.finditer(r"title: " + re.escape(title) + r"\n\s+text: (.*)\n", YTXT))
    return title + " " + ms[n_title - 1].group(1) if len(ms) >= n_title else None


def at(title, word, n=1):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title.
    Without a recording, estimated from the card's text at about 0.33 s a word."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            assert len(toks) == len(c["words"]), title
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            assert len(hits) >= n, (title, word, n)
            return hits[n - 1]
    text = card_text(title)
    assert text, ("no card", title)
    if MAN:
        print("WARNING: no recording for", title, file=sys.stderr)
    toks = text.split()
    hits = [i for i, t in enumerate(toks) if norm(t) == norm(word)]
    assert len(hits) >= n, (title, word, n)
    return 0.3 + 0.33 * hits[n - 1]


def increasing(ts, gap, what):
    for a, b in zip(ts, ts[1:]):
        assert b - a >= gap - 1e-9, (what, ts)
    return ts


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def code_txt(x, y, s, fs=15, fill=LW, anchor="start", cls="fade", d=0.0, weight="600"):
    return f'<text class="{cls} code" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def out_g(inner, d):
    return f'<g class="out" style="--d:{d:.2f}s">{inner}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, weight="600", fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    increasing(times, 0.4, ("swap", values, times))
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = fills[k] if fills else fill
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if k < len(values) - 1:
            el = out_g(el, times[k + 1] - 0.05)
        parts.append(el)
    return "\n".join(parts)


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    increasing(times, 0.45, ("walk", path, times))
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def panel(x, y, w, h, d=None, stroke=None, fill=P, rx=12):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    a = f' class="fade" style="--d:{d:.2f}s"' if d is not None else ""
    return f'<rect{a} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}/>'


def ring(x, y, w, h, color=LIME, sw=3):
    return f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="9" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def code_window(lines, y0=8, h=None, fs=12, lh=18, top=34, d0=0.2, under=(), w=344, x0=8, gaps=()):
    """lines: list of (indent_level, [(text, color), ...]). gaps: line numbers that start after a blank."""
    cw = 0.604 * fs
    h = h or (len(lines) * lh + 6 * len(gaps) + top + 6)
    assert y0 + h <= 292, ("code window too tall", h)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = line_y(y0, top, lh, i, gaps)
        width = 14 + 16 * ind + cw * sum(len(t) for t, _ in parts)
        assert width <= w - 4, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def line_y(y0, top, lh, i, gaps=()):
    return y0 + top + i * lh + 6 * sum(1 for g in gaps if g <= i)


# ---------- post chips ----------
# Each person has one look, so a post shows who wrote it.
ANA, BEN, CAL, DEE, EVE = 1, 2, 3, 4, 5
NAME = {ANA: "Ana", BEN: "Ben", CAL: "Cal", DEE: "Dee", EVE: "Eve"}
STY = {ANA: (LW, G, LW), BEN: (LIME, G, LIME), CAL: (P, LW, LW), DEE: (MID, MUT, MUT), EVE: (MID, LW, LW)}


def chip(x, y, tid, who, t=None, w=30, h=34, fs=14):
    """A post centred at (x, y): its number, and under it the clock time it was posted."""
    fill, ink, stroke = STY[who]
    out = f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    if t is None:
        out += f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{tid}</text>'
    else:
        out += f'<text x="{x:g}" y="{y - 1:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{tid}</text>'
        out += f'<text x="{x:g}" y="{y + 13:g}" text-anchor="middle" font-size="12" fill="{ink}">t{t}</text>'
    return f"<g>{out}</g>"


def tag(x, y, who, w=38, fs=13):
    """A person's name tag, centred at (x, y), in that person's colours."""
    fill, ink, stroke = STY[who]
    return (f'<rect x="{x - w / 2:g}" y="{y - 11:g}" width="{w}" height="22" rx="11" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{NAME[who]}</text>')


def down_arrow(x, y0, y1, color=LIME):
    return (f'<path d="M{x:g} {y0} V{y1 - 9}" stroke="{color}" stroke-width="3" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x:g} {y1} l-7 -11 h14 z" fill="{color}"/>')


figs = {}

# ---------- the walk example (same as in the tests) ----------
TIMELINE = [(BEN, 52), (ANA, 17), (CAL, 88), (BEN, 24), (CAL, 61), (ANA, 93), (BEN, 35), (DEE, 70),
            (BEN, 46), (ANA, 29), (CAL, 12), (CAL, 75), (BEN, 58), (CAL, 31), (ANA, 64), (DEE, 99)]


def example(cls):
    tw = cls()
    tw.follow(ANA, BEN)
    tw.follow(ANA, CAL)
    for u, t in TIMELINE:
        tw.postTweet(u, t)
    return tw


POSTED = {tid: (t, u) for t, (u, tid) in enumerate(TIMELINE)}       # tweet id -> (time, author)
MINE = {u: [tid for a, tid in TIMELINE if a == u] for u in (ANA, BEN, CAL)}   # oldest first
STEPS = trace_heap(example(Twitter), ANA)
FEED = [s[0] for s in STEPS]
assert FEED == [64, 31, 58, 75, 12, 29, 46, 35, 93, 61] == example(Twitter).getNewsFeed(ANA)

# ---------- Cover ----------
cov = [f'<rect x="52" y="6" width="256" height="288" rx="22" fill="#fff"/>',
       bold(180, 34, "Ana's feed", 18, G, cls="", d=None),
       txt(180, 52, "newest first", 13, "#0f5a4d")]
for k, (who, tid) in enumerate([(ANA, 64), (CAL, 31), (BEN, 58), (CAL, 75), (CAL, 12)]):
    y = 64 + 41 * k
    fill, ink, stroke = STY[who]
    edge = G if who in (ANA, CAL) else stroke
    row = (f'<rect x="66" y="{y}" width="228" height="35" rx="10" fill="{G}"/>'
           f'<circle cx="86" cy="{y + 17.5}" r="11" fill="{fill}" stroke="{LW}" stroke-width="1.5"/>'
           f'<text x="86" y="{y + 22}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{NAME[who][0]}</text>'
           + txt(106, y + 22, f"{NAME[who]} posted", 14, LW, anchor="start")
           + bold(280, y + 23, f"#{tid}", 15, LIME, anchor="end"))
    cov.append(cls_g(row, "up", 0.2 + 0.15 * k))
cov.append(txt(180, 284, "Ana follows Ben and Cal", 13, "#0f5a4d", extra=' font-weight="600"'))
figs["Cover"] = "\n".join(cov)

# ---------- The problem and follow changes: a small timeline ----------
SMALL = [(CAL, 61), (BEN, 46), (DEE, 70), (ANA, 29), (BEN, 58)]      # oldest first
SX = [52, 116, 180, 244, 308]
FX = [72, 132, 192, 252]
NY, CY, FY = 36, 74, 214


def small_top(d0=None):
    out = [txt(8, 14, "older", 12, MUT, anchor="start"), txt(352, 14, "newer", 12, MUT, anchor="end"),
           f'<path d="M50 10 H302" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4" fill="none"/><path d="M310 10 l-9 -5 v10 z" fill="{MID}"/>']
    for k, (who, tid) in enumerate(SMALL):
        body = tag(SX[k], NY, who) + chip(SX[k], CY, tid, who, w=34, h=34, fs=15)
        out.append(cls_g(body, "up", d0 + 0.3 * k) if d0 is not None else body)
    return out


T = "Show the ten newest posts you care about."
t_post = at(T, "post", 1)
t_holds = at(T, "holds", 1)
t_newest = at(T, "Newest", 2)      # the title says "newest" too
t_ben = at(T, "Ben", 1)
t_left = at(T, "left", 1)
pr = small_top(d0=t_post - 0.2)
pr.append(cls_g(panel(8, 115, 344, 34) + bold(180, 137, "Ana follows: Ben", 15, LW), "fade", t_holds))
pr.append(cls_g(panel(8, 176, 344, 74) + txt(20, 170, "Ana's feed", 13, LIME, anchor="start", extra=' font-weight="600"'), "fade", t_newest - 0.4))
for slot, (src, tid, who) in enumerate([(4, 58, BEN), (3, 29, ANA), (1, 46, BEN)]):
    t = t_newest + 0.55 * slot
    pr.append(cls_g(walk(chip(FX[slot], FY, tid, who, w=34, h=34, fs=15), [(SX[src], CY), (FX[slot], FY)], [t]), "fade", t - 0.05))
for k in (0, 2):                                     # Cal and Dee are not followed
    pr.append(cls_g(bold(SX[k], 107, "✗ no", 13, CORAL), "pop", t_left + 0.15 * k))
pr.append(caption("newest first, ten at most", t_newest + 1.8, y=276))
figs["TheProblem"] = "\n".join(pr)

T = "Follow and unfollow change the next feed."
t_cal = at(T, "follows", 1)          # "Ana follows Cal"
t_unf = at(T, "unfollows", 1)
t_now = at(T, "now", 1)
t_own = at(T, "own", 1)
fc = small_top()
fc.append(panel(8, 106, 344, 34))
fc.append(swap_text(180, 128, ["Ana follows: Ben", "Ana follows: Ben, Cal", "Ana follows: Cal"], [0.2, t_cal, t_unf], fs=15,
                    fills=[LW, LIME, CORAL]))
fc.append(panel(8, 176, 344, 74))
fc.append(txt(20, 170, "Ana's feed", 13, LIME, anchor="start", extra=' font-weight="600"'))
fc.append(out_g(chip(FX[0], FY, 58, BEN, w=34, h=34, fs=15), t_unf + 0.3))
fc.append(walk(chip(FX[0], FY, 29, ANA, w=34, h=34, fs=15), [(FX[1], FY), (FX[0], FY)], [t_unf + 0.9]))
fc.append(out_g(chip(FX[2], FY, 46, BEN, w=34, h=34, fs=15), t_unf + 0.3))
c61 = walk(chip(FX[1], FY, 61, CAL, w=34, h=34, fs=15), [(SX[0], CY), (FX[3], FY), (FX[1], FY)], [t_cal + 0.5, t_unf + 0.9])
fc.append(cls_g(c61, "fade", t_cal + 0.45))
fc.append(cls_g(ring(FX[0], FY, 44, 44, LIME), "pop", t_own))
fc.append(swap_text(180, 278, [" ", "follow Cal: older post 61 appears", "unfollow Ben: 58 and 46 leave", "built from who Ana follows now", "Ana's own post stays"],
                    [0.1, t_cal + 0.6, t_unf + 0.6, t_now - 0.3, t_own], fs=15, fills=[LW, LW, LW, LIME, LIME]))
figs["FollowChanges"] = "\n".join(fc)

# ---------- The rules ----------
T = "Post numbers are unique, but they are not times."
r_there = at(T, "There", 1)
r_every = at(T, "Every", 1)
r_bigger = at(T, "bigger", 1)
r_may = at(T, "may", 1)
ru = [cls_g(panel(8, 6, 344, 66) + bold(20, 32, "users: up to 500", 16, LW, anchor="start")
            + bold(20, 58, "calls in all: up to 30,000", 16, LW, anchor="start"), "up", r_there - 0.3),
      cls_g(panel(8, 82, 344, 132) + bold(20, 106, "post numbers: 0 to 10,000, all different", 14, LW, anchor="start"), "up", r_every - 0.3)]
ru.append(cls_g(chip(90, 148, 93, ANA, t=5, w=44, h=40, fs=16) + txt(90, 186, "posted first", 13, MUT), "pop", r_bigger))
ru.append(cls_g(chip(270, 148, 64, ANA, t=14, w=44, h=40, fs=16) + txt(270, 186, "posted later", 13, MUT), "pop", r_bigger + 0.3))
ru.append(cls_g(bold(180, 153, "93 > 64", 17, CORAL) + txt(180, 206, "a bigger number is not newer", 13, CORAL, extra=' font-weight="600"'), "fade", r_bigger + 0.8))
ru.append(cls_g(panel(8, 224, 344, 62) + tag(58, 255, ANA, w=44)
                + f'<path d="M84 248 C 122 224, 122 286, 86 264" fill="none" stroke="{CORAL}" stroke-width="2.5"/><path d="M82 262 l11 -2 l-5 10 z" fill="{CORAL}"/>'
                + bold(132, 260, "✗ never follow yourself", 14, CORAL, anchor="start"), "up", r_may - 0.3))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: Ben's posts alone ----------
T = "Which of one person's posts could come next?"
tf_look = at(T, "Look", 1)
tf_two = at(T, "Two", 1)
tf_left = at(T, "left", 1)
tf_older = at(T, "older", 1)
BX = [52, 116, 180, 244, 308]
tk = [txt(8, 24, "Ben's posts", 14, LW, anchor="start", extra=' font-weight="600"'),
      txt(BX[0], 108, "oldest", 12, MUT), txt(BX[4], 108, "newest", 12, MUT)]
for k, tid in enumerate(MINE[BEN]):
    tk.append(cls_g(chip(BX[k], 68, tid, BEN, t=POSTED[tid][0], w=44, h=42, fs=16), "up", tf_look + 0.15 * k))
tk.append(panel(8, 186, 344, 66))
tk.append(txt(20, 180, "Ana's feed so far, newest first", 13, MUT, anchor="start"))
for slot, k in enumerate((4, 3)):
    tid = MINE[BEN][k]
    t = tf_two + 0.55 * slot
    tk.append(cls_g(f'<rect x="{BX[k] - 22}" y="47" width="44" height="42" rx="7" fill="{G}" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>', "fade", t + 0.3))
    fx = 40 + 56 * slot
    tk.append(cls_g(walk(chip(fx, 219, tid, BEN, t=POSTED[tid][0], w=44, h=42, fs=16), [(BX[k], 68), (fx, 219)], [t]), "fade", t - 0.05))
for k in range(3):
    tk.append(cls_g(bold(BX[k], 138, "?", 22, LW), "pop", tf_left + 0.2 * k))
tk.append(cls_g(bold(152, 225, "+ which one?", 15, LW, anchor="start"), "fade", tf_left + 0.6))
tk.append(caption("can an older one jump ahead?", tf_older - 0.3, y=282))
figs["ThinkFirst"] = "\n".join(tk)

# ---------- The obvious way: one log, read from the newest line ----------
T = "Keep one long log, and read it backwards."
l_every = at(T, "Every", 1)
l_read = at(T, "read", 2)          # "read" also sits in the title
l_keep = at(T, "Keep", 2)
l_skip = at(T, "skip", 1)
l_stop = at(T, "Stop", 1)
l_here = at(T, "Here", 1)
read = trace_log(example(LogTwitter), ANA)
assert len(read) == 12 and [t for _, t, k in read if k] == FEED
order = list(reversed(list(enumerate(TIMELINE))))          # newest first: (time, (who, tid))
pos = [(8 + 176 * (n // 8), 20 + 26 * (n % 8)) for n in range(16)]
t_row = [l_read + 0.15 + 0.34 * n for n in range(12)]
assert t_row[-1] < l_here + 1.6, (t_row[-1], l_here)
lg = [txt(8, 13, "log, newest at the top", 12, MUT, anchor="start"), txt(352, 13, "older →", 12, MUT, anchor="end")]
count = 0
for n, (t, (who, tid)) in enumerate(order):
    x, y = pos[n]
    fill, ink, stroke = STY[who]
    row = (f'<rect x="{x}" y="{y}" width="168" height="23" rx="6" fill="{P}"/>'
           + txt(x + 8, y + 16, f"t{t}", 12, MUT, anchor="start")
           + f'<rect x="{x + 36}" y="{y + 3}" width="38" height="17" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
           + f'<text x="{x + 55}" y="{y + 16}" text-anchor="middle" font-size="12" font-weight="600" fill="{ink}">{NAME[who]}</text>'
           + bold(x + 108, y + 17, str(tid), 14, LW))
    if n < 12:
        kept = read[n][2]
        count += kept
        col = LIME if kept else CORAL
        lg.append(cls_g(row, "fade", 0.1 + 0.03 * n))
        lg.append(cls_g(f'<rect x="{x + 1}" y="{y + 1}" width="166" height="21" rx="5" fill="none" stroke="{col}" stroke-width="2"/>'
                        + bold(x + 148, y + 17, "✓" if kept else "✗", 15, col), "fade", t_row[n]))
    else:
        lg.append(f'<g class="gone" style="--d:{l_stop + 0.6:.2f}s">{row}</g>')
lg.append(panel(8, 234, 344, 26))
# the count moves every row that is kept; rows are 0.34 s apart, too quick for swap_text's gap, so draw it here
kt = [0.2] + [t_row[n] for n in range(12) if read[n][2]]
for i, t in enumerate(kt):
    el = bold(180, 252, f"kept: {i} of 10", 14, LIME if i == 10 else LW, cls="fade", d=t)
    lg.append(out_g(el, kt[i + 1] - 0.02) if i < 10 else el)
lg.append(caption("12 lines read for 10 posts", max(l_here, t_row[-1] + 0.4), y=284))
figs["LogWalk"] = "\n".join(lg)

# ---------- The cost of the log: a quiet feed ----------
T = "A quiet feed reads the whole log."
c_eve = at(T, "Eve", 1)
c_then = at(T, "then", 1)
c_bottom = at(T, "bottom", 1)
c_with = at(T, "With", 1)
c_reads = at(T, "reads", 2)        # "one feed reads them all"
c_twenty = at(T, "Twenty", 1)
c_two = at(T, "two", 1)
big = LogTwitter()
big.postTweet(EVE, 0)
for k in range(1, 10000):
    big.postTweet(1 + k % 4, k)
assert len(trace_log(big, EVE)) == 10000 and 20000 * len(trace_log(big, EVE)) == 200_000_000
cl = [panel(8, 6, 196, 204)]
cl.append(txt(106, 24, "one log", 13, MUT))
for k in range(5):
    y = 34 + 24 * k
    cl.append(cls_g(f'<rect x="20" y="{y}" width="160" height="18" rx="5" fill="{MID}"/>' + txt(100, y + 14, "someone else's post", 12, MUT), "fade", c_then + 0.12 * k))
cl.append(txt(100, 165, "⋮", 16, MUT))
cl.append(cls_g(f'<rect x="20" y="176" width="160" height="24" rx="6" fill="{LW}"/>' + bold(100, 193, "Eve's one post", 13, G), "pop", c_eve + 0.2))
cl.append(cls_g(ring(100, 188, 172, 34, LIME), "pop", c_bottom))
cl.append(cls_g(walk(f'<path d="M188 188 l14 -7 v14 z" fill="{CORAL}"/>', [(188, 42), (188, 188)], [c_reads]), "fade", c_with))
cl.append(f'<path class="draw" style="--d:{c_reads:.2f}s" pathLength="1" d="M196 40 V176" stroke="{CORAL}" stroke-width="3" fill="none"/>')
cl.append(cls_g(bold(282, 66, "Eve follows", 13, MUT) + bold(282, 86, "nobody", 16, LW), "fade", c_eve + 0.6))
cl.append(cls_g(bold(282, 140, "lines read", 13, MUT) + bold(282, 166, "10,000", 22, CORAL) + txt(282, 186, "for 1 post", 13, MUT), "pop", c_reads + 0.5))
cl.append(cls_g(panel(8, 220, 344, 70, stroke=CORAL) + bold(180, 246, "20,000 feeds × 10,000 lines", 15, LW), "up", c_twenty - 0.3))
cl.append(bold(180, 274, "= 200,000,000 lines read", 17, CORAL, cls="fade", d=c_two))
figs["LogCost"] = "\n".join(cl)

# ---------- A better way: a list per person, collect, sort, keep ten ----------
T = "Give each person their own list."
s_now = at(T, "Now", 1)
s_collect = at(T, "collect", 1)
s_sort = at(T, "Sort", 1)
s_keep = at(T, "keep", 1)
s_eve = at(T, "Eve's", 1)
srt = trace_sort(example(SortTwitter), ANA)
assert [p[1] for p in srt[:10]] == FEED and len(srt) == 14
LX = [62 + 32 * k for k in range(5)]
ROW = {ANA: 26, BEN: 66, CAL: 106}
GX = [15 + 25.3 * k for k in range(14)]
GY = 196
sw = []
for u in (ANA, BEN, CAL):
    sw.append(cls_g(tag(26, ROW[u], u), "fade", s_now - 0.2))
    for k, tid in enumerate(MINE[u]):
        sw.append(cls_g(chip(LX[k], ROW[u], tid, u, t=POSTED[tid][0]), "pop", s_now + 0.12 * k + 0.1 * u))
sw.append(cls_g(txt(352, 30, "oldest → newest", 12, MUT, anchor="end"), "fade", s_now + 0.3))
sw.append(cls_g(txt(352, 70, "one list", 12, MUT, anchor="end") + txt(352, 86, "per person", 12, MUT, anchor="end"), "fade", s_now + 0.3))
sw.append(cls_g(panel(2, GY - 30, 356, 58), "fade", s_collect - 0.3))
sw.append(cls_g(bold(8, GY - 38, "collected", 13, LW, anchor="start"), "fade", s_collect))
# collected in list order, then moved into time order
gather = [(u, tid) for u in (ANA, BEN, CAL) for tid in MINE[u]]
sorted_ids = [p[1] for p in srt]
assert s_sort - s_collect > 0.9, (s_collect, s_sort)
for n, (u, tid) in enumerate(gather):
    src = (LX[MINE[u].index(tid)], ROW[u])
    mid = (GX[n], GY)
    end = (GX[sorted_ids.index(tid)], GY)
    body = chip(end[0], GY, tid, u, w=23, h=32, fs=13)
    t1 = s_collect + 0.03 * n
    t2 = max(s_sort + 0.02 * n, t1 + 0.5)
    sw.append(cls_g(walk(body, [src, mid, end], [t1, t2]), "fade", t1 - 0.02))
sw.append(cls_g(f'<path d="M{GX[0] - 12:g} {GY + 34} v6 H{GX[9] + 12:g} v-6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
                + bold((GX[0] + GX[9]) / 2, GY + 56, "first 10: the feed", 13, LIME), "fade", s_keep))
sw.append(cls_g("".join(f'<rect x="{GX[k] - 12:g}" y="{GY - 17}" width="24" height="34" rx="6" fill="{P}" opacity="0.72"/>' for k in range(10, 14))
                + bold((GX[10] + GX[13]) / 2, GY + 56, "not needed", 13, CORAL), "fade", s_keep + 0.5))
sw.append(cls_g(panel(8, 262, 344, 30, fill=P, stroke=LIME, rx=10) + bold(180, 282, "Eve's feed now reads 1 post, not 10,000", 14, LIME), "up", s_eve))
figs["SortWalk"] = "\n".join(sw)

# ---------- The cost of sorting ----------
T = "Sorting everything to keep ten is waste."
w_say = at(T, "Say", 1)
w_follow = at(T, "follow", 1)
w_each = at(T, "Each", 2)          # also in "times each"
w_throws = at(T, "throws", 1)


def busy(cls):
    tw = cls()
    for u in range(2, 501):
        tw.follow(1, u)
    for k in range(10000):
        tw.postTweet(1 + k % 500, k)
    return tw


assert len(trace_sort(busy(SortTwitter), 1)) == 10000
sc = [cls_g(panel(8, 6, 344, 64) + bold(180, 32, "500 people × 20 posts each", 15, LW)
            + bold(180, 56, "= 10,000 posts", 15, LW), "up", w_say),
      cls_g(bold(180, 92, "you follow the other 499", 14, LIME), "fade", w_follow)]
sc.append(cls_g(bold(16, 128, "collected and sorted", 13, MUT, anchor="start"), "fade", w_each))
sc.append(f'<rect class="grow" style="--d:{w_each + 0.2:.2f}s" x="16" y="136" width="328" height="34" rx="6" fill="{CORAL}"/>')
sc.append(bold(180, 158, "10,000 posts", 15, INK, cls="fade", d=w_each + 1.0))
sc.append(cls_g(bold(16, 204, "shown", 13, MUT, anchor="start"), "fade", w_throws - 0.4))
sc.append(f'<rect class="grow" style="--d:{w_throws - 0.3:.2f}s" x="16" y="212" width="2" height="34" fill="{LIME}"/>')
sc.append(bold(28, 235, "10 posts", 15, LIME, anchor="start", cls="fade", d=w_throws - 0.2))
sc.append(cls_g(bold(344, 235, "9,990 thrown away", 14, CORAL, anchor="end"), "pop", w_throws + 0.4))
sc.append(txt(344, 284, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=w_throws + 0.8))
figs["SortCost"] = "\n".join(sc)

# ---------- the board: one list per person, the heap on the right, the feed below ----------
BRY = {ANA: 36, BEN: 80, CAL: 124}
BLX = [62 + 32 * k for k in range(5)]
HX = 262                       # heap slot for each person, on that person's row
FEX = [17 + 33 * k for k in range(10)]
FEY = 204


def heap_box(d=None):
    body = [panel(230, 8, 122, 140)]
    body.append(bold(291, 162, "heap", 13, MUT))
    body += [f'<rect x="{HX - 17}" y="{BRY[u] - 19}" width="34" height="38" rx="8" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 3"/>' for u in (ANA, BEN, CAL)]
    s = "\n".join(body)
    return cls_g(s, "fade", d) if d is not None else s


def list_tags():
    return [tag(22, BRY[u], u, w=34, fs=12) for u in (ANA, BEN, CAL)]


def feed_frame(d=None):
    body = [txt(8, FEY - 27, "feed, newest first", 13, MUT, anchor="start")]
    body += [f'<rect x="{x - 15}" y="{FEY - 17}" width="30" height="34" rx="7" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="3 3"/>' for x in FEX]
    s = "\n".join(body)
    return cls_g(s, "fade", d) if d is not None else s


def board(first, last, t_in=None, t_pop=None, t_push=None, ring_t0=0.2, keep_ring=True):
    """Posts move list -> heap slot -> feed. The card starts with pops 0..first-1 done and shows pops first..last-1.
    t_in: times the three fronts enter the heap (None: already there). t_pop, t_push: one time per shown pop."""
    path = {tid: [(BLX[k], BRY[u])] for u in (ANA, BEN, CAL) for k, tid in enumerate(MINE[u])}
    times = {tid: [] for tid in path}

    def hop(tid, xy, t):
        if t is None:                   # done before this card opened
            path[tid] = [xy]
        else:
            path[tid].append(xy)
            times[tid].append(t)

    fronts = {u: MINE[u][-1] for u in (ANA, BEN, CAL)}
    for n, u in enumerate((ANA, BEN, CAL)):
        hop(fronts[u], (HX, BRY[u]), t_in[n] if t_in else None)
    newest = max(fronts.values(), key=lambda t: POSTED[t][0])
    ring_path = [(HX, BRY[POSTED[newest][1]])]
    ring_t = []
    for n, (tid, u, pushed, after) in enumerate(STEPS[:last]):
        shown = n >= first
        hop(tid, (FEX[n], FEY), t_pop[n - first] if shown else None)
        if pushed is not None:
            hop(pushed, (HX, BRY[u]), t_push[n - first] if shown else None)
        top = after[0][1]
        xy = (HX, BRY[top])
        if not shown:
            ring_path = [xy]
        elif xy != ring_path[-1]:
            ring_path.append(xy)
            ring_t.append(t_push[n - first] + 0.25)
    chips = [walk(chip(p[-1][0], p[-1][1], tid, POSTED[tid][1], t=POSTED[tid][0]), p, times[tid]) for tid, p in path.items()]
    r = walk(ring(HX, ring_path[-1][1], 40, 42, LIME) + bold(HX + 28, ring_path[-1][1] + 5, "top", 13, LIME, anchor="start"), ring_path, ring_t)
    r = cls_g(r, "fade", ring_t0)
    return chips, r


# ---------- The key idea: the newest of each list goes into the heap ----------
T = "Keep only each person's newest post in a heap."
k_this = at(T, "This", 1)
k_here = at(T, "Here", 1)
k_read = at(T, "read", 1)
k_holds = at(T, "holds", 1)
k_top = at(T, "newest", 3)          # "with the newest on top"
t_in = [k_holds + 0.55 * n for n in range(3)]
chips, r = board(0, 0, t_in=t_in, t_pop=[], t_push=[], ring_t0=max(k_top, t_in[-1] + 0.5))
ki = [heap_box(d=k_holds - 0.5)] + list_tags() + chips + [r]
ki.append(txt(8, 13, "older", 12, MUT, anchor="start"))
ki.append(txt(208, 13, "newest", 12, LW, anchor="end", extra=' font-weight="600"'))
ki.append(cls_g(f'<path d="M207 18 v126" stroke="{LW}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>', "fade", k_read))
ki.append(f'<g class="pop" style="--d:{k_this:.2f}s"><rect x="40" y="180" width="280" height="30" rx="15" fill="{LIME}"/>'
          f'<text x="180" y="200" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 15</text></g>')
ki.append(swap_text(180, 246, [" ", "each list is already in time order", "read from the newest end", "one post per person in the heap", "newest on top"],
                    [0.2, k_this + 1.2, k_read - 0.1, k_holds, max(k_top, k_holds + 0.5)], fs=15, fills=[LW, LW, LW, LIME, LIME]))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works ----------
T = "The next post is always one of these."
y_behind = at(T, "Behind", 1)
y_nothing = at(T, "nothing", 1)
y_next = at(T, "next", 2)          # "The next feed post"
y_take = at(T, "Take", 1)
y_let = at(T, "let", 1)
WX = [62 + 40 * k for k in range(5)]
WY = {ANA: 36, BEN: 86, CAL: 136}
wy = [tag(22, WY[u], u, w=34, fs=12) for u in (ANA, BEN, CAL)]
taken = 64                                    # the newest of the three fronts
for u in (ANA, BEN, CAL):
    for k, tid in enumerate(MINE[u]):
        body = chip(WX[k], WY[u], tid, u, t=POSTED[tid][0], w=34)
        if tid == taken:
            body = out_g(body, y_take + 0.3)
        wy.append(body)
for u in (ANA, BEN, CAL):
    n = len(MINE[u])
    box = f'<rect x="{WX[0] - 21}" y="{WY[u] - 22}" width="{WX[n - 2] - WX[0] + 42}" height="44" rx="10" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
    el = cls_g(box, "fade", y_behind + 0.25 * u)
    wy.append(out_g(el, y_let + 0.2) if u == ANA else el)
    front_ring = cls_g(ring(WX[n - 1], WY[u], 42, 44, LIME), "pop", y_nothing + 0.2 * u)
    wy.append(out_g(front_ring, y_take + 0.3) if u == ANA else front_ring)
wy.append(cls_g(bold(352, WY[ANA] + 5, "older ones", 13, MUT, anchor="end"), "fade", y_behind))
wy.append(cls_g(ring(WX[2], WY[ANA], 42, 44, LIME), "pop", y_let + 0.4))
wy.append(cls_g(f'<rect x="{WX[0] - 21}" y="{WY[ANA] - 22}" width="{WX[1] - WX[0] + 42}" height="44" rx="10" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>', "fade", y_let + 0.4))
wy.append(panel(8, 176, 344, 74))
wy.append(txt(20, 170, "feed", 13, MUT, anchor="start"))
wy.append(cls_g(walk(chip(40, 213, taken, ANA, t=POSTED[taken][0], w=34), [(WX[len(MINE[ANA]) - 1], WY[ANA]), (40, 213)], [y_take + 0.3]), "fade", y_take + 0.25))
wy.append(swap_text(180, 278, [" ", "behind each front: older posts", "hidden posts cannot win", "next: the newest of the three", "take 64, and Ana's 29 steps up"],
                    [0.1, y_behind, y_nothing, y_next - 0.2, y_take + 0.3], fs=15, fills=[LW, LW, LIME, LIME, LIME]))
figs["WhyFronts"] = "\n".join(wy)


# ---------- The walk ----------
def walk_card(title, first, pop_words, push_words, status):
    t_pop = [at(title, w, n) for w, n in pop_words]
    t_push = [at(title, w, n) for w, n in push_words]
    for k in range(5):
        if k:
            t_pop[k] = max(t_pop[k], t_push[k - 1] + 0.5)
        t_push[k] = max(t_push[k], t_pop[k] + 0.5)
    chips, r = board(first, first + 5, t_pop=t_pop, t_push=t_push, ring_t0=0.2)
    body = [heap_box()] + list_tags() + [feed_frame()] + chips + [r]
    body.append(panel(8, 236, 344, 52))
    body.append(swap_text(180, 258, [s for s, _ in status(t_pop)], [t for _, t in status(t_pop)], fs=15))
    return body, t_pop, t_push


T = "Five pops give the first five posts."
body, t_pop, t_push = walk_card(T, 0, [("Pop", n) for n in range(1, 6)],
                                [("push", 1), ("push", 2), ("push", 3), ("push", 4), ("push", 5)],
                                lambda tp: [("the three newest are in the heap", 0.2), ("pop 64, push Ana's 29", tp[0]),
                                            ("pop 31, push Cal's 75", tp[1]), ("pop 58, push Ben's 46", tp[2]),
                                            ("pop 75, push Cal's 12", tp[3]), ("pop 12, push Cal's 61", tp[4])])
body.append(txt(180, 280, "each push is that person's next older post", 12, MUT, cls="fade", d=t_push[0]))
figs["WalkFirst"] = "\n".join(body)

T = "Stop at ten, and older posts stay put."
t_ten = at(T, "That", 1)
t_four = at(T, "Four", 2)          # also in "twenty four"
body, t_pop, t_push = walk_card(T, 5, [("Pop", n) for n in range(1, 6)],
                                [("push", n) for n in range(1, 6)],
                                lambda tp: [("five in the feed, five to go", 0.2), ("pop 29, push Ana's 93", tp[0]),
                                            ("pop 46, push Ben's 35", tp[1]), ("pop 35, push Ben's 24", tp[2]),
                                            ("pop 93, push Ana's 17", tp[3]), ("pop 61, push Cal's 88", tp[4])])
left = [tid for tid in POSTED if tid not in FEED and POSTED[tid][1] != DEE]
assert sorted(left) == sorted([24, 88, 17, 52])
body.append(cls_g(bold(352, FEY - 27, "10 posts: stop ✓", 13, LIME, anchor="end"), "pop", max(t_ten, t_push[-1] + 0.4)))
where = {24: (HX, BRY[BEN]), 88: (HX, BRY[CAL]), 17: (HX, BRY[ANA]), 52: (BLX[0], BRY[BEN])}
t_end = max(t_four, t_push[-1] + 0.9)
body += [cls_g(ring(x, y, 36, 40, CORAL, 2.5), "pop", t_end + 0.15 * n) for n, (x, y) in enumerate(where.values())]
body.append(bold(180, 280, "4 older posts never reach the feed", 13, CORAL, cls="fade", d=t_end))
figs["WalkRest"] = "\n".join(body)

# ---------- Code cards ----------
CODE_POST = [
    (0, [("def ", K), ("__init__(self):", W)]),
    (1, [("self.clock = 0", W)]),
    (1, [("self.tweets = defaultdict(list)", W)]),
    (1, [("self.follows = defaultdict(set)", W)]),
    (0, [("def ", K), ("postTweet(self, userId, tweetId):", W)]),
    (1, [("post = (self.clock, tweetId)", LIME)]),
    (1, [("self.tweets[userId].append(post)", LIME)]),
    (1, [("self.clock += 1", LIME)]),
    (0, [("def ", K), ("follow(self, followerId, followeeId):", W)]),
    (1, [("self.follows[followerId].add(followeeId)", W)]),
    (0, [("def ", K), ("unfollow(self, followerId, followeeId):", W)]),
    (1, [("following = self.follows[followerId]", W)]),
    (1, [("following.discard(followeeId)", W)]),
]
CODE_FRONTS = [
    (0, [("def ", K), ("getNewsFeed(self, userId):", W)]),
    (1, [("heap = []", W)]),
    (1, [("who = self.follows[userId] | ", W), ("{userId}", LIME)]),
    (1, [("for ", K), ("u ", W), ("in ", K), ("who:", W)]),
    (2, [("ts = self.tweets[u]", W)]),
    (2, [("if ", K), ("ts:", W)]),
    (3, [("i = len(ts) - 1", LIME)]),
    (3, [("t, tid = ts[i]", LIME)]),
    (3, [("heap.append((-t, tid, u, i))", LIME)]),
    (1, [("heapify(heap)", W)]),
]
CODE_POPS = [
    (1, [("feed = []", W)]),
    (1, [("while ", K), ("heap ", W), ("and ", K), ("len(feed) < 10:", W)]),
    (2, [("_, tid, u, i = heappop(heap)", LIME)]),
    (2, [("feed.append(tid)", W)]),
    (2, [("if ", K), ("i > 0:", W)]),
    (3, [("t, tid = self.tweets[u][i - 1]", LIME)]),
    (3, [("heappush(heap, (-t, tid, u, i - 1))", LIME)]),
    (1, [("return ", K), ("feed", W)]),
]


def bars(spec, y0, top, lh, gaps=()):
    """spec: (first line, last line, time in, time out or None)."""
    out = []
    for i, j, t_in, t_out in spec:
        y = line_y(y0, top, lh, i, gaps) - 4 - (lh - 1) / 2
        h = line_y(y0, top, lh, j, gaps) - line_y(y0, top, lh, i, gaps) + lh - 1
        el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="12" y="{y}" width="336" height="{h}" rx="4" fill="{MID}"/>'
        out.append(out_g(el, t_out) if t_out is not None else el)
    return out


T = "Post stamps the time, follow uses a set."
p_clock = at(T, "clock", 1)
p_post = at(T, "Post", 3)          # title, "every post.", "Post adds"
p_follow = at(T, "Follow", 2)
p_unf = at(T, "Unfollow", 1)
GAPS = (4, 8, 10)
figs["CodePost"] = code_window(CODE_POST, y0=4, lh=17, top=36, gaps=GAPS, under=bars([
    (1, 3, p_clock, p_post - 0.05), (4, 7, p_post, p_follow - 0.05), (8, 9, p_follow, p_unf - 0.05), (10, 12, p_unf, None)],
    4, 36, 17, GAPS))

T = "Load each person's newest post."
f_gathers = at(T, "gathers", 1)
f_each = at(T, "each", 2)
f_python = at(T, "Python's", 1)
f_turn = at(T, "turn", 1)
figs["CodeFronts"] = code_window(CODE_FRONTS, fs=13, y0=10, lh=22, top=40, under=bars([
    (1, 2, f_gathers, f_each - 0.05), (3, 7, f_each, f_python - 0.05), (8, 8, f_python, f_turn - 0.05), (9, 9, f_turn, None)],
    10, 40, 22))

T = "Pop at most ten times."
q_while = at(T, "While", 1)
q_add = at(T, "Add", 1)
q_if = at(T, "If", 1)
q_return = at(T, "return", 1)
figs["CodePops"] = code_window(CODE_POPS, fs=13, y0=26, lh=25, top=44, under=bars([
    (1, 2, q_while, q_add - 0.05), (3, 3, q_add, q_if - 0.05), (4, 6, q_if, q_return - 0.05), (7, 7, q_return, None)],
    26, 44, 25))

# ---------- The cost: posts handled for one busy feed ----------
T = "About five hundred posts, not ten thousand."
o_sorting = at(T, "Sorting", 1)
o_heap = at(T, "heap", 1)
o_then = at(T, "Then", 1)
o_posting = at(T, "Posting", 1)
BARW = 328
hw = BARW * 510 / 10000
co = [bold(180, 22, "one feed, 500 people with 20 posts each", 14, LW, cls="fade", d=0.3),
      txt(16, 54, "collect and sort", 13, MUT, anchor="start", cls="fade", d=o_sorting - 0.2),
      f'<rect class="grow" style="--d:{o_sorting:.2f}s" x="16" y="62" width="{BARW}" height="30" rx="5" fill="{CORAL}"/>',
      bold(344, 112, "10,000 posts", 15, CORAL, anchor="end", cls="fade", d=o_sorting + 0.9),
      txt(16, 136, "heap", 13, MUT, anchor="start", cls="fade", d=o_heap - 0.2),
      f'<rect class="grow" style="--d:{o_heap:.2f}s" x="16" y="144" width="{hw:.1f}" height="30" rx="2" fill="{LIME}"/>',
      bold(16 + hw + 10, 164, "500 fronts, then 10 more", 15, LIME, anchor="start", cls="fade", d=o_heap + 0.6),
      bold(16, 196, "10 pops and 10 pushes", 14, LW, anchor="start", cls="fade", d=o_then),
      cls_g(panel(8, 212, 344, 54) + bold(180, 234, "post, follow, unfollow", 14, LW)
            + bold(180, 256, "one step each, on average", 14, LIME), "up", o_posting),
      txt(344, 288, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=o_heap + 1.0)]
figs["Cost"] = "\n".join(co)

# ---------- One more saving: keep ten per person ----------
T = "Nobody needs more than ten of your posts."
n_posts = at(T, "Posts", 2)
n_ten = at(T, "ten", 2)
n_never = at(T, "never", 2)
n_keep = at(T, "Keep", 1)
n_memory = at(T, "memory", 1)
KX = [30 + 25 * k for k in range(13)]
kt = [txt(8, 24, "one person's 13 posts, oldest first", 13, LW, anchor="start", extra=' font-weight="600"')]
for k in range(13):
    body = f'<rect x="{KX[k] - 11}" y="52" width="22" height="34" rx="6" fill="{LIME}"/>' + bold(KX[k], 74, str(k + 1), 13, G)
    body = cls_g(body, "pop", n_posts + 0.05 * k)
    if k < 3:
        body = f'<g class="gone" style="--d:{n_keep + 0.4:.2f}s">{body}</g>'
    kt.append(body)
kt.append(cls_g(f'<path d="M{KX[3] - 11} 96 v7 H{KX[12] + 11} v-7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
                + bold((KX[3] + KX[12]) / 2, 122, "10 newer than these", 13, LIME), "fade", n_ten))
kt.append(cls_g(f'<path d="M{KX[0] - 11} 96 v7 H{KX[2] + 11} v-7" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
                + bold(KX[1] + 6, 122, "never shown", 13, CORAL), "fade", n_never))
kt.append(cls_g(panel(8, 162, 344, 56) + code_txt(24, 186, "if len(self.tweets[userId]) > 10:", 13, LW, cls="", d=0)
                + code_txt(40, 208, "del self.tweets[userId][0]", 13, LIME, cls="", d=0), "up", n_keep))
kt.append(cls_g(panel(8, 230, 344, 56, stroke=LIME) + bold(180, 254, "500 people × 10 posts", 15, LW)
                + bold(180, 276, "at most 5,000 posts kept", 15, LIME), "up", n_memory - 0.2))
figs["KeepTen"] = "\n".join(s.replace(' class=" code" style="--d:0.00s"', ' class="code"') for s in kt)

# ---------- Watch out: post numbers are not times ----------
T = "Never order posts by their number."
x_sorting = at(T, "Sorting", 1)
x_wrong = at(T, "wrong", 1)
x_here = at(T, "Here", 1)
x_stamp = at(T, "Stamp", 1)
assert sorted([93, 64], reverse=True) == [93, 64] and FEED.index(64) < FEED.index(93)
nt = [cls_g(panel(8, 6, 344, 118, stroke=CORAL) + bold(20, 30, "order by post number", 14, LW, anchor="start"), "up", x_sorting - 0.3)]
nt.append(cls_g(chip(110, 76, 93, ANA, t=5, w=44, h=42, fs=16), "pop", x_sorting + 0.2))
nt.append(cls_g(chip(170, 76, 64, ANA, t=14, w=44, h=42, fs=16), "pop", x_sorting + 0.5))
nt.append(cls_g(bold(214, 82, "✗ old post first", 14, CORAL, anchor="start"), "pop", x_wrong))
nt.append(cls_g(txt(20, 114, "official example 5 then 6 still passes", 13, MUT, anchor="start"), "fade", x_wrong + 0.3))
nt.append(cls_g(panel(8, 136, 344, 112, stroke=LIME) + bold(20, 160, "order by your own clock", 14, LW, anchor="start"), "up", x_here - 0.3))
nt.append(cls_g(chip(110, 208, 64, ANA, t=14, w=44, h=42, fs=16), "pop", x_here + 0.2))
nt.append(cls_g(chip(170, 208, 93, ANA, t=5, w=44, h=42, fs=16), "pop", x_here + 0.5))
nt.append(cls_g(bold(214, 214, "✓ newest first", 14, LIME, anchor="start"), "pop", x_stamp - 0.3))
nt.append(code_txt(180, 276, "post = (self.clock, tweetId)", 14, LIME, anchor="middle", d=x_stamp))
figs["NumberTrap"] = "\n".join(nt)


# ---------- Code cards must match solution.py line for line ----------
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def methods(cls):
    """Non-blank lines of each method of a class, with the class indent removed."""
    i = next(k for k, l in enumerate(src) if l.startswith(f"class {cls}:"))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    out, name = {}, None
    for l in textwrap.dedent("\n".join(src[i + 1:j])).split("\n"):
        if l.startswith("def "):
            name = l[4:l.index("(")]
            out[name] = []
        if l.strip():
            out[name].append(l)
    return out


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


M = methods("Twitter")
assert shown(CODE_POST) == M["__init__"] + M["postTweet"] + M["follow"] + M["unfollow"]
assert shown(CODE_FRONTS) + shown(CODE_POPS) == M["getNewsFeed"], (shown(CODE_FRONTS) + shown(CODE_POPS), M["getNewsFeed"])
assert "        if len(self.tweets[userId]) > 10:\n            del self.tweets[userId][0]" in "\n".join(src)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for t in re.findall(r"<[^>]+>", body):
        assert t.count("class=") <= 1, (name, t)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
