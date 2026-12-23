"""Generate the ds-clocks short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-clocks/figures.py \
           src/components/shorts/figures/ds-clocks
Numbers come from the sims in sims/. Animation timings come from the narration's word timings in
public/shorts/ds-clocks/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import chain  # noqa: E402
import clocks  # noqa: E402
import lww  # noqa: E402
import truetime  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-clocks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def packet(t, x0, y0, x1, y1, inner):
    """inner is drawn at (x1, y1); it flies there from (x0, y0) and vanishes on arrival."""
    return during(t, t + 0.75, move(t + 0.15, x0 - x1, y0 - y1, inner))


def swap(t, old, new):
    return out(t, old) + fade(t + 0.25, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def caption(s, d, color=LIME, y=289, fs=14):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code)


def box(x, y, w, h, name, state="ok", fs=15, sub=None):
    fill, stroke, ink = {"ok": (P, LIME, LW), "off": (P, MID, MUT), "main": (LW, LW, G), "bad": (P, CORAL, LW)}[state]
    o = rect(x, y, w, h, fill, 9, stroke)
    if sub:
        return o + bold(x + w / 2, y + h / 2 - 3, name, fs, ink) + txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT if ink != G else G)
    return o + bold(x + w / 2, y + h / 2 + fs * 0.36, name, fs, ink)


def face(cx, cy, r, ang_min, ang_hr, ring=LW):
    """A clock face with hands at the given angles (degrees clockwise from 12)."""
    import math
    def end(a, L):
        return cx + L * math.sin(math.radians(a)), cy - L * math.cos(math.radians(a))
    mx, my = end(ang_min, r * 0.75)
    hx, hy = end(ang_hr, r * 0.5)
    o = f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{P}" stroke="{ring}" stroke-width="3"/>'
    o += "".join(line(*end(a, r - 6), *end(a, r - 2), MUT, 2) for a in range(0, 360, 90))
    o += line(cx, cy, hx, hy, LW, 3.5) + line(cx, cy, mx, my, LIME, 2.5)
    return o + f'<circle cx="{cx:g}" cy="{cy:g}" r="3" fill="{LW}"/>'


def cross(x, y, r=7, color=CORAL, w=3):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def tick(x, y, color=LIME, w=3):
    return f'<path d="M{x - 7:g} {y:g} l5 6 l10 -12" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def block(x, y, w, h, number, sub=None, color=LW, ink=LW):
    o = rect(x, y, w, h, P, 8, color) + bold(x + w / 2, y + 19, number, 14, ink)
    if sub is not None:
        o += bold(x + w / 2, y + h - 9, sub, 14, ink, code=True)
    return o


def arrow_r(x1, x2, y, color=LW):
    return line(x1, y, x2 - 6, y, color) + f'<path d="M{x2:g} {y:g} l-9 -5 v10 z" fill="{color}"/>'


FIG = {}


# ---------- cover ----------
def cover():
    o = ""
    for i, (cx, name, shown, am, hr) in enumerate((
            (64, "S1", "12:00:00", 0, 0),
            (180, "S2", "11:59:59", -14, -2),
            (296, "S3", "12:00:01", 14, 2))):
        ring = CORAL if name == "S2" else LW
        o += pop(0.2 + i * 0.3, face(cx, 96, 50, am, hr, ring)
                 + bold(cx, 172, name, 17, LW)
                 + bold(cx, 196, shown, 14, CORAL if name == "S2" else MUT, code=True))
    o += fade(1.3, txt(180, 24, "the same instant", 14, MUT))
    o += up_row(1.6)
    return o


def up_row(d):
    return g("up", d, rect(40, 224, 280, 52, P, 10, LIME)
             + bold(180, 246, "Which write is newer?", 17, LW)
             + txt(180, 265, "a clock cannot say", 13, LIME))


FIG["cover"] = cover()


# ---------- card 2: the newer balance vanished ----------
def servers(y=22, sub1=None, sub2=None):
    return box(14, y, 98, 46, "S1", sub=sub1) + box(248, y, 98, 46, "S2", sub=sub2)


def newer_vanished():
    a = T(2, "First five coins", 4.0)
    b = T(2, "then eight", 5.5)
    d = T(2, "No server crashed", 9.0)
    e = T(2, "No message was lost", 10.5)
    o = servers()
    o += rect(84, 130, 192, 100, P, 12, LW) + txt(180, 151, "database", 13, MUT)
    o += txt(180, 174, "Alice's balance", 14, LW)
    o += line(63, 68, 130, 130, MID, 2, True) + line(297, 68, 230, 130, MID, 2, True)
    says = T(2, "says five", 8.0)
    o += packet(a, 63, 82, 140, 130, pill(112, 115, 56, 30, "5", LW, LW, G, 17))
    o += packet(b - 0.5, 297, 82, 220, 130, pill(192, 115, 56, 30, "8", LW, LW, G, 17))
    o += during(a + 0.8, b + 0.1, bold(180, 214, "5", 30, LW, code=True))
    o += during(b + 0.25, says, bold(180, 214, "8", 30, LIME, code=True))
    o += fade(says + 0.3, bold(180, 214, "5", 30, CORAL, code=True))
    o += fade(d, tick(56, 252) + txt(70, 257, "no crash", 13, LW, "start"))
    o += fade(e, tick(212, 252) + txt(226, 257, "nothing lost", 13, LW, "start"))
    o += caption("The eight is gone.", e + 1.0, CORAL)
    return o


FIG["newer-vanished"] = newer_vanished()


# ---------- card 4: clocks drift ----------
def clocks_drift():
    a = T(4, "Set them together", 4.0)
    b = T(4, "A server's clock", 7.0)
    c = T(4, "fifteen millionths", 11.0)
    d = T(4, "one point three seconds", 14.0)
    o = ""
    for cx, name, am, col, t in ((64, "S1", 20, LIME, b), (180, "true time", 0, LW, 0.4), (296, "S2", -20, CORAL, b)):
        if name == "true time":
            o += face(cx, 66, 38, 0, 0, MID) + txt(cx, 124, "true time", 13, MUT)
        else:
            o += face(cx, 66, 38, 0, 0, col) + bold(cx, 124, name, 16, col)
            o += fade(t + 0.4, face(cx, 66, 38, am, am / 6, col))
    # the offset line
    o += line(30, 178, 330, 178, MID, 4) + line(180, 166, 180, 190, LW, 2)
    o += txt(180, 207, "0", 13, MUT)
    o += fade(a, move(b + 0.4, -84, 0, '<circle cx="264" cy="178" r="10" fill="#b9e769"/>'))
    o += fade(a, move(b + 0.4, 84, 0, '<circle cx="96" cy="178" r="10" fill="#ff6f59"/>'))
    o += fade(d, bold(264, 162, "+%.1f s" % clocks.DRIFT_DAY_S, 15, LIME, code=True))
    o += fade(d, bold(96, 162, "-%.1f s" % clocks.DRIFT_DAY_S, 15, CORAL, code=True))
    o += fade(c, txt(180, 236, f"NTP's tolerance: {clocks.PHI * 1e6:g} parts per million", 13, MUT))
    o += caption("Up to %.1f s apart after one day" % clocks.APART_DAY_S, d + 1.6, LIME, 270, 15)
    return o


FIG["clocks-drift"] = clocks_drift()


# ---------- card 5: NTP pulls them close, then steps ----------
def sync_step():
    a = T(5, "keeps asking", 3.0)
    b = T(5, "travels over the network", 6.0)
    c = T(5, "averages the two", 9.0)
    d = T(5, "more than about", 13.0)
    e = T(5, "even backwards", 16.0)
    o = box(14, 40, 98, 52, "S1", sub="its clock") + box(234, 40, 112, 52, "time server", fs=14, sub="better clock")
    o += line(112, 54, 234, 54, MID, 2) + line(112, 80, 234, 80, MID, 2)
    o += packet(a, 118, 54, 214, 54, pill(184, 42, 60, 24, "time?", LW, LW, G, 12))
    o += packet(b, 228, 80, 130, 80, pill(100, 68, 60, 24, "12:00", LIME, LIME, G, 12, True))
    o += fade(c, bold(173, 34, "? ms", 14, CORAL, code=True) + bold(173, 108, "? ms", 14, CORAL, code=True))
    o += fade(c + 0.5, txt(180, 130, "round trip timed, two ways averaged", 12, MUT))
    # the step: the wall clock jumps back
    o += rect(62, 154, 236, 88, P, 12, LW) + txt(180, 174, "S1's clock", 13, MUT)
    o += out(e, bold(180, 214, f"12:00:00.{clocks.SYNC_BEFORE_MS:03d}", 26, LW, code=True))
    o += fade(e + 0.25, bold(180, 214, f"12:00:00.{clocks.SYNC_AFTER_MS:03d}", 26, CORAL, code=True))
    o += drawn("M262 222 C250 238 110 240 98 224", e, CORAL, 3)
    o += fade(e + 0.5, f'<path d="M97 220 l-2 12 l11 -4 z" fill="{CORAL}"/>')
    o += fade(d, txt(180, 262, "off by more than %.3f s: step" % clocks.STEPT_S, 13, LW))
    o += caption("Close, never exact.", e + 0.6, LIME, 289)
    return o


FIG["sync-step"] = sync_step()


# ---------- card 6: wall clock and monotonic ----------
def two_clocks():
    a = T(6, "A wall clock", 1.5)
    b = T(6, "A monotonic clock", 4.0)
    c = T(6, "takes two hundred", 7.0)
    d = T(6, "jumps back", 9.0)
    e = T(6, "reads minus", 11.0)
    f = T(6, "reads two hundred", 13.0)
    h = T(6, "Use that one", 15.0)
    s, x = clocks.WALL_START_MS, clocks.WALL_END_MS
    o = fade(a, rect(10, 26, 340, 96, P, 12, CORAL) + bold(24, 48, "wall clock", 15, CORAL, "start"))
    o += fade(c, txt(24, 70, "start", 12, MUT, "start") + bold(24, 93, f"{s} ms", 17, LW, "start", True))
    o += fade(d, bold(174, 48, f"jumps back {-clocks.STEP_MS} ms", 13, CORAL))
    o += fade(d + 0.4, txt(150, 70, "end", 12, MUT, "start") + bold(150, 93, f"{x} ms", 17, CORAL, "start", True))
    o += pop(e, bold(336, 94, f"{clocks.WALL_ELAPSED_MS} ms".replace("-", "−"), 19, CORAL, "end", True))
    o += fade(e, txt(336, 70, "elapsed", 12, MUT, "end"))
    o += fade(b, rect(10, 142, 340, 96, P, 12, LIME) + bold(24, 164, "monotonic clock", 15, LIME, "start"))
    o += fade(c, txt(24, 186, "start", 12, MUT, "start") + bold(24, 209, f"{clocks.MONO_START_MS} ms", 17, LW, "start", True))
    o += fade(d + 0.4, txt(150, 186, "end", 12, MUT, "start") + bold(150, 209, f"{clocks.MONO_START_MS + clocks.MONO_ELAPSED_MS} ms", 17, LW, "start", True))
    o += fade(f, txt(336, 186, "elapsed", 12, MUT, "end"))
    o += pop(f, bold(336, 210, f"{clocks.MONO_ELAPSED_MS} ms", 19, LIME, "end", True))
    o += fade(c, txt(180, 262, "the request really takes %d ms" % clocks.REQUEST_MS, 13, MUT))
    o += caption("Time with the monotonic clock.", h, LIME)
    return o


FIG["two-clocks"] = two_clocks()


# ---------- card 7: two indexers, one row ----------
def chain_blocks(y):
    return (block(128, y, 48, 34, 100, color=LW) + block(184, y, 48, 34, 101, color=LW))


def two_writers():
    a = T(7, "copies chain data", 2.0)
    b = T(7, "two indexer servers", 7.0)
    c = T(7, "carries a time", 11.0)
    d = T(7, "keeps the newest", 14.0)
    e = T(7, "last write wins", 16.0)
    f = T(7, "Apache Cassandra", 18.0)
    o = fade(a, txt(180, 16, "chain blocks", 12, MUT) + chain_blocks(24))
    o += fade(b, box(14, 74, 98, 50, "S1", sub="indexer") + box(248, 74, 98, 50, "S2", sub="indexer"))
    o += fade(b, line(128, 58, 90, 74, MID) + line(232, 58, 270, 74, MID))
    o += fade(b, line(63, 124, 130, 162, MID, 2, True) + line(297, 124, 230, 162, MID, 2, True))
    o += rect(52, 162, 256, 86, P, 12, LW) + txt(180, 182, "replicated database", 13, MUT)
    o += txt(180, 205, "value", 12, MUT) + txt(264, 205, "stamp", 12, MUT) + line(68, 212, 292, 212, MID)
    o += txt(68, 235, "Alice", 15, LW, "start")
    o += packet(b + 0.6, 63, 138, 150, 168, pill(126, 155, 48, 26, "5", LW, LW, G, 15))
    o += packet(b + 1.2, 297, 138, 210, 168, pill(186, 155, 48, 26, "8", LW, LW, G, 15))
    o += fade(b + 1.9, bold(180, 236, "?", 18, LW))
    o += pop(c, pill(122, 130, 46, 26, "clock", P, LIME, LIME, 12) + pill(192, 130, 46, 26, "clock", P, LIME, LIME, 12))
    o += fade(d, bold(264, 236, "newest", 15, LIME))
    o += fade(e, bold(180, 270, "last write wins", 18, CORAL))
    o += caption("The rule in Apache Cassandra.", f, LIME, 292)
    return o


FIG["two-writers"] = two_writers()


# ---------- card 8: the walk ----------
def older_wins():
    a = T(8, "Server one saves", 3.0)
    b = T(8, "half a second past", 6.0)
    c = T(8, "A tenth of a second later", 9.0)
    d = T(8, "runs behind", 14.0)
    e = T(8, "three tenths past", 16.0)
    f = T(8, "is less than", 19.0)
    h = T(8, "keeps five", 21.0)
    s1, s2 = lww.FIRST, lww.SECOND

    def x(ms):
        return 40 + ms * 0.4          # 0..700 ms -> 40..320

    o = txt(14, 20, "true time", 12, MUT, "start")
    o += line(36, 40, 330, 40, MID, 4)
    for ms in (0, 300, 500, 600):
        o += line(x(ms), 33, x(ms), 47, MUT, 2) + txt(x(ms), 62, f".{ms:03d}"[:4] if ms else "noon", 12, MUT, code=True)
    # S1 writes at true .500
    o += fade(a, f'<circle cx="{x(s1.true_ms):g}" cy="40" r="8" fill="{LIME}"/>')
    o += fade(a, box(14, 84, 100, 40, "S1 writes 5", fs=14) + txt(128, 100, "block 100", 13, LW, "start"))
    o += fade(b, txt(128, 118, "stamp", 12, MUT, "start") + bold(172, 118, f"12:00:00.{s1.stamp}", 15, LIME, "start", True))
    # S2 writes a tenth later, its clock is behind
    o += fade(c, f'<circle cx="{x(s2.true_ms):g}" cy="40" r="8" fill="{CORAL}"/>')
    o += fade(c, box(14, 138, 100, 40, "S2 writes 8", "bad", fs=14) + txt(128, 154, "block 101", 13, LW, "start"))
    o += fade(d, bold(346, 154, f"clock −{lww.BEHIND_MS} ms", 13, CORAL, "end"))
    o += fade(e, txt(128, 172, "stamp", 12, MUT, "start") + bold(172, 172, f"12:00:00.{s2.stamp}", 15, CORAL, "start", True))
    # compare
    o += fade(f, bold(180, 206, f".{s2.stamp}  <  .{s1.stamp}", 20, LW, code=True))
    o += g("up", h, rect(60, 222, 240, 48, P, 10, CORAL) + bold(180, 252, f"database keeps {s1.balance}", 18, CORAL))
    o += caption("The newer write is gone.", h + 0.4, CORAL, 292)
    return o


FIG["older-wins"] = older_wins()


# ---------- card 9: how often it vanishes ----------
def lost_rate():
    a = T(9, "In our toy model", 3.0)
    b = T(9, "ten milliseconds behind", 10.0)
    c = T(9, "a hundred milliseconds", 14.0)
    d = T(9, "half a second", 17.0)
    o = fade(a, txt(180, 24, f"newer writes lost, out of {lww.TRIALS}", 14, LW))
    for y, skew, t, col in ((52, 10, b, LIME), (112, 100, c, CORAL), (172, 500, d, CORAL)):
        n = lww.LOST[skew]
        w = max(4, n * 0.5)
        o += fade(t, txt(20, y + 6, f"S2 behind {skew} ms", 13, MUT, "start"))
        o += g("grow", t, rect(20, y + 14, w, 22, col, 4))
        o += pop(t + 0.7, bold(20 + w + 12, y + 31, n, 20, col, "start", True))
    o += fade(a, txt(180, 232, f"S1 writes, then S2 within {lww.GAP_MS // 1000} s", 13, MUT))
    o += fade(a + 0.4, txt(180, 252, "toy model", 12, MUT))
    o += caption("No error. Just a missing write.", d + 1.6, CORAL, 284)
    return o


FIG["lost-rate"] = lost_rate()


# ---------- card 10: who stamps a block ----------
def who_stamps():
    a = T(10, "Every block carries", 3.0)
    b = T(10, "the miner", 6.0)
    c = T(10, "Nodes only check", 9.0)
    d = T(10, "later than the middle", 11.0)
    e = T(10, "two hours ahead", 15.0)
    o = fade(a, rect(120, 18, 120, 78, P, 12, LW) + bold(180, 38, "new block", 13, MUT) + txt(180, 58, "time:", 13, MUT))
    o += fade(b, box(14, 34, 76, 46, "miner", "main", fs=15) + arrow_r(90, 118, 57, LW))
    o += pop(b + 0.4, bold(180, 84, chain.clock(chain.B101), 20, LIME, code=True))
    # the window
    o += fade(c, line(24, 170, 336, 170, MID, 4))
    o += fade(d, rect(104, 160, 180, 20, LIME, 4) + line(104, 148, 104, 192, CORAL, 4)
              + bold(104, 212, "median of", 13, CORAL) + bold(104, 228, f"last {chain.SPAN}", 13, CORAL))
    o += fade(e, line(284, 148, 284, 192, CORAL, 4) + bold(284, 212, "node's clock", 13, CORAL) + bold(284, 228, f"+ {chain.FUTURE_S // 3600} hours", 13, CORAL))
    o += fade(e + 0.3, bold(194, 140, "allowed", 15, LIME))
    o += fade(d, txt(52, 196, "too old", 12, MUT))
    o += fade(e, txt(322, 196, "too new", 12, MUT))
    o += caption("Loose rules, not a perfect clock.", e + 0.8, LIME, 280)
    return o


FIG["who-stamps"] = who_stamps()


# ---------- card 11: time goes backwards ----------
def time_backwards():
    a = T(11, "block one hundred can say", 2.0)
    b = T(11, "block one hundred and one can", 5.0)
    c = T(11, "only goes up", 11.0)
    d = T(11, "The times do not", 13.0)
    e = T(11, "In our toy chain", 14.5)
    h = T(11, "stamped earlier than", 18.0)
    xs = (60, 180, 300)
    times = (chain.BEFORE[-1], chain.B101, chain.B102)
    ys = [150 - (t - chain.hm(10, 0)) / 60 * 9 for t in times]        # later times sit higher
    o = txt(14, 18, "block time (higher is later)", 12, MUT, "start")
    for i, (x, t, y, cue) in enumerate(zip(xs, times, ys, (a, b, d))):
        num = 100 + i
        o += fade(cue if i < 2 else b + 1.0, block(x - 40, 186, 80, 34, num, color=LW))
        o += pop(cue if i < 2 else b + 1.4, f'<circle cx="{x}" cy="{y:g}" r="9" fill="{CORAL if i == 1 else LIME}"/>'
                 + bold(x, y - 16 if i != 1 else y + 30, chain.clock(t), 17, CORAL if i == 1 else LW, code=True))
    o += drawn(f"M{xs[0]} {ys[0]:g} L{xs[1]} {ys[1]:g}", b + 0.5, CORAL, 3)
    o += drawn(f"M{xs[1]} {ys[1]:g} L{xs[2]} {ys[2]:g}", b + 1.6, LW, 3)
    o += fade(c, arrow_r(100, 140, 203, LIME) + arrow_r(220, 260, 203, LIME))
    o += fade(c, bold(180, 240, "height: 100, 101, 102. Only up.", 14, LIME))
    o += g("up", h, rect(40, 252, 280, 40, P, 10, CORAL)
           + bold(180, 277, f"toy chain: {chain.BACKWARDS} of {len(chain.TOY)} go back", 15, CORAL))
    return o


FIG["time-backwards"] = time_backwards()


# ---------- card 12: the middle of eleven ----------
def middle_eleven():
    a = T(12, "Take the last eleven", 1.5)
    b = T(12, "sort them", 3.5)
    c = T(12, "pick the middle", 5.0)
    d = T(12, "new block must beat", 7.0)
    e = T(12, "never goes back", 10.0)
    h = T(12, "time lock", 14.0)
    order = sorted(range(11), key=lambda i: chain.BEFORE[i])
    pos = {i: (36 + (k % 6) * 58, 50 + (k // 6) * 40) for k, i in enumerate(order)}
    start = {i: (36 + (i % 6) * 58, 50 + (i // 6) * 40) for i in range(11)}
    mid_i = order[5]
    assert chain.BEFORE[mid_i] == chain.MEDIAN
    o = txt(180, 22, f"the last {chain.SPAN} block times", 13, MUT)
    for i in range(11):
        x, y = pos[i]
        x0, y0 = start[i]
        o += fade(a + i * 0.05, move(b, x0 - x, y0 - y, pill(x - 27, y - 14, 54, 28, chain.clock(chain.BEFORE[i]), P, MID, LW, 13, True)))
    mx, my = pos[mid_i]
    o += pop(c, rect(mx - 30, my - 17, 60, 34, "none", 9, LIME, 3))
    o += fade(c, bold(180, 132, "middle value", 13, LIME))
    # number line of the two medians
    o += fade(d, line(24, 186, 336, 186, MID, 4))

    def x_of(t):
        return 40 + (t - chain.hm(9, 30)) / 60 * 9          # 9:30 .. 10:03

    m0, m1, nb = x_of(chain.MEDIAN), x_of(chain.MEDIAN_NEXT), x_of(chain.B101)
    o += fade(d, line(m0, 168, m0, 204, LIME, 4) + txt(m0 + 2, 224, chain.clock(chain.MEDIAN), 14, LIME, "end", True, 600))
    o += fade(d + 0.5, f'<circle cx="{nb:g}" cy="186" r="9" fill="{LW}"/>' + bold(nb, 160, chain.clock(chain.B101), 14, LW, code=True)
              + txt(nb, 144, "new block", 12, MUT))
    o += fade(e, drawn(f"M{m0 + 4:g} 196 L{m1 - 8:g} 196", e, LIME, 3) + f'<path d="M{m1 - 2:g} 196 l-9 -5 v10 z" fill="{LIME}"/>'
              + line(m1, 172, m1, 204, LIME, 4) + txt(m1 - 2, 224, chain.clock(chain.MEDIAN_NEXT), 14, LIME, "start", True, 600))
    o += fade(e + 0.6, txt(180, 248, "with the new block, the middle moves forward", 12, MUT))
    o += g("up", h, rect(60, 258, 240, 34, P, 10, LIME) + bold(180, 280, "time locks use this middle", 14, LW))
    return o


FIG["middle-eleven"] = middle_eleven()


# ---------- card 13: Ethereum slots ----------
def slot_times():
    a = T(13, "cut into slots", 3.0)
    b = T(13, "twelve seconds each", 5.0)
    c = T(13, "start time plus", 9.0)
    d = T(13, "nobody chooses", 13.0)
    e = T(13, "empty slot", 17.0)
    o = fade(a, txt(180, 24, "Ethereum slots", 14, LW))
    slots = [200, 201, chain.MISSED, 203, 204]
    for i, s in enumerate(slots):
        x = 14 + i * 67
        cue = a + 0.3 + i * 0.25
        if s == chain.MISSED:
            o += fade(cue, rect(x, 66, 60, 56, G, 8, CORAL, 2, True) + txt(x + 30, 90, "slot", 12, MUT) + bold(x + 30, 110, s, 14, MUT))
        else:
            o += fade(cue, rect(x, 66, 60, 56, P, 8, LW) + txt(x + 30, 90, "slot", 12, MUT) + bold(x + 30, 110, s, 14, LW))
        if s != chain.MISSED:
            off = chain.OFFSETS[chain.SLOTS.index(s)]
            o += pop(b + i * 0.2, bold(x + 30, 148, f"+{off} s", 14, LIME, code=True))
    o += fade(e, bold(164, 148, "empty", 13, CORAL))
    o += g("up", c, rect(20, 172, 320, 58, P, 10, LIME)
           + bold(180, 194, f"time = genesis + slot × {chain.SLOT_S} s", 16, LIME, code=True)
           + txt(180, 217, "at the time of writing", 12, MUT))
    o += fade(d, bold(180, 258, "Nobody chooses the time.", 15, LW))
    o += caption("Only forward, gaps included.", e + 1.0, LIME, 288)
    return o


FIG["slot-times"] = slot_times()


# ---------- card 14: sorting by time ----------
def sort_trap():
    a = T(14, "In block one hundred", 3.0)
    b = T(14, "pays her one", 5.5)
    c = T(14, "she pays it back", 9.0)
    d = T(14, "Sorted by time", 11.0)
    e = T(14, "reads minus one", 15.0)
    rows = chain.HISTORY

    def row(y, r, col):
        block_no, _, t, amount, who = r
        return (rect(14, y, 332, 40, P, 8, col)
                + bold(24, y + 25, f"{block_no}", 14, LW, "start", True)
                + bold(68, y + 25, chain.clock(t), 14, col if col != LW else MUT, "start", True)
                + txt(128, y + 25, who, 14, LW, "start")
                + bold(336, y + 25, f"{amount:+d}".replace("-", "−"), 17, col if col != LW else LIME, "end", True))

    o = txt(14, 24, "explorer history", 13, MUT, "start")
    o += txt(24, 46, "block", 12, MUT, "start") + txt(68, 46, "time", 12, MUT, "start")
    y0, y1 = 56, 104
    r100, r101 = rows
    # chain order first, then the sort swaps them
    o += fade(a, move(d + 0.3, 0, y0 - y1, row(y1, r100, LW)))
    o += fade(c, move(d + 0.3, 0, y1 - y0, row(y0, r101, CORAL)))
    o += out(d, fade(a, txt(336, 24, "in chain order", 13, LIME, "end")))
    o += fade(d + 0.4, txt(336, 24, "sorted by time", 13, CORAL, "end"))
    o += fade(d + 0.6, rect(14, 168, 332, 60, P, 10, MID) + txt(30, 192, "balance after each row", 13, MUT, "start"))
    by_time = chain.running(chain.BY_TIME)
    o += pop(d + 1.0, bold(90, 219, f"{by_time[0]}".replace("-", "−"), 22, CORAL, "start", True))
    o += fade(e, txt(150, 217, "then", 13, MUT) + bold(200, 219, f"{by_time[1]}", 22, LW, "start", True))
    o += fade(e, bold(180, 258, "Money spent before it arrived.", 15, CORAL))
    o += caption("Timestamps are not the order.", e + 0.5, LIME, 287)
    return o


FIG["sort-trap"] = sort_trap()


# ---------- card 15: order by position ----------
def by_position():
    a = T(15, "by block number", 3.0)
    b = T(15, "place inside the block", 5.0)
    c = T(15, "keeps the write", 10.0)
    d = T(15, "eight coins stay", 12.0)
    e = T(15, "replace a recent", 14.0)
    s1, s2 = lww.FIRST, lww.SECOND

    def card(x, w, who, col):
        n, i = w.pos
        return (rect(x, 30, 140, 108, P, 10, col) + bold(x + 70, 54, f"{who}: {w.balance} coins", 15, LW)
                + txt(x + 70, 80, "block", 12, MUT) + bold(x + 70, 100, n, 22, col if col != LW else LW, code=True)
                + txt(x + 70, 124, f"place {i}", 13, MUT))

    o = fade(0.4, card(20, s1, "S1", LW) + card(200, s2, "S2", LW))
    o += fade(a, rect(62, 82, 56, 24, "none", 6, LIME, 2) + rect(242, 82, 56, 24, "none", 6, LIME, 2))
    o += fade(a + 0.3, bold(180, 98, "<", 24, LIME, code=True))
    o += fade(b, rect(52, 108, 76, 22, "none", 6, LIME, 2) + rect(232, 108, 76, 22, "none", 6, LIME, 2))
    o += fade(c, line(270, 138, 270, 160, LIME, 3) + f'<path d="M270 168 l-6 -10 h12 z" fill="{LIME}"/>')
    o += g("up", d, rect(60, 172, 240, 54, P, 10, LIME) + bold(180, 194, "database keeps", 14, MUT) + bold(180, 217, f"{s2.balance} coins", 19, LIME))
    o += fade(e, txt(180, 252, "until final, a reorg can still swap it", 13, MUT))
    o += caption("Order by position, not by a clock.", d + 1.0, LIME, 284)
    return o


FIG["by-position"] = by_position()


# ---------- card 16: commit wait ----------
def commit_wait():
    a = T(16, "answers with a range", 5.0)
    b = T(16, "stamps a write", 11.0)
    c = T(16, "waits until", 13.0)
    d = T(16, "surely passed", 15.0)
    e = T(16, "before showing it", 18.0)
    eps = truetime.EPS_MS
    X0, XE = 100, 300          # earliest, latest ends of the range, pixels for 2 eps

    o = txt(180, 22, "TrueTime: now is somewhere in here", 13, MUT)
    o += fade(a, rect(X0, 40, XE - X0, 42, P, 8, LIME) + bold(X0 + 8, 66, "earliest", 13, LIME, "start")
              + bold(XE - 8, 66, "latest", 13, LIME, "end") + txt(200, 66, f"±{eps:g} ms", 13, LW, code=True))
    o += line(30, 130, 340, 130, MID, 4) + txt(30, 154, "time", 12, MUT, "start")
    o += pop(b, f'<circle cx="{XE}" cy="130" r="10" fill="{LIME}"/>' + bold(XE, 112, "stamp s", 14, LIME))
    # earliest moves from X0 to XE
    o += fade(c, move(c + 0.2, X0 - XE, 0, line(XE, 122, XE, 150, CORAL, 4)))
    o += fade(c, txt(200, 172, "earliest must pass s", 13, CORAL))
    o += fade(d, bold(200, 196, "commit wait ≈ 2 × error", 14, LW))
    o += g("up", d + 0.4, rect(40, 212, 280, 36, P, 10, LIME) + bold(180, 235, "only now show the write", 14, LIME))
    o += fade(e, txt(180, 270, "a later write always gets a later stamp", 13, MUT))
    o += caption(f"toy: ±{eps:g} ms error, {truetime.WAIT_MS} ms wait", d + 1.0, LIME, 292)
    return o


FIG["commit-wait"] = commit_wait()


# ---------- write ----------
def pascal(n):
    return "".join(p.capitalize() for p in n.split("-"))


os.makedirs(OUT, exist_ok=True)
for name, body in FIG.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, pascal(name) + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(FIG), "figures written")
