"""Generate the sd-api-design short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-api-design/figures.py src/components/shorts/figures/sd-api-design
Every balance, row number and signature comes from sims/*.out, which scripts/lang/check.py checks
against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-api-design/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-api-design"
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


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out[0]


PAGES, RETRY, HOOK = read("pages.out"), read("retry.out"), read("webhook.out")
COMPAT = read("compat.out")


def ids(lines, key):
    return [int(v) for v in find(lines, key + r" ([\d ]+)")[0].split()]


INS1, INSALL, INS2 = ids(PAGES, "insert page1"), ids(PAGES, "insert list"), ids(PAGES, "insert page2")
REPEATED = ids(PAGES, "insert repeated")[0]
GONE = ids(PAGES, "remove gone")[0]
REMALL, REM2 = ids(PAGES, "remove list"), ids(PAGES, "remove page2")
MISSED = ids(PAGES, "remove missed")[0]
CUR2 = ids(PAGES, "remove cursor page2")
AFTER = int(find(PAGES, r"insert cursor (\d+) page2 .*")[0])
NEWROW = INSALL[0]
BOB_NOKEY = find(RETRY, r"nokey bob (\d+) alice \d+")[0]
BOB_KEY, REPLY = find(RETRY, r"key bob (\d+) alice \d+ reply (.+)")
BOB_NEWKEY = find(RETRY, r"newkey bob (\d+)")[0]
BOB_RACE = find(RETRY, r"race check-then-act bob (\d+)")[0]
BOB_CLAIM, BUSY = find(RETRY, r"race claim bob (\d+) second copy (\d+)")
SIG = find(HOOK, r"sig (\w+)")[0]
BADSIG = find(HOOK, r"forged expected (\w+)")[0]
PAID = find(HOOK, r'body .*"paid":(\d+).*')[0]
FORGED = find(HOOK, r'forged body .*"paid":(\d+).*')[0]
EVENT = find(HOOK, r'body .*"id":"(\w+)".*')[0]
assert [INS1[-1], AFTER, REPEATED] == [107, 107, 107] and CUR2 == [106, 105, 104]
AMOUNT = find(RETRY, r"amount (\d+)")[0]
KEY, KEY2 = find(RETRY, r"keys (\S+) (\S+)")
OTHER = find(RETRY, r"samekey otheramount (\d+) 400")[0]
HAS, WANTS = find(RETRY, r"error not_enough_coins has (\d+) wants (\d+)")


def reply_lines(name):
    """The fields of one reply in compat.out, as "name: value"."""
    body = find(COMPAT, name + r" (.*) old-app \S+")[0]
    return [kv.replace("=", ": ") for kv in body.split()]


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


def toy(x=180, y=292):
    return txt(x, y, "toy model", 12, MUT)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def box(x, y, w, h, title, sub=None, fill=LW, ink=G, stroke=None):
    out = rect(x, y, w, h, fill, 10, stroke) + txt(x + w / 2, y + (22 if sub else h / 2 + 5), title, 14, ink, weight=600)
    if sub:
        out += txt(x + w / 2, y + 41, sub, 12, ink)
    return out


def fly(t, x1, y1, x2, y2, label, w=110, color=LIME, leave=None, fill=P, ink=LW, fs=12, code=True):
    """A message leaves (x1, y1) at t and travels to (x2, y2), its centre points."""
    inner = pill(x2 - w / 2, y2 - 13, w, 26, label, fill, color, ink, fs, code)
    out = g("fade", t, move(t + 0.15, x1 - x2, y1 - y2, inner))
    return g("out", leave, out) if leave else out


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
guards = [(8, 30, "lost reply"), (236, 30, "new rows"), (8, 188, "old app"), (236, 188, "fake call")]
parts = [g("up", 0.2, rect(110, 92, 140, 80, LW, 14) + txt(180, 128, "API", 26, G, weight=600) + txt(180, 154, "a promise", 14, G))]
for i, (x, y, s) in enumerate(guards):
    px, py = x + 58, y + 19
    tx, ty = (112 if x < 100 else 248), (100 if y < 100 else 164)
    sy = py + (19 if y < 100 else -19)
    parts.append(g("pop", 0.6 + 0.25 * i, pill(x, y, 116, 38, s, P, CORAL, LW, 14)))
    parts.append(drawn(f"M{px} {sy} L{tx} {ty}", 0.8 + 0.25 * i, CORAL, 2.5))
    parts.append(g("pop", 1.1 + 0.25 * i, circle(tx, ty, 11, LIME) + tick(tx, ty, G, 3)))
parts.append(cap("hard to misuse", 2.2, y=264, fs=18))
figs["Cover"] = join(*parts)

# ---------- 2 pays twice ----------
t_send, t_does, t_lost, t_wait, t_again, t_ten = (T(2, "Alice sends Bob", 0.4), T(2, "The server does it", 1.8), T(2, "reply gets lost", 3.2),
                                                  T(2, "gives up", 5.0), T(2, "sends the request again", 6.0), T(2, "Bob now has", 8.0))
AX, SX, Y1 = 68, 292, 63
parts = [
    g("up", 0.15, box(8, 28, 116, 70, "Alice's app", "one tap")),
    g("up", 0.3, box(236, 28, 116, 70, "server", "pays Bob")),
    g("fade", 0.4, line("M124 63 H236", MID, 6)),
    fly(t_send, 160, 63, 200, 63, f"send {AMOUNT}", 74, leave=t_does + 0.2),
    g("up", 0.45, rect(196, 176, 156, 74, P, 12, LW) + txt(274, 200, "Bob has", 13, MUT)),
    g("out", t_does, g("fade", 0.6, txt(274, 236, "0", 30, LW, weight=600))),
    during(t_does + 0.3, t_ten, txt(274, 236, BOB_KEY, 30, LIME, weight=600)),
    g("pop", t_ten + 0.3, txt(274, 236, BOB_NOKEY, 30, CORAL, weight=600)),
    fly(t_lost - 0.5, 220, 120, 178, 120, "paid", 64, leave=t_wait + 0.3),
    g("out", t_wait + 0.3, g("pop", t_lost + 0.2, cross(136, 120, 9))),
    during(t_wait, t_again, txt(68, 124, "no reply…", 14, MUT)),
    g("fade", t_again, txt(68, 124, "try again", 14, CORAL, weight=600)),
    fly(t_again + 0.2, 100, 150, 278, 113, f"send {AMOUNT}", 74, color=CORAL),
    cap("one tap, two payments", t_ten + 0.6, y=272, color=CORAL),
    toy(),
]
figs["PaidTwice"] = join(*parts)

# ---------- 4 a promise ----------
t_calls, t_build, t_see, t_socket, t_lost, t_grow, t_change, t_fake = (
    T(4, "sketched the calls", 0.6), T(4, "build on them", 2.4), T(4, "cannot see inside", 3.8), T(4, "wall socket", 5.4),
    T(4, "lost replies", 8.6), T(4, "growing lists", 9.6), T(4, "change", 10.6), T(4, "fakes", 11.4))
parts = [g("up", t_calls, rect(232, 10, 120, 164, LW, 12) + txt(292, 34, "your API", 14, G, weight=600)
           + "".join(rect(244, 48 + 38 * i, 96, 28, P, 7) + txt(292, 67 + 38 * i, s, 13, LW, code=True) for i, s in enumerate(["send", "history", "report"])))]
for i, s in enumerate(["wallet app", "shop site", "a bot"]):
    y = 20 + 54 * i
    parts.append(g("up", t_build + 0.25 * i, box(8, y, 112, 38, s, None, P, LW, LW)))
    parts.append(drawn(f"M122 {y + 19} C 176 {y + 19} 180 {62 + 38 * i} 242 {62 + 38 * i}", t_build + 0.4 + 0.25 * i, LIME, 2.5))
parts.append(g("pop", t_see, rect(244, 48, 96, 104, MID, 7) + txt(292, 96, "inside:", 13, MUT) + txt(292, 118, "hidden", 13, LW, weight=600)
               + "".join(txt(292, 67 + 38 * i, "", 1) for i in range(1))))
parts.append(g("fade", t_socket, txt(176, 188, "like a wall socket", 13, MUT)))
for i, (s, t) in enumerate([("lost replies", t_lost), ("growing lists", t_grow), ("change", t_change), ("fakes", t_fake)]):
    x, y = 8 + 178 * (i % 2), 200 + 40 * (i // 2)
    parts.append(g("pop", t, pill(x, y, 166, 32, s, P, CORAL, LW, 14)))
parts.append(cap("plan for each of these", t_fake + 0.6, y=292, fs=14))
figs["SocketPromise"] = join(*parts)

# ---------- 5 one key ----------
t_means, t_make, t_saves, t_lost, t_retry, t_saved, t_once, t_stripe = (
    T(5, "Idempotent means", 0.3), T(5, "makes a random", 2.6), T(5, "saves that key", 4.6), T(5, "reply is lost", 6.8),
    T(5, "The retry carries", 8.4), T(5, "saved reply", 11.0), T(5, "moves once", 12.4), T(5, "Stripe's version", 13.6))
parts = [
    g("up", 0.15, box(8, 8, 112, 56, "Alice's app", None)),
    g("up", 0.25, box(240, 8, 112, 56, "server", None)),
    g("pop", t_make, pill(14, 74, 100, 28, "key " + KEY, LIME, LIME, G, 12, True)),
    fly(t_saves - 0.6, 180, 36, 180, 36, f"send {AMOUNT} {KEY}", 112, leave=t_saves + 0.6),
    g("up", 0.4, rect(146, 112, 206, 74, P, 10, LW) + txt(160, 134, "saved keys", 13, MUT, "start")),
    g("fade", t_saves, txt(160, 166, KEY, 14, LW, "start", code=True) + txt(338, 166, REPLY, 14, LIME, "end", code=True, weight=600)),
    g("fade", t_saved - 0.4, rect(152, 148, 194, 26, "none", 7, LIME, 2.5)),
    fly(t_lost, 208, 90, 176, 90, REPLY, 62, leave=t_retry),
    g("out", t_retry, g("pop", t_lost + 0.6, cross(134, 90, 9))),
    fly(t_retry + 0.2, 64, 130, 80, 136, f"send {AMOUNT} {KEY}", 122, leave=t_saved + 0.4),
    fly(t_saved + 0.4, 152, 164, 64, 128, REPLY, 80),
    g("up", 0.5, rect(8, 200, 344, 46, P, 10, MID) + txt(22, 229, "Bob has", 14, MUT, "start")),
    g("out", t_saves, g("fade", 0.6, txt(338, 231, "0", 22, LW, "end", weight=600))),
    g("fade", t_saves + 0.3, txt(338, 231, BOB_KEY, 22, LIME, "end", weight=600)),
    g("pop", t_once, pill(92, 209, 146, 28, "paid only once", LIME, LIME, G, 13)),
    g("fade", t_stripe, txt(180, 264, "as Stripe's v1 API does", 13, MUT)),
    cap("same key, same answer", t_stripe + 0.4, y=290),
    toy(180, 20),
]
figs["OneKey"] = join(*parts)

# ---------- 6 errors ----------
t_code, t_bad, t_many, t_un, t_wait, t_time, t_same = (
    T(6, "short code", 0.4), T(6, "Bad input", 2.6), T(6, "Too many requests", 5.0), T(6, "service unavailable", 7.4),
    T(6, "Wait then retry", 8.8), T(6, "A timeout", 10.2), T(6, "same key", 13.6))
parts = [g("up", t_code, rect(8, 6, 344, 58, P, 10, LW) + txt(22, 29, "code: not_enough_coins", 13, LIME, "start", code=True)
           + txt(22, 52, f"message: Alice has {HAS}, not {WANTS}", 13, LW, "start", code=True))]
for i, (chips, action, color, t, t2) in enumerate([
        ([("400 bad input", t_bad)], "fix it first", CORAL, t_bad, t_bad + 1.0),
        ([("429 too many", t_many), ("503 unavailable", t_un)], "wait, then retry", LIME, t_many, t_wait),
        ([("timeout", t_time), ("500 error", t_time + 1.0)], "same key only", LW, t_time, t_same)]):
    y = 74 + 68 * i
    parts.append(g("fade", t - 0.2, rect(8, y, 344, 60, MID, 10)))
    for j, (c, tc) in enumerate(chips):
        cy = y + 17 if len(chips) == 1 else y + 4 + 27 * j
        parts.append(g("slide2", tc, pill(16, cy, 140, 24, c, P, color, LW, 13, True)))
    parts.append(g("fade", t2 - 0.1, line(f"M164 {y + 30} H188 m-7 -6 l7 6 l-7 6", color, 2.5)))
    parts.append(g("pop", t2, txt(270, y + 35, action, 15, color, weight=600)))
parts.append(cap("say what to do next", t_same + 0.8, y=292))
figs["ErrorBins"] = join(*parts)


# ---------- page lists ----------
RH = 34


def row(n, pos, extra="", fill=LW, ink=G):
    y = 34 + RH * pos
    return rect(98, y, 164, 30, fill, 7) + txt(112, y + 20, f"payment {n}", 13, ink, "start", weight=600) + extra


def seen_tag(pos):
    y = 34 + RH * pos
    return txt(252, y + 20, "seen", 12, G, "end")


def bracket(first, label, color, right=False):
    y0, y1 = 34 + RH * first, 34 + RH * (first + 3) - 4
    x, sign = (270, -1) if right else (90, 1)
    lx = x + 40 * (1 if right else -1)
    return line(f"M{x + 6 * sign} {y0} H{x} V{y1} H{x + 6 * sign}", color, 3) + txt(lx, (y0 + y1) / 2 + 5, label, 13, color, weight=600)


# ---------- 7 insert: seen twice ----------
t_pages, t_two, t_new, t_down, t_saw = (T(7, "comes back in pages", 0.6), T(7, "Page two by number", 3.0), T(7, "new payment lands", 6.0),
                                        T(7, "moves down", 7.8), T(7, "Page two starts", 9.4))
t_shift = max(t_down - 0.1, t_new + 0.3)
parts = [txt(180, 20, "newest first, three a page", 13, MUT),
         during(t_pages, t_new, bracket(0, "page 1", LIME))]
for pos, n in enumerate(INSALL[:6]):
    body = row(n, pos, g("fade", t_pages + 0.3, seen_tag(pos)) if n in INS1 else "")
    if n == NEWROW:
        parts.append(g("fade", t_new, g("drop", t_new, row(n, pos, "", LIME) + txt(252, 54, "new", 12, G, "end"))))
    else:
        parts.append(g("fade", 0.1 + 0.05 * pos, move(t_shift, 0, -RH, body)))
parts += [
    during(t_two, t_new, txt(312, 160, "skip 3", 13, LW, weight=600)),
    g("fade", t_saw, bracket(3, "page 2", CORAL, True)),
    g("pop", t_saw + 0.8, rect(94, 34 + RH * 3 - 3, 172, 36, "none", 9, CORAL, 3.5)),
    cap(f"payment {REPEATED} is shown twice", t_saw + 1.2, y=272, color=CORAL),
    toy(),
]
figs["SeenTwice"] = join(*parts)

# ---------- 8 removal: skipped ----------
t_rem, t_up, t_open, t_never = (T(8, "is removed", 2.0), T(8, "moves up", 4.2), T(8, "should open page two", 6.0), T(8, "never sees it", 9.0))
t_shift = max(t_up - 0.1, t_rem + 0.5)
parts = [txt(180, 20, "newest first, three a page", 13, MUT),
         during(0.3, t_open, bracket(0, "page 1", LIME))]
for pos, n in enumerate(REMALL[:6]):
    body = row(n, pos, g("fade", 0.6, seen_tag(pos)) if n in INS1 else "")
    parts.append(g("fade", 0.1 + 0.05 * pos, move(t_shift, 0, RH, body) if pos > 0 else body))
parts += [
    g("out", t_shift - 0.1, g("fade", 0.15, row(GONE, 1, seen_tag(1)))),
    g("out", t_shift - 0.1, g("pop", t_rem, rect(94, 34 + RH - 3, 172, 36, "none", 9, CORAL, 3.5) + txt(312, 34 + RH + 20, "removed", 13, CORAL, weight=600))),
    g("fade", t_open, bracket(3, "page 2", LIME, True)),
    g("pop", t_open + 0.6, rect(94, 34 + RH * 2 - 3, 172, 36, "none", 9, CORAL, 3.5) + rect(266, 34 + RH * 2 + 2, 86, 26, CORAL, 7)
      + txt(309, 34 + RH * 2 + 20, "not seen", 13, INK, weight=600)),
    cap(f"payment {MISSED} is never shown", t_never, y=272, color=CORAL),
    toy(),
]
figs["RowMissed"] = join(*parts)

# ---------- 9 cursor ----------
t_after, t_mark, t_new, t_gone, t_sort, t_price = (T(9, "what comes after", 0.3), T(9, "That marker", 2.6), T(9, "A new row", 4.8),
                                                   T(9, "removed one", 6.8), T(9, "Sort by time", 8.6), T(9, "The price", 11.6))
t_new2, t_gone2 = t_new + 0.3, max(t_gone, t_new + 1.2)


def crow(n, pos):
    y = 8 + RH * pos
    out = rect(98, y, 164, 30, LW, 7) + txt(112, y + 20, f"payment {n}", 13, G, "start", weight=600)
    if n in INS1:
        out += g("fade", 0.9, txt(252, y + 20, "seen", 12, G, "end"))
    return out


def mark(pos):
    y = 8 + RH * pos + 32
    return line(f"M96 {y} H276", LIME, 4) + rect(280, y - 13, 72, 26, LIME, 7) + txt(316, y + 5, "cursor", 13, G, weight=600)


parts = [
    g("fade", 0.1, move(t_new2, 0, -RH, crow(INS1[0], 1))),
    g("out", t_gone2, move(t_new2, 0, -RH, g("fade", 0.15, crow(GONE, 2)))),
    g("fade", t_new, g("drop", t_new, rect(98, 8, 164, 30, LIME, 7) + txt(112, 28, f"payment {NEWROW}", 13, G, "start", weight=600))),
]
for i, n in enumerate([AFTER] + CUR2[:2]):
    pos = 2 + i
    parts.append(g("fade", 0.2 + 0.05 * i, move(t_new2, 0, -RH, move(t_gone2, 0, RH, crow(n, pos)))))
parts.append(g("fade", t_mark, move(t_new2, 0, -RH, move(t_gone2, 0, RH, mark(2)))))
# The last row of page two sits below the two shown above.
parts.append(g("fade", 0.35, move(t_new2, 0, -RH, move(t_gone2, 0, RH, crow(CUR2[2], 5)))))
y0, y1 = 8 + RH * 3, 8 + RH * 6 - 4
parts += [
    g("fade", t_gone2 + 0.8, line(f"M92 {y0} H86 V{y1} H92", LIME, 3) + txt(46, (y0 + y1) / 2 - 2, "page 2", 13, LIME, weight=600)
      + txt(46, (y0 + y1) / 2 + 17, "is right", 13, LIME)),
    g("pop", t_sort, pill(8, 220, 190, 32, "sort: time, then ID", P, LW, LW, 13)),
    g("pop", t_price, pill(206, 220, 146, 32, "no jump to page 50", P, CORAL, LW, 12)),
    cap(f"“give me what follows {AFTER}”", max(t_after, 0.3) + 0.4, y=274),
    toy(),
]
figs["CursorMark"] = join(*parts)

# ---------- 10 old apps ----------
t_old, t_ren, t_break, t_add, t_ver, t_move, t_pages = (
    T(10, "last year's app", 0.6), T(10, "Rename a field", 2.4), T(10, "app breaks", 3.6), T(10, "Adding a field", 4.8),
    T(10, "new version", 8.0), T(10, "move when ready", 9.4), T(10, "Even adding pages", 11.0))


def reply(x, y, w, h, lines, stroke=LW):
    out = rect(x, y, w, h, P, 9, stroke)
    for i, (s, c) in enumerate(lines):
        out += txt(x + 12, y + h / 2 + 5 + 18 * (i - (len(lines) - 1) / 2), s, 13, c, "start", code=True)
    return out


parts = [
    txt(12, 16, "rename", 13, MUT, "start"),
    g("out", t_ren, g("fade", t_old, reply(8, 24, 164, 46, [(reply_lines("first")[0], LW)]))),
    g("fade", t_ren + 0.3, reply(8, 24, 164, 46, [(reply_lines("renamed")[0], CORAL)], CORAL)),
    g("up", t_old, box(212, 24, 140, 46, "old app", None)),
    g("fade", t_old + 0.3, line("M172 47 H210", MUT, 2.5)),
    g("pop", t_break, g("shake", t_break + 0.3, rect(212, 24, 140, 46, CORAL, 10) + txt(282, 52, "amount: ?", 14, INK, code=True, weight=600))),
    g("fade", t_add, txt(12, 92, "add", 13, MUT, "start") + line("M172 123 H210", MUT, 2.5)),
    g("up", t_add, reply(8, 100, 164, 48, list(zip(reply_lines("added"), (LW, LIME))), LIME)),
    g("up", t_add + 0.3, box(212, 101, 140, 46, "old app", None)),
    g("pop", t_add + 1.2, circle(336, 124, 11, LIME) + tick(336, 124, G, 3)),
    g("fade", t_ver, txt(12, 170, "new version", 13, MUT, "start")),
    g("up", t_ver, reply(8, 178, 164, 30, [("v1  " + reply_lines("v1")[0], LW)]) + box(212, 178, 140, 30, "old app", None)
      + line("M172 193 H210", LIME, 2.5)),
    g("up", t_ver + 0.5, reply(8, 216, 164, 30, [("v2  " + reply_lines("v2")[0], LIME)], LIME) + box(212, 216, 140, 30, "new app", None)
      + line("M172 231 H210", LIME, 2.5)),
    g("pop", t_move, rect(209, 213, 146, 36, "none", 10, LIME, 3)),
    cap("adding pages later can break callers", t_pages, y=278, color=CORAL, fs=14),
]
figs["OldApps"] = join(*parts)

# ---------- 11 slow jobs ----------
t_ask, t_min, t_hold, t_job, t_queue, t_poll, t_done = (
    T(11, "asks for a report", 0.5), T(11, "takes minutes", 2.0), T(11, "Do not keep", 3.2), T(11, "Reply at once", 4.8),
    T(11, "on a queue", 7.0), T(11, "Her app asks", 9.2), T(11, "says done", 11.0))
t_p2 = (t_poll + t_done) / 2
parts = [
    g("up", 0.15, box(8, 34, 92, 52, "app", None)),
    g("up", 0.25, box(134, 34, 92, 52, "API", None)),
    g("up", 0.35, rect(252, 8, 100, 46, P, 9, LW) + txt(302, 26, "queue", 13, MUT)),
    g("up", 0.45, rect(252, 78, 100, 54, P, 9, MID) + txt(302, 98, "worker", 14, LW, weight=600)),
    fly(t_ask, 54, 108, 160, 108, "report", 76, leave=t_job),
    during(t_min, t_job, txt(180, 140, "takes minutes", 14, CORAL, weight=600)),
    fly(t_job + 0.2, 180, 108, 64, 108, "job 42", 76),
    g("fade", t_job + 0.6, txt(64, 138, "at once", 13, LIME, weight=600)),
    fly(t_queue, 180, 60, 302, 40, "job 42", 72, leave=t_queue + 1.0),
    fly(t_queue + 1.0, 302, 40, 302, 115, "job 42", 72, color=LW),
    f'<rect class="grow" style="--d:{t_queue + 1.3:.2f}s" x="256" y="136" width="92" height="7" rx="3" fill="{LIME}"/>',
]
for i, (t, state, color) in enumerate([(t_poll, "pending", MUT), (t_p2, "pending", MUT), (t_done, "done ✓", LIME)]):
    y = 156 + 36 * i
    parts.append(g("up", t, rect(8, y, 344, 30, P, 8, color) + txt(22, y + 20, "job 42?", 13, LW, "start", code=True)
                   + txt(338, y + 20, state, 14, color, "end", code=True, weight=600)))
parts.append(cap("answer now, finish later", t_done + 0.6, y=288))
figs["JobTicket"] = join(*parts)

# ---------- 12 signed webhook ----------
t_call, t_any, t_mal, t_sign, t_re, t_refuse, t_time = (
    T(12, "can call you", 2.0), T(12, "anyone can post", 4.6), T(12, "Mallory too", 6.0), T(12, "signs each message", 8.0),
    T(12, "recomputes the signature", 10.4), T(12, "refuses a mismatch", 12.0), T(12, "Signing the time", 13.6))


def check_row(y, who, amount, sent, mine, t_in, t_re_, ok, t_sig=None):
    t_sig = t_in + 0.3 if t_sig is None else t_sig
    color = LIME if ok else CORAL
    out = g("up", t_in, rect(8, y, 344, 70, P, 10, color) + txt(22, y + 22, who, 13, LW, "start", weight=600)
            + txt(338, y + 22, f"paid: {amount}", 14, color, "end", code=True, weight=600))
    out += g("fade", t_sig, txt(22, y + 43, "signature sent" if ok else "copied signature", 12, MUT, "start") + txt(200, y + 43, sent, 13, LW, "start", code=True))
    out += g("fade", t_re_, txt(22, y + 61, "shop computes", 12, MUT, "start") + txt(200, y + 61, mine, 13, color, "start", code=True, weight=600))
    out += g("pop", t_re_ + 0.5, circle(322, y + 50, 12, color) + (tick(322, y + 50, G, 3) if ok else cross(322, y + 50, 5, INK, 3)))
    return out


parts = [
    g("up", 0.15, box(8, 8, 112, 40, "server", None)),
    g("up", 0.25, box(240, 8, 112, 40, "Bob's shop", None)),
    fly(t_call, 150, 28, 180, 28, "webhook", 92, leave=t_sign),
    check_row(58, "from the server", PAID, SIG, SIG, t_sign, t_re, True),
    check_row(138, "from Mallory", FORGED, SIG, BADSIG, max(t_mal, 0.5), t_refuse, False, t_sign + 1.4),
    g("pop", t_time, pill(30, 218, 300, 30, "time is signed too: old copies fail", P, LIME, LW, 13)),
    g("fade", t_sign + 0.3, txt(180, 30, "shared secret", 13, LIME, weight=600)),
    g("fade", t_any, txt(180, 268, "toy secret and messages", 12, MUT)),
    cap("check the signature first", t_time + 0.8, y=290),
]
figs["SignedCall"] = join(*parts)

# ---------- 13 same event twice ----------
t_ans, t_wait, t_long, t_stripe, t_lost, t_twice, t_save, t_skip, t_order = (
    T(13, "do not answer", 0.4), T(13, "waits and tries", 2.4), T(13, "longer each time", 3.6), T(13, "Stripe keeps trying", 4.8),
    T(13, "answer is lost", 7.6), T(13, "comes twice", 9.0), T(13, "save each event", 10.2), T(13, "skip the ones", 11.6),
    T(13, "out of order", 13.4))


def attempt(y, n, t, note, color, t_note):
    return (g("up", t, rect(8, y, 344, 38, P, 9, MID) + txt(20, y + 24, f"try {n}", 13, MUT, "start")
              + pill(66, y + 6, 66, 26, EVENT, P, LW, LW, 12, True))
            + g("fade", t + 0.3, line(f"M140 {y + 19} H166 m-7 -6 l7 6 l-7 6", LW, 2.5))
            + g("pop", t_note, txt(340, y + 24, note, 13, color, "end", weight=600)))


parts = [
    txt(180, 18, "sender to receiver", 13, MUT),
    attempt(26, 1, t_ans - 0.2, "no success reply", CORAL, t_ans + 0.5),
    g("fade", t_wait, txt(80, 80, "short wait", 12, MUT, "start") + line("M64 66 V86", MUT, 2, True)),
    attempt(88, 2, t_wait + 0.6, "done, reply lost", CORAL, t_lost),
    g("fade", t_long, txt(80, 148, "longer wait", 12, MUT, "start") + line("M64 128 V164", MUT, 2, True)),
    attempt(166, 3, max(t_long + 0.5, t_twice - 1.0), "arrives again", CORAL, t_twice),
    g("fade", t_stripe, txt(340, 148, "Stripe: up to 3 days", 12, LIME, "end")),
    g("up", t_save, rect(8, 214, 344, 40, P, 9, LIME) + txt(20, 239, "seen IDs:", 13, MUT, "start") + txt(88, 239, EVENT, 14, LIME, "start", code=True, weight=600)),
    g("pop", t_skip, pill(232, 221, 108, 26, "skip it", LIME, LIME, G, 13)),
    g("fade", t_order, txt(180, 272, "order is not promised", 13, CORAL, weight=600)),
    cap("expect repeats", t_order + 0.5, y=292),
]
figs["TwiceSent"] = join(*parts)

# ---------- 14 the walk ----------
t_tap, t_key, t_pays, t_lost, t_retry, t_saved, t_hook, t_check, t_save, t_ship = (
    T(14, "Alice taps send", 0.4), T(14, "makes a key", 1.6), T(14, "server pays Bob", 3.0), T(14, "reply is lost", 4.2),
    T(14, "The retry carries", 5.6), T(14, "saved reply", 7.6), T(14, "signed webhook", 9.0), T(14, "checks the signature", 11.0),
    T(14, "saves the event", 12.4), T(14, "ships once", 13.6))
parts = [
    g("up", 0.15, box(8, 12, 108, 56, "Alice's app", None)),
    g("up", 0.25, box(244, 12, 108, 56, "server", None)),
    g("up", 0.35, box(244, 164, 108, 56, "Bob's shop", None)),
    g("pop", t_key, pill(12, 76, 100, 26, "key " + KEY, LIME, LIME, G, 12, True)),
    fly(t_key + 0.6, 150, 26, 180, 26, f"send {AMOUNT}", 80, leave=t_pays + 0.5),
    g("pop", t_pays, pill(248, 76, 100, 26, "Bob +" + PAID, P, LIME, LIME, 13)),
    fly(t_lost - 0.3, 210, 54, 184, 54, "paid", 56, leave=t_retry),
    g("out", t_retry, g("pop", t_lost + 0.4, cross(140, 54, 8))),
    fly(t_retry + 0.2, 150, 26, 180, 26, "same key", 88, leave=t_saved),
    fly(t_saved, 210, 54, 164, 54, "saved reply", 92),
    drawn("M298 108 V158 m-8 -9 l8 9 l8 -9", t_hook, LIME, 3),
    g("fade", t_hook, txt(286, 138, "signed webhook", 13, LIME, "end", weight=600)),
]
for i, (s, t) in enumerate([("signature ✓", t_check), ("save " + EVENT, t_save), ("ship once", t_ship)]):
    parts.append(g("up", t, pill(14, 130 + 36 * i, 130, 28, s, P, LIME, LW, 13)))
    parts.append(g("fade", t + 0.2, line(f"M148 {144 + 36 * i} L238 192", MID, 2, True)))
parts.append(cap("two requests, one payment", t_ship + 0.6, y=276))
figs["GuardedWalk"] = join(*parts)

# ---------- 15 new key ----------
t_fresh, t_two, t_both, t_once, t_reuse, t_diff = (
    T(15, "fresh key", 1.0), T(15, "two different payments", 3.2), T(15, "makes both", 4.8), T(15, "Create the key once", 6.2),
    T(15, "reuse it", 8.6), T(15, "different amount", 10.6))


def tries(y, k1, k2, color, t1, t2, total, t_total, label):
    out = g("fade", 0.2, rect(8, y, 344, 92, P, 10, color) + txt(20, y + 20, label, 13, color, "start", weight=600))
    for i, (k, t) in enumerate([(k1, t1), (k2, t2)]):
        yy = y + 30 + 30 * i
        out += g("slide2", t, txt(20, yy + 18, f"try {i + 1}", 13, MUT, "start") + pill(66, yy, 100, 24, k, P, color, LW, 12, True))
    out += g("fade", t_total - 0.2, txt(298, y + 40, "Bob gets", 13, MUT))
    out += g("pop", t_total, txt(298, y + 74, total, 28, color, weight=600))
    return out


parts = [
    tries(8, KEY, KEY2, CORAL, t_fresh, t_fresh + 0.8, BOB_NEWKEY, t_both, "new key each try"),
    tries(110, KEY, KEY, LIME, t_once, t_reuse, BOB_KEY, t_reuse + 0.6, "one key, reused"),
    g("up", t_diff, rect(8, 214, 344, 42, P, 10, CORAL) + txt(20, 240, f"{KEY} with {OTHER}", 13, LW, "start", code=True)
      + txt(340, 240, "refused", 14, CORAL, "end", weight=600)),
    cap("make the key with the payment", t_diff + 0.8, y=274),
    toy(),
]
figs["FreshKey"] = join(*parts)

# ---------- 16 two at once ----------
t_land, t_both, t_pay, t_claim, t_one, t_wait = (
    T(16, "can land while", 0.4), T(16, "both look for", 3.0), T(16, "both pay", 5.0), T(16, "claim the key first", 6.6),
    T(16, "only one can win", 8.4), T(16, "told to wait", 10.4))


def lane(y, color, label, t_in):
    return g("fade", t_in, rect(8, y, 344, 118, P, 10, color) + txt(20, y + 22, label, 13, color, "start", weight=600))


def copyrow(y, name, t, said, t_said, color):
    return (g("fade", t, g("slide", t, pill(20, y, 74, 28, name, P, LW, LW, 13)))
            + g("fade", t_said, txt(104, y + 19, said, 13, color, "start", weight=600)))


parts = [
    lane(6, CORAL, "look first, save later", 0.2),
    copyrow(40, "copy A", t_land, "no key yet", t_both, CORAL),
    copyrow(78, "copy B", t_land + 0.4, "no key yet", t_both + 0.4, CORAL),
    g("pop", t_pay, txt(246, 59, "pays", 14, CORAL, weight=600) + txt(246, 97, "pays", 14, CORAL, weight=600)),
    g("pop", t_pay + 0.4, txt(312, 60, "Bob", 13, MUT) + txt(312, 96, BOB_RACE, 28, CORAL, weight=600)),
    lane(134, LIME, "claim first, in one step", t_claim - 0.2),
    copyrow(168, "copy A", t_claim + 0.2, "claims it", t_one, LIME),
    copyrow(206, "copy B", t_claim + 0.5, f"{BUSY}: wait", t_wait, LW),
    g("pop", t_one + 0.5, txt(246, 187, "pays", 14, LIME, weight=600)),
    g("pop", t_wait + 0.4, txt(312, 188, "Bob", 13, MUT) + txt(312, 224, BOB_CLAIM, 28, LIME, weight=600)),
    cap("the claim is what stops it", t_wait + 1.0, y=274),
    toy(),
]
figs["SameMoment"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
