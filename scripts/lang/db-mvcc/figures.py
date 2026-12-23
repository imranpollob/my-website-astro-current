"""Generate the db-mvcc short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-mvcc/figures.py src/components/shorts/figures/db-mvcc
Values and counts come from the toy store in sims/ (checked by scripts/lang/check.py).
Animation timings come from the narration's word timings in public/shorts/db-mvcc/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
from _bloat import BLOCKS, EVERY, PER_BLOCK, ROWS, run  # noqa: E402
from _mvcc import setup  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-mvcc"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def read_out(name):
    return dict((l.split()[0], l.split()[1:]) for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l)


CASE = read_out("case.out")
ALICE0, BOB0, MOVE, TOTAL = (int(CASE["start"][i]) for i in (0, 1, 3, 5))
TORN = int(CASE["in_place_total_mid_write"][0])
ALICE1, BOB1 = ALICE0 - MOVE, BOB0 + MOVE
CONS = {k: int(v[0]) for k, v in read_out("consistency.out").items()}
TWO = [int(v) for v in read_out("twoqueries.out")["two_snapshots"]]
VALS = [int(v) for v in CASE["alice_values"]]
MADE = [int(v) for v in CASE["alice_made_by"]]
assert CONS["runs_with_waiting_query_versions"] == 0

# The stamps on the cards come from the toy store itself.
S = setup(dict(Alice=ALICE0, Bob=BOB0))
W = S.begin()
S.update(W, "Alice", ALICE1)
OLD_MADE, OLD_UNTIL = S.rows["Alice"][0].made, S.rows["Alice"][0].replaced
assert (OLD_MADE, OLD_UNTIL, W) == (7, 8, 8)

_, CALM, _ = run(False)
_, BUSY, _ = run(True)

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


def out(d, inner):
    return g("out", d, inner)


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def move(d, dx, dy, inner):
    return fade(d, g("move", d, inner, f";--dx:{dx}px;--dy:{dy}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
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


def caption(s, d, color=LIME, y=284, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- the row and its versions, the picture that returns ----------
BW, BH = 84, 60
X0, X1, X2 = 88, 186, 260      # first, second version column
YA, YB = 64, 160               # Alice's row, Bob's row


def vbox(x, y, value, made, until=None, state="on", w=BW):
    """A version: its value, the transaction that made it and the one that replaced it.
    state: on (current), old (replaced), new (not committed), seen (read by a query)."""
    fill, ink, sub, stroke, dash = {
        "on": (LW, G, G, None, False),
        "old": (P, LW, MUT, MID, False),
        "new": (P, LW, MUT, LW, True),
        "seen": (LIME, G, G, None, False),
        "dead": (P, CORAL, CORAL, CORAL, True),
    }[state]
    stamp = f"made {made}" + (f" · until {until}" if until else "")
    return (rect(x, y, w, BH, fill, 9, stroke, 2, dash)
            + txt(x + w / 2, y + 29, value, 23, ink, code=True, weight=600)
            + txt(x + w / 2, y + 50, stamp, 12, sub))


def rowname(y, name):
    return txt(16, y + BH / 2 + 5, name, 15, LW, "start", weight=600)


def badge(x, y, letter, color=LIME, ink=G):
    """A query's mark on the version it reads."""
    return (f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="{color}" stroke="{G}" stroke-width="2"/>'
            + txt(x, y + 5, letter, 13, ink, weight=600))


XA, XB = 84, 192               # old and new column in the two-version picture
VW = 92


def two_rows(new_state="new"):
    u = W
    return (rowname(YA, "Alice") + rowname(YB, "Bob")
            + vbox(XA, YA, ALICE0, 7, u, "old", VW) + vbox(XA, YB, BOB0, 7, u, "old", VW)
            + vbox(XB, YA, ALICE1, 8, None, new_state, VW) + vbox(XB, YB, BOB1, 8, None, new_state, VW))


figs = {}


def put(name, *parts):
    figs[name] = "\n".join(parts)


