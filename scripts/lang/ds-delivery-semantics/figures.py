"""Generate the ds-delivery-semantics short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-delivery-semantics/figures.py src/components/shorts/figures/ds-delivery-semantics
Every balance, count, position and delivery number comes from sims/*.out, which scripts/lang/check.py checks
against real runs. Animation timings come from the narration's word timings in
public/shorts/ds-delivery-semantics/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-delivery-semantics"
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
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


WALK, CRASH, KEYS = read("walk.out"), read("crashes.out"), read("keys.out")


def walk(design, before):
    return one(WALK, rf"{design}: crash before {before}: balance (\d+) stamps (\d+) queued (\d+); "
                     rf"then [a-z ]+: balance (\d+) deliveries (\d+)")


LOST_END = int(walk("done first", "credit")[3])          # 0: the coins never arrive
SAVED, _, _, TWICE, _ = walk("save first", "ack")        # 5, then 10
SAVED, TWICE = int(SAVED), int(TWICE)
EARLY = walk("together", "commit")                       # 0 saved, then 5
LATE = walk("together", "ack")                           # 5 saved and stamped, delivered twice, still 5
COINS = int(LATE[3])
DELIV = int(LATE[4])
STAMP_LOST = int(walk("stamp then credit", "credit")[3])
STAMP_TWICE = int(walk("credit then stamp", "stamp")[3])
assert (LOST_END, SAVED, TWICE, COINS, DELIV, STAMP_LOST, STAMP_TWICE) == (0, 5, 10, 5, 2, 0, 10)
TOTAL = int(one(CRASH, r"deposits (\d+) crash chance .*")[0])


def stat(design):
    return [int(x) for x in one(CRASH, rf"{design}: balance (\d+) lost (\d+) paid twice or more (\d+) extra coins (\d+) .*")]


FIRST, SAVE, BOTH = stat("done first"), stat("save first"), stat("together")
IDX_OLD, PLACE_OLD = map(int, one(KEYS, r"old block: block index (\d+) tx place (\d+)"))
IDX_NEW, PLACE_NEW = map(int, one(KEYS, r"new block: block index (\d+) tx place (\d+)"))
assert PLACE_OLD == PLACE_NEW
MOVED_BAD = int(one(KEYS, r"moved by a reorg, hash and block index: balance (\d+) of \d+")[0])


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(t, inner):
    return g("fade", t, inner)


def pop(t, inner):
    return g("pop", t, inner)


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def until(t, inner):
    return g("out", t, inner)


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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=278, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# ---------- the one picture: watcher, queue, credit service, database ----------
QX, SX, WX = 168, 300, 48          # centres of queue, service, watcher
BY = 46                            # top of the three boxes


def pipeline():
    out = [rect(8, BY, 80, 66, P, 10, MID), txt(WX, BY + 38, "watcher", 13, LW, weight=600),
           rect(104, BY, 128, 66, P, 10, MID), txt(QX, BY + 20, "queue", 13, LW, weight=600),
           rect(248, BY, 104, 66, P, 10, MID), txt(SX, BY + 28, "credit", 13, LW, weight=600),
           txt(SX, BY + 46, "service", 13, LW, weight=600),
           line(f"M89 {BY + 46} H103 M233 {BY + 46} H247", MID, 3),
           line(f"M{SX} {BY + 68} V154", MID, 3),
           rect(8, 156, 344, 92, P, 12, MID), txt(20, 176, "database", 13, MUT, "start")]
    return join(*out)


def chip(cx, cy, s=f"+{COINS}", fill=LW, ink=G, w=46):
    return rect(cx - w / 2, cy - 11, w, 22, fill, 7) + txt(cx, cy + 5, s, 13, ink, weight=600)


QCY = BY + 44                      # where a deposit sits in the queue
HCY = BY + 88                      # where the service holds its copy (under the box)


def queued(t_gone=None, t_in=None):
    """The deposit waiting in the queue."""
    inner = chip(QX, QCY)
    if t_in is not None:
        inner = fade(t_in + 0.35, inner)
    return inner if t_gone is None else until(t_gone, inner)


def to_queue(t):
    """A deposit travels from the watcher into the queue."""
    return during(t, t + 0.55, move(t, WX - QX, 0, chip(QX, QCY)))


def handed(t, t_gone=None, s=f"+{COINS}", fill=LW):
    """A copy goes from the queue to the service; it ends below the service box."""
    inner = fade(t, move(t + 0.05, QX - SX, QCY - HCY, chip(SX - 26, HCY, s, fill)))
    return inner if t_gone is None else until(t_gone, inner)


def crashed(t, t_back=None):
    inner = rect(248, BY, 104, 66, CORAL, 10) + txt(SX, BY + 30, "crash", 17, INK, weight=600) + cross(SX, BY + 48, 6, INK, 3)
    return pop(t, inner) if t_back is None else during(t, t_back, inner)


def done_note(t, lost=False, t_gone=None):
    """The acknowledgement: travels from the service back over to the queue."""
    inner = fade(t, move(t + 0.05, SX - QX, 0, pill(QX - 30, 14, 60, 22, "done", P, LIME, LIME)))
    return during(t, t_gone if t_gone is not None else t + 1.2, move(t + 0.05, SX - QX, 0, pill(QX - 30, 14, 60, 22, "done", P, LIME, LIME)))


def balance(steps, t_color=None):
    """Alice's balance in the database: steps is [(time, value, colour)], the first one at time None."""
    out = [txt(300, 188, "Alice", 13, MUT)]
    for i, (t, v, col) in enumerate(steps):
        inner = txt(300, 226, v, 30, col, weight=600)
        nxt = steps[i + 1][0] if i + 1 < len(steps) else None
        if t is not None:
            inner = fade(t + 0.15, inner)
        if nxt is not None:
            inner = until(nxt, inner)
        out.append(inner)
    return join(*out)


