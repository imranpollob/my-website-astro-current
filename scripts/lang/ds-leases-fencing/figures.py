"""Generate the ds-leases-fencing short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-leases-fencing/figures.py \
           src/components/shorts/figures/ds-leases-fencing
Walk values come from sims/story.py, toy counts from sims/lock.out and sims/validator.out.
Animation timings come from the narration's word timings in
public/shorts/ds-leases-fencing/audio/manifest.json; without it, placeholders are used.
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
    import story  # noqa: E402
    from _toy import LEASE  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-leases-fencing"
G, P, MID, LW, LIME, CORAL, INK, MUT = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                        "#2a0a05", "#c4d8cc")


# ---------- numbers from the sims ----------
def read_out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return int(found[0])


LK = read_out("lock")
L_NONE = one(LK, r"lease only (\d+)")
L_CHECK = one(LK, r"check the lease before writing (\d+)")
L_WRITES = one(LK, r"fence on writes only (\d+)")
L_ALL = one(LK, r"fence on reads and writes (\d+)")
VA = read_out("validator")
WOKE = one(VA, r"(\d+) machines wake up again")
V_OWN = one(VA, r"a record on each machine: (\d+)")
V_LISTEN = one(VA, r"listens \d+ epochs first: (\d+)")
LISTEN = one(VA, r"listens (\d+) epochs first")
V_SHARED = one(VA, r"one shared record: (\d+)")
assert (L_NONE, L_CHECK, L_WRITES, L_ALL) == (530, 339, 74, 0)
assert (WOKE, V_OWN, V_LISTEN, V_SHARED, LISTEN) == (717, 717, 350, 0, 2)

TOK1, TOK2, READ1, READ2, _, NEW2, _, NEW1, _ = story.balance_walk(None)
EPOCH = story.EPOCH
_, _, VOTE_B, VOTE_A = story.vote_walk(False)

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


def chip(cx, cy, w, s, fill=LIME, ink=G, fs=13, h=24):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 6) + bold(cx, cy + fs * 0.36, s, fs, ink)


def caption(s, d, color=LIME, y=289, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def packet(x1, y1, x2, y2, t, label, fill=LIME, ink=G, w=34, dur=0.8, leave=True):
    """A message that travels from (x1, y1) to (x2, y2) starting at t, and is gone on arrival."""
    body = chip(x2, y2, w, label, fill, ink)
    moving = move(t, t + 0.05, x1 - x2, y1 - y2, body, dur)
    return g("out", t + dur + 0.15, moving) if leave else moving


# ---------- the cast, in the same places on every card ----------
LX, RX = 70, 290          # S1 / machine one, and S2 / backup
BY, BW, BH = 72, 116, 66  # the two boxes


def box(cx, name, sub="", state="ok", y=BY, w=BW, h=BH):
    fill, stroke, ink, dash = {"ok": (P, MID, LW, False), "lead": (P, LIME, LIME, False),
                               "frozen": (G, LW, LW, True), "bad": (P, CORAL, CORAL, False),
                               "off": (G, MID, MUT, True)}[state]
    out = rect(cx - w / 2, y, w, h, fill, 11, stroke, 2.5, dash)
    out += bold(cx, y + 27, name, 17 if len(name) < 9 else 15, ink)
    if sub:
        out += bold(cx, y + 50, sub, 13, ink)
    return out


def states(cx, name, steps, y=BY, w=BW, h=BH):
    """A box that changes state over time: steps = [(time, sub, state), ...], the first time is ignored."""
    out = ""
    for i, (t, sub, state) in enumerate(steps):
        inner = box(cx, name, sub, state, y, w, h)
        if i:
            inner = fade(t, inner)
        if i + 1 < len(steps):
            inner = g("out", steps[i + 1][0], inner)
        out += inner
    return out


def lockbox(y=8, note=""):
    return pill(105, y, 150, 34, note or "lock service", stroke=LW, fs=14)


def store(value, color=LW, y=206, h=52, label="storage"):
    return rect(110, y, 140, h, P, 11, color, 2.5) + txt(180, y + 17, label, 13, MUT) + bold(180, y + h - 12, value, 18, color)


def flake(x, y, r=9, color=LW):
    d = ""
    for dx, dy in ((0, 1), (0.87, 0.5), (0.87, -0.5)):
        d += f"M{x - dx * r:.1f} {y - dy * r:.1f} L{x + dx * r:.1f} {y + dy * r:.1f} "
    return path(d.strip(), color, 2)


def key(x, y, color=LIME):
    return circle(x, y, 6, "none", color, 3) + path(f"M{x + 6} {y} h16 m-5 0 v6 m5 -6 v5", color, 3)


figs = {}

# ---------- 1. Cover ----------
p = [lockbox(8)]
p.append(box(LX, "S1", "I lead!", "lead") + box(RX, "S2", "I lead!", "lead"))
p.append(store("?", LW, 214, 58))
p.append(arrow(LX + 14, 144, 130, 210, 0.3, LIME) + arrow(RX - 14, 144, 230, 210, 0.6, LIME))
p.append(pop(1.0, chip(94, 184, 54, "write", LIME, G)) + pop(1.3, chip(266, 184, 54, "write", LIME, G)))
p.append(pop(1.7, circle(180, 116, 25, CORAL) + bold(180, 126, "?!", 26, INK)))
p.append(caption("one job, two leaders", 2.2, y=293, fs=15))
figs["Cover"] = p

# ---------- 2. The puzzle ----------
t_one = T(2, "only one server", 1.0)
t_s1 = T(2, "S1 has that job", 3.0)
t_s2 = T(2, "S2 takes over", 5.0)
t_add = T(2, "adds Alice's deposit", 6.0)
t_save = T(2, "and saves", 7.5)
t_gone = T(2, "the deposit is gone", 9.0)
t_nobody = T(2, "Nobody broke in", 11.0)
p = [lockbox(8, "one job")]
p.append(states(LX, "S1", [(0, "waiting", "ok"), (t_s1, "has the job", "lead")]))
p.append(states(RX, "S2", [(0, "waiting", "ok"), (t_s2, "has the job", "lead")]))
p.append(g("out", t_save + 0.8, store(f"balance {READ2}")))
p.append(during(t_save + 1.1, t_gone, store(f"balance {NEW2}", LIME)))
p.append(fade(t_gone + 0.3, store(f"balance {NEW1}", CORAL)))
p.append(packet(180, 40, LX, 58, t_s1 - 0.4, "job", LW, G, 40, 0.5))
p.append(packet(180, 40, RX, 58, t_s2 - 0.3, "job", LW, G, 40, 0.5))
p.append(fade(t_add, chip(RX, 160, 92, f"+{story.ADD_S2} deposit", LIME, G)))
p.append(packet(RX, 172, 232, 196, t_save, f"{NEW2}", LIME, G, 30))
p.append(packet(LX, 160, 128, 196, t_gone - 0.5, f"{NEW1}", CORAL, INK, 30))
p.append(pop(t_nobody, bold(180, 120, "?", 46, CORAL)))
p.append(caption(f"the +{story.ADD_S2} deposit vanished", t_gone + 0.9, CORAL, y=286))
figs["TwoBosses"] = p

# ---------- 4. Lease ----------
t_lock = T(4, "A lock lets", 0.3)
t_crash = T(4, "crashed holder", 2.5)
t_lent = T(4, "only lent", 4.5)
t_lease = T(4, "That is a lease", 6.0)
t_meter = T(4, "parking meter", 7.0)
t_renew = T(4, "it renews", 9.5)
t_dies = T(4, "If it dies", 11.0)
t_run = T(4, "time runs out", 12.0)
t_take = T(4, "S2 may take it", 13.5)


def cells(cx, y, n, color=LIME):
    return [rect(cx - 55 + 11 * i, y, 9, 16, color, 2) for i in range(n)]


p = [lockbox(8)]
p.append(states(LX, "S1", [(0, "waiting", "ok"), (t_lock + 0.6, "holds lease", "lead"), (t_dies + 0.3, "crashed", "bad")]))
p.append(states(RX, "S2", [(0, "waiting", "ok"), (t_take + 0.5, "holds lease", "lead")]))
p.append(packet(180, 42, LX, 58, t_lock, "lease", LIME, G, 48, 0.6))
p.append(during(t_crash, t_lent, txt(180, 108, "keeps it", 13, CORAL, weight=600) + txt(180, 126, "for good?", 13, CORAL, weight=600)))
p.append("".join(rect(LX - 55 + 11 * i, 150, 9, 16, "none", 2, MID, 1) for i in range(LEASE)))
p.append(fade(t_lent, txt(LX, 184, f"lease: {LEASE} seconds", 13, LW, weight=600)))
# first filling, then draining cell by cell until the renewal
for i, c in enumerate(cells(LX, 150, LEASE)):
    if i >= 4:
        p.append(g("out", t_meter + 0.3 * (LEASE - 1 - i), fade(t_lent + 0.05 * i, c)))
    else:
        p.append(g("out", t_dies + 0.2, fade(t_lent + 0.05 * i, c)))
# renewal fills it again; after the crash it runs out
for i, c in enumerate(cells(LX, 150, LEASE)):
    p.append(g("out", t_run + 0.11 * (LEASE - 1 - i), fade(t_renew + 0.05 * i, c)))
p.append(during(t_renew, t_dies, chip(180, 100, 58, "renew", LW, G)))
p.append(packet(LX + 40, 110, 180, 44, t_renew, "renew", LW, G, 52, 0.7))
p.append(pop(t_run + 1.2, txt(LX, 212, "expired", 14, CORAL, weight=600)))
p.append(packet(180, 42, RX, 58, t_take, "lease", LIME, G, 48, 0.6))
p.append(fade(t_take + 0.7, "".join(cells(RX, 150, LEASE))))
p.append(caption("a crashed holder blocks nobody for long", t_take + 1.0, y=280, fs=13))
figs["LeaseMeter"] = p

# ---------- 5. Freeze ----------
t_not = T(5, "does not crash", 0.3)
t_frz = T(5, "only freezes", 1.5)
t_clean = T(5, "memory cleanup", 3.0)
t_disk = T(5, "slow disk", 4.5)
t_busy = T(5, "busy machine", 5.5)
t_runs = T(5, "lease runs out", 8.0)
t_gets = T(5, "S2 gets it", 9.5)
t_wake = T(5, "S1 wakes", 11.0)
t_still = T(5, "still believes", 13.5)
XE = 176  # where S1's lease ends
p = [txt(36, 62, "S1", 17, LW, weight=600), txt(36, 162, "S2", 17, LW, weight=600)]
p.append(line(62, 56, 350, 56, MID, 2) + line(62, 156, 350, 156, MID, 2))
p.append(txt(340, 208, "time →", 13, MUT, "end"))
p.append(g("grow", 0.3, rect(62, 40, XE - 62, 32, LIME, 6)) + fade(0.8, bold((62 + XE) / 2, 61, "S1's lease", 14, G)))
p.append(pop(t_frz, rect(108, 76, 150, 34, G, 8, LW, 2, True) + flake(126, 93) + bold(192, 98, "frozen", 14, LW)))
for label, t, t2 in (("memory cleanup?", t_clean, t_disk), ("slow disk?", t_disk, t_busy), ("busy machine?", t_busy, t_runs)):
    p.append(during(t, t2, txt(183, 130, label, 13, MUT, weight=600)))
p.append(fade(t_runs, line(XE, 24, XE, 196, CORAL, 2.5, True) + txt(XE, 17, "lease ends", 13, CORAL, weight=600)))
p.append(g("grow", t_gets, rect(XE + 6, 140, 344 - XE - 6, 32, LIME, 6)) + fade(t_gets + 0.5, bold((XE + 350) / 2, 161, "S2's lease", 14, G)))
p.append(pop(t_wake, chip(306, 93, 78, "wakes up", CORAL, INK, 13, 30)))
p.append(pop(t_still, pill(52, 228, 120, 34, "S1: I lead!", LIME, LIME, G, 14)) + pop(t_still + 0.3, pill(188, 228, 120, 34, "S2: I lead!", LIME, LIME, G, 14)))
p.append(caption("two servers, both sure", t_still + 0.9, CORAL, y=288))
figs["FrozenPause"] = p

# ---------- 6. The lost write ----------
t_hold = T(6, "Storage holds", 0.3)
t_read1 = T(6, "reads five", 2.5)
t_plan = T(6, "plans to add", 3.5)
t_frz = T(6, "Then it freezes", 5.0)
t_end = T(6, "lease ends", 6.0)
t_read2 = T(6, "S2 reads five", 7.0)
t_add = T(6, "adds Alice's", 8.0)
t_w8 = T(6, "writes eight", 9.0)
t_wake = T(6, "S1 wakes", 10.5)
t_gone = T(6, "coins are gone", 12.0)
t_both = T(6, "both servers report", 13.0)
p = [lockbox(8)]
p.append(states(LX, "S1", [(0, "lease", "lead"), (t_frz, "frozen", "frozen"), (t_wake, "lease?  yes!", "bad")]))
p.append(states(RX, "S2", [(0, "waiting", "ok"), (t_end + 0.3, "lease", "lead")]))
p.append(g("out", t_w8 + 0.9, store(str(READ1))))
p.append(during(t_w8 + 1.2, t_wake + 1.0, store(str(NEW2), LIME)))
p.append(fade(t_wake + 1.3, store(str(NEW1), CORAL)))
p.append(packet(128, 196, LX, 156, t_read1, str(READ1), LW, G, 30, 0.7))
p.append(fade(t_plan, chip(LX, 156, 92, f"{READ1} + {story.ADD_S1} = {NEW1}", P, LW)))
p.append(during(t_frz, t_wake, flake(LX + 44, 86)))
p.append(packet(180, 42, RX, 58, t_end, "lease", LIME, G, 48, 0.6))
p.append(packet(232, 196, RX, 156, t_read2, str(READ2), LW, G, 30, 0.7))
p.append(fade(t_add, chip(RX, 156, 92, f"{READ2} + {story.ADD_S2} = {NEW2}", P, LIME)))
p.append(packet(RX, 180, 232, 196, t_w8, str(NEW2), LIME, G, 30, 0.8))
p.append(packet(LX, 180, 128, 196, t_wake + 0.3, str(NEW1), CORAL, INK, 30, 0.8))
p.append(pop(t_gone, chip(312, 232, 66, f"+{story.ADD_S2} lost", CORAL, INK, 13, 28)))
p.append(pop(t_both, chip(LX - 24, 196, 62, "ok ✓", P, LIME)) + pop(t_both + 0.2, chip(RX + 24, 196, 62, "ok ✓", P, LIME)))
p.append(caption("an old holder overwrote the new one", t_both + 0.8, CORAL, y=288, fs=13))
figs["LostWrite"] = p

# ---------- 7. Checking first ----------
t_chk = T(7, "check its lease", 0.8)
t_clock = T(7, "own clock", 3.0)
t_after = T(7, "just after the check", 6.5)
t_crawl = T(7, "crawl through", 8.5)
t_late = T(7, "land late", 9.5)
t_toy = T(7, "In our toy", 11.0)
t_lease = T(7, "lease alone", 13.0)
t_first = T(7, "Checking first", 16.0)
p = []
p.append(txt(10, 24, "freeze:", 13, MUT, "start", 600))
p.append(pop(t_chk, chip(98, 20, 68, "check ✓", LIME, G)))
p.append(pop(t_after, rect(138, 6, 92, 28, G, 7, LW, 2, True) + flake(153, 20, 7) + bold(190, 25, "frozen", 13, LW)))
p.append(pop(t_after + 0.8, chip(268, 20, 56, "write", CORAL, INK)) + pop(t_after + 1.3, cross(326, 20, 8)))
p.append(txt(10, 70, "slow net:", 13, MUT, "start", 600))
p.append(pop(t_chk + 0.3, chip(112, 66, 68, "check ✓", LIME, G)))
p.append(fade(t_crawl, line(150, 66, 308, 66, MID, 2, True)))
p.append(move(t_crawl, t_crawl + 0.05, -110, 0, chip(274, 66, 56, "write", CORAL, INK), dur=max(1.4, t_late - t_crawl + 0.6)))
p.append(pop(t_late + 0.8, cross(326, 66, 8)))
p.append(during(t_clock, t_after, txt(180, 112, "which clock is right?", 14, CORAL, weight=600)))
p.append(fade(t_after + 1.6, txt(180, 112, "the lease ran out in the gap", 14, LW, weight=600)))
p.append(fade(t_toy, txt(180, 148, "lost updates in 1,000 rounds (toy)", 13, MUT)))
for label, v, t, y in (("lease only", L_NONE, t_lease, 162), ("check first", L_CHECK, t_first, 210)):
    p.append(fade(t, txt(12, y + 22, label, 13, LW, "start", 600) + rect(100, y, 200, 34, P, 6, MID)))
    p.append(g("grow", t + 0.3, rect(100, y, 200 * v / 1000, 34, CORAL, 6)))
    p.append(fade(t + 1.0, bold(346, y + 23, str(v), 17, CORAL, "end")))
p.append(caption("no check inside S1 closes the gap", t_first + 1.6, y=280, fs=14))
figs["CheckTooEarly"] = p

# ---------- 8. Tokens ----------
t_each = T(8, "Each time", 0.3)
t_big = T(8, "bigger than", 2.5)
t_name = T(8, "fencing token", 4.5)
t_33 = T(8, "S1 got thirty", 6.0)
t_34 = T(8, "S2 gets thirty", 7.5)
t_carry = T(8, "carries its", 9.5)
t_queue = T(8, "queue tickets", 11.5)
t_chubby = T(8, "Chubby", 14.0)
p = [lockbox(8)]
p.append(states(LX, "S1", [(0, "", "ok"), (t_33 + 0.5, f"token {TOK1}", "lead")]))
p.append(states(RX, "S2", [(0, "", "ok"), (t_34 + 0.5, f"token {TOK2}", "lead")]))
p.append(packet(180, 42, LX, 58, t_33 - 0.2, f"#{TOK1}", LIME, G, 40, 0.6))
p.append(packet(180, 42, RX, 58, t_34 - 0.2, f"#{TOK2}", LIME, G, 40, 0.6))
p.append(fade(t_name, txt(180, 164, "fencing token", 15, LIME, weight=600)))
for i, n in enumerate((31, 32, TOK1, TOK2)):
    x = 24 + 82 * i
    hot = n in (TOK1, TOK2)
    base = rect(x, 180, 66, 38, P, 8, MID) + bold(x + 33, 205, str(n), 17, MUT)
    lit = rect(x, 180, 66, 38, LIME, 8) + bold(x + 33, 205, str(n), 17, G)
    p.append(fade(t_big + 0.35 * i, base))
    if hot:
        p.append(pop(t_33 + 0.5 if n == TOK1 else t_34 + 0.5, lit))
p.append(fade(t_big + 1.4, arrow(30, 232, 330, 232, t_big + 1.4, MUT) + txt(180, 250, "only ever goes up", 13, MUT, weight=600)))
p.append(packet(LX, 100, 130, 262, t_carry, f"#{TOK1}", LW, G, 40, 0.9, leave=True))
p.append(packet(RX, 100, 230, 262, t_carry + 0.3, f"#{TOK2}", LW, G, 40, 0.9, leave=True))
p.append(during(t_carry + 1.2, t_chubby, txt(180, 281, "every request carries one", 14, LIME, weight=600)))
p.append(fade(t_chubby + 0.3, txt(180, 281, "Chubby's name for it: sequencer", 14, LIME, weight=600)))
figs["Tokens"] = p

# ---------- 9. Storage refuses ----------
t_r = T(9, "S2 reads with", 0.3)
t_mem = T(9, "storage remembers", 2.0)
t_w = T(9, "writes eight", 4.0)
t_wake = T(9, "S1 wakes", 5.5)
t_ref = T(9, "storage refuses", 8.5)
t_toy = T(9, "our toy", 11.0)
t_reads = T(9, "Check reads too", 13.0)
t_only = T(9, "Otherwise a late", 14.5)


def guard_store(value, seen, color=LW):
    return (rect(100, 180, 160, 70, P, 11, color, 2.5) + txt(180, 197, "storage", 13, MUT)
            + bold(180, 219, f"balance {value}", 17, color) + bold(180, 242, f"highest token: {seen}", 13, LIME))


p = [lockbox(8)]
p.append(states(LX, "S1", [(0, "frozen", "frozen"), (t_wake, f"token {TOK1}", "bad")]))
p.append(box(RX, "S2", f"token {TOK2}", "lead"))
p.append(g("out", t_mem, guard_store(READ2, TOK1)))
p.append(during(t_mem + 0.3, t_w + 0.9, guard_store(READ2, TOK2)))
p.append(fade(t_w + 1.2, guard_store(NEW2, TOK2, LIME)))
p.append(packet(RX - 20, 150, 250, 172, t_r + 0.3, f"read #{TOK2}", LW, G, 70, 0.9))
p.append(packet(RX - 10, 150, 240, 172, t_w, f"{NEW2} #{TOK2}", LIME, G, 58, 0.9))
p.append(move(t_wake + 0.6, t_wake + 0.65, LX - 112, -16, chip(112, 166, 58, f"{NEW1} #{TOK1}", CORAL, INK), dur=1.0))
p.append(pop(t_ref, cross(152, 166, 11) + bold(52, 204, "refused", 15, CORAL) + bold(52, 224, f"{TOK1} < {TOK2}", 14, CORAL)))
p.append(fade(t_toy, txt(180, 270, f"toy, 1,000 rounds: {L_ALL} lost", 14, LIME, weight=600)))
p.append(fade(t_only, txt(180, 292, f"checking writes only: {L_WRITES} lost", 14, CORAL, weight=600)))
figs["Refused"] = p

# ---------- 10. What a double costs ----------
t_waste = T(10, "only wastes work", 1.0)
t_mail = T(10, "email twice", 2.5)
t_fine = T(10, "plain lease is fine", 3.5)
t_bad = T(10, "corrupt data", 5.5)
t_need = T(10, "check the token", 7.5)
t_pick = T(10, "A lease picks", 9.5)
t_can = T(10, "fence decides", 11.0)


def envelope(x, y):
    return rect(x, y, 46, 30, LW, 4) + path(f"M{x + 3} {y + 4} l20 14 l20 -14", G, 2.5)


p = [pop(t_waste, rect(10, 12, 164, 196, P, 12, MID) + bold(92, 38, "wasted work", 15, LW))]
p.append(pop(t_mail, envelope(36, 58)) + pop(t_mail + 0.4, envelope(98, 72)))
p.append(fade(t_mail + 0.4, txt(92, 128, "same email twice", 13, MUT)))
p.append(pop(t_fine, chip(92, 174, 130, "a lease is fine", LIME, G, 14, 34)))
p.append(pop(t_bad, rect(186, 12, 164, 196, P, 12, CORAL) + bold(268, 38, "broken data", 15, CORAL)))
p.append(fade(t_bad + 0.3, rect(214, 60, 108, 40, G, 8, CORAL) + bold(268, 86, "money lost", 15, CORAL)))
p.append(fade(t_need, txt(268, 128, "target checks", 13, MUT) + txt(268, 144, "the token", 13, MUT)))
p.append(pop(t_need + 0.5, chip(268, 174, 130, "add the fence", CORAL, INK, 14, 34)))
p.append(fade(t_pick, txt(180, 244, "lease: who should act", 15, LW, weight=600)))
p.append(fade(t_can, txt(180, 272, "fence: who can act", 15, LIME, weight=600)))
figs["WhatItCosts"] = p

# ---------- the validator cards: same places, new names ----------
def machine(cx, name, sub="", state="ok", y=BY):
    return box(cx, name, sub, state, y)


def keyed(cx, t=0.3):
    return fade(t, key(cx - 8, BY - 14))


# ---------- 11. One key, two machines ----------
t_sign = T(11, "signs votes", 0.5)
t_one = T(11, "only one machine", 2.5)
t_back = T(11, "A backup holding", 4.5)
t_lead = T(11, "second leader", 6.0)
t_no = T(11, "no storage stands", 8.0)
t_net = T(11, "Once both votes", 9.5)
t_both = T(11, "holding both has", 11.0)
t_slash = T(11, "is slashed", 13.0)
p = [keyed(LX, t_sign)]
p.append(states(LX, "machine 1", [(0, "signs votes", "lead")]))
p.append(fade(t_back, key(RX - 8, BY - 14)))
p.append(swap(t_back, machine(RX, "backup", "no key", "off"), machine(RX, "backup", "same key", "ok")))
p.append(during(t_lead, t_no, txt(180, 108, "two", 14, CORAL, weight=600) + txt(180, 126, "leaders?", 14, CORAL, weight=600)))
p.append(txt(180, 34, "validator V1, one signing key", 14, LW, weight=600))
p.append(rect(20, 190, 320, 66, P, 16, MID) + txt(180, 208, "signed and sent", 13, MUT))
p.append(packet(LX, 150, 100, 232, t_net - 0.4, "vote A", LW, G, 66, 0.8, leave=False))
p.append(packet(RX, 150, 260, 232, t_net, "vote B", LW, G, 66, 0.8, leave=False))
p.append(pop(t_both + 0.4, chip(180, 166, 126, "A + B = proof", CORAL, INK, 14, 30)))
p.append(pop(t_slash, pill(96, 266, 168, 30, "V1 slashed", CORAL, CORAL, INK, 16)))
figs["OneKey"] = p

# ---------- 12. The late wake ----------
t_about = T(12, "about to vote", 0.5)
t_frz = T(12, "and freezes", 2.5)
t_sees = T(12, "sees no vote", 4.0)
t_bsign = T(12, "and signs", 5.5)
t_wake = T(12, "machine one wakes", 7.0)
t_fin = T(12, "finishes its own", 8.0)
t_diff = T(12, "so it differs", 10.0)
t_two = T(12, "Two different votes", 11.0)
t_slash = T(12, "is slashable", 13.0)
p = [keyed(LX), keyed(RX)]
p.append(txt(180, 34, f"epoch {EPOCH}", 17, LW, weight=600))
p.append(states(LX, "machine 1", [(0, "building vote", "lead"), (t_frz, "frozen", "frozen"), (t_wake, "awake", "bad")]))
p.append(states(RX, "backup", [(0, "standing by", "ok"), (t_sees + 0.6, "takes over", "lead")]))
p.append(during(t_frz, t_wake, flake(LX + 47, 82, 8)))
p.append(during(t_sees, t_bsign, txt(180, 110, "no vote?", 14, CORAL, weight=600)))
p.append(rect(20, 184, 320, 74, P, 16, MID) + txt(180, 202, "signed votes", 13, MUT))
p.append(packet(RX, 150, 260, 232, t_bsign, VOTE_B, LIME, G, 80, 0.8, leave=False))
p.append(packet(LX, 150, 100, 232, t_fin + 0.4, VOTE_A, CORAL, INK, 80, 0.8, leave=False))
p.append(fade(t_diff, txt(180, 238, "≠", 24, CORAL, weight=600)))
p.append(pop(t_two, chip(180, 164, 136, "same epoch, twice", CORAL, INK, 13, 28)))
p.append(pop(t_slash, pill(86, 264, 188, 32, "double vote: slashed", CORAL, CORAL, INK, 15)))
figs["LateWake"] = p

# ---------- 13. One signer ----------
t_both = T(13, "both machines ask", 0.3)
t_rec = T(13, "records every vote", 2.0)
t_b = T(13, "backup's vote", 4.0)
t_a = T(13, "Machine one's different", 5.5)
t_ref = T(13, "is refused", 7.0)
t_spirit = T(13, "in spirit", 9.0)
t_first = T(13, "favours whoever", 11.0)
t_sd = T(13, "System Design", 14.0)


def signer_box(entry, color=MID):
    out = rect(76, 182, 208, 80, P, 12, LW, 2.5) + key(96, 200) + bold(196, 205, "one signer", 15, LW)
    out += rect(92, 218, 176, 34, G, 7, color) + txt(180, 240, entry, 14, LIME if color == LIME else MUT, weight=600)
    return out


p = [machine(LX, "machine 1", "no key", "ok", 20), machine(RX, "backup", "no key", "ok", 20)]
p.append(g("out", t_b + 1.0, signer_box("record: empty")))
p.append(fade(t_b + 1.3, signer_box(f"{EPOCH}: {VOTE_B}", LIME)))
p.append(arrow(LX, 90, 118, 176, t_both, MID) + arrow(RX, 90, 242, 176, t_both + 0.2, MID))
p.append(packet(RX, 106, 242, 172, t_b, VOTE_B, LIME, G, 80, 0.8))
p.append(pop(t_b + 1.2, chip(306, 134, 66, "signed ✓", LIME, G)))
p.append(move(t_a, t_a + 0.05, LX - 114, 106 - 156, chip(114, 156, 80, VOTE_A, CORAL, INK), dur=1.0))
p.append(pop(t_ref, chip(54, 134, 80, "refused ✗", CORAL, INK)))
p.append(during(t_spirit, t_first, txt(180, 112, "the protected", 14, LW, weight=600) + txt(180, 132, "thing says no", 14, LW, weight=600)))
p.append(fade(t_first, txt(180, 112, "first asker", 14, LIME, weight=600) + txt(180, 132, "wins", 14, LIME, weight=600)))
p.append(caption("like a fence, but not by number", t_first + 0.9, y=286, fs=14))
figs["OneSigner"] = p

# ---------- 14. Private records ----------
t_own = T(14, "its own record", 0.5)
t_cant = T(14, "cannot see it", 2.5)
t_toy = T(14, "In our toy", 4.0)
t_woke = T(14, "woke again", 7.0)
t_each = T(14, "record on each", 9.0)
t_shared = T(14, "one shared record", 12.0)
t_unreach = T(14, "cannot reach", 14.0)
p = [machine(LX, "machine 1", "", "ok", 8), machine(RX, "backup", "", "ok", 8)]
for cx in (LX, RX):
    p.append(fade(t_own, rect(cx - 46, 42, 92, 24, G, 5, LIME) + bold(cx, 59, "own record", 13, LIME)))
p.append(fade(t_cant, line(LX + 62, 54, RX - 62, 54, MID, 2, True)) + pop(t_cant + 0.3, cross(180, 54, 9)))
p.append(fade(t_toy, txt(180, 100, "toy: 1,000 freezes", 13, MUT)))
p.append(fade(t_woke, txt(180, 118, f"{WOKE} machines woke again", 14, LW, weight=600)))
for label, v, t, y in (("own records", V_OWN, t_each, 134), ("one shared", V_SHARED, t_shared, 180)):
    p.append(fade(t, txt(12, y + 21, label, 13, LW, "start", 600) + rect(104, y, 196, 32, P, 6, MID)))
    if v:
        p.append(g("grow", t + 0.3, rect(104, y, 196 * v / 1000, 32, CORAL, 6)))
    p.append(fade(t + 1.0, bold(348, y + 22, str(v), 17, CORAL if v else LIME, "end")))
p.append(fade(t_shared + 1.0, txt(180, 232, "double votes", 13, MUT)))
p.append(pop(t_unreach, pill(40, 244, 280, 30, "record unreachable? refuse to sign", stroke=LIME, fs=13)))
figs["OwnRecords"] = p

# ---------- 15. Listen first ----------
t_dg = T(15, "doppelganger protection", 0.5)
t_start = T(15, "starting client", 3.0)
t_silent = T(15, "stays silent", 4.0)
t_listen = T(15, "listening for", 6.0)
t_chubby = T(15, "Chubby", 8.0)
t_toy = T(15, "In our toy", 12.0)
t_slept = T(15, "longer freezes", 16.0)
t_never = T(15, "Never run two", 19.0)
LISTENS, START_B, WAKE = story.listen_walk()  # epochs after f
assert (LISTENS, START_B, WAKE) == ([1, 2], 3, 4)
XS = [112 + 54 * i for i in range(WAKE + 1)]
p = [txt(10, 62, "machine 1", 13, LW, "start", 600), txt(10, 112, "backup", 13, LW, "start", 600)]
for i, x in enumerate(XS):
    p.append(txt(x, 26, str(EPOCH + i), 13, MUT, weight=600))
    p.append(rect(x - 25, 38, 50, 38, "none", 6, MID, 1) + rect(x - 25, 88, 50, 38, "none", 6, MID, 1))
for i in range(WAKE):
    p.append(pop(t_dg + 0.2 * i, rect(XS[i] - 25, 38, 50, 38, G, 6, LW, 2, True) + flake(XS[i], 57, 8)))
for n, i in enumerate(LISTENS):
    p.append(pop(t_silent + 0.6 * n, rect(XS[i] - 25, 88, 50, 38, P, 6, LW) + bold(XS[i], 112, "listen", 13, LW)))
p.append(fade(t_listen + 0.4, txt((XS[LISTENS[0]] + XS[LISTENS[-1]]) / 2, 143, "hears nothing", 13, MUT, weight=600)))
p.append(pop(t_toy + 1.0, rect(XS[START_B] - 25, 88, 50, 38, LIME, 6) + bold(XS[START_B], 112, "signs", 13, G)))
p.append(pop(t_slept, rect(XS[WAKE] - 25, 38, 50, 38, CORAL, 6) + bold(XS[WAKE], 62, "signs", 13, INK)))
p.append(pop(t_slept + 0.4, rect(XS[WAKE] - 25, 88, 50, 38, CORAL, 6) + bold(XS[WAKE], 112, "signs", 13, INK)))
p.append(pop(t_slept + 0.9, chip(XS[WAKE] - 20, 143, 96, "double vote", CORAL, INK, 13, 26)))
p.append(during(t_chubby, t_toy, pill(30, 166, 300, 34, "Chubby: lock held back a while", stroke=LIME, fs=14)))
p.append(fade(t_toy, txt(180, 180, "toy: double signed, in 1,000 freezes", 13, MUT)))
for label, v, t, y in (("no waiting", V_OWN, t_toy + 0.5, 192), ("listen first", V_LISTEN, t_slept + 0.6, 228)):
    p.append(fade(t, txt(12, y + 18, label, 13, LW, "start", 600) + rect(104, y, 196, 26, P, 5, MID)))
    p.append(g("grow", t + 0.3, rect(104, y, 196 * v / 1000, 26, CORAL, 5)))
    p.append(fade(t + 0.9, bold(348, y + 19, str(v), 16, CORAL, "end")))
p.append(caption("waiting is not a fence: never run two", t_never, y=286, fs=13))
figs["ListenFirst"] = p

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
