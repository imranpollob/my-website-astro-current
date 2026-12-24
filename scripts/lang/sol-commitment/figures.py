"""Generate the sol-commitment short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sol-commitment/figures.py \
           src/components/shorts/figures/sol-commitment
Slots, heights, parents, balances and the fuzz counts come from sims/; stake comes from
sims/votes.py. Animation timings come from the narration's word timings in
public/shorts/sol-commitment/audio/manifest.json; without it, placeholders are used.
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
    import votes  # noqa: E402
from _chain import NOT_AVAILABLE, SKIPPED, get_block  # noqa: E402

OUT = sys.argv[1]
SLUG = "sol-commitment"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
FUZZ = dict(line.split() for line in open(os.path.join(HERE, "sims", "fuzz.out")).read().split("\n") if line)
N_DEP, N_REV, N_REV_FINAL = int(FUZZ["deposits"]), int(FUZZ["reversed_processed"]), int(FUZZ["reversed_finalized"])
BLOCKS, SKIPS = story.BLOCKS, story.SKIPPED_SLOTS
SLOT = {s.number: s for s in story.SLOTS}
ALICE_AMT, BOB_AMT = story.ALICE[1], story.BOB[1]
GOOD = story.run("finalized")

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [ln.split("title:", 1)[1].strip().strip('"') for ln in open(YML).read().split("\n") if re.match(r"  (- |  )title:", ln)]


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


def out(d, inner):
    return g("out", d, inner)


def gone(d, inner):
    return g("gone", d, inner)


def move(d, dx, dy, inner):
    """Starts offset by (dx, dy), shows from time d and slides to its place."""
    return fade(d, g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, color, way="right"):
    pts = dict(right="l-8 -5 v10", left="l8 -5 v10", down="l-5 -8 h10", up="l-5 8 h10")[way]
    return f'<path d="M{x:g} {y:g} {pts} z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=13, fill=P, code=False, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def cross(x, y, r=8, color=CORAL, w=3.5):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 8:g} {y:g} l6 7 l11 -13" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


BW, BH = 50, 46


def sx(i):
    """Left edge of the i-th of six slot boxes across the card."""
    return 10 + i * 58


def block(x, y, number, state="final", note="", w=BW, h=BH):
    """state: final (certified), seen (processed only), empty (skipped), plain."""
    fill, stroke, ink, dash = {"final": (LIME, LIME, G, False), "seen": (P, LW, LW, True),
                               "empty": (G, CORAL, CORAL, True), "plain": (P, LW, LW, False)}[state]
    body = rect(x, y, w, h, fill, 7, stroke, 2, dash) + txt(x + w / 2, y + 19, number, 14, ink, weight=600)
    if note:
        body += txt(x + w / 2, y + 36, note, 12, ink, weight=600)
    return body


figs = {}

# 1 Cover: the slot line, Alice's block skipped, Bob's block final.
cov = []
for i, n in enumerate(range(101, 107)):
    s = SLOT[n]
    state = "final" if s.final else "empty"
    note = f"+{ALICE_AMT}" if n == 103 else f"+{BOB_AMT}" if n == 105 else ""
    cov.append(block(sx(i), 76, n, state, note))
    if i:
        cov.append(line(sx(i) - 8, 99, sx(i), 99, MID, 2))
figs["Cover"] = "\n".join([
    txt(180, 36, "one slot line, two deposits", 15, LW, weight=600),
    txt(180, 62, "slots", 12),
    "".join(cov),
    line(sx(2) + 25, 126, sx(2) + 25, 150, CORAL, 2.5), head(sx(2) + 25, 154, CORAL, "down"),
    line(sx(4) + 25, 126, sx(4) + 25, 150, LIME, 2.5), head(sx(4) + 25, 154, LIME, "down"),
    pill(24, 158, 150, 58, "", CORAL), txt(99, 182, "Alice: seen", 14, LW, weight=600), txt(99, 204, "then skipped", 14, CORAL, weight=600),
    pill(188, 158, 150, 58, "", LIME), txt(263, 182, "Bob: seen", 14, LW, weight=600), txt(263, 204, "then final", 14, LIME, weight=600),
    txt(180, 256, "when can the money be spent?", 16, LIME, weight=600),
])

# 2 The puzzle: the watcher credits, then the block is not there.
a, b = T(2, "Alice sends", 0.3), T(2, "token account", 3.0)
c, d = T(2, "The watcher sees", 5.0), T(2, "adds fifty", 7.0)
e, f = T(2, "that block is not", 9.0), T(2, "No error", 11.0)
h = T(2, "What happened", 13.0)
figs["VanishedDeposit"] = "\n".join([
    fade(a, pill(10, 14, 92, 40, "Alice", LW)),
    drawn("M102 34 H150", a + 0.4, LIME), fade(a + 0.9, head(156, 34, LIME)),
    fade(a + 0.4, txt(129, 24, f"{ALICE_AMT} USDC", 12, LIME, weight=600)),
    up(b, pill(160, 14, 190, 40, "Alice's token account", LIME, LW, 13)),
    fade(c, txt(70, 104, "new block", 13)),
    pop(c + 0.2, block(32, 112, 103, "plain", f"+{ALICE_AMT}", 76, 56)),
    fade(e, rect(29, 109, 82, 62, G, 9) + block(32, 112, 103, "empty", f"+{ALICE_AMT}", 76, 56)),
    fade(c + 0.4, pill(134, 122, 76, 36, "watcher", LW)),
    drawn("M108 140 H128", c + 0.6, LW), fade(c + 0.9, head(133, 140, LW)),
    drawn("M210 140 H232", d, LW), fade(d + 0.4, head(238, 140, LW)),
    fade(d - 0.3, rect(240, 100, 110, 82, P, 10, LW) + txt(295, 121, "exchange books", 12) + txt(295, 141, "Alice", 13, LW)),
    fade(d - 0.3, out(d, txt(295, 169, "0", 22, LW, weight=600))), fade(d + 0.3, txt(295, 169, ALICE_AMT, 22, LIME, weight=600)),
    fade(e + 0.3, txt(70, 190, "not in the chain", 13, CORAL, weight=600)),
    up(f, pill(70, 208, 220, 34, "no error said it failed", MID, MUT, 13)),
    pop(h, txt(180, 278, f"books say {ALICE_AMT}. the chain says 0.", 15, CORAL, weight=600)),
])

# 4 Seen is not settled: pencil then ink.
a, b = T(4, "score written in pencil", 0.5), T(4, "rubbed out", 3.5)
c, d = T(4, "judges sign", 6.0), T(4, "seen first", 10.0)
e = T(4, "which one", 13.0)


def row(y, word, stroke, ink, dash):
    return rect(96, y, 254, 42, P, 8, stroke, 2, dash) + txt(112, y + 27, word, 15, ink, anchor="start", weight=600)


figs["PencilInk"] = "\n".join([
    pill(10, 92, 66, 74, "", LW), txt(43, 126, "exchange", 12, LW, weight=600), txt(43, 144, "watcher", 12, LW, weight=600),
    txt(223, 30, "deposit account", 13),
    fade(a, row(48, f"+{BOB_AMT}  in pencil", MUT, MUT, True)),
    drawn("M112 70 H210", b, CORAL, 4), fade(b + 0.3, txt(336, 75, "rubbed out", 13, CORAL, anchor="end", weight=600)),
    fade(a + 0.6, row(128, f"+{BOB_AMT}  in pencil", MUT, MUT, True)),
    fade(c, row(128, f"+{BOB_AMT}  in ink", LIME, LIME, False)),
    pop(c + 0.3, txt(318, 156, "✓", 20, LIME, weight=600)),
    drawn("M76 118 L94 76", a + 0.2, MID), drawn("M76 142 L94 148", a + 0.8, MID),
    up(d, pill(52, 208, 104, 36, "seen", MUT, MUT, 15, P, dash=True)),
    drawn("M160 226 H200", d + 0.6, LIME, 3), fade(d + 1.0, head(208, 226, LIME)),
    up(d + 0.9, pill(212, 208, 104, 36, "settled", LIME, G, 15, LIME)),
    caption("which one are you reading?", e),
])

# 5 Time is cut into slots.
a, b = T(5, "short windows", 1.0), T(5, "the leader may make", 4.0)
c, d = T(5, "two hundred milliseconds", 8.0), T(5, "Each slot has a number", 12.0)
parts = [fade(a, txt(180, 34, "time", 13) + line(10, 46, 340, 46, MID, 2) + head(350, 46, MID))]
for i, n in enumerate(range(100, 106)):
    parts.append(fade(a + 0.25 * i, rect(sx(i), 110, BW, 70, "none", 8, MID, 2, True)))
    parts.append(fade(b + 0.2 * i, txt(sx(i) + 25, 96, "leader", 12)))
    parts.append(move(b + 0.4 + 0.45 * i, 0, -40, rect(sx(i) + 5, 118, 40, 40, LIME, 6)))
    parts.append(fade(d + 0.2 * i, txt(sx(i) + 25, 174, n, 13, LW, weight=600)))
parts += [
    fade(c, line(sx(0), 196, sx(0) + BW, 196, LIME, 3) + line(sx(0), 190, sx(0), 202, LIME, 3) + line(sx(0) + BW, 190, sx(0) + BW, 202, LIME, 3)),
    fade(c, txt(10, 222, "one slot: aims for 200 ms", 14, LIME, anchor="start", weight=600)),
    fade(c + 1.0, txt(10, 244, "at the time of writing", 12, MUT, anchor="start")),
    caption("slot numbers only go up", d + 0.6),
]
figs["SlotLine"] = "\n".join(parts)

# 6 Some slots stay empty: twelve slots, nine blocks.
a, b = T(6, "end with no block", 0.6), T(6, "leader may be offline", 2.0)
c, d = T(6, "not accepted", 3.5), T(6, "slot number still", 5.0)
e, f = T(6, "block height", 7.0), T(6, "twelve slots", 10.0)
h = T(6, "expiry counts blocks", 13.0)
parts = [txt(10, 18, "slot", 12, LW, anchor="start", weight=600), txt(350, 18, "h = block height", 12, MUT, anchor="end")]
for i, n in enumerate(range(100, 112)):
    x, y = sx(i % 6), 28 + (i // 6) * 100
    s = SLOT[n]
    parts.append(fade(0.15 * i, block(x, y, n, "plain")))
    if not s.final:
        when = b if not s.made else c
        why = "offline" if not s.made else "skipped"
        parts.append(fade(when, rect(x, y, BW, BH, G, 7) + block(x, y, n, "empty", why)))
        parts.append(fade(e + 0.12 * i, txt(x + 25, y + 66, "h: none", 12, CORAL)))
    else:
        parts.append(fade(e + 0.12 * i, txt(x + 25, y + 66, f"h {BLOCKS[n].height}", 12, LIME, weight=600)))
parts += [
    pop(f, pill(40, 214, 280, 32, f"{len(story.SLOTS)} slots, {len(BLOCKS)} blocks (toy run)", LIME, LW, 14)),
    caption("blockhash age counts blocks, not slots", h, LIME, 278, 14),
]
figs["EmptySlots"] = "\n".join(parts)

# 7 Every read says how sure: two reads of the same node.
a, b = T(7, "ask a node", 0.5), T(7, "commitment level", 2.5)
c, d = T(7, "Processed means", 4.0), T(7, "still be skipped", 7.0)
e, f = T(7, "Finalized means", 9.0), T(7, "answer differently", 12.0)
h = T(7, "streaming tags", 15.0)
figs["CommitmentLevels"] = "\n".join([
    pill(130, 10, 100, 40, "node N1", LW),
    fade(a, txt(180, 68, "Bob's balance?", 14, LW, weight=600)),
    fade(b, drawn("M160 76 L92 100", b, MID) + drawn("M200 76 L268 100", b, MID)),
    up(c, pill(16, 104, 156, 34, "processed", LW, LW, 14, P, dash=True)),
    fade(c + 0.4, rect(16, 144, 156, 58, P, 8) + txt(94, 168, "block run here", 12) + txt(94, 192, f"+{BOB_AMT}", 20, LW, weight=600)),
    fade(d, txt(94, 222, "can still be skipped", 13, CORAL, weight=600)),
    up(e, pill(188, 104, 156, 34, "finalized", LIME, G, 14, LIME)),
    fade(e + 0.4, rect(188, 144, 156, 58, P, 8) + txt(266, 168, "has a certificate?", 12)),
    out(f + 1.4, fade(e + 0.6, txt(266, 192, "not yet: 0", 15, MUT, weight=600))),
    fade(f + 1.8, txt(266, 192, f"yes: +{BOB_AMT}", 18, LIME, weight=600)),
    fade(e + 1.2, txt(266, 222, "certified by votes", 13, LIME, weight=600)),
    caption("say which level on every read", f + 0.4, LIME, 262),
    fade(h, txt(180, 288, "streams tag each update with its level", 12, MUT)),
])

# 8 A certificate: stake voting.
a, b = T(8, "votes straight", 0.8), T(8, "become a certificate", 3.0)
c, d = T(8, "eighty percent", 6.0), T(8, "sixty percent", 8.0)
e, f = T(8, "one hundred and fifty", 11.0), T(8, "more than a fifth", 14.0)
voters = list(votes.STAKE)
parts = [txt(180, 18, "validators, toy stake in percent", 12)]
for i, v in enumerate(voters):
    x = 40 + i * 70
    parts.append(f'<circle cx="{x}" cy="48" r="21" fill="{P}" stroke="{LW}" stroke-width="2"/>' + txt(x, 46, v, 12, LW, weight=600) + txt(x, 60, votes.STAKE[v], 12, MUT))
ONE = voters[:4]
X0, W100 = 30, 300
acc = 0
for i, v in enumerate(ONE):
    w = W100 * votes.STAKE[v] / 100
    parts.append(move(a + 0.35 * i, 40 + i * 70 - (X0 + acc + w / 2), -64, rect(X0 + acc + 1, 104, w - 2, 22, LIME, 4) + txt(X0 + acc + w / 2, 120, v, 12, G, weight=600)))
    acc += w
total = votes.stake(ONE)
fast_x = X0 + W100 * votes.FAST / 100
parts += [
    rect(X0, 104, W100, 22, "none", 4, MID),
    fade(c, line(fast_x, 94, fast_x, 134, CORAL, 3) + txt(fast_x, 92, f"{votes.FAST}%", 13, CORAL, weight=600)),
    fade(a + 1.6, txt(X0, 144, f"one round: {total}%", 13, LW, anchor="start", weight=600)),
    pop(max(b, c + 0.6), pill(218, 134, 112, 28, "certificate", LIME, G, 13, LIME)),
    up(d, pill(30, 172, 300, 30, f"or {votes.SLOW}% in each of two rounds", LW, LW, 13)),
    up(e, pill(30, 214, 140, 32, "about 150 ms", LIME, LIME, 14)),
    up(f, pill(190, 214, 140, 32, "safe to 20%", CORAL, LW, 14)),
    fade(f + 0.3, txt(180, 266, "undoing needs over 20% of stake cheating", 12, CORAL, weight=600)),
    fade(e + 0.3, txt(180, 288, "mainnet, at the time of writing", 12, MUT)),
]
figs["Certificate"] = "\n".join(parts)

# 9 Confirmed merges into finalized.
a, b = T(9, "may also see confirmed", 0.6), T(9, "sit in the middle", 2.0)
c, d = T(9, "thirty two slots", 4.0), T(9, "Alpenglow replaced", 8.0)
e, f = T(9, "both name one block", 11.0), T(9, "due to be removed", 13.0)
h = T(9, "asks for finalized", 15.0)


def rung(y, w, name, stroke, ink, fill=P):
    return pill(30, y, w, 40, name, stroke, ink, 15, fill)


figs["MergedLevels"] = "\n".join([
    txt(120, 26, "how sure", 12), line(14, 250, 14, 44, MID, 2), head(14, 36, MID, "up"),
    rung(204, 180, "processed", LW, LW),
    # before: three rungs; after: confirmed slides up beside finalized
    fade(0.2, rung(46, 180, "finalized", LIME, G, LIME)),
    during(a, d, rung(124, 180, "confirmed", LW, LW)),
    during(c, d, txt(236, 62, "32 slots of votes", 13, LW, anchor="start") + txt(236, 80, "about 13 s", 13, CORAL, anchor="start", weight=600)),
    during(b, d, txt(222, 149, "in the middle", 13, MUT, anchor="start")),
    move(d, 0, 34, rect(30, 90, 180, 36, P, 8, LIME) + txt(120, 113, "confirmed", 15, LW, weight=600)),
    fade(d + 0.5, txt(236, 62, "Alpenglow", 13, LIME, anchor="start", weight=600) + txt(236, 80, "about 150 ms", 13, LIME, anchor="start", weight=600)),
    fade(e, f'<path d="M214 46 q12 0 12 14 v4 q0 8 8 8 q-8 0 -8 8 v30 q0 16 -12 16" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
    fade(e + 0.2, txt(242, 112, "same block", 13, LIME, anchor="start", weight=600)),
    drawn("M50 108 H190", f, CORAL, 3),
    fade(f + 0.3, txt(120, 148, "to be removed", 13, CORAL, weight=600)),
    caption("new code: ask for finalized", h, LIME, 282),
])

# 10 A processed block folds away.
a, b = T(10, "got a block", 1.0), T(10, "Alice's transfer was", 3.5)
c, d = T(10, "no certificate", 5.5), T(10, "next block builds", 8.0)
e, f = T(10, "folds away", 11.0), T(10, "showed blocks competing", 14.0)
MY, BY = 164, 56
branch = (line(118, MY + 8, 160, BY + 40, LW, 2, True) + block(160, BY, 103, "seen", f"+{ALICE_AMT}", 70, 56))
figs["FoldingFork"] = "\n".join([
    txt(10, 24, "our node's view", 13, LW, anchor="start", weight=600),
    block(12, MY, 101, "final", "", 50, 46), line(62, MY + 23, 74, MY + 23, LIME),
    block(74, MY, 102, "final", "", 50, 46),
    out(e + 1.0, gone(e, fade(a, branch))),
    fade(e + 1.3, rect(160, BY, 70, 56, "none", 7, CORAL, 2, True) + txt(195, BY + 33, "gone", 14, CORAL, weight=600)),
    during(b, e, txt(240, BY + 24, "Alice's", 13, LW, anchor="start", weight=600) + txt(240, BY + 42, "transfer", 13, LW, anchor="start", weight=600)),
    during(c, e + 0.2, cross(148, BY + 8, 8) + txt(195, BY - 10, "no certificate", 13, CORAL, weight=600)),
    fade(c + 0.6, rect(160, MY, 70, 46, G, 7, CORAL, 2, True) + txt(195, MY + 20, "103", 14, CORAL, weight=600) + txt(195, MY + 37, "skipped", 12, CORAL, weight=600)),
    pop(d, block(266, MY, 104, "final", "", 56, 46)),
    drawn(f"M266 {MY + 34} C232 {MY + 82} 140 {MY + 82} 108 {MY + 52}", d + 0.5, LIME, 3),
    fade(d + 1.1, head(104, MY + 48, LIME, "up")),
    fade(d + 1.1, txt(188, MY + 92, "104 builds on 102", 13, LIME, weight=600)),
    caption("processed was one node's view", f, LIME, 288),
])

# 11 and 12: the walks. A chain strip, the exchange row and the balance.


def books(user, t_in):
    return fade(t_in, rect(10, 178, 340, 92, P, 10, MID) + txt(70, 198, "deposit row", 12) + txt(286, 198, f"{user}'s balance", 12))


def status(label, stroke, ink, fill=P):
    return pill(26, 208, 168, 28, label, stroke, ink, 13, fill)


def bal(v, ink=LW):
    return txt(286, 236, v, 26, ink, weight=600)


a, b = T(11, "node runs the block", 2.0), T(11, "hears of it", 3.5)
c, d = T(11, "pending deposit", 5.5), T(11, "certificate arrives", 9.0)
e, f = T(11, "balance goes up", 11.0), T(11, "row records", 13.0)
seen = block(34, 46, 105, "seen", f"+{BOB_AMT}", 70, 56)
figs["BobLands"] = "\n".join([
    txt(69, 34, "block", 12), txt(269, 34, "watcher", 12),
    pop(a, seen),
    fade(d + 0.3, rect(31, 43, 76, 62, G, 9) + block(34, 46, 105, "final", f"+{BOB_AMT}", 70, 56)),
    pill(226, 52, 86, 44, "watcher", LW),
    drawn("M106 64 H216", b, LW), fade(b + 0.4, head(224, 64, LW) + txt(165, 56, "processed", 13, LW, weight=600)),
    drawn("M106 88 H216", d, LIME, 3), fade(d + 0.4, head(224, 88, LIME) + txt(165, 108, "finalized", 13, LIME, weight=600)),
    pop(d, txt(69, 126, "certificate ✓", 13, LIME, weight=600)),
    drawn("M269 98 V170", c - 0.3, MID), fade(c, head(269, 176, MID, "down")),
    books("Bob", 0.3),
    fade(c, out(e, status("pending: cannot spend", LW, LW))),
    fade(e + 0.3, status("credited ✓", LIME, G, LIME)),
    fade(0.3, out(e, bal(0))), fade(e + 0.3, bal(BOB_AMT, LIME)),
    up(f, txt(180, 262, "slot 105 · finalized · time seen", 12, LW, code=True)),
    caption("credit only after the certificate", f + 0.6, LIME, 290),
])

a, b = T(12, "hears of it", 0.8), T(12, "as pending", 2.0)
c, d = T(12, "later block is finalized", 4.0), T(12, "marks the row dropped", 7.5)
e, f = T(12, "balance never moved", 9.0), T(12, "Keep the row", 12.0)
h = T(12, "explains why", 13.0)
seen = block(34, 46, 103, "seen", f"+{ALICE_AMT}", 70, 56)
assert BLOCKS[104].parent_slot == 102 and GOOD.balance.get("Alice", 0) == 0
figs["AliceDropped"] = "\n".join([
    txt(69, 34, "block", 12), txt(269, 34, "watcher", 12),
    fade(0.3, seen),
    fade(c + 0.4, rect(31, 43, 76, 62, G, 9) + block(34, 46, 103, "empty", "skipped", 70, 56)),
    pill(226, 52, 86, 44, "watcher", LW),
    drawn("M106 64 H216", a, LW), fade(a + 0.4, head(224, 64, LW) + txt(165, 56, "processed", 13, LW, weight=600)),
    pop(c, block(122, 112, 104, "final", "final", 56, 46)),
    fade(c + 0.3, txt(122 - 6, 132, "parent 102", 12, LIME, anchor="end", weight=600)),
    drawn("M178 134 C214 134 250 126 260 102", c + 0.6, LIME, 3), fade(c + 1.1, head(262, 98, LIME, "up")),
    books("Alice", 0.3),
    fade(b, out(d, status("pending: cannot spend", LW, LW))),
    fade(d + 0.3, status("dropped: slot skipped", CORAL, CORAL)),
    fade(0.3, bal(0)),
    pop(e, txt(322, 232, "✓", 18, LIME, weight=600)),
    up(f, txt(180, 262, "slot 103 · seen, then skipped", 12, LW, code=True)),
    caption("nothing to take back", h, LIME, 290),
])

# 13 The policy and the toy count.
a, b = T(13, "pending at processed", 0.6), T(13, "extra wait", 3.0)
c, d = T(13, "ten thousand deposits", 6.0), T(13, "booked one hundred", 9.0)
e = T(13, "finalized booked none", 13.0)
assert N_REV > 0 and N_REV_FINAL == 0
BARW = 230
figs["CreditPolicy"] = "\n".join([
    up(a, pill(12, 12, 160, 40, "processed: pending", LW, LW, 13, P, dash=True)),
    drawn("M174 32 H184", a + 0.5, LIME),
    up(a + 0.6, pill(188, 12, 160, 40, "finalized: credit", LIME, G, 13, LIME)),
    fade(b, txt(180, 76, "the wait: a fraction of a second", 13, LIME, weight=600)),
    fade(c, rect(10, 92, 340, 160, P, 10, MID) + txt(180, 112, f"toy model: {N_DEP:,} deposits", 13, LW, weight=600)
         + txt(180, 130, "made-up skip rate", 12)),
    fade(c + 0.4, txt(24, 154, "credit at processed", 13, LW, anchor="start")),
    fade(d, g("grow", d, rect(24, 162, BARW, 22, CORAL, 4))),
    fade(d + 0.5, txt(266, 179, f"{N_REV} wrong", 15, CORAL, anchor="start", weight=600)),
    fade(c + 0.4, txt(24, 214, "credit at finalized", 13, LW, anchor="start")),
    fade(e, rect(24, 222, 4, 22, LIME, 1)),
    pop(e, txt(38, 239, f"{N_REV_FINAL} wrong", 15, LIME, anchor="start", weight=600)),
    caption("show early, credit late", e + 0.6, LIME, 280),
])

# 14 Not ready is not empty.
a, b = T(14, "asks for the block", 0.8), T(14, "Not available", 4.0)
c, d = T(14, "Skipped means", 8.0), T(14, "Treat the first", 10.0)
e = T(14, "walk past", 12.0)
assert get_block(BLOCKS, 104, 105) == NOT_AVAILABLE and get_block(BLOCKS, 104, 103) == SKIPPED
figs["NotReady"] = "\n".join([
    txt(180, 18, "newest finalized slot: 104", 13, LW, weight=600),
    fade(a, pill(12, 30, 150, 34, "block in slot 105?", LW, LW, 13) + pill(198, 30, 150, 34, "block in slot 103?", LW, LW, 13)),
    fade(b, drawn("M87 66 V88", b, MID) + rect(12, 92, 150, 74, P, 10, LW)
         + txt(87, 115, "-32004", 14, LW, code=True) + txt(87, 134, "not available", 14, LW, weight=600) + txt(87, 154, "ask again ↻", 13, LIME, weight=600)),
    fade(c, drawn("M273 66 V88", c, MID) + rect(198, 92, 150, 74, P, 10, CORAL)
         + txt(273, 115, "-32007", 14, LW, code=True) + txt(273, 134, "slot skipped", 14, CORAL, weight=600) + txt(273, 154, "move on →", 13, LW, weight=600)),
    up(d, rect(12, 184, 336, 70, P, 10, CORAL, 2, True) + txt(180, 205, "bug: 105 marked empty", 14, CORAL, weight=600)),
    pop(d + 0.8, block(62, 214, 105, "empty", "", 52, 32)),
    fade(e, txt(132, 236, f"Bob's +{BOB_AMT} is never read", 14, LW, anchor="start", weight=600)),
    pop(e + 0.4, cross(322, 232, 9)),
    caption("only one of the two is a real gap", e + 0.9, LIME, 284),
])

# 15 Prove the gap with the parent slot.
a, b = T(15, "also say skipped", 0.8), T(15, "names its parent", 5.0)
c, d = T(15, "names one hundred and two", 7.0), T(15, "truly empty", 9.0)
e, f = T(15, "If it named", 10.5), T(15, "has a hole", 12.5)
h = T(15, "checks parents", 14.5)
Y = 52
figs["ParentGap"] = "\n".join([
    fade(0.2, block(14, Y, 102, "final", "", 64, 50)),
    fade(a, rect(148, Y, 64, 50, G, 7, CORAL, 2, True) + txt(180, Y + 22, "103", 14, CORAL, weight=600)),
    fade(a, out(d, txt(180, Y + 40, "skipped?", 12, CORAL, weight=600))), fade(d + 0.3, txt(180, Y + 40, "empty ✓", 12, LIME, weight=600)),
    fade(0.4, block(282, Y, 104, "final", "", 64, 50)),
    during(b, c, txt(314, 36, "parent: ?", 13, LW, weight=600)),
    fade(c, txt(314, 36, f"parent: {BLOCKS[104].parent_slot}", 13, LIME, weight=600)),
    drawn("M282 92 C240 138 110 138 62 108", c + 0.3, LIME, 3), fade(c + 0.9, head(58, 104, LIME, "up")),
    pop(d, pill(100, 140, 160, 30, "103 is truly empty", LIME, LIME, 13)),
    up(e, rect(10, 186, 340, 72, P, 10, CORAL, 2, True) + txt(180, 208, "but if block 104 said parent: 103", 13, LW, weight=600)),
    fade(f, txt(180, 230, "block 103 exists: your node has a hole", 13, CORAL, weight=600) + txt(180, 250, "ask another node", 13, LIME, weight=600)),
    caption("check the parent before moving on", h, LIME, 286),
])

# 16 Do not count: old waiting versus a certificate.
a, b = T(16, "counted blocks on top", 0.8), T(16, "old design did that", 3.5)
c, d = T(16, "certificate is enough", 6.0), T(16, "cut in half", 9.0)
e, f = T(16, "poor clock", 12.0), T(16, "Ask for finalized", 13.0)
stack = [txt(90, 22, "count blocks on top", 13, LW, weight=600), block(62, 128, 100, "plain", "", 56, 34)]
for i, lab in enumerate(["+1", "+2", "..."]):
    stack.append(up(a + 0.4 * (i + 1), pill(62, 98 - 24 * i, 56, 22, lab, MID, MUT, 12)))
stack.append(up(a + 1.8, pill(62, 30, 56, 18, "+31", MID, MUT, 12)))
figs["NoCounting"] = "\n".join([
    fade(a, "".join(stack)),
    drawn("M40 36 L140 160", c, CORAL, 4),
    fade(b, txt(90, 182, "the old design", 12, MUT)),
    fade(c, txt(268, 22, "now", 13, LIME, weight=600)),
    pop(c + 0.2, block(236, 82, 100, "final", "cert ✓", 64, 50)),
    fade(c + 0.5, txt(268, 156, "nothing on top", 13, LIME, weight=600)),
    fade(d, txt(10, 208, "slot time", 13, LW, anchor="start", weight=600)),
    fade(d, out(d + 1.2, rect(92, 196, 200, 16, MUT, 4) + txt(300, 209, "400 ms", 13, MUT, anchor="start", weight=600))),
    fade(d + 1.5, rect(92, 196, 100, 16, LIME, 4) + txt(200, 209, "200 ms", 13, LIME, anchor="start", weight=600)),
    fade(e, txt(180, 234, "slots counted are not time", 13, CORAL, weight=600)),
    up(f, pill(70, 250, 220, 36, "ask for: finalized", LIME, G, 15, LIME)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(line_ for line_ in body.split("\n") if line_.strip())
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print("wrote", len(figs), "figures to", OUT)