def stamp(x, y, s, fill=LIME, ink=G, w=132):
    return rect(x, y, w, 24, fill, 6) + txt(x + w / 2, y + 17, s, 13, ink, code=True, weight=600)


def steps_list(items, t_crash=None):
    """The service's two steps, listed in the database panel's left side."""
    out = []
    for i, (label, t) in enumerate(items):
        y = 186 + i * 32
        out.append(rect(20, y, 150, 24, G, 6, MID) + txt(95, y + 17, f"{i + 1}  {label}", 13, LW))
        out.append(fade(t, rect(20, y, 150, 24, "none", 6, LIME, 2.5)))
    if t_crash is not None:
        out.append(pop(t_crash, rect(176, 198, 56, 22, CORAL, 6) + txt(204, 214, "crash", 13, INK, weight=600)
                       + line("M20 214 H170", CORAL, 2.5, True)))
    return join(*out)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    fade(0.1, pipeline()),
    queued(),
    fade(0.5, chip(SX - 26, HCY)), fade(1.1, chip(SX + 24, HCY, f"+{COINS}", CORAL, INK)),
    txt(300, 188, "Alice", 13, MUT), pop(1.4, txt(300, 226, f"{TWICE}?", 30, CORAL, weight=600)),
    fade(1.8, pill(24, 190, 62, 28, "once?", P, LIME, LW) + pill(92, 190, 68, 28, "twice?", P, CORAL, LW)
         + pill(166, 190, 68, 28, "never?", P, CORAL, LW)),
)

# ---------- 2 the puzzle ----------
a, b, c = T(2, "puts it", 2.0), T(2, "takes it", 3.5), T(2, "adds five", 4.2)
d, e, f, h = T(2, "crashes", 5.5), T(2, "Back up", 6.5), T(2, "same deposit", 7.5), T(2, "ten coins", 9.0)
figs["PaidTwice"] = join(
    pipeline(),
    to_queue(a), queued(t_in=a),
    handed(b, t_gone=d),
    balance([(None, 0, LW), (c, SAVED, LIME), (h, TWICE, CORAL)]),
    crashed(d, e),
    handed(f),
    fade(e, txt(QX, 134, "still in the queue", 13, MUT)),
    fade(h, txt(20, 214, f"sent {COINS} coins", 15, LW, "start") + txt(20, 236, f"shows {TWICE}", 15, CORAL, "start", weight=600)),
    cap("one deposit, counted twice", h + 0.4, color=CORAL),
)

