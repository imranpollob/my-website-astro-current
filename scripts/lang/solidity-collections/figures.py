"""Generate the solidity-collections short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-collections/figures.py src/components/shorts/figures/solidity-collections
Code and compiler errors shown on the cards are read from the checked files next to this one (the lines
between the [name] and [end] comments, and fail/length.err). Every value on a card is asserted in
test/Collections.t.sol. Animation timings come from the narration's word timings in
public/shorts/solidity-collections/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-collections"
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


# ---------- snippets ----------
def snippet(path, tag):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def pick(lines, *starts):
    """Lines of a checked snippet, from the first one that starts with each string (in order)."""
    return [next(l for l in lines if l.strip().startswith(s)) for s in starts]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner appears at t_show offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def pill(x, y, w, h, s, fill=LW, ink=G, fs=14, stroke=None, dash=False, code=True):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def caption(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def swap(x, y, items, fs=18, anchor="middle"):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        el = g("fade", t, bold(x, y, v, fs, col, anchor, True))
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.1, el)
        parts.append(el)
    return "".join(parts)


def arrow(x1, y1, x2, y2, d, color=LW, w=3):
    a = math.atan2(y2 - y1, x2 - x1)
    h = "".join(f" M{x2:g} {y2:g} L{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f}" for s in (0.5, -0.5))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}{h}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


KWS = r"\b(?:function|external|internal|public|view|returns|return|mapping|struct|delete|for|if)\b"


def code_window(lines, y0=6, lh=20, fs=13, hls=(), d0=0.2, bad=()):
    """lines: source lines. hls: (line indexes, time in, time out or None, colour)."""
    h = len(lines) * lh + 30
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    top = y0 + 40
    for idxs, t_in, t_out, col in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, top + a * lh - 14.5, 332, (b - a + 1) * lh - 1, col, 4)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        lead = len(line) - len(line.lstrip(" "))
        assert 22 + (lead + len(line.strip())) * fs * 0.6 < 352, line
        parts = []
        for tok in re.split(f"({KWS})", line.strip()):
            if not tok:
                continue
            col = CORAL if i in bad else LIME if re.fullmatch(KWS, tok) else LW
            if tok.isspace() and parts:
                parts[-1] = (parts[-1][0] + tok, parts[-1][1])
            else:
                parts.append((tok, col))
        spans = "".join(f'<tspan fill="{col}">{esc(tok)}</tspan>' for tok, col in parts)
        out.append(f'<text class="fade code" xml:space="preserve" style="--d:{d0 + 0.07 * i:.2f}s" x="{22 + lead * fs * 0.6:g}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)


def locker(x, y, w, h, value="0", fill=MID, ink=LW, fs=14):
    return (rect(x, y, w, h, fill, 6) + f'<circle cx="{x + w - 8:g}" cy="{y + 8:g}" r="2.5" fill="{ink}"/>'
            + bold(x + w / 2, y + h / 2 + fs * 0.45, value, fs, ink, code=True))


def box(x, y, w, h, s, fill=LW, ink=G, fs=15):
    return rect(x, y, w, h, fill, 8) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=True)


figs = {}

# ---------- 1. Cover: a wall of lockers, and no list of who is in it ----------
el = []
lit = {(0, 1): "30", (1, 3): "20", (2, 0): "50"}
for r in range(3):
    for c in range(5):
        x, y = 22 + c * 66, 22 + r * 56
        if (r, c) in lit:
            el.append(g("pop", 0.5 + 0.25 * r, locker(x, y, 52, 46, lit[r, c], LIME, G, 17)))
        else:
            el.append(g("fade", 0.1 + 0.03 * (r * 5 + c), locker(x, y, 52, 46)))
el.append(g("up", 1.4, pill(52, 200, 256, 42, "for every key ... ?", P, LW, 16, CORAL)))
el.append(caption("Who is in there?", 1.9, y=280, fs=18))
figs["Cover"] = "".join(el)

# ---------- 2. The puzzle ----------
c = 2
give = snippet("src/Points.sol", "give")
t_map, t_alice, t_bob, t_carol, t_total, t_where = (
    T(c, "keeps points", 0.8), T(c, "Alice", 5.0), T(c, "Bob", 5.6), T(c, "Carol", 6.2),
    T(c, "the total", 8.5), T(c, "Where do", 10.0))
el = [code_window(give, y0=4, lh=18, hls=[([0, 1], t_map, t_alice, MID), ([6], t_alice, t_total, MID)])]
for k, (who, v, t) in enumerate((("Alice", "30", t_alice), ("Bob", "20", t_bob), ("Carol", "50", t_carol))):
    x = 34 + k * 112
    el.append(g("fade", 0.3, locker(x, 184, 68, 44, "0")))
    el.append(g("pop", t + 0.2, locker(x, 184, 68, 44, v, LIME, G, 17)))
    el.append(g("fade", t, txt(x + 34, 246, who, 14, LW)))
el.append(g("up", t_total, pill(76, 256, 208, 36, "total = ?", P, LW, 17, LIME)))
el.append(g("pop", t_where, bold(318, 282, "?", 30, CORAL)))
figs["Puzzle"] = "".join(el)

# ---------- 4. Every key already has an answer ----------
c = 4
t_wall, t_zero, t_write, t_stranger, t_never, t_set = (
    T(c, "every possible", 2.0), T(c, "all holding", 3.5), T(c, "Writing changes", 5.0),
    T(c, "a stranger", 7.0), T(c, "never set", 9.5), T(c, "set to zero", 10.5))
el = [g("fade", 0.2, txt(180, 18, "one locker for every address", 13, MUT))]
for r in range(3):
    for k in range(6):
        x, y = 14 + k * 56, 28 + r * 48
        el.append(g("pop", t_wall + 0.04 * (r * 6 + k), locker(x, y, 48, 40)))
el.append(g("pop", t_write + 0.4, locker(70, 76, 48, 40, "30", LIME, G, 15)))
el.append(g("fade", t_write + 0.4, bold(94, 190, "written: alice", 13, LIME)))
el.append(g("fade", t_stranger, rect(236, 74, 52, 44, "none", 8, CORAL, 3)))
el.append(g("fade", t_stranger + 0.2, bold(262, 190, "stranger: 0", 13, CORAL)))
el.append(g("up", t_never, pill(16, 208, 148, 36, "never set", P, LW, 14, MUT, True, False)))
el.append(g("up", t_set, pill(196, 208, 148, 36, "set to 0", P, LW, 14, MUT, False, False)))
el.append(g("fade", t_set + 0.4, arrow(90, 248, 164, 272, t_set + 0.4, MUT, 2) + arrow(270, 248, 196, 272, t_set + 0.4, MUT, 2)))
el.append(g("pop", t_set + 0.9, pill(160, 264, 40, 30, "0", LIME, G, 17)))
figs["Lockers"] = "".join(el)

# ---------- 5. The key is hashed, not kept ----------
c = 5
t_every, t_nothing, t_give, t_hash, t_where, t_value, t_key = (
    T(c, "every address", 0.8), T(c, "Nothing is", 2.5), T(c, "give a key", 4.0), T(c, "scrambled into", 5.5),
    T(c, "where to look", 7.5), T(c, "value is saved", 9.0), T(c, "key itself", 10.5))
el = [g("fade", 0.2, bold(180, 20, "points[alice] = 30", 15, LW, code=True))]
el.append(g("up", t_give, pill(10, 84, 78, 38, "alice", LW)))
el.append(arrow(92, 103, 116, 103, t_hash, LW, 2.5))
el.append(g("up", 0.3, rect(120, 66, 108, 74, P, 14, LIME, 3) + bold(174, 100, "hash", 17, LIME) + txt(174, 122, "scramble", 13, MUT)))
el.append(g("pop", t_hash + 0.4, rect(126, 72, 96, 62, "none", 10, LW, 2)))
el.append(arrow(232, 103, 262, 103, t_where, LW, 2.5))
el.append(g("fade", t_where, txt(247, 90, "spot", 13, MUT)))
for r in range(3):
    for k in range(2):
        x, y = 268 + k * 42, 40 + r * 44
        el.append(g("fade", t_every + 0.05 * (r * 2 + k), rect(x, y, 36, 36, MID, 6)))
el.append(g("fade", t_where + 0.3, rect(268, 84, 36, 36, "none", 6, LIME, 3)))
el.append(move(t_value, t_value + 0.1, -130, 0, box(268, 84, 36, 36, "30", LIME, G, 15)))
el.append(g("fade", t_nothing, txt(311, 188, "none built yet", 13, MUT)))
el.append(g("up", t_value + 0.5, rect(10, 204, 164, 68, P, 12, LIME, 2) + bold(92, 228, "✓ saved", 14, LIME)
            + bold(92, 254, "value 30", 16, LW, code=True)))
el.append(g("up", t_key, rect(186, 204, 164, 68, P, 12, CORAL, 2) + bold(268, 228, "✗ not saved", 14, CORAL)
            + bold(268, 254, "key alice", 16, LW, code=True)))
el.append(g("fade", t_key + 0.3, rect(10, 84, 78, 38, G, 8, CORAL, 2, True) + txt(49, 108, "gone", 13, CORAL)))
figs["HashedKey"] = "".join(el)

# ---------- 6. No length ----------
c = 6
bad_lines = snippet("fail/length.sol", "bad")
err = open(os.path.join(HERE, "fail", "length.err")).read().strip()
err_rows = ['Member "length" not found or not', "visible after argument-dependent",
            "lookup in", "mapping(address => uint256)."]
assert " ".join(err_rows) == err, "compiler error changed"
t_len = T(c, "no length", 2.0)
t_no, t_count, t_walk, t_ask, t_refuse = (
    T(c, "no list", 0.3), T(c, "nothing to count", 3.0), T(c, "no end", 4.2), T(c, "Ask for", 6.0), T(c, "compiler refuses", 7.5))
el = []
for k in range(5):
    x = 14 + k * 58
    el.append(g("fade", 0.15 * k, locker(x, 14, 48, 44)))
el.append(g("fade", 0.9, "".join(rect(x, 14, w, 44, MID, 6) for x, w in ((306, 22), (334, 8)))
            + bold(346, 44, "…", 20, MUT)))
# a pointer that keeps stepping to the right
pt = f'<path d="M328 66 l-10 16 h20 Z" fill="{LIME}"/>'
step = max(0.4, (t_ask - t_walk) / 6)
for k in range(5):
    pt = g("move", t_walk + step * (4 - k), pt, ";--dx:-58px;--dy:0px")
el.append(g("fade", t_count, pt))
el.append(g("fade", t_len, txt(180, 104, "length = ?", 14, LW, code=True)))
el.append(during(t_no, t_ask - 0.4, rect(60, 134, 240, 52, "none", 10, CORAL, 2, True) + bold(180, 165, "list of keys: none", 15, CORAL)))
el.append(g("pop", t_walk + 0.6, bold(322, 104, "no end", 14, CORAL)))
el.append(g("up", t_ask, rect(8, 118, 344, 44, P, 10, MID) + bold(22, 146, bad_lines[0].strip(), 15, CORAL, "start", True)))
body = rect(8, 172, 344, 112, P, 10, CORAL) + bold(22, 196, "✗ Error", 14, CORAL, "start")
for i, row in enumerate(err_rows):
    body += txt(22, 218 + i * 19, row, 13, LW, "start", True)
el.append(g("up", t_refuse, body))
figs["NoLength"] = "".join(el)

# ---------- 7. Keep a list of keys ----------
c = 7
lst = snippet("src/Roster.sol", "list")
shown = pick(lst, "address[] public players", "mapping(address => bool) joined", "if (!joined[who])",
             "joined[who] = true", "players.push(who)") + ["    }", "    points[who] += n;"]
shown = [l.strip() if i < 2 else l[4:] for i, l in enumerate(shown)]
assert [l.strip() for l in shown if l.strip() != "}"] == [l.strip() for l in pick(
    lst, "address[] public players", "mapping(address => bool) joined", "if (!joined[who])",
    "joined[who] = true", "players.push(who)", "points[who] += n")]
t_array, t_order, t_second, t_twice, t_answers, t_walk = (
    T(c, "An array", 1.5), T(c, "in order", 3.5), T(c, "second mapping", 5.0), T(c, "listed twice", 7.0),
    T(c, "answers questions", 9.0), T(c, "be walked", 10.5))
el = [code_window(shown[:2] + [""] + shown[2:], y0=4, lh=16, hls=[([0], t_array, t_second, MID), ([1], t_second, t_twice, MID),
                                           ([3, 4, 5, 6], t_twice, t_answers, MID), ([7], t_answers, None, MID)])]
el.append(g("fade", 0.3, bold(8, 196, "points", 13, MUT, "start") + bold(8, 256, "players", 13, LIME, "start")))
for k, (who, v) in enumerate((("alice", "30"), ("bob", "20"), ("carol", "50"))):
    x = 80 + k * 92
    t = t_array + 0.3 + 0.7 * k
    el.append(g("pop", t, locker(x, 170, 80, 40, v)))
    el.append(move(t + 0.2, t + 0.3, 0, -44, box(x, 236, 80, 32, who, LW, G, 14)))
    el.append(g("fade", t + 0.6, txt(x + 40, 286, str(k), 13, MUT, code=True)))
el.append(g("pop", t_answers, rect(74, 164, 276, 52, "none", 10, LW, 2.5)))
el.append(g("pop", t_walk, rect(74, 231, 276, 42, "none", 10, LIME, 3)))
figs["KeyList"] = "".join(el)

# ---------- 8. Walk the list ----------
c = 8
total = snippet("src/Roster.sol", "total")
t_start, t_read, t_alice, t_bob, t_carol, t_done = (
    T(c, "Start with", 0.3), T(c, "Read the", 2.0), T(c, "Alice is", 5.0), T(c, "Next is", 7.0),
    T(c, "Last is", 9.0), T(c, "The sum", 11.0))
el = [code_window(total, y0=4, lh=18, hls=[([1], t_start, t_read, MID), ([3], t_read, t_alice, MID),
                                           ([4, 5, 6], t_alice, t_done, MID), ([1], t_done, None, MID)])]
for k, (who, v) in enumerate((("alice", "30"), ("bob", "20"), ("carol", "50"))):
    x = 14 + k * 76
    el.append(g("fade", 0.3, box(x, 190, 68, 30, who, LW, G, 14) + locker(x, 224, 68, 32, v)))
    el.append(g("fade", 0.3, txt(x + 34, 272, "i = " + str(k), 13, MUT, code=True)))
for k, (ta, tb) in enumerate(((t_alice, t_bob), (t_bob, t_carol), (t_carol, t_done))):
    x = 14 + k * 76
    el.append(during(ta, tb, rect(x - 4, 186, 76, 74, "none", 10, LIME, 3)))
    el.append(g("pop", ta + 0.3, locker(x, 224, 68, 32, ("30", "20", "50")[k], LIME, G)))
el.append(g("fade", 0.3, rect(250, 186, 102, 92, P, 12, LIME, 2) + bold(301, 210, "sum", 14, MUT)))
el.append(swap(301, 252, [("0", 0.3, LW), ("30", t_alice + 0.9, LW), ("50", t_bob + 0.9, LW), ("100", t_carol + 0.9, LIME)], fs=28))
el.append(g("fade", t_read + 0.4, bold(122, 292, "len = 3", 14, LIME, code=True)))
figs["Walk"] = "".join(el)

# ---------- 9. Listed twice ----------
c = 9
sloppy = snippet("src/SloppyRoster.sol", "sloppy")
t_skip, t_ten, t_more, t_twenty, t_list, t_total = (
    T(c, "skips the", 0.6), T(c, "gets ten", 2.5), T(c, "ten more", 4.0), T(c, "says twenty", 5.5),
    T(c, "holds Alice", 8.0), T(c, "total says", 10.0))
el = [code_window(sloppy, y0=4, lh=19, hls=[([3], t_skip, None, MID)], bad=(3,))]
el.append(g("fade", t_skip, bold(346, 112, "no check", 13, CORAL, "end")))
el.append(g("fade", 0.3, bold(8, 178, "points of alice", 13, MUT, "start") + bold(8, 222, "players", 13, MUT, "start")))
el.append(swap(176, 180, [("0", 0.3, LW), ("10", t_ten + 0.5, LW), ("20", t_more + 0.5, LIME)], fs=22))
el.append(g("pop", t_twenty, bold(238, 180, "✓ right", 14, LIME)))
el.append(move(t_ten + 0.2, t_ten + 0.3, 60, 0, box(96, 204, 90, 30, "alice", LW, G, 14)))
el.append(move(t_more + 0.2, t_more + 0.3, 60, 0, box(192, 204, 90, 30, "alice", LW, G, 14)))
el.append(g("pop", t_list, rect(90, 199, 198, 40, "none", 10, CORAL, 3) + bold(320, 224, "× 2", 16, CORAL, code=True)))
el.append(g("up", t_total, rect(8, 250, 344, 42, P, 10, CORAL, 2) + bold(180, 277, "total = 20 + 20 = 40", 16, CORAL, code=True)))
figs["Twice"] = "".join(el)

# ---------- 10. Arrays ----------
c = 10
arr = snippet("src/Scores.sol", "arrays")
t_fixed, t_dyn, t_push, t_pop, t_len = (
    T(c, "fixed array", 0.3), T(c, "dynamic array", 3.0), T(c, "Push adds", 5.0), T(c, "Pop removes", 7.0),
    T(c, "length counts", 9.0))
el = [code_window(arr, y0=4, lh=17, hls=[([0], t_fixed, t_dyn, MID), ([1], t_dyn, t_push, MID),
                                         ([4, 5], t_push, t_pop, MID), ([6], t_pop, t_len, MID)])]
el.append(g("fade", t_fixed, bold(64, 196, "fixed: 3", 13, MUT)
            + "".join(box(12 + k * 36, 206, 32, 32, "0", MID, LW, 14) for k in range(3))))
el.append(g("fade", t_dyn, bold(240, 196, "dynamic", 13, LIME) + rect(136, 204, 216, 36, "none", 10, LIME, 2, True)))
el.append(move(t_push + 0.1, t_push + 0.2, 60, 0, box(142, 208, 56, 28, "10", LW)))
el.append(during(t_push + 0.8, t_pop + 1.3, move(t_push + 0.8, t_push + 0.9, 60, 0, box(204, 208, 56, 28, "20", LW))))
el.append(during(t_pop + 0.2, t_pop + 1.3, rect(200, 204, 64, 36, "none", 8, CORAL, 3)))
el.append(g("fade", t_push, bold(180, 258, "push", 14, LIME, code=True)))
el.append(g("fade", t_pop, bold(234, 258, "pop", 14, CORAL, code=True)))
el.append(g("fade", t_dyn, bold(136, 282, "scores.length", 14, MUT, "start", True)))
el.append(swap(268, 283, [("0", t_dyn, LW), ("1", t_push + 0.5, LW), ("2", t_push + 1.3, LW), ("1", t_pop + 1.4, LIME)], fs=20))
el.append(g("pop", t_len, rect(128, 264, 162, 26, "none", 8, LIME, 2.5)))
figs["Arrays"] = "".join(el)


def four(y, x0=20, w=68, gap=14):
    return [x0 + k * (w + gap) for k in range(4)]


# ---------- 11. Delete leaves a hole ----------
c = 11
er = snippet("src/Scores.sol", "erase")
t_del, t_zero, t_len, t_count, t_avg, t_real = (
    T(c, "Delete on", 0.3), T(c, "zero value", 3.0), T(c, "length stays", 5.0), T(c, "still counted", 6.5),
    T(c, "average now", 8.0), T(c, "three real", 11.0))
el = [code_window(er, y0=4, lh=20, hls=[([1], t_del, None, MID)])]
el.append(g("fade", t_del, bold(342, 23, "erase(1)", 13, LIME, "end", True)))
for k, (x, v) in enumerate(zip(four(120), ("10", "20", "30", "40"))):
    el.append(g("fade", 0.2, txt(x + 34, 118, str(k), 13, MUT, code=True)))
    if k == 1:
        el.append(g("out", t_zero, box(x, 124, 68, 40, v)))
        el.append(g("pop", t_zero + 0.1, box(x, 124, 68, 40, "0", CORAL, INK, 17)))
    else:
        el.append(g("fade", 0.2, box(x, 124, 68, 40, v)))
el.append(swap(180, 190, [("length 4", t_del, LW), ("length still 4", t_len, CORAL)], fs=15))
el.append(g("pop", t_count, rect(98, 118, 76, 52, "none", 10, LW, 2.5)))
el.append(g("up", t_avg - 0.4, rect(8, 204, 344, 44, P, 10, MID)
            + txt(20, 232, "average", 13, MUT, "start")))
el.append(swap(214, 232, [("100 ÷ 4 = 25", t_avg - 0.4, LW), ("80 ÷ 4 = 20", t_avg + 0.3, CORAL)], fs=17))
el.append(g("up", t_real, rect(8, 254, 344, 40, P, 10, LIME, 2) + txt(20, 280, "real scores", 13, MUT, "start")
            + bold(214, 280, "80 ÷ 3 = 26", 17, LIME, code=True)))
figs["Hole"] = "".join(el)

# ---------- 12. Swap and pop, line by line ----------
c = 12
rm = snippet("src/Scores.sol", "remove")
t_two, t_first, t_copy, t_pop, t_short, t_order = (
    T(c, "take two", 1.0), T(c, "First", 3.0), T(c, "copy the last", 3.5), T(c, "Then pop", 6.0),
    T(c, "one shorter", 8.0), T(c, "order has", 10.5))
el = [code_window(rm, y0=4, lh=19, hls=[([1], t_two, t_first, MID), ([2], t_first, t_pop, MID), ([3], t_pop, t_short, MID)])]
el.append(g("fade", t_two, bold(342, 23, "remove(1)", 13, LIME, "end", True)))
xs = four(170)
for k, x in enumerate(xs):
    el.append(g("fade", 0.2, txt(x + 34, 164, str(k), 13, MUT, code=True)))
el.append(g("fade", 0.2, box(xs[0], 170, 68, 40, "10") + box(xs[2], 170, 68, 40, "30")))
el.append(g("out", t_copy + 1.3, box(xs[1], 170, 68, 40, "20")))
el.append(during(t_two, t_copy + 1.3, rect(xs[1] - 4, 166, 76, 48, "none", 10, CORAL, 3)))
el.append(g("fade", 0.2, g("out", t_pop + 0.5, box(xs[3], 170, 68, 40, "40"))))
el.append(during(t_first, t_pop, bold(xs[3] + 34, 232, "last", 14, LIME)))
# the copy of 40 travels from the end into the gap
el.append(move(t_copy + 0.3, t_copy + 0.5, xs[3] - xs[1], 0, box(xs[1], 170, 68, 40, "40", LIME)))
el.append(g("fade", t_pop + 0.5, rect(xs[3], 170, 68, 40, "none", 8, MID, 2, True)))
el.append(g("pop", t_pop + 0.5, bold(xs[3] + 34, 232, "popped", 14, CORAL)))
el.append(swap(120, 260, [("length 4", 0.2, LW), ("length 3", t_pop + 0.8, LIME)], fs=16))
el.append(g("pop", t_short + 0.2, bold(262, 260, "no gap ✓", 15, LIME)))
el.append(g("fade", t_order, bold(180, 290, "10, 20, 30, 40 became 10, 40, 30", 14, CORAL, code=True)))
figs["SwapPop"] = "".join(el)

# ---------- 13. Structs ----------
c = 13
st = snippet("src/Club.sol", "struct")
t_bundle, t_player, t_table, t_blank, t_flag, t_zero = (
    T(c, "bundles related", 0.5), T(c, "a player", 3.5), T(c, "like a table", 5.0), T(c, "blank record", 7.5),
    T(c, "flag tells", 9.0), T(c, "with zero", 10.5))
el = [code_window(st, y0=4, lh=17, hls=[([0, 1, 2, 3], t_bundle, t_table, MID), ([5], t_table, None, MID)])]
el.append(g("fade", t_bundle + 0.3, bold(60, 156, "key", 13, MUT) + bold(174, 156, "points", 13, MUT) + bold(284, 156, "joined", 13, MUT)))
for k, (who, pts, joined, t, col) in enumerate((("alice", "30", "true", t_player, LW),
                                                ("bob", "0", "true", t_table, LW),
                                                ("carol", "0", "false", t_blank, CORAL))):
    y = 164 + k * 36
    el.append(g("up", t, rect(8, y, 344, 30, P, 8, col if k == 2 else MID)
                + bold(60, y + 20, who, 14, LW, code=True) + bold(174, y + 20, pts, 14, LW, code=True)
                + bold(284, y + 20, joined, 14, LIME if joined == "true" else CORAL, code=True)))
el.append(g("pop", t_flag + 0.6, rect(250, 198, 68, 66, "none", 10, LIME, 3)))
el.append(g("fade", t_blank + 0.4, txt(60, 284, "never written", 13, CORAL)))
el.append(g("fade", t_zero, txt(246, 284, "bob joined with 0", 13, LIME)))
figs["Records"] = "".join(el)

# ---------- 14. Nested mappings ----------
c = 14
nest = snippet("src/Allowances.sol", "nested")
shown = pick(nest, "mapping(address owner", "mapping(address spender", "public allowed", "function approve",
             "uint256 n)", "{", "allowed[msg.sender]", "}")
t_value, t_owner, t_spender, t_number, t_ab, t_ba, t_allow = (
    T(c, "another mapping", 1.5), T(c, "owner first", 3.5), T(c, "then the", 4.5), T(c, "The number", 5.5),
    T(c, "Alice allowing", 8.0), T(c, "not Bob", 9.5), T(c, "allowance", 11.5))
el = [code_window(shown, y0=4, lh=16, hls=[([1], t_value, t_owner, MID), ([0], t_owner, t_spender, MID),
                                           ([1], t_spender, t_number, MID), ([6], t_number, None, MID)])]
names = ("alice", "bob", "carol")
CX = [118, 196, 274]
el.append(g("fade", 0.3, txt(CX[1] + 36, 182, "spender →", 13, MUT) + txt(40, 182, "owner ↓", 13, MUT)))
for k, n in enumerate(names):
    el.append(g("fade", 0.4, bold(CX[k] + 36, 198, n, 14, LW, code=True)))
for r, n in enumerate(names[:2]):
    y = 206 + r * 36
    el.append(g("fade", 0.4, bold(40, y + 21, n, 14, LW, code=True)))
    for k in range(3):
        el.append(g("fade", 0.5 + 0.05 * k, box(CX[k], y, 72, 30, "0", MID, LW, 14)))
el.append(during(t_owner, t_number, rect(8, 204, 342, 34, "none", 8, LIME, 2.5)))
el.append(during(t_spender, t_number, rect(CX[1] - 4, 202, 80, 74, "none", 8, LIME, 2.5)))
el.append(g("pop", t_ab, box(CX[1], 206, 72, 30, "50", LIME, G, 15)))
el.append(g("pop", t_ba + 0.3, rect(CX[0] - 3, 239, 78, 36, "none", 8, CORAL, 3)))
el.append(g("fade", t_ab + 0.3, bold(180, 292, "alice lets bob spend 50", 14, LIME)))
figs["Nested"] = "".join(el)

# ---------- 15. A list that grows too long ----------
c = 15
t_grow, t_cost, t_fit, t_gas = (T(c, "grow the list", 0.8), T(c, "more gas", 2.5), T(c, "no longer fits", 4.5), T(c, "short on gas", 6.0))
el = [g("fade", 0.2, bold(8, 26, "the list", 14, MUT, "start"))]
n = 24
span = max(1.5, t_fit - t_grow)
for i in range(n):
    x, y = 10 + (i % 8) * 43, 40 + (i // 8) * 34
    el.append(g("pop", (0.2 + 0.1 * i) if i < 3 else t_grow + span * (i - 3) / (n - 3), box(x, y, 38, 28, "+", LW, G, 16)))
el.append(g("fade", t_cost, bold(8, 168, "gas the loop needs", 14, LW, "start")))
el.append(g("fade", 0.2, rect(8, 178, 344, 34, P, 8, MID)))
el.append(g("grow", t_cost, rect(12, 182, 240, 26, LIME, 6)))
el.append(g("grow", t_fit - 0.5, rect(252, 182, 96, 26, CORAL, 6)))
el.append(g("fade", t_cost, f'<path d="M252 160 V220" stroke="{LW}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + bold(252, 236, "most one call can use", 13, LW)))
el.append(g("pop", t_fit, pill(60, 250, 240, 38, "✗ the loop runs out of gas", CORAL, INK, 15)))
figs["TooLong"] = "".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*\sclass="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
