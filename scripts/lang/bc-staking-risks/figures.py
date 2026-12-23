"""Generate the bc-staking-risks short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-staking-risks/figures.py src/components/shorts/figures/bc-staking-risks
Penalties, leak losses, shares, queue epochs and waits come from sims/. Animation timings come from the
narration's word timings in public/shorts/bc-staking-risks/audio/manifest.json; without it, placeholders.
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
OUT = sys.argv[1]
SLUG = "bc-staking-risks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import _spec
    import doublesign
    import pool
    import exit as exit_sim
    import leak
    import penalty
    import restake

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
    """Start time of the first occurrence of phrase in a card's body (after its title)."""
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
def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def fade(d, body):
    return g("fade", d, body)


def pop(d, body):
    return g("pop", d, body)


def up(d, body):
    return g("up", d, body)


def out(d, body):
    return g("out", d, body)


def move(d, dx, dy, body):
    """Slide in from (dx, dy); hidden until d."""
    return fade(d, g("move", d, body, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", w=None):
    wt = f' font-weight="{w}"' if w else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{wt} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 700)


def box(x, y, w, h, fill=P, stroke=None, rx=10, sw=2, dash=None):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}{da}/>'


def chip(x, y, w, s, fill=LIME, ink=G, h=26, fs=13):
    return box(x - w / 2, y - h / 2, w, h, fill, rx=8) + bold(x, y + fs * 0.36, s, fs, ink)


def path(d, stroke=LIME, sw=3, extra=""):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def draw(delay, d, stroke=LIME, sw=3):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def dot(x, y, r, fill, label="", ink=G, fs=12):
    s = f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
    return s + (bold(x, y + fs * 0.36, label, fs, ink) if label else "")


def key(x, y, color=LIME):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="7" fill="none" stroke="{color}" stroke-width="3.5"/>'
            + path(f"M{x + 7:g} {y:g} h18 m-6 0 v7 m6 -7 v7", color, 3.5))


def cross(x, y, r=7, color=CORAL):
    return path(f"M{x - r} {y - r} l{2 * r} {2 * r} m0 -{2 * r} l-{2 * r} {2 * r}", color, 4)


def tick(x, y, color=LIME):
    return path(f"M{x - 7} {y} l5 6 l10 -12", color, 4)


def coin(x, y, fill=LW, edge=MUT, rx=34):
    return (f'<ellipse cx="{x:g}" cy="{y + 6:g}" rx="{rx}" ry="10" fill="{edge}"/>'
            f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx}" ry="10" fill="{fill}"/>')


def caption(d, s, y=280, color=LIME, fs=15):
    return fade(d, bold(180, y, s, fs, color))


figs = {}

# ---------- 1 cover ----------
coins = "".join(coin(180, 178 - i * 17) for i in range(5))
tags = [(72, 62, "slashed", CORAL, INK, 0.5, "M116 74 L152 106"), (288, 62, "drained", CORAL, INK, 0.8, "M244 74 L208 106"),
        (72, 236, "reused", LW, G, 1.1, "M112 224 L148 194"), (288, 236, "stuck", LW, G, 1.4, "M248 224 L212 194")]
figs["Cover"] = "\n".join(
    [box(116, 92, 128, 112, P, MID, 16), coins]
    + [draw(d, p, MID, 3) + pop(d, chip(x, y, 92, s, f, i, 30, 15)) for x, y, s, f, i, d, p in tags]
    + [bold(180, 34, "a locked deposit", 16, LIME), txt(180, 278, "one stake, several risks", 14, MUT)])


# ---------- 2 the backup ----------
def machine(x, y, name, w=140, h=96):
    return (box(x, y, w, h, P, MID, 12) + bold(x + w / 2, y + 22, name, 14, LW)
            + box(x + 16, y + h - 20, w - 32, 6, MID, rx=3))


