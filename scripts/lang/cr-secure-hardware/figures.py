"""Generate the cr-secure-hardware short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-secure-hardware/figures.py src/components/shorts/figures/cr-secure-hardware
Limits, hashes and verdicts come from sims/_box.py (the toy boxes the sims assert on). Animation
timings come from the narration's word timings in public/shorts/cr-secure-hardware/audio/manifest.json;
without it, placeholders are used.
"""
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-secure-hardware"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _box as B  # noqa: E402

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


# ---------- checked values (from the toy boxes) ----------
_r = random.Random(7)                     # the same numbers attest.py draws
OLD_NONCE, NONCE = _r.randbytes(16), _r.randbytes(16)
BOX = B.Box(B.APPROVED)
H_OK = B.measure(B.APPROVED).hex()[:8]
H_ONE = B.measure(B.APPROVED.replace(f"LIMIT = {B.LIMIT}", f"LIMIT = {B.LIMIT + 1}")).hex()[:8]
OK_C, BIG_C, FIRST_C = B.ALICE_COINS, B.MALLORY_COINS, B.FIRST_COINS
KEY_BYTES = [f"{b:02x}" for b in B.seed_of(b"signer")[:4]]   # the toy signer's secret seed
H_CUT = B.measure(B.EDITED).hex()[:8]
PUB = BOX.public.hex()[:8]
assert BOX.sign([("alice", OK_C)]) and BOX.sign([("mallory", BIG_C)]) is None
assert B.Box(B.BUGGY).sign([("mallory", FIRST_C), ("mallory", BIG_C)]) is not None
assert B.verify(B.report(B.APPROVED, NONCE, BOX.public), B.measure(B.APPROVED), NONCE) == "trusted"
assert B.verify(B.report(B.EDITED, NONCE, BOX.public), B.measure(B.APPROVED), NONCE) == "wrong program"
assert B.verify(B.report(B.APPROVED, OLD_NONCE, BOX.public), B.measure(B.APPROVED), NONCE) == "old report"
_c = B.CountingBox()
_m = _c.save()


def _spend(c):
    n = 0
    while c.pay(B.LIMIT):
        n += B.LIMIT
    return n


FIRST = _spend(_c)
_c = B.CountingBox()
assert _c.load(_m)
SECOND = _spend(_c)
assert FIRST == SECOND == B.DAY_CAP


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.25, new)


def between(a, b, inner):
    return g("out", b, g("fade", a, inner))


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def bounce(t, dx, dy, inner):
    """Go (dx, dy) toward a wall at time t, then come back."""
    return move(t, -dx, -dy, move(t + 0.5, dx, dy, inner))


def fly(t, dx, dy, inner):
    """Appear at time t offset by (dx, dy), then travel to the drawn place."""
    return g("fade", t, move(t + 0.2, dx, dy, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def key(x, y, color=LW, s=1.0):
    """A key lying flat; (x, y) is its centre. About 34s wide."""
    return (circle(x - 9 * s, y, 7 * s, "none", color, 3.2 * s)
            + line(f"M{x - 2 * s:g} {y:g} H{x + 16 * s:g} M{x + 10 * s:g} {y:g} V{y + 7 * s:g} M{x + 16 * s:g} {y:g} V{y + 7 * s:g}", color, 3.2 * s))


def person(x, y, name, fill=LW, ink=G, r=17, label=MUT):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0].upper(), 16, ink, weight=600) + txt(x, y + r + 15, name, 12, label)


def mallory(x, y, r=16):
    return person(x, y, "Mallory", CORAL, INK, r, CORAL)


def arrow(x1, y1, x2, y2, color=LW, w=2.5, dash=False):
    a = math.atan2(y2 - y1, x2 - x1)
    h = ""
    for da in (2.6, -2.6):
        h += f" M{x2:g} {y2:g} L{x2 + 8 * math.cos(a + da):.1f} {y2 + 8 * math.sin(a + da):.1f}"
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash) + line(h.strip(), color, w)


def box(x, y, w, h, title="", stroke=LW, fill=P, slot=True):
    """A sealed box, the same on every card: thick wall, a slot on the left."""
    out = rect(x, y, w, h, fill, 12, stroke, 3.5)
    if slot:
        out += rect(x - 4, y + h / 2 - 14, 8, 28, G, 3, stroke, 1.5)
    if title:
        out += txt(x + w / 2, y + 19, title, 13, MUT, weight=600)
    return out


