"""Generate the ds-partial-failure short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-partial-failure/figures.py \
           src/components/shorts/figures/ds-partial-failure
Numbers come from sims/*.out. Animation timings come from the narration's word timings in
public/shorts/ds-partial-failure/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-partial-failure"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"


# ---------- numbers from the sims ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return found[0]


DIAL = read("dial")
RATES = {int(t): float(r) for t, r in re.findall(r"timeout (\d+) ms: gives up on ([\d.]+) in 100", DIAL)}
P999 = int(one(DIAL, r"p99\.9 (\d+) ms"))
BINS = [int(n) for n in one(DIAL, r"bins ([\d,]+)").split(",")]
assert set(RATES) == {100, 500, 2000}
STORIES = dict(re.findall(r"(.+): sender saw nothing, record saved (yes|no)", read("stories")))
assert len(STORIES) == 4
LOOK = read("lookup")
EARLY = int(one(LOOK, r"early lookups that found nothing: (\d+)"))
LANDED = int(one(LOOK, r"of those, landed anyway: (\d+)"))
WALK = re.findall(r"walk at (\d+) s: N2 says (null|pending|block(?: \d+)?), nonce (\d+)", LOOK)
assert [w[1].split()[0] for w in WALK] == ["null", "pending", "block"]
BLOCK = WALK[2][1].split()[1]
NONCE = int(WALK[0][2])

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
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


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def during(t_in, t_out, inner):
    """Shows from t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + fade(t + 0.25, new)


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


def grow(d, inner, dur=None):
    return g("grow", d, inner, f";animation-duration:{dur:g}s" if dur else "")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls=""):
    c = f' class="{cls}"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -13", color, w)


def box(x, y, w, h, name, state="ok", fs=15, sub=None):
    """A machine box, top left (x, y)."""
    fill, stroke, ink = {"ok": (P, LIME, LW), "dead": (CORAL, CORAL, INK), "off": (P, MID, MUT), "main": (LW, LW, G)}[state]
    out = rect(x, y, w, h, fill, 9, stroke)
    if sub:
        return out + bold(x + w / 2, y + h / 2 - 2, name, fs, ink) + txt(x + w / 2, y + h / 2 + 15, sub, 12, ink)
    return out + bold(x + w / 2, y + h / 2 + fs * 0.36, name, fs, ink)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def dot(x, y, fill=LW, r=8):
    """A message: a small envelope centred on (x, y)."""
    return rect(x - r - 2, y - r + 1, 2 * r + 4, 2 * r - 2, fill, 3) + path(f"M{x - r} {y - r + 3} L{x} {y + 2} L{x + r} {y - r + 3}", G, 1.6)


def send(t, x1, x2, y, fill=LW, dur=0.8, stop=None):
    """A message leaves x1 and travels to x2 along y. With stop=time it disappears then."""
    inner = move(t, t + 0.05, x1 - x2, 0, dot(x2, y, fill), dur)
    return g("out", stop, inner) if stop else inner


def spinner(x, y, r, color=LIME, w=4, track=MID):
    arc = (f'<g class="spin">{circle(x, y, r, "none")}'
           + path(f"M{x} {y - r} a{r} {r} 0 1 1 {-r} {r}", color, w) + "</g>")
    ring = circle(x, y, r, "none", track, w)
    return ring + arc