# 1. Cover.
put("Cover",
    txt(XA + VW / 2, 40, "block 100", 13, MUT), txt(XB + VW / 2, 40, "block 101", 13, MUT),
    two_rows("on"),
    g("pop", .9, badge(XA + VW - 4, YA + 2, "A") + badge(XA + VW - 4, YB + 2, "A")),
    g("pop", 1.5, badge(XB + VW - 4, YA + 2, "B", LW) + badge(XB + VW - 4, YB + 2, "B", LW)),
    caption("Two queries, two versions, no waiting.", 2.0, y=262, fs=15))


# 2. The puzzle: overwrite in place.
def acct(y, name, value):
    return (rect(52, y, 256, 46, P, 8, MID) + txt(70, y + 29, name, 15, LW, "start", weight=600)
            + txt(286, y + 31, value, 22, LW, "end", code=True, weight=600))


t_over = T(2, "Alice first", 6)
t_query = T(2, "A query", 8)
t_adds = T(2, "adds up", 9.5)
t_not = T(2, "not seventy", 11)
put("Vanish",
    txt(180, 26, "balances, overwritten in place", 13, MUT),
    rect(52, 40, 256, 46, P, 8, MID), rect(52, 94, 256, 46, P, 8, MID),
    txt(70, 69, "Alice", 15, LW, "start", weight=600), txt(70, 123, "Bob", 15, LW, "start", weight=600),
    swap(t_over, txt(286, 71, ALICE0, 22, LW, "end", code=True, weight=600),
         txt(286, 71, ALICE1, 22, CORAL, "end", code=True, weight=600)),
    txt(286, 125, BOB0, 22, LW, "end", code=True, weight=600),
    fade(T(2, "moves thirty", 4.5), txt(180, 160, f"block 101: {MOVE} from Alice to Bob", 13, MUT)),
    move(t_query, 0, 24, rect(52, 172, 256, 68, G, 10, LW) + txt(180, 194, "a query adds them up", 13, MUT)),
    fade(t_adds, txt(180, 225, f"{ALICE1} + {BOB0} = {TORN}", 22, CORAL, code=True, weight=600)),
    fade(t_not, txt(180, 262, f"Should be {TOTAL}. Where are {TOTAL - TORN}?", 15, CORAL, weight=600)))

# 4. Never overwrite.
t_pin = T(4, "You pin", 3)
t_new = T(4, "writes a new", 7)
t_keep = T(4, "keeps the old", 8.5)
t_mvcc = T(4, "multiversion", 10)
put("AddVersion",
    txt(180, 30, "the accounts table", 13, MUT),
    rowname(84, "Alice"),
    fade(.2, vbox(XA, 84, ALICE0, 7, None, "on", VW)),
    fade(t_keep, vbox(XA, 84, ALICE0, 7, None, "old", VW)),
    move(t_new, 80, 0, vbox(XB, 84, ALICE1, 8, None, "on", VW)),
    rowname(174, "Bob"), vbox(XA, 174, BOB0, 7, None, "on", VW),
    fade(t_keep, txt(XA + VW / 2, 74, "kept", 12, MUT)),
    fade(t_new, txt(XB + VW / 2, 74, "new copy", 12, LIME, weight=600)),
    caption("MVCC: many versions of a row.", t_mvcc, y=276, fs=15))

# 5. Stamps.
t_made = T(5, "stamped with the number that made", 4.5)
t_repl = T(5, "replaced it", 7)
t_pg = T(5, "Postgres keeps", 8.5)


def stampbox(x, value, state):
    fill, ink, stroke = (LW, G, None) if state == "on" else (P, LW, MID)
    return rect(x, 70, 128, 132, fill, 12, stroke) + txt(x + 64, 112, value, 30, ink, code=True, weight=600)


def stampline(x, y, label, value, ink):
    return txt(x + 64, y, f"{label} {value}", 14, ink, weight=600)


