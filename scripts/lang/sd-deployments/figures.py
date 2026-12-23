"""Generate the sd-deployments short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-deployments/figures.py src/components/shorts/figures/sd-deployments
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-deployments/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-deployments"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return fallback
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    start = 0
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


ROLL, CAN, SCH = read("rolling"), read("canary"), read("schema")
COPIES, BATCH, STEPS, SERVING = map(int, find(ROLL, r"rolling copies (\d+) batch (\d+) steps (\d+) serving (\d+)")[0])
LEFT = int(find(ROLL, r"unhealthy stops after batch 1, old still serving (\d+)")[0][0])
BG = int(find(ROLL, r"bluegreen servers (\d+) .*")[0][0])
SHARE, BASE, BAD, OVERALL = find(CAN, r"share (\d+) base (\d+) bad (\d+) overall ([\d.]+)")[0]
RATE, NIGHT = map(int, find(CAN, r"rate (\d+) night (\d+)")[0])
C_REQ, ALL_REQ, SECS, NIGHT_SECS = map(int, find(CAN, r"median canary requests (\d+) all requests (\d+) seconds (\d+) night seconds (\d+)")[0])
X_CAN, X_FULL = map(int, find(CAN, r"extra failures canary (\d+) full (\d+)")[0])
STEP, ODDS = map(int, find(CAN, r"check every (\d+) canary requests, alarm under 1 in (\d+)")[0])
WRONG_OLD, WRONG_NEW = find(SCH, r"backfill too early: new code reads (\w+) instead of (\w+)")[0]
SHARE, BASE, BAD = int(SHARE), int(BASE), int(BAD)
assert (COPIES, BATCH, STEPS, SERVING, LEFT, BG) == (10, 2, 5, 8, 8, 20) and SHARE == _facts.CANARY_PERCENT
assert round(NIGHT_SECS / 60) == 13 and (WRONG_OLD, WRONG_NEW) == ("Bob", "Robert")


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


def server(x, y, w=40, h=34, kind="old"):
    """A server: old is v1 (outlined), new is v2 (lime), bad is v2 (coral), boot is restarting."""
    if kind == "old":
        return rect(x, y, w, h, P, 7, LW) + txt(x + w / 2, y + h / 2 + 5, "v1", 13, LW, weight=600)
    if kind == "new":
        return rect(x, y, w, h, LIME, 7, LIME) + txt(x + w / 2, y + h / 2 + 5, "v2", 13, G, weight=600)
    if kind == "bad":
        return rect(x, y, w, h, CORAL, 7, CORAL) + txt(x + w / 2, y + h / 2 + 5, "v2", 13, INK, weight=600)
    return rect(x, y, w, h, G, 7, MUT, 2, True) + txt(x + w / 2, y + h / 2 + 5, "...", 13, MUT, weight=600)


figs = {}

# ---------- 1 cover ----------
parts = [g("up", 0.2, pill(100, 26, 160, 40, "load balancer", P, LW, LW, 14))]
for i in range(10):
    col, row = i % 5, i // 5
    x, y = 46 + col * 58, 106 + row * 52
    parts.append(g("pop", 0.3 + 0.06 * i, server(x, y, 40, 38, "new" if col == 0 else "old")))
parts += [
    g("fade", 0.6, line("M180 66 V96", LW, 3)),
    drawn("M300 222 C270 256 110 256 70 222 m0 14 v-14 h14", 1.1, LIME, 3.5),
    cap("small steps, easy to undo", 1.6, y=282, fs=17),
]
figs["Cover"] = join(*parts)

# ---------- 2 every server at once ----------
t_all, t_tests, t_fail, t_every, t_back, t_q = (
    T(2, "all ten servers", 2.0), T(2, "The tests passed", 4.4), T(2, "payment fails", 7.4),
    T(2, "everyone's", 8.8), T(2, "ship the old", 11.4), T(2, "What would", 14.6))
parts = [g("fade", 0.1, txt(16, 26, "noon", 13, MUT, "start"))]
for i in range(10):
    x, y = 46 + (i % 5) * 58, 38 + (i // 5) * 44
    parts.append(g("out", t_all, server(x, y, 40, 36, "old")))
    parts.append(during(t_all + 0.2, t_fail, server(x, y, 40, 36, "new")))
    parts.append(g("fade", t_fail + 0.1, server(x, y, 40, 36, "bad")))
parts += [
    g("fade", t_tests, pill(246, 8, 100, 24, "tests ✓", P, LIME, LIME, 13)),
    g("up", 0.4, rect(30, 142, 300, 52, P, 12, LW) + txt(46, 174, "Alice taps Pay", 15, LW, "start", weight=600)),
    g("pop", t_fail, pill(232, 154, 86, 28, "failed", CORAL, CORAL, INK, 14)),
    g("fade", t_every, txt(180, 216, "so does everyone's", 14, CORAL, weight=600)),
    g("fade", t_back, txt(30, 240, "shipping v1 again", 13, MUT, "start") + rect(160, 229, 170, 14, MID, 7)),
    f'<rect class="grow" style="--d:{t_back + 0.4:.2f}s" x="160" y="229" width="100" height="14" rx="7" fill="{MUT}"/>',
    cap("what would limit the damage?", t_q, y=280, color=CORAL),
]
figs["EveryServer"] = join(*parts)

# ---------- 4 change is the usual cause ----------
t_seventy, t_code, t_set, t_small, t_slow, t_back = (
    T(4, "seventy percent", 2.6), T(4, "New code", 6.6), T(4, "new settings", 8.0),
    T(4, "each change small", 11.0), T(4, "out slowly", 12.4), T(4, "way back", 13.8))
N = _facts.OUTAGES_FROM_CHANGE_PERCENT
parts = [g("fade", 0.1, txt(16, 22, "100 outages", 13, MUT, "start"))]
for i in range(100):
    x, y = 24 + (i % 20) * 16.4, 40 + (i // 20) * 17
    parts.append(g("fade", 0.15, circle(x, y, 5.5, MID)))
    if i < N:
        parts.append(g("pop", t_seventy + i * 0.012, circle(x, y, 5.5, CORAL)))
parts += [
    g("fade", t_seventy + 0.6, txt(344, 22, f"about {N}: a change", 13, CORAL, "end", weight=600)),
    g("up", t_code, pill(60, 134, 108, 32, "new code", P, CORAL, LW, 14)),
    g("up", t_set, pill(192, 134, 108, 32, "new settings", P, CORAL, LW, 14)),
    g("pop", t_small, pill(12, 196, 104, 48, "small", LIME, LIME, G, 16)),
    g("pop", t_slow, pill(128, 196, 104, 48, "slow", LIME, LIME, G, 16)),
    g("pop", t_back, pill(244, 196, 104, 48, "undo", LIME, LIME, G, 16)),
    cap("you cannot stop changing", t_back + 0.8, y=280),
]
figs["ChangeCause"] = join(*parts)

# ---------- 5 rolling, two at a time ----------
t_take, t_inst, t_check, t_pass, t_next, t_five, t_eight = (
    T(5, "Take two", 2.6), T(5, "install the new", 5.2), T(5, "check their health", 6.8), T(5, "Only a copy", 8.4),
    T(5, "Then do the next", 11.0), T(5, "five steps", 13.4), T(5, "eight copies", 15.0))
starts = [t_take, t_next, t_next + 0.9, t_next + 1.6, t_next + 2.3]
parts = [g("fade", 0.1, pill(100, 8, 160, 36, "load balancer", P, LW, LW, 14))]
for c in range(5):
    x = 26 + c * 66
    cx = x + 22
    t = starts[c]
    wire = f"M180 44 C180 70 {cx} 62 {cx} 90"
    if c == 0:
        t_boot, t_ok, t_live = t_inst, t_check + 0.2, t_pass + 0.4
    else:
        t_boot, t_ok, t_live = t + 0.3, t + 0.5, t + 0.7
    parts.append(g("fade", 0.15, g("out", t, line(wire, LW))))
    parts.append(g("fade", t_live, line(wire, LIME, 3)))
    parts.append(during(t, t_live, line(wire, MID, 2, True)))
    for k in range(2):
        y = 94 + k * 44
        parts.append(g("out", t_boot, server(x, y, 44, 36, "old")))
        parts.append(during(t_boot + 0.15, t_ok, server(x, y, 44, 36, "boot")))
        parts.append(g("fade", t_ok + 0.1, server(x, y, 44, 36, "new")))
    parts.append(g("pop", t_ok + 0.2, tick(cx, 196)))
parts += [
    during(t_take + 0.3, t_pass + 0.4, txt(180, 232, f"serving: {SERVING} of {COPIES}", 16, LW, weight=600)),
    during(t_pass + 0.7, t_next, txt(180, 232, f"serving: {COPIES} of {COPIES}", 16, LW, weight=600)),
    during(t_next + 0.3, t_five - 0.6, txt(180, 232, "next two", 16, LW, weight=600)),
    g("fade", t_five, txt(180, 232, f"{STEPS} steps, {BATCH} at a time", 16, LW, weight=600)),
    cap(f"at least {SERVING} always serving", t_eight, y=276),
]
figs["TwoByTwo"] = join(*parts)

# ---------- 6 the health check stops a crash, not a wrong answer ----------
t_never, t_stall, t_old, t_kube, t_cmd, t_bug, t_wrong, t_reach = (
    T(6, "never passes", 1.0), T(6, "the rollout stalls", 3.0), T(6, "old ones keep", 4.6), T(6, "Kubernetes", 6.4),
    T(6, "separate command", 10.4), T(6, "a bug that passes", 12.4), T(6, "gets payments wrong", 14.6),
    T(6, "reaches every copy", 16.0))
SX = [16 + 33 * i for i in range(10)]
parts = [g("fade", 0.1, txt(16, 20, "new copy fails the check", 13, MUT, "start"))]
for i, x in enumerate(SX):
    if i < 2:
        parts.append(g("out", t_never, server(x, 30, 30, 32, "old")))
        parts.append(during(t_never + 0.2, t_stall, server(x, 30, 30, 32, "boot")))
        parts.append(g("fade", t_stall + 0.1, rect(x, 30, 30, 32, CORAL, 7) + cross(x + 15, 46, 7, INK, 3)))
    else:
        parts.append(g("fade", 0.15, server(x, 30, 30, 32, "old")))
parts += [
    g("fade", t_stall + 0.3, txt(16, 92, "rollout stalls", 13, CORAL, "start", weight=600)),
    g("fade", t_old + 0.2, line("M82 68 V74 H343 V68", LIME, 2) + txt(343, 92, f"{LEFT} old keep serving", 13, LIME, "end", weight=600)),
    g("up", t_kube, pill(16, 102, 150, 26, "readiness probe", P, MUT, LW, 13)),
    g("up", t_cmd - 0.3, pill(194, 102, 150, 26, "undo: you run it", P, MUT, LW, 13)),
    g("fade", t_bug - 0.2, line("M16 146 H344", MID, 2) + txt(16, 170, "check passes, answer is wrong", 13, MUT, "start")),
]
for i, x in enumerate(SX):
    step = t_bug + 0.4 + 0.25 * (i // 2)
    parts.append(g("fade", t_bug - 0.1, g("out", step, server(x, 180, 30, 32, "old"))))
    parts.append(during(step + 0.15, t_wrong, server(x, 180, 30, 32, "new")))
    parts.append(g("pop", step + 0.3, tick(x + 15, 228)))
    parts.append(g("fade", t_wrong + 0.1, server(x, 180, 30, 32, "bad")))
parts.append(cap("every copy passed, every copy is wrong", t_reach, y=270, color=CORAL, fs=14))
figs["HealthGate"] = join(*parts)

# ---------- 7 blue green ----------
t_blue, t_inst, t_test, t_flip, t_bad, t_back, t_twice, t_once, t_data = (
    T(7, "Blue serves", 2.6), T(7, "install the new", 4.4), T(7, "test it there", 6.2), T(7, "router sends all", 8.0),
    T(7, "misbehaves", 10.4), T(7, "flip it back", 11.4), T(7, "twice the servers", 13.6), T(7, "every user meets", 15.4),
    T(7, "does not undo", 18.0))


def farm(x0, kind):
    return "".join(server(x0 + (i % 3) * 46 + (23 if i > 2 else 0), 98 + (i // 3) * 42, 40, 34, kind) for i in range(5))


TO_BLUE, TO_GREEN = "M180 40 C180 62 87 52 87 72", "M180 40 C180 62 273 52 273 72"
parts = [
    g("fade", 0.1, pill(130, 8, 100, 32, "router", P, LW, LW, 14)),
    g("fade", 0.2, rect(8, 72, 158, 118, P, 12, MID) + txt(87, 90, "blue", 14, LW, weight=600) + farm(21, "old")),
    g("fade", 0.3, rect(194, 72, 158, 118, P, 12, MID) + txt(273, 90, "green", 14, LW, weight=600)),
    g("fade", t_blue, g("out", t_flip, line(TO_BLUE, LIME, 4))),
    during(t_inst, t_flip, farm(207, "new")),
    g("fade", t_test, g("out", t_flip - 0.1, pill(228, 196, 90, 24, "tests ✓", P, LIME, LIME, 13))),
    during(t_flip, t_back, line(TO_GREEN, LIME, 4)),
    during(t_flip + 0.1, t_bad, farm(207, "new")),
    g("fade", t_bad + 0.1, farm(207, "bad")),
    g("fade", t_back + 0.2, line(TO_BLUE, LIME, 4)),
    g("pop", t_back + 0.4, pill(30, 196, 114, 24, "back on v1", LIME, LIME, G, 13)),
    g("pop", t_twice, txt(180, 140, f"{BG // COPIES}×", 17, LW, weight=600)),
    g("up", t_data, rect(8, 228, 344, 36, P, 9, CORAL) + txt(180, 251, "rows that v2 wrote are still there", 13, LW, weight=600)),
    during(t_once, t_data - 0.2, txt(180, 250, "everyone switches at once", 14, MUT)),
    cap("the flip undoes code, not data", t_data + 0.6, y=288, fs=14),
]
figs["BlueGreen"] = join(*parts)

# ---------- 8 the canary ----------
t_share, t_five, t_rest, t_ctrl, t_cmp, t_miners = (
    T(8, "small share", 1.6), T(8, "five percent", 3.4), T(8, "The rest", 6.0), T(8, "called the control", 7.6),
    T(8, "Compare the two", 9.0), T(8, "Miners", 13.4))
parts = [
    g("fade", 0.1, txt(180, 18, f"{100 // SHARE} requests", 13, MUT) + pill(130, 82, 100, 32, "router", P, LW, LW, 14)),
    g("fade", t_share, line("M160 116 C150 140 110 130 110 156", LW, 8)),
    g("fade", t_five, line("M200 116 C210 140 286 130 286 156", LIME, 2.5)),
    g("up", 0.3, rect(16, 158, 188, 62, P, 12, LW) + txt(110, 182, "control: v1", 14, LW, weight=600)
      + txt(110, 206, "the old version", 13, MUT)),
    g("up", 0.4, rect(232, 158, 112, 62, LIME, 12) + txt(288, 182, "canary: v2", 14, G, weight=600)
      + txt(288, 206, "the new one", 13, G)),
    g("pop", t_five + 0.2, txt(322, 142, f"{SHARE}%", 16, LIME, weight=600)),
    g("fade", t_rest, txt(50, 142, f"{100 - SHARE}%", 16, LW, weight=600)),
]
for i in range(100 // SHARE):
    x, y = 66 + (i % 10) * 25.4, 36 + (i // 10) * 20
    if i == 14:
        parts.append(g("fade", t_five + 0.4, move(t_five + 0.6, x - 288, y - 236, circle(288, 236, 6, LIME))))
        parts.append(g("out", t_five + 0.4, g("pop", 0.3 + i * 0.04, circle(x, y, 6, LW))))
    else:
        tx, ty = 44 + (i - (i > 14)) % 10 * 14.6, 234 + (i - (i > 14)) // 10 * 14
        parts.append(g("pop", 0.3 + i * 0.04, move(t_rest + i * 0.05, x - tx, y - ty, circle(tx, ty, 5, LW))))
parts += [
    during(t_cmp, t_miners - 0.2, line("M206 188 H230 m-6 -5 l6 5 l-6 5 M212 183 l-6 5 l6 5", LIME, 2)
           + txt(180, 282, "same minutes, side by side", 15, LIME, weight=600)),
    g("pop", t_miners, circle(248, 252, 11, LIME) + circle(256, 244, 7, LIME) + circle(258, 242, 1.6, G)
      + line("M262 245 L270 247 L262 249", LW, 2) + line("M244 262 V268 M252 262 V268", LW, 2)
      + line("M238 252 L228 244 L236 258", LIME, 4)),
    cap("an early warning, like the miners' bird", t_miners + 0.6, y=290, fs=14),
]
figs["CanarySplit"] = join(*parts)

# ---------- 9 split the chart by version ----------
t_old, t_new, t_total, t_point, t_none, t_split, t_three = (
    T(9, "old version fails", 1.4), T(9, "new build fails", 3.4), T(9, "total only moves", 7.0), T(9, "one point one", 8.6),
    T(9, "easy to miss", 10.4), T(9, "Chart each version", 11.8), T(9, "three times", 14.6))
Y = lambda p: 222 - p * 50
parts = [g("fade", 0.1, line(f"M52 30 V{Y(0)} H344", MUT, 2) + txt(16, 22, "errors", 13, MUT, "start")
           + "".join(txt(42, Y(p) + 4, f"{p}%", 12, MUT, "end") + line(f"M52 {Y(p)} H344", MID, 1) for p in (1, 2, 3))
           + txt(130, 242, "release", 12, MUT) + line(f"M130 228 V{Y(3.3)}", MID, 1.5, True))]
parts += [
    g("fade", t_total - 0.4, g("out", t_split, txt(62, Y(1) + 22, "everyone together", 13, LW, "start", weight=600))),
    g("out", t_split, drawn(f"M52 {Y(1)} H130 L142 {Y(float(OVERALL))} H336", t_total - 0.4, LW, 3.5)),
    g("fade", t_split + 0.3, line(f"M52 {Y(1)} H130 L142 {Y(float(OVERALL))} H336", MID, 2, True)),
    during(t_point, t_split, txt(300, Y(float(OVERALL)) - 12, f"{OVERALL}%", 16, LW, weight=600)),
    during(t_none, t_split + 0.2, txt(230, 128, "looks normal", 14, MUT)),
    drawn(f"M52 {Y(1)} H336", t_split + 0.2, MUT, 3.5),
    drawn(f"M130 {Y(1)} L146 {Y(3)} H336", t_split + 0.9, CORAL, 4),
    g("fade", t_split + 0.6, txt(62, Y(1) + 22, "control: v1", 13, MUT, "start", weight=600)),
    g("fade", t_split + 1.3, txt(150, Y(3) - 10, "canary: v2", 13, CORAL, "start", weight=600)),
    g("pop", t_three, txt(318, Y(3) - 10, f"{BAD // BASE}×", 20, CORAL, weight=600)),
    g("fade", 0.4, txt(180, 262, "toy error rates", 12, MUT)),
    during(t_old, t_split, pill(150, 40, 180, 28, f"old: {BASE} fails in 100", P, LW, LW, 13)),
    during(t_new, t_split, pill(150, 76, 180, 28, f"new: {BAD} fail in 100", P, CORAL, LW, 13)),
    cap("one line per version", t_three + 0.5, y=286),
]
figs["VersionLines"] = join(*parts)

# ---------- 10 the walk: flag and snap back ----------
t_ask, t_thou, t_flag, t_secs, t_snap, t_eight, t_every, t_sixty = (
    T(10, "Every hundred", 0.8), T(10, "one in a thousand", 5.0), T(10, "it raises the alarm", 6.6), T(10, "eighty seconds", 9.0),
    T(10, "snaps back", 11.4), T(10, "About eight", 12.8), T(10, "Shipping to everyone", 14.6),
    T(10, "about a hundred and sixty", 17.6))
W = 328
cw = 17
parts = [
    g("fade", 0.1, txt(16, 22, "traffic", 13, MUT, "start")),
    g("fade", 0.2, rect(16, 30, W - cw - 3, 28, MID, 6) + txt(150, 49, "v1", 14, LW, weight=600)),
    g("fade", 0.2, g("out", t_snap, rect(16 + W - cw, 30, cw, 28, CORAL, 6) + txt(16 + W - cw / 2, 48, "v2", 12, INK, weight=600))),
    g("fade", t_snap + 0.3, rect(16, 30, W, 28, MID, 6, LIME) + txt(180, 49, "v1", 14, LW, weight=600)),
    g("up", t_ask, rect(16, 74, W, 52, P, 10, MID) + txt(30, 96, "are these errors just luck?", 14, LW, "start", weight=600)
      + txt(30, 116, f"checked every {STEP} canary requests", 12, MUT, "start")),
    g("fade", t_thou, txt(330, 96, f"< 1 in {ODDS:,}", 13, LIME, "end", code=True)),
    g("pop", t_flag, pill(110, 136, 140, 30, "alarm: v2 is bad", CORAL, CORAL, INK, 13)),
    g("fade", t_secs, txt(344, 156, f"{SECS} s", 17, LW, "end", weight=600)),
    g("fade", t_snap + 0.3, txt(16, 156, "all back", 13, LIME, "start", weight=600)),
    g("fade", t_eight - 0.3, txt(16, 194, f"extra failures in {SECS} s", 13, MUT, "start")),
    g("fade", t_eight, txt(16, 219, "canary", 14, LW, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_eight + 0.1:.2f}s" x="94" y="207" width="{210 * X_CAN / X_FULL:.1f}" height="15" rx="2" fill="{LIME}"/>',
    g("pop", t_eight + 0.4, txt(94 + 210 * X_CAN / X_FULL + 16, 220, X_CAN, 15, LIME, weight=600)),
    g("fade", t_every, txt(16, 247, "everyone", 14, LW, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_sixty - 0.4:.2f}s" x="94" y="235" width="210" height="15" rx="2" fill="{CORAL}"/>',
    g("pop", t_sixty + 0.3, txt(326, 248, X_FULL, 15, CORAL, weight=600)),
    cap(f"toy model, {RATE} requests a second", t_sixty + 0.8, y=284, fs=14),
]
figs["SnapBack"] = join(*parts)

# ---------- 11 feature flag ----------
t_flag, t_off, t_few, t_all, t_bad, t_turn, t_deploy, t_two, t_del = (
    T(11, "switch the running", 1.2), T(11, "switch off", 3.8), T(11, "on for a few", 6.4), T(11, "then for everyone", 7.8),
    T(11, "misbehaves", 9.2), T(11, "turn it off", 10.2), T(11, "no new deploy", 11.4), T(11, "become two steps", 15.0),
    T(11, "Delete the flag", 16.2))


def toggle(on):
    return (rect(266, 20, 60, 30, LIME if on else MID, 15) + circle(311 if on else 281, 35, 11, G if on else LW)
            + txt(296, 68, "on" if on else "off", 14, LIME if on else MUT, weight=600))


def people(color_of):
    return "".join(circle(34 + i * 32.4, 158, 11, color_of(i)) for i in range(10))


parts = [
    g("up", t_flag, rect(12, 8, 232, 96, P, 10, MID)
      + txt(24, 32, 'if flag("new_checkout"):', 13, LW, "start", code=True)
      + txt(40, 52, "new_checkout()", 13, LIME, "start", code=True)
      + txt(24, 72, "else:", 13, LW, "start", code=True)
      + txt(40, 92, "old_checkout()", 13, MUT, "start", code=True)),
    g("fade", t_off, g("out", t_few, toggle(False))),
    during(t_few + 0.2, t_turn, toggle(True)),
    g("fade", t_turn + 0.2, toggle(False)),
    g("fade", 0.2, txt(16, 134, "users", 13, MUT, "start") + people(lambda i: LW)),
    during(t_few + 0.1, t_bad, circle(34, 158, 11, LIME) + circle(66.4, 158, 11, LIME)),
    during(t_all, t_bad, people(lambda i: LIME)),
    during(t_bad + 0.1, t_turn, people(lambda i: CORAL)),
    g("fade", t_turn + 0.2, people(lambda i: LW)),
    g("fade", t_deploy, txt(344, 134, "no new deploy", 13, LIME, "end", weight=600)),
    g("up", t_two, pill(16, 188, 140, 40, "deploy the code", P, LW, LW, 14)
      + pill(204, 188, 140, 40, "release it", LIME, LIME, G, 14) + txt(180, 214, "≠", 20, LW, weight=600)),
    g("fade", t_del, txt(180, 250, "then delete the flag", 13, MUT)),
    cap("turn features on apart from shipping", t_del + 0.5, y=282, fs=14),
]
figs["FlagSwitch"] = join(*parts)


# ---------- tables for the schema cards ----------
def cell(x, y, s, w=112, color=LW, stroke=MID, fill=P, fs=13):
    return rect(x, y, w, 28, fill, 6, stroke, 1.5) + txt(x + w / 2, y + 19, s, fs, color, code=True)


def head(x, s, w=112, color=LIME):
    return txt(x + w / 2, 30, s, 13, color, code=True, weight=600)


PEOPLE = ["Alice", "Bob", "Carol"]

# ---------- 12 a rename in one step ----------
t_share, t_want, t_ren, t_gone, t_roll, t_same = (
    T(12, "old and new copies", 1.0), T(12, "new code wants", 4.4), T(12, "Rename it", 8.0), T(12, "that is gone", 10.6),
    T(12, "Rolling back", 12.0), T(12, "fails the same", 13.6))
parts = [g("fade", 0.1, txt(70, 30, "users", 13, MUT) + head(160, "id", 46, MUT)
           + "".join(cell(160, 42 + i * 34, i + 1, 46) for i in range(3)))]
parts.append(g("fade", 0.1, "".join(cell(212, 42 + i * 34, n) for i, n in enumerate(PEOPLE))))
parts += [
    g("fade", 0.1, g("out", t_ren, head(212, "name"))),
    g("pop", t_ren + 0.3, head(212, "full_name")),
    g("up", t_share, rect(12, 170, 156, 56, P, 10, LW) + txt(90, 192, "old copy: v1", 14, LW, weight=600)
      + txt(90, 214, "reads name", 13, MUT, code=True)),
    g("up", t_share + 0.3, rect(192, 170, 156, 56, P, 10, LIME) + txt(270, 192, "new copy: v2", 14, LIME, weight=600)
      + txt(270, 214, "full_name", 13, MUT, code=True)),
    g("fade", t_share + 0.5, g("out", t_gone, line("M90 170 C90 148 236 164 244 142", LW)
                               + line("M292 170 V142", LW))),
    g("fade", t_want + 0.3, line("M292 170 V142", LIME, 3.5) + rect(212, 40, 112, 102, "none", 8, LIME, 1.5, True)),
    g("fade", t_gone + 0.1, line("M90 170 C90 148 236 164 244 142", CORAL, 3, True) + rect(12, 170, 156, 56, "none", 10, CORAL, 3)),
    g("pop", t_gone + 0.3, circle(166, 155, 11, G, CORAL, 2.5) + cross(166, 155, 4.5)),
    g("fade", t_gone + 0.4, txt(90, 248, "no column: name", 13, CORAL, code=True)),
    g("up", t_roll, pill(192, 236, 156, 26, "roll back to v1", P, CORAL, LW, 13)),
    cap("one step breaks the old code", t_same, y=288, color=CORAL),
]
figs["RenameBreak"] = join(*parts)


def steps_bar(t_mig, t_con, done_first=False):
    out = ""
    for i, (name, t) in enumerate((("expand", 0.0), ("migrate", t_mig), ("contract", t_con))):
        x = 12 + i * 114
        out += rect(x, 212, 108, 30, P, 8, MID) + txt(x + 54, 232, name, 14, MUT, weight=600)
        if t is not None:
            lit = rect(x, 212, 108, 30, LIME, 8) + txt(x + 54, 232, name, 14, G, weight=600)
            out += g("fade", t, lit)
    return out


# ---------- 13 expand, write both, backfill ----------
t_stages, t_add, t_works, t_both, t_every, t_fill = (
    T(13, "change it in stages", 0.8), T(13, "add full name", 6.0), T(13, "Old code still", 8.4),
    T(13, "writes both", 10.6), T(13, "Only when every", 12.4), T(13, "copy the old rows", 13.8))
parts = [g("fade", 0.1, head(70, "name") + "".join(cell(70, 40 + i * 32, n) for i, n in enumerate(PEOPLE)))]
parts.append(g("fade", t_add, head(196, "full_name")))
for i in range(3):
    parts.append(g("fade", t_add + 0.1 * i, cell(196, 40 + i * 32, "", stroke=LIME)))
    parts.append(g("fade", t_fill + 0.4 * i, move(t_fill + 0.4 * i, -126, 0, cell(196, 40 + i * 32, PEOPLE[i], color=LIME, stroke=LIME))))
parts += [
    during(t_works, t_both, txt(180, 156, "old code still works", 14, LIME, weight=600)),
    g("pop", t_both + 0.3, cell(70, 136, "Dana", color=LW)),
    g("pop", t_both + 0.3, cell(196, 136, "Dana", color=LIME, stroke=LIME)),
    g("up", t_both, pill(96, 176, 168, 26, "v2 writes both", P, LIME, LW, 13)),
    g("fade", t_fill, txt(354, 30, "backfill", 13, LIME, "end", weight=600)),
    g("fade", 0.2, steps_bar(t_fill, None)),
    g("fade", t_add - 0.2, rect(12, 212, 108, 30, LIME, 8) + txt(66, 232, "expand", 14, G, weight=600)),
    cap("first write both, then backfill", t_fill + 1.6, y=280),
]
figs["ExpandFill"] = join(*parts)

# ---------- 14 switch reads, stop old writes, drop ----------
t_read, t_still, t_stop, t_drop, t_side, t_stripe = (
    T(14, "reads full name", 1.6), T(14, "still writing both", 3.2), T(14, "stops writing name", 5.6),
    T(14, "drop the old column", 8.6), T(14, "side by side", 13.0), T(14, "Stripe's engineers", 14.4))
ALLN = PEOPLE + ["Dana"]
parts = [g("fade", 0.1, head(196, "full_name") + "".join(cell(196, 40 + i * 32, n, color=LIME, stroke=LIME) for i, n in enumerate(ALLN)))]
oldcol = head(70, "name") + "".join(cell(70, 40 + i * 32, n) for i, n in enumerate(ALLN))
parts.append(g("fade", 0.1, g("out", t_drop + 0.6, oldcol)))
parts.append(during(t_drop, t_drop + 0.6, "".join(line(f"M76 {54 + i * 32} H176", CORAL, 3) for i in range(4))))
parts.append(g("fade", t_drop + 0.9, rect(70, 40, 112, 124, "none", 8, MID, 2, True) + txt(126, 106, "dropped", 13, MUT)))
parts += [
    g("fade", 0.2, g("out", t_read, txt(36, 184, "read", 13, LW, weight=600) + line("M56 180 H126 V170 m-5 7 l5 -7 l5 7", LW, 2))),
    g("fade", t_read + 0.3, txt(324, 184, "read", 13, LIME, weight=600) + line("M304 180 H252 V170 m-5 7 l5 -7 l5 7", LIME, 2.5)),
    during(t_still, t_stop, txt(180, 202, "v3 still writes both", 13, MUT)),
    during(t_stop + 0.3, t_drop, txt(180, 202, "v4 stops writing name", 13, MUT)),
    g("fade", t_drop + 0.4, txt(180, 202, "no code needs name now", 13, MUT)),
    g("fade", 0.2, steps_bar(0.3, t_drop)),
    g("fade", t_side, txt(180, 264, "neighbour versions run together", 13, LW)),
    cap("Stripe describes a similar pattern", t_stripe, y=288, fs=14),
]
figs["SwitchDrop"] = join(*parts)

# ---------- 15 backfill too early ----------
t_copy, t_old, t_bob, t_only, t_later, t_show, t_rule = (
    T(15, "copy the rows", 0.8), T(15, "one old copy", 2.2), T(15, "Bob then changes", 4.0), T(15, "writes only the old", 6.4),
    T(15, "Later", 8.4), T(15, "shows the old name", 11.0), T(15, "backfill only after", 12.6))
parts = [
    g("fade", 0.1, head(70, "name") + head(196, "full_name") + cell(70, 40, "", color=LW) + cell(196, 40, "", stroke=LIME)),
    g("fade", 0.1, g("out", t_bob + 0.6, txt(126, 59, WRONG_OLD, 13, LW, code=True))),
    g("fade", t_copy + 0.2, move(t_copy + 0.2, -126, 0, txt(252, 59, WRONG_OLD, 13, LW, code=True))),
    g("fade", t_copy, txt(352, 92, "copied early", 13, MUT, "end")),
    g("up", t_old, rect(12, 110, 156, 56, P, 10, LW) + txt(90, 132, "old copy: v1", 14, LW, weight=600)
      + txt(90, 154, "writes name only", 13, MUT)),
    g("pop", t_bob, pill(20, 178, 140, 26, "Bob: now Robert", P, LW, LW, 13)),
    drawn("M90 110 V76 m-6 8 l6 -8 l6 8", t_bob + 0.3, LW, 3),
    g("fade", t_bob + 0.9, txt(126, 59, WRONG_NEW, 13, LW, code=True, weight=600)),
    g("fade", t_only + 0.6, rect(196, 40, 112, 28, "none", 6, CORAL, 3)),
    g("up", t_later, rect(192, 110, 156, 56, P, 10, LIME) + txt(270, 132, "new code", 14, LIME, weight=600)
      + txt(270, 154, "reads full_name", 13, MUT)),
    drawn("M252 110 V76 m-6 8 l6 -8 l6 8", t_later + 0.6, CORAL, 3),
    g("pop", t_show, pill(200, 178, 140, 30, "shows: " + WRONG_OLD, CORAL, CORAL, INK, 14)),
    g("up", t_rule, rect(12, 224, 336, 34, P, 9, LIME) + txt(180, 246, "write both everywhere, then backfill", 13, LW, weight=600)),
    cap("the order matters", t_rule + 0.7, y=284),
]
figs["EarlyBackfill"] = join(*parts)

# ---------- 16 a quiet canary ----------
t_need, t_ten, t_min, t_secs, t_load, t_give, t_sig = (
    T(16, "needs traffic", 0.8), T(16, "ten requests", 2.4), T(16, "thirteen minutes", 5.6), T(16, "eighty seconds", 7.6),
    T(16, "only under heavy", 9.6), T(16, "real traffic", 12.4), T(16, "signals users feel", 15.0))
MINUTES = round(NIGHT_SECS / 60)
parts = [
    g("fade", 0.1, txt(16, 30, f"day: {RATE} a second", 14, LW, "start", weight=600)),
    "".join(g("pop", 0.3 + 0.03 * i, circle(20 + i * 13.4, 48, 4.5, LIME)) for i in range(25)),
    g("fade", t_ten, txt(16, 106, f"night: {NIGHT} a second", 14, LW, "start", weight=600)),
    "".join(g("pop", t_ten + 0.2 + 0.15 * i, circle(20 + i * 134, 124, 4.5, MUT)) for i in range(3)),
    g("fade", t_need, txt(16, 164, "time until our check fires", 13, MUT, "start")),
    f'<rect class="grow" style="--d:{t_min:.2f}s" x="16" y="208" width="290" height="14" rx="2" fill="{CORAL}"/>',
    g("pop", t_min + 0.8, txt(312, 220, f"{MINUTES} min", 14, CORAL, "start", weight=600)),
    f'<rect class="grow" style="--d:{t_secs:.2f}s" x="16" y="180" width="{290 * SECS / NIGHT_SECS:.1f}" height="14" rx="2" fill="{LIME}"/>',
    g("pop", t_secs + 0.4, txt(16 + 290 * SECS / NIGHT_SECS + 12, 192, f"{SECS} s", 14, LIME, "start", weight=600)),
    g("fade", t_load, txt(344, 192, "load bugs can hide", 13, CORAL, "end")),
    g("up", t_sig - 0.4, pill(60, 236, 110, 26, "errors", P, LIME, LW, 13) + pill(190, 236, 110, 26, "latency", P, LIME, LW, 13)),
    cap("real traffic, enough time", t_give, y=288),
]
figs["QuietCanary"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