# ---------- 4 three promises ----------
a, b, c, d = T(4, "At most once", 2.0), T(4, "At least once", 4.5), T(4, "Exactly once", 7.0), T(4, "arrives one time", 8.5)


def lane(y, name, what, t, color):
    return join(
        fade(t, txt(16, y - 14, name, 14, color, "start", weight=600) + txt(344, y - 14, what, 13, MUT, "end")),
        rect(16, y - 4, 44, 32, P, 7, MID), txt(38, y + 17, "S1", 13, LW, weight=600),
        rect(300, y - 4, 44, 32, P, 7, MID), txt(322, y + 17, "S2", 13, LW, weight=600),
        line(f"M62 {y + 12} H298", MID, 2, True))


def letter(cx, cy, fill=LW):
    return rect(cx - 13, cy - 9, 26, 18, fill, 3) + line(f"M{cx - 11} {cy - 7} L{cx} {cy + 1} L{cx + 11} {cy - 7}", G, 1.6)


figs["ThreePromises"] = join(
    lane(48, "at most once", "may be lost", a, LW),
    during(a + 0.3, a + 1.3, move(a + 0.3, -95, 0, letter(175, 60))), pop(a + 1.1, cross(175, 60, 9)),
    lane(130, "at least once", "may repeat", b, LW),
    fade(b + 0.3, move(b + 0.35, -205, 0, letter(283, 142))),
    fade(b + 1.0, move(b + 1.05, -171, 0, letter(249, 142, CORAL))),
    lane(212, "exactly once", "one time each", c, LIME),
    fade(c + 0.3, move(c + 0.35, -205, 0, letter(283, 224))),
    pop(d, tick(252, 224)),
    cap("which one can a network give?", d + 0.5),
)

# ---------- 5 the sender cannot tell ----------
a, b, c = T(5, "Nothing comes", 2.5), T(5, "message lost", 3.5), T(5, "only the reply", 4.5)
d, e, f = T(5, "Send again", 6.5), T(5, "Stop", 8.0), T(5, "impossible", 9.5)


def trip(y, t_msg, lost_msg):
    out = [rect(16, y - 16, 52, 34, P, 7, MID), txt(42, y + 6, "S1", 13, LW, weight=600),
           rect(292, y - 16, 52, 34, P, 7, MID), txt(318, y + 6, "S2", 13, LW, weight=600)]
    if lost_msg:
        out += [fade(t_msg, line(f"M70 {y} H168", LW, 2.5) + letter(150, y)), pop(t_msg + 0.4, cross(182, y, 9)),
                fade(t_msg + 0.4, txt(235, y + 5, "lost", 13, CORAL))]
    else:
        out += [fade(t_msg, line(f"M70 {y - 7} H288 m-8 -6 l8 6 l-8 6", LW, 2.5) + txt(318, y + 34, "saved", 13, LIME)),
                fade(t_msg + 0.3, line(f"M290 {y + 9} H180", LW, 2.5, True) + txt(235, y + 28, "reply", 13, MUT)),
                pop(t_msg + 0.7, cross(168, y + 9, 8))]
    out.append(pop(a, txt(80, y - 14, "?", 20, CORAL, weight=600)))
    return join(*out)


figs["CannotTell"] = join(
    trip(52, b, True),
    trip(118, c, False),
    fade(c + 1.0, txt(180, 168, "S1 sees the same silence", 14, MUT)),
    fade(d, rect(16, 184, 160, 56, P, 10, LW) + txt(96, 207, "send again", 14, LW, weight=600) + txt(96, 228, "maybe twice", 13, CORAL)),
    fade(e, rect(184, 184, 160, 56, P, 10, LW) + txt(264, 207, "stop", 14, LW, weight=600) + txt(264, 228, "maybe never", 13, CORAL)),
    cap("exactly once delivery: not possible", f, color=CORAL),
)