d_copy = T(2, "copies its signing key", 5.0)
d_run = T(2, "runs both", 8.0)
d_slash = T(2, "slashed", 11.0)
d_wrong = T(2, "went wrong", 13.0)
figs["TheBackup"] = "\n".join([
    up(0.2, machine(20, 24, "Alice's machine") + key(78, 74)),
    fade(d_copy, machine(200, 24, "the spare")),
    move(d_copy + 0.5, -180, 0, key(258, 74)),
    fade(d_copy + 0.5, path("M166 72 h28 m-8 -7 l8 7 l-8 7", MUT, 2.5)),
    pop(d_run, dot(36, 74, 6, LIME)), pop(d_run, dot(216, 74, 6, LIME)),
    fade(d_run, bold(90, 138, "signing", 13, LIME) + bold(270, 138, "signing", 13, LIME)),
    up(1.0, bold(180, 172, "V1's stake", 13, MUT) + box(40, 182, 280, 30, LW, rx=8) + bold(180, 202, "32 ETH", 14, G)),
    pop(d_slash, box(286, 182, 34, 30, CORAL, rx=8)),
    fade(d_slash, g("shake", d_slash, chip(180, 244, 188, "slashed, forced out", CORAL, INK, 30, 15))),
    caption(d_wrong, "Nobody broke in. What happened?"),
])


# ---------- 4 two votes ----------
def blk(x, y, s, fill=LW, ink=G):
    return box(x - 20, y - 16, 40, 32, fill, rx=6) + bold(x, y + 5, s, 14, ink)


def vote_card(x, y, head):
    return (box(x - 66, y - 25, 132, 50, LW, rx=8) + bold(x, y - 6, f"V1, epoch {doublesign.EPOCH}", 13, G)
            + bold(x, y + 14, f"head: block {head}", 13, G))


d_new = T(4, "newest block", 6.0)
d_late = T(4, "late", 8.0)
d_sign = T(4, "Each signs", 11.0)
d_proof = T(4, "both has proof", 13.0)
d_slash = T(4, "slashed", 15.0)
OLD, NEW = doublesign.OLD_HEAD, doublesign.NEW_HEAD
figs["TwoVotes"] = "\n".join([
    up(0.2, box(14, 14, 152, 96, P, MID, 12) + bold(90, 34, "machine 1", 13, LW) + key(36, 52) + blk(70, 84, OLD, MID, MUT)),
    up(0.4, box(194, 14, 152, 96, P, MID, 12) + bold(270, 34, "machine 2", 13, LW) + key(216, 52) + blk(250, 84, OLD, MID, MUT)),
    fade(d_new, path("M94 84 h14", MUT, 2)), move(d_new, 0, -60, blk(130, 84, NEW, LIME, G)),
    fade(d_late, out(d_sign + 1.2, box(290, 68, 40, 32, "none", CORAL, 6, 2, "5 4") + bold(310, 89, NEW + "?", 14, CORAL))),
    move(d_sign, 0, -88, vote_card(90, 168, NEW)),
    move(d_sign + 0.3, 0, -88, vote_card(270, 168, OLD)),
    draw(d_proof, "M90 196 C90 220 130 218 150 226", CORAL, 3), draw(d_proof, "M270 196 C270 220 230 218 210 226", CORAL, 3),
    fade(0.8, out(d_sign - 0.3, box(64, 226, 232, 30, P, LIME, 8) + bold(180, 246, "rule: one vote per epoch", 14, LIME))),
    pop(d_proof, box(64, 226, 232, 30, P, CORAL, 8) + bold(180, 246, "same epoch, two votes", 14, CORAL)),
    fade(d_slash, g("shake", d_slash, chip(180, 276, 130, "V1 slashed", CORAL, INK, 28, 15))),
])


# ---------- 5 one diary per machine ----------
def diary(x, name, d):
    lines = "".join(path(f"M{x + 14} {y} h122", MID, 2) for y in (100, 142, 184))
    return up(d, box(x, 38, 150, 162, P, MID, 12) + bold(x + 75, 62, name, 13, LW) + lines)