put("Stamps",
    txt(180, 28, "Alice's balance, two versions", 13, MUT),
    stampbox(36, ALICE0, "old"),
    move(.3, 40, 0, stampbox(196, ALICE1, "on")),
    swap(t_pg, stampline(36, 148, "made by", OLD_MADE, LW) + fade(t_repl, stampline(36, 180, "replaced by", OLD_UNTIL, CORAL)),
         stampline(36, 148, "xmin", OLD_MADE, LW) + stampline(36, 180, "xmax", OLD_UNTIL, CORAL)),
    fade(t_made, swap(t_pg, stampline(196, 148, "made by", W, G), stampline(196, 148, "xmin", W, G))
         + swap(t_pg, stampline(196, 180, "replaced by", "none", G), stampline(196, 180, "xmax", 0, G))),
    drawn("M168 130 H190 m-7 -6 l7 6 l-7 6", t_repl, LIME),
    caption("Two stamps on every version.", t_pg, y=260))

# 6. Snapshot.
t_snap = T(6, "takes a snapshot", 2)
t_note = T(6, "which transactions", 3.5)
t_read = T(6, "reads the version", 6.5)
t_not6 = T(6, "none of them replaced", 8.5)
put("Snapshot",
    move(t_snap, -60, 0, rect(16, 18, 328, 50, P, 10, LIME) + txt(32, 48, "query's snapshot:", 14, LW, "start", weight=600)),
    fade(t_note, txt(328, 48, f"committed: {OLD_MADE}", 14, LIME, "end", weight=600)),
    txt(180, 100, "Alice's versions", 13, MUT),
    vbox(62, 114, ALICE0, 7, 8, "old", 108),
    vbox(196, 114, ALICE1, 8, None, "old", 108),
    fade(t_read, vbox(62, 114, ALICE0, 7, 8, "seen", 108)),
    fade(t_read, txt(116, 196, "7 made it ✓", 13, LIME, weight=600)),
    fade(t_not6, txt(116, 218, "8 not in the list ✓", 13, LIME, weight=600)),
    fade(t_not6 + .6, txt(250, 196, "made by 8 ✗", 13, CORAL, weight=600)),
    fade(T(6, "Anything newer", 10), txt(250, 218, "invisible", 13, CORAL, weight=600)),
    caption("Committed before you looked: visible.", T(6, "Anything newer", 10) + .5, y=264))

# 7. The new block beside the old rows.
t_tx8 = T(7, "eight starts", 4)
t_a = T(7, "Alice at twenty", 6.5)
t_b = T(7, "Bob at fifty", 8)
t_tr = T(7, "transfer row", 9)
t_hid = T(7, "Nothing is committed", 10)
put("NewBlock",
    txt(XA + VW / 2, 46, "block 100", 13, MUT),
    fade(t_tx8, txt(XB + VW / 2, 46, "block 101", 13, LW, weight=600)),
    rowname(YA, "Alice"), rowname(YB, "Bob"),
    swap(t_a, vbox(XA, YA, ALICE0, 7, None, "on", VW), vbox(XA, YA, ALICE0, 7, W, "on", VW)),
    swap(t_b, vbox(XA, YB, BOB0, 7, None, "on", VW), vbox(XA, YB, BOB0, 7, W, "on", VW)),
    move(t_a, 56, 0, vbox(XB, YA, ALICE1, 8, None, "new", VW)),
    move(t_b, 56, 0, vbox(XB, YB, BOB1, 8, None, "new", VW)),
    move(t_tr, 0, 16, rect(60, 232, 240, 28, P, 7, LW, 2, True) + txt(180, 251, f"transfer: Alice → Bob, {MOVE}", 13, LW)),
    pop(t_hid, rect(296, 100, 56, 50, G, 8, CORAL) + txt(324, 121, "not", 12, CORAL, weight=600) + txt(324, 138, "seen", 12, CORAL, weight=600)),
    caption("Transaction 8 is still open.", t_hid, y=284, color=LW))