# ---------- 6 the pipeline ----------
a, b, c = T(6, "keeps each transfer", 2.0), T(6, "says done", 3.5), T(6, "acknowledgement", 5.0)
d, e = T(6, "dies first", 6.0), T(6, "hands the transfer", 7.0)
figs["AckQueue"] = join(
    pipeline(),
    fade(a, txt(QX, 134, "keeps it until done", 13, MUT)),
    # first transfer: handed out, done, forgotten
    until(b + 0.9, chip(QX - 28, QCY, "tx 1", w=50)),
    during(a + 0.3, b, move(a + 0.35, QX - 28 - (SX - 26), QCY - HCY, chip(SX - 26, HCY, "tx 1", w=50))),
    done_note(b, t_gone=c + 0.8),
    pop(b + 0.95, tick(QX - 28, QCY)) if False else during(b + 0.9, d, tick(QX - 28, QCY)),
    # second transfer: the service dies before saying done, so it is handed out again
    chip(QX + 28, QCY, "tx 2", w=50),
    during(d - 0.6, d + 0.4, move(d - 0.55, QX + 28 - (SX - 26), QCY - HCY, chip(SX - 26, HCY, "tx 2", w=50))),
    crashed(d, e - 0.1),
    fade(e, move(e + 0.05, QX + 28 - (SX - 26), QCY - HCY, chip(SX - 26, HCY, "tx 2", CORAL, INK, 50))),
    fade(c, txt(20, 204, "done = acknowledgement", 14, LW, "start")),
    fade(e, txt(20, 228, "no done, sent again", 14, CORAL, "start")),
    cap("forgotten only after done", e + 0.8),
)

# ---------- 7 done first ----------
a, b, c = T(7, "says done", 2.0), T(7, "queue forgets", 3.5), T(7, "crashes", 5.0)
d, e, f = T(7, "Nobody", 6.0), T(7, "not in her balance", 8.0), T(7, "at most once", 9.5)
figs["DoneFirst"] = join(
    pipeline(),
    queued(t_gone=b + 0.2),
    handed(0.4, t_gone=c),
    done_note(a, t_gone=b + 0.6),
    fade(d, txt(QX, QCY + 5, "empty", 14, CORAL, weight=600)),
    steps_list([("say done", a), ("save coins", 90)], t_crash=c),
    crashed(c),
    balance([(None, 0, LW), (e, LOST_END, CORAL)]),
    cap(f"at most once: {COINS} coins lost", f, color=CORAL),
)

# ---------- 8 save first ----------
a, b, c = T(8, "save the credit", 1.5), T(8, "crash lands", 3.5), T(8, "never heard", 5.5)
d, e, f = T(8, "sends the transfer", 6.5), T(8, "five more", 8.0), T(8, "at least once", 9.0)
figs["SaveFirst"] = join(
    pipeline(),
    queued(),
    handed(0.4, t_gone=b),
    steps_list([("save coins", a), ("say done", 90)], t_crash=b),
    crashed(b, d - 0.2),
    balance([(None, 0, LW), (a, SAVED, LIME), (e, TWICE, CORAL)]),
    fade(c, txt(QX, 134, "never heard done", 13, CORAL)),
    handed(d),
    cap(f"at least once: paid {TWICE}, not {COINS}", f, color=CORAL),
)

# ---------- 9 the stamp ----------
a, b, c = T(9, "stamps every ticket", 1.5), T(9, "list of stamps", 4.5), T(9, "already has one", 6.0)
d, e = T(9, "adds nothing", 7.0), T(9, "says done", 8.0)


def ticket(x, y):
    return rect(x, y, 86, 34, LW, 6) + txt(x + 34, y + 22, "ticket", 13, G, weight=600) + line(f"M{x + 66} {y + 4} V{y + 30}", G, 1.5, True)


figs["StampBook"] = join(
    pipeline(),
    during(a, b - 0.2, ticket(136, 184) + pop(a + 0.5, rect(186, 208, 52, 22, CORAL, 4) + txt(212, 224, "used", 13, INK, weight=600))),
    queued(t_gone=e + 0.8),
    fade(b, txt(20, 198, "stamps", 13, MUT, "start") + stamp(20, 206, "tx 1: paid")),
    handed(c, t_gone=d + 0.6),
    pop(c + 0.5, rect(20, 206, 132, 24, "none", 6, CORAL, 3.5)),
    pop(d, txt(204, 223, "skip", 15, CORAL, weight=600)),
    balance([(None, COINS, LIME)]),
    done_note(e, t_gone=e + 1.0),
    cap("check the stamp, then decide", e + 0.5),
)