d_diary = T(5, "diary of everything", 2.0)
d_refuse = T(5, "refuses", 5.0)
d_second = T(5, "second machine", 8.0)
d_none = T(5, "its own diary", 9.5)
d_see = T(5, "cannot see", 11.0)
d_spare = T(5, "a spare that signs", 13.0)
figs["OwnDiary"] = "\n".join([
    diary(14, "machine 1 diary", 0.2),
    fade(d_diary, txt(28, 92, f"epoch {doublesign.EPOCH}, head {doublesign.NEW_HEAD}", 13, LW, "start") + tick(146, 88)),
    fade(d_refuse, txt(28, 134, f"epoch {doublesign.EPOCH}, head {doublesign.OLD_HEAD}", 13, MUT, "start") + cross(146, 130, 5)),
    pop(d_refuse + 0.3, chip(89, 165, 96, "refused", LIME, G, 24, 13)),
    diary(196, "machine 2 diary", d_second),
    fade(d_none, txt(271, 92, f"(no record of {doublesign.NEW_HEAD})", 13, MUT)),
    draw(d_see, "M168 118 H192", MUT, 2), pop(d_see + 0.3, cross(180, 118, 8)),
    fade(d_spare, txt(210, 134, f"epoch {doublesign.EPOCH}, head {doublesign.OLD_HEAD}", 13, CORAL, "start") + tick(328, 130, CORAL)),
    fade(d_spare + 0.4, g("shake", d_spare + 0.4, chip(271, 165, 96, "signed", CORAL, INK, 24, 13))),
    caption(d_spare + 1.0, "Two diaries cannot stop it.", 236),
])

