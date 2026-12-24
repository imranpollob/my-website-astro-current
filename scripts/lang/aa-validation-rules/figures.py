"""Generate the aa-validation-rules short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-validation-rules/figures.py src/components/shorts/figures/aa-validation-rules
Numbers come from sims/*.out and cmd/facts.out, the outputs of the checked runs. Animation timings come from the
narration's word timings in public/shorts/aa-validation-rules/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-validation-rules"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- checked facts ----------
def pairs(path):
    return dict(l.split() for l in open(os.path.join(HERE, path)).read().split("\n") if l.strip())


F = {**pairs("cmd/facts.out"), **pairs("sims/mempool.out"), **pairs("sims/reputation.out")}
N = lambda k: int(F[k])
assert N("clock.entrypoint_accepts") == 1 and N("deadline.late_refused") == 1
SRC = open(os.path.join(HERE, "src", "Accounts.sol")).read()
for shown in ("if (block.timestamp > deadline) return 1;", "return ERC4337Utils.packValidationData(signed, 0, deadline);",
              "require(block.number == 12345);"):
    assert shown in SRC, shown

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback, nth=0):
    """When the narration of card (1 is the cover) says phrase, past the card's title."""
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
    hits = [i for i in range(start, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    if len(hits) <= nth:
        raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")
    return c["words"][hits[nth]][0]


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


def out(d, inner):
    return g("out", d, inner)


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx}px;--dy:{dy}px")


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.35, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="6 5"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, head=False):
    c = ' class="code"' if code else (' class="h"' if head else "")
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, stroke=LW, sw=3, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d}/>'


def arrow(x1, y1, x2, y2, stroke=LW, sw=3, dash=False):
    a = math.atan2(y2 - y1, x2 - x1)
    pts = " ".join(f"{x2 - 9 * math.cos(a + s):.1f},{y2 - 9 * math.sin(a + s):.1f}" for s in (0.45, -0.45))
    return line(x1, y1, x2 - 5 * math.cos(a), y2 - 5 * math.sin(a), stroke, sw, dash) + f'<polygon points="{x2:g},{y2:g} {pts}" fill="{stroke}"/>'


def caption(d, s, fill=LIME, y=282, fs=15):
    return fade(d, txt(180, y, s, fs, fill, weight=600))


def mark(x, y, ok, r=11):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    s = f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
    if ok:
        s += f'<path d="M{x - 5:g} {y:g} l4 4 l7 -8" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
    else:
        s += line(x - 4, y - 4, x + 4, y + 4, ink) + line(x + 4, y - 4, x - 4, y + 4, ink)
    return s


def slip(x, y, who, w=54, h=42, col=LW, ink=G):
    """An operation: a small slip of paper with its owner's name."""
    return rect(x, y, w, h, col, 6) + txt(x + w / 2, y + 17, who, 12, ink, weight=600) + line(x + 9, y + 27, x + w - 9, y + 27, MID, 2) + line(x + 9, y + 34, x + w - 18, y + 34, MID, 2)


def station(x, y, w, h, name, col=MID, fs=13):
    return rect(x, y, w, h, P, 12, col, 2) + txt(x + 12, y + 19, name, fs, LW, "start", weight=600)


def toggle(x, y, on):
    col = LIME if on else CORAL
    return rect(x, y, 46, 24, col, 12) + f'<circle cx="{x + (34 if on else 12)}" cy="{y + 12}" r="9" fill="{G}"/>'


figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    station(14, 66, 138, 132, "Trial"),
    fade(0.2, slip(46, 100, "op", 74, 52)),
    pop(0.7, mark(83, 176, True, 13)),
    station(208, 66, 138, 132, "Chain", CORAL),
    fade(1.0, slip(240, 100, "op", 74, 52)),
    pop(1.5, mark(277, 176, False, 13)),
    fade(1.1, arrow(158, 130, 202, 130)),
    pop(1.3, toggle(157, 98, False)),
    txt(180, 42, "Same operation, different answer", 15, LW, weight=600),
    caption(1.8, "What did the check read?", y=244),
])

