"""Generate the solidity-payments short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-payments/figures.py src/components/shorts/figures/solidity-payments
Code on the cards is sliced from src/Payments.sol (the // show: markers), which check.py compiles and tests.
Animation timings come from the narration's word timings (public/shorts/solidity-payments/audio/manifest.json).
Before the first narration the timings are placeholders, so run this again after `npm run narrate`.
"""
import json
import os
import re
import sys

OUT = sys.argv[1]
SLUG = "solidity-payments"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


_FAKE = {}


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration (the cover is card 1)."""
    if CARDS is None:  # placeholder: one second per call, in call order
        _FAKE[card] = _FAKE.get(card, 0) + 1.0
        return _FAKE[card]
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- code slices ----------
SOURCE = open(os.path.join(HERE, "src", "Payments.sol")).read().split("\n")


def snippet(name):
    a = next(i for i, l in enumerate(SOURCE) if l.strip() == f"// show:{name}")
    b = next(i for i, l in enumerate(SOURCE) if i > a and l.strip() == f"// end:{name}")
    lines = SOURCE[a + 1:b]
    pad = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return [l[pad:] for l in lines]


KEYWORDS = {"function", "external", "payable", "public", "for", "uint256", "address", "bool", "if", "revert",
            "receive", "mapping", "constructor", "return", "returns", "selfdestruct"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def colour(line, base=LW):
    """Split a code line into coloured tspans. Keywords lime, strings and comments muted."""
    parts = []
    for tok in re.findall(r'//.*|"[^"]*"|\w+|\s+|[^\w\s"]', line):
        col = MUT if tok.startswith(("//", '"')) else LIME if tok in KEYWORDS else base
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


# ---------- helpers ----------
def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight=None, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, weight=600)


def code(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, weight=600, code=True)


def swap(x, y, items, fs=14, anchor="middle"):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one.
    The first item (time None) is there from the start."""
    out = []
    for k, (v, t, col) in enumerate(items):
        el = code(x, y, v, fs, col, anchor)
        if t is not None:
            el = g("fade", t + 0.15, el)
        if k < len(items) - 1:
            el = g("out", items[k + 1][1], el)
        out.append(el)
    return "".join(out)


def caption(s, d, y=284, color=LIME, fs=15):
    return bold(180, y, s, fs, color, cls="fade", d=d)


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each layer removes one offset."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def box(x, y, w, h, fill=P, stroke=None, rx=10, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def coin(x, y, r=11, label="1"):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{LIME}" stroke="{G}" stroke-width="2"/>'
            + bold(x, y + 4.5, label, 13 if r >= 10 else 12, G))


def badge(x, y, ok, r=12):
    fill, ink, mark = (LIME, G, "✓") if ok else (CORAL, INK, "✗")
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>' + bold(x, y + 5, mark, 15, ink)


def person(x, y, color=LW):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="8" fill="{color}"/>'
            f'<path d="M{x - 14:g} {y + 26:g} a14 14 0 0 1 28 0 z" fill="{color}"/>')


def chip(x, y, w, s, fill=P, ink=LW, stroke=None, h=26, fs=13, is_code=False):
    return box(x, y, w, h, fill, stroke, 8, 2) + txt(x + w / 2, y + h / 2 + 4.5, s, fs, ink, weight=600, code=is_code)