def paper(x, y, w, h, s, fill="#fff", ink=G, fs=13):
    return rect(x, y, w, h, fill, 5) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def chip(x, y, w, s, stroke=LIME, ink=LW, fill=P, h=26, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, box(104, 58, 150, 150, "secure hardware", LIME)),
    g("pop", 0.6, key(179, 122, LIME, 2.0)),
    g("fade", 0.8, txt(179, 164, "key stays in", 14, LIME, weight=600)),
    fly(1.2, -30, 0, paper(12, 114, 78, 40, f"pay {BIG_C}", CORAL, INK, 14) + arrow(90, 134, 99, 134, CORAL, 3)),
    fly(1.9, -30, 0, paper(276, 114, 74, 40, "signed", CORAL, INK, 14) + arrow(258, 134, 272, 134, CORAL, 3)),
    g("fade", 2.3, txt(179, 236, "bad request in, signature out", 13, MUT)),
    cap("what does the box stop?", 2.6, y=274, fs=18),
)

# ---------- 2 the puzzle: Mallory owns the server ----------
t_hw, t_ten, t_take, t_look, t_send, t_restart, t_safe = (
    T(2, "into secure hardware", 1.5), T(2, "more than ten", 4.0), T(2, "takes over", 6.0), T(2, "cannot look inside", 9.0),
    T(2, "send it requests", 10.5), T(2, "restart it", 12.0), T(2, "Is the money", 13.0))
figs["ServerNotBox"] = join(
    g("fade", 0.2, rect(94, 30, 258, 226, "none", 14, MUT, 2, True) + txt(223, 50, "the server", 13, MUT)),
    g("fade", t_take, rect(94, 30, 258, 226, "none", 14, CORAL, 3) + rect(146, 36, 154, 20, P, 6) + txt(223, 50, "Mallory is admin", 13, CORAL, weight=600)),
    g("up", t_hw, box(168, 76, 150, 130, "sealed signer") + key(243, 126, LIME, 1.6)),
    g("pop", t_ten, chip(192, 158, 102, f"limit: {B.LIMIT}", LIME)),
    g("fade", t_take, mallory(42, 108)),
    g("fade", t_look, line("M60 100 L150 96", CORAL, 2.5, True) + cross(160, 95, 8) + txt(132, 82, "look", 13, CORAL)),
    g("fade", t_send, arrow(66, 141, 160, 141, CORAL, 3) + txt(132, 160, "requests", 13, CORAL, weight=600)),
    g("pop", t_restart, line("M229 232 a14 14 0 1 0 14 -14", CORAL, 3.2) + line("M243 218 l-9 -5 M243 218 l-7 8", CORAL, 3.2)
                        + txt(200, 236, "restart", 13, CORAL, weight=600)),
    cap("what is still safe?", t_safe, y=284, color=LW, fs=18),
)

# ---------- 4 the idea: a locked room with a stamp ----------
t_room, t_stamp, t_push, t_back, t_hold, t_hw4, t_key, t_who = (
    T(4, "a locked room", 0.8), T(4, "stamp", 2.5), T(4, "pushes a paper", 3.5), T(4, "comes back stamped", 5.0),
    T(4, "Nobody outside", 6.5), T(4, "Secure hardware", 8.0), T(4, "with a key", 9.0), T(4, "who each kind", 13.0))
_stamp = (rect(222, 92, 26, 26, LW, 8) + rect(229, 114, 12, 18, LW, 2) + rect(212, 130, 46, 16, LW, 4)
          + txt(235, 166, "Alice's stamp", 13, LW, weight=600))
