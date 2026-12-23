"""Generate the sd-cross-chain-relayer short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-cross-chain-relayer/figures.py src/components/shorts/figures/sd-cross-chain-relayer
Every count, amount and size comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py
checks against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-cross-chain-relayer/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-cross-chain-relayer"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts as F  # noqa: E402


def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


EST, REO, NEW, GAS, LIM, WLK = (read(n + ".out") for n in ("estimates", "reorg", "newid", "gas", "limit", "walk"))
RATE = one(EST, r"messages a second ([\d.]+)")[0]
WMIN, WMAX = one(EST, r"finality wait minutes (\d+) to (\d+), mean [\d.]+")
WAITING = int(one(EST, r"waiting for finality (\d+)")[0])
WAIT1, WAIT3 = F.TOY_WAITS
BAD1 = one(REO, rf"wait {WAIT1}: sent \d+ delivered \d+ unbacked (\d+)")[0]
BAD3 = one(REO, rf"wait {WAIT3}: sent \d+ delivered \d+ unbacked (\d+)")[0]
BADF = one(REO, r"wait final: sent \d+ delivered \d+ unbacked (\d+)")[0]
OLDNO, NEWNO = one(NEW, r"old number (\d+), new number (\d+)")
LOCKED, MINTED = one(NEW, r"delivered early: locked (\d+) minted (\d+)")
GASMIN = one(GAS, r"gas for \d+ deliveries lasts ([\d.]+) minutes")[0]
NOLIMIT = int(one(LIM, r"no limit: lost (\d+)")[0])
LOST = int(one(LIM, r"split into pieces: lost (\d+)")[0])
NO = one(WLK, r"id home, far, (\d+)")[0]
SIGS = one(WLK, r"signatures (\d+)")[0]
AMT = one(WLK, r"Alice has (\d+) on the far chain")[0]
assert int(SIGS) == F.QUORUM


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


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


def env(x, y, w, h, top, sub=None, fill=LW, ink=G):
    """A message drawn as an envelope; (x, y) is its top left corner."""
    out = rect(x, y, w, h, fill, 7) + line(f"M{x + 4:g} {y + 4:g} L{x + w / 2:g} {y + 14:g} L{x + w - 4:g} {y + 4:g}", ink, 1.8)
    out += txt(x + w / 2, y + (h - 17 if sub else h - 8), top, 13, ink, weight=600)
    if sub:
        out += txt(x + w / 2, y + h - 4, sub, 12, ink)
    return out


def join(*parts):
    return "\n".join(parts)


# ---------- the one diagram: five stations ----------
SX = [8 + 70 * i for i in range(5)]
FINAL = ["watch", "wait", "prove", "send", "check"]
FIRST = ["watch", None, None, "send", "mint"]


def strip(names, built, lit=(), y=8):
    """names per slot; slots in built are solid, the rest dashed. lit is [(slot, time)]."""
    out = []
    for i, x in enumerate(SX):
        if i < 4:
            out.append(line(f"M{x + 62} {y + 16} H{x + 70}", MID, 3))
        if i in built:
            out.append(rect(x, y, 62, 32, P, 8, MID) + txt(x + 31, y + 21, names[i], 13, LW, weight=600))
        else:
            out.append(rect(x, y, 62, 32, "none", 8, MID, 2, True))
    for i, t in lit:
        out.append(g("fade", t, rect(SX[i], y, 62, 32, LIME, 8) + txt(SX[i] + 31, y + 21, names[i], 13, G, weight=600)))
    return join(*out)


def chain(x, y, w, h, title):
    return rect(x, y, w, h, P, 12, MID) + txt(x + w / 2, y + 20, title, 13, MUT)


def contract(x, y, w, h, title="far chain"):
    return rect(x, y, w, h, P, 12, LW) + txt(x + w / 2, y + 20, title, 13, MUT)


def block(x, y, label, fill=LW, ink=G, w=62, h=40):
    return rect(x, y, w, h, fill, 8) + txt(x + w / 2, y + h / 2 + 5, label, 13, ink, weight=600)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, chain(8, 44, 112, 130, "home chain") + block(33, 80, f"lock {AMT}", LIME) + block(33, 126, "block", MID, LW, h=34)),
    g("up", 0.4, contract(240, 44, 112, 130) + txt(296, 98, f"+{AMT}", 28, LIME, weight=600)),
    g("fade", 0.8, line("M124 100 H236", MID, 3, True)),
    g("up", 0.9, move(1.2, -74, 0, env(146, 76, 68, 48, f"lock {AMT}"))),
    g("pop", 1.9, circle(214, 76, 13, LIME, G) + tick(214, 76, G, 3)),
    g("up", 1.5, pill(130, 140, 100, 34, "relayer", LIME, LIME, G, 15)),
    g("fade", 2.2, txt(180, 214, "neither chain can see the other", 14, MUT)),
    cap("who carries the news?", 2.5, y=260, fs=19),
)

# ---------- 2 someone has to carry the news ----------
t_lock, t_mint, t_read, t_rel, t_del, t_build = (
    T(2, "Alice locks", 0.3), T(2, "should mint", 2.8), T(2, "cannot read", 4.8), T(2, "called a relayer", 8.4),
    T(2, "delivers the message", 10.0), T(2, "build the carrier", 14.6))
figs["CarryNews"] = join(
    g("up", t_lock, chain(8, 16, 146, 130, "home chain") + block(32, 52, f"{AMT} locked", LIME, w=98) + txt(81, 122, "Alice's coins", 13, LW)),
    g("up", t_mint, contract(206, 16, 146, 130)),
    during(t_mint + 0.3, t_del + 1.0, txt(279, 86, f"mint {AMT}?", 22, LW, weight=600)),
    g("pop", t_del + 1.1, txt(279, 90, f"+{AMT}", 30, LIME, weight=600)),
    g("fade", t_read, line("M180 16 V146", CORAL, 4, True)),
    g("pop", t_read + 0.3, pill(130, 150, 100, 28, "cannot read", CORAL, CORAL, INK, 13)),
    g("pop", t_rel, rect(130, 208, 100, 44, LIME, 10) + txt(180, 235, "relayer", 16, G, weight=600)),
    g("fade", t_rel + 0.4, txt(72, 196, "watches", 13, MUT, "end")),
    drawn("M81 150 V214 Q81 228 96 228 H124 m-8 -7 l8 7 l-8 7", t_rel + 0.4, LIME, 3),
    drawn("M236 228 H264 Q279 228 279 214 V150 m-7 8 l7 -8 l7 8", t_del, LIME, 3),
    g("fade", t_del + 0.3, txt(288, 196, "delivers", 13, MUT, "start")),
    cap("today: build the relayer", t_build),
)

# ---------- 3 requirements ----------
needs = [("every real message arrives", T(3, "Every real message", 1.4)),
         ("each takes effect only once", T(3, "Each one takes", 3.4)),
         ("only after home is final", T(3, "Nothing moves", 5.6)),
         ("a fake one never passes", T(3, "fake message", 8.6))]
t_safe = T(3, "safety beats speed", 11.0)
parts = []
for i, (s, t) in enumerate(needs):
    y = 14 + 52 * i
    parts.append(g("up", t, rect(14, y, 332, 42, P, 10, MID) + circle(40, y + 21, 13, LIME) + txt(40, y + 26, i + 1, 14, G, weight=600)
                   + txt(64, y + 26, s, 15, LW, "start", weight=600)))
parts += [g("pop", t_safe, pill(40, 232, 120, 32, "safety first", LIME, LIME, G, 14)),
          g("fade", t_safe + 0.4, txt(190, 253, "then", 14, MUT) + pill(220, 232, 100, 32, "speed", P, MUT, MUT, 14))]
figs["FourNeeds"] = join(*parts)

# ---------- 4 how many wait ----------
t_made, t_day, t_sec, t_eth, t_wait, t_forget = (
    T(4, "made up", 0.3), T(4, "messages a day", 2.6), T(4, "little over one", 4.6), T(4, "On Ethereum", 6.6),
    T(4, "about eleven hundred", 12.0), T(4, "must not forget", 15.0))
dots = [g("fade", t_wait + 0.012 * i, rect(16 + (i % 22) * 15, 148 + (i // 22) * 15, 11, 11, LW, 2)) for i in range(WAITING // 10)]
figs["ManyWaiting"] = join(
    g("fade", t_made, txt(180, 18, "made-up numbers for the example", 13, MUT)),
    g("up", t_day, txt(180, 48, f"{F.MESSAGES_PER_DAY:,} a day", 22, LW, weight=600)),
    g("up", t_sec, txt(180, 74, f"about {RATE} a second", 15, LW)),
    g("up", t_eth, rect(40, 86, 280, 34, P, 9, LIME) + txt(180, 108, f"Ethereum finality: {WMIN} to {WMAX} min", 14, LW, weight=600)),
    g("fade", t_wait - 0.2, txt(180, 138, f"waiting right now: each square is 10", 12, MUT)),
    *dots,
    g("pop", t_wait + 1.4, txt(180, 250, f"about {WAITING:,} waiting", 18, LIME, weight=600)),
    cap("forget none of them", t_forget, y=280),
)

# ---------- 5 see it, send it ----------
t_watch, t_see, t_send, t_trust, t_mint, t_secs = (
    T(5, "watches the home", 1.4), T(5, "sees Alice's lock", 3.4), T(5, "sends a transaction", 5.0),
    T(5, "trusts the relayer's", 7.6), T(5, "and mints", 9.2), T(5, "done in seconds", 11.4))
figs["SeeSend"] = join(
    strip(FIRST, {0, 3, 4}, [(0, t_watch), (3, t_send), (4, t_mint)]),
    chain(8, 56, 112, 120, "home chain"),
    g("pop", t_see, block(33, 92, f"lock {AMT}", LIME)),
    contract(240, 56, 112, 120),
    g("fade", t_trust, pill(250, 86, 92, 28, "key: ok", P, LIME, LW, 13)),
    g("pop", t_mint, txt(296, 156, f"+{AMT}", 28, LIME, weight=600)),
    g("up", t_watch, pill(130, 180, 100, 36, "relayer", LIME, LIME, G, 15)),
    g("fade", t_send, move(t_send + 0.2, -76, 0, env(146, 100, 68, 48, f"lock {AMT}"))),
    g("fade", t_secs, txt(180, 246, "a few parts, a few seconds", 15, LW, weight=600)),
    cap("fine, until something changes", t_secs + 0.8),
)

# ---------- 6 a reorg ----------
t_swap, t_del, t_reorg, t_gone, t_still, t_back, t_toy = (
    T(6, "swapped out", 1.0), T(6, "relayer delivers", 2.8), T(6, "home chain reorganizes", 4.4), T(6, "lock vanishes", 6.0),
    T(6, "still exist", 7.6), T(6, "Nothing backs", 9.4), T(6, "toy run", 11.4))
figs["ReorgOrphan"] = join(
    strip(FIRST, {0, 3, 4}, [(3, t_del)]),
    txt(12, 62, "home chain", 13, MUT, "start"),
    block(12, 72, "block 1", MID, LW), line("M74 92 H90", LW, 3),
    g("out", t_gone, block(90, 72, f"lock {AMT}", LIME)),
    g("fade", t_gone, block(90, 72, f"lock {AMT}", CORAL, INK) + cross(152, 72, 7)),
    g("up", t_reorg, line("M74 92 Q82 92 82 108 V138 Q82 150 90 150", LW, 3) + block(90, 130, "empty", LW)),
    g("pop", t_reorg + 0.3, txt(164, 155, "reorg", 14, CORAL, "start", weight=600)),
    contract(232, 52, 120, 122),
    during(t_del + 0.4, t_still, txt(292, 122, f"+{AMT}", 30, LIME, weight=600)),
    g("fade", t_still + 0.2, txt(292, 122, f"+{AMT}", 30, CORAL, weight=600)),
    g("pop", t_back, pill(240, 138, 104, 28, "no backing", CORAL, CORAL, INK, 13)),
    g("fade", t_del, drawn("M156 92 H226 m-8 -7 l8 7 l-8 7", t_del, LIME, 3)),
    g("up", t_toy, rect(8, 196, 344, 66, P, 12, CORAL) + txt(24, 220, f"toy run: {F.TOY_MESSAGES:,} messages", 13, MUT, "start")
      + txt(24, 248, f"delivered after {WAIT1} block", 14, LW, "start", weight=600)),
    g("pop", t_toy + 1.6, txt(336, 246, f"{BAD1} unbacked", 19, CORAL, "end", weight=600)),
    cap("coins from nowhere", t_toy + 2.2, color=CORAL),
)

# ---------- 8 wait for finality ----------
t_write, t_queue, t_wait, t_final, t_move, t_three, t_none = (
    T(8, "writes each message", 0.8), T(8, "in a queue", 2.0), T(8, "and waits", 3.6), T(8, "home block is final", 5.0),
    T(8, "move on", 7.0), T(8, "three blocks still", 10.6), T(8, "lets none", 13.6))


def row(y, s, state, fill=P, stroke=MID, ink=LW):
    return rect(8, y, 168, 28, fill, 7, stroke) + txt(18, y + 19, s, 13, ink, "start", weight=600) + txt(168, y + 19, state, 12, ink, "end")


figs["WaitFinal"] = join(
    strip(FINAL, {0, 1, 3, 4}, [(1, t_wait)]),
    g("fade", 0.1, txt(12, 62, "relayer's list", 13, MUT, "start")),
    g("up", t_write, row(70, "message 40", "waiting")),
    g("up", t_write + 0.35, row(104, "message 41", "waiting")),
    g("up", t_queue, row(138, f"message {NO}", "waiting")),
    g("fade", t_final, row(70, "message 40", "final", LIME, G, G)),
    g("fade", t_move, move(t_move + 0.1, -168, 0, rect(236, 70, 100, 28, LIME, 7) + txt(286, 89, "send 40", 13, G, weight=600))),
    g("up", t_wait, rect(206, 108, 146, 58, P, 10, LW) + txt(279, 130, "home block", 13, MUT)),
    during(t_wait + 0.3, t_final, txt(279, 149, "not final yet", 14, LW, weight=600)),
    g("fade", t_final + 0.3, txt(279, 149, "final", 16, LIME, weight=600)),
    g("fade", t_wait + 0.2, join(*[rect(218 + 15.5 * i, 155, 13, 6, MID, 2) for i in range(8)])),
    *[g("fade", t_wait + 0.3 + (t_final - t_wait - 0.3) * i / 7, rect(218 + 15.5 * i, 155, 13, 6, LIME, 2)) for i in range(8)],
    g("up", t_three - 1.2, rect(8, 178, 344, 30, P, 8, MID) + txt(20, 198, f"after {WAIT1} block", 13, LW, "start") + txt(340, 198, f"{BAD1} unbacked", 13, CORAL, "end", weight=600)),
    g("up", t_three, rect(8, 212, 344, 30, P, 8, MID) + txt(20, 232, f"after {WAIT3} blocks", 13, LW, "start") + txt(340, 232, f"{BAD3} unbacked", 13, CORAL, "end", weight=600)),
    g("up", t_none - 0.8, rect(8, 246, 344, 30, P, 8, LIME) + txt(20, 266, "after finality", 13, LW, "start", weight=600)),
    g("pop", t_none, txt(340, 266, f"{BADF} unbacked", 14, LIME, "end", weight=600)),
)

# ---------- 9 check a proof ----------
t_stop, t_carry, t_comm, t_light, t_worm, t_cour, t_delay, t_change = (
    T(9, "stop trusting", 0.3), T(9, "carries a proof", 2.0), T(9, "committee's signatures", 6.0), T(9, "light client", 7.8),
    T(9, "needs thirteen", 10.0), T(9, "just a courier", 13.0), T(9, "can delay", 14.4), T(9, "cannot change it", 15.8))
dots = []
for i in range(F.GUARDIANS):
    x = 27 + i * 17
    dots.append(circle(x, 190, 7, MID))
    if i < F.QUORUM:
        dots.append(g("pop", t_worm + 0.08 * i, circle(x, 190, 7, LIME)))
figs["CheckProof"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(2, t_carry), (4, t_carry + 1.0)]),
    g("up", t_stop, pill(8, 60, 100, 34, "relayer", P, MUT, MUT, 14)),
    g("up", t_carry, env(128, 52, 92, 52, f"mint {AMT}", "+ proof")),
    g("up", t_carry + 0.5, contract(238, 50, 114, 76) + txt(295, 98, "checks it", 14, LW, weight=600)),
    drawn("M222 78 H234 m-6 -6 l6 6 l-6 6", t_carry + 0.6, LIME, 3),
    g("up", t_comm, pill(8, 126, 160, 32, "signatures", P, LIME, LW, 14)),
    g("up", t_light, txt(180, 147, "or", 14, MUT) + pill(192, 130, 160, 28, "light client", P, LIME, LW, 14)),
    g("fade", t_worm - 0.3, rect(8, 170, 344, 62, "none", 10, MID) + txt(180, 222, f"Wormhole: {F.QUORUM} of {F.GUARDIANS} Guardians sign", 13, LW, weight=600) + join(*dots)),
    g("fade", t_cour, rect(8, 60, 100, 34, P, 8, LIME) + txt(58, 82, "courier", 14, LIME, weight=600)),
    g("up", t_change - 0.4, env(40, 242, 92, 34, f"mint {F.TAMPERED_AMOUNT}", fill=CORAL, ink=INK)),
    g("pop", t_change + 0.3, cross(158, 260, 9) + txt(178, 265, "changed: the proof fails", 14, CORAL, "start", weight=600)),
)

# ---------- 10 used once ----------
t_made, t_from, t_to, t_num, t_list, t_new, t_used, t_retry, t_race, t_once = (
    T(10, "has an id", 0.3), T(10, "where it came", 2.4), T(10, "where it goes", 3.8), T(10, "running number", 5.2),
    T(10, "keeps a list", 7.0), T(10, "new id mints", 8.8), T(10, "used id is", 11.0), T(10, "retry freely", 13.0),
    T(10, "two relayers", 14.4), T(10, "happens once", 16.0))
figs["UsedOnce"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(4, t_list)]),
    g("fade", t_made, txt(12, 62, "the id", 13, MUT, "start")),
    g("up", t_from, pill(8, 70, 70, 30, "home", P, LW, LW, 13)),
    g("up", t_to, pill(84, 70, 60, 30, "far", P, LW, LW, 13)),
    g("up", t_num, pill(150, 70, 56, 30, NO, P, LIME, LIME, 14)),
    g("up", t_list, contract(226, 50, 126, 170, "used ids") + pill(244, 80, 90, 28, "40", P, MID, MUT, 13) + pill(244, 114, 90, 28, "41", P, MID, MUT, 13)),
    g("fade", t_new - 0.6, move(t_new - 0.4, -100, 0, env(108, 118, 84, 42, f"id {NO}"))),
    g("pop", t_new + 0.5, pill(244, 148, 90, 28, NO, LIME, LIME, G, 14)),
    g("pop", t_new + 0.9, txt(289, 204, f"mint {AMT}", 16, LIME, weight=600)),
    g("up", t_used - 0.3, env(108, 176, 84, 42, f"id {NO}", fill=CORAL, ink=INK)),
    g("pop", t_used + 0.3, g("shake", t_used + 0.3, cross(208, 197, 10))),
    g("fade", t_used + 0.6, txt(100, 202, "refused", 14, CORAL, "end", weight=600)),
    g("up", t_retry, pill(8, 232, 98, 30, "retries", P, LW, LW, 13)),
    g("up", t_race, pill(112, 232, 116, 30, "two relayers", P, LW, LW, 13)),
    g("pop", t_once, pill(240, 232, 112, 30, "one effect", LIME, LIME, G, 14)),
    cap("send often, mint once", t_once + 0.6),
)

# ---------- 11 gas ----------
t_cost, t_key, t_dry, t_pile, t_toy, t_watch, t_retry, t_longer, t_check = (
    T(11, "costs gas", 0.3), T(11, "relayer's own key", 3.0), T(11, "runs dry", 4.6), T(11, "messages pile up", 5.8),
    T(11, "gas for five", 8.0), T(11, "watch the balance", 11.0), T(11, "Retry a failed", 12.6),
    T(11, "waiting longer", 14.0), T(11, "nobody else", 16.0))
piles = [g("fade", t_pile + 0.09 * i, rect(150 + (i % 8) * 16, 62 + (i // 8) * 16, 12, 12, MUT, 2)) for i in range(32)]
figs["GasTank"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(3, t_cost)]),
    g("fade", t_key - 0.4, txt(60, 62, "relayer's gas", 13, MUT)),
    rect(36, 70, 48, 104, P, 8, LW),
    g("out", t_dry + 0.3, rect(40, 74, 40, 96, LIME, 5)),
    g("fade", t_dry + 0.3, rect(40, 162, 40, 8, CORAL, 3)),
    g("pop", t_dry + 0.5, txt(60, 196, "empty", 15, CORAL, weight=600)),
    *piles,
    g("fade", t_pile + 0.5, txt(212, 140, "waiting to be sent", 13, CORAL, weight=600)),
    g("up", t_toy, rect(128, 152, 224, 46, P, 10, LIME) + txt(240, 171, f"{F.GAS_TANK_DELIVERIES} deliveries of gas", 13, MUT)
      + txt(240, 190, f"about {round(float(GASMIN))} minutes", 15, LW, weight=600)),
    g("pop", t_watch, pill(8, 208, 120, 30, "alarm: refill", CORAL, CORAL, INK, 13)),
    g("up", t_retry, txt(142, 228, "retry:", 14, LW, "start", weight=600)),
    g("fade", t_longer, pill(190, 210, 34, 28, "1s", P, LIME, LW, 13)),
    g("fade", t_longer + 0.4, pill(230, 210, 46, 28, "2s", P, LIME, LW, 13)),
    g("fade", t_longer + 0.8, pill(282, 210, 64, 28, "4s", P, LIME, LW, 13)),
    g("up", t_check, pill(62, 246, 236, 30, "already delivered? check first", P, LW, LW, 13)),
)

# ---------- 12 order ----------
t_some, t_open, t_fund, t_next, t_stuck, t_wait, t_nonce, t_ibc, t_free = (
    T(12, "must arrive in order", 0.6), T(12, "open an account", 2.6), T(12, "then fund it", 3.8), T(12, "only the next", 5.6),
    T(12, "number three is", 7.4), T(12, "wait behind it", 9.0), T(12, "like nonces", 10.2), T(12, "ordered and unordered", 12.6),
    T(12, "make everyone wait", 15.0))
q = lambda x, y, n, fill=LW, ink=G: env(x, y, 56, 40, n, fill=fill, ink=ink)
figs["KeepOrder"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(4, t_some)]),
    during(t_open, t_next - 0.1, pill(20, 70, 150, 34, "1 open account", P, LIME, LW, 14)),
    during(t_fund, t_next - 0.1, drawn("M172 87 H188 m-7 -7 l7 7 l-7 7", t_fund, LIME, 3) + pill(192, 70, 140, 34, "2 fund it", P, LIME, LW, 14)),
    g("fade", t_next, contract(226, 52, 126, 144)),
    during(t_next, t_ibc - 0.7, txt(12, 72, "on the way", 13, MUT, "start")),
    g("fade", t_ibc, pill(20, 100, 180, 34, "3, 4, 5 in order", P, LIME, LW, 14)),
    g("fade", t_next + 0.2, txt(289, 100, "next number", 13, MUT)),
    during(t_next + 0.3, t_ibc - 0.6, txt(289, 134, "3", 30, LW, weight=600)),
    g("fade", t_ibc - 0.2, txt(289, 134, "6", 30, LIME, weight=600)),
    g("up", t_stuck - 0.3, g("out", t_ibc - 0.7, q(12, 82, "3", CORAL, INK) + txt(40, 138, "stuck", 13, CORAL, weight=600))),
    during(t_wait - 0.4, t_ibc - 0.5, q(84, 82, "4") + q(148, 82, "5")),
    g("fade", t_wait + 0.3, g("out", t_ibc - 0.5, txt(146, 144, "4 and 5 wait", 13, LW, weight=600))),
    g("fade", t_ibc - 0.6, move(t_ibc - 0.5, -200, 0, q(232, 146, "3") + q(292, 146, "4, 5"))),
    g("fade", t_nonce, txt(100, 186, "like nonces in part 21", 13, MUT)),
    g("up", t_ibc + 0.4, pill(8, 208, 168, 34, "ordered channel", P, LIME, LW, 14)),
    g("up", t_ibc + 0.9, pill(184, 208, 168, 34, "unordered channel", P, LIME, LW, 14)),
    cap("order costs waiting", t_free),
)

# ---------- 13 rate limit ----------
t_worst, t_keys, t_bucket, t_pause, t_hold, t_refill, t_forged, t_ref, t_pieces, t_seven, t_hour = (
    T(13, "worst case", 0.3), T(13, "stolen keys", 2.6), T(13, "rate limit", 4.6), T(13, "and a pause", 6.8),
    T(13, "holds five hundred", 8.6), T(13, "refills one hundred", 10.0), T(13, "forged ten thousand", 12.0),
    T(13, "is refused", 13.4), T(13, "In pieces", 14.6), T(13, "seven hundred", 16.0), T(13, "hour two", 17.6))
figs["CapDamage"] = join(
    strip(FINAL, {0, 1, 2, 3, 4}, [(4, t_bucket)]),
    g("pop", t_keys, pill(8, 56, 150, 30, f"{F.QUORUM} stolen keys", CORAL, CORAL, INK, 13)),
    g("up", t_forged, env(8, 98, 110, 46, f"mint {NOLIMIT:,}", fill=CORAL, ink=INK)),
    g("pop", t_ref, cross(140, 121, 10) + txt(63, 162, "refused", 14, CORAL, weight=600)),
    g("fade", t_bucket, line("M170 80 V166 Q170 176 180 176 H240 Q250 176 250 166 V80", LW, 3.5)),
    g("fade", t_hold, rect(174, 92, 72, 80, LIME, 4) + txt(210, 137, f"{F.BUCKET}", 20, G, weight=600)),
    g("fade", t_pieces + 0.3, rect(174, 92, 72, 72, P, 3)),
    g("fade", t_pieces + 0.3, txt(210, 137, "drained", 13, MUT)),
    g("fade", t_refill, txt(210, 194, f"+{F.REFILL_PER_HOUR} an hour", 13, LW, weight=600)),
    g("up", t_pause, rect(268, 80, 84, 40, P, 9, LW) + txt(310, 105, "pause", 14, LW, weight=600)),
    g("fade", t_hour, rect(268, 80, 84, 40, CORAL, 9) + txt(310, 105, "paused", 14, INK, weight=600)),
    g("up", t_pieces, rect(8, 208, 344, 58, P, 12, LW) + txt(22, 232, "Mallory has", 14, MUT, "start")),
    during(t_pieces + 0.4, t_seven - 0.2, txt(336, 246, f"{F.BUCKET}", 26, CORAL, "end", weight=600)),
    during(t_seven + 0.2, t_seven + 0.7, txt(336, 246, f"{F.BUCKET + F.REFILL_PER_HOUR}", 26, CORAL, "end", weight=600)),
    g("fade", t_seven + 1.1, txt(336, 246, f"{LOST}", 28, CORAL, "end", weight=600)),
    g("fade", t_seven + 0.6, txt(22, 256, f"with no limit: {NOLIMIT:,}", 13, MUT, "start")),
    cap("a cap, not a cure", t_hour + 0.8),
)

# ---------- 14 the walk ----------
steps = [(f"lock {AMT} lands", T(14, "lock lands", 0.4), 0, LIME),
         (f"written down as {NO}, waits", T(14, "writes it down", 2.4), 1, LIME),
         ("the block is final", T(14, "becomes final", 4.2), 1, LIME),
         (f"collects {SIGS} signatures", T(14, "collects thirteen", 5.6), 2, LIME),
         ("submits, paying gas", T(14, "and submits", 7.6), 3, LIME),
         ("proof ok, id new, under limit", T(14, "checks the proof", 9.0), 4, LIME),
         (f"mints {AMT}, records {NO}", T(14, "mints five", 12.0), 4, LIME),
         ("second copy: refused", T(14, "second copy", 14.0), 4, CORAL)]
lit = {}
for _, t, slot, _ in steps:
    lit.setdefault(slot, t)
parts = [strip(FINAL, {0, 1, 2, 3, 4}, sorted(lit.items())), line("M28 62 V244", MID, 4)]
for i, (s, t, _, col) in enumerate(steps):
    y = 62 + 26 * i
    parts.append(g("up", t, circle(28, y, 9, col) + txt(48, y + 5, s, 15, LW, "start", weight=600)))
parts.append(cap("one lock, one mint", T(14, "is refused", 15.0) + 0.6))
figs["WholeWalk"] = join(*parts)

# ---------- 15 faster than final ----------
t_cost, t_skip, t_again, t_num, t_id, t_list, t_ten = (
    T(15, "quarter of an hour", 1.0), T(15, "skip it", 3.0),
    T(15, "lands again", 9.0), T(15, "new number", 11.0), T(15, "new id", 12.2), T(15, "used list lets", 13.4),
    T(15, "become ten", 15.6))
figs["FasterTwice"] = join(
    g("up", t_cost, pill(8, 8, 168, 34, f"wait {WMIN} to {WMAX} min", P, LIME, LW, 13)),
    g("up", t_skip, pill(184, 8, 168, 34, "or skip the wait", CORAL, CORAL, INK, 13)),
    g("fade", t_skip + 0.3, txt(12, 66, "old branch", 13, MUT, "start")),
    g("up", t_skip + 0.4, block(12, 74, f"Alice, no. {OLDNO}", LW, G, w=124)),
    g("fade", t_again - 0.4, rect(12, 74, 124, 40, "none", 8, CORAL, 4) + cross(148, 94, 7)),
    g("up", t_again, txt(12, 138, "new branch", 13, MUT, "start") + block(12, 146, f"Bob, no. {OLDNO}", MID, LW, w=124)),
    g("up", t_again + 0.5, block(12, 192, f"Alice, no. {NEWNO}", LIME, G, w=124)),
    g("fade", t_num, rect(12, 192, 124, 40, "none", 8, CORAL, 4)),
    g("up", t_skip + 0.2, contract(226, 56, 126, 186)),
    g("pop", t_skip + 1.0, pill(244, 84, 90, 28, f"used: {OLDNO}", P, LW, LW, 14)),
    g("fade", t_skip + 0.6, drawn("M154 94 H220 m-8 -7 l8 7 l-8 7", t_skip + 0.6, LIME, 3)),
    g("pop", t_list, pill(244, 182, 90, 28, f"used: {NEWNO}", P, CORAL, CORAL, 14)),
    g("fade", t_list - 0.3, drawn("M142 212 H180 V196 H220 m-8 -7 l8 7 l-8 7", t_list - 0.3, CORAL, 3)),
    g("pop", t_id, txt(186, 232, "new id", 14, CORAL, weight=600)),
    during(t_skip + 1.2, t_ten, txt(289, 160, f"+{LOCKED}", 30, LIME, weight=600)),
    g("pop", t_ten, txt(289, 160, f"+{MINTED}", 30, CORAL, weight=600)),
    g("fade", t_ten + 0.3, txt(180, 262, f"locked {LOCKED}, minted {MINTED}", 16, CORAL, weight=600)),
    cap("speed is bought with risk", t_ten + 0.9),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