# ---------- card 2: passes the trial, fails on chain ----------
c = 2
t_try, t_pass = T(c, "tries each", 0.5), T(c, "every one passes", 2.0)
t_pack, t_fail = T(c, "packs them", 3.2), T(c, "a check fails", 4.6)
t_undone, t_pays = T(c, "is undone", 5.6), T(c, "still pays", 6.8)
xs = [30 + i * 62 for i in range(5)]
body = [station(12, 8, 336, 96, "Bundler's trial")]
for i, x in enumerate(xs):
    body.append(pop(t_try + i * 0.12, slip(x, 36, "Mallory", 56)))
    body.append(pop(t_pass + i * 0.12, mark(x + 28, 90, True, 10)))
body.append(station(12, 126, 336, 108, "One transaction on chain"))
for i, x in enumerate(xs):
    body.append(move(t_pack, 0, -118, fade(t_pack, slip(x, 154, "Mallory", 56))))
body.append(shake(t_fail, mark(xs[2] + 28, 212, False, 12)))
for i, x in enumerate(xs):
    if i != 2:
        body.append(pop(t_undone + i * 0.08, mark(x + 28, 212, False, 10)))
body.append(fade(t_undone, txt(336, 145, "all undone", 13, CORAL, "end", weight=600)))
body.append(fade(t_pays, txt(20, 260, "Bundler's gas", 13, MUT, "start")) + fade(t_pays, rect(122, 248, 218, 16, MID, 8)) +
            fade(t_pays, f'<g class="grow" style="--d:{t_pays + 0.2:.2f}s">{rect(122, 248, 138, 16, CORAL, 8)}</g>'))
body.append(caption(t_pays + 0.5, "spent, and nobody repays it", CORAL, 286, 14))
figs["PassThenFail"] = "\n".join(body)

# ---------- card 4: the shop sign ----------
c = 4
t_call, t_open = T(c, "phones", 0.4), T(c, "is open", 1.4)
t_drive, t_change = T(c, "drives", 2.4), T(c, "cannot change", 3.8)
t_flip, t_waste = T(c, "flip the sign", 5.4), T(c, "trip is wasted", 7.0)


def shop(sign, col, ink):
    return rect(266, 92, 78, 40, col, 8) + txt(305, 118, sign, 15, ink, weight=600)


body = [
    rect(250, 62, 100, 128, P, 10, MID, 2), txt(300, 82, "Shop", 14, LW, weight=600),
    rect(286, 150, 28, 40, MID, 4),
    out(t_flip, shop("OPEN", LIME, G)) + fade(t_flip + 0.3, shop("CLOSED", CORAL, INK)),
    line(20, 214, 346, 214, MID, 4),
]
van = (rect(150, 176, 56, 28, LW, 6) + rect(192, 164, 24, 40, LW, 6) + f'<circle cx="164" cy="208" r="8" fill="{MUT}"/><circle cx="202" cy="208" r="8" fill="{MUT}"/>'
       + txt(178, 195, "courier", 12, G, weight=600))
body.append(move(t_drive, -136, 0, van))
body.append(pop(t_call, rect(20, 46, 120, 30, P, 15, LW, 2) + txt(80, 66, "Are you open?", 13, LW)))
body.append(pop(t_open, rect(150, 20, 70, 30, LIME, 15) + txt(185, 40, "Yes.", 14, G, weight=600)))
body.append(fade(t_change, txt(128, 244, "good only if it stays true", 13, MUT)))
body.append(shake(t_waste, mark(236, 186, False, 13)))
body.append(caption(t_waste + 0.3, "A changed answer wastes the trip.", CORAL))
figs["ShopSign"] = "\n".join(body)

# ---------- card 5: short checks ----------
c = 5
t_paid, t_junk = T(c, "not for phone calls", 1.2), T(c, "runs for ages", 2.6)
t_limit, t_cap = T(c, "bundlers limit", 4.4), T(c, "below", 6.0)
cap = N("cap.verification_gas")
body = [
    txt(20, 34, "Free work for the bundler", 15, LW, "start", weight=600),
    fade(0.3, txt(20, 80, "short check", 13, MUT, "start")),
    f'<g class="grow" style="--d:0.60s">{rect(20, 88, 70, 22, LIME, 6)}</g>',
    pop(t_paid, mark(108, 99, True)),
    fade(t_junk, txt(20, 148, "junk that runs and runs", 13, MUT, "start")),
    fade(t_junk, f'<g class="grow" style="--d:{t_junk + 0.1:.2f}s">{rect(20, 156, 320, 22, CORAL, 6)}</g>'),
    fade(t_limit, line(264, 58, 264, 202, LW, 3, dash=True)),
    fade(t_cap, txt(264, 226, f"limit: below {cap:,} gas", 13, LW, weight=600)),
    shake(t_cap + 0.3, mark(322, 190, False)),
    caption(t_cap + 0.7, "Over the limit: not accepted."),
]
figs["ShortChecks"] = "\n".join(body)