_stamped = paper(30, 158, 62, 40, "", "#fff") + line("M40 171 H76 M40 181 H66", MID, 3) + circle(78, 186, 10, LIME, G, 2)
figs["LockedRoom"] = join(
    g("up", 0.4, box(130, 46, 208, 150, "locked room", slot=False) + rect(126, 98, 8, 46, G, 3, LW, 1.5)),
    g("up", 0.3, person(52, 52, "Bob")),
    between(t_stamp, t_key, _stamp),
    g("fade", t_key + 0.3, key(236, 114, LIME, 2.2) + txt(236, 166, "the key", 14, LIME, weight=600)),
    between(t_push, t_push + 1.0, move(t_push + 0.2, -125, 0,
            paper(155, 101, 46, 40, "", "#fff") + line("M164 114 H192 M164 126 H186", MID, 3))),
    fly(t_back, 110, -52, _stamped),
    g("out", t_key, g("fade", t_hold, txt(180, 222, "the stamp never comes out", 14, LW, weight=600))),
    g("fade", t_key + 0.3, txt(180, 222, "the key never comes out", 14, LW, weight=600)),
    "".join(g("pop", t_who + 0.25 * i, chip(x, 244, w, s)) for i, (x, w, s) in
            enumerate(((14, 96, "HSM"), (116, 100, "enclave"), (222, 124, "trusted env")))),
)

# ---------- 5 HSM ----------
t_dev, t_mark, t_never, t_hold5, t_four, t_three, t_wipe = (
    T(5, "a device", 1.5), T(5, "marked", 4.5), T(5, "never comes out", 5.5), T(5, "holding the device", 7.5),
    T(5, "four levels", 10.0), T(5, "level three", 12.0), T(5, "wipe the keys", 13.5))
_lid = rect(108, 42, 156, 12, MID, 5, LW, 2.5)
figs["HsmBox"] = join(
    g("up", 0.3, box(108, 62, 156, 130, "HSM")),
    g("up", 0.3, g("move", t_wipe, _lid, ";--dx:0px;--dy:12px")),
    g("fade", t_dev, g("out", t_wipe + 0.3, bounce(t_never, 56, 0, key(186, 122, LIME, 1.8)))),
    between(t_mark, t_wipe, chip(128, 156, 116, "never leaves")),
    between(t_never + 0.5, t_hold5, cross(278, 122, 9)),
    g("fade", t_wipe + 0.6, txt(186, 130, "keys wiped", 18, CORAL, weight=600)),
    g("up", t_hold5, person(42, 92, "thief", CORAL, INK, 17, CORAL) + arrow(62, 76, 100, 56, CORAL, 3)),
    "".join(g("pop", t_four + 0.2 * i, chip(62 + 62 * i, 218, 50, f"L{i + 1}", MUT, MUT)) for i in range(4)),
    g("pop", t_three, chip(186, 218, 50, "L3", LIME, INK, LIME)),
    g("fade", t_three + 0.3, txt(180, 262, "level three fights tampering", 13, MUT)),
    cap("a key machine for servers", t_wipe + 0.8, y=287),
)

# ---------- 6 secure enclave ----------
t_wall, t_name, t_taken, t_safe6, t_open, t_only = (
    T(6, "walled off", 2.5), T(6, "Secure Enclave", 4.5), T(6, "taken over", 8.0), T(6, "keep keys safe", 6.5),
    T(6, "never handled", 10.0), T(6, "only on that device", 12.0))
figs["PhoneEnclave"] = join(
    g("up", 0.2, rect(92, 14, 176, 262, P, 26, "#fff", 3) + rect(150, 22, 60, 8, MID, 4)),
    g("fade", 0.5, rect(106, 42, 148, 84, MID, 10) + txt(180, 66, "apps and", 13, LW) + txt(180, 84, "main system", 13, LW, weight=600)),
    g("fade", t_taken, rect(106, 42, 148, 84, CORAL, 10) + txt(180, 66, "taken over", 14, INK, weight=600) + txt(180, 84, "main system", 13, INK)),
    g("fade", t_taken, mallory(36, 62) + arrow(58, 62, 100, 72, CORAL, 3)),
    g("up", t_wall, rect(106, 156, 148, 100, G, 10, LIME, 3)),
    g("fade", t_name, txt(180, 177, "Secure Enclave", 13, LIME, weight=600)),
    g("pop", t_wall + 0.5, key(180, 206, LIME, 1.7)),
    g("fade", t_taken + 0.6, arrow(146, 130, 146, 144, CORAL, 3) + cross(146, 152, 7)),
    g("pop", t_open, txt(180, 243, "never in the open", 13, LW, weight=600)),
    g("up", t_only, rect(296, 170, 40, 66, P, 8, MUT, 2) + line("M258 200 H286", MUT, 2.5, True) + cross(278, 200, 8)
                   + txt(316, 254, "another", 12, MUT) + txt(316, 268, "phone", 12, MUT)),
)