# ---------- 10 the key ----------
a, b, c = T(10, "as a log", 2.0), T(10, "has a hash", 4.5), T(10, "receipt lists", 5.5)
d, e = T(10, "place in that list", 7.0), T(10, "names one transfer", 9.0)


def logrow(y, place, coins):
    return rect(40, y, 280, 34, G, 8, MID) + txt(56, y + 22, f"log: {coins} coins to Alice", 13, LW, "start")


figs["LogName"] = join(
    rect(24, 18, 312, 140, P, 12, LW),
    txt(40, 42, "one transaction", 13, MUT, "start"),
    fade(b, txt(320, 42, "hash 0xa1f4", 13, LIME, "end", True, 600)),
    fade(a, logrow(56, 0, 5)),
    fade(c, logrow(100, 1, 3)),
    fade(d, pill(262, 61, 50, 24, "place 0", P, LIME, LW, 12) + pill(262, 105, 50, 24, "place 1", P, LIME, LW, 12)),
    fade(e, drawn("M100 164 V182", e, LIME) + drawn("M260 164 V182", e, LIME) + stamp(34, 188, "0xa1f4 · 0") + stamp(194, 188, "0xa1f4 · 1")),
    fade(e + 0.6, txt(180, 238, "each transfer has its own name", 14, MUT)),
    cap("hash plus place: the key", e + 1.2),
)

# ---------- 11 one database transaction ----------
a, b, c = T(11, "one database transaction", 1.5), T(11, "both are saved", 5.0), T(11, "neither", 6.0)
d = T(11, "only once", 8.0)
figs["OneTransaction"] = join(
    fade(a, rect(36, 26, 288, 108, "none", 14, LIME, 3) + txt(180, 18, "one database transaction", 14, LIME, weight=600)),
    fade(a + 0.3, stamp(56, 46, "stamp 0xa1f4 · 0", LW, G, 176)),
    fade(a + 0.6, rect(56, 88, 176, 28, LW, 6) + txt(144, 107, f"Alice: +{COINS}", 14, G, weight=600)),
    fade(b, rect(16, 156, 160, 66, P, 10, LIME) + txt(96, 180, "commit", 14, LIME, weight=600) + txt(96, 204, "stamp and coins", 13, LW)),
    pop(b + 0.3, tick(276, 61) + tick(276, 103)),
    fade(c, rect(184, 156, 160, 66, P, 10, CORAL) + txt(264, 180, "crash", 14, CORAL, weight=600) + txt(264, 204, "neither one", 13, LW)),
    fade(d, pill(40, 236, 176, 28, "stamp 0xa1f4 · 0", P, CORAL, LW)) ,
    pop(d + 0.4, cross(236, 250, 8) + txt(292, 255, "refused", 13, CORAL, weight=600)),
    cap("both, or neither", d + 0.8, y=290),
)

# ---------- 12 walk: crash before saving ----------
a, b, c = T(12, "arrive", 1.0), T(12, "writes the stamp", 3.0), T(12, "adds five", 4.0)
d, e = T(12, "crashes", 5.0), T(12, "drops both", 6.5)
f, h = T(12, "sends the transfer", 7.5), T(12, "credited", 10.0)
open_box = rect(16, 184, 224, 56, "none", 8, MUT, 2, True) + txt(232, 179, "not committed", 12, MUT, "end")
figs["CrashEarly"] = join(
    pipeline(),
    queued(t_gone=h + 1.9),
    handed(a, t_gone=d),
    during(b, e, open_box),
    during(b, e, stamp(28, 200, "0xa1f4 · 0", MID, LW, 110)),
    during(c, e, rect(146, 200, 82, 24, MID, 6) + txt(187, 217, f"+{COINS}", 14, LW, weight=600)),
    crashed(d, f - 0.2),
    pop(e, txt(130, 218, "both dropped", 15, CORAL, weight=600)) if False else during(e, h - 0.2, txt(130, 218, "both dropped", 15, CORAL, weight=600)),
    handed(f),
    fade(h, stamp(28, 200, "0xa1f4 · 0", LIME, G, 110)),
    balance([(None, int(EARLY[0]), LW), (h, int(EARLY[3]), LIME)]),
    done_note(h + 0.7, t_gone=h + 1.9),
    cap("credited once", h + 0.4),
)