# ---------- card 6: two phases ----------
c = 6
t_check, t_rules = T(c, "is checked", 1.0), T(c, "new rules cover", 2.8)
t_pay, t_any = T(c, "bound to pay", 4.6), T(c, "do anything", 6.4)
body = [station(12, 30, 160, 186, "1. Validate"), station(188, 30, 160, 186, "2. Execute")]
for i, who in enumerate(["Alice", "Bob"]):
    y = 66 + i * 52
    body.append(fade(0.3 + i * 0.2, slip(34, y, who, 64)))
    body.append(pop(t_check + i * 0.25, mark(132, y + 21, True)))
    body.append(move(t_any, -176, 0, fade(t_any, slip(236, y, who, 64))))
body.append(fade(t_rules, rect(20, 56, 144, 112, "none", 10, LIME, 3, dash=True)))
body.append(fade(t_rules, txt(92, 190, "rules apply here", 13, LIME, weight=600)))
body.append(pop(t_pay, rect(40, 224, 104, 28, LIME, 14) + txt(92, 243, "will pay", 13, G, weight=600)))
body.append(fade(t_any, txt(268, 190, "anything goes", 13, LW, weight=600)))
body.append(caption(t_any + 0.4, "Only the check is fenced."))
figs["TwoPhases"] = "\n".join(body)

# ---------- card 7: one flip ----------
c = 7
t_alice, t_three = T(c, "pays bob", 0.8), T(c, "three of", 1.8)
t_switch, t_trial = T(c, "shared switch", 2.8), T(c, "passes all four", 4.0)
t_flip, t_undone = T(c, "flips the switch", 5.6), T(c, "bundle was undone", 8.0)
t_too, t_gas = T(c, "payment too", 9.4), T(c, "burned", 10.6)
rows = [("Alice", LW), ("Mallory 1", LW), ("Mallory 2", LW), ("Mallory 3", LW)]
assert len(rows) == N("flip.ops")
body = [txt(70, 20, "one bundle", 13, MUT), txt(284, 20, "Mallory's switch", 13, MUT)]
for i, (who, col) in enumerate(rows):
    y = 32 + i * 46
    d = t_alice - 0.4 if i == 0 else t_three + (i - 1) * 0.15
    body.append(fade(max(0.2, d), rect(14, y, 112, 38, col, 7) + txt(70, y + 24, who + (" pays Bob" if i == 0 else ""), 12 if i == 0 else 13, G, weight=600)))
    if i:
        body.append(fade(t_switch + (i - 1) * 0.1, arrow(128, y + 19, 246, 90, MUT, 2, dash=True)))
    body.append(out(t_undone, pop(t_trial + i * 0.12, mark(146 if i == 0 else 146, y + 19, True, 10))))
    body.append(fade(t_undone + 0.35, mark(146, y + 19, False, 10)) if i else fade(t_too, mark(146, y + 19, False, 10)))
body.append(rect(252, 62, 64, 58, P, 10, MID, 2))
body.append(out(t_flip, toggle(261, 79, True)) + fade(t_flip + 0.3, toggle(261, 79, False)))
body.append(fade(t_flip, txt(284, 140, "one write", 13, CORAL, weight=600)))
body.append(fade(t_undone, txt(258, 186, "all undone", 16, CORAL, weight=600, head=True)))
body.append(fade(t_too, txt(258, 208, "Bob gets nothing", 13, MUT)))
body.append(pop(t_gas, rect(40, 230, 280, 32, CORAL, 8) + txt(180, 251, f"gas burned in our test: {N('flip.burnt_gas'):,}", 14, INK, weight=600)))
body.append(caption(t_gas + 0.5, "The bundler is not repaid."))
figs["OneFlip"] = "\n".join(body)