# ---------- 7 trusted execution environment ----------
t_third, t_own, t_cannot, t_admin, t_cpu, t_team, t_rules = (
    T(7, "a trusted execution", 1.0), T(7, "your own program", 3.0), T(7, "cannot look into", 6.0), T(7, "administrator", 7.5),
    T(7, "Intel and AMD", 9.0), T(7, "put its signer", 12.0), T(7, "rules and all", 13.5))
_scr = "".join(rect(146 + 22 * i, 186, 16, 12, MID if i % 3 else MUT, 2) for i in range(8))
figs["TrustedEnv"] = join(
    g("fade", 0.2, rect(108, 20, 244, 216, "none", 14, MUT, 2, True) + txt(230, 40, "the computer running it", 13, MUT)),
    g("up", t_third, rect(130, 56, 200, 116, P, 12, LIME, 3.5) + txt(230, 76, "trusted environment", 13, LIME, weight=600)),
    g("drop", t_own, g("fade", t_own, g("out", t_team, chip(146, 88, 110, "your code", LW, LW, MID, 30)))),
    g("pop", t_team, key(292, 103, LIME, 1.3)),
    g("fade", t_team + 0.2, chip(146, 88, 110, "signer code", LIME, LW, MID, 30) + txt(292, 134, "key", 13, LW, weight=600)),
    g("pop", t_rules, chip(168, 142, 124, f"rules: limit {B.LIMIT}", LIME, LW, P, 22, 12)),
    g("fade", t_cannot, chip(12, 91, 62, "admin", MUT, G, MUT) + line("M76 104 L116 105", CORAL, 2.5, True) + cross(123, 105, 8)),
    g("fade", t_admin, txt(230, 218, "from outside: only scrambled data", 12, MUT) + _scr),
    "".join(g("pop", t_cpu + 0.25 * i, chip(x, 248, 78, s, MUT, LW)) for i, (x, s) in enumerate(((140, "Intel"), (236, "AMD")))),
    cap("sealed even from the admin", t_rules + 0.6, y=292, fs=14),
)

# ---------- 8 all three doors ----------
t_pull, t_no, t_bad, t_rule, t_signs, t_money = (
    T(8, "pull the key", 1.5), T(8, "say no", 3.0), T(8, "send a bad payment", 4.5), T(8, "no rule inside", 7.0),
    T(8, "box signs", 8.5), T(8, "money still does", 11.0))
_cols = ((62, "HSM"), (180, "enclave"), (298, "trusted env"))
figs["ThreeDoors"] = join(
    "".join(g("up", 0.2 + 0.2 * i, rect(x - 52, 104, 104, 92, P, 12, LW, 3.5) + rect(x - 14, 100, 28, 8, G, 3, LW, 1.5)
              + txt(x, 186, n, 13, MUT, weight=600)) for i, (x, n) in enumerate(_cols)),
    "".join(g("fade", 0.6 + 0.2 * i, bounce(t_pull + 0.15 * i, 0, 34, key(x, 140, LIME, 1.6))) for i, (x, _) in enumerate(_cols)),
    "".join(g("fade", t_no + 0.15 * i, txt(x, 166, "key stays", 12, LIME)) for i, (x, _) in enumerate(_cols)),
    g("pop", t_bad, chip(110, 12, 140, f"Mallory: pay {BIG_C}", CORAL, INK, CORAL, 28, 13)),
    "".join(g("fade", t_bad + 0.3 + 0.2 * i, move(t_bad + 0.5 + 0.2 * i, (180 - x), -34,
              paper(x - 24, 70, 48, 22, str(BIG_C), CORAL, INK, 13))) for i, (x, _) in enumerate(_cols)),
    "".join(g("pop", t_signs + 0.2 * i, arrow(x, 198, x, 212, CORAL, 3) + paper(x - 34, 216, 68, 28, "signed", CORAL, INK, 13))
            for i, (x, _) in enumerate(_cols)),
    g("fade", t_rule, txt(180, 264, "no rule inside checks the payment", 13, MUT)),
    cap("the key stays, the money goes", t_money, y=288, color=CORAL),
)