# 8. Query A lands mid write.
t_start = T(8, "Query A", 0.6)
t_seven = T(8, "holds seven", 2.5)
t_skip = T(8, "skips", 4.5)
t_50 = T(8, "reads fifty", 5.5)
t_20 = T(8, "reads twenty", 7)
t_70 = T(8, "seventy", 8)
t_nowait = T(8, "never waited", 10)
put("QueryA",
    pop(t_start, badge(28, 24, "A")),
    fade(t_seven, txt(48, 29, "snapshot: 7 yes, 8 no", 14, LW, "start", weight=600)),
    two_rows("new"),
    fade(t_skip, txt(XB + VW / 2, 144, "skipped", 12, CORAL, weight=600)),
    fade(t_50, rect(XA - 3, YA - 3, VW + 6, BH + 6, "none", 11, LIME, 4)),
    pop(t_50, badge(XA + VW - 4, YA + 2, "A")),
    fade(t_20, rect(XA - 3, YB - 3, VW + 6, BH + 6, "none", 11, LIME, 4)),
    pop(t_20, badge(XA + VW - 4, YB + 2, "A")),
    fade(t_70, txt(180, 250, f"{ALICE0} + {BOB0} = {TOTAL}", 20, LIME, code=True, weight=600)),
    caption("No waiting on the writer.", t_nowait, y=282))

# 9. Commit switches the view.
t_commit = T(9, "commits", 1.3)
t_qb = T(9, "Query B", 5)
t_sees = T(9, "twenty and fifty", 6.5)
t_still = T(9, "still running", 8.5)
t_add = T(9, "add up", 12)
new_dashed = vbox(XB, YA, ALICE1, 8, None, "new", VW) + vbox(XB, YB, BOB1, 8, None, "new", VW)
new_solid = vbox(XB, YA, ALICE1, 8, None, "on", VW) + vbox(XB, YB, BOB1, 8, None, "on", VW)
put("CommitSwitch",
    rowname(YA, "Alice"), rowname(YB, "Bob"),
    vbox(XA, YA, ALICE0, 7, 8, "old", VW), vbox(XA, YB, BOB0, 7, 8, "old", VW),
    swap(t_commit, new_dashed, new_solid),
    pop(t_commit, pill(120, 12, 120, 30, "8 committed", LIME, LIME, G, 14)),
    badge(XA + VW - 4, YA + 2, "A"), badge(XA + VW - 4, YB + 2, "A"),
    pop(t_qb, badge(XB + VW - 4, YA + 2, "B", LW)),
    pop(t_sees, badge(XB + VW - 4, YB + 2, "B", LW)),
    fade(t_still, rect(XA - 3, YA - 3, VW + 6, BH + 6, "none", 11, LIME, 4) + rect(XA - 3, YB - 3, VW + 6, BH + 6, "none", 11, LIME, 4)),
    fade(t_add, txt(XA + VW / 2, 248, f"A: {ALICE0}+{BOB0}={TOTAL}", 15, LIME, code=True, weight=600)
         + txt(XB + VW / 2 + 12, 248, f"B: {ALICE1}+{BOB1}={TOTAL}", 15, LW, code=True, weight=600)),
    caption("Before or after. Never a mix.", t_add + .6, y=282))

# 10. Three designs.
t_orders = T(10, "ten thousand", 4)
t_plain = T(10, "about six thousand", 7)
t_lock = T(10, "A lock", 9)
t_wait = T(10, "someone waited", 11)
t_ver = T(10, "Versions", 12.5)
t_q = T(10, "no query waited", 14)
t_two = T(10, "Two writers", 15.5)


def rowbar(y, name):
    return rect(10, y, 340, 44, P, 9, MID) + txt(24, y + 27, name, 14, LW, "start", weight=600)


put("ThreeDesigns",
    fade(t_orders, txt(180, 22, f"{CONS['runs']:,} random orders, toy model", 13, MUT)),
    txt(196, 48, "wrong totals", 13, MUT), txt(298, 48, "had to wait", 13, MUT),
    rowbar(60, "overwrite"), rowbar(112, "one lock"), rowbar(164, "versions"),
    pop(t_plain, txt(196, 88, f"{CONS['wrong_total_in_place']:,}", 19, CORAL, code=True, weight=600)),
    fade(t_plain, txt(298, 87, "nobody", 13, MUT)),
    pop(t_lock, txt(196, 140, CONS["wrong_total_lock"], 19, LIME, code=True, weight=600)),
    pop(t_wait, txt(298, 140, f"{CONS['runs_with_waiting_lock']:,}", 19, CORAL, code=True, weight=600)),
    pop(t_ver, txt(196, 192, CONS["wrong_total_versions"], 19, LIME, code=True, weight=600)),
    pop(t_q, txt(298, 191, "no query", 13, LIME, weight=600)),
    fade(t_two, rect(56, 224, 248, 34, G, 9, CORAL) + txt(180, 246, "writer 1 → row ← writer 2 waits", 13, CORAL, weight=600)),
    caption("Versions free readers, not writers.", t_two + .6, y=284))