# ---------- card 8: storage fence ----------
c = 8
t_fence, t_own = T(c, "fence around", 1.4), T(c, "own storage", 3.0)
t_tied, t_bal = T(c, "slots elsewhere", 4.8), T(c, "token balance", 6.4)
t_out = T(c, "outside the fence", 8.0)
body = [
    fade(t_fence, rect(10, 46, 214, 196, "none", 14, LIME, 3, dash=True)),
    fade(t_fence, txt(117, 34, "a check may read", 14, LIME, weight=600)),
    station(22, 60, 190, 70, "This account"),
    fade(0.3, rect(34, 88, 166, 30, MID, 6) + txt(117, 108, "its owner key", 13, LW)),
    pop(t_own, mark(200, 76, True)),
    fade(t_tied - 0.3, station(22, 142, 190, 90, "A token contract")),
    fade(t_tied, rect(34, 170, 166, 24, MID, 6) + txt(117, 187, "balance of this account", 12, LW)),
    pop(t_bal, mark(200, 158, True)),
    fade(t_tied, rect(34, 200, 166, 24, G, 6, MID) + txt(117, 217, "balance of Bob", 12, MUT)),
    rect(240, 92, 108, 92, P, 10, CORAL, 2),
    txt(294, 114, "shared switch", 13, LW, weight=600),
    toggle(271, 130, True),
    txt(294, 174, "Mallory's", 12, MUT),
    shake(t_out, mark(294, 208, False, 13)),
    fade(t_out, txt(294, 238, "outside", 13, CORAL, weight=600)),
    caption(t_out + 0.4, "One account, its own slots.", fs=14),
]
figs["StorageFence"] = "\n".join(body)

# ---------- card 9: the block moved ----------
c = 9
t_exact, t_pass = T(c, "exact block number", 1.6), T(c, "pass in the trial", 3.2)
t_later, t_block = T(c, "one block later", 4.6), T(c, "rules block", 6.0)
t_time = T(c, "number time", 8.0)
body = [
    fade(t_exact, rect(24, 12, 312, 34, P, 8, MID, 2) + txt(180, 34, f"require(block.number == {N('exact.trial_block')})", 13, LW, code=True)),
    fade(0.5, station(24, 60, 144, 108, "Trial")),
    fade(0.5, txt(96, 106, f"block {N('exact.trial_block')}", 14, LW, weight=600)),
    pop(t_pass, mark(96, 140, True, 13)),
    fade(t_later - 0.2, station(192, 60, 144, 108, "On chain", CORAL)),
    fade(t_later, txt(264, 106, f"block {N('exact.chain_block')}", 14, LW, weight=600)),
    shake(t_later + 0.3, mark(264, 140, False, 13)),
    fade(t_later, arrow(170, 114, 190, 114)),
    fade(t_block, txt(180, 196, "blocked in validation", 14, CORAL, weight=600)),
]
for i, (name, d) in enumerate([("NUMBER", t_time - 0.4), ("TIMESTAMP", t_time), ("BASEFEE", t_time + 0.8)]):
    x = 24 + i * 108
    body.append(pop(max(t_block, d), rect(x, 210, 96, 30, CORAL, 7) + txt(x + 48, 230, name, 13, INK, code=True, weight=600)))
body.append(caption(t_time + 1.4, "The surroundings change by themselves.", fs=14))
figs["BlockMoved"] = "\n".join(body)

# ---------- card 10: hand back the deadline ----------
c = 10
t_not, t_ret = T(c, "does not read", 2.2), T(c, "returns a time window", 4.0)
t_ep, t_bun = T(c, "entrypoint enforces", 6.4), T(c, "bundler reads", 8.4)
t_drop = T(c, "drops an operation", 9.6)


def code(y, s, d, col=LW, x=22):
    return fade(d, txt(x, y, s, 13, col, "start", code=True))