def arrow(x1, y1, x2, y2, t, color=LW, w=3):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - 9 * math.cos(a - 0.55), y2 - 9 * math.sin(a - 0.55))
    h2 = (x2 - 9 * math.cos(a + 0.55), y2 - 9 * math.sin(a + 0.55))
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g} '
            f'M{h1[0]:.1f} {h1[1]:.1f} L{x2:g} {y2:g} L{h2[0]:.1f} {h2[1]:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def code_card(lines, y0, lh=19, fs=13, hl=(), x=8, w=344, stroke=MID, dots=True, appear=0.1):
    """A code window. hl: (first_line, n_lines, t_in, t_out or None, colour). Returns (svg, height, line_y)."""
    top = 26 if dots else 8
    h = top + len(lines) * lh + 6
    line_y = lambda i: y0 + top + 13 + i * lh
    out = [box(x, y0, w, h, P, stroke, 10, 2)]
    if dots:
        out += [f'<circle cx="{x + 16 + 12 * k}" cy="{y0 + 13}" r="3.5" fill="{c}"/>' for k, c in enumerate((CORAL, MUT, LIME))]
    for first, n, t_in, t_out, col in hl:
        r = box(x + 5, line_y(first) - 14, w - 10, n * lh, col, None, 4)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip(" "))
        out.append(g("fade", appear + 0.06 * i, f'<text class="code" x="{x + 10 + ind * fs * 0.6:g}" y="{line_y(i)}" '
                                                 f'font-size="{fs}">{colour(line.strip())}</text>'))
    return "".join(out), h, line_y


figs = {}

# ---------- 1. cover ----------
cov = [box(110, 22, 140, 86, P, LIME, 14), bold(180, 46, "contract", 15, LW),
       coin(150, 76, 15, "Ξ"), coin(180, 76, 15, "Ξ"), coin(210, 76, 15, "Ξ")]
for i, (x, name, ok) in enumerate(((62, "Alice", True), (180, "refuser", False), (298, "Carol", True))):
    col = LIME if ok else CORAL
    cov.append(arrow(180 + (i - 1) * 42, 114, x + (1 - i) * 18, 166, 0.5 + 0.25 * i, col))
    cov.append(g("up", 0.3 + 0.15 * i, box(x - 50, 172, 100, 76, P, col) + (person(x, 190) if ok else
                 code(x, 205, "{ }", 20, CORAL)) + bold(x, 240, name, 13, LW)))
    cov.append(g("pop", 1.1 + 0.25 * i, badge(x + 46, 176, ok)))
cov.append(caption("Push it, or let them pull?", 1.9, y=278))
figs["Cover"] = "".join(cov)

# ---------- 2. same payment, two results ----------
c = 2
t_person, t_arrive = T(c, "pays a person"), T(c, "money arrives")
t_wallet, t_fail, t_why = T(c, "It pays a smart"), T(c, "fails"), T(c, "Why")
s = [g("fade", 0.2, box(10, 70, 96, 150, P, MID) + bold(58, 96, "contract", 14, LW)
       + coin(36, 122, 12, "Ξ") + coin(58, 122, 12, "Ξ") + coin(80, 122, 12, "Ξ"))]
s.append(g("up", t_person, box(246, 28, 104, 92, P, MID) + person(298, 52) + bold(298, 106, "a person", 13, LW)))
s.append(g("up", t_wallet, box(246, 164, 104, 92, P, MID) + code(298, 202, "{ }", 24, LW)
           + bold(298, 224, "smart", 13, LW) + bold(298, 242, "wallet", 13, LW)))
s.append(arrow(112, 116, 238, 76, t_person, MUT, 2))
s.append(arrow(112, 178, 238, 210, t_wallet, MUT, 2))
# coin to the person
s.append(g("fade", t_person, walk(coin(228, 79, 14, "Ξ"), [(t_person + 0.3, -140, 42)])))
s.append(g("pop", t_arrive + 0.2, badge(346, 34, True, 13)))
# coin to the wallet, then back
s.append(g("fade", t_wallet, walk(coin(58, 178, 14, "Ξ"), [(t_wallet + 0.35, -170, -32), (t_fail, 170, 32)])))
s.append(g("pop", t_fail + 0.2, badge(346, 170, False, 13)))
s.append(g("pop", t_why, bold(176, 160, "?", 44, CORAL)))
s.append(caption("Same Ether. Why the difference?", t_why + 0.2))
figs["TwoResults"] = "".join(s)