# ---------- 13 walk: crash before done ----------
a, b, c = T(13, "committed", 2.0), T(13, "crashes", 3.5), T(13, "comes back", 5.5)
d, e, f = T(13, "finds the stamp", 7.0), T(13, "adds nothing", 8.0), T(13, "says done", 9.0)
figs["CrashLate"] = join(
    pipeline(),
    queued(t_gone=f + 0.7),
    handed(0.3, t_gone=b),
    fade(a, stamp(28, 200, "0xa1f4 · 0", LIME, G, 110)),
    balance([(None, 0, LW), (a, int(LATE[0]), LIME)]),
    crashed(b, c - 0.2),
    handed(c),
    pop(d, rect(28, 200, 110, 24, "none", 6, CORAL, 3.5)),
    fade(e, txt(184, 217, "add nothing", 14, CORAL, weight=600)),
    done_note(f, t_gone=f + 1.3),
    cap(f"delivered {DELIV} times, Alice has {int(LATE[3])}", f + 0.6),
)

# ---------- 14 effectively once, counted ----------
q = T(14, "effectively once", 1.5)
a, b, c = T(14, "Done first", 6.0), T(14, "Save first", 9.0), T(14, "Save together", 11.0)
SCALE = 232 / max(SAVE[0], TOTAL)


def bar(y, name, value, color, t, note, note_color):
    w = value * SCALE
    return join(txt(16, y - 8, name, 14, LW, "start", weight=600),
                fade(t, g("grow", t, rect(16, y, w, 24, color, 5)) + txt(16 + w - 6, y + 17, f"{value:,}", 13, G, "end", weight=600)),
                fade(t + 0.8, txt(344, y - 8, note, 13, note_color, "end", weight=600)))


LINE = 16 + TOTAL * SCALE
figs["ThousandRuns"] = join(
    fade(0.3, pill(10, 10, 106, 30, "at least once", P, LW, LW, 13) + txt(126, 31, "+", 18, LW)
         + pill(136, 10, 100, 30, "one check", P, LW, LW, 13)),
    fade(q, txt(248, 31, "=", 18, LIME) + pill(260, 4, 92, 42, "", LIME, LIME, G)
         + txt(306, 22, "effectively", 13, G, weight=600) + txt(306, 39, "once", 13, G, weight=600)),
    txt(16, 68, f"{TOTAL:,} deposits of 1 coin, coins credited", 13, MUT, "start"),
    line(f"M{LINE} 92 V242", LW, 2, True),
    bar(100, "say done first", FIRST[0], CORAL, a, f"{FIRST[1]} lost", CORAL),
    bar(156, "save first", SAVE[0], CORAL, b, f"{SAVE[3]} extra", CORAL),
    bar(212, "saved together", BOTH[0], LIME, c, "exact", LIME),
    txt(LINE, 260, f"{TOTAL:,}", 13, LW),
    cap("toy model, random crashes", c + 0.8, y=288, color=MUT, fs=13),
)

# ---------- 15 a stamp saved apart ----------
a, b, c = T(15, "Save the stamp on its own", 0.8), T(15, "loses the deposit", 3.0), T(15, "skips it", 5.0)
d, e, f = T(15, "after the coins", 6.5), T(15, "pays twice", 8.0), T(15, "same gap", 9.0)


def cell(x, y, w, s, color=LW, stroke=MID, dash=False):
    return rect(x, y, w, 34, P if not dash else "none", 8, stroke, 2, dash) + txt(x + w / 2, y + 22, s, 13, color, weight=600)


def crash_mark(x, y):
    return rect(x, y, 56, 34, CORAL, 8) + txt(x + 28, y + 22, "crash", 13, INK, weight=600)