# 11. Old versions pile up, then are cleaned.
t_left = T(11, "leaves an old", 1)
t_dead = T(11, "dead weight", 4.5)
t_rm = T(11, "removes it", 6)
t_free = T(11, "marks its space", 7)
t_vac = T(11, "vacuuming", 9)
vals = VALS
assert VALS[:2] == [ALICE0, ALICE1]
xs = [14, 100, 186, 272]
boxes = []
for i, (v, x) in enumerate(zip(vals, xs)):
    made = MADE[i]
    if i < 3:
        t_in = .2 if i == 0 else t_left + .5 * (i - 1)
        t_rep = t_left + .5 * i
        boxes.append(out(t_rm + .2 * i,
                         fade(t_in, vbox(x, 96, v, made, None, "old", 74))
                         + fade(t_dead + .2 * i, vbox(x, 96, v, made, None, "dead", 74))))
        boxes.append(fade(t_free + .2 * i, rect(x, 96, 74, BH, "none", 9, MID, 2, True) + txt(x + 37, 131, "free", 13, MUT)))
    else:
        boxes.append(fade(t_left + 1.1, vbox(x, 96, v, made, None, "on", 74)))
put("Cleanup",
    txt(180, 40, "Alice's balance after a few blocks", 13, MUT),
    *boxes,
    out(t_rm + .4, fade(t_left + .8, txt(143, 180, "old versions", 13, MUT))),
    fade(t_left + 1.1, txt(309, 180, "current", 13, LW, weight=600)),
    move(t_rm, -220, 0, pill(196, 204, 100, 34, "cleaner", LIME, LIME, G, 14)),
    caption("Postgres calls this vacuum.", t_vac, y=276))

# 12. One old snapshot holds the rest.
t_rep = T(12, "starts a report", 1)
t_old = T(12, "older than all", 5)
t_cant = T(12, "one simple rule", 7.5)
t_stay = T(12, "has to stay", 13)
chain = []
for i, (v, x) in enumerate(zip(vals, xs)):
    box = vbox(x, 110, v, MADE[i], None, "old" if i < 3 else "on", 74)
    chain.append(box if i == 0 else fade(t_old + .35 * i, box))
put("LongReport",
    move(t_rep, -90, 0, pill(14, 22, 150, 40, "report, hours", CORAL, CORAL, INK, 14)),
    drawn("M51 62 V102 m-6 -7 l6 7 l6 -7", t_rep + .6, CORAL, 3),
    fade(t_rep + .8, txt(64, 88, "reads this one", 12, CORAL, "start", weight=600)),
    *chain,
    move(t_cant, 0, 30, pill(116, 224, 128, 36, "cleaner waits", P, MUT, MUT, 14)),
    fade(t_stay, rect(8, 104, 258, BH + 12, "none", 11, CORAL, 3) + txt(137, 196, "all three must stay", 14, CORAL, weight=600)),
    fade(t_stay + .4, txt(309, 196, "current", 13, LW, weight=600)),
    caption("Replaced after its snapshot: kept.", t_stay + .8, y=288, color=CORAL))

# 13. The table grows sixfold.
CX0, CX1, CY0, CY1 = 58, 330, 232, 40


def px(block):
    return CX0 + (CX1 - CX0) * block / BLOCKS


def py(slots):
    return CY0 - (CY0 - CY1) * slots / 6000


def path(hist):
    return "M" + " L".join(f"{px(b):.1f} {py(s):.1f}" for b, s, _ in hist)