# ---------- 3. three ways ----------
c = 3
t_tr, t_trf = T(c, "Transfer reverts"), T(c, "reverts")
t_se, t_false = T(c, "Send does"), T(c, "returns false")
t_ca, t_flag, t_check = T(c, "A low level"), T(c, "success flag"), T(c, "check it")
t_all = T(c, "All three")
rows = [("transfer", t_tr, t_trf, "on failure: reverts", CORAL, INK),
        ("send", t_se, t_false, "on failure: returns false", MUT, G),
        ("call", t_ca, t_flag, "on failure: ok is false", LIME, G)]
s = []
for i, (name, t_row, t_out, outcome, fill, ink) in enumerate(rows):
    y = 8 + i * 78
    s.append(g("fade", 0.2 + 0.2 * i, box(8, y, 344, 68, P, MID) + f'<text class="code" x="18" y="{y + 24}" font-size="13">{colour(snippet(name)[0])}</text>'))
    s.append(during(t_row, (t_se, t_ca, t_all)[i], box(8, y, 344, 68, "none", LW)))
    s.append(g("pop", t_out, chip(18, y + 34, 210, outcome, fill, ink)))
s.append(g("pop", t_check, chip(238, 8 + 2 * 78 + 34, 104, "check ok", P, LIME, LIME)))
s.append(g("up", t_all, box(30, 246, 300, 46, MID, None, 10) + code(180, 265, "receive()", 14, LIME)
           + txt(180, 283, "runs the receiver's code, all three", 13, LW)))
figs["ThreeWays"] = "".join(s)

# ---------- 4. the fuel tank ----------
c = 4
t_tiny, t_log, t_save = T(c, "tiny"), T(c, "write a log"), T(c, "save a number")
t_call, t_all = T(c, "A call"), T(c, "nearly all")
s = [bold(180, 20, "gas handed to the receiver", 14, LW, cls="fade", d=0.2),
     bold(14, 52, "transfer and send", 13, CORAL, "start", cls="fade", d=0.3),
     g("fade", 0.3, box(12, 60, 336, 30, P, MID, 8)),
     g("pop", t_tiny, box(16, 64, 26, 22, CORAL, None, 5)),
     g("fade", t_tiny + 0.2, txt(52, 80, "tiny and fixed", 13, MUT, "start")),
     g("up", t_log, chip(12, 100, 160, "write a log  ✓", P, LIME, LIME, 34)),
     g("up", t_save, g("shake", t_save + 0.6, chip(188, 100, 160, "save a number  ✗", P, CORAL, CORAL, 34))),
     bold(14, 176, "call", 13, LIME, "start", cls="fade", d=t_call),
     g("fade", t_call, box(12, 184, 336, 30, P, MID, 8)),
     f'<rect class="grow" style="--d:{t_all:.2f}s" x="16" y="188" width="320" height="22" rx="5" fill="{LIME}"/>',
     g("fade", t_all + 0.7, bold(176, 204, "nearly all that is left", 13, G)),
     g("up", t_all + 1.0, chip(12, 224, 336, "save a number, and much more  ✓", P, LIME, LIME, 34)),
     caption("A small allowance, or nearly all", t_all + 1.4)]
figs["FuelTank"] = "".join(s)

# ---------- 5. the wallet runs out ----------
c = 5
t_wallet, t_adds = T(c, "contract wallet"), T(c, "adds each")
t_tr, t_little, t_fails = T(c, "Transfer gives"), T(c, "too little"), T(c, "payment fails")
t_call, t_thru = T(c, "with a call"), T(c, "goes through")
card, h, ly = code_card(snippet("wallet"), 6, lh=20, hl=[(1, 1, t_adds, None, MID)], w=344)
s = [card]
# fuel: four small cells that run out one by one
s.append(g("fade", t_tr, bold(14, 118, "gas from transfer", 13, LW, "start")))
for k in range(4):
    x = 150 + k * 24
    s.append(g("fade", t_tr, box(x, 104, 20, 18, P, MID, 4, 1.5)))
    s.append(during(t_tr + 0.1, t_little + 0.22 * (3 - k), box(x + 3, 107, 14, 12, LIME, None, 2)))
