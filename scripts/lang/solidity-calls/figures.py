"""Generate the solidity-calls short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-calls/figures.py src/components/shorts/figures/solidity-calls
Code shown on the cards is read from the checked files next to this one (the lines between the
[name] and [end] comments, and fail/not-payable.sol). Errors and traces come from the .err and
.out files that scripts/lang/check.py compares with a real run. Every amount on a card is asserted
in test/Calls.t.sol.
Animation timings come from the narration's word timings in
public/shorts/solidity-calls/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-calls"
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
            el = g("out", items[k + 1][1] - 0.1, el)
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


KWS = r"\b(?:function|external|internal|public|view|payable|returns|return|interface|constructor|if|revert|uint256|address)\b"


def code_window(lines, y0=4, lh=19, fs=13, hls=(), d0=0.15, bad=()):
    """lines: source lines. hls: (line indexes, time in, time out or None, colour)."""
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out, col in hls:
        a, b = min(idxs), max(idxs)
        top = y0 + 41 + a * lh - (12 if col == CORAL else 14)
        r = rect(14, top, 332, (b - a + 1) * lh - 1, "none" if col == CORAL else col, 4,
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


def plate(name):
    """A contract address as forge deploys it in the tests (asserted in Calls.t.sol)."""
    full = re.search(rf"address constant {name} = (0x[0-9a-fA-F]{{40}});", read("test/Calls.t.sol")).group(1)
    return full[:6] + "…" + full[-4:]


BANK_ADDR, SHOP_ADDR = plate("BANK_AT"), plate("SHOP_AT")
figs = {}

# ---------- 1. Cover: one office sends a letter to another ----------
figs["Cover"] = "".join([
    g("up", 0.1, office(14, 74, 128, 112, "Shop") + rect(30, 120, 96, 26, LW, 5) + txt(78, 138, SHOP_ADDR, 12, G, code=True)
      + rect(64, 156, 28, 30, MID, 3)),
    g("up", 0.3, office(218, 74, 128, 112, "Bank", LIME) + rect(234, 120, 96, 26, LW, 5) + txt(282, 138, BANK_ADDR, 12, G, code=True)
      + rect(268, 156, 28, 30, MID, 3)),
    arrow(146, 110, 212, 110, 0.8, LIME),
    move(0.9, 1.2, -46, 0, envelope(180, 82)),
    g("pop", 1.7, coin(166, 136, 11) + coin(188, 140, 11)),
    g("fade", 2.0, txt(180, 222, "bank.depositFor(alice)", 15, LW, code=True, weight=600)),
    caption("One contract asks another.", 2.3, y=262, color=LIME, fs=16),
])

# ---------- 2. The puzzle ----------
c = 2
t_sends, t_passes, t_credits, t_whose = (T(c, "Alice sends", 0.4), T(c, "passes it", 2.5),
                                         T(c, "credits the", 5.0), T(c, "whose balance", 6.5))
naive = snippet("src/Shop.sol", "naive")
deposit = snippet("src/Bank.sol", "deposit")
el = [txt(12, 14, "in the shop", 12, MUT, "start"),
      code_window(naive, y0=20, hls=[([1], t_passes, t_credits, MID)]),
      txt(12, 126, "in the bank", 12, MUT, "start"),
      code_window(deposit, y0=132, hls=[([1], t_credits, None, MID)])]
for x, name, fill in ((10, "Alice", LW), (140, "Shop", P), (270, "Bank", P)):
    el.append(pill(x, 243, 80, 28, name, fill, G if fill == LW else LW, 14, None if fill == LW else LW))
el.append(arrow(94, 257, 136, 257, t_sends, LIME))
el.append(arrow(224, 257, 266, 257, t_passes, LIME))
el.append(move(t_sends, t_sends + 0.2, -130, 0, g("out", t_passes + 0.2, coin(180, 234, 9))))
el.append(move(t_passes + 0.2, t_passes + 0.4, -130, 0, coin(310, 234, 9)))
el.append(g("pop", t_whose, bold(180, 292, "Who gets the credit: ?", 16, LIME)))
figs["Puzzle"] = "".join(el)

# ---------- 4. Address and interface ----------
c = 4
t_addr, t_iface, t_door, t_list = (T(c, "lives at", 0.8), T(c, "you also need", 3.5),
                                   T(c, "The address gets", 8.0), T(c, "The interface is", 10.0))
iface = snippet("src/Bank.sol", "interface")
el = [g("up", 0.1, office(108, 22, 144, 68, "Bank")),
      g("pop", t_addr, rect(132, 54, 96, 26, LW, 5) + txt(180, 72, BANK_ADDR, 12, G, code=True)),
      g("fade", t_iface, code_window(iface, y0=100, hls=[([1, 2, 3, 4], t_list, None, MID)], d0=t_iface)),
      g("fade", t_door, bold(52, 46, "address:", 13, LIME) + bold(52, 64, "where", 13, LIME)),
      arrow(84, 66, 126, 68, t_door, LIME, 2.5),
      g("fade", t_list, bold(308, 46, "interface:", 13, LIME) + bold(308, 64, "what you", 13, LIME)
        + bold(308, 82, "can ask", 13, LIME)),
      ]
el.append(caption("You need both to call it.", t_list + 1.2, y=282, color=MUT, fs=14))
figs["AddressInterface"] = "".join(el)

# ---------- 5. Wrap the address ----------
c = 5
t_takes, t_wraps, t_now, t_over = (T(c, "takes the", 0.4), T(c, "wraps it", 2.2),
                                   T(c, "Now calling", 4.2), T(c, "code still", 7.0))
wrap = snippet("src/Shop.sol", "wrap")
el = [code_window(wrap, y0=4, lh=19, hls=[([2], t_takes, t_wraps, MID), ([3], t_wraps, t_now, MID), ([0], t_now, None, MID)])]
el.append(move(t_takes, t_takes + 0.2, -60, 0, during(t_takes, t_now, pill(70, 148, 108, 32, BANK_ADDR, LW, G, 13))))
el.append(during(t_wraps, t_now, pill(188, 148, 102, 32, "IBank( )", P, LIME, 14, LIME, True)))
el.append(g("up", t_now, rect(196, 148, 156, 108, P, 10, LIME, 2.5) + bold(274, 170, "bank", 15, LW, code=True)
            + pill(208, 180, 132, 30, "depositFor", LIME, G, 13) + pill(208, 216, 132, 30, "balanceOf", LIME, G, 13)))
el.append(g("fade", t_now + 0.3, pill(8, 180, 132, 30, "bank.depositFor", LW, G, 13)))
el.append(arrow(144, 195, 204, 195, t_now + 0.7, LIME))
el.append(g("fade", t_over, txt(274, 276, "the code runs here", 13, LIME)))
el.append(g("fade", t_over + 0.3, txt(92, 276, "the shop only asks", 13, MUT)))
figs["Wrap"] = "".join(el)

# ---------- 6. Each hop changes the sender ----------
c = 6
t_tx, t_shop, t_alice, t_bank, t_isshop, t_each = (
    T(c, "one transaction", 0.5), T(c, "In the shop", 4.0), T(c, "is Alice", 5.5),
    T(c, "In the bank", 6.8), T(c, "is the shop", 8.0), T(c, "direct caller", 9.5))
el = [g("fade", t_tx, rect(8, 8, 344, 254, "none", 14, MUT, 1.5, True) + txt(340, 30, "one transaction", 13, MUT, "end")),
      g("up", 0.1, pill(46, 24, 96, 32, "Alice", LW, G, 15)),
      g("up", 0.3, office(30, 102, 128, 44, "Shop")),
      g("up", 0.5, office(30, 198, 128, 44, "Bank")),
      arrow(94, 60, 94, 82, t_shop - 0.4, LIME),
      arrow(94, 150, 94, 178, t_bank - 0.4, LIME),
      move(t_shop - 0.4, t_shop - 0.2, 0, -20, envelope(122, 76)),
      move(t_bank - 0.4, t_bank - 0.2, 0, -26, envelope(122, 172)),
      g("fade", t_shop, txt(266, 100, "the shop sees", 13, MUT)),
      g("pop", t_alice, pill(188, 108, 156, 34, "sender: Alice", LW, G, 14)),
      g("fade", t_bank, txt(266, 196, "the bank sees", 13, MUT)),
      g("pop", t_isshop, pill(188, 204, 156, 34, "sender: Shop", LIME, G, 14)),
      caption("Sender means direct caller.", t_each, y=288)]
figs["SenderHops"] = "".join(el)

# ---------- 7. Pass the buyer along ----------
c = 7
t_why, t_nothing, t_fix, t_passes, t_credits = (
    T(c, "deposit credits", 0.8), T(c, "gets nothing", 2.5), T(c, "The fix", 4.0),
    T(c, "shop passes", 6.8), T(c, "bank credits", 9.0))
dfor = snippet("src/Bank.sol", "deposit-for")
el = [code_window(dfor, y0=4, lh=18, hls=[([0], t_fix, t_passes, MID), ([5], t_passes, None, MID)])]
el.append(g("fade", 0.3, txt(176, 196, "who gets credit", 13, MUT) + bold(264, 196, "Shop", 13, LW) + bold(322, 196, "Alice", 13, LW)))
el.append(g("up", t_why, rect(8, 206, 344, 36, P, 8) + txt(16, 229, "deposit()", 13, LW, "start", True)))
el.append(g("pop", t_why + 0.4, mark(264, 224, True)))
el.append(g("pop", t_nothing, mark(322, 224, False)))
el.append(g("up", t_fix, rect(8, 248, 344, 36, P, 8) + txt(16, 271, "depositFor(msg.sender)", 13, LIME, "start", True)))
el.append(g("fade", t_credits, txt(264, 271, "0", 15, MUT, code=True)))
el.append(g("pop", t_credits + 0.3, mark(322, 266, True)))
figs["PassBuyer"] = "".join(el)

# ---------- 8. Ether rides along ----------
c = 8
t_attach, t_keeps, t_fwd, t_one, t_less = (
    T(c, "attach ether", 1.0), T(c, "keeps a tenth", 3.8), T(c, "forwards the", 5.2),
    T(c, "is one ether", 8.0), T(c, "but less", 9.5))
buy = snippet("src/Shop.sol", "buy")
el = [code_window(buy, y0=2, lh=17, hls=[([4], t_attach, t_keeps, MID), ([2, 3], t_keeps, t_fwd, MID), ([4, 5, 6], t_fwd, None, MID)])]
el.append(g("up", 0.2, pill(8, 200, 76, 34, "Alice", LW, G, 14)))
el.append(g("up", 0.3, office(130, 196, 100, 52, "Shop")))
el.append(g("up", 0.4, office(264, 196, 88, 52, "Bank", LIME)))
el.append(arrow(88, 217, 124, 217, t_attach, LIME))
el.append(arrow(234, 217, 260, 217, t_fwd, LIME))
el.append(move(t_attach, t_attach + 0.2, -130, -18, coin(180, 234, 10)))
el.append(g("pop", t_keeps, bold(180, 268, "keeps 0.1", 13, LW, code=True)))
el.append(move(t_fwd, t_fwd + 0.2, -128, 0, coin(308, 234, 10)))
el.append(g("fade", t_one, txt(150, 291, "value: 1 ether", 13, LW, code=True, weight=600)))
el.append(g("fade", t_less, txt(300, 291, "value: 0.9", 13, LIME, code=True, weight=600)))
figs["EtherRides"] = "".join(el)

# ---------- 9. A view call ----------
c = 9
t_marks, t_compiler, t_answer, t_write, t_rev = (
    T(c, "marks balance", 0.6), T(c, "read only", 3.0), T(c, "bank can answer", 5.0),
    T(c, "tries to write", 6.8), T(c, "call reverts", 8.2))
iface = snippet("src/Bank.sol", "interface")
assert iface[3].strip().startswith("function balanceOf") and "view" in iface[4]
ret = snippet("src/Shop.sol", "read")[5].strip()
assert ret == "return bank.balanceOf(user);"
shown = [iface[0], iface[3], iface[4], iface[5], "", "// in the shop", ret]
el = [code_window(shown, y0=4, lh=18, hls=[([1, 2], t_marks, t_compiler, MID), ([6], t_compiler, None, MID)])]
el.append(g("up", 0.2, office(8, 196, 92, 58, "Shop")))
el.append(g("up", 0.3, office(260, 196, 92, 58, "Bank", LIME)))
el.append(g("fade", t_compiler, bold(180, 186, "a read-only call", 13, LIME)))
el.append(arrow(106, 204, 254, 204, t_compiler + 0.2, LIME))
el.append(arrow(254, 226, 106, 226, t_answer, LW))
el.append(g("pop", t_answer + 0.3, bold(180, 221, "0.9 ether", 13, LW, code=True)))
el.append(g("up", t_write, rect(104, 240, 152, 30, P, 8, CORAL) + txt(166, 260, "bank writes?", 13, CORAL, weight=600)))
el.append(g("pop", t_rev, mark(236, 255, False, 11)))
el.append(g("shake", t_rev, caption("The whole call reverts.", t_rev, y=292, color=CORAL, fs=14)))
figs["ViewCall"] = "".join(el)


# ---------- the state board shared by the two walks ----------
def board(y, sales, shop_eth, bank_eth, credit, h=72):
    out = [rect(8, y, 344, h, P, 12, MID)]
    for x, name, items in ((52, "shop sales", sales), (132, "shop ether", shop_eth),
                           (222, "bank ether", bank_eth), (310, "Alice credit", credit)):
        out.append(txt(x, y + h * 0.3, name, 12, MUT))
        out.append(swap(x, y + h * 0.78, items, fs=20))
    return "".join(out)


# ---------- 10. Walk: one purchase ----------
c = 10
t_call, t_count, t_fee, t_send, t_credit, t_ret = (
    T(c, "Alice calls", 0.4), T(c, "counts the", 3.0), T(c, "sets aside", 4.8),
    T(c, "calls the bank", 7.0), T(c, "bank credits", 9.0), T(c, "call returns", 10.8))
el = [code_window(buy, y0=2, lh=17, hls=[([0], t_call, t_count, MID), ([1], t_count, t_fee, MID), ([2, 3], t_fee, t_send, MID),
                                         ([4, 5, 6], t_send, t_ret, MID), ([7], t_ret, None, MID)])]
el.append(board(180,
                [("0", 0.2, LW), ("1", t_count + 0.4, LIME)],
                [("0", 0.2, LW), ("1", t_call + 0.5, LIME), ("0.1", t_send + 0.5, LIME)],
                [("0", 0.2, LW), ("0.9", t_send + 0.6, LIME)],
                [("0", 0.2, LW), ("0.9", t_credit + 0.4, LIME)]))
el.append(move(t_call, t_call + 0.2, -96, 0, g("out", t_call + 1.1, coin(132, 264, 10))))
el.append(g("fade", t_fee, bold(92, 272, "fee = 0.1", 14, LW, code=True)))
el.append(move(t_send, t_send + 0.2, -90, 0, g("out", t_send + 1.3, coin(222, 264, 10))))
el.append(caption("Everything is saved.", t_ret + 0.8, y=292, fs=14))
figs["Purchase"] = "".join(el)

# ---------- 11. Walk: the bank reverts ----------
c = 11
t_closed, t_count, t_sends, t_rev, t_catch, t_too, t_undone = (
    T(c, "bank is closed", 0.4), T(c, "counts the", 2.2), T(c, "sends the ether", 3.5),
    T(c, "bank reverts", 5.0), T(c, "did not catch", 6.5), T(c, "reverts too", 8.0), T(c, "Every change", 9.5))
r_bank = real("cmd/bubble.out", "← [Revert]")
el = [code_window(buy, y0=2, lh=17, hls=[([1], t_count, t_sends, MID), ([4, 5, 6], t_sends, t_rev, MID), ([4, 5, 6], t_rev, None, CORAL)])]
el.append(g("shake", t_undone, board(176,
                                     [("0", 0.2, LW), ("1", t_count + 0.4, LIME), ("0", t_undone + 0.3, CORAL)],
                                     [("0", 0.2, LW), ("1", t_count, LIME), ("0.1", t_sends + 0.5, LIME), ("0", t_undone + 0.3, CORAL)],
                                     [("0", 0.2, LW), ("0.9", t_sends + 0.6, LIME), ("0", t_undone + 0.3, CORAL)],
                                     [("0", 0.2, LW)], h=62)))
el.append(g("fade", t_closed, bold(346, 18, "bank closed", 13, CORAL, "end")))
el.append(g("up", t_rev, rect(8, 244, 344, 22, P, 5, CORAL, 1.5) + txt(16, 260, "Bank::depositFor", 12, LW, "start", True)
            + txt(344, 260, r_bank, 12, CORAL, "end", True)))
el.append(g("up", t_too, rect(8, 270, 344, 22, P, 5, CORAL, 1.5) + txt(16, 286, "Shop::buy", 12, LW, "start", True)
            + txt(344, 286, r_bank, 12, CORAL, "end", True)))
figs["Bubble"] = "".join(el)

# ---------- 12. A call hands over control ----------
c = 12
t_runs, t_waits, t_back, t_re, t_deleg, t_borrow = (
    T(c, "bank runs", 0.3), T(c, "shop waits", 1.5), T(c, "call the shop back", 3.0),
    T(c, "reentrancy starts", 5.5), T(c, "delegate call", 7.0), T(c, "borrowed code", 9.0))
el = [g("up", 0.1, office(14, 58, 128, 84, "Shop")), g("up", 0.2, office(218, 58, 128, 84, "Bank", LIME)),
      arrow(148, 82, 212, 82, t_runs, LIME),
      g("pop", t_runs + 0.3, pill(234, 100, 96, 30, "running", LIME, G, 14, code=False)),
      g("pop", t_waits, pill(30, 100, 96, 30, "waiting", MID, LW, 14, code=False)),
      arrow(212, 122, 148, 122, t_back, CORAL),
      g("fade", t_back + 0.3, txt(180, 144, "call back?", 13, CORAL, weight=600)),
      g("fade", t_re, bold(180, 168, "that is how reentrancy starts", 14, CORAL)),
      g("up", t_deleg, rect(8, 186, 344, 80, P, 12, MID) + bold(20, 208, "delegatecall", 14, LIME, "start", True)),
      g("fade", t_borrow, pill(20, 222, 116, 32, "their code", LW, G, 14, code=False)
        + pill(224, 222, 116, 32, "your storage", "none", LIME, 14, LIME, True, code=False)),
      arrow(142, 238, 218, 238, t_borrow + 0.3, LW),
      caption("Know who you are calling.", t_borrow + 1.2, y=290, color=MUT, fs=14)]
figs["Control"] = "".join(el)

# ---------- 13. The compiler trusts the interface ----------
c = 13
t_claim, t_declare, t_compiles, t_fails = (
    T(c, "only your claim", 0.6), T(c, "Declare a", 3.0), T(c, "still compiles", 5.5), T(c, "call fails", 7.0))
missing = snippet("test/Calls.t.sol", "missing")
ask = snippet("test/Calls.t.sol", "ask-missing")
e1 = "← [Revert] unrecognized function"
e2 = "selector 0x3ccfd60b"
assert e1[2:] + " selector" in " " + real("cmd/missing.out", "← [Revert]")[2:] or real("cmd/missing.out", "← [Revert]").startswith(e1 + " " + e2)
el = [code_window(missing + [""] + ask, y0=4, lh=19, hls=[([1], t_declare, t_compiles, MID), ([4], t_fails, None, CORAL)])]
el.append(g("fade", t_claim, txt(180, 162, "the bank has no withdraw()", 14, LW, code=True)))
el.append(g("up", t_compiles, rect(40, 174, 280, 34, P, 8, LIME) + txt(64, 196, "compiles", 14, LIME, "start", weight=600)
            + mark(296, 191, True)))
el.append(g("up", t_fails, rect(8, 216, 344, 58, P, 8, CORAL) + txt(20, 239, e1, 13, CORAL, "start", True)
            + txt(36, 261, e2, 13, LW, "start", True)))
el.append(caption("Only the chain knows the truth.", t_fails + 1.0, y=294, color=MUT, fs=13))
figs["Claim"] = "".join(el)

# ---------- 14. No code at the address ----------
c = 14
t_wrong, t_nocode, t_rev = (T(c, "ordinary account", 0.6), T(c, "no code", 3.0), T(c, "interface reverts", 5.0))
nobody = real("cmd/no-code.out", "← [Revert]")
addr = nobody.split()[-1]
assert addr.startswith("0x3bd5")
el = [code_window(snippet("test/Calls.t.sol", "ask-nobody"), y0=4, hls=[([0], t_rev, None, CORAL)])]
el.append(g("up", 0.2, pill(8, 100, 84, 34, "Shop", P, LW, 14, LW)))
el.append(g("fade", t_wrong, rect(232, 84, 120, 86, "none", 6, MUT, 2, True) + txt(292, 108, addr[:6] + "…" + addr[-4:], 12, LW, code=True)))
el.append(g("pop", t_nocode, bold(292, 142, "no code", 15, CORAL)))
el.append(arrow(98, 117, 224, 117, t_wrong + 0.4, LIME))
el.append(g("pop", t_rev, mark(210, 117, False, 13)))
el.append(g("up", t_rev, rect(8, 184, 344, 58, P, 8, CORAL) + txt(20, 207, "← [Revert] call to non-contract", 13, CORAL, "start", True)
            + txt(36, 229, "address " + addr[:12] + "…" + addr[-6:], 13, LW, "start", True)))
figs["NoCode"] = "".join(el)

# ---------- 15. Only payable functions take ether ----------
c = 15
t_attach, t_mark, t_refuse, t_never = (
    T(c, "Attach ether", 0.3), T(c, "not mark", 2.5), T(c, "compiler refuses", 4.0), T(c, "never reaches", 6.0))
lines = [l for l in read("fail/not-payable.sol").split("\n")]
i = next(k for k, l in enumerate(lines) if l.startswith("interface"))
shown = lines[i:i + 3] + [""] + ["// in the shop", next(l.strip() for l in lines if "bank.ping" in l)]
err = read("fail/not-payable.err").strip()
assert err == 'Cannot set option "value" on a non-payable function type.'
el = [code_window(shown, y0=4, hls=[([5], t_attach, t_mark, MID), ([1], t_mark, t_refuse, MID), ([5], t_refuse, None, CORAL)])]
el.append(g("up", t_refuse, rect(8, 162, 344, 82, P, 10, CORAL) + txt(20, 185, "Error: Cannot set option", 13, CORAL, "start", True)
            + txt(20, 207, '"value" on a non-payable', 13, LW, "start", True) + txt(20, 229, "function type.", 13, LW, "start", True)))
el.append(g("pop", t_never, pill(84, 256, 192, 32, "nothing is deployed", LIME, G, 14, code=False)))
figs["NotPayable"] = "".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*\sclass="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