t_rows = T(13, "one thousand balances", 3)
t_clean = T(13, "With cleaning", 6)
t_open = T(13, "With the report", 9)
t_20 = T(13, "two thousand", 10.5)
t_100 = T(13, "six thousand", 13)
grid = []
for v in (0, 2000, 4000, 6000):
    grid.append(line(CX0, py(v), CX1, py(v), MID, 1) + txt(CX0 - 8, py(v) + 4, f"{v:,}", 12, MUT, "end"))
put("Grows",
    txt(CX0 - 46, 22, "versions in the file, toy model", 13, MUT, "start"),
    *grid,
    txt(px(0), 250, "0", 12), txt(px(20), 250, "20", 12), txt(px(100), 250, "100 blocks", 12, MUT, "end"),
    fade(t_rows, f'<circle cx="{px(0):g}" cy="{py(ROWS):g}" r="5" fill="{LW}"/>'),
    drawn(path(CALM), t_clean, LIME, 3),
    fade(t_clean + 1.0, txt(px(100), py(1500) - 9, f"cleaned: {max(h[1] for h in CALM):,}", 13, LIME, "end", weight=600)),
    drawn(path(BUSY), t_open, CORAL, 3),
    pop(t_20, f'<circle cx="{px(20):g}" cy="{py(BUSY[20][1]):g}" r="5" fill="{CORAL}"/>'
        + txt(px(20) - 2, py(BUSY[20][1]) - 12, f"{BUSY[20][1]:,}", 14, CORAL, weight=600)),
    pop(t_100, f'<circle cx="{px(100):g}" cy="{py(BUSY[100][1]):g}" r="5" fill="{CORAL}"/>'
        + txt(px(100) - 12, py(BUSY[100][1]) + 2, f"report open: {BUSY[100][1]:,}", 13, CORAL, "end", weight=600)),
    caption(f"{ROWS:,} rows. {PER_BLOCK} change per block. Clean every {EVERY} blocks.", t_rows, y=282, color=LW, fs=12))

# 14. Cleaning frees room, not disk.
LIVE, DEAD, SLOTS = ROWS, BUSY[100][2], BUSY[100][1]
assert LIVE + DEAD == SLOTS
FX, FW = 20, 320
lw_ = FW * LIVE / SLOTS
t_end = T(14, "report ends", .8)
t_rm = T(14, "removes", 2.2)
t_same = T(14, "stays the same", 5)
t_mark = T(14, "marked free", 7)
t_fill = T(14, "later versions", 8.5)
t_os = T(14, "does not hand", 11)
put("SameSize",
    out(t_end + .3, pill(115, 18, 130, 30, "report open", CORAL, CORAL, INK, 13)),
    fade(t_end + .6, pill(115, 18, 130, 30, "report done", P, MUT, MUT, 13)),
    txt(FX, 74, "the table's file, toy model", 13, MUT, "start"),
    rect(FX, 84, lw_, 64, LW, 6), txt(FX + lw_ / 2, 114, f"{LIVE:,}", 14, G, weight=600), txt(FX + lw_ / 2, 134, "live", 12, G),
    out(t_rm, rect(FX + lw_ + 4, 84, FW - lw_ - 4, 64, CORAL, 6)
        + txt(FX + lw_ + (FW - lw_) / 2, 121, f"{DEAD:,} dead", 15, INK, weight=600)),
    fade(t_rm + .2, rect(FX + lw_ + 4, 84, FW - lw_ - 4, 64, P, 6, MUT, 2, True)),
    fade(t_rm + .2, out(t_fill, txt(FX + lw_ + (FW - lw_) / 2, 121, "empty", 15, MUT, weight=600))),
    g("grow", t_fill, rect(FX + lw_ + 8, 88, 80, 56, LIME, 4)),
    fade(t_fill + .5, txt(FX + lw_ + 48, 121, "new", 13, G, weight=600) + txt(FX + lw_ + 176, 121, "free", 13, MUT)),
    fade(t_same, line(FX, 162, FX + FW, 162, LW) + line(FX, 156, FX, 168, LW) + line(FX + FW, 156, FX + FW, 168, LW)
         + txt(180, 184, f"still {SLOTS:,} slots on disk", 14, LW, weight=600)),
    fade(t_mark, txt(180, 210, "free for later versions", 13, LIME, weight=600)),
    pop(t_os, rect(96, 226, 168, 30, P, 8, CORAL) + txt(180, 246, "✗ back to the system", 13, CORAL, weight=600)),
    caption("Space reused, not returned.", t_os + .5, y=284))