body = [
    rect(8, 8, 344, 152, P, 12, MID),
    code(32, "// refused: reads the clock", t_not, MUT),
    code(52, "if (block.timestamp > deadline)", t_not, CORAL),
    code(70, "return 1;", t_not, CORAL, 53),
    code(100, "// allowed: hands back a window", t_ret, MUT),
    code(120, "return ERC4337Utils.packValidationData(", t_ret, LIME),
    code(138, "signed, 0, deadline);", t_ret, LIME, 53),
    fade(t_ep, line(30, 214, 330, 214, LW)),
    fade(t_ep, line(212, 196, 212, 232, LIME, 4)),
    fade(t_ep, txt(212, 188, "deadline", 13, LIME, weight=600)),
    pop(t_ep + 0.3, mark(120, 214, True)),
    fade(t_ep + 0.3, txt(120, 248, "accepted", 13, LW)),
    pop(t_ep + 0.9, mark(286, 214, False)),
    fade(t_ep + 0.9, txt(286, 248, "refused", 13, CORAL)),
    fade(t_bun, txt(180, 282, "EntryPoint and bundler both check it", 14, LIME, weight=600)),
]
figs["ReturnDeadline"] = "\n".join(body)

# ---------- card 11: three checks and a gap ----------
c = 11
t_arr, t_bef = T(c, "on arrival", 1.6), T(c, "again before", 2.8)
t_all, t_free = T(c, "whole bundle", 4.2), T(c, "costs no gas", 5.6)
t_act, t_land = T(c, "act after", 7.4), T(c, "bundle lands", 8.8)
t_gap = T(c, "close that gap", 10.4)
body = [line(30, 112, 330, 112, MID, 4)]
for i, (x, top, bottom, d) in enumerate([(48, "arrival", "check 1", t_arr), (128, "bundling", "check 2", t_bef), (208, "bundle", "check 3", t_all)]):
    body.append(fade(d, txt(x, 70, top, 13, LW, weight=600) + txt(x, 144, bottom, 12, MUT)))
    body.append(pop(d + 0.2, mark(x, 112, True, 14)))
body.append(fade(t_free, txt(128, 180, "caught here: no gas paid", 13, LIME, weight=600)))
body.append(fade(t_free, line(48, 162, 208, 162, LIME, 3)))
body.append(fade(t_act, txt(264, 30, "Mallory's write", 13, CORAL, weight=600)) + fade(t_act, arrow(264, 40, 264, 100, CORAL, 4)))
body.append(fade(t_land - 0.4, txt(320, 70, "chain", 13, LW, weight=600)))
body.append(shake(t_land, mark(320, 112, False, 14)))
body.append(fade(t_gap, rect(226, 190, 122, 30, CORAL, 7) + txt(287, 210, "the gap", 14, INK, weight=600)))
body.append(fade(t_gap, line(240, 128, 254, 188, CORAL, 2, dash=True)) + fade(t_gap, line(300, 128, 310, 188, CORAL, 2, dash=True)))
body.append(caption(t_gap + 0.4, "Another test cannot see the future."))
figs["ThreeChecks"] = "\n".join(body)

# ---------- card 12: the price of breaking ----------
c = 12
n = N("mallory.ops")
t_one, t_break = T(c, "one write", 0.8), T(c, "breaks a hundred", 2.2)
t_own, t_many = T(c, "only its own", 4.2), T(c, "takes a hundred writes", 6.2)
t_gas, t_cheap = T(c, "five thousand", 7.8), T(c, "stops being cheap", 9.6)