# ---------- 9 a rule inside ----------
t_put, t_toy, t_alice, t_signs9, t_mal, t_ref, t_reach = (
    T(9, "a rule inside", 0.8), T(9, "more than ten", 3.5), T(9, "Alice asks", 5.0), T(9, "it signs", 6.5),
    T(9, "Mallory asks", 8.0), T(9, "it refuses", 9.5), T(9, "cannot reach", 11.0))
figs["InsideRule"] = join(
    g("up", 0.2, box(108, 42, 144, 164, "trusted env", LIME)),
    g("pop", t_put, chip(128, 74, 104, "rule inside", LIME)),
    g("fade", t_toy, txt(180, 130, f"at most {B.LIMIT}", 22, LIME, weight=600) + txt(180, 150, "coins a request", 13, MUT)),
    g("pop", t_toy + 0.4, key(180, 182, LIME, 1.4)),
    g("up", t_alice, person(36, 66, "Alice") + paper(10, 110, 72, 28, f"pay {OK_C}") + arrow(84, 124, 100, 124, LW, 3)),
    fly(t_signs9, -70, 0, paper(270, 98, 78, 30, "signed", LIME, G) + tick(309, 148)),
    g("up", t_mal, paper(10, 162, 72, 28, f"pay {BIG_C}", CORAL, INK) + arrow(84, 176, 100, 150, CORAL, 3) + mallory(36, 214, 14)),
    g("fade", t_ref, paper(270, 162, 78, 30, "refused", CORAL, INK) + cross(309, 212, 8)),
    g("fade", t_reach, line("M58 224 Q110 244 138 214", CORAL, 2.5, True) + cross(144, 206, 8)),
    cap("Mallory cannot edit what is inside", t_reach + 0.5, y=280, fs=14),
)

# ---------- 10 the swap ----------
t_change, t_new, t_cut, t_getkey, t_alike, t_tell = (
    T(10, "change the running", 0.8), T(10, "start a new one", 3.0), T(10, "check cut out", 4.5), T(10, "gets the key", 6.0),
    T(10, "look alike", 8.5), T(10, "how can anyone", 10.0))


def _inside(x, label, col, ink):
    return txt(x, 104, "inside", 12, MUT) + chip(x - 58, 112, 116, label, col, ink, P, 28)


figs["SwappedCopy"] = join(
    g("fade", 0.2, rect(8, 22, 344, 224, "none", 14, CORAL, 2, True) + mallory(180, 46, 14)),
    g("up", 0.4, box(26, 82, 136, 120, "", LW)),
    g("fade", 0.6, _inside(94, f"limit: {B.LIMIT}", LIME, LW)),
    g("up", t_new, box(198, 82, 136, 120, "", LW)),
    g("fade", t_new + 0.3, between(0, t_cut, _inside(266, f"limit: {B.LIMIT}", LIME, LW))),
    g("pop", t_cut, _inside(266, "no check", CORAL, CORAL)),
    g("fade", t_change, txt(94, 222, "approved", 13, LIME, weight=600)),
    g("fade", t_new + 0.3, txt(266, 222, "new copy", 13, CORAL, weight=600)),
    g("pop", t_getkey, key(266, 170, CORAL, 1.5)),
    g("pop", 0.9, key(94, 170, LIME, 1.5)),
    g("fade", t_alike, txt(180, 138, "=", 30, LW, weight=600) + txt(180, 266, "same outside, same slot", 13, MUT)),
    cap("which program is in there?", t_tell, y=290, color=LW, fs=16),
)

# ---------- 11 the signed report ----------
t_ans, t_hash, t_signs11, t_rhash, t_num, t_pub, t_change11 = (
    T(11, "attestation", 0.8), T(11, "a hash", 2.5), T(11, "signs a report", 5.0), T(11, "holds that hash", 8.0),
    T(11, "fresh number", 9.5), T(11, "public key", 11.0), T(11, "Change one digit", 13.0))
_prog10 = rect(12, 34, 150, 66, P, 10, MID) + txt(24, 56, f"LIMIT = {B.LIMIT}", 13, LIME, "start", True) + txt(24, 74, "def allows(…):", 13, LW, "start", True) + txt(40, 90, "total ≤ LIMIT", 13, MUT, "start", True)
_prog11 = txt(24, 56, f"LIMIT = {B.LIMIT + 1}", 13, CORAL, "start", True)