def caption(s, d, color=LIME, y=287, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


figs = {}

# ---------- 1. Cover ----------
p = []
p.append(rect(18, 40, 104, 188, WHITE, 16) + rect(52, 48, 36, 6, MUT, 3))
p.append(bold(70, 82, "Alice", 15, G) + txt(70, 100, "pays Bob", 13, G))
p.append(up(0.5, spinner(70, 142, 22, color=G, track=MUT)))
p.append(pop(1.6, rect(28, 182, 84, 32, CORAL, 8) + bold(70, 203, "timed out", 13, INK)))
p.append(up(0.3, box(268, 104, 74, 60, "node", "main")))
p.append(drawn("M130 134 H258", 0.6, MID, 3))
p.append(send(0.8, 140, 214, 134, LIME, 1.0))
p.append(pop(1.9, circle(194, 90, 24, CORAL) + bold(194, 100, "?", 28, INK)))
p.append(caption("No reply is not a no.", 2.2, y=262, fs=17))
figs["Cover"] = p

# ---------- 2. Alice waits ----------
t_send, t_pass, t_wait, t_screen, t_did = (
    T(2, "Alice sends", 0.3), T(2, "passes the signed", 2.4), T(2, "The wallet waits", 7.0),
    T(2, "Then the screen", 9.6), T(2, "Did the payment", 11.6))
p = []
p.append(rect(14, 14, 134, 248, WHITE, 18) + rect(63, 22, 36, 6, MUT, 3))
p.append(bold(81, 52, "Alice's wallet", 14, G))
p.append(up(t_send, rect(28, 66, 106, 34, LIME, 8) + bold(81, 88, "Send 1 ETH", 14, G) + txt(81, 118, "to Bob", 13, G)))
p.append(box(268, 108, 76, 58, "node", "main", 16))
p.append(txt(306, 186, "on the chain's", 12) + txt(306, 201, "network", 12))
p.append(drawn("M152 137 H264", t_pass - 0.4, MID, 3))
p.append(send(t_pass, 150, 244, 137, LIME, 1.3))
p.append(fade(t_pass + 0.1, txt(206, 122, "signed", 13, LW)))
p.append(during(t_wait, t_screen, spinner(81, 174, 24, color=G, track=MUT) + txt(81, 222, "waiting", 13, G)))
p.append(pop(t_screen + 0.2, rect(26, 150, 110, 62, CORAL, 10) + bold(81, 175, "request", 14, INK) + bold(81, 196, "timed out", 14, INK)))
p.append(pop(t_did, circle(208, 60, 28, CORAL) + bold(208, 72, "?", 34, INK)))
p.append(fade(t_did + 0.4, txt(258, 58, "did it", 15, LW, "start", 600) + txt(258, 78, "go?", 15, LW, "start", 600)))
p.append(caption("Her screen cannot say.", t_did + 0.9, CORAL))
figs["AliceWaits"] = p

# ---------- 4. One request, four stories ----------
t_save, t_lost, t_slow, t_crash, t_does, t_reply = (
    T(4, "Now server one", 3.6), T(4, "may get lost", 6.6), T(4, "may be slow", 8.6), T(4, "may crash before", 9.8),
    T(4, "does the work", 11.8), T(4, "reply gets lost", 13.2))
ROWS = [8, 74, 140, 206]
p = []
for i, y in enumerate(ROWS):
    p.append(rect(6, y, 348, 60, P, 10, MID))
    p.append(box(14, y + 12, 52, 36, "S1", "ok", 14))
    p.append(box(294, y + 12, 52, 36, "S2", "ok", 14))
    p.append(line(72, y + 30, 288, y + 30, MID, 2, True))
p.append(fade(t_save, txt(180, 286, "server one: save this record", 14, LW, weight=600)))
# lost on the way
y = ROWS[0]
p.append(send(t_lost - 0.5, 80, 174, y + 30, LW, 0.8, stop=t_lost + 0.45))
p.append(pop(t_lost + 0.45, cross(174, y + 30, 9)))
p.append(fade(t_lost, txt(180, y + 17, "request lost", 13, CORAL, weight=600)))
# slow
y = ROWS[1]
p.append(send(t_slow - 0.6, 80, 274, y + 30, LW, 0.8, stop=t_slow + 0.3))
p.append(pop(t_slow + 0.3, rect(294, y + 12, 52, 36, LW, 9) + bold(320, y + 35, "...", 18, G)))
p.append(fade(t_slow, txt(180, y + 17, "server two is slow", 13, LW, weight=600)))
# crash before acting
y = ROWS[2]
p.append(send(t_crash - 0.6, 80, 274, y + 30, LW, 0.8, stop=t_crash + 0.3))
p.append(pop(t_crash + 0.35, box(294, y + 12, 52, 36, "S2", "dead", 14) + cross(342, y + 14, 6, INK, 3)))
p.append(fade(t_crash, txt(180, y + 17, "crashes before the work", 13, CORAL, weight=600)))
# acted, reply lost
y = ROWS[3]
p.append(send(t_does - 0.6, 80, 274, y + 30, LW, 0.8, stop=t_does + 0.3))
p.append(pop(t_does + 0.35, rect(294, y + 12, 52, 36, LIME, 9) + tick(320, y + 30, G)))
p.append(during(t_does, t_reply, txt(180, y + 17, "record saved", 13, LIME, weight=600)))
p.append(send(t_reply - 0.5, 274, 176, y + 30, LIME, 0.8, stop=t_reply + 0.45))
p.append(pop(t_reply + 0.45, cross(176, y + 30, 9)))
p.append(fade(t_reply + 0.3, txt(180, y + 17, "saved, reply lost", 13, CORAL, weight=600)))
figs["FourStories"] = p

# ---------- 5. From here they look the same ----------
t_look, t_sees, t_nothing, t_two, t_other, t_which, t_unknown = (
    T(5, "cannot look inside", 0.4), T(5, "only sees what", 2.6), T(5, "nothing arrives", 4.0), T(5, "In two stories", 5.6),
    T(5, "In the other two", 7.4), T(5, "Silence cannot", 9.0), T(5, "call that result", 11.0))
p = []
p.append(box(14, 26, 76, 52, "S1", "ok", 18))
p.append(box(270, 26, 76, 52, "S2", "ok", 18))
p.append(up(t_look, rect(244, 14, 108, 76, MID, 8, MUT, 2) + bold(298, 48, "S2's side", 13, MUT) + txt(298, 70, "hidden", 13, MUT)))
p.append(fade(t_sees, txt(167, 30, "what S1 receives", 13)))
p.append(fade(t_sees, rect(102, 40, 130, 38, P, 8, MID, 2, True)))
p.append(pop(t_nothing, bold(167, 65, "nothing", 16, CORAL)))


def story(x, y, name, saved, t):
    base = rect(x, y, 168, 48, P, 10, MID) + bold(x + 84, y + 20, name, 13, LW) + txt(x + 84, y + 39, "?", 13)
    col = LIME if saved else CORAL
    lit = (rect(x, y, 168, 48, col, 10) + bold(x + 84, y + 20, name, 13, G if saved else INK)
           + bold(x + 84, y + 39, "record saved" if saved else "never saved", 13, G if saved else INK))
    return fade(0.3, base) + pop(t, lit)


assert [STORIES[k] for k in ("request lost", "server slow", "crashed before acting", "reply lost")] == ["no", "yes", "no", "yes"]
p.append(story(8, 104, "server slow", True, t_two))
p.append(story(184, 104, "reply lost", True, t_two + 0.35))
p.append(story(8, 160, "request lost", False, t_other))
p.append(story(184, 160, "server crashed", False, t_other + 0.35))
p.append(pop(t_unknown, rect(92, 218, 176, 40, CORAL, 10) + bold(180, 245, "UNKNOWN", 20, INK)))
p.append(caption("Silence does not say which.", t_which))
figs["SameSilence"] = p

# ---------- 6. The timer dial ----------
t_is, t_100, t_half, t_two_s, t_dead = (
    T(6, "how long you wait", 0.4), T(6, "one hundred milliseconds", 3.0), T(6, "Half a second", 7.4),
    T(6, "Two seconds", 9.0), T(6, "But then a dead", 11.6))
p = []
p.append(line(40, 34, 320, 34, MID, 8))
p.append(txt(40, 17, "short", 13, CORAL, "start", 600) + txt(320, 17, "long", 13, CORAL, "end", 600))
p.append(txt(180, 17, "timeout", 13, LW, weight=600))
XS = {100: 62, 500: 196, 2000: 298}
knob = circle(XS[2000], 34, 12, LIME, G, 3)
knob = g("move", t_two_s, g("move", t_half, knob, f";--dx:{XS[100] - XS[500]}px;--dy:0px"), f";--dx:{XS[500] - XS[2000]}px;--dy:0px")
p.append(fade(t_is, knob))
p.append(txt(98, 66, "healthy calls", 12) + txt(98, 80, "given up", 12) + txt(284, 66, "waiting on a", 12) + txt(284, 80, "dead server", 12))


def dial_row(y, ms, label, shown, t):
    frac = RATES[ms] / RATES[100]
    bad = max(120 * frac, 3)
    wait = 120 * ms / 2000
    out = fade(t, bold(180, y + 22, label, 14, LW))
    out += grow(t + 0.1, rect(20, y + 30, bad, 14, CORAL, 3), 0.7)
    out += fade(t + 0.2, bold(20, y + 22, shown, 14, CORAL, "start"))
    out += grow(t + 0.4, rect(220, y + 30, max(wait, 3), 14, LIME if ms < 2000 else CORAL, 3), 0.7)
    return out


assert 39 <= RATES[100] <= 41 and 1.5 < RATES[500] < 2.5 and RATES[2000] < 0.1
p.append(dial_row(88, 100, "100 ms", f"{round(RATES[100])} in 100", t_100))
p.append(dial_row(140, 500, "500 ms", f"{round(RATES[500])} in 100", t_half))
p.append(dial_row(192, 2000, "2 s", "under 1 in 1000", t_two_s))
p.append(fade(t_dead, rect(214, 218, 138, 32, "none", 8, CORAL, 3)))
p.append(txt(180, 264, "toy model, made-up delays", 12))
p.append(caption("Both ends cost something.", t_dead + 0.8))
figs["TimerDial"] = p

# ---------- 7. Pick how often to be wrong ----------
t_pick, t_thou, t_sets, t_point, t_internet, t_limit = (
    T(7, "picks an acceptable", 2.8), T(7, "such as one", 5.2), T(7, "sets the wait", 6.8), T(7, "one point six", 9.6),
    T(7, "public internet", 11.8), T(7, "no limit on delay", 14.2))
X0, W, TOP = 18, 324, 62
BASE = 210
peak = max(BINS)
p = []
p.append(txt(X0, 24, "how long healthy replies take", 13, LW, "start", 600))
p.append(txt(X0, 42, "toy model", 12, MUT, "start"))
for i, n in enumerate(BINS):
    h = max((n / peak) ** 0.5 * (BASE - TOP), 2)
    x = X0 + i * W / len(BINS)
    p.append(g("fade", 0.2 + i * 0.03, rect(x, BASE - h, W / len(BINS) - 2, h, LW, 1)))
p.append(line(X0, BASE + 2, X0 + W, BASE + 2, MID, 2))
for ms, label in ((0, "0"), (1000, "1 s"), (2000, "2 s")):
    x = X0 + W * ms / 2000
    p.append(txt(x, BASE + 18, label, 12, MUT, "start" if ms == 0 else "end" if ms == 2000 else "middle"))
cut = X0 + W * P999 / 2000
p.append(pop(t_thou, pill(186, 32, 166, 28, "give up: 1 in 1000", P, CORAL, LW, 13)))
p.append(drawn(f"M{cut:g} 70 V{BASE}", t_sets, CORAL, 3))
p.append(fade(t_sets + 0.2, rect(cut, 150, X0 + W - cut, BASE - 150, CORAL, 4).replace('fill="%s"' % CORAL, 'fill="%s" fill-opacity="0.25"' % CORAL)))
p.append(pop(t_point, pill(cut - 36, 68, 72, 30, f"{P999 / 1000:.1f} s", CORAL, CORAL, INK, 15)))
p.append(fade(t_internet, drawn(f"M{cut + 4:g} 122 H{cut + 44:g} m-8 -7 l8 7 l-8 7", t_internet, LIME, 3)
              + txt(cut + 34, 112, "add room", 12, LIME, weight=600)))
p.append(fade(t_limit, txt(180, 254, "no promised limit on delay", 14, CORAL, weight=600)))
p.append(caption("A better guess, still a guess.", t_limit + 0.8))
figs["PickRate"] = p

# ---------- 8. Giving up does not stop it ----------
t_fire, t_only, t_warns, t_still, t_go, t_sd = (
    T(8, "timer fires", 0.8), T(8, "only your waiting", 2.2), T(8, "Amazon warns", 4.2), T(8, "may still be working", 7.0),
    T(8, "In Go", 9.0), T(8, "System Design short", 13.0))
p = []
p.append(box(8, 44, 66, 46, "S1", "ok", 16))
p.append(box(8, 150, 66, 46, "S2", "ok", 16))
p.append(txt(41, 108, "caller", 12) + txt(41, 214, "server", 12))
TX = 208  # where the timer fires
p.append(drawn(f"M88 67 H{TX}", 0.4, LW, 8))
p.append(line(TX, 30, TX, 212, CORAL, 2, True))
p.append(txt(TX, 22, "timeout", 13, CORAL, weight=600))
p.append(move(0.4, 0.6, 0, -106, dot(96, 173, LW), 0.8))
p.append(fade(0.6, txt(108, 126, "request", 12, LW, "start")))
p.append(pop(t_fire, pill(TX + 8, 52, 116, 30, "stops waiting", CORAL, CORAL, INK, 13)))
p.append(fade(t_only, txt(TX + 66, 104, "only S1 stops", 13, LW)))
p.append(grow(1.4, rect(114, 165, 160, 16, LIME, 6), max(t_still - 0.8, 3.0)))
p.append(fade(1.0, txt(160, 201, "S2 is working", 13, LIME, weight=600)))
p.append(pop(t_still + 0.6, rect(282, 152, 70, 42, LIME, 9) + tick(304, 173, G) + bold(332, 178, "done", 13, G)))
p.append(fade(t_warns, txt(180, 236, "a timeout is not \"nothing happened\"", 14, CORAL, weight=600)))
p.append(pop(t_go, pill(224, 118, 120, 28, "Go: deadline", P, LW, LW, 13)))
p.append(caption("Your waiting ends. Theirs may not.", t_sd))
figs["StillWorking"] = p


# ---------- 9. Two generals and lossy runners ----------
def general(x, name):
    return (circle(x, 168, 34, LW) + bold(x, 164, "general", 13, G) + bold(x, 184, name, 16, G)
            + path(f"M{x} 134 V100", LW, 3) + path(f"M{x} 100 l26 9 l-26 10 Z", LIME, 3))


t_must, t_link, t_lost, t_one, t_did1, t_two, t_did2 = (
    T(9, "march together", 1.6), T(9, "only link", 6.0), T(9, "may get lost", 7.6), T(9, "march at dawn", 9.8),
    T(9, "Did it arrive", 11.2), T(9, "agreed", 13.6), T(9, "Did that arrive", 14.6))
p = []
p.append(general(46, "1") + general(314, "2"))
p.append(up(t_must, path("M140 70 Q180 6 220 70 Z", LW, 2) + bold(180, 62, "the hill", 13, LW) + bold(180, 90, "march together", 13, LIME)))
p.append(drawn("M86 156 H274", t_link - 0.2, MID, 3) + drawn("M86 196 H274", t_link, MID, 3))
p.append(fade(t_link, txt(180, 222, "runners", 13)))
p.append(g("out", t_lost + 1.2, send(t_lost - 0.4, 94, 180, 196, MUT, 0.8)))
p.append(during(t_lost + 0.5, t_two - 0.5, cross(180, 196, 10)))
p.append(send(t_one - 0.3, 96, 262, 156, LW, 1.2))
p.append(fade(t_one - 0.2, txt(180, 140, "march at dawn", 13, LW, weight=600)))
p.append(pop(t_did1, circle(46, 62, 18, CORAL) + bold(46, 70, "?", 22, INK)))
p.append(send(t_two - 0.3, 264, 98, 196, LIME, 1.0))
p.append(fade(t_two - 0.2, txt(180, 185, "agreed", 14, LIME, weight=600)))
p.append(pop(t_did2, circle(314, 62, 18, CORAL) + bold(314, 70, "?", 22, INK)))
p.append(caption("Each reply needs a reply.", t_did2 + 0.8))
figs["Runners"] = p

# ---------- 10. The last message ----------
t_add, t_who, t_same, t_gray, t_net = (
    T(10, "Add more replies", 0.4), T(10, "Whoever sends", 2.2), T(10, "Lost or delivered", 4.8), T(10, "Gray shows", 7.6),
    T(10, "A network is", 11.4))
p = []
p.append(bold(34, 22, "one", 14, LW) + bold(160, 22, "two", 14, LW))
p.append(line(34, 30, 34, 214, MID, 3) + line(160, 30, 160, 214, MID, 3))
ys = [52, 86, 120, 154]
for i, y in enumerate(ys):
    a, b = (34, 160) if i % 2 == 0 else (160, 34)
    t = t_add + 0.45 * i
    arrow = drawn(f"M{a} {y} L{b} {y + 22}", t, LW, 3) + fade(t + 0.4, circle(b, y + 22, 4, LW))
    if i == 3:
        arrow = g("out", t_same, arrow)
    p.append(arrow)
    p.append(fade(t + 0.2, txt(97, y + 2, str(i + 1), 13)))
a, b, y = 160, 34, ys[3]
p.append(fade(t_same + 0.3, path(f"M{a} {y} L{(a + b) / 2} {y + 11}", CORAL, 3, True) + cross(92, y + 13, 8)))
p.append(during(t_who, t_same, circle(160, ys[3], 8, "none", CORAL, 3)))
p.append(txt(264, 36, "general two sees", 13, LW, weight=600))
p.append(up(t_same - 0.4, rect(184, 48, 168, 64, P, 10, LIME) + txt(268, 68, "if number 4 arrives", 12, LIME)
            + bold(268, 94, "\"I sent 4.\"", 15, LW)))
p.append(up(t_same + 0.4, rect(184, 122, 168, 64, P, 10, CORAL) + txt(268, 142, "if number 4 is lost", 12, CORAL)
            + bold(268, 168, "\"I sent 4.\"", 15, LW)))
p.append(pop(t_same + 1.2, pill(226, 196, 84, 30, "same view", LW, LW, G, 13)))
p.append(fade(t_gray, rect(8, 232, 344, 28, P, 8, CORAL) + bold(180, 251, "no fixed number of messages is enough", 14, LW)))
p.append(caption("A network loses runners too.", t_net))
figs["LastRunner"] = p

# ---------- 11. Alice's four stories ----------
t_never, t_slow, t_got, t_block, t_all = (
    T(11, "never got it", 1.2), T(11, "is slow", 3.0), T(11, "passing it", 5.6), T(11, "already in a block", 8.0),
    T(11, "All four show", 11.0))
RY = [34, 92, 150, 208]
p = []
p.append(txt(34, 18, "Alice", 13, LW, weight=600) + txt(168, 18, "node one", 13, LW, weight=600) + txt(318, 18, "block", 13, LW, weight=600))
for y in RY:
    p.append(rect(6, y, 348, 52, P, 10, MID))
    p.append(spinner(34, y + 26, 13, color=LIME, w=3.5))
    p.append(box(142, y + 9, 52, 34, "N1", "ok", 14))
    p.append(line(56, y + 26, 138, y + 26, MID, 2, True))
    p.append(rect(298, y + 9, 40, 34, "none", 6, MID, 2, True))
# never got it
y = RY[0]
p.append(send(t_never - 0.6, 60, 98, y + 26, LW, 0.6, stop=t_never + 0.15))
p.append(pop(t_never + 0.15, cross(98, y + 26, 9)))
p.append(fade(t_never, txt(246, y + 31, "never got it", 13, CORAL, weight=600)))
# slow
y = RY[1]
p.append(send(t_slow - 0.8, 60, 126, y + 26, LW, 0.8, stop=t_slow + 0.2))
p.append(pop(t_slow + 0.2, rect(142, y + 9, 52, 34, LW, 9) + dot(168, y + 24, LIME) + bold(168, y + 41, "...", 13, G)))
p.append(fade(t_slow, txt(246, y + 31, "still holds it", 13, LW, weight=600)))
# passing it on
y = RY[2]
p.append(send(t_got - 0.9, 60, 126, y + 26, LW, 0.8, stop=t_got + 0.1))
p.append(pop(t_got + 0.1, rect(142, y + 9, 52, 34, LIME, 9) + bold(168, y + 31, "N1", 14, G)))
for dy in (-13, 13):
    p.append(move(t_got + 0.2, t_got + 0.3, -52, -dy, dot(246, y + 26 + dy, LIME, 7), 0.9))
p.append(fade(t_got + 0.6, txt(246, y + 31, "gossip", 13, LIME, weight=600)))
# in a block
y = RY[3]
p.append(send(t_block - 0.9, 60, 126, y + 26, LW, 0.7, stop=t_block - 0.1))
p.append(send(t_block - 0.1, 200, 318, y + 26, LIME, 0.8, stop=t_block + 0.8))
p.append(pop(t_block + 0.8, rect(298, y + 9, 40, 34, LIME, 6) + tick(318, y + 26, G)))
p.append(send(t_block + 1.2, 140, 98, y + 26, LIME, 0.6, stop=t_block + 1.85))
p.append(pop(t_block + 1.85, cross(98, y + 26, 9)))
p.append(fade(t_block + 1.4, txt(246, y + 31, "reply lost", 13, CORAL, weight=600)))
for y in RY:
    p.append(fade(t_all, circle(34, y + 26, 20, "none", CORAL, 3)))
p.append(caption("Four stories, one spinner.", t_all + 0.5, y=282))
figs["FourChain"] = p

# ---------- 12. Guessing hurts both ways ----------
t_fail, t_fresh, t_twice, t_worked, t_never, t_waits, t_find, t_no = (
    T(12, "Guess it failed", 0.3), T(12, "fresh payment", 1.8), T(12, "paid twice", 3.6), T(12, "Guess it worked", 4.6),
    T(12, "never arrived", 6.4), T(12, "Bob waits", 7.4), T(12, "Find out", 10.2), T(12, "A timeout is not", 14.0))


def coin(x, y, fill=LIME):
    return circle(x, y, 17, fill) + bold(x, y + 5, "1", 15, G if fill == LIME else INK)


p = []
p.append(up(t_fail, rect(8, 8, 168, 34, P, 9, CORAL) + bold(92, 30, "guess: it failed", 14, LW)))
p.append(up(t_worked, rect(184, 8, 168, 34, P, 9, CORAL) + bold(268, 30, "guess: it worked", 14, LW)))
p.append(up(t_fresh, rect(16, 52, 152, 30, LW, 8) + bold(92, 72, "pay a second time", 13, G)))
p.append(fade(t_fail, rect(16, 118, 152, 84, P, 10, LIME) + txt(92, 137, "Bob receives", 12)))
p.append(pop(t_fresh - 0.6, coin(62, 170)))
p.append(pop(t_twice, coin(122, 170, CORAL)))
p.append(fade(t_twice + 0.3, txt(92, 222, "paid twice", 15, CORAL, weight=600)))
p.append(up(t_never, rect(192, 52, 152, 30, LW, 8) + bold(268, 72, "it never arrived", 13, G)))
p.append(fade(t_worked, rect(192, 118, 152, 84, P, 10, LIME) + txt(268, 137, "Bob receives", 12)))
p.append(pop(t_waits, bold(268, 178, "nothing", 18, CORAL)))
p.append(fade(t_waits + 0.3, txt(268, 222, "Bob waits", 15, CORAL, weight=600)))
p.append(pop(t_find, rect(80, 236, 200, 30, LIME, 8) + bold(180, 256, "do not guess: find out", 14, G)))
p.append(caption("A timeout is not a no.", t_no))
figs["TwoGuesses"] = p

# ---------- 13. Ask another node by hash ----------
t_hash, t_knows, t_asks, t_three, t_blk, t_pool, t_none = (
    T(13, "has a hash", 0.4), T(13, "knows it before", 4.6), T(13, "asks node two", 6.8), T(13, "one of three", 9.6),
    T(13, "In this block", 10.6), T(13, "Still waiting", 11.8), T(13, "nothing at all", 13.6))
p = []
p.append(up(t_hash, rect(8, 16, 118, 52, LW, 10) + bold(67, 38, "signed", 13, G) + bold(67, 56, "transaction", 13, G)))
p.append(drawn("M132 42 H176 m-8 -7 l8 7 l-8 7", t_hash + 0.5, LIME, 3))
p.append(pop(t_hash + 0.9, pill(184, 25, 70, 34, "hash", LIME, LIME, G, 15)))
p.append(fade(t_knows, txt(308, 40, "known before", 12, LIME, weight=600) + txt(308, 56, "any reply", 12, LIME, weight=600)))
p.append(up(t_asks - 0.6, box(8, 88, 96, 46, "Alice's wallet", "main", 13)))
p.append(up(t_asks - 0.6, box(268, 88, 84, 46, "node two", "ok", 14)))
p.append(drawn("M110 111 H260 m-8 -7 l8 7 l-8 7", t_asks, LW, 3))
p.append(fade(t_asks + 0.3, txt(184, 100, "this hash?", 14, LW, weight=600)))
p.append(fade(t_three, txt(180, 156, "one of three answers", 13)))
for i, (t, big, small, fill, ink) in enumerate((
        (t_blk, "in a block", "it got through", LIME, G),
        (t_pool, "pending", "waiting in the pool", LW, G),
        (t_none, "nothing", "not seen here", CORAL, INK))):
    x = 8 + 116 * i
    p.append(up(t, rect(x, 168, 112, 76, fill, 10) + bold(x + 56, 200, big, 16, ink) + txt(x + 56, 224, small, 12, ink)))
p.append(caption("Ask what happened, by name.", t_none + 0.9, y=280))
figs["AskHash"] = p

# ---------- 14. The nonce ----------
t_count, t_seven, t_eight, t_used, t_check, t_still = (
    T(14, "counter", 1.6), T(14, "number seven", 3.6), T(14, "now at eight", 6.8), T(14, "has been used", 8.0),
    T(14, "Check the hash", 9.6), T(14, "Still at seven", 12.0))
NX = [40, 104, 168, 232, 296]
p = []
p.append(txt(180, 20, "Alice's account: one number per transaction", 13, LW, weight=600))
for i, n in enumerate(range(NONCE - 2, NONCE + 3)):
    used = n < NONCE
    p.append(up(0.3 + 0.1 * i, rect(NX[i] - 26, 34, 52, 48, MID if used else P, 9, MID if used else LW)
                + bold(NX[i], 64, n, 18, MUT if used else LW)))
p.append(pop(t_seven, rect(NX[2] - 26, 34, 52, 48, "none", 9, LIME, 4)))
p.append(fade(t_seven, txt(NX[2], 100, "her payment", 12, LIME, weight=600)))
ptr8 = path(f"M{NX[3]} 134 V88 m-8 9 l8 -9 l8 9", LIME, 4) + pill(NX[3] - 48, 136, 96, 30, f"next: {NONCE + 1}", LIME, LIME, G, 14)
old = path(f"M{NX[2]} 134 V108 m-8 9 l8 -9 l8 9", LW, 4) + pill(NX[2] - 48, 136, 96, 30, f"next: {NONCE}", LW, LW, G, 14)
p.append(during(t_seven + 0.4, t_eight, old))
p.append(fade(t_eight + 0.2, ptr8))
p.append(pop(t_used, rect(NX[2] - 26, 34, 52, 48, LIME, 9) + bold(NX[2], 64, NONCE, 18, G)))
p.append(fade(t_check, rect(8, 180, 344, 34, P, 8, LIME) + bold(180, 202, f"{NONCE} was used. Ask by hash: was it this payment?", 13, LW)))
p.append(up(t_still, rect(8, 224, 344, 40, P, 8, CORAL) + bold(180, 249, f"still at {NONCE}: this node has not seen it run", 13, LW)))
p.append(caption("A counter is a second witness.", t_still + 1.2))
figs["UsedNumber"] = p

# ---------- 15. The walk ----------
t_slow, t_q1, t_notyet, t_again, t_pend, t_more, t_blk, t_stop, t_final = (
    T(15, "Node one is slow", 0.3), T(15, "asks node two", 2.0), T(15, "has not reached", 3.8), T(15, "asks again", 6.0),
    T(15, "it is waiting", 7.6), T(15, "once more", 8.8), T(15, "in block", 10.0), T(15, "spinner can stop", 12.0),
    T(15, "final takes longer", 13.4))
p = []
p.append(rect(6, 8, 96, 190, WHITE, 14) + bold(54, 34, "Alice", 15, G))
p.append(g("out", t_stop, spinner(54, 92, 22, color=G, track=MUT) + txt(54, 136, "waiting", 13, G)))
p.append(pop(t_stop + 0.3, circle(54, 92, 24, LIME) + tick(54, 92, G, 4) + bold(54, 138, "in block", 13, G)
             + bold(54, 156, BLOCK, 15, G)))
p.append(up(t_slow, box(132, 10, 88, 46, "node one", "off", 14, "slow")))
p.append(box(262, 104, 90, 52, "node two", "ok", 14))
p.append(fade(t_slow, path("M178 62 L280 100", MID, 2, True)))
p.append(during(t_slow, t_again - 0.2, dot(236, 34, LIME, 11)))
p.append(fade(t_again - 0.2, g("out", t_blk - 0.2, g("move", t_again, dot(286, 84, LIME, 11), ";--dx:-50px;--dy:-50px;animation-duration:1.2s"))))
# queries
for i, t in enumerate((t_q1, t_again, t_more)):
    p.append(during(t, t + 1.0, send(t, 108, 250, 130, LW, 0.8)))
p.append(line(108, 130, 256, 130, MID, 2, True))
p.append(during(t_q1 + 1.0, t_pend, rect(108, 146, 148, 32, CORAL, 8) + bold(182, 167, "1: nothing", 14, INK)))
p.append(during(t_pend + 0.3, t_blk, rect(108, 146, 148, 32, LW, 8) + bold(182, 167, "2: pending", 14, G)))
p.append(fade(t_blk + 0.3, rect(108, 146, 148, 32, LIME, 8) + bold(182, 167, f"3: block {BLOCK}", 14, G)))
p.append(during(t_notyet, t_again, txt(182, 118, "not there yet", 12, CORAL, weight=600)))
p.append(pop(t_blk + 0.2, rect(276, 188, 62, 46, LIME, 8) + bold(307, 216, BLOCK, 15, G)))
p.append(fade(t_blk + 0.2, txt(307, 250, "block", 12)))
p.append(drawn("M307 160 V182", t_blk, LIME, 3))
p.append(fade(t_final, rect(8, 214, 222, 40, P, 9, LW) + bold(119, 239, "final still takes longer", 13, LW)))
p.append(caption("Keep asking until you know.", t_final + 1.0, y=282))
figs["WalkAsks"] = p

# ---------- 16. Nothing found is not a no ----------
t_empty, t_seen, t_way, t_other, t_toy, t_again, t_more = (
    T(16, "empty answer", 0.3), T(16, "has not seen", 1.8), T(16, "still be on its way", 3.8), T(16, "held by another", 5.4),
    T(16, "In our toy model", 7.0), T(16, "Ask again", 11.0), T(16, "more than one", 12.0))
p = []
p.append(box(8, 16, 88, 46, "Alice", "main", 15))
p.append(box(132, 16, 96, 46, "node two", "ok", 14))
p.append(box(264, 16, 88, 46, "node one", "ok", 14))
p.append(pop(t_empty, pill(128, 74, 104, 32, "nothing", CORAL, CORAL, INK, 15)))
p.append(pop(t_seen, rect(8, 116, 344, 32, P, 8, LW) + bold(180, 137, "means: I have not seen it", 14, LW)))
p.append(during(t_way, t_way + 2.0, move(t_way, t_way + 0.1, -28, 0, dot(124, 39, LIME, 9), 1.6)))
p.append(up(t_way, pill(8, 156, 168, 28, "still on its way?", P, LIME, LW, 13)))
p.append(pop(t_other, dot(340, 18, LIME, 9)))
p.append(up(t_other, pill(184, 156, 168, 28, "held by another node?", P, LIME, LW, 13)))
p.append(up(t_toy, txt(180, 204, "toy model: early \"nothing\" answers", 13, LW, weight=600)))
p.append(fade(t_toy + 0.3, rect(20, 212, 320, 22, MID, 6)))
w = 320 * LANDED / EARLY
p.append(grow(t_toy + 0.8, rect(20, 212, w, 22, LIME, 6), 0.9))
p.append(fade(t_toy + 1.2, bold(20 + w / 2, 228, f"{LANDED} landed", 13, G) + bold(20 + w + (320 - w) / 2, 228, f"{EARLY - LANDED} did not", 13, LW)))
p.append(up(t_again, pill(20, 242, 148, 30, "ask again", P, LIME, LW, 14)))
p.append(up(t_more, pill(192, 242, 148, 30, "ask other nodes", P, LIME, LW, 14)))
p.append(caption("Only a yes shows it got through.", t_more + 1.0, y=290))
figs["EmptyAnswer"] = p

os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    body = "\n".join(parts)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
