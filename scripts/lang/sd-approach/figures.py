"""Generate the sd-approach short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-approach/figures.py src/components/shorts/figures/sd-approach
Every number comes from sims/_facts.py and sims/estimate.out / walk.out, which scripts/lang/check.py checks
against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-approach/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-approach"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts as F  # noqa: E402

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


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


EST, WALK = read("estimate.out"), read("walk.out")
DAY = int(find(EST, r"shop per day (\d+)")[0][0])
AVG = float(find(EST, r"shop average per second ([\d.]+)")[0][0])
PEAK = float(find(EST, r"shop peak per second ([\d.]+)")[0][0])
GAP = float(find(EST, r"seconds between checks ([\d.]+)")[0][0])
BIG = int(find(EST, r"billion average per second (\d+)")[0][0])
RATIO = int(find(EST, r"billion over shop (\d+)")[0][0])
DISK = int(find(EST, r"disk operations a second (\d+)")[0][0])
ROOM = int(find(EST, r"headroom over peak (\d+)")[0][0])
STEPS = [(n, int(m)) for n, m in find(EST, r"step (.+) (\d+)")]
assert [n for n, _ in STEPS] == [n for n, _ in F.STEPS]
assert DAY == F.per_day(F.USERS) and DAY == 10000 and RATIO == 1000000
N_USERS, N_CHECKS, N_SECS, N_PEAK = f"{F.USERS:,}", F.CHECKS_PER_USER, f"{F.SECONDS_PER_DAY:,}", F.PEAK_FACTOR
N_DAY = f"{DAY:,}"
SPEED = find(EST, r"speed target (\d+) in 100 under (\d+) ms")[0]
assert (int(SPEED[0]), int(SPEED[1])) == (F.SPEED_PCT, F.SPEED_MS)
ROWS_DB = {pid: (who, int(amt), st) for pid, who, amt, st in find(EST, r"row (\w+) (\w+) (\d+) (\w+)")}
assert ROWS_DB == F.AMOUNTS
S_AVG, S_PEAK, S_GAP = f"{AVG:.2f}", f"{PEAK:.2f}", f"{GAP:.0f}"
assert (S_AVG, S_PEAK, S_GAP) == ("0.12", "0.35", "9")
assert [l for l in WALK if l.startswith("copies 1")][0].endswith("returns None")
assert [l for l in WALK if l.startswith("copies 2")][0].endswith("returns paid")


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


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


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def hline(x1, x2, y, color=LW, w=2.5):
    """Horizontal arrow from x1 to x2 (either direction)."""
    s = 1 if x2 > x1 else -1
    return line(f"M{x1:g} {y:g} H{x2:g} m{-8 * s} -6 l{8 * s} 6 l{-8 * s} 6", color, w)


def chip(cx, cy, s, fill=LIME, ink=G, w=42, h=20):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 6) + txt(cx, cy + 4.3, s, 12, ink, weight=600)


def join(*parts):
    return "\n".join(parts)


def steps(cur):
    """The progress strip: six steps, the current one lit. Same on every step card."""
    out = []
    for i in range(6):
        x = 40 + 56 * i
        if i:
            out.append(line(f"M{x - 47} 16 H{x - 9}", MID, 2))
        n = i + 1
        if n < cur:
            out.append(circle(x, 16, 9, MID) + txt(x, 20.5, n, 12, LW, weight=600))
        elif n == cur:
            out.append(g("pop", 0.1, circle(x, 16, 10, LIME) + txt(x, 20.5, n, 12, G, weight=600)))
        else:
            out.append(circle(x, 16, 9, P, MID, 1.5) + txt(x, 20.5, n, 12, MUT, weight=600))
    return "".join(out)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    rect(16, 14, 328, 214, P, 14, LW, 2.5),
    line("M180 30 V214", MID, 2, True), line("M28 118 H332", MID, 2, True),
    g("up", 0.2, "".join(
        tick(40, 48 + 20 * i) + rect(56, 44 + 20 * i, w, 8, LW if i < 2 else MID, 4) for i, w in enumerate((82, 96, 64)))),
    g("up", 0.7, txt(256, 54, f"{N_DAY} a day", 15, LW, weight=600) + txt(256, 78, f"÷ {N_SECS}", 15, MUT)
      + txt(256, 104, f"≈ {S_AVG} a second", 15, LIME, weight=600)),
    g("up", 1.2, rect(30, 146, 34, 36, LW, 7) + hline(64, 80, 164, LW, 2.5) + rect(80, 146, 34, 36, LW, 7)
      + hline(114, 130, 164, LW, 2.5) + rect(130, 146, 34, 36, LIME, 7) + line("M138 160 H156 M138 168 H156", G, 2.5)),
    g("up", 1.7, line("M200 150 H312", LW, 4) + line("M256 150 L246 198 H266 Z", MID, 3)
      + line("M214 150 V172 M298 150 V172", LW, 2) + rect(196, 172, 36, 8, LIME, 4) + rect(280, 172, 36, 8, CORAL, 4)),
    cap("an order for an open question", 2.2, y=262),
)

# ---------- 2 the puzzle ----------
t_how, t_fast, t_dies, t_guess = (T(2, "How many users", 2.6), T(2, "How fast", 3.8), T(2, "What if a machine dies", 4.6),
                                  T(2, "Draw boxes now", 8.0))
figs["OpenQuestion"] = join(
    g("up", 0.2, rect(16, 14, 328, 46, LW, 12) + line("M52 60 L40 76 L74 60 Z", LW, 2)
      + txt(180, 44, "Design a payment status page.", 16, G, weight=600)),
    g("fade", 0.5, rect(16, 90, 328, 150, P, 12, MID, 2)),
    g("pop", t_how, circle(70, 134, 24, MID) + txt(70, 145, "?", 30, LIME, weight=600) + txt(70, 178, "how many?", 13, MUT)),
    g("pop", t_fast, circle(180, 134, 24, MID) + txt(180, 145, "?", 30, LIME, weight=600) + txt(180, 178, "how fast?", 13, MUT)),
    g("pop", t_dies, circle(290, 134, 24, MID) + txt(290, 145, "?", 30, LIME, weight=600) + txt(290, 178, "if it fails?", 13, MUT)),
    g("fade", t_guess, g("shake", t_guess + 0.2, rect(36, 196, 124, 32, P, 8, CORAL, 2, True) + txt(98, 217, "guess", 14, CORAL, weight=600)
                         + rect(200, 196, 124, 32, P, 8, CORAL, 2, True) + txt(262, 217, "guess", 14, CORAL, weight=600))),
    cap("boxes with nothing under them", t_guess + 1.0, y=272),
)

# ---------- 4 the six steps ----------
cues4 = [T(4, "Ask what it must do", 1.0), T(4, "Estimate the size", 2.4), T(4, "Sketch the calls", 3.6),
         T(4, "Draw the simplest design", 5.0), T(4, "Deepen the weakest part", 6.6), T(4, "Name the trade-offs", 8.2)]
t_min = T(4, "Forty five minutes", 10.0)
LABELS = ["Ask what it must do", "Estimate the size", "Sketch the calls and data", "Draw the simplest design",
          "Deepen the weakest part", "Name the trade-offs"]
per_min = (344 - 10) / F.ROUND_MINUTES
parts, x = [], 8.0
for i, (_, m) in enumerate(STEPS):
    w = m * per_min
    col = LIME if i == 4 else LW
    parts.append(g("grow", cues4[i], rect(x, 40, w, 32, col, 6)))
    parts.append(g("fade", cues4[i] + 0.3, txt(x + w / 2, 62, i + 1, 15, G, weight=600)))
    y = 98 + 30 * i
    parts.append(g("up", cues4[i], circle(24, y, 11, LIME if i == 4 else LW) + txt(24, y + 5, i + 1, 14, G, weight=600)
                   + txt(46, y + 5.5, LABELS[i], 15, LW, "start", weight=600) + txt(344, y + 5, f"{STEPS[i][1]} min", 14, MUT, "end")))
    x += w + 2
parts.append(g("fade", t_min, txt(8, 31, f"a suggested {F.ROUND_MINUTES} minutes", 13, MUT, "start")))
parts.append(cap("a suggestion, not a rule", t_min + 1.2, y=284))
figs["SixSteps"] = join(*parts)

# ---------- 5 functional requirements ----------
t_menu, t_pay, t_chk, t_ref, t_out, t_agree = (T(5, "Think of a menu", 0.4), T(5, "Alice pays", 3.4), T(5, "Alice checks", 4.6),
                                               T(5, "refunds are out", 7.0), T(5, "out for now", 7.8), T(5, "agree on the short list", 9.4))
figs["MustDo"] = join(
    steps(1),
    g("fade", 0.3, rect(16, 40, 328, 224, P, 12, MID, 2)),
    g("fade", t_menu, txt(30, 66, "the menu: what it must do", 13, MUT, "start")),
    g("up", t_pay, rect(28, 80, 304, 40, G, 9, MID) + tick(52, 100) + txt(74, 106, "Alice pays", 16, LW, "start", weight=600)),
    g("up", t_chk, rect(28, 128, 304, 40, G, 9, MID) + tick(52, 148) + txt(74, 154, "Alice checks the payment", 16, LW, "start", weight=600)),
    g("up", t_ref, rect(28, 176, 304, 40, G, 9, MID) + txt(74, 202, "refunds", 16, MUT, "start", weight=600)),
    drawn("M70 196 H140", t_out, CORAL, 3),
    g("pop", t_out + 0.2, pill(250, 185, 70, 22, "not now", P, MUT, MUT, 12)),
    g("pop", t_agree, pill(100, 224, 160, 30, "agreed together", LIME, LIME, G, 14)),
)

# ---------- 6 non-functional requirements ----------
ROWS = [("scale", f"{N_USERS} users a day"), ("speed", f"{SPEED[0]} in 100 under {SPEED[1]} ms"), ("uptime", "up when Alice checks"),
        ("accuracy", "no payment lost or doubled"), ("cost", "a small bill")]
cues6 = [T(6, "how many users", 1.0), T(6, "how fast", 2.6), T(6, "how often it may be down", 3.6),
         T(6, "how exact", 5.2), T(6, "how costly", 6.2)]
t_pil, t_most = T(6, "Cloud guides", 7.4), T(6, "say which matters most", 11.0)
parts = [steps(1), g("fade", 0.3, rect(16, 38, 328, 228, P, 12, MID, 2))]
for i, (lab, val) in enumerate(ROWS):
    y = 48 + 43 * i
    parts.append(g("up", cues6[i], rect(28, y, 304, 38, G, 9, MID) + txt(42, y + 24, lab, 15, LW, "start", weight=600)
                   + txt(320, y + 24, val, 13, MUT if i != 3 else LW, "end")))
parts.append(g("fade", t_most, rect(28, 48 + 43 * 3, 304, 38, "none", 9, LIME, 3)))
parts.append(g("fade", t_pil, txt(180, 282, "made-up numbers for the example", 13, MUT)))
figs["HowWell"] = join(*parts)

# ---------- 7 the estimate ----------
t_th, t_day, t_sec, t_gap, t_pk, t_one, t_made = (T(7, "One thousand users", 1.4), T(7, "A day has", 4.6), T(7, "So that is about", 7.0),
                                                   T(7, "about one check every nine seconds", 7.4), T(7, "Guess peak", 9.0),
                                                   T(7, "under one a second", 11.2), T(7, "made up", 12.4))
PANELS = [
    (t_th, f"{N_USERS} users × {N_CHECKS} checks a day", f"{N_DAY} a day"),
    (t_sec - 0.8, f"{N_DAY} ÷ {N_SECS} seconds in a day", f"{S_AVG} a second"),
    (t_pk, f"× {N_PEAK} for the peak", f"{S_PEAK} a second"),
]
parts = [steps(2)]
for i, (t, expr, res) in enumerate(PANELS):
    y = 38 + 62 * i
    parts.append(g("up", t, rect(16, y, 328, 54, P, 10, LW if i == 2 else MID, 2) + txt(30, y + 20, expr, 13, MUT, "start")
                   + txt(30, y + 44, res, 22, LIME, "start", weight=600)))
parts.append(g("fade", t_gap, txt(330, 38 + 62 + 44, f"1 every {S_GAP} s", 13, LW, "end")))
parts += [
    g("fade", t_pk, txt(16, 238, "peak against one a second", 13, MUT, "start")),
    g("fade", t_pk, rect(16, 246, 328, 14, MID, 7)),
    g("grow", t_pk + 0.3, rect(16, 246, 328 * PEAK, 14, LIME, 7)),
    g("fade", t_one, txt(344, 238, "1 a second", 13, LW, "end")),
    g("fade", t_made, txt(180, 284, "made-up numbers for the example", 13, MUT)),
]
figs["SizeIt"] = join(*parts)

# ---------- 8 calls and data ----------
t_in, t_pay, t_chk, t_store, t_id, t_status, t_tog = (T(8, "what goes in and out", 0.6), T(8, "The first call is pay", 2.4),
                                                     T(8, "The second is check", 5.8), T(8, "what you store", 9.6),
                                                     T(8, "an id, who paid", 9.9), T(8, "and the status", 12.4), T(8, "Together", 14.0))
figs["CallsAndData"] = join(
    steps(3),
    g("up", t_pay, rect(16, 38, 328, 38, P, 10, LW) + pill(24, 45, 50, 24, "pay", LIME, LIME, G, 13)
      + txt(86, 62, "POST /payments → id", 13, LW, "start", code=True)),
    g("up", t_chk, rect(16, 84, 328, 38, P, 10, LW) + pill(24, 91, 50, 24, "check", LIME, LIME, G, 13)
      + txt(86, 108, "GET /payments/id → status", 13, LW, "start", code=True)),
    g("fade", t_store, rect(16, 138, 328, 104, P, 10, MID, 2)),
    g("fade", t_store + 0.2, txt(30, 162, "id", 13, MUT, "start") + txt(96, 162, "who", 13, MUT, "start")
      + txt(170, 162, "amount", 13, MUT, "start") + txt(262, 162, "status", 13, MUT, "start") + line("M28 172 H332", MID, 2)),
    g("up", t_id, txt(30, 198, "p17", 15, LW, "start", code=True) + txt(96, 198, ROWS_DB["p17"][0], 15, LW, "start")
      + txt(170, 198, ROWS_DB["p17"][1], 15, LW, "start") + txt(262, 198, ROWS_DB["p17"][2], 15, LIME, "start", weight=600)),
    g("up", t_status, txt(30, 226, "p18", 15, LW, "start", code=True) + txt(96, 226, ROWS_DB["p18"][0], 15, LW, "start")
      + txt(170, 226, ROWS_DB["p18"][1], 15, LW, "start") + txt(262, 226, ROWS_DB["p18"][2], 15, MUT, "start", weight=600)),
    cap("calls on top, stored data below", t_tog, y=272),
)

# ---------- 9 the simplest design ----------
BOX = [("client", 16), ("service", 140), ("database", 264)]
t_cl, t_sv, t_db, t_pk2, t_hd, t_room = (T(9, "A client calls", 2.0), T(9, "The service reads", 4.0), T(9, "one database", 5.6),
                                         T(9, "Our peak", 7.0), T(9, "A Google guide", 8.8), T(9, "room to spare", 14.6))
t_back = t_db + 1.0
parts = [steps(4)]
for i, (name, x0) in enumerate(BOX):
    parts.append(g("up", 0.3 + 0.15 * i, rect(x0, 86, 80, 56, LW, 10) + txt(x0 + 40, 119, name, 14, G, weight=600)))
parts += [
    g("fade", 0.9, hline(96, 140, 104, MUT, 2) + hline(220, 264, 104, MUT, 2) + hline(140, 96, 124, MUT, 2) + hline(264, 220, 124, MUT, 2)),
    g("out", t_back - 0.1, g("pop", t_cl, move(t_sv, -124, 0, chip(242, 104, "check")))),
    g("pop", t_back, move(t_back + 0.8, 124, 0, chip(118, 124, "paid", LW, G))),
    g("pop", t_back + 1.6, tick(56, 164, LIME, 4)),
    g("fade", t_pk2, rect(16, 178, 328, 80, P, 10, MID, 2)),
    g("fade", t_pk2 + 0.1, txt(30, 204, "our peak", 14, MUT, "start") + txt(330, 204, f"{S_PEAK} a second", 16, LW, "end", weight=600)),
    g("fade", t_hd, txt(30, 230, "one hard drive", 14, MUT, "start") + txt(330, 230, f"about {DISK} a second", 16, LW, "end", weight=600)),
    g("pop", t_room, txt(180, 251, f"over {ROOM // 100 * 100} times the room", 14, LIME, weight=600)),
    cap("fewer boxes, fewer ways to fail", t_room + 0.8, y=284),
]
figs["SimpleDesign"] = join(*parts)

# ---------- 10 what breaks first ----------
t_c, t_s, t_d, t_one, t_dies, t_fail, t_req = (T(10, "the client", 1.4), T(10, "the service", 2.4), T(10, "the database", 3.4),
                                               T(10, "one machine", 8.0), T(10, "If it dies", 9.0), T(10, "every check fails", 11.4),
                                               T(10, "never lose one", 13.6))
parts = [steps(5)]
for i, (name, x0) in enumerate(BOX):
    parts.append(rect(x0, 86, 80, 56, LW, 10) + txt(x0 + 40, 119, name, 14, G, weight=600))
parts.append(hline(96, 140, 104, MUT, 2) + hline(220, 264, 104, MUT, 2) + hline(140, 96, 124, MUT, 2) + hline(264, 220, 124, MUT, 2))
for t, x0 in ((t_c, 16), (t_s, 140)):
    parts.append(g("out", t + 0.9, g("fade", t, rect(x0 - 4, 82, 88, 64, "none", 12, LIME, 3))))
parts += [
    g("out", t_dies, g("fade", t_d, rect(260, 82, 88, 64, "none", 12, LIME, 3))),
    g("fade", t_one, txt(304, 164, "one copy", 13, CORAL, weight=600)),
    g("fade", t_dies, rect(264, 86, 80, 56, CORAL, 10) + txt(304, 108, "database", 14, INK, weight=600)),
    g("pop", t_dies + 0.2, cross(304, 127, 8, INK, 4)),
    g("fade", t_fail, g("shake", t_fail + 0.2, chip(118, 124, "error", CORAL, INK))),
    g("fade", t_req, rect(16, 184, 328, 74, P, 10, MID, 2) + txt(30, 210, "top requirement", 13, MUT, "start")
      + txt(30, 236, "never lose a payment", 17, LW, "start", weight=600) + cross(318, 228, 8)),
    cap("one copy is a single point of failure", t_req + 1.0, y=284, color=CORAL),
]
figs["WeakBox"] = join(*parts)

# ---------- 11 the second copy (the walk) ----------
t_zoom, t_two, t_both, t_replay, t_die, t_read, t_paid = (T(11, "Zoom into", 0.6), T(11, "a second copy", 3.0), T(11, "write every payment", 5.4),
                                                          T(11, "replay the failure", 8.0), T(11, "The first machine dies", 9.6),
                                                          T(11, "A check reads", 11.4), T(11, "still answers paid", 13.4))
parts = [
    g("fade", 0.1, rect(16, 34, 70, 32, LW, 8) + txt(51, 55, "client", 13, G, weight=600) + rect(145, 34, 70, 32, LW, 8)
      + txt(180, 55, "service", 13, G, weight=600) + hline(86, 145, 50, MUT, 2) + hline(215, 274, 50, MUT, 2)),
    g("fade", 0.1, rect(274, 34, 70, 32, LIME, 8) + txt(309, 55, "database", 13, G, weight=600)),
    g("fade", t_zoom, line("M284 66 L16 100 M338 66 L344 100", MID, 2, True)),
    g("pop", t_zoom + 0.3, rect(16, 100, 328, 104, P, 12, LIME, 2.5) + txt(30, 118, "database", 12, MUT, "start")),
    g("fade", t_zoom + 0.5, rect(32, 126, 140, 64, G, 9, MID) + txt(102, 146, "machine one", 13, LW, weight=600)),
    g("pop", t_two, rect(188, 126, 140, 64, G, 9, MID) + txt(258, 146, "machine two", 13, LW, weight=600)),
    g("out", t_die, g("fade", t_both, move(t_both, 0, -60, chip(102, 172, "p17", LIME, G, 44, 22)))),
    g("fade", t_both + 0.2, move(t_both + 0.2, 0, -60, chip(258, 172, "p17", LIME, G, 44, 22))),
    g("fade", t_die, rect(32, 126, 140, 64, P, 9, CORAL, 2.5, True) + txt(102, 146, "machine one", 13, CORAL, weight=600) + cross(102, 174, 11)),
    g("fade", t_replay, rect(16, 222, 100, 32, LW, 9) + txt(66, 243, "check p17", 14, G, weight=600)),
    drawn("M116 238 H258 V196 m-7 9 l7 -9 l7 9", t_read, LIME, 3),
    drawn("M300 192 V220 m-7 -9 l7 9 l7 -9", t_paid - 0.5, LIME, 3),
    g("pop", t_paid, rect(268, 224, 76, 30, LIME, 9) + txt(306, 244, "paid ✓", 14, G, weight=600)),
    cap("the payment survives a dead machine", t_paid + 1.0, y=282, fs=14),
]
figs["SecondCopy"] = join(*parts)

# ---------- 12 trade-offs ----------
t_every, t_copy, t_two2, t_say, t_next = (T(12, "Every choice", 0.6), T(12, "second copy", 2.6), T(12, "two machines to pay", 5.6),
                                          T(12, "Say that out loud", 8.2), T(12, "what you would do next", 9.4))
figs["TradeOffs"] = join(
    steps(6),
    g("fade", t_every, line("M40 84 H320", LW, 4) + line("M180 84 L166 130 H194 Z", MID, 3) + line("M150 130 H210", MID, 3)),
    g("fade", t_copy, line("M80 84 V112", LW, 2) + g("drop", t_copy + 0.1, rect(16, 112, 128, 54, P, 10, LIME, 2.5)
      + txt(80, 134, "survives a", 14, LW, weight=600) + txt(80, 153, "dead machine", 14, LIME, weight=600))),
    g("fade", t_two2, line("M280 84 V112", LW, 2) + g("drop", t_two2 + 0.1, rect(216, 112, 128, 54, P, 10, CORAL, 2.5)
      + txt(280, 134, "two machines,", 14, LW, weight=600) + txt(280, 153, "kept equal", 14, CORAL, weight=600))),
    g("fade", t_say, txt(180, 62, "say what it costs", 13, MUT)),
    g("up", t_next, rect(16, 186, 328, 82, P, 10, MID, 2) + txt(30, 208, "next", 13, MUT, "start")
      + txt(30, 232, "measure real traffic", 16, LW, "start", weight=600)
      + txt(30, 255, "grow only when the numbers say so", 13, LIME, "start", weight=600)),
)

# ---------- 13 boxes first ----------
t_draw, t_req, t_fit, t_tear, t_ask = (T(13, "draw boxes", 0.8), T(13, "a requirement shows up", 3.6), T(13, "may not fit", 8.0),
                                       T(13, "tear them up", 9.0), T(13, "Ask first", 13.2))
BX = [("cache", 16), ("queue", 132), ("shards", 248)]
parts = []
for i, (name, x0) in enumerate(BX):
    box = rect(x0, 60, 96, 44, LW, 10) + txt(x0 + 48, 88, name, 15, G, weight=600)
    parts.append(g("out", t_tear, g("pop", t_draw + 0.4 * i, box)))
    parts.append(g("fade", t_tear + 0.1, rect(x0, 60, 96, 44, P, 10, CORAL, 2, True) + txt(x0 + 48, 88, name, 15, CORAL, weight=600)
                   + circle(x0 + 92, 60, 11, CORAL) + cross(x0 + 92, 60, 5, INK, 3)))
parts += [
    g("out", t_tear, g("fade", t_draw + 1.0, hline(112, 132, 82, MUT, 2) + hline(228, 248, 82, MUT, 2))),
    g("fade", t_req, g("drop", t_req, rect(40, 126, 280, 54, LW, 10) + txt(180, 150, "never lose or double", 15, G, weight=600)
                       + txt(180, 169, "a payment", 15, G, weight=600))),
    g("pop", t_tear + 0.6, pill(100, 206, 160, 34, "start over", CORAL, CORAL, INK, 16)),
    cap("ask first, draw once", t_ask, y=276),
]
figs["BoxesFirst"] = join(*parts)

# ---------- 14 the billion trap ----------
t_ask, t_bil, t_mil, t_mach, t_fail2, t_size = (T(14, "You were asked", 0.6), T(14, "A billion users would", 3.0), T(14, "a million times more", 7.0),
                                                T(14, "many more machines", 8.6), T(14, "can fail", 11.0), T(14, "Size the design", 12.4))
parts = [
    g("up", t_ask, rect(16, 44, 112, 176, P, 12, LIME, 2) + txt(72, 64, "you were asked", 12, MUT) + txt(72, 84, f"{N_USERS} users", 14, LW, weight=600)
      + rect(44, 100, 56, 34, LIME, 8) + txt(72, 122, "1 box", 13, G, weight=600) + txt(72, 206, f"{S_AVG} a second", 14, LIME, weight=600)),
    g("up", t_bil, rect(144, 44, 200, 176, P, 12, CORAL, 2, True) + txt(244, 64, "built for", 12, MUT)
      + txt(244, 84, "a billion users", 14, LW, weight=600) + txt(244, 206, f"{BIG:,} a second", 14, CORAL, weight=600)),
]
k = 0
for r in range(3):
    for c in range(4):
        x0, y0 = 164 + 42 * c, 98 + 32 * r
        inner = rect(x0, y0, 34, 24, CORAL if (r, c) in ((1, 1), (2, 3)) else MID, 6, CORAL, 1.5)
        parts.append(g("pop", t_mach + 0.1 * k, inner))
        k += 1
parts += [
    g("fade", t_fail2, g("shake", t_fail2, cross(223, 142, 7, INK, 3) + cross(307, 174, 7, INK, 3))),
    g("pop", t_mil, rect(70, 232, 220, 32, CORAL, 10) + txt(180, 253, "a million times more", 16, INK, weight=600)),
    cap("size it to the number you were given", t_size, y=286, fs=14),
]
figs["BillionTrap"] = join(*parts)

# ---------- 15 give a reason ----------
t_add, t_why, t_pk3, t_room2, t_none, t_earn = (T(15, "you add a cache", 1.6), T(15, "asks why", 3.4), T(15, "Our peak", 4.6),
                                                T(15, "one database has room", 7.6), T(15, "one more box", 9.6), T(15, "A box earns", 12.4))
figs["SayWhy"] = join(
    g("up", t_add, rect(16, 40, 150, 46, P, 10, CORAL, 2.5, True) + txt(91, 69, "add a cache", 16, LW, weight=600)),
    g("fade", t_why, g("shake", t_why + 0.1, rect(188, 40, 78, 46, CORAL, 14) + txt(227, 70, "why?", 20, INK, weight=600)
                       + line("M200 86 L194 100 L214 86 Z", CORAL, 2))),
    g("up", t_pk3, rect(16, 116, 328, 42, P, 10, MID, 2) + txt(30, 143, f"peak: {S_PEAK} a second", 16, LW, "start", weight=600)),
    g("fade", t_pk3 + 0.3, line("M180 158 V170 m-6 -6 l6 6 l6 -6", MID, 2.5)),
    g("up", t_room2, rect(16, 172, 328, 42, P, 10, MID, 2) + txt(30, 199, "one database has room", 16, LW, "start", weight=600)),
    g("fade", t_room2 + 0.3, line("M180 214 V226 m-6 -6 l6 6 l6 -6", MID, 2.5)),
    g("up", t_none, rect(16, 228, 328, 42, LIME, 10) + txt(30, 255, "no cache for now", 16, G, "start", weight=600)),
    cap("a box needs a reason", t_earn, y=288, fs=14),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