# ---------- 6 thirty nine ----------
d_date = T(6, "September", 3.0)
d_cluster = T(6, "thirty nine", 6.0)
d_slash = T(6, "was slashed", 8.0)
d_keys = T(6, "two sets", 11.0)
d_off = T(6, "switched off", 15.0)
d_diary = T(6, "take the diary", 17.5)
d_doubt = T(6, "in doubt", 19.0)
pts = [(36 + 24 * (i % 13), 58 + 24 * (i // 13)) for i in range(doublesign.CLUSTER)]
figs["ThirtyNine"] = "\n".join(
    [fade(d_date, bold(180, 30, "SSV report, 10 September 2025", 14, LW)),
     fade(0.3, "".join(dot(x, y, 8, MID) for x, y in pts)),
     fade(d_cluster, "".join(dot(x, y, 8, LW) for x, y in pts))]
    + [pop(d_slash + i * 0.02, dot(x, y, 8, CORAL)) for i, (x, y) in enumerate(pts)]
    + [fade(d_keys, box(30, 138, 134, 62, P, MID) + bold(97, 160, "setup A", 13, LW) + key(84, 182)),
       fade(d_keys + 0.4, box(196, 138, 134, 62, P, MID) + bold(263, 160, "setup B", 13, LW)),
       fade(d_keys + 0.4, out(d_off, key(250, 182))),
       fade(d_off, box(196, 138, 134, 62, P, LIME) + bold(263, 160, "setup B", 13, MUT) + bold(263, 188, "off, waiting", 14, LIME)),
       move(d_diary, -166, 0, box(150, 208, 60, 24, LW, rx=5) + bold(180, 225, "diary", 13, G)),
       fade(d_diary, txt(218, 225, "moves with the key", 13, MUT, "start")),
       caption(d_doubt, "In doubt? Stay offline.", 270, LIME, 17)])

# ---------- 7 two cuts ----------
first_eth = penalty.first / _spec.GWEI
day_mid, day_out = round(_spec.days(_spec.SLASHINGS_VECTOR // 2)), round(_spec.days(_spec.SLASHINGS_VECTOR))
X0, XM, X1, TY = 44, 180, 316, 150
d_once = T(7, "At once", 5.0)
d_exit = T(7, "forced to exit", 8.0)
d_drain = T(7, "slowly drains", 10.0)
d_second = T(7, "second cut", 13.0)
d_out = T(7, "withdrawn", 17.0)
figs["TwoCuts"] = "\n".join([
    up(0.2, box(60, 28, 240, 34, LW, rx=8) + bold(180, 50, "V1: 32 ETH", 15, G)),
    draw(0.6, f"M{X0} {TY} H{X1}", MID, 5),
    fade(0.9, txt(X0, TY + 26, "day 0", 13) + txt(XM, TY + 26, f"day {day_mid}", 13) + txt(X1, TY + 26, f"day {day_out}", 13)),
    pop(d_once, dot(X0, TY, 11, CORAL)),
    move(d_once, 0, -18, bold(78, 98, "first cut", 14, CORAL) + txt(78, 118, f"{first_eth:.4f} ETH", 13, LW)),
    pop(d_exit, chip(78, 204, 100, "forced out", CORAL, INK, 26, 13)),
    draw(d_drain, f"M{X0 + 14} {TY} H{X1 - 14}", CORAL, 3),
    fade(d_drain, txt(180, 238, "slow drain while it waits", 13, MUT)),
    pop(d_second, dot(XM, TY, 15, CORAL)),
    fade(d_second, bold(XM, 98, "second cut", 14, CORAL) + txt(XM, 118, "size: see next", 13, MUT)),
    pop(d_out, dot(X1, TY, 11, LIME)),
    fade(d_out, bold(296, 98, "can", 14, LIME) + bold(296, 118, "withdraw", 14, LIME)),
    caption(d_out + 0.5, "About five weeks, start to finish.", 276),
])

# ---------- 8 counted together ----------
STAKE = 32 * _spec.GWEI
loss = {n: min(penalty.first + penalty.second[n], STAKE) / _spec.GWEI for n, _ in penalty.CASES}
BY, BH = 236, 170
d_three = T(8, "three times", 6.0)
cues = [T(8, "Alone", 9.0), T(8, "one in a hundred", 11.0), T(8, "one in ten", 14.0), T(8, "With a third", 17.0)]
cols = [("alone", "alone", "almost 0"), ("1%", "1 in 100", f"{loss['1%']:.1f}"), ("10%", "1 in 10", f"{loss['10%']:.1f}"),
        ("34%", "a third", "all 32")]
parts = [fade(0.2, txt(180, 20, "ETH lost, from a 32 ETH deposit", 13, MUT))]
for i, ((case, label, value), d) in enumerate(zip(cols, cues)):
    x = 34 + i * 80
    h = max(3, BH * loss[case] / 32)
    parts.append(up(0.3 + 0.1 * i, box(x, BY - BH, 52, BH, P, MID, 8) + bold(x + 26, BY + 20, label, 13, LW)))
    parts.append(up(d, box(x, BY - h, 52, h, CORAL, rx=2 if h < 10 else 8)))
    parts.append(pop(d + 0.3, bold(x + 26, BY - BH - 10, value, 14, CORAL)))
parts.append(fade(d_three, bold(180, 282, "loss = 3 × the share slashed together", 14, LIME)))
figs["CountedTogether"] = "\n".join(parts)

# ---------- 9 shared setup ----------
crowd_loss = penalty.second["10%"] / STAKE
assert crowd_loss == 0.3
d_prov = T(9, "your provider", 3.0)
d_twice = T(9, "sign twice", 7.0)
d_you = T(9, "your validator goes down", 9.0)
d_three = T(9, "three tenths", 11.0)
d_own = T(9, "small setup", 14.0)
d_shared = T(9, "shared software", 17.0)
grid = [(44 + 31 * c, 80 + 30 * r) for r in range(3) for c in range(9)]
YOU = 13
parts = [up(0.3, box(20, 24, 320, 150, P, MID, 14)), fade(d_prov, bold(180, 48, "one provider: a tenth of all stake", 14, LW)),
         fade(0.6, "".join(dot(x, y, 10, LW) for x, y in grid)),
         pop(d_prov, f'<circle cx="{grid[YOU][0]}" cy="{grid[YOU][1]}" r="14" fill="none" stroke="{LIME}" stroke-width="3"/>')]
parts += [pop(d_twice + (i % 9) * 0.05, dot(x, y, 10, CORAL)) for i, (x, y) in enumerate(grid)]
parts += [pop(d_you, bold(grid[YOU][0], grid[YOU][1] + 4, "you", 12, INK)),
          fade(d_three, g("shake", d_three, chip(180, 192, 236, "each loses 3 of every 10", CORAL, INK, 28, 14))),
          up(d_own, box(70, 214, 220, 40, P, LIME) + dot(96, 234, 10, LW) + txt(116, 239, "your own, small: almost 0", 13, LW, "start")),
          caption(d_shared, "Shared setup, shared risk.", 282)]
figs["SharedSetup"] = "\n".join(parts)

# ---------- 10 leak cost ----------
d_normal = T(10, "normal day", 2.0)
d_stall = T(10, "stalls", 5.0)
d_more = T(10, "each missed epoch", 9.0)
d_week = T(10, "seven percent", 14.0)
d_two = T(10, "a quarter", 17.0)
BASE = 232
bars = [(1, "1 day", d_more), (7, "1 week", d_week), (14, "2 weeks", d_two)]
parts = [fade(d_normal, txt(180, 22, "normal day offline: you lose a little", 13, LIME)),
         fade(d_stall, bold(180, 46, "offline during a leak, share of 32 ETH lost", 13, LW)),
         draw(0.4, f"M30 {BASE} H330", MID, 3)]
for i, (days_, label, d) in enumerate(bars):
    x = 58 + i * 96
    pct = 100 * leak.table[days_]
    h = max(3, pct * 6)
    parts.append(fade(0.6, bold(x + 26, BASE + 20, label, 13, MUT)))
    parts.append(up(d, box(x, BASE - h, 52, h, CORAL, rx=2 if h < 10 else 8)))
    parts.append(pop(d + 0.3, bold(x + 26, BASE - h - 8, f"{pct:.1f}%" if pct < 1 else f"{pct:.0f}%", 15, CORAL)))
parts.append(caption(d_two + 0.8, "Twice as long, far more than twice the loss.", 280, LIME, 13))
figs["LeakCost"] = "\n".join(parts)

# ---------- 11 back to two thirds ----------
d_off = T(11, "four in ten", 3.0)
d_vote = T(11, "Six in ten", 5.0)
d_drain = T(11, "drains only", 9.0)
d_creep = T(11, "creeps up", 12.0)
d_days = T(11, "thirteen days", 14.0)
d_cross = T(11, "crosses", 16.0)
d_back = T(11, "finality returns", 18.0)
d_lost = T(11, "nearly a quarter", 20.0)
BX, BW, YB = 20, 320, 96
two3 = BX + BW * 2 / 3
step_t = [d_drain, d_creep, d_creep + 1.0, d_days]
states = [("day 0", leak.share_at(0), d_vote)] + [
    (f"day {d}", leak.share_at(d), t) for d, t in zip(leak.SHOWN_DAYS[1:], step_t)] + [(f"day {leak.return_day}", leak.share, d_cross)]
parts = [fade(0.3, box(BX, YB, BW, 46, MID, rx=8)), fade(0.3, txt(180, 24, "share of the stake that counts", 13, MUT))]
for i, (day, share, t) in enumerate(states):
    w = BW * share
    seg = box(BX, YB, w, 46, LIME, rx=8) + box(BX + w, YB, BW - w, 46, CORAL, rx=8)
    parts.append(fade(t if i else d_off, seg))
    end = states[i + 1][2] if i + 1 < len(states) else None
    label = bold(BX + w / 2, YB + 29, f"voting {100 * share:.0f}%", 15, G) + bold(BX + w + (BW - w) / 2, YB + 29, "silent", 14, INK)
    head = bold(180, 56, day, 18, LW)
    for body in (label, head):
        parts.append(fade(t if i else d_off, out(end - 0.05, body) if end else body))
parts += [fade(0.6, path(f"M{two3:g} {YB - 12} v72", LW, 3, ' stroke-dasharray="6 5"') + bold(two3, YB + 80, "two thirds", 13, LW)),
          pop(d_back, chip(180, 214, 190, "finality returns", LIME, G, 30, 15)),
          fade(d_lost, bold(180, 252, "silent ones lost nearly a quarter", 14, CORAL)),
          caption(d_back + 0.4, "Voters lose nothing to the leak.", 282, LIME, 14)]
figs["TwoThirds"] = "\n".join(parts)

# ---------- 12 receipt token ----------
d_give = T(12, "give ether", 3.0)
d_token = T(12, "get back a token", 5.0)
d_ticket = T(12, "coat check", 7.0)
d_sell = T(12, "can trade", 9.0)
d_slash = T(12, "slashing", 12.0)
d_bugs = T(12, "bugs", 15.0)
d_gov = T(12, "governance", 17.0)
d_price = T(12, "trade below", 18.5)
ticket = box(-26, -13, 52, 26, LIME, rx=5) + bold(0, 4, "token", 12, G)


def at(x, y, body):
    return f'<g transform="translate(\n{x} {y})">{body}</g>'.replace("\n", "")


figs["ReceiptToken"] = "\n".join([
    up(0.2, dot(46, 82, 26, LW, "you", G, 14)),
    up(0.4, box(130, 40, 100, 84, P, LIME, 12) + bold(180, 64, "pool", 15, LW)),
    up(0.6, box(266, 40, 82, 84, P, MID, 12) + txt(307, 60, "validators", 12, LW)
       + "".join(dot(290 + 34 * (i % 2), 82 + 26 * (i // 2), 10, LW) for i in range(4))),
    fade(d_give, path("M78 66 H124 m-7 -6 l7 6 l-7 6", MUT, 2)),
    move(d_give, -134, 0, coin(180, 84, rx=18) + txt(180, 112, "ether", 12, MUT)),
    fade(d_give + 0.8, path("M236 82 H260 m-7 -6 l7 6 l-7 6", MUT, 2)),
    move(d_token, 134, 0, at(46, 138, ticket)),
    fade(d_ticket, out(d_sell, txt(180, 152, "a receipt for your share", 13, MUT))),
    fade(d_sell, bold(180, 152, "you can trade it", 13, LIME)),
    fade(d_slash, bold(180, 182, "but you still carry:", 13, LW)),
    up(d_slash, chip(96, 208, 150, "slashing, downtime", CORAL, INK, 28, 13)),
    up(d_bugs, chip(264, 208, 150, "contract bugs", CORAL, INK, 28, 13)),
    up(d_gov, chip(96, 244, 150, "governance", CORAL, INK, 28, 13)),
    up(d_price, chip(264, 244, 150, "token below its ether", CORAL, INK, 28, 13)),
])

# ---------- 13 big pool ----------
d_all = T(13, "about a third", 4.0)
d_one = T(13, "one pool alone", 7.0)
d_third = T(13, "Past a third", 9.0)
d_half = T(13, "Past half", 12.0)
d_two = T(13, "two thirds", 14.0)
d_place = T(13, "where stake gathers", 17.0)
BX, BW, YB = 20, 320, 78


def xp(s):
    return BX + BW * s


parts = [fade(d_all, out(d_one, txt(180, 30, "all liquid pools together: about a third (2026)", 12, MUT))),
         fade(d_one, bold(180, 30, "imagine one pool growing", 14, LW)),
         fade(0.3, box(BX, YB, BW, 40, MID, rx=8))]
for pct, t in zip(pool.SHOWN, (d_one, d_third, d_half, d_two)):
    s = pct / 100
    parts.append(fade(t, box(BX, YB, BW * s, 40, CORAL, rx=8) + bold(BX + 48, YB + 26, "one pool", 14, INK)))
for s, label, t, row in ((1 / 3, "1/3", d_third, 0), (1 / 2, "1/2", d_half, 1), (2 / 3, "2/3", d_two, 2)):
    parts.append(fade(0.5, path(f"M{xp(s):g} {YB - 10} v60", LW, 3, ' stroke-dasharray="5 4"') + bold(xp(s), YB - 18, label, 13, LW)))
for y, label, what, t in ((164, "past 1/3", "can stall finality", d_third), (200, "past 1/2", "can censor blocks", d_half),
                          (236, "at 2/3", "can finalize alone", d_two)):
    parts.append(up(t + 0.2, box(30, y - 16, 300, 30, P, CORAL, 8) + bold(46, y + 4, label, 13, CORAL, "start")
                    + bold(314, y + 4, what, 14, LW, "end")))
parts.append(caption(d_place, "Where stake gathers matters.", 280))
figs["BigPool"] = "\n".join(parts)

# ---------- 14 extra rules ----------
assert restake.STAKE == 32 and list(restake.allocated.values()) == [8, 8]
d_also = T(14, "also secure", 3.0)
d_eth = T(14, "on top of", 8.0)
d_a = T(14, "a share aside", 11.0)
d_only = T(14, "only that service", 13.0)
d_add = T(14, "add up", 15.0)
d_toy = T(14, "two services", 17.0)
d_16 = T(14, "sixteen", 20.0)
ys = [56, 100, 144, 188]
parts = [fade(0.2, bold(78, 34, "your 32 ETH", 14, LW))]
for i, y in enumerate(ys):
    parts.append(up(0.3 + 0.1 * i, box(30, y, 96, 40, LW, rx=8) + bold(78, y + 25, "8 ETH", 14, G)))
parts += [
    fade(d_also, out(d_eth, txt(240, 120, "also secures", 13, MUT) + txt(240, 138, "other services", 13, MUT))),
    fade(d_eth, path("M136 58 h10 v168 h-10", LW, 3) + bold(154, 222, "Ethereum's rules: all of it", 13, LW, "start")),
    move(d_a, 60, 0, box(162, 60, 168, 32, P, LIME, 8) + bold(246, 81, "service A's rules", 13, LIME) + path("M162 76 H130", LIME, 3)),
    move(d_a + 0.4, 60, 0, box(162, 104, 168, 32, P, LIME, 8) + bold(246, 125, "service B's rules", 13, LIME) + path("M162 120 H130", LIME, 3)),
    fade(d_only, txt(246, 160, "each cuts only", 13, MUT) + txt(246, 178, "its own share", 13, MUT)),
]
for y, t in ((56, d_toy + 0.6), (100, d_16 - 0.4)):
    parts.append(fade(t, g("shake", t, box(30, y, 96, 40, CORAL, rx=8) + cross(48, y + 20, 6, INK) + bold(92, y + 25, "cut", 14, INK))))
totals = [("still staked: 32 ETH", d_add, d_toy + 0.6), ("still staked: 24 ETH", d_toy + 0.6, d_16 - 0.4), ("still staked: 16 ETH", d_16 - 0.4, None)]
for s, t, end in totals:
    body = bold(180, 262, s, 17, LIME if end == d_toy + 0.6 else CORAL)
    parts.append(fade(t, out(end - 0.05, body) if end else body))
parts.append(caption(d_add, "More rules, more ways to lose.", 288, LIME, 14))
figs["ExtraRules"] = "\n".join(parts)

# ---------- 15 exit queue ----------
d_queue = T(15, "queue", 2.0)
d_budget = T(15, "limited budget", 4.0)
d_line = T(15, "line grows", 8.0)
d_wait = T(15, "two hundred and fifty six", 11.0)
d_slashed = T(15, "slashed validator", 16.0)
d_re = T(15, "Restaked", 19.0)
names = list(exit_sim.exit_epoch)
assert names[-1] == "Alice" and max(exit_sim.exit_epoch.values()) == 4
GX = 276
starts = {1: d_budget + 0.6, 2: d_budget + 1.6, 3: d_line, 4: d_line + 1.0}
parts = [fade(d_queue, bold(150, 24, "exit queue", 14, LW)),
         fade(d_budget, path(f"M{GX} 34 v70", LIME, 4) + bold(GX - 24, 46, "gate", 13, LIME)),
         fade(d_budget, txt(150, 122, "toy budget: 2 per epoch", 13, MUT))]
for i, name in enumerate(names):
    x = 244 - i * 31
    e = exit_sim.exit_epoch[name]
    label = "A" if name == "Alice" else name
    body = dot(x, 70, 14, LIME if name == "Alice" else LW, label, G, 12)
    parts.append(fade(0.2 + 0.05 * i, out(starts[e], body)))
    # the same validator, now past the gate
    ox, oy = 302 + 30 * (i % 2), 46 + 26 * ((i // 2) % 4)
    parts.append(move(starts[e], x - ox, 70 - oy, dot(ox, oy, 11, LIME if name == "Alice" else MID, label, G if name == "Alice" else LW, 12)))
for e in (1, 2, 3, 4):
    body = bold(150, 146, f"epoch {e}", 16, LIME)
    parts.append(fade(starts[e], out(starts[e + 1] - 0.05, body) if e < 4 else body))
hours = round(_spec.days(_spec.WITHDRAW_DELAY) * 24)
slash_days = round(_spec.days(_spec.SLASHINGS_VECTOR))
parts += [fade(d_wait, bold(20, 172, "after leaving, before the ether moves:", 13, MUT, "start")),
          up(d_wait, box(20, 182, 320, 30, P, LIME, 8) + txt(34, 202, "normal exit", 13, LW, "start") + bold(326, 202, f"at least {hours} hours", 14, LIME, "end")),
          up(d_slashed, box(20, 218, 320, 30, P, CORAL, 8) + txt(34, 238, "slashed", 13, LW, "start") + bold(326, 238, f"about {slash_days} days", 14, CORAL, "end")),
          up(d_re, box(20, 254, 320, 30, P, MID, 8) + txt(34, 274, "restaked too", 13, LW, "start") + bold(326, 274, "can wait longer", 14, LW, "end"))]
figs["ExitQueue"] = "\n".join(parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(f"wrote {len(figs)} figures; timings from {'narration' if CARDS else 'placeholders'}")
