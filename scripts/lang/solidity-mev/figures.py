"""Generate the solidity-mev short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-mev/figures.py src/components/shorts/figures/solidity-mev
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [tag] and [end] comments). Numbers, errors and the coin trail come from cmd/*.out, which
scripts/lang/check.py compares with real runs. Animation timings come from the narration's word
timings in public/shorts/solidity-mev/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-mev"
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


# ---------- checked sources ----------
def read(path):
    return open(os.path.join(HERE, path)).read()


def snippet(path, tag):
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    out = [l[cut:] for l in part]
    assert all(len(l) <= 40 for l in out), (path, out)
    return out


def real(path, line_):
    """A line that the checker found in the real output."""
    assert line_ in read(path).split("\n"), (path, line_)
    return line_


for _l in ["you alone get 200", "buy with 60 gets 54", "bot buys, gets 200", "you get only 100", "bot sells, gets 480",
           "bot gets back 300", "small bot puts in 15, gets back 31", "you still get 192"]:
    real("cmd/sandwich.out", _l)
REV = {n: real("cmd/reverts.out", f"\u2190 [Revert] {n}").split("] ")[1]
       for n in ("TooLate()", "TooLittle(100, 190)", "Expired()", "Wrong()")}
real("cmd/coin.out", "blocks tried: 20, bot wins 10")
TRAIL = next(l for l in read("cmd/coin.out").split("\n") if l.startswith("trail ")).split()[1]  # checked against the run
assert TRAIL.count("W") == 10 and len(TRAIL) == 20
assert 'keccak256("tulip")' in read("test/Puzzle.t.sol")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]


def arrow(path, head, d, color=LW, w=2.5):
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def envelope(x, y, w, h, color=LW, ink=G, label="", fs=13):
    body = rect(x, y, w, h, color, 6)
    body += f'<path d="M{x + 3:g} {y + 3:g} L{x + w / 2:g} {y + h * 0.36:g} L{x + w - 3:g} {y + 3:g}" fill="none" stroke="{ink}" stroke-width="1.6" opacity=".55"/>'
    if label:
        body += txt(x + w / 2, y + h - 8, label, fs, ink, code=True, weight=600)
    return body


def eye(x, y, color=CORAL):
    return (f'<path d="M{x - 15:g} {y:g} Q{x:g} {y - 14:g} {x + 15:g} {y:g} Q{x:g} {y + 14:g} {x - 15:g} {y:g} Z" fill="{P}" stroke="{color}" stroke-width="2.2"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{color}"/>')


def glass(x, y, w, h):
    """A room with glass walls."""
    shine = "".join(f'<path d="M{x + a:g} {y + 10:g} l-14 28" stroke="{LW}" stroke-width="3" opacity=".25" stroke-linecap="round"/>' for a in (w - 22, w - 10))
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="14" fill="{MID}" fill-opacity=".45" stroke="{LW}" stroke-width="2.5"/>' + shine


KEYWORDS = ("function", "external", "if", "revert", "return", "returns", "bool", "bytes32", "calldata", "string", "uint")
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//.*$|\b(?:' + "|".join(KEYWORDS) + r')\b|\w+|\s+|.')


def colour_line(line_):
    parts = []
    for tok in TOKEN.findall(line_):
        if tok[0] == '"' or tok.startswith("//"):
            col = MUT
        elif tok in KEYWORDS:
            col = LIME
        else:
            col = LW
        if parts and tok.isspace():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code(lines, y0=4, lh=18, fs=13, d0=0.15, marks=()):
    """A code window. marks: (line index, t_in, t_out or None) highlight bars."""
    h = len(lines) * lh + 14
    out = [rect(8, y0, 344, h, P, 12, MID)]
    base = y0 + 20
    for i, t_in, t_out in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 13, 332, lh, MID, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    for i, l in enumerate(lines):
        indent = len(l) - len(l.lstrip())
        out.append(g("fade", d0 + 0.07 * i, f'<text class="code" x="{20 + 4 * indent:g}" y="{base + i * lh:g}" font-size="{fs}" fill="{LW}">{colour_line(l.strip())}</text>'))
    return "\n".join(out)


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    g("fade", 0.1, glass(52, 40, 256, 112)),
    g("fade", 0.1, txt(180, 62, "mempool", 14, LW, weight=600)),
    g("up", 0.4, envelope(116, 78, 128, 58, LW, G, "your swap", 14)),
    g("pop", 0.9, eye(24, 74)), g("pop", 1.1, eye(336, 96)), g("pop", 1.3, eye(26, 140)),
    g("fade", 1.5, rect(40, 182, 280, 74, P, 12, MID) + txt(52, 200, "next block", 13, MUT, "start")),
    g("drop", 1.8, g("fade", 1.8, pill(52, 208, 122, 36, "1st: bot", CORAL, CORAL, INK, 14))),
    g("drop", 2.1, g("fade", 2.1, pill(186, 208, 122, 36, "2nd: you", LW, LW, G, 14))),
    cap("Someone saw it first.", 2.4),
)

# ---------- 2 the hook ----------
t_send, t_exp, t_ok, t_only, t_who = (T(2, "You trade", 0.6), T(2, "expect two", 2.2), T(2, "swap succeeds", 4.2),
                                      T(2, "only one hundred", 6.6), T(2, "Who took", 8))
figs["SameSwap"] = both(
    g("fade", 0.2, pill(8, 40, 78, 56, "you", P, LW, LW, 15, False)),
    g("fade", 0.2, pill(274, 40, 78, 56, "pool", P, LW, LW, 15, False)),
    arrow("M92 68 H266", (268, 68, "r"), t_send, MID, 3),
    move(t_send, t_send + 0.2, -84, 0, pill(126, 52, 108, 32, "300 of A", LW, LW, G)),
    g("pop", t_ok, pill(116, 108, 128, 30, "\u2713 success", P, LIME, LIME, 14)),
    g("fade", t_exp, txt(92, 168, "expected", 14, MUT) + rect(24, 178, 136, 66, "none", 10, LW, 2, True)
      + txt(92, 219, "200 of B", 18, LW, code=True, weight=600)),
    g("fade", t_only - 0.2, txt(268, 168, "received", 14, CORAL)),
    g("pop", t_only, rect(200, 178, 136, 66, CORAL, 10) + txt(268, 219, "100 of B", 18, INK, code=True, weight=600)),
    g("pop", t_who, txt(180, 222, "?", 34, CORAL, weight=600)),
    cap("Who took the other 100?", t_who, color=CORAL),
)

# ---------- 4 the mempool ----------
t_b, t_pool, t_room, t_any, t_read = (T(4, "broadcast", 1.5), T(4, "mempool", 3.5), T(4, "waiting room", 5),
                                      T(4, "Anyone", 6.5), T(4, "read what", 7.5))
figs["OpenWaiting"] = both(
    g("fade", 0.2, pill(6, 120, 70, 56, "you", P, LW, LW, 15, False)),
    g("fade", 0.3, glass(94, 46, 222, 196)),
    g("fade", t_pool, txt(205, 70, "mempool", 15, LIME, weight=600)),
    g("fade", 0.5, envelope(112, 196, 56, 32, MUT) + envelope(178, 200, 56, 32, MUT) + envelope(244, 192, 56, 32, MUT)),
    arrow("M80 148 H96", (102, 148, "r"), t_b, LIME),
    move(t_b - 0.2, t_b, -130, 26, envelope(134, 84, 142, 66, LW, G)
         + txt(205, 124, "swap 300 of A", 13, G, code=True, weight=600) + txt(205, 142, "from: you", 13, G, code=True)),
    g("pop", t_any, eye(336, 110)), g("pop", t_any + 0.3, eye(336, 184)),
    g("pop", t_any + 0.6, eye(150, 24)), g("pop", t_any + 0.9, eye(262, 24)),
    g("fade", t_read, rect(128, 78, 154, 78, "none", 8, CORAL, 2.5, True) + txt(205, 174, "readable by all", 13, CORAL, weight=600)),
    cap("Glass walls: everyone can look.", t_room + 0.4),
)

# ---------- 5 the builder orders ----------
t_ch, t_out, t_ord, t_tip, t_money, t_mev = (T(5, "chooses", 1.2), T(5, "stay out", 2.6), T(5, "in what order", 3.4),
                                             T(5, "higher tip", 5), T(5, "money", 6.8), T(5, "maximal extractable", 8))


def tipped(x, y, who, tip, color, ink):
    return rect(x, y, 80, 46, color, 8) + txt(x + 40, y + 19, who, 14, ink, weight=600) + txt(x + 40, y + 38, "tip " + tip, 13, ink, code=True)


# waiting row, in order of arrival: you, ann, bot, low. Slots: 1st bot, 2nd ann, 3rd you.
wx = [8, 96, 184, 272]
sx = [36, 140, 244]
figs["BlockOrder"] = both(
    g("fade", 0.1, txt(8, 20, "waiting, in order of arrival", 13, MUT, "start")),
    g("fade", 0.2, txt(180, 114, "the builder picks", 14, LW, weight=600)),
    g("fade", 0.2, rect(24, 134, 312, 92, P, 12, MID)),
    g("fade", 0.3, "".join(txt(x + 40, 154, n, 13, MUT) for x, n in zip(sx, ("1st", "2nd", "3rd")))),
    move(0.4, t_ord, wx[0] - sx[2], 28 - 164, tipped(sx[2], 164, "you", "2", LW, G)),
    move(0.55, t_ord + 0.15, wx[1] - sx[1], 28 - 164, tipped(sx[1], 164, "ann", "5", LW, G)),
    move(0.7, t_ord + 0.3, wx[2] - sx[0], 28 - 164, tipped(sx[0], 164, "bot", "9", CORAL, INK)),
    g("fade", 0.85, tipped(wx[3], 28, "cal", "0", MID, MUT)),
    g("fade", t_out, txt(wx[3] + 40, 94, "left out", 13, CORAL, weight=600)),
    g("pop", t_tip, rect(32, 160, 88, 54, "none", 10, LIME, 2.5) + txt(180, 248, "bigger tip, earlier place", 14, LIME, weight=600)),
    g("fade", t_mev, pill(60, 260, 240, 30, "MEV: value from ordering", P, LIME, LIME, 14, False)),
)

# ---------- 6 front-running ----------
src = snippet("src/Puzzle.sol", "card")
assert src[0].startswith("function claim") and "keccak256" in src[3] and "call" in src[6], src
t_word, t_snd, t_copy, t_tip, t_first, t_late = (T(6, "secret word", 2), T(6, "You send it", 3.5), T(6, "copies it", 5.5),
                                                 T(6, "bigger tip", 6.5), T(6, "runs first", 8), T(6, "too late", 9.5))
figs["CopyFirst"] = both(
    code(src, y0=2, lh=17, marks=[(3, t_word, t_snd), (4, t_word, t_snd), (0, t_snd, t_first), (6, t_first, None), (7, t_first, None), (2, t_late, None)]),
    g("fade", t_snd, pill(8, 180, 168, 30, 'you: claim("tulip")', P, LW, LW)),
    move(t_copy, t_copy + 0.1, -176, 0, pill(184, 180, 168, 30, 'bot: claim("tulip")', P, CORAL, CORAL)),
    g("pop", t_tip, txt(268, 227, "+ bigger tip", 13, CORAL, weight=600)),
    g("up", t_first, g("fade", t_first, rect(8, 234, 344, 26, CORAL, 6) + txt(20, 252, "1st  bot", 13, INK, "start", True, 600)
      + txt(340, 252, "gets 1 ether", 13, INK, "end", True, 600))),
    g("fade", t_late, g("shake", t_late, rect(8, 266, 344, 26, P, 6, CORAL) + txt(20, 284, "2nd  you", 13, LW, "start", True, 600)
      + txt(340, 284, "\u2717 " + REV["TooLate()"], 13, CORAL, "end", True, 600))),
)

# ---------- 7 the pool ----------
t_two, t_mult, t_in, t_big, t_60, t_300 = (T(7, "two tokens", 1), T(7, "multiplied", 3.5), T(7, "So", 6), T(7, "bigger trade", 6.5), T(7, "Sixty", 8), T(7, "three hundred", 9.5))


def tank(x, name):
    return (rect(x, 26, 96, 82, P, 10, LW) + rect(x + 6, 50, 84, 52, MID, 6) + txt(x + 48, 82, "600", 18, LW, code=True, weight=600)
            + txt(x + 48, 18, name, 13, MUT))


figs["FixedProduct"] = both(
    g("fade", 0.4, tank(52, "token A")), g("fade", 0.7, tank(212, "token B")),
    g("pop", t_two, txt(180, 74, "\u00d7", 26, LIME, weight=600)),
    g("fade", t_mult, pill(72, 118, 216, 32, "600 \u00d7 600 = 360,000", P, LIME, LIME, 14)),
    g("fade", t_big, txt(14, 174, "B you get for each A you pay", 13, MUT, "start")),
    g("fade", t_60, txt(14, 196, "pay 60, get 54", 14, LW, "start", True, 600) + txt(346, 196, "0.90", 14, LIME, "end", True, 600)),
    g("grow", t_60 + 0.2, rect(14, 202, 270, 14, LIME, 5)),
    g("fade", t_300, txt(14, 238, "pay 300, get 200", 14, LW, "start", True, 600) + txt(346, 238, "0.67", 14, CORAL, "end", True, 600)),
    g("grow", t_300 + 0.2, rect(14, 244, 201, 14, CORAL, 5)),
    cap("Bigger trade, worse rate.", t_300 + 0.9),
)

# ---------- 8 bot buys ----------
def PX(a):
    return 52 + (a - 400) * 280 / 900


def PY(b):
    return 208 - (b - 250) * 190 / 550


def curve(a0, a1, n=28):
    pts = [(a0 + (a1 - a0) * i / n, 360000 / (a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return "M" + " L".join(f"{PX(a):.1f} {PY(b):.1f}" for a, b in pts)


def dot(a, b, color, r=8):
    return f'<circle cx="{PX(a):.1f}" cy="{PY(b):.1f}" r="{r}" fill="{color}" stroke="{G}" stroke-width="2"/>'


axes = (f'<path d="M40 14 V214 H346" fill="none" stroke="{MID}" stroke-width="2.5"/>' + txt(46, 16, "B in pool", 13, MUT, "start")
        + txt(346, 232, "A in pool", 13, MUT, "end"))
base_curve = f'<path d="{curve(460, 1300)}" fill="none" stroke="{MUT}" stroke-width="2.5" opacity=".75"/>'


def guide(a, b, color):
    return f'<path d="M{PX(a):.1f} {PY(b):.1f} H40" stroke="{color}" stroke-width="1.6" stroke-dasharray="4 5" fill="none"/>'


t_spot, t_buy, t_gets, t_low, t_worse = (T(8, "spots your swap", 1), T(8, "buys first", 2.8), T(8, "gets two hundred", 4.5),
                                         T(8, "low on", 6), T(8, "worse price", 8))
figs["BotBuys"] = both(
    g("fade", 0.1, axes), g("fade", 0.3, base_curve),
    g("fade", 0.6, guide(600, 600, MUT)),
    g("pop", 0.8, dot(600, 600, LW)),
    g("fade", 0.9, txt(PX(600) + 12, PY(600) - 6, "600 / 600", 13, LW, "start", True, 600)),
    drawn(curve(600, 900), t_buy, CORAL, 5),
    move(t_buy, t_buy + 0.15, PX(600) - PX(900), PY(600) - PY(400), dot(900, 400, CORAL)),
    g("fade", t_gets, guide(900, 400, CORAL) + f'<path d="M58 {PY(600) + 3:.1f} V{PY(400) - 4:.1f} m-5 -7 l5 7 l5 -7" fill="none" stroke="{CORAL}" stroke-width="3"/>'
      + txt(66, PY(440) + 5, "bot takes 200", 13, CORAL, "start", weight=600)),
    g("fade", t_low, txt(PX(900) + 8, PY(400) - 20, "900 / 400", 13, CORAL, "start", True, 600)),
    g("pop", t_worse, f'<circle cx="{PX(900):.1f}" cy="{PY(400):.1f}" r="15" fill="none" stroke="{LIME}" stroke-width="3"/>'
      + txt(PX(900) - 8, PY(400) + 34, "you start here", 13, LIME, weight=600)),
    cap("The bot moved your starting point.", t_worse + 0.3, y=264),
)

# ---------- 9 you, then the bot ----------
t_run, t_100, t_sell, t_480, t_put, t_made = (T(9, "swap runs", 1), T(9, "only one hundred", 2.5), T(9, "bot sells", 4.2),
                                              T(9, "receives", 6), T(9, "It put in", 7.5), T(9, "made one", 9.5))


def row(y, who, a, b, res, color=LW, rc=LW):
    return (txt(14, y + 23, who, 14, color, "start", weight=600) + rect(96, y, 62, 34, P, 6, MID) + rect(164, y, 62, 34, P, 6, MID)
            + txt(127, y + 22, a, 14, LW, code=True, weight=600) + txt(195, y + 22, b, 14, LW, code=True, weight=600)
            + txt(236, y + 22, res, 13, rc, "start", True, 600))


figs["YouThenBot"] = both(
    g("fade", 0.1, txt(127, 18, "A", 13, MUT) + txt(195, 18, "B", 13, MUT) + txt(14, 18, "pool after", 13, MUT, "start")),
    during(0.8, t_run, rect(8, 70, 344, 40, MID, 8)),
    during(t_run, t_sell, rect(8, 114, 344, 40, MID, 8)),
    g("fade", t_sell, rect(8, 158, 344, 40, MID, 8)),
    g("fade", 0.3, row(29, "start", "600", "600", "")),
    g("fade", 0.8, row(73, "bot buys", "900", "400", "bot: +200 B", CORAL, CORAL)),
    g("up", t_run, g("fade", t_run, row(117, "you", "1200", "300", ""))),
    g("pop", t_100, txt(236, 139, "you: +100 B", 13, CORAL, "start", True, 600)),
    g("up", t_sell, g("fade", t_sell, row(161, "bot sells", "720", "500", "", CORAL))),
    g("pop", t_480, txt(236, 183, "bot: +480 A", 13, LIME, "start", True, 600)),
    g("fade", t_put, rect(8, 210, 344, 44, P, 10, CORAL) + txt(22, 237, "bot: 300 in, 480 out", 14, LW, "start", True, 600)),
    g("pop", t_made, txt(338, 239, "+180", 19, CORAL, "end", True, 600)),
    cap("Your worse price paid for it.", t_made + 0.4),
)

# ---------- 10 the minimum ----------
src = snippet("src/Pool.sol", "swap")[2:6]
assert src[0].startswith("out =") and src[2].startswith("if (out < minOut)") and "TooLittle" in src[3], src
t_name, t_less, t_rev, t_ask, t_buys, t_so, t_back = (T(10, "names", 0.6), T(10, "pay less", 2.4), T(10, "whole swap", 3.5), T(10, "Ask for", 5),
                                                      T(10, "bot buys", 7), T(10, "your swap reverts", 9), T(10, "sells back", 11))
LIM = 14 + 190 * 1.5
figs["LeastAccept"] = both(
    code(src, y0=4, lh=18, marks=[(0, t_name, t_less), (1, t_name, t_less), (2, t_less, t_rev), (3, t_rev, None)]),
    g("fade", t_name, txt(14, 112, "what the pool would pay you", 13, MUT, "start")),
    during(t_name + 0.2, t_buys, rect(14, 122, 300, 26, LIME, 6) + txt(26, 140, "200", 14, G, "start", True, 600)),
    g("fade", t_buys, rect(14, 122, 150, 26, CORAL, 6) + txt(26, 140, "100", 14, INK, "start", True, 600)),
    g("fade", t_ask, f'<path d="M{LIM:g} 116 V164" stroke="{LW}" stroke-width="3" stroke-dasharray="5 4"/>' + txt(LIM, 180, "minOut 190", 13, LW, code=True, weight=600)),
    g("fade", t_so, g("shake", t_so, rect(8, 192, 344, 34, P, 10, CORAL) + txt(180, 214, "\u2717 revert " + REV["TooLittle(100, 190)"], 13, CORAL, code=True, weight=600))),
    g("fade", t_back, rect(8, 234, 344, 30, P, 10, MID) + txt(180, 254, "bot: 300 in, 300 out, no gain", 13, LW, code=True)),
    cap("Your only cost: the gas.", t_back + 0.8),
)

# ---------- 11 the small sandwich ----------
t_little, t_above, t_15, t_192, t_31, t_cap, t_close = (T(11, "just a little", 0.8), T(11, "above your limit", 2.4), T(11, "puts in", 4),
                                                        T(11, "You get", 5.2), T(11, "takes back", 7), T(11, "caps", 8.8), T(11, "close to", 10))


def zx(v):  # the axis starts at 180
    return 14 + (v - 180) * 16


figs["SmallSandwich"] = both(
    g("fade", 0.1, txt(14, 20, "you get (axis starts at 180)", 13, MUT, "start")),
    g("fade", 0.3, txt(14, 44, "alone", 13, LW, "start", weight=600) + rect(14, 50, zx(200) - 14, 26, MID, 6)
      + txt(zx(200) - 10, 68, "200", 14, LW, "end", True, 600)),
    g("fade", t_little, txt(14, 98, "with a small bot", 13, LW, "start", weight=600)),
    g("grow", t_192, rect(14, 104, zx(192) - 14, 26, LIME, 6)),
    g("fade", t_192 + 0.5, txt(zx(192) + 8, 122, "192", 14, LIME, "start", True, 600)),
    g("fade", t_above, f'<path d="M{zx(190):g} 40 V142" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>' + txt(zx(190), 158, "limit 190", 13, CORAL, code=True, weight=600)),
    g("fade", t_15, txt(14, 196, "bot", 14, CORAL, "start", weight=600) + pill(56, 176, 108, 30, "15 A in", P, CORAL, LW)),
    arrow("M172 191 H206", (210, 191, "r"), t_31 - 0.3, CORAL),
    g("pop", t_31, pill(220, 176, 126, 30, "31 A back", CORAL, CORAL, INK)),
    g("fade", t_cap, pill(40, 224, 280, 30, "the limit caps the damage", P, LIME, LIME, 14, False)),
    cap("Set it near the fair price.", t_close),
)

# ---------- 12 the deadline ----------
sent = snippet("test/Pool.t.sol", "sent")
lazy = snippet("test/Pool.t.sol", "lazy")
assert sent == ["pool.swapAForB(300, 190, deadline);"], sent
assert lazy[0].startswith("return pool.swapAForB") and "block.timestamp" in lazy[1], lazy
t_wait, t_dead, t_choose, t_inside, t_never = (T(12, "wait", 0.8), T(12, "A deadline", 3), T(12, "Choose it", 5), T(12, "read inside", 6.8), T(12, "never expire", 9))
lines = ["// chosen before you send", sent[0], "// read inside the transaction"] + lazy


def timeline(y):
    return f'<path d="M14 {y} H346" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>' + f'<circle cx="36" cy="{y}" r="5" fill="{LW}"/>' + txt(36, y + 20, "sent", 13, MUT)


def runner(y, d):
    return move(t_wait, d, -206, 0, f'<circle cx="242" cy="{y}" r="9" fill="{LW}"/>') + g("fade", d + 0.8, txt(242, y + 26, "runs", 13, LW))


figs["ExpiryTime"] = both(
    code(lines, y0=2, lh=18, marks=[(1, t_choose, t_inside), (3, t_inside, None), (4, t_inside, None)]),
    g("fade", 0.4, timeline(142)), runner(142, t_wait + 0.3),
    g("fade", t_dead, f'<path d="M140 130 V154" stroke="{CORAL}" stroke-width="4"/>' + txt(140, 124, "deadline", 13, CORAL, weight=600)),
    g("pop", t_dead + 0.8, txt(346, 126, "\u2717 " + REV["Expired()"], 13, CORAL, "end", True, 600)),
    g("fade", t_inside, timeline(226)), move(t_inside, t_inside + 0.5, -206, 0, f'<circle cx="242" cy="226" r="9" fill="{LW}"/>'), g("fade", t_inside + 1.3, txt(242, 252, "runs", 13, LW)),
    move(t_inside, t_inside + 0.5, -206, 0, f'<path d="M242 210 V240" stroke="{CORAL}" stroke-width="4"/>' + txt(242, 204, "deadline = now", 13, CORAL, weight=600)),
    g("pop", t_never, txt(346, 252, "\u2713 passes", 14, LIME, "end", weight=600)),
    cap("Always now: no protection.", t_never + 0.3, y=282, color=CORAL),
)

# ---------- 13 commit then reveal ----------
src = snippet("src/SealedPuzzle.sol", "reveal")
assert "abi.encode(msg.sender, word, salt)" in src[1], src
t_first, t_addr, t_salt, t_env, t_refused, t_rev, t_copy, t_incl, t_guess = (
    T(13, "First you", 0.6), T(13, "your address", 2), T(13, "secret salt", 3), T(13, "sealed envelope", 4), T(13, "refused", 5.5),
    T(13, "you reveal", 6.5), T(13, "copies your", 7.5), T(13, "seal includes", 9), T(13, "salt stops", 10.5))
figs["SealedAnswer"] = both(
    code(src, y0=2, lh=18, marks=[(1, t_addr, t_refused), (2, t_incl, t_guess), (3, t_incl, t_guess), (1, t_guess, None)]),
    g("fade", t_first, txt(92, 112, "1. commit", 14, LIME, weight=600)),
    g("fade", t_refused, txt(268, 112, "2. reveal", 14, LIME, weight=600)),
    g("fade", t_refused, f'<path d="M180 106 V262" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5"/>' + txt(180, 100, "closed", 13, CORAL, weight=600)),
    g("up", t_first, g("fade", t_first, envelope(16, 122, 152, 62, LW, G) + txt(92, 157, "hash(you,", 13, G, code=True, weight=600)
      + txt(92, 175, "word, salt)", 13, G, code=True, weight=600))),
    g("fade", t_env, txt(92, 202, "your sealed word", 13, MUT)),
    g("fade", t_rev, pill(192, 122, 160, 32, "tulip + salt", P, LIME, LW)),
    g("pop", t_rev + 0.5, txt(272, 176, "\u2713 you win", 15, LIME, weight=600)),
    g("fade", t_copy, pill(192, 196, 160, 32, "bot: tulip + salt", P, CORAL, CORAL)),
    g("fade", t_incl, g("shake", t_incl, txt(272, 252, "\u2717 " + REV["Wrong()"], 15, CORAL, code=True, weight=600))),
    cap("The seal is tied to its sender.", t_incl + 0.4),
)

# ---------- 14 block values ----------
flip = snippet("src/Coin.sol", "flip")
bot = snippet("src/Coin.sol", "bot")
assert flip[0] == "if (block.prevrandao % 2 == 0)" and bot[1].strip() == "if (block.prevrandao % 2 != 0)", (flip, bot)
t_flip, t_every, t_botc, t_only, t_twenty, t_never = (T(14, "coin flip", 0.8), T(14, "Every transaction", 3.2), T(14, "a bot contract", 5),
                                                      T(14, "bets only", 6.5), T(14, "twenty test", 8.5), T(14, "never lost", 10))
squares = []
for i, c in enumerate(TRAIL):
    x, y = 14 + (i % 10) * 34, 184 + (i // 10) * 32
    face = rect(x, y, 28, 28, LIME if c == "W" else MID, 6) + txt(x + 14, y + 20, "\u2713" if c == "W" else "\u2013", 16, G if c == "W" else MUT, weight=600)
    squares.append(g("pop", t_twenty + 0.07 * i, face))
figs["BlockValues"] = both(
    g("fade", 0.1, txt(346, 14, "coin", 13, MUT, "end")),
    code(flip, y0=19, lh=17, marks=[(0, t_flip, t_botc)]),
    g("fade", t_botc - 0.2, txt(346, 81, "bot", 13, CORAL, "end", weight=600)),
    g("fade", t_botc - 0.2, code(bot, y0=86, lh=15, d0=0, marks=[(1, t_botc, t_only), (3, t_only, None)])),
    "".join(squares),
    g("fade", t_never, txt(180, 264, "10 wins, 10 skips, 0 losses", 15, LW, weight=600)),
    cap("Public values cannot be secret.", t_never + 0.5, y=288),
)

# ---------- 15 randomness from outside ----------
t_nudge, t_serv, t_proof, t_cr, t_back = (T(15, "nudge", 1.2), T(15, "randomness service", 4), T(15, "a proof", 6), T(15, "Commit and", 7.5), T(15, "back out", 9))
figs["OutsideRandom"] = both(
    g("fade", 0.2, pill(14, 24, 150, 40, "block value", P, CORAL, CORAL, 14, False)),
    g("slide", t_nudge, g("fade", t_nudge, txt(264, 49, "proposer nudges", 13, CORAL, weight=600))),
    arrow("M206 44 H172", (170, 44, "l"), t_nudge, CORAL, 3),
    g("fade", t_serv, pill(14, 104, 130, 56, "service", P, LIME, LW, 15, False)),
    g("fade", t_serv, pill(226, 104, 120, 56, "contract", P, LW, LW, 15, False)),
    arrow("M150 132 H214", (220, 132, "r"), t_serv + 0.4, LIME, 3),
    g("fade", t_proof, txt(184, 94, "number + proof", 13, LIME, weight=600)),
    g("pop", t_proof + 0.8, txt(286, 182, "\u2713 verified", 14, LIME, weight=600)),
    g("fade", t_cr, rect(14, 202, 332, 46, P, 10, MID) + txt(180, 230, "or players commit, then reveal", 14, LW, weight=600)),
    cap("A player may refuse to reveal.", t_back, color=CORAL),
)

# ---------- 16 private relay ----------
t_send, t_past, t_cant, t_trust = (T(16, "straight to", 1), T(16, "past the", 2.5), T(16, "cannot see", 5), T(16, "you trust", 6.5))
figs["PrivateRelay"] = both(
    g("fade", 0.2, pill(6, 118, 62, 56, "you", P, LW, LW, 15, False)),
    g("fade", 0.2, pill(268, 118, 86, 56, "builder", P, LW, LW, 15, False)),
    g("fade", 0.4, glass(96, 30, 140, 68) + txt(166, 56, "public", 13, LW) + txt(166, 74, "mempool", 13, LW)),
    g("fade", 0.4, f'<path d="M50 112 Q60 64 92 64 M240 64 Q300 66 310 112" fill="none" stroke="{MID}" stroke-width="3" stroke-dasharray="5 5"/>'),
    g("pop", 0.9, eye(166, 16)),
    g("fade", t_send, rect(82, 130, 172, 32, P, 16, LIME, 2.5) + txt(168, 188, "private relay", 14, LIME, weight=600)),
    g("fade", t_send, f'<path d="M70 146 H80 M256 146 H266" stroke="{LIME}" stroke-width="3"/>'),
    move(t_send + 0.2, t_past, -124, 0, envelope(206, 134, 38, 24, LW)),
    g("fade", t_cant, txt(166, 122, "hidden from bots", 13, LIME, weight=600)),
    g("fade", t_trust, rect(40, 212, 280, 40, P, 10, CORAL) + txt(180, 237, "but now you trust the relay", 14, CORAL, weight=600)),
    cap("Less exposed, more trust.", t_trust + 0.6),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