# 15. Two queries, two moments.
t_stmt = T(15, "new snapshot for every", 4)
t_al = T(15, "reading Alice", 7.5)
t_bo = T(15, "Bob in the next", 9)
t_between = T(15, "between them", 11)
t_one = T(15, "Use one query", 12)
t_rr = T(15, "repeatable read", 14.5)
a_two, b_two, sum_two = TWO
assert (a_two, b_two, sum_two) == (ALICE0, BOB1, 100)
put("TwoQueries",
    txt(20, 16, "a snapshot per query", 13, MUT, "start"),
    line(20, 70, 340, 70, MID),
    move(t_al, -30, 0, pill(30, 52, 110, 36, f"Alice {a_two}", P, LW, LW, 14)),
    fade(t_bo - .4, line(176, 40, 176, 100, LIME, 3) + txt(176, 36, "commit 8", 13, LIME, weight=600)),
    move(t_bo + .2, -30, 0, pill(214, 52, 110, 36, f"Bob {b_two}", P, LW, LW, 14)),
    fade(t_between + .5, txt(180, 126, f"{a_two} + {b_two} = {sum_two}, not {TOTAL}", 19, CORAL, code=True, weight=600)),
    fade(t_one, line(20, 148, 340, 148, MID) + txt(20, 170, "one snapshot for both", 13, MUT, "start")),
    fade(t_one + .4, rect(24, 184, 312, 54, "none", 12, LIME, 3)
         + pill(34, 193, 110, 36, f"Alice {ALICE0}", P, LW, LW, 14) + pill(216, 193, 110, 36, f"Bob {BOB0}", P, LW, LW, 14)),
    fade(t_rr, txt(180, 262, f"{ALICE0} + {BOB0} = {TOTAL}", 19, LIME, code=True, weight=600)),
    caption("Postgres: repeatable read.", t_rr + .5, y=288, fs=13))


# 16. A node has the same trap: copy on write pages.
def page(x, y, label, state):
    fill, ink, stroke, dash = {"on": (LW, G, None, False), "old": (P, CORAL, CORAL, False),
                               "new": (LIME, G, None, False)}[state]
    return rect(x, y, 52, 40, fill, 6, stroke, 2, dash) + txt(x + 26, y + 25, label, 13, ink, code=True, weight=600)


t_reth = T(16, "uses a database", 1.2)
t_copy = T(16, "copy pages", 4)
t_stay = T(16, "stays on", 5.5)
t_grow = T(16, "grow quickly", 11)
t_short = T(16, "Keep reads short", 12.5)
PX = [26, 92, 158]
pages = [page(PX[i], 74, f"p{i + 1}", "on") for i in range(3)]
copies = []
for i in range(3):
    copies.append(move(t_copy + .5 * i, 0, -52, page(PX[i], 126, f"p{i + 1}′", "new")))
    copies.append(fade(t_copy + .5 * i + .3, page(PX[i], 74, f"p{i + 1}", "old")))
grown = []
for k in range(2):
    for i in range(5):
        grown.append(pop(t_grow + .12 * (k * 5 + i), page(26 + 66 * i, 178 + 46 * k, "old", "old")))
put("NodeTrap",
    fade(t_reth, txt(26, 34, "Reth node: MDBX pages", 14, LW, "start", weight=600)),
    *pages, *copies,
    move(t_stay, 80, 0, pill(236, 74, 108, 40, "long read", CORAL, CORAL, INK, 13)),
    drawn("M234 94 H214 m7 -6 l-7 6 l7 6", t_stay + .5, CORAL, 3),
    out(t_grow - .1, fade(t_stay + .7, txt(290, 140, "old pages", 12, CORAL) + txt(290, 156, "can't be reused", 12, CORAL))),
    *grown,
    caption("Keep reads short.", t_short, y=290))


for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures;", "narration timings" if CARDS else "placeholder timings")