figs["StampApart"] = join(
    txt(16, 30, "stamp first", 14, LW, "start", weight=600),
    fade(a, cell(16, 42, 90, "stamp", LIME, LIME)),
    pop(a + 1.0, crash_mark(114, 42)),
    fade(b, cell(178, 42, 76, "coins", MUT, MUT, True)),
    fade(c, cell(16, 86, 162, "retry: skip", CORAL, CORAL)),
    pop(c + 0.4, txt(300, 92, f"{STAMP_LOST}", 34, CORAL, weight=600)) ,
    txt(16, 152, "coins first", 14, LW, "start", weight=600),
    fade(d, cell(16, 164, 90, "coins", LIME, LIME)),
    pop(d + 0.6, crash_mark(114, 164)),
    fade(d + 0.8, cell(178, 164, 76, "stamp", MUT, MUT, True)),
    fade(e, cell(16, 208, 162, "retry: no stamp", CORAL, CORAL)),
    pop(e + 0.4, txt(300, 214, f"{STAMP_TWICE}", 34, CORAL, weight=600)),
    cap(f"both wrong: Alice sent {COINS}", f, color=CORAL),
)

# ---------- 16 a reorg renames a deposit ----------
a, b = T(16, "transaction hash plus log index", 1.0), T(16, "across the whole block", 3.0)
c, d = T(16, "reorg can move", 5.0), T(16, "change that number", 7.0)
e, f = T(16, "old stamp misses", 8.0), T(16, "paid twice", 9.5)


def block_col(x, title, n, mine, t_mine):
    out = [txt(x + 66, 20, title, 13, LW, weight=600)]
    for i in range(n):
        y = 28 + i * 18
        out.append(rect(x, y, 132, 15, MID, 3) + txt(x + 8, y + 12, f"log {i}", 12, MUT, "start"))
    y = 28 + mine * 18
    out.append(fade(t_mine, rect(x, y, 132, 15, LIME, 3) + txt(x + 8, y + 12, f"log {mine}", 12, G, "start", weight=600)
                    + txt(x + 124, y + 12, "Alice +5", 12, G, "end", weight=600)))
    return join(*out)


figs["MovedKey"] = join(
    block_col(16, "block", IDX_OLD + 1, IDX_OLD, b),
    fade(c, block_col(212, "after a reorg", IDX_NEW + 1, IDX_NEW, d)),
    fade(a, stamp(16, 184, f"0xa1f4 · log {IDX_OLD}", LW, G, 132)),
    fade(d + 0.3, stamp(212, 184, f"0xa1f4 · log {IDX_NEW}", CORAL, INK, 132)),
    pop(e, txt(180, 204, "≠", 24, CORAL, weight=600)),
    pop(f, txt(278, 154, f"Alice: {MOVED_BAD}", 20, CORAL, weight=600)),
    fade(f + 1.0, txt(180, 234, f"place in its transaction: {PLACE_OLD} and {PLACE_NEW}", 14, LIME, weight=600)),
    cap("key on the place inside the transaction", f + 1.4, fs=14),
)

# ---------- 17 Kafka's fine print ----------
a, b, c = T(17, "back into Kafka", 1.5), T(17, "one Kafka transaction", 4.0), T(17, "database is outside", 6.0)
d, e = T(17, "beside the output", 8.0), T(17, "use a key", 10.0)
figs["FinePrint"] = join(
    txt(16, 22, "inside Kafka", 14, LW, "start", weight=600),
    rect(16, 32, 328, 108, P, 12, MID),
    fade(a, pill(30, 66, 84, 40, "input", G, MID) + drawn("M118 86 H140 m-7 -6 l7 6 l-7 6", a + 0.2)
         + pill(146, 66, 68, 40, "app", G, MID) + drawn("M218 86 H240 m-7 -6 l7 6 l-7 6", a + 0.5)
         + pill(246, 66, 84, 40, "output", G, MID)),
    fade(b, rect(24, 42, 312, 90, "none", 10, LIME, 2.5) + txt(180, 124, "place + output, committed together", 13, LIME)),
    fade(c, txt(16, 164, "outside Kafka", 14, CORAL, "start", weight=600) + rect(16, 174, 328, 70, P, 12, CORAL)
         + txt(36, 214, "your database", 14, LW, "start", weight=600) + line("M288 140 V172", CORAL, 3, True)),
    fade(d, pill(176, 182, 156, 24, "reader's place", G, LIME, LW)),
    fade(e, pill(176, 212, 156, 24, "or your own key", G, LIME, LW)),
    cap("read what the promise covers", e + 0.8),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures")
