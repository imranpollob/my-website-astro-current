"""Generate the solidity-deploy short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-deploy/figures.py src/components/shorts/figures/solidity-deploy
Code shown on the cards is read from the checked files next to this one (the lines between the
[name] and [end] comments). Addresses, byte counts, the revert line and the creation collision come
from the .out files that scripts/lang/check.py compares with a real run. The 440 bytes of setup and
615 bytes of stored code are asserted in test/Deploy.t.sol.
Animation timings come from the narration's word timings in
public/shorts/solidity-deploy/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-deploy"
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
def read(path):
    return open(os.path.join(HERE, path)).read()


def snippet(path, tag):
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def real(path, start):
    """A line of a checked .err or .out file that begins with start."""
    return next(l.strip() for l in read(path).split("\n") if l.strip().startswith(start))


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
            el = g("out", items[k + 1][1] - 0.3, el)  # gone before the next one shows
        parts.append(el)
    return "".join(parts)


def arrow(x1, y1, x2, y2, d, color=LW, w=3):
    a = math.atan2(y2 - y1, x2 - x1)
    h = "".join(f" M{x2:g} {y2:g} L{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f}" for s in (0.5, -0.5))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}{h}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def coin(x, y, r=9, fill=LIME):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/><circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{G}" stroke-width="1.5"/>'


def envelope(x, y, fill=LW):
    """A small letter centred on (x, y)."""
    return (rect(x - 17, y - 11, 34, 22, fill, 4)
            + f'<path d="M{x - 15:g} {y - 9:g} L{x:g} {y + 2:g} L{x + 15:g} {y - 9:g}" fill="none" stroke="{G}" stroke-width="2"/>')


def office(x, y, w, h, name, stroke=LW, fill=P, fs=15):
    """A building with a roof: the roof peak is 16px above y."""
    return (f'<path d="M{x - 4:g} {y:g} L{x + w / 2:g} {y - 16:g} L{x + w + 4:g} {y:g} Z" fill="{stroke}"/>'
            + rect(x, y, w, h, fill, 4, stroke, 2.5) + bold(x + w / 2, y + 22, name, fs, LW))


def mark(x, y, ok, r=11):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{LIME if ok else CORAL}"/>'
            + bold(x, y + 5, "✓" if ok else "✗", 14, G if ok else INK))


KWS = r"\b(?:function|contract|constant|immutable|new|bytes32|external|internal|public|view|payable|returns|return|interface|constructor|if|revert|uint256|address)\b"


def code_window(lines, y0=4, lh=19, fs=13, hls=(), d0=0.15, bad=()):
    """lines: source lines. hls: (line indexes, time in, time out or None, colour)."""
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out, col in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, y0 + 41 + a * lh - 14, 332, (b - a + 1) * lh - 1, "none" if col == CORAL else col, 4,
                 CORAL if col == CORAL else None)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        lead = len(line) - len(line.lstrip(" "))
        assert 22 + (lead + len(line.strip())) * fs * 0.6 < 350, line
        parts = []
        for t in re.split(f"({KWS})", line.strip()):
            if not t:
                continue
            if not t.strip() and parts:
                parts[-1] = (parts[-1][0] + t, parts[-1][1])
            else:
                parts.append((t, CORAL if i in bad else LIME if re.fullmatch(KWS, t) else LW))
        spans = "".join(f'<tspan fill="{col}">{esc(t)}</tspan>' for t, col in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.07 * i:.2f}s" x="{22 + lead * fs * 0.6:g}" y="{y0 + 41 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)



# ---------- facts from the checked runs ----------
def value(path, key):
    return real(path, key).split(":", 1)[1].strip()


def short(a):
    return a[:6] + "…" + a[-4:]


DATA_BYTES = int(value("cmd/deploy.out", "data bytes"))
STORED = int(value("cmd/deploy.out", "stored bytes"))
SETUP = DATA_BYTES - STORED - 32
assert (SETUP, STORED) == (440, 615)  # asserted in test/Deploy.t.sol
DATA_HEAD = value("cmd/deploy.out", "data starts")
FIRST = value("cmd/deploy.out", "predicted")
NEXT = value("cmd/deploy.out", "predicted next")
ALICE = value("cmd/deploy.out", "owner")
assert real("cmd/deploy.out", '"to"') == '"to":null'
assert real("cmd/deploy.out", "contractAddress").split()[-1] == FIRST
SALTED = real("cmd/twice.out", "new Shop@").split("@")[1]
COLLISION = real("cmd/twice.out", "← [CreateCollision]")
STOPPED = real("cmd/door.out", "← [Revert]")


def house(x, y, w, h, name, stroke=LIME, fs=14):
    """A finished building (the stored code): roof peak 16px above y, a door at the bottom."""
    return (office(x, y, w, h, name, stroke, P, fs)
            + rect(x + w / 2 - 9, y + h - 22, 18, 22, MID, 2))


def slot(x, y, w, h, label, stroke=MUT):
    return rect(x, y, w, h, "none", 8, stroke, 2, True) + txt(x + w / 2, y + h / 2 + 5, label, 13, stroke)


figs = {}

# ---------- 1. Cover ----------
figs["Cover"] = "".join([
    g("up", 0.1, rect(8, 34, 154, 128, P, 12, MID) + bold(85, 56, "transaction", 14, LW)
      + txt(20, 82, "to:", 13, MUT, "start", True) + rect(56, 68, 92, 22, "none", 5, CORAL, 1.5, True)
      + txt(102, 84, "nobody", 12, CORAL) + txt(20, 110, "data:", 13, MUT, "start", True)
      + rect(20, 120, 130, 26, LW, 5) + txt(85, 138, DATA_HEAD[:12] + "…", 12, G, code=True)),
    arrow(170, 98, 212, 98, 0.8, LIME),
    g("pop", 1.3, house(224, 82, 112, 88, "new code")),
    g("fade", 1.7, txt(280, 194, short(FIRST), 13, LW, code=True, weight=600)),
    caption("You send the builder.", 2.2, y=246, fs=17),
    g("fade", 2.5, txt(180, 270, "Only what it builds stays.", 14, MUT)),
])

# ---------- 2. A transaction to nobody ----------
c = 2
t_alice, t_empty, t_pay, t_bytes, t_what = (T(c, "Alice sends", 0.3), T(c, "recipient empty", 1.8),
                                            T(c, "no one to pay", 3.6), T(c, "long string", 6.0),
                                            T(c, "What does", 8.0))
el = [g("up", 0.1, rect(20, 8, 320, 228, P, 14, MID) + bold(180, 34, "transaction", 16, LW))]


def field(y, key, t, val):
    return txt(38, y + 21, key, 14, MUT, "start", True) + g("fade", t, val)


el.append(field(50, "from:", t_alice, pill(110, 50, 212, 32, "Alice " + short(ALICE), LW, G, 13)))
el.append(field(92, "to:", t_empty, g("shake", t_empty + 0.2, rect(110, 92, 212, 32, "none", 8, CORAL, 2, True)
                                      + txt(216, 113, "(empty)", 14, CORAL, code=True))))
el.append(field(134, "value:", t_pay, pill(110, 134, 212, 32, "0 ether", "none", LW, 13, MID)))
el.append(field(176, "data:", t_bytes, rect(110, 176, 212, 46, LW, 8)
                + txt(216, 195, DATA_HEAD + "…", 13, G, code=True, weight=600)
                + txt(216, 214, f"{DATA_BYTES} bytes", 13, G)))
el.append(g("pop", t_what, bold(180, 276, "What happens to it?", 18, LIME)))
figs["ToNobody"] = "".join(el)

# ---------- 4. The bytes are a builder ----------
c = 4
t_name, t_runs, t_back, t_addr, t_not, t_crew = (
    T(c, "creation code", 0.4), T(c, "runs them", 2.0), T(c, "they hand back", 3.6),
    T(c, "new address", 5.6), T(c, "not send", 7.2), T(c, "send the crew", 8.6))
el = [g("up", 0.1, rect(8, 26, 134, 96, LW, 10)) + g("fade", t_name, bold(75, 16, "creation code", 14, LIME))]
for k in range(4):
    el.append(g("up", 0.2 + 0.08 * k, rect(20, 38 + k * 20, 110 - 18 * (k % 2), 12, G if k < 3 else MID, 3)))
el.append(arrow(148, 74, 196, 74, t_runs, LW))
el.append(g("pop", t_runs + 0.2, f'<circle cx="240" cy="74" r="40" fill="{P}" stroke="{LW}" stroke-width="2.5"/>'
            + bold(240, 72, "EVM", 16, LW) + txt(240, 91, "once", 13, LIME)))
el.append(g("fade", t_back - 0.8, slot(32, 188, 120, 86, "")))
el.append(g("fade", t_addr, txt(92, 160, "new address", 13, MUT) + txt(92, 178, short(FIRST), 13, LW, code=True)))
el.append(move(t_back, t_back + 0.2, 150, -110, house(36, 204, 112, 68, "code")))
el.append(g("fade", t_back, txt(286, 140, "hands back", 13, LIME)))
el.append(arrow(226, 118, 160, 206, t_back + 0.1, LIME))
el.append(g("fade", t_not, txt(262, 224, "not the house,", 14, MUT)))
el.append(g("fade", t_crew, bold(262, 248, "but the crew", 15, LIME)))
el.append(g("fade", t_crew + 0.2, bold(262, 268, "that builds it", 15, LIME)))
figs["Builder"] = "".join(el)

# ---------- 5. The constructor stays behind ----------
c = 5
t_src, t_both, t_only, t_kept, t_leave, t_fixed, t_proxy = (
    T(c, "a constructor and", 0.4), T(c, "holds the setup", 3.0), T(c, "Only the finished", 5.0),
    T(c, "not kept", 7.5), T(c, "it is leaving", 9.0), T(c, "cannot be edited", 10.5), T(c, "short on proxies", 12.5))
x0, wid = 8, 344
w_setup = wid * SETUP / (SETUP + STORED)
w_code = wid - w_setup
el = [g("up", 0.2, rect(8, 6, 344, 54, P, 10, MID) + txt(20, 24, "your source", 12, MUT, "start")
        + pill(20, 30, 158, 24, "constructor", MID, LW, 13) + pill(186, 30, 154, 24, "total()  owner()", LIME, G, 13)),
      g("fade", t_both, txt(8, 88, "creation code", 13, LW, "start", weight=600)),
      g("out", t_leave, g("fade", t_both, rect(x0, 96, w_setup - 2, 44, MID, 6)
                          + bold(x0 + w_setup / 2, 115, "setup", 14, LW) + txt(x0 + w_setup / 2, 133, f"{SETUP} bytes", 12, LW))),
      g("fade", t_leave + 0.3, rect(x0, 96, w_setup - 2, 44, "none", 6, CORAL, 2, True)
        + txt(x0 + w_setup / 2, 123, "gone", 14, CORAL, weight=600)),
      g("fade", t_both + 0.3, rect(x0 + w_setup, 96, w_code, 44, "none", 6, LIME, 2)
        + txt(x0 + w_setup + w_code / 2, 123, "finished code", 13, MUT)),
      g("fade", t_both + 0.6, txt(344, 157, "+ 32 bytes: the price you sent", 12, MUT, "end")),
      g("fade", t_only, txt(8, 178, "at the new address", 13, LW, "start", weight=600)),
      g("fade", t_only, slot(x0 + w_setup, 190, w_code, 44, "", MUT)),
      move(t_only, t_only + 0.3, 0, -94, rect(x0 + w_setup, 190, w_code, 44, LIME, 6)
           + bold(x0 + w_setup + w_code / 2, 209, "stored code", 14, G) + txt(x0 + w_setup + w_code / 2, 227, f"{STORED} bytes", 12, G)),
      g("fade", t_kept, txt(12, 208, "no constructor", 13, CORAL, "start", weight=600)),
      g("fade", t_kept, txt(12, 226, "inside", 13, CORAL, "start", weight=600)),
      g("pop", t_fixed, bold(180, 266, "no edits after this", 16, LIME)),
      g("fade", t_proxy, txt(180, 288, "upgrades: see the short on proxies", 13, MUT))]
figs["StaysBehind"] = "".join(el)

# ---------- 6. Walk: Alice opens a shop ----------
c = 6
t_price, t_check, t_owner, t_set, t_stored, t_fail = (
    T(c, "price of one hundred", 0.4), T(c, "first checks", 2.6), T(c, "saves Alice", 5.0),
    T(c, "sets the price", 6.6), T(c, "code is stored", 8.2), T(c, "check had failed", 10.4))
ctor = snippet("src/Shop.sol", "shop")[4:]
assert ctor[0].strip().startswith("constructor") and ctor[-1].strip() == "}"
el = [code_window(ctor, y0=2, lh=18, hls=[([0], t_price, t_check, MID), ([1], t_check, t_owner, MID),
                                          ([2], t_owner, t_set, MID), ([3], t_set, t_stored, MID)])]
el.append(g("fade", t_price, pill(258, 8, 86, 24, "p = 100", LW, G, 13)))
el.append(g("up", 0.2, rect(8, 132, 344, 112, P, 12, MID) + txt(20, 153, "new contract", 13, MUT, "start")
            + txt(340, 153, short(FIRST), 13, LW, "end", True)))
for y, key in ((176, "owner"), (204, "price"), (232, "code")):
    el.append(g("fade", 0.3, txt(20, y, key, 14, MUT, "start", True)))
el.append(swap(206, 176, [("0x0000…0000", 0.3, MUT), ("Alice", t_owner + 0.4, LIME)], 15))
el.append(swap(206, 204, [("blank", 0.3, MUT), ("100", t_set + 0.4, LIME)], 15))
el.append(g("fade", t_set + 0.6, txt(340, 204, "in the code", 12, MUT, "end")))
el.append(swap(206, 232, [("empty", 0.3, MUT), (f"{STORED} bytes", t_stored + 0.4, LIME)], 15))
el.append(g("pop", t_check + 0.6, mark(326, 57, True, 9)))
el.append(g("up", t_fail, rect(8, 252, 344, 42, P, 8, CORAL) + txt(20, 270, 'p = 0: revert "no price"', 13, CORAL, "start", True)
            + txt(20, 287, "nothing is stored", 13, LW, "start")))
figs["WalkShop"] = "".join(el)

# ---------- 7. Constants and immutables ----------
c = 7
t_const, t_compile, t_imm, t_blank, t_fill, t_two, t_neither = (
    T(c, "A constant", 0.3), T(c, "you compile", 1.6), T(c, "An immutable", 3.0), T(c, "as a blank", 4.0),
    T(c, "during deployment", 5.6), T(c, "two shops", 7.2), T(c, "Neither one", 10.0))
decl = snippet("src/Shop.sol", "shop")[1:3]
el = [code_window(decl, y0=2, lh=19, hls=[([0], t_const, t_imm, MID), ([1], t_imm, t_two, MID)])]


def strip(y, label, price, lab_col=MUT, fill=LW):
    s = txt(8, y + 19, label, 13, lab_col, "start", weight=600) + rect(98, y, 254, 28, P, 6, MID)
    s += rect(104, y + 4, 92, 20, LIME, 4) + txt(150, y + 19, "FEE 1234", 13, G, code=True, weight=600)
    s += txt(222, y + 19, "price", 13, MUT, code=True)
    return s


el.append(g("fade", t_compile, strip(90, "compiled", None)))
el.append(g("fade", t_blank, rect(246, 94, 100, 20, "none", 4, CORAL, 1.5, True) + txt(296, 109, "blank", 13, CORAL, code=True)))
el.append(g("fade", t_fill, txt(180, 138, "filled in at deployment", 13, LIME, weight=600)))
for y, who, price, dt in ((152, "shop A", "100", 0.0), (190, "shop B", "200", 0.6)):
    el.append(g("up", t_two + dt, strip(y, who, price, LW)))
    el.append(g("pop", t_two + dt + 0.4, rect(246, y + 4, 100, 20, LW, 4) + txt(296, y + 19, price, 13, G, code=True, weight=600)))
el.append(g("up", t_neither, rect(8, 236, 344, 34, P, 8, MID) + txt(20, 258, "storage of each shop:", 13, MUT, "start")
            + txt(340, 258, "owner only", 13, LW, "end", weight=600)))
el.append(caption("Same source, two codes.", t_neither + 0.6, y=292, fs=14))
figs["StampedIn"] = "".join(el)

# ---------- 8. Address known in advance ----------
c = 8
t_two, t_who, t_nonce, t_first, t_next, t_after = (
    T(c, "two things", 1.5), T(c, "Who deploys", 3.0), T(c, "nonce", 4.6), T(c, "work out", 7.0),
    T(c, "next one", 8.8), T(c, "one after", 9.8))
el = [g("fade", 0.2, txt(84, 20, "who deploys", 13, MUT) + txt(266, 20, "their nonce", 13, MUT)),
      g("pop", 0.4, pill(8, 30, 152, 34, "Alice " + short(ALICE)[:6] + "…", LW, G, 13)),
      g("pop", t_nonce, pill(214, 30, 104, 34, "nonce 0", LIME, G, 14)),
      g("fade", t_two, bold(187, 53, "+", 20, LW)),
      arrow(180, 70, 180, 92, t_first, LIME),
      g("up", t_first, rect(60, 98, 240, 40, P, 10, LIME, 2) + txt(180, 123, short(FIRST), 16, LW, code=True, weight=600)),
      g("fade", t_first + 0.3, txt(180, 156, "known before anything is there", 13, MUT))]
for y, t, n, a in ((176, t_next, 0, FIRST), (218, t_after, 1, NEXT)):
    el.append(g("up", t, rect(8, y, 344, 34, P, 8, MID) + txt(20, y + 22, f"nonce {n}", 14, LIME, "start", True)
                + txt(152, y + 22, "→", 14, MUT) + txt(340, y + 22, short(a), 14, LW, "end", True)))
el.append(caption("Each deploy moves the counter.", t_after + 0.8, y=284, fs=14))
figs["NonceAddress"] = "".join(el)

# ---------- 9. A contract deploys contracts ----------
c = 9
t_new, t_runs, t_appears, t_inside, t_owner = (
    T(c, "keyword new", 0.3), T(c, "runs the creation", 3.4), T(c, "new shop appears", 5.0),
    T(c, "Inside that", 6.6), T(c, "recorded as", 9.0))
opn = snippet("src/Shop.sol", "open")[:4]
assert opn[-1].strip() == "}"
el = [code_window(opn, y0=2, lh=19, hls=[([2], t_new, None, MID)])]
el.append(g("up", 0.2, office(12, 162, 116, 84, "Factory", LW) + rect(56, 222, 28, 24, MID, 2)))
el.append(g("fade", t_runs, txt(180, 156, "creation code", 13, MUT)))
el.append(arrow(134, 198, 224, 198, t_runs + 0.2, LIME))
el.append(move(t_runs, t_runs + 0.3, -100, 0, g("out", t_appears, envelope(180, 176))))
el.append(g("pop", t_appears, house(232, 162, 116, 84, "Shop")))
el.append(g("fade", t_inside, bold(180, 224, "sender:", 13, LIME) + bold(180, 242, "Factory", 13, LIME)))
el.append(g("pop", t_owner, pill(214, 256, 138, 30, "owner: Factory", LIME, G, 13)))
el.append(g("fade", t_owner + 0.3, txt(100, 276, "not Alice", 14, CORAL, weight=600)))
figs["FactoryNew"] = "".join(el)

# ---------- 10. Salt ----------
c = 10
t_salt, t_new, t_from, t_s, t_hash, t_no, t_promise = (
    T(c, "Add a salt", 0.3), T(c, "new switches", 3.0), T(c, "from the factory", 5.6), T(c, "the salt", 6.6),
    T(c, "a hash", 7.6), T(c, "No counter", 10.0), T(c, "promise an address", 11.0))
opn = snippet("src/Shop.sol", "open")
salted = opn[next(i for i, l in enumerate(opn) if "openAt" in l):]
el = [code_window(salted, y0=2, lh=19, hls=[([2], t_salt, None, MID)])]
el.append(g("pop", t_new, pill(116, 122, 128, 24, "CREATE2", LIME, G, 13)))
el.append(g("up", t_from, pill(8, 154, 106, 34, "factory", LW, G, 14)))
el.append(g("up", t_s, pill(127, 154, 106, 34, "salt 7", LW, G, 14)))
el.append(g("up", t_hash, rect(246, 154, 106, 34, LW, 8) + txt(299, 169, "hash of code", 12, G, weight=600)
            + txt(299, 183, "+ arguments", 12, G)))
el.append(g("fade", t_hash + 0.4, f'<path d="M61 192 L180 212 L299 192 M180 192 V212" fill="none" stroke="{LIME}" stroke-width="2"/>'))
el.append(g("pop", t_hash + 0.7, rect(70, 214, 220, 38, P, 10, LIME, 2) + txt(180, 238, short(SALTED), 16, LW, code=True, weight=600)))
el.append(g("fade", t_no, g("shake", t_no, txt(180, 272, "no nonce in the recipe", 14, CORAL, weight=600))))
el.append(caption("Promise it before you build.", t_promise, y=294, fs=14))
figs["SaltAddress"] = "".join(el)

# ---------- 11. Same salt twice ----------
c = 11
t_again, t_same, t_lives, t_fails, t_change, t_diff = (
    T(c, "again", 1.6), T(c, "same address", 3.2), T(c, "already lives", 4.6), T(c, "deployment fails", 6.0),
    T(c, "Change the salt", 7.6), T(c, "different address", 9.2))
el = [g("fade", 0.2, txt(8, 22, "openAt(salt 7, price 100)", 14, LW, "start", True)),
      arrow(100, 34, 100, 58, 0.6, LIME),
      g("pop", 0.9, house(24, 80, 152, 70, short(SALTED), LIME, 13)),
      g("pop", 1.2, mark(196, 110, True)),
      g("up", t_again, rect(8, 166, 344, 30, P, 8, MID) + txt(20, 186, "openAt(salt 7, price 100)  again", 13, LW, "start", True)),
      g("fade", t_same, txt(266, 98, "same address", 13, MUT)),
      g("fade", t_lives, bold(266, 120, "already taken", 14, CORAL)),
      g("up", t_fails, rect(8, 204, 344, 30, P, 8, CORAL) + txt(20, 224, COLLISION, 13, CORAL, "start", True)
        + txt(340, 224, "reverts", 13, LW, "end")),
      g("fade", t_change, txt(20, 262, "openAt(salt 7, price 101)", 13, LIME, "start", True)),
      g("pop", t_diff, txt(20, 286, "→ a different address", 14, LIME, "start", weight=600) + mark(326, 270, True))]
figs["OnlyOnce"] = "".join(el)

# ---------- 12. The door ----------
c = 12
t_door, t_asks, t_zero, t_plain, t_walker, t_away = (
    T(c, "This door", 0.3), T(c, "asks how", 2.0), T(c, "only zero", 4.0), T(c, "Alice", 5.4),
    T(c, "walker contract", 7.4), T(c, "turned away", 9.0))
door = snippet("src/Door.sol", "door")[3:9]
assert door[0].strip().startswith("function enter") and door[-1].strip() == "}"
el = [code_window(door, y0=2, lh=17, hls=[([1, 2, 3], t_asks, None, MID)])]
el.append(g("up", t_door, rect(264, 146, 72, 104, P, 6, LW, 3) + f'<circle cx="276" cy="202" r="4" fill="{LIME}"/>'
            + txt(300, 268, "the door", 13, MUT)))
el.append(g("fade", t_zero, txt(300, 168, "size 0", 13, LIME, code=True, weight=600)))
el.append(g("fade", t_zero, txt(300, 186, "only", 13, LIME)))
el.append(g("up", t_plain, pill(8, 146, 90, 34, "Alice", LW, G, 14) + txt(112, 168, "size 0", 13, LW, "start", True)))
el.append(arrow(180, 163, 256, 163, t_plain + 0.6, LIME))
el.append(g("pop", t_plain + 1.0, mark(242, 163, True, 12)))
el.append(g("up", t_walker, pill(8, 204, 90, 34, "Walker", P, LW, 14, LW) + txt(112, 226, "size > 0", 13, LW, "start", True)))
el.append(arrow(180, 221, 256, 221, t_walker + 0.6, CORAL))
el.append(g("fade", t_away, g("shake", t_away, mark(242, 221, False, 12))))
el.append(g("up", t_away, rect(8, 274, 240, 24, P, 6, CORAL) + txt(20, 291, STOPPED, 13, CORAL, "start", True)))
figs["CodeDoor"] = "".join(el)

# ---------- 13. The constructor walks in ----------
c = 13
t_calls, t_empty, t_until, t_sees, t_opens, t_never = (
    T(c, "a contract calls", 0.3), T(c, "still empty", 3.6), T(c, "until the constructor", 5.2),
    T(c, "door sees", 7.2), T(c, "and opens", 8.4), T(c, "Never use", 9.4))
sneak = snippet("src/Door.sol", "sneak")
el = [code_window(sneak, y0=2, lh=17, hls=[([2], t_calls, None, CORAL)])]
el.append(g("up", 0.2, rect(264, 144, 72, 82, P, 6, LW, 3) + f'<circle cx="276" cy="190" r="4" fill="{LIME}"/>'))
el.append(g("up", 0.3, rect(8, 144, 152, 82, P, 10, CORAL, 2) + bold(84, 164, "Sneak", 15, LW)
            + txt(84, 182, "constructor running", 12, MUT)))
el.append(g("fade", t_empty, pill(26, 191, 116, 28, "code size 0", CORAL, INK, 13)))
el.append(arrow(166, 188, 256, 188, t_calls + 0.5, CORAL))
el.append(g("fade", t_sees, txt(212, 174, "size 0?", 13, LW, code=True)))
el.append(g("pop", t_opens, mark(242, 188, True, 12)))
el.append(g("fade", 0.3, txt(20, 252, "guests", 14, MUT, "start", True)))
el.append(swap(100, 252, [("0", 0.3, LW), ("1", t_opens + 0.6, CORAL)], 18))
el.append(g("fade", t_until + 0.5, txt(340, 252, "no code saved yet", 13, MUT, "end")))
el.append(caption("Size zero proves nothing.", t_never, y=282, color=CORAL, fs=16))
figs["SneakIn"] = "".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*\sclass="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