s.append(g("pop", t_little + 0.95, bold(302, 118, "empty", 14, CORAL)))
s.append(g("fade", t_tr, box(8, 132, 344, 88, P, CORAL, 10, 2)))
s.append(g("fade", t_tr + 0.2, code(18, 152, "SmartWallet::receive()", 13, LW, "start")))
s.append(g("fade", t_little + 0.95, code(34, 172, "← [OutOfGas] EvmError: OutOfGas", 13, CORAL, "start")))
s.append(g("fade", t_fails, code(18, 192, "← [Revert] EvmError: Revert", 13, CORAL, "start")))
s.append(g("fade", t_fails + 0.2, bold(18, 212, "transfer: nothing arrives", 13, CORAL, "start")))
s.append(g("up", t_call, box(8, 232, 344, 60, P, LIME, 10, 2) + code(18, 255, 'call{value: 1 ether}("")', 13, LW, "start")
           + txt(18, 278, "received", 13, MUT, "start")))
s.append(g("up", t_call, g("out", t_thru, code(84, 278, "0", 14, MUT, "start"))))
s.append(g("fade", t_thru + 0.15, code(84, 278, "1 ether", 14, LIME, "start")))
s.append(g("pop", t_thru, badge(328, 262, True, 13)))
figs["WalletWalk"] = "".join(s)

# ---------- 6. the compiler warns ----------
c = 6
t_comp, t_warn, t_dep = T(c, "Compile"), T(c, "warning"), T(c, "deprecated")
t_use, t_check = T(c, "Send Ether with"), T(c, "check the flag")
s = [g("up", 0.2, box(8, 8, 344, 62, P, MID, 10, 2)
       + f'<text class="code" x="18" y="32" font-size="13">{colour(snippet("transfer")[0])}</text>'
       + f'<text class="code" x="18" y="56" font-size="13">{colour(snippet("send")[0])}</text>')]
s.append(g("up", t_warn, box(8, 80, 344, 100, P, CORAL, 10, 2)
           + code(18, 102, "Warning (9207): 'transfer' is", 13, CORAL, "start")
           + code(18, 122, "deprecated and scheduled for", 13, CORAL, "start")
           + code(18, 142, "removal. Use 'call{value:", 13, CORAL, "start")
           + code(18, 162, "<amount>}(\"\")' instead.", 13, CORAL, "start")))