def _row(y, label, value, col=LW):
    return txt(46, y, label, 13, MUT, "start") + txt(314, y, value, 13, col, "end", True, 600)


figs["SignedReport"] = join(
    g("up", 0.2, _prog10),
    g("fade", t_ans, txt(87, 22, "the loaded program", 13, MUT)),
    g("fade", t_change11, rect(20, 43, 134, 18, P, 3) + _prog11),
    g("fade", t_hash, arrow(166, 66, 214, 66) + txt(190, 56, "hash", 13, MUT)),
    g("pop", t_hash + 0.4, between(0, t_change11 + 0.3, chip(220, 52, 120, H_OK + " …", LIME, LW, P, 30, 14, True))),
    g("pop", t_change11 + 0.6, chip(220, 52, 120, H_ONE + " …", CORAL, LW, P, 30, 14, True)),
    g("up", t_signs11, rect(30, 122, 300, 132, P, 12, LW, 2.5) + txt(46, 143, "report", 14, LW, "start", weight=600)),
    g("fade", t_rhash, _row(170, "program hash", "")),
    g("out", t_change11 + 0.3, g("fade", t_rhash, txt(314, 170, H_OK + " …", 13, LIME, "end", True, 600))),
    g("fade", t_change11 + 0.6, txt(314, 170, H_ONE + " …", 13, CORAL, "end", True, 600)),
    txt(344, 22, "toy values", 12, MUT, "end"),
    g("fade", t_num, _row(194, "your fresh number", NONCE.hex()[:8] + " …")),
    g("fade", t_pub, _row(218, "box's public key", PUB + " …")),
    g("pop", t_signs11 + 0.5, chip(184, 228, 132, "hardware signed", LIME, INK, LIME, 22, 12)),
    cap("one digit changed, a new hash", t_change11 + 0.9, y=284, color=LW, fs=14),
)

# ---------- 12 checking the report ----------
t_send12, t_gets, t_q1, t_q2, t_q3, t_trust, t_cut12, t_old = (
    T(12, "sends a fresh number", 1.0), T(12, "report back", 3.0), T(12, "Real hardware", 4.5), T(12, "Hash of the", 6.0),
    T(12, "number just sent", 7.5), T(12, "they trust", 9.0), T(12, "cut copy", 11.0), T(12, "old report", 13.0))


def _check(y, label, t):
    return g("up", t, rect(34, y, 292, 30, P, 8, MID) + txt(48, y + 20, label, 13, LW, "start")) + g("pop", t + 0.6, tick(304, y + 15))


figs["ReportCheck"] = join(
    g("up", 0.2, chip(14, 14, 108, "custody team", MUT, LW) + chip(258, 14, 88, "box", LIME, LW)),
    g("fade", t_send12, arrow(126, 22, 252, 22) + txt(189, 16, "fresh number", 12, MUT)),
    g("fade", t_gets, arrow(252, 36, 126, 36, LIME) + txt(189, 51, "report", 12, LIME)),
    _check(60, "signed by real hardware?", t_q1),
    _check(96, "hash of the approved program?", t_q2),
    _check(132, "the number just sent?", t_q3),
    g("pop", t_trust, chip(100, 170, 160, "trust its public key", LIME, INK, LIME, 28)),
    g("up", t_cut12, rect(34, 210, 292, 30, P, 8, CORAL) + txt(48, 230, "cut copy, toy hash " + H_CUT + " …", 13, CORAL, "start") + cross(304, 225, 7)),
    g("up", t_old, rect(34, 246, 292, 30, P, 8, CORAL) + txt(48, 266, "old report, old number", 13, CORAL, "start") + cross(304, 261, 7)),
)

# ---------- 13 key release ----------
t_locked, t_master, t_ask, t_amazon, t_lock, t_carry, t_cannot13, t_copy = (
    T(13, "kept each key share", 1.0), T(13, "master key", 3.0), T(13, "ask for a report", 5.0), T(13, "Amazon's", 7.0),
    T(13, "locks its answer", 9.0), T(13, "server carries it", 11.0), T(13, "cannot read", 12.0), T(13, "Mallory's copy", 13.5))


