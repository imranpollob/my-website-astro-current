"""Generate the ds-quorums short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-quorums/figures.py \
           src/components/shorts/figures/ds-quorums
Server walks come from sims/story.py, the grid from sims/overlap.py, and the toy rates from
sims/receipts.out and sims/balance.out. Animation timings come from the narration's word timings
in public/shorts/ds-quorums/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import overlap  # noqa: E402
    import story  # noqa: E402
from _lag import BUG, CREDIT_HEIGHTS, PAYMENT_BLOCK, WAIT_HEIGHTS  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-quorums"
G, P, MID, LW, LIME, CORAL, INK, MUT = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                        "#2a0a05", "#c4d8cc")


# ---------- numbers from the sims ----------
def read_out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return found[0]


RC = read_out("receipts")
ONE_FALSE = int(one(RC, r"trust one node: false not-found per 100: (\d+)"))
PLAIN_FALSE = int(one(RC, r"plain two of three: false not-found per 100: (\d+)"))
RULE_FALSE = int(one(RC, r"height rule: false not-found per 100: (\d+)"))
RULE_WAIT = int(one(RC, r"height rule: wait and ask again per 100: (\d+)"))
assert (PLAIN_FALSE, RULE_FALSE, RULE_WAIT) == (16, 0, 16)
BAL = {}
for name, r, w, n in re.findall(r"(one node|two of three): right (\d+) wrong (\d+) no answer (\d+)", read_out("balance")):
    BAL[name] = (int(r), int(w), int(n))
assert BAL["one node"][1:] == (1, 25) and BAL["two of three"][1:] == (0, 17)

ANSWERS, NEWEST, STALE, _ = story.quorum_walk()
assert STALE == ["S4", "S5"] and NEWEST[0] == 2
N5 = 5
PAIRS = overlap.groups(overlap.servers(N5), 2)
PAIRS = sorted(sorted(int(s[1]) for s in p) for p in PAIRS)
MISSING = [p for p in PAIRS if not set(p) & {1, 2}]
assert len(PAIRS) == 10 and len(MISSING) == 3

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
    return g("out", t, old) + fade(t + 0.3, new)


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x1, y1, x2, y2, color):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    bx, by = x2 - 9 * ux, y2 - 9 * uy
    return f'<path d="M{x2:.1f} {y2:.1f} L{bx - 5 * uy:.1f} {by + 5 * ux:.1f} L{bx + 5 * uy:.1f} {by - 5 * ux:.1f} Z" fill="{color}"/>'


def arrow(x1, y1, x2, y2, delay, color=LW):
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", delay, color) + fade(delay + 0.45, head(x1, y1, x2, y2, color))


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def caption(s, d, color=LIME, y=289, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def packet(x1, y1, x2, y2, t, label, fill=LIME, ink=G, w=28, dur=0.7, leave=True):
    """A message that travels from (x1, y1) to (x2, y2) starting at t, and is gone on arrival."""
    body = rect(x2 - w / 2, y2 - 11, w, 22, fill, 6) + bold(x2, y2 + 4.5, label, 13, ink)
    moving = move(t, t + 0.05, x1 - x2, y1 - y2, body, dur)
    return g("out", t + dur + 0.1, moving) if leave else moving


# ---------- the five copies, in the same places on every card ----------
SX = (40, 110, 180, 250, 320)
SW = 58


def server(i, y, value=None, state="ok", xs=SX, w=SW, h=56):
    """A replica box: name on top, stored version below. i counts from 0."""
    fill, stroke, ink = {"ok": (P, MID, LW), "new": (LIME, LIME, G), "down": (G, CORAL, CORAL),
                         "stale": (P, CORAL, CORAL), "stand": (G, LIME, LW)}[state]
    out = rect(xs[i] - w / 2, y, w, h, fill, 9, stroke, 2, state in ("down", "stand"))
    out += bold(xs[i], y + 22, f"S{i + 1}", 16, ink)
    if value:
        out += bold(xs[i], y + 44, value, 14, ink)
    return out


def bracket(x1, x2, y, color, down=False):
    d = -8 if down else 8
    return path(f"M{x1:g} {y + d:g} V{y:g} H{x2:g} V{y + d:g}", color, 2.5)


figs = {}

# ---------- 1. Cover ----------
p = [pill(104, 8, 80, 30, "write", stroke=LIME)]
for i in range(3):
    p.append(arrow(144, 40, SX[i], 90, 0.3 + 0.15 * i, LIME))
for i in range(5):
    if i < 3:
        p.append(server(i, 96, "v1") + fade(1.0 + 0.15 * i, server(i, 96, "v2", "new")))
    else:
        p.append(server(i, 96, "v1"))
p.append(pill(176, 206, 80, 30, "read", stroke=LW))
for i in (2, 3, 4):
    p.append(arrow(216, 204, SX[i], 160, 1.6 + 0.15 * (i - 2), LW))
p.append(pop(2.4, circle(SX[2], 124, 38, "none", LW, 4)))
p.append(caption("write 3 + read 3 is more than 5", 2.8, y=274, fs=15))
figs["Cover"] = p

# ---------- 2. Two nodes, two answers ----------
t_ask = T(2, "asks a node", 1.0)
t_nf = T(2, "says not found", 3.5)
t_two = T(2, "a second node", 5.5)
t_ok = T(2, "says success", 7.0)
t_q = T(2, "Which one", 8.5)
p = [pill(26, 14, 108, 40, "node A", stroke=LW, fs=15), pill(226, 14, 108, 40, "node B", stroke=LW, fs=15),
     pill(110, 216, 140, 40, "deposit service", stroke=LIME, fs=14)]
p.append(arrow(140, 212, 82, 60, t_ask, MUT))
p.append(packet(150, 214, 92, 76, t_ask, "?", LW, G))
p.append(packet(92, 76, 140, 196, t_nf, "no", CORAL, INK, 34))
p.append(pop(t_nf + 0.8, pill(16, 96, 112, 30, "\"not found\"", CORAL, CORAL, INK)))
p.append(arrow(220, 212, 278, 60, t_two, MUT))
p.append(packet(210, 214, 268, 76, t_two, "?", LW, G))
p.append(packet(268, 76, 220, 196, t_ok, "yes", LIME, G, 34))
p.append(pop(t_ok + 0.8, pill(232, 96, 112, 30, "\"success\"", LIME, LIME, G)))
p.append(pop(t_q, circle(180, 152, 26, LW) + bold(180, 163, "?", 30, G)))
p.append(caption("same payment, two stories", t_q + 0.6, y=284))
figs["TwoAnswers"] = p

# ---------- 4. No leader ----------
t_lead = T(4, "one leader", 0.5)
t_none = T(4, "have none", 2.5)
t_n = T(4, "there are N copies", 4.0)
t_goes = T(4, "A write goes", 5.5)
t_done = T(4, "counts as done", 7.0)
t_five = T(4, "With N five", 9.0)
t_down = T(4, "can be down", 11.0)
p = [during(t_lead - 0.2, t_none + 0.6, pill(110, 8, 140, 30, "leader", LW, LW, G)),
     during(t_none, t_none + 0.6, cross(180, 23, 12)),
     fade(t_none + 0.9, pill(110, 8, 140, 30, "your write: v2", stroke=LIME))]
for i in range(5):
    alive = i < 3
    base = server(i, 120, "v1")
    if alive:
        p.append(swap(t_goes + 1.0 + 0.12 * i, base, server(i, 120, "v2", "new")))
    else:
        p.append(swap(t_goes + 0.4, base, server(i, 120, "down", "down")))
    if alive:
        p.append(packet(180, 46, SX[i], 106, t_goes + 0.1 * i, "v2"))
    else:
        p.append(packet(180, 46, (180 + SX[i]) / 2, 76, t_goes + 0.1 * i, "v2", CORAL, INK, dur=0.4))
        p.append(pop(t_goes + 0.6, cross((180 + SX[i]) / 2, 76, 7)))
    if alive:
        p.append(packet(SX[i], 190, 180, 228, t_done + 0.15 * i, "ok", LIME, G))
p.append(fade(t_n, txt(180, 194, "N = 5 copies", 13, MUT, weight=600)))
p.append(pop(t_done + 1.2, pill(90, 216, 180, 32, "3 said ok: done ✓", LIME, LIME, G, 14)))
p.append(caption("wait for W = 3, not for all 5", t_five, y=274))
p.append(caption("S4 and S5 can stay down", t_down, MUT, y=294, fs=13))
figs["NoLeader"] = p

# ---------- 5. Read and overlap ----------
t_r = T(5, "R answers", 1.5)
t_three = T(5, "Let R be three", 3.0)
t_ans = T(5, "The write reached", 6.0)
t_who = T(5, "S3, S4 and S5", 4.5)
t_both = T(5, "in both groups", 8.5)
t_six = T(5, "Three plus three", 10.5)
t_share = T(5, "must share", 13.0)
p = [pill(140, 8, 80, 28, "reader", stroke=LW)]
for i in range(5):
    p.append(server(i, 92, "v2" if i < 3 else "v1", "new" if i < 3 else "ok"))
for k, i in enumerate((2, 3, 4)):
    p.append(arrow(180, 38, SX[i], 86, t_who + 0.2 * k, LW))
    p.append(packet(SX[i], 162, 180, 22, t_who + 1.0 + 0.2 * k, "v2" if i < 3 else "v1",
                    LIME if i < 3 else LW, G))
p.append(fade(t_ans, bracket(SX[0] - 29, SX[2] + 29, 164, LIME, True) + txt(92, 190, "write group", 13, LIME, weight=600)))
p.append(fade(t_who + 0.6, bracket(SX[2] - 29, SX[4] + 29, 207, LW, True) + txt(268, 233, "read group", 13, LW, weight=600)))
p.append(pop(t_both, circle(SX[2], 120, 40, "none", LW, 4)))
p.append(pop(t_six, pill(84, 244, 192, 30, "3 + 3 = 6, more than 5", stroke=LIME, fs=14)))
p.append(caption("so the two groups share a copy", t_share, y=294, fs=13))
figs["ReadOverlap"] = p

# ---------- 6. Too few ----------
t_w = T(6, "write to two", 0.5)
t_read = T(6, "Your read asks", 3.0)
t_old = T(6, "hears only", 4.5)
t_sum = T(6, "Two plus two", 6.5)
t_ten = T(6, "ten ways", 9.0)
t_miss = T(6, "three miss", 11.0)
p = [pill(20, 6, 80, 26, "write", stroke=LIME), pill(260, 6, 80, 26, "read", stroke=LW)]
for i in range(5):
    if i < 2:
        p.append(swap(t_w + 0.8, server(i, 68, "v1"), server(i, 68, "v2", "new")))
    else:
        p.append(server(i, 68, "v1"))
for i in (0, 1):
    p.append(packet(60, 24, SX[i], 54, t_w + 0.15 * i, "v2"))
for k, i in enumerate((3, 4)):
    p.append(arrow(300, 34, SX[i], 64, t_read + 0.2 * k, LW))
    p.append(packet(SX[i], 140, 300 - 30 * k, 148, t_old + 0.2 * k, "v1", CORAL, INK, leave=False))
p.append(pop(t_old + 1.1, txt(212, 153, "old!", 15, CORAL, weight=600)))
p.append(fade(t_sum, pill(12, 134, 172, 28, "2 + 2 = 4, not over 5", stroke=CORAL, fs=13)))
p.append(fade(t_ten, txt(180, 186, "every way to read two of five:", 13, MUT)))
for k, pair in enumerate(PAIRS):
    x, y = 16 + (k % 5) * 67, 198 + (k // 5) * 32
    label = f"S{pair[0]} S{pair[1]}"
    cell = pill(x, y, 60, 26, label, stroke=MID, fs=12)
    if pair in MISSING:
        p.append(swap(t_miss + 0.15 * MISSING.index(pair), fade(t_ten + 0.1 * k, cell), pill(x, y, 60, 26, label, CORAL, CORAL, INK, 12)))
    else:
        p.append(fade(t_ten + 0.1 * k, cell))
p.append(caption(f"{len(MISSING)} read pairs in {len(PAIRS)} miss this write", t_miss + 0.8, CORAL, y=286))
figs["TooFew"] = p

# ---------- 7. The rule ----------
t_if = T(7, "If W plus R", 0.3)
t_chk = T(7, "We checked", 4.0)
t_dyn = T(7, "paper says", 7.0)
t_up = T(7, "Raise W", 11.0)
t_dial = T(7, "that side", 14.0)


def grid(n, x0, y0, c, t0, step):
    out = [bold(x0 + n * c / 2, y0 - 26, f"N = {n}", 15, LW), txt(x0 + n * c / 2, y0 - 9, "R →", 12)]
    for w in range(1, n + 1):
        out.append(txt(x0 - 9, y0 + (w - 1) * c + c / 2 + 4, w, 12))
        for r in range(1, n + 1):
            x, y = x0 + (r - 1) * c, y0 + (w - 1) * c
            ok = overlap.disjoint_share(n, w, r) == 0
            out.append(rect(x + 2, y + 2, c - 4, c - 4, P, 5, MID, 1))
            out.append(pop(t0 + step * (w + r), rect(x + 2, y + 2, c - 4, c - 4, LIME if ok else CORAL, 5)
                           + bold(x + c / 2, y + c / 2 + 5, "✓" if ok else "✗", 14, G if ok else INK)))
    out.append(txt(x0 - 9, y0 - 9, "W", 12))
    return out


p = [pill(70, 6, 220, 28, "overlap when W + R > N", stroke=LIME)]
p += grid(5, 28, 90, 34, t_chk, 0.18)
p += grid(3, 240, 90, 34, t_chk + 0.4, 0.18)
p.append(pop(t_dyn + 0.8, rect(240 + 34, 90 + 34, 34, 34, "none", 6, LW, 4)))
p.append(fade(t_dyn + 0.8, txt(291, 214, "Dynamo: 3, 2, 2", 13, LW, weight=600)))
p.append(fade(t_up, txt(291, 240, "higher W:", 12, MUT) + txt(291, 256, "slower writes", 12, MUT)))
p.append(caption("higher R: slower reads", t_dial, MUT, y=290, fs=13))
figs["OverlapRule"] = p

# ---------- 8. Newest wins, then repair ----------
t_spot = T(8, "spot it", 1.5)
t_ver = T(8, "version number", 3.5)
t_say = T(8, "Your three answers", 5.0)
t_take = T(8, "Take version two", 7.5)
t_back = T(8, "write it back", 10.0)
t_rr = T(8, "read repair", 12.0)
t_vec = T(8, "vector clocks", 15.0)
p = [pill(128, 216, 104, 30, "reader", stroke=LW)]
for i in range(5):
    if i < 2:
        p.append(f'<g opacity="0.35">{server(i, 40, "v2", "new")}</g>')
    elif i == 2:
        p.append(server(i, 40, "v2", "new"))
    else:
        p.append(swap(t_back + 0.9, server(i, 40, "v1", "stale"), server(i, 40, "v2", "new")))
p.append(fade(t_ver, txt(180, 24, "each value has a version", 13, LW, weight=600)))
for k, i in enumerate((2, 3, 4)):
    v = ANSWERS[f"S{i + 1}"][0]
    x = 124 + 56 * k
    p.append(move(t_say + 0.35 * k, t_say + 0.35 * k + 0.05, SX[i] - x, 112 - 176,
                  pill(x - 22, 164, 44, 28, f"v{v}", LIME if v == 2 else P, LIME if v == 2 else CORAL,
                       G if v == 2 else CORAL, 14)))
p.append(pop(t_take, circle(124, 178, 29, "none", LW, 4)))
p.append(pop(t_take + 0.6, txt(309, 183, "v1: 2 votes", 13, CORAL, weight=600)))
p.append(fade(t_take + 1.2, line(270, 179, 348, 179, CORAL, 2.5)))
for k, i in enumerate((3, 4)):
    p.append(packet(180, 214, SX[i], 110, t_back + 0.2 * k, "v2"))
p.append(pop(t_rr, pill(228, 112, 116, 28, "read repair", stroke=LIME)))
p.append(caption("the newest wins, even outvoted", t_take + 1.6, y=270))
p.append(caption("colliding writes: vector clocks", t_vec, MUT, y=292, fs=13))
figs["NewestWins"] = p

# ---------- the three nodes, in the same places on the chain cards ----------
CX = (62, 180, 298)


def node(i, sub, y=10, state="ok", name=None):
    fill, stroke, ink = {"ok": (P, LIME, LW), "lag": (P, CORAL, CORAL), "off": (G, MID, MUT)}[state]
    return (rect(CX[i] - 52, y, 104, 48, fill, 9, stroke, 2, state == "off")
            + bold(CX[i], y + 21, name or f"N{i + 1}", 17, ink) + txt(CX[i], y + 39, sub, 12, ink, weight=600))


def checker(y=226, label="deposit checker"):
    return pill(106, y, 148, 36, label, stroke=LW, fs=13)


def ask(t, y_to=64, y_from=222, who=(0, 1, 2), color=MUT):
    x_from = (130, 180, 230)
    return "".join(arrow(x_from[i], y_from, CX[i], y_to, t + 0.15 * i, color) for i in who)


# ---------- 9. Three providers ----------
t_one = T(9, "asks one node", 1.0)
t_lag = T(9, "its lag", 2.5)
t_bug = T(9, "its bugs", 3.3)
t_out = T(9, "outages", 4.5)
t_three = T(9, "So ask three", 6.0)
t_two = T(9, "two agree", 8.5)
t_gos = T(9, "gossip", 10.5)
t_read = T(9, "only the read side", 13.0)
p = [node(0, "provider A")]
p.append(fade(t_three + 0.3, node(1, "provider B") + node(2, "provider C")))
p.append(checker())
p.append(arrow(130, 222, 62, 64, t_one - 0.3, MUT))
for k, (s, t) in enumerate((("its lag", t_lag), ("its bugs", t_bug), ("its outages", t_out))):
    p.append(during(t, t_three, pill(124, 72 + 34 * k, 112, 28, s, CORAL, CORAL, INK)))
p.append(ask(t_three + 0.6, who=(1, 2)))
p.append(pop(t_two, pill(98, 190, 164, 28, "act when 2 agree", LIME, LIME, G)))
p.append(drawn("M62 66 C92 104 150 104 176 70", t_gos, LIME) + drawn("M180 66 C210 104 268 104 294 70", t_gos + 0.7, LIME))
p.append(fade(t_gos + 0.4, txt(180, 118, "blocks spread by gossip", 13, LIME, weight=600)))
p.append(caption("borrow only the read side of a quorum", t_read, y=290, fs=13))
figs["ThreeProviders"] = p

# ---------- 10. Same block ----------
t_h = T(10, "different heights", 1.0)
t_latest = T(10, "latest answers", 2.5)
t_name = T(10, "name one block", 6.0)
t_err = T(10, "answer with an error", 9.0)
t_rcpt = T(10, "A receipt call", 11.0)
t_cmp = T(10, "compare the block hash", 13.0)
p = []
for i, h in enumerate(CREDIT_HEIGHTS):
    p.append(node(i, f"at {h:,}", state="lag" if h < PAYMENT_BLOCK else "ok"))
p.append(checker())
p.append(during(t_h + 0.2, t_name, pill(100, 190, 160, 28, "balance at latest?", stroke=LW)))
for i, v in enumerate(("5", "5", "0")):
    p.append(during(t_latest + 0.3 * i, t_name, pill(CX[i] - 34, 76, 68, 30, v, P, LIME if v == "5" else CORAL, LW, 16)))
p.append(during(t_latest + 1.4, t_name, txt(180, 138, "different, yet nobody is wrong", 13, MUT, weight=600)))
p.append(during(t_name, t_rcpt, pill(66, 190, 228, 28, "balance at block 1,000's hash?", stroke=LIME)))
p.append(pop(t_name + 1.0, pill(CX[0] - 34, 76, 68, 30, "5", LIME, LIME, G, 16)))
p.append(pop(t_name + 1.3, pill(CX[1] - 34, 76, 68, 30, "5", LIME, LIME, G, 16)))
p.append(pop(t_err, pill(CX[2] - 50, 76, 100, 30, "error", CORAL, CORAL, INK, 14)))
p.append(fade(t_rcpt + 0.3, txt(180, 148, "a receipt call takes no block", 13, LW, weight=600)))
for i in range(2):
    p.append(pop(t_cmp + 0.3 * i, pill(CX[i] - 50, 176, 100, 28, "block hash A", P, LW, LW, 12)))
p.append(pop(t_cmp + 0.9, bold(121, 196, "=", 18, LIME)))
p.append(caption("compare answers about the same block", t_cmp + 1.2, y=290, fs=13))
figs["SameBlock"] = p

# ---------- 11. The walk ----------
t_req = T(11, "asks for", 0.5)
t_n1 = T(11, "N1 returns", 2.5)
t_n2 = T(11, "N2 returns", 5.0)
t_n3 = T(11, "N3 has only", 7.5)
t_noth = T(11, "returns nothing", 9.5)
t_agree = T(11, "Two of three", 11.0)
t_fin = T(11, "Crediting her", 13.0)
p = [node(i, f"at {h:,}", state="lag" if h < PAYMENT_BLOCK else "ok") for i, h in enumerate(CREDIT_HEIGHTS)]
p.append(checker(y=228))
p.append(ask(t_req, y_to=62, y_from=224))
for i, t in ((0, t_n1), (1, t_n2)):
    p.append(packet(CX[i], 80, 130 + 50 * i, 214, t + 0.0, "ok", LIME, G))
    p.append(pop(t + 0.7, rect(CX[i] - 52, 66, 104, 54, LIME, 9) + bold(CX[i], 88, "success ✓", 14, G)
                 + txt(CX[i], 108, "block hash A", 12, G, weight=600)))
p.append(pop(t_noth, rect(CX[2] - 52, 66, 104, 54, P, 9, CORAL) + bold(CX[2], 88, "nothing", 14, CORAL)
             + txt(CX[2], 108, "block unseen", 12, CORAL, weight=600)))
p.append(fade(t_n3, txt(298, 138, "one block behind", 12, CORAL, weight=600)))
p.append(pop(t_agree, pill(88, 152, 184, 34, "2 of 3 agree: counted", LIME, LIME, G, 14)))
p.append(fade(t_fin, pill(72, 193, 216, 28, "credit once it is final", stroke=LW)))
p.append(caption("agreeing is not the same as final", t_fin + 1.0, MUT, y=290, fs=13))
figs["WalkReceipt"] = p

# ---------- 12. Two empty answers ----------
t_beh = T(12, "two nodes are behind", 0.5)
t_says = T(12, "One says success", 2.0)
t_plain = T(12, "A plain vote", 4.5)
t_rule = T(12, "So silence counts", 7.0)
t_wait = T(12, "the checker waits", 10.5)
t_toy = T(12, "In our toy model", 12.5)
t_never = T(12, "never", 16.0)
AT = [f"at {h:,}" for h in WAIT_HEIGHTS]
assert WAIT_HEIGHTS[0] == PAYMENT_BLOCK and max(WAIT_HEIGHTS[1:]) < PAYMENT_BLOCK
p = [node(0, AT[0]), swap(t_beh, node(1, f"at {PAYMENT_BLOCK:,}"), node(1, AT[1], state="lag")),
     swap(t_beh + 0.2, node(2, f"at {PAYMENT_BLOCK:,}"), node(2, AT[2], state="lag"))]
p.append(pop(t_says, pill(CX[0] - 48, 66, 96, 28, "success", LIME, LIME, G)))
for i in (1, 2):
    p.append(swap(t_rule + 1.0, pop(t_says + 0.3 * i, pill(CX[i] - 48, 66, 96, 28, "nothing", CORAL, CORAL, INK)),
                  pill(CX[i] - 48, 66, 96, 28, "no say", G, MID, MUT)))
p.append(during(t_plain, t_rule, pill(60, 110, 240, 32, "2 votes beat 1: \"not found\"", CORAL, CORAL, INK, 14)))
p.append(during(t_plain + 0.9, t_rule, txt(180, 160, "but it is on the chain!", 13, CORAL, weight=600)))
p.append(fade(t_rule + 0.4, txt(180, 118, "below block 1,000: no vote on it", 13, LW, weight=600)))
p.append(pop(t_wait, pill(100, 130, 160, 32, "wait, ask again", stroke=LIME, fs=14)))
p.append(fade(t_toy, txt(180, 188, "wrong \"not found\" in every 100", 13, MUT)))
for k, (label, v, t) in enumerate((("plain vote", PLAIN_FALSE, t_toy + 0.8), ("block rule", RULE_FALSE, t_never))):
    y = 200 + 34 * k
    p.append(fade(t, txt(16, y + 17, label, 13, LW, "start", 600) + rect(104, y, 196, 24, P, 5, MID)))
    if v:
        p.append(g("grow", t + 0.3, rect(104, y, 196 * v / 100, 24, CORAL, 5)))
    p.append(fade(t + 0.6, bold(342, y + 17, str(v), 16, CORAL if v else LIME, "end")))
p.append(caption(f"the block rule waits instead: {RULE_WAIT} in 100", t_never + 0.3, y=290, fs=13))
figs["SilentPair"] = p

# ---------- 13. Count it ----------
t_bal = T(13, "asks for Alice's balance", 1.0)
t_bug = T(13, "N3 has a bug", 3.0)
t_one = T(13, "One node gives", 6.0)
t_none1 = T(13, "and no answer twenty", 8.0)
t_tot = T(13, "Two of three give", 11.0)
t_none3 = T(13, "no answer seventeen", 13.0)
p = [node(0, "healthy", y=8), node(1, "healthy", y=8)]
p.append(swap(t_bug, node(2, "healthy", y=8), node(2, "has a bug", y=8, state="lag")))
p.append(fade(t_bal, pill(56, 66, 248, 28, "Alice's balance at one block?", stroke=LW)))
p.append(pop(t_bug + 0.8, txt(298, 112, f"{BUG.numerator} in {BUG.denominator} wrong", 12, CORAL, weight=600)))
BX, BW_ = 20, 320
for name, y, t, t2, label in (("one node", 140, t_one, t_none1, "trust one node"),
                              ("two of three", 214, t_tot, t_none3, "ask three, need two")):
    right, wrong, none = BAL[name]
    p.append(fade(t - 0.3, bold(BX, y - 8, label, 14, LW, "start") + rect(BX, y, BW_, 30, P, 6, MID)))
    wr = BW_ * right / 100
    ww = BW_ * wrong / 100
    wn = BW_ * none / 100
    p.append(g("grow", t, rect(BX, y, wr, 30, LIME, 6)))
    p.append(fade(t + 0.6, bold(BX + wr / 2, y + 20, f"right {right}", 13, G)))
    if wrong:
        p.append(pop(t + 0.3, rect(BX + wr, y - 3, max(ww, 4), 36, CORAL, 1)))
    p.append(fade(t2, rect(BX + BW_ - wn, y, wn, 30, MID, 6) + bold(BX + BW_ - wn / 2, y + 20, f"none {none}", 13, LW)))
    p.append(fade(t + 0.6, txt(BX + BW_, y - 8, f"wrong: {wrong}", 14, CORAL if wrong else LIME, "end", 600)))
p.append(caption("toy model, out of every 100 asks", t_none3 + 0.8, MUT, y=282, fs=13))
figs["CountAnswers"] = p

# ---------- 14. Sloppy quorum ----------
t_cant = T(14, "cannot be reached", 1.5)
t_stand = T(14, "a stand-in", 3.5)
t_note = T(14, "with a note", 4.5)
t_sloppy = T(14, "sloppy quorum", 6.5)
t_cut = T(14, "cut off", 10.0)
t_lands = T(14, "lands on", 11.5)
t_heal = T(14, "The cut heals", 13.0)
t_miss = T(14, "and miss", 15.0)
BEFORE, AFTER = story.sloppy()
assert BEFORE[0] == 1 and AFTER[0] == 2
QX = (48, 126, 204, 312)
p = [pill(186, 6, 80, 26, "write", stroke=LIME)]
for i in range(3):
    if i < 2:
        p.append(server(i, 100, "v1", xs=QX, w=66))
    else:
        p.append(swap(t_lands + 0.8, server(i, 100, "v1", xs=QX, w=66), server(i, 100, "v2", "new", xs=QX, w=66)))
p.append(fade(t_stand, server(3, 100, None, "stand", xs=QX, w=66)) + fade(t_stand, txt(312, 92, "stand-in", 12, LW)))
p.append(pop(t_note + 0.3, pill(276, 164, 72, 26, "for S1", stroke=LW, fs=12)))
p.append(fade(t_lands + 0.9, rect(279, 130, 66, 22, LIME, 5) + bold(312, 146, "v2", 14, G)))
cut = path("M10 66 H170", CORAL, 5) + txt(88, 56, "cable cut", 13, CORAL, weight=600)
p.append(during(t_cut, t_heal, cut))
p.append(packet(226, 24, QX[2], 84, t_lands, "v2"))
p.append(packet(226, 24, QX[3], 84, t_lands + 0.2, "v2"))
p.append(fade(t_sloppy, txt(336, 56, "sloppy", 13, LIME, "end", 600) + txt(336, 72, "quorum", 13, LIME, "end", 600)))
p.append(fade(t_heal + 0.4, pill(47, 236, 80, 28, "read", stroke=LW)))
for k, i in enumerate((0, 1)):
    p.append(arrow(87, 232, QX[i], 162, t_heal + 0.7 + 0.2 * k, LW))
p.append(pop(t_miss, pill(140, 236, 108, 28, "reads v1", CORAL, CORAL, INK, 14)))
p.append(caption("the two groups never met", t_miss + 0.7, CORAL, y=290))
figs["StandIn"] = p

# ---------- 15. A failed write appears ----------
t_reach = T(15, "reaches only", 2.0)
t_fail = T(15, "reported as failed", 4.0)
t_undo = T(15, "Nothing undoes", 5.5)
t_ra = T(15, "One read asks", 7.0)
t_sees = T(15, "sees it", 9.0)
t_rb = T(15, "The next asks", 10.0)
t_not = T(15, "and does not", 11.5)
t_cass = T(15, "Cassandra", 13.0)
HX = (62, 180, 298)
(f1, s1), (f2, s2) = story.failed_write(False), story.failed_write(True)
assert (f1[0], s1[0], f2[0], s2[0]) == (2, 1, 2, 2)
p = [pill(16, 4, 92, 26, "write v2", stroke=LIME)]
p.append(swap(t_reach + 0.8, server(0, 54, "v1", xs=HX, w=86), server(0, 54, "v2", "new", xs=HX, w=86)))
p.append(swap(t_cass + 1.0, server(1, 54, "v1", xs=HX, w=86), server(1, 54, "v2", "new", xs=HX, w=86)))
p.append(server(2, 54, "v1", xs=HX, w=86))
p.append(packet(62, 18, 62, 42, t_reach, "v2", dur=0.6))
for i in (1, 2):
    p.append(packet(62, 18, (62 + HX[i]) / 2, 36, t_reach + 0.1 * i, "v2", CORAL, INK, dur=0.5))
    p.append(during(t_reach + 0.6, t_ra, cross((62 + HX[i]) / 2, 36, 7)))
p.append(pop(t_fail, pill(230, 4, 116, 26, "failed: 1 of 2", CORAL, CORAL, INK)))
p.append(during(t_undo, t_ra, txt(180, 132, "but S1 keeps v2", 14, LW, weight=600)))
p.append(fade(t_ra, bracket(20, 222, 122, LW, True) + txt(121, 146, "read one: S1, S2", 13, LW, weight=600)))
p.append(pop(t_sees, pill(86, 154, 70, 28, "v2", LIME, LIME, G, 15)))
p.append(fade(t_rb, bracket(138, 340, 196, LW, True) + txt(239, 220, "read two: S2, S3", 13, LW, weight=600)))
p.append(swap(t_cass + 1.6, pop(t_not, pill(204, 228, 70, 28, "v1", CORAL, CORAL, INK, 15)),
              pill(204, 228, 70, 28, "v2", LIME, LIME, G, 15)))
p.append(during(t_not + 0.5, t_cass, txt(96, 246, "back in time", 14, CORAL, weight=600)))
p.append(pop(t_cass + 0.4, pill(12, 226, 172, 32, "repair S2, then answer", stroke=LIME, fs=12)))
p.append(caption("blocking read repair: no going back", t_cass + 2.0, y=288, fs=13))
figs["HalfWrite"] = p

# ---------- 16. One shared bug ----------
t_apart = T(16, "fail apart", 1.5)
t_same = T(16, "same node software", 3.5)
t_wrong = T(16, "agree on the wrong", 6.0)
t_docs = T(16, "Ethereum's docs", 8.0)
t_lie = T(16, "A node that lies", 11.5)
p = [node(0, "provider A"), node(1, "provider B"), node(2, "provider C")]
p.append(fade(0.6, txt(180, 250, "Alice's true balance: 5", 14, LW, weight=600)))
for i in range(3):
    chip_x = pill(CX[i] - 48, 68, 96, 28, "software X", stroke=LW, fs=12)
    if i == 0:
        p.append(up(t_same + 0.2 * i, chip_x))
    else:
        p.append(swap(t_docs + 0.3 * i, up(t_same + 0.2 * i, chip_x),
                      pill(CX[i] - 48, 68, 96, 28, "software " + "YZ"[i - 1], stroke=LIME, fs=12)))
    bad = pill(CX[i] - 34, 106, 68, 30, "8", CORAL, CORAL, INK, 16)
    if i == 0:
        p.append(pop(t_wrong + 0.2 * i, bad))
    else:
        p.append(swap(t_docs + 0.6 + 0.3 * i, pop(t_wrong + 0.2 * i, bad), pill(CX[i] - 34, 106, 68, 30, "5", LIME, LIME, G, 16)))
p.append(swap(t_docs + 1.6, pop(t_wrong + 0.9, pill(74, 162, 212, 34, "3 agree: 8, and wrong", CORAL, CORAL, INK, 14)),
              pill(74, 162, 212, 34, "2 of 3 say 5 ✓", LIME, LIME, G, 14)))
p.append(fade(t_apart, txt(180, 222, "agreement needs separate failures", 13, MUT, weight=600)))
p.append(caption("a liar needs bigger quorums still", t_lie, MUT, y=290, fs=13))
figs["SharedBug"] = p

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    svg = "\n".join(x for x in parts if x)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