s.append(g("pop", t_dep, chip(248, 150, 96, "'send' too", CORAL, INK)))
for y in (27, 51):
    w = 8 * len(snippet("transfer" if y == 27 else "send")[0])
    s.append(f'<path class="draw" style="--d:{t_dep:.2f}s" pathLength="1" d="M16 {y} H{18 + w}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
s.append(g("up", t_use, box(8, 192, 344, 62, P, LIME, 10, 2)
           + f'<text class="code" x="18" y="216" font-size="13">{colour(snippet("call")[0])}</text>'))
s.append(g("fade", t_check, f'<text class="code" x="18" y="240" font-size="13">{colour(snippet("call")[1])}</text>'))
s.append(g("pop", t_check + 0.3, badge(334, 240, True)))
s.append(caption("Use call, and check the flag", t_check + 0.5))
figs["DeprecatedWarning"] = "".join(s)

# ---------- 7. three winners ----------
c = 7
t_three, t_second, t_rej = T(c, "three winners"), T(c, "second winner"), T(c, "rejects")
t_flag, t_who = T(c, "checks every"), T(c, "Who")
card, h, ly = code_card(snippet("push"), 6, lh=19, hl=[(5, 1, t_flag, None, MID)])
s = [card]
WIN = ((60, "Alice"), (180, "refuser"), (300, "Carol"))
for i, (x, name) in enumerate(WIN):
    y = 6 + h + 8
    s.append(g("pop", t_three + 0.2 * i, box(x - 48, y, 96, 72, P, MID)
               + (code(x, y + 33, "{ }", 18, LW) if i == 1 else person(x, y + 16)) + bold(x, y + 62, name, 13, LW)))
    if i == 1:
        s.append(g("fade", t_second, box(x - 48, y, 96, 72, "none", CORAL)))
        s.append(g("pop", t_rej, badge(x + 44, y + 4, False)))
    s.append(g("pop", t_who + 0.15 * i, f'<circle cx="{x - 34}" cy="{y + 18}" r="11" fill="{LW}"/>' + bold(x - 34, y + 23, "?", 15, G)))
figs["ThreeWinners"] = "".join(s)

# ---------- 9. walk the loop ----------
c = 9
t_walk, t_first, t_paid = T(c, "Walk"), T(c, "first winner"), T(c, "is paid")
t_second, t_rej, t_false = T(c, "second rejects"), T(c, "rejects"), T(c, "returns false")
t_rev, t_back, t_third = T(c, "we revert"), T(c, "takes back"), T(c, "third never")
card, h, ly = code_card(snippet("push"), 4, lh=18, dots=False, hl=[
    (1, 1, t_walk, t_first, MID),
    (3, 2, t_first, t_false, MID),
    (5, 1, t_false, None, "#5a2f28")])
s = [card]
TOP = h + 12  # 4 + h + 8
AX = ((146, "Alice"), (230, "refuser"), (314, "Carol"))
s.append(box(6, TOP + 28, 92, 82, P, MID) + bold(52, TOP + 48, "contract", 13, LW))
s.append(swap(52, TOP + 98, [("3 ether", None, LIME), ("2 ether", t_first + 0.3, LW), ("3 ether", t_back + 0.45, CORAL)], 14))
for i, (x, name) in enumerate(AX):
    s.append(box(x - 39, TOP + 28, 78, 82, P, CORAL if i == 1 else MID)
             + (code(x, TOP + 58, "{ }", 16, LW) if i == 1 else f'<g>{person(x, TOP + 41)}</g>')
             + bold(x, TOP + 82, name, 13, LW))
s.append(swap(146, TOP + 102, [("0", None, MUT), ("1 ether", t_paid + 0.2, LIME), ("0", t_back + 0.45, CORAL)], 14))
s.append(code(230, TOP + 102, "0", 14, MUT))
s.append(code(314, TOP + 102, "0", 14, MUT))
# the ring marks who "to" is
for x, t_in, t_out in ((146, t_first, t_second), (230, t_second, None)):
    r = box(x - 42, TOP + 25, 84, 88, "none", LW, 12) + bold(x, TOP + 18, "to", 13, LW)
    s.append(during(t_in, t_out, r) if t_out else g("fade", t_in, r))
# coin one: contract to Alice, then back again
s.append(during(t_first, t_paid + 0.35, walk(coin(146, TOP + 62, 12), [(t_first + 0.2, -76, 0)])))
s.append(during(t_back, t_back + 0.55, walk(coin(70, TOP + 62, 12), [(t_back + 0.05, 76, 0)])))
# coin two: out to the refuser, bounces back
c2 = walk(coin(70, TOP + 62, 12), [(t_second, -160, 0), (t_rej + 0.6, 160, 0)])
s.append(during(t_second - 0.05, t_rej + 1.1, c2))
s.append(g("pop", t_rej + 0.2, badge(266, TOP + 30, False, 11)))
s.append(g("pop", t_rev, chip(248, 10, 98, "PayFailed", CORAL, INK, None, 26, 13, True)))
s.append(g("fade", t_third, f'<rect x="275" y="{TOP + 28}" width="78" height="82" rx="10" fill="{G}" fill-opacity="0.65"/>'))
s.append(g("pop", t_third + 0.1, chip(277, TOP + 87, 74, "no turn", CORAL, INK, None, 22)))
figs["LoopWalk"] = "".join(s)

# ---------- 10. stuck ----------
c = 10
t_try, t_every = T(c, "Trying again"), T(c, "every time")
t_block, t_dos = T(c, "block everyone"), T(c, "denial of service")
t_ign, t_left, t_norec = T(c, "Ignoring"), T(c, "left behind"), T(c, "no record")
s = []
step = max(0.35, (t_every - t_try) / 2)
for k in range(3):
    y = 8 + k * 32
    t = 0.3 if k == 0 else t_try + (k - 1) * step
    s.append(g("up", t, box(8, y, 232, 26, P, MID, 8, 2) + code(18, y + 18, f"payAll()  try {k + 1}", 13, LW, "start")))
    s.append(g("pop", t + 0.25, badge(221, y + 13, False, 10)))
s.append(g("fade", 0.3, box(252, 8, 100, 90, P, MID) + code(302, 89, "3 ether", 13, LW)))
s.append(g("fade", t_block, box(252, 8, 100, 90, "none", CORAL)
           + f'<path d="M287 42 v-8 a15 15 0 0 1 30 0 v8" fill="none" stroke="{CORAL}" stroke-width="5"/>'
           + box(280, 40, 44, 28, CORAL, None, 6)))
s.append(g("pop", t_dos, chip(60, 110, 240, "denial of service", CORAL, INK, None, 32, 15)))
s.append(g("up", t_ign, box(8, 156, 344, 106, P, MID)
           + txt(18, 177, "skip the check instead?", 13, MUT, "start")
           + f'<text class="code" x="18" y="200" font-size="13">{colour(snippet("skip")[0])}</text>'))
s.append(g("pop", t_left, coin(40, 234, 14, "Ξ") + bold(64, 239, "stays in the contract", 13, LW, "start")))
s.append(g("pop", t_norec, chip(236, 221, 106, "owed to: ?", CORAL, INK)))
s.append(caption("One bad receiver, everyone waits", t_norec + 0.5, color=CORAL))
figs["StuckPayout"] = "".join(s)

# ---------- 11. the ledger ----------
c = 11
t_wait = T(c, "waits until")
t_writes, t_owed, t_nothing = T(c, "writes down"), T(c, "is owed"), T(c, "sends nothing")
# the coat check: a rail, coats and tickets
coats = []
for k, x in enumerate((110, 180, 250)):
    fill = (LW, MUT, LW)[k]
    coats.append(f'<path d="M{x} 20 v12" stroke="{MUT}" stroke-width="2.5"/>'
                 f'<path d="M{x - 8} 32 L{x - 22} 40 L{x - 30} 76 L{x - 20} 79 L{x - 16} 60 L{x - 17} 90 H{x + 17} '
                 f'L{x + 16} 60 L{x + 20} 79 L{x + 30} 76 L{x + 22} 40 L{x + 8} 32 L{x} 48 Z" fill="{fill}"/>'
                 f'<path d="M{x} 48 V90" stroke="{G}" stroke-width="2"/>')
s = [during(0.3, t_writes - 0.15, g("fade", 0.3, f'<path d="M70 20 H290" stroke="{MUT}" stroke-width="4" stroke-linecap="round"/>' + "".join(coats))
            + "".join(g("pop", t_wait + 0.2 * k, chip(x - 27, 92, 54, f"#{k + 1}", WHITE, G)) for k, x in enumerate((110, 180, 250)))
            + caption("Collect when you like", t_wait, y=152))]
ledger = snippet("ledger")
card2 = (box(8, 8, 344, 54, P, MID, 10, 2)
         + f'<text class="code" x="18" y="30" font-size="13">{colour(ledger[0])}</text>'
         + f'<text class="code" x="18" y="52" font-size="13">{colour(ledger[-2].strip())}</text>')
s.append(g("fade", t_writes, card2))
s.append(g("fade", t_writes + 0.2, box(8, 72, 344, 138, P, LIME, 10, 2) + bold(30, 96, "who", 13, MUT, "start") + bold(330, 96, "owed", 13, MUT, "end")
           + f'<path d="M20 106 H340" stroke="{MID}" stroke-width="2"/>'))
for k, name in enumerate(("Alice", "refuser", "Carol")):
    y = 130 + k * 30
    t = t_writes + 0.45 + k * max(0.3, (t_owed - t_writes) / 3)
    s.append(g("up", t, bold(30, y, name, 14, LW, "start") + code(330, y, "1 ether", 14, LIME, "end")))
s.append(g("fade", t_writes, box(90, 222, 180, 46, P, MID) + bold(130, 250, "contract", 13, LW)
           + coin(188, 245, 12, "Ξ") + coin(216, 245, 12, "Ξ") + coin(244, 245, 12, "Ξ")))
s.append(caption("Nothing is sent yet", t_nothing))
figs["OwedLedger"] = "".join(s)

# ---------- 12. withdraw ----------
c = 12
t_look, t_next, t_zero = T(c, "First"), T(c, "Next"), T(c, "to zero")
t_send, t_check, t_part = T(c, "Then send"), T(c, "check the flag"), T(c, "short on reentrancy")
card, h, ly = code_card(snippet("withdraw"), 4, lh=19, dots=False, hl=[
    (1, 2, t_look, t_next, MID),
    (3, 1, t_next, t_send, MID),
    (4, 2, t_send, t_check, MID),
    (6, 1, t_check, t_part, MID),
    (3, 3, t_part, None, MID)])
s = [card]
Y = 4 + h + 10
s.append(box(8, Y, 132, 62, P, MID) + code(74, Y + 22, "owed[to]", 13, LW))
s.append(swap(74, Y + 48, [("1 ether", None, LIME), ("0", t_zero, MUT)], 15))
s.append(box(150, Y, 90, 62, P, MID) + bold(195, Y + 20, "contract", 13, LW))
s.append(g("out", t_send + 0.2, coin(195, Y + 42, 12)))
s.append(box(250, Y, 102, 62, P, MID) + bold(301, Y + 20, "caller", 13, LW))
s.append(g("out", t_send + 0.7, code(301, Y + 48, "0", 14, MUT)))
s.append(g("fade", t_send + 0.2, walk(coin(301, Y + 43, 12), [(t_send + 0.35, -106, 0)])))
s.append(g("pop", t_check + 0.3, badge(344, Y + 4, True, 11)))
# the order note
s.append(g("up", t_part, chip(8, Y + 74, 344, "the order matters: see reentrancy", MID, LIME, LIME, 34, 14)))
figs["WithdrawWalk"] = "".join(s)

# ---------- 13. each one collects ----------
c = 13
t_al, t_alp = T(c, "Alice withdraws"), T(c, "gets paid")
t_stub, t_fail, t_rest = T(c, "stubborn"), T(c, "payment fails"), T(c, "restored")
t_car, t_carp = T(c, "Carol withdraws"), T(c, "gets paid", 1)
t_price = T(c, "each person")
s = [bold(30, 20, "who", 13, MUT, "start"), bold(152, 20, "owed", 13, MUT), bold(300, 20, "their wallet", 13, MUT)]
for k, name in enumerate(("Alice", "refuser", "Carol")):
    y = 32 + k * 68
    s.append(box(8, y, 344, 56, P, CORAL if k == 1 else MID) + bold(22, y + 33, name, 14, LW, "start"))
    # owed column and wallet column
    if k == 1:
        s.append(swap(152, y + 33, [("1 ether", None, LIME), ("0", t_stub + 0.4, MUT), ("1 ether", t_rest, LIME)], 14))
        s.append(code(300, y + 33, "0", 14, MUT))
        s.append(during(t_stub + 0.4, t_fail + 0.75, walk(coin(186, y + 28, 11), [(t_stub + 0.6, -92, 0), (t_fail + 0.2, 92, 0)])))
        s.append(g("pop", t_fail, badge(342, y + 6, False, 11)))
    else:
        t0, t1 = (t_al, t_alp) if k == 0 else (t_car, t_carp)
        s.append(swap(152, y + 33, [("1 ether", None, LIME), ("0", t0 + 0.3, MUT)], 14))
        s.append(g("out", t1, code(300, y + 33, "0", 14, MUT)))
        s.append(g("fade", t0 + 0.2, walk(coin(300, y + 28, 12), [(t0 + 0.4, -114, 0)])))
        s.append(g("pop", t1 + 0.1, badge(342, y + 6, True, 11)))
for k in range(3):
    y = 32 + k * 68
    s.append(g("pop", t_price + 0.2 * k, chip(194, y + 15, 48, "tx", LW, G, None, 26)))
s.append(caption("Own transaction, own result", t_price + 0.6))
figs["EachCollects"] = "".join(s)

# ---------- 14. side doors ----------
c = 14
t_all, t_self, t_push = T(c, "Your code"), T(c, "self destructing"), T(c, "pushes")
t_block, t_fees, t_neither = T(c, "block producer"), T(c, "receive fees"), T(c, "Neither")
s = [box(104, 66, 152, 160, P, LW) + bold(180, 90, "your contract", 14, LW)]
s.append(g("fade", t_all, box(128, 180, 104, 40, G, LIME, 6, 2) + code(180, 205, "receive()", 13, LIME)
           + txt(180, 244, "front door: your code decides", 13, MUT)))
s.append(txt(180, 120, "balance", 13, MUT))
s.append(swap(180, 140, [("1 ether", None, LW), ("more", t_push + 0.6, LIME), ("even more", t_fees + 0.5, LIME)], 15))
s.append(txt(180, 164, "books: 1 ether", 13, MUT))
# left door: self destruct
s.append(g("up", t_self, box(6, 20, 92, 62, P, CORAL) + code(52, 45, "self", 13, CORAL) + code(52, 65, "destruct", 13, CORAL)))
s.append(arrow(52, 88, 100, 128, t_push, CORAL))
s.append(during(t_push, t_push + 1.0, walk(coin(112, 138, 13, "Ξ"), [(t_push + 0.2, -60, -68)])))
# right door: fees
s.append(g("up", t_block, box(262, 20, 92, 62, P, LIME) + bold(308, 45, "block", 13, LIME) + bold(308, 65, "producer", 13, LIME)))
s.append(arrow(308, 88, 260, 128, t_fees, LIME))
s.append(during(t_fees, t_fees + 0.9, walk(coin(248, 138, 13, "Ξ"), [(t_fees + 0.15, 60, -68)])))
s.append(g("pop", t_neither, chip(76, 254, 208, "none of your code ran", CORAL, INK, None, 30, 14)))
figs["SideDoors"] = "".join(s)

# ---------- 15. strict balance ----------
c = 15
t_jar, t_own = T(c, "This jar"), T(c, "own total")
t_force, t_wei = T(c, "forces"), T(c, "one wei")
t_rev, t_keep = T(c, "close reverts"), T(c, "Keep your")
card, h, ly = code_card(snippet("strict"), 4, lh=18, dots=False, hl=[
    (1, 1, t_own, t_rev, MID),
    (2, 1, t_rev, None, "#5a2f28")])
s = [card]
Y = 4 + h + 12
s.append(g("fade", t_jar, box(8, Y, 130, 66, P, MID) + txt(73, Y + 22, "total", 13, MUT) + code(73, Y + 49, "1 ether", 15, LW)))
s.append(g("fade", t_jar, box(194, Y, 158, 66, P, MID) + txt(273, Y + 22, "balance", 13, MUT)))
s.append(g("fade", t_jar, swap(273, Y + 49, [("1 ether", None, LW), ("1 ether + 1 wei", t_wei + 0.4, CORAL)], 14)))
s.append(g("fade", t_jar, g("out", t_wei + 0.4, bold(166, Y + 41, "=", 26, LIME))))
s.append(g("pop", t_wei + 0.55, bold(166, Y + 41, "≠", 30, CORAL)))
s.append(during(t_force, t_wei + 0.75, walk(coin(336, Y + 6, 13, "1w"), [(t_wei, 0, -96)])))
s.append(g("pop", t_rev + 0.2, chip(92, Y + 76, 176, "BooksOff()  forever", CORAL, INK, None, 28, 13, True)))
s.append(caption("Trust your books, not the balance", t_keep, y=292, fs=14))
figs["StrictBalance"] = "".join(s)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written; timings:", "narration" if CARDS else "placeholder")