def _sealed(x, y, col=LIME):
    return rect(x, y, 62, 28, G, 7, col, 2) + key(x + 29, y + 13, col, 0.9)


figs["KeyRelease"] = join(
    g("up", 0.2, rect(8, 46, 98, 128, P, 12, LW, 3) + txt(57, 67, "key vault", 13, MUT, weight=600)),
    g("pop", t_master, key(57, 98, LIME, 1.4) + txt(57, 122, "master key", 12, LIME, weight=600)),
    g("up", 0.4, rect(134, 46, 92, 128, "none", 12, CORAL, 2, True) + txt(180, 166, "server", 13, CORAL, weight=600)),
    g("up", 0.6, box(254, 46, 98, 128, "signer", LIME, slot=False)),
    g("fade", t_ask, arrow(250, 90, 112, 90, LIME) + txt(180, 84, "report", 12, LIME)),
    g("pop", t_amazon, tick(57, 148)),
    fly(t_lock, -130, 0, _sealed(272, 122) + txt(303, 168, "opens here", 12, LIME)),
    g("fade", t_carry, arrow(112, 136, 250, 136, LW, 2.5, True)),
    g("pop", t_cannot13, txt(180, 124, "can't read", 13, CORAL, weight=600)),
    g("up", t_copy, rect(232, 196, 120, 52, P, 10, CORAL, 2.5) + txt(292, 217, "Mallory's copy", 12, CORAL, weight=600)
                   + txt(292, 237, "toy " + H_CUT, 13, CORAL, code=True)),
    g("fade", t_copy + 0.4, arrow(228, 222, 70, 222, CORAL, 2.5, True) + line("M57 222 V180", CORAL, 2.5, True)),
    g("pop", t_copy + 1.0, cross(57, 198, 9) + txt(128, 244, "refused", 14, CORAL, weight=600)),
    cap("no matching report, no key", t_copy + 1.3, y=284),
)

# ---------- 14 a true report, a buggy program ----------
t_which, t_right, t_say, t_first, t_one, t_five, t_pass, t_exact = (
    T(14, "which program", 1.0), T(14, "program is right", 3.0), T(14, "Say the approved", 4.5), T(14, "only the first", 6.0),
    T(14, "one coin first", 8.0), T(14, "five hundred", 9.5), T(14, "passes every check", 11.0), T(14, "signer signs", 12.5))
figs["HiddenBug"] = join(
    g("up", t_one, rect(14, 58, 116, 116, "#fff", 8) + txt(72, 80, "request", 13, G, weight=600)),
    g("fade", t_one, rect(24, 92, 96, 28, LW, 5) + txt(72, 111, f"pay {FIRST_C}", 14, G, weight=600)),
    g("pop", t_five, rect(24, 128, 96, 28, CORAL, 5) + txt(72, 147, f"pay {BIG_C}", 14, INK, weight=600)),
    g("up", 0.2, box(184, 46, 160, 144, "approved signer")),
    g("fade", t_first, txt(264, 92, "checks only the", 13, LW) + txt(264, 110, "first payment", 14, CORAL, weight=600)),
    g("fade", t_one + 0.6, arrow(134, 106, 176, 106, LIME, 3) + tick(160, 90)),
    g("fade", t_pass, chip(198, 126, 132, "report passes", LIME, INK, LIME, 24, 13)),
    g("pop", t_pass + 0.4, chip(198, 155, 132, "hash matches", LIME, INK, LIME, 24, 13)),
    g("fade", t_five + 0.6, line("M134 142 H176", CORAL, 3, True) + txt(154, 166, "unseen", 12, CORAL)),
    g("up", t_exact, arrow(264, 194, 264, 214, CORAL, 3) + paper(192, 220, 144, 30, f"signed: {FIRST_C + BIG_C} coins", CORAL, INK)),
    cap("attested is not the same as correct", t_exact + 0.6, y=284, color=LW, fs=14),
)

# ---------- 15 the old copy ----------
t_cap, t_forget, t_save, t_restart15, t_hand, t_real, t_two, t_rew = (
    T(15, "daily cap", 1.0), T(15, "forgets when it restarts", 3.0), T(15, "saves its total", 4.5), T(15, "restarts it", 6.5),
    T(15, "hands back", 7.5), T(15, "still real", 9.5), T(15, "two hundred", 11.0), T(15, "cannot rewind", 13.0))