def grid(y0, fill, delay=None, step=0.0):
    cells = []
    for i in range(n):
        x, y = 20 + (i % 20) * 16, y0 + (i // 20) * 14
        r = rect(x, y, 13, 11, fill, 2)
        cells.append(r if delay is None else fade(delay + i * step, r))
    return "".join(cells)


body = [
    txt(20, 20, "Shared switch", 14, LW, "start", weight=600),
    fade(t_one, txt(340, 20, f"{N('shared.writes')} write", 14, CORAL, "end", weight=600)),
    grid(30, LIME),
    fade(t_break, grid(30, CORAL)),
    txt(20, 130, "Each reads only itself", 14, LW, "start", weight=600),
    fade(t_many, txt(340, 130, f"{N('own.writes_for_all')} writes", 14, CORAL, "end", weight=600)),
    fade(t_own, grid(140, LIME)),
    grid(140, CORAL, t_many, 0.012),
    fade(t_gas, txt(180, 234, f"{N('shared.write_gas'):,} gas  vs  {N('own.write_gas'):,} gas", 15, LW, weight=600)),
    fade(t_gas, txt(180, 254, "least cost to break all, toy model", 12, MUT)),
    caption(t_cheap, "Breaking many now costs many."),
]
figs["PriceOfBreaking"] = "\n".join(body)

# ---------- card 13: the stake ----------
c = 13
t_fac, t_pm = T(c, "a factory", 0.3), T(c, "a paymaster", 2.0)
t_stake, t_day = T(c, "lock a stake", 6.0), T(c, "at least a day", 7.6)
t_fine, t_cost = T(c, "never taken", 8.8), T(c, "throwaway", 10.4)
body = []
for i, who in enumerate(["Alice", "Bob", "Carol"]):
    y = 40 + i * 52
    body.append(fade(0.2 + 0.1 * i, rect(12, y, 62, 32, LW, 7) + txt(43, y + 21, who, 13, G, weight=600)))
    body.append(fade(t_fac, arrow(76, y + 16, 118, 108, MUT, 2)))
body.append(fade(t_fac, rect(122, 54, 104, 46, P, 8, LW, 2) + txt(174, 82, "factory", 14, LW, weight=600)))
body.append(fade(t_pm, rect(122, 114, 104, 46, P, 8, LW, 2) + txt(174, 142, "paymaster", 14, LW, weight=600)))
body.append(rect(248, 30, 100, 170, P, 12, MID, 2) + txt(298, 52, "EntryPoint", 13, LW, weight=600))


def lock(x, y):
    return (f'<path d="M{x + 10} {y + 18} v-8 a12 12 0 0 1 24 0 v8" fill="none" stroke="{LIME}" stroke-width="4"/>'
            + rect(x, y + 16, 44, 34, LIME, 6) + f'<circle cx="{x + 22}" cy="{y + 33}" r="5" fill="{G}"/>')


body.append(pop(t_stake, lock(276, 70) + txt(298, 140, "stake", 14, LIME, weight=600)))
body.append(fade(t_stake, arrow(228, 108, 268, 108, LIME)))
body.append(fade(t_day, txt(298, 164, f"locked {N('rep.unstake_days')} day", 12, LW) + txt(298, 180, "or more", 12, LW)))
body.append(fade(t_fine, txt(180, 232, "never taken as a fine", 14, LW, weight=600)))
body.append(caption(t_cost, "A new identity means a new stake."))
figs["LockedStake"] = "\n".join(body)

# ---------- card 14: the score ----------
c = 14
t_count, t_land = T(c, "counts how often", 1.0), T(c, "operations land", 2.8)
t_never, t_thr = T(c, "second check", 4.2), T(c, "a hundred and ten", 6.4)
t_ban, t_once = T(c, "it is banned", 8.6), T(c, "sink a built bundle", 10.4)
thr, ban = N("rep.throttled_at"), N("rep.banned_at")
X = lambda v: 24 + v * 312 / 600
body = [
    fade(t_count, txt(90, 34, "seen", 14, LW, weight=600) + rect(40, 44, 100, 30, MID, 8)),
    fade(t_land, txt(270, 34, "landed", 14, LW, weight=600) + rect(220, 44, 100, 30, MID, 8)),
    fade(t_never, txt(270, 65, "0", 16, CORAL, weight=600)),
    fade(t_never, txt(90, 65, "rising", 14, LW)),
    txt(180, 108, "a paymaster whose operations keep failing", 13, MUT),
    rect(24, 140, X(thr) - 24, 30, LIME, 4),
    rect(X(thr), 140, X(ban) - X(thr), 30, LW, 0),
    rect(X(ban), 140, 336 - X(ban), 30, CORAL, 4),
    txt((24 + X(thr)) / 2, 160, "OK", 13, G, weight=600),
    txt((X(thr) + X(ban)) / 2, 160, "throttled", 13, G, weight=600),
    txt((X(ban) + 336) / 2, 160, "banned", 12, INK, weight=600),
]
tri = f'<path d="M{X(ban):g} 174 l-8 14 h16 z" fill="{LW}"/>'
body.append(g("move", t_thr, g("move", t_ban, tri, f";--dx:{X(thr) - X(ban):g}px;--dy:0px"), f";--dx:{X(0) - X(thr):g}px;--dy:0px"))
body.append(fade(t_thr, txt(X(thr), 206, str(thr), 15, LW, weight=600)) + fade(t_thr + 0.2, txt(X(thr) + 4, 230, f"{N('rep.bundle_count')} per bundle", 13, MUT)))
body.append(fade(t_ban, txt(X(ban), 206, str(ban), 15, CORAL, weight=600)) + fade(t_ban + 0.2, txt(X(ban), 230, "none", 13, MUT)))
body.append(shake(t_once, rect(30, 242, 300, 24, CORAL, 6) + txt(180, 259, "sinks a built bundle: banned at once", 13, INK, weight=600)))
body.append(caption(t_once + 1.0, "Counts fade hourly, so bans wear off.", y=286, fs=14))
figs["ScoreBar"] = "\n".join(body)

# ---------- card 15: who enforces ----------
c = 15
t_ep, t_bun = T(c, "does not enforce", 1.0), T(c, "bundlers do", 2.4)
t_trace, t_acc = T(c, "tracing", 3.6), T(c, "accepted a check", 5.4)
t_drop, t_test = T(c, "drops it", 8.0), T(c, "is not enough", 9.8)
body = [
    fade(0.3, rect(90, 10, 180, 46, LW, 8) + txt(180, 30, "a check that reads", 13, G, weight=600) + txt(180, 48, "block.timestamp", 13, G, code=True, weight=600)),
    station(12, 90, 160, 120, "EntryPoint"),
    station(188, 90, 160, 120, "Bundler"),
    fade(t_ep, txt(92, 136, "no rules here", 13, MUT)),
    fade(t_bun, txt(268, 136, "rules live here", 13, LIME, weight=600)),
    fade(t_trace, txt(268, 154, "traces each check", 12, MUT)),
    fade(t_acc - 0.3, arrow(130, 58, 92, 86)),
    pop(t_acc, mark(92, 180, True, 14)),
    fade(t_acc, txt(92, 232, "accepts it", 14, LIME, weight=600)),
    fade(t_drop - 0.3, arrow(230, 58, 268, 86)),
    shake(t_drop, mark(268, 180, False, 14)),
    fade(t_drop, txt(268, 232, "drops it", 14, CORAL, weight=600)),
    caption(t_test, "Passing on chain is not being sendable.", fs=14),
]
figs["WhoEnforces"] = "\n".join(body)

# ---------- card 16: slipped ahead ----------
c = 16
t_write, t_sink = T(c, "own account", 1.2), T(c, "sink it", 3.4)
t_many, t_ahead = T(c, "breaking many", 5.4), T(c, "nothing ahead", 7.4)
body = [txt(180, 22, "order inside one block", 13, MUT)]
body.append(rect(40, 34, 280, 196, P, 12, MID, 2))
body.append(fade(0.3, rect(56, 46, 248, 34, MID, 8) + txt(180, 68, "other transaction", 13, MUT)))
body.append(g("move", t_write, fade(t_write, rect(56, 88, 248, 40, CORAL, 8) + txt(180, 113, "Mallory writes own account", 13, INK, weight=600)), ";--dx:120px;--dy:0px"))
bundle = rect(56, 136, 248, 80, G, 8, LW, 2) + txt(180, 156, "the bundle", 13, LW, weight=600)
body.append(fade(0.5, bundle))
for i, who in enumerate(["Mallory", "Alice", "Bob", "Carol"]):
    x = 64 + i * 60
    body.append(fade(0.6, rect(x, 166, 54, 42, LW, 6) + txt(x + 27, 182, who, 12, G, weight=600)))
body.append(shake(t_sink, mark(91, 196, False, 9)))
for i in range(1, 4):
    x = 64 + i * 60
    body.append(fade(t_sink + 0.3 + i * 0.1, rect(x, 166, 54, 42, MID, 6) + txt(x + 27, 182, ["Alice", "Bob", "Carol"][i - 1], 12, MUT, weight=600)
                     + txt(x + 27, 200, "undone", 12, CORAL, weight=600)))
body.append(fade(t_many, txt(180, 252, "one write breaks one operation, and its bundle", 13, LW)))
body.append(caption(t_ahead, "Land the bundle with nothing in front.", fs=14))
figs["SlippedAhead"] = "\n".join(body)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    open(os.path.join(OUT, name + ".astro"), "w").write(svg + "\n")
print("wrote", len(figs))