def _file(x, y, label, col):
    return rect(x, y, 90, 34, G, 7, col, 2) + txt(x + 45, y + 22, label, 13, col, weight=600)


def _bar(y, t, label, col):
    return (rect(22, y, 236, 20, MID, 6) + g("grow", t, rect(22, y, 236, 20, col, 6))
            + g("fade", t + 0.8, txt(300, y + 15, f"{B.DAY_CAP}", 15, col, weight=600))
            + g("fade", t, txt(22, y - 5, label, 12, MUT, "start")))


figs["OldCopy"] = join(
    g("up", 0.2, box(14, 24, 150, 100, "box, daily cap " + str(B.DAY_CAP), slot=False)),
    g("up", 0.4, rect(214, 24, 138, 100, "none", 12, CORAL, 2, True) + txt(283, 44, "server's disk", 13, CORAL, weight=600)),
    between(t_cap, t_save + 1.9, txt(89, 82, "total: 0", 18, LW, weight=600)),
    between(t_save + 2.0, t_restart15, txt(89, 82, f"total: {FIRST}", 18, LIME, weight=600)),
    between(t_restart15 + 0.3, t_hand + 0.8, txt(89, 78, "restarted", 15, CORAL, weight=600) + txt(89, 98, "memory empty", 12, MUT)),
    g("fade", t_hand + 1.1, txt(89, 82, "total: 0", 18, CORAL, weight=600)),
    fly(t_save, -168, 30, _file(238, 58, "total: 0", LW)),
    g("out", t_hand + 1.0, fly(t_hand, 168, -30, _file(44, 62, "total: 0", CORAL))),
    g("fade", t_hand + 0.6, arrow(208, 100, 172, 100, CORAL, 3)),
    _bar(150, t_save + 0.9, "signed before the restart", LIME),
    _bar(196, t_real + 0.5, "signed after the old copy", CORAL),
    g("pop", t_two, txt(180, 248, f"{FIRST + SECOND} coins, cap {B.DAY_CAP}", 20, CORAL, weight=600)),
    g("up", t_rew, chip(56, 262, 248, "check a count it cannot rewind", LIME, LIME, P, 28, 13)),
)

# ---------- 16 leaks ----------
t_2018, t_read, t_cache, t_keys, t_forge, t_fix, t_layer = (
    T(16, "Foreshadow", 2.0), T(16, "read secrets", 4.0), T(16, "cache", 6.0), T(16, "pulled out the keys", 8.0),
    T(16, "forge reports", 9.5), T(16, "Fixes", 11.0), T(16, "one layer", 13.0))
_bytes = "".join(fly(t_read + 0.35 * i, -(150 - 6 * i), -80, chip(206 + 36 * i, 124, 32, s, CORAL, CORAL, P, 24, 12, True))
                 for i, s in enumerate(KEY_BYTES))
figs["LeakedWalls"] = join(
    g("up", 0.2, box(10, 24, 134, 112, "enclave", LIME, slot=False)),
    g("pop", 0.6, key(77, 76, LIME, 1.7)),
    g("fade", t_2018, chip(184, 26, 160, "Foreshadow, 2018", CORAL, CORAL)),
    g("up", t_read - 0.4, rect(198, 112, 154, 46, P, 10, MUT, 2) + txt(275, 175, "processor's cache", 12, MUT)),
    _bytes,
    g("pop", t_keys, txt(77, 122, "keys copied", 13, CORAL, weight=600)),
    g("up", t_forge, paper(184, 62, 160, 34, "forged report", CORAL, INK, 14)),
    g("fade", t_fix, chip(46, 190, 268, "software and processor updates", LIME, LW, P, 28)),
    g("up", t_layer, rect(30, 232, 92, 28, LIME, 7) + txt(76, 251, "the box", 13, G, weight=600)),
    g("up", t_layer + 0.3, rect(134, 232, 92, 28, P, 7, LIME) + txt(180, 251, "limits", 13, LW, weight=600)),
    g("up", t_layer + 0.6, rect(238, 232, 92, 28, P, 7, LIME) + txt(284, 251, "people", 13, LW, weight=600)),
    cap("one layer, not the whole wall", t_layer + 0.9, y=286),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures;", "timed" if CARDS else "placeholder timings")
