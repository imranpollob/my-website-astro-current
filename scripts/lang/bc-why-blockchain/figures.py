"""Generate the bc-why-blockchain short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-why-blockchain/figures.py src/components/shorts/figures/bc-why-blockchain
Balances and node verdicts come from sims/double_spend.py, which scripts/lang/check.py runs.
Animation timings come from the narration's word timings in
public/shorts/bc-why-blockchain/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import double_spend as sim  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-why-blockchain"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NAMES = ("Mallory", "Bob", "Carol")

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


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    """A line that draws itself from (x1, y1) to (x2, y2), then gets a head."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 9 * ux - 5 * uy, y2 - 9 * uy + 5 * ux)
    b = (x2 - 9 * ux + 5 * uy, y2 - 9 * uy - 5 * ux)
    head = line(f"M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}", color, w)
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def person(x, y, name, color=LW, fs=14):
    """Head and shoulders with a name under it. (x, y) is the centre of the head."""
    return (circle(x, y, 13, color) + f'<path d="M{x - 23:g} {y + 39:g} q0 -23 23 -23 q23 0 23 23 z" fill="{color}"/>'
            + bold(x, y + 57, name, fs))


def coin(x, y, r=17, dashed=False, label="1", fs=17):
    if dashed:
        return circle(x, y, r, "none", MUT, 2.5, True) + bold(x, y + fs * 0.36, label, fs, MUT)
    return circle(x, y, r, LIME) + circle(x, y, r - 4.5, "none", G, 1.5) + bold(x, y + fs * 0.36, label, fs, G)


def note(x, y, w, h, s, kind, fs=13):
    """A payment message. kind: 'bob' (light) or 'carol' (dark with a light edge)."""
    fill, ink, edge = (LW, G, LW) if kind == "bob" else (P, LW, LW)
    return rect(x, y, w, h, fill, 7, edge) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def tick(x, y, fs=18):
    return bold(x, y, "\u2713", fs, LIME)


def cross(x, y, fs=18):
    return bold(x, y, "\u2717", fs, CORAL)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    g("fade", 0.1, person(180, 34, "Mallory")),
    g("pop", 0.4, coin(228, 46, 18)),
    arrow(146, 92, 76, 168, 0.6),
    arrow(214, 92, 284, 168, 0.6),
    g("pop", 1.0, note(56, 108, 100, 30, "yours, Bob", "bob")),
    g("pop", 1.2, note(204, 108, 100, 30, "yours, Carol", "carol")),
    g("fade", 0.3, person(62, 190, "Bob")),
    g("fade", 0.3, person(298, 190, "Carol")),
    g("pop", 1.6, coin(180, 214, 24, True, "?", 24)),
    cap("One coin. Two promises.", 2.0),
])

# ---------- 2 the hook ----------
t_own, t_bob, t_same, t_wait = (T(2, "owns", 0.6), T(2, "sends Bob", 2.2), T(2, "same moment", 5), T(2, "Both wait", 8))
figs["CoinPromises"] = "\n".join([
    g("fade", 0.2, person(180, 30, "Mallory")),
    g("pop", t_own, coin(230, 42, 18)),
    g("fade", 0.3, person(62, 188, "Bob")),
    g("fade", 0.3, person(298, 188, "Carol")),
    arrow(146, 90, 76, 166, t_bob, MID, 3),
    move(t_bob, t_bob + 0.2, 24, -32, note(44, 128, 130, 34, "this coin is yours", "bob", 12)),
    arrow(214, 90, 284, 166, t_same, MID, 3),
    move(t_same, t_same + 0.2, -24, -32, note(186, 128, 130, 34, "this coin is yours", "carol", 12)),
    g("pop", t_wait, coin(130, 208, 18, True, "?", 18)),
    g("pop", t_wait + 0.25, coin(230, 208, 18, True, "?", 18)),
    cap("One coin, two claims.", t_wait + 0.7, color=CORAL),
])


# ---------- 4 the bank ----------
def bal_rows(x, y, w, steps, lh=30, fs=15):
    """A balance table. steps: list of (time, balances); the first is shown from the start."""
    out = []
    for i, n in enumerate(NAMES):
        yy = y + i * lh
        out.append(txt(x + 12, yy, n, fs, LW, "start"))
        for k, (t, bal) in enumerate(steps):
            v = bold(x + w - 16, yy, str(bal[n]), fs + 2, LIME if k and bal[n] != steps[k - 1][1][n] else LW, "end")
            last = k == len(steps) - 1
            changes = not last and steps[k + 1][1][n] != bal[n]
            prev_same = k > 0 and steps[k - 1][1][n] == bal[n]
            if prev_same:
                continue
            nxt = next((steps[j][0] for j in range(k + 1, len(steps)) if steps[j][1][n] != bal[n]), None)
            out.append(during(t, nxt, v) if nxt is not None else g("fade", t, v))
    return "".join(out)


t_led, t_one, t_first, t_second, t_ref = (T(4, "ledger", 1.5), T(4, "one at a time", 3.5), T(4, "goes through", 6),
                                          T(4, "payment to Carol", 7.5), T(4, "refused", 10))
AFTER_BOB, VERD = sim.BOB_FIRST
assert VERD == [True, False]
figs["BankList"] = "\n".join([
    g("fade", 0.2, rect(80, 96, 200, 140, P, 14, LW) + bold(180, 122, "bank ledger", 14, LIME)
      + line("M94 132 H266", MID, 2)),
    bal_rows(92, 156, 184, [(0.4, sim.START), (t_first, AFTER_BOB)]),
    g("pop", t_led, txt(180, 255, "who owns what", 13, MUT)),
    move(t_one, t_one + 0.15, -90, 0, note(96, 14, 110, 30, "1. pay Bob", "bob")),
    move(t_one + 0.3, t_one + 0.45, 90, 0, note(96, 54, 110, 30, "2. pay Carol", "carol")),
    g("pop", t_first, tick(232, 36, 22) + txt(250, 34, "accepted", 13, LIME, "start")),
    g("pop", t_ref, cross(232, 76, 22) + txt(250, 74, "refused", 13, CORAL, "start")),
    cap("One list, one order.", t_ref + 0.8),
])

# ---------- 5 the keeper ----------
t_trust, t_pass, t_rev, t_dep = (T(5, "trusts", 1), T(5, "passes through", 3), T(5, "reverse", 5), T(5, "depends", 7.5))


def bank(x, y, color):
    """A small bank building, 96 wide."""
    cols = "".join(rect(x + 12 + 21 * i, y + 30, 9, 40, color, 2) for i in range(4))
    return (f'<path d="M{x:g} {y + 24:g} L{x + 48:g} {y:g} L{x + 96:g} {y + 24:g} Z" fill="{color}"/>'
            + cols + rect(x, y + 74, 96, 10, color, 3))


USERS = [(44, 36, "Alice"), (316, 36, "Mallory"), (44, 172, "Bob"), (316, 172, "Carol")]
ends = [((70, 62), (124, 100)), ((290, 62), (236, 100)), ((70, 180), (124, 146)), ((290, 180), (236, 146))]
keeper = [g("fade", 0.2, "".join(person(x, y, n, LW, 13) for x, y, n in USERS))]
keeper.append(g("fade", 0.3, bank(132, 84, LW)))
keeper.append(during(t_trust, t_dep, rect(122, 76, 116, 100, "none", 14, LIME, 2.5)))
keeper += [g("out", t_dep + 0.2, arrow(a[0], a[1], b[0], b[1], t_pass + 0.15 * i, LW, 2.5)) for i, (a, b) in enumerate(ends)]
keeper += [
    during(t_rev, t_dep, pill(110, 192, 140, 32, "\u21ba payment undone", P, CORAL, CORAL, 13)),
    g("fade", t_dep, bank(132, 84, CORAL) + cross(180, 72, 30)),
    g("fade", t_dep + 0.3, "".join(line(f"M{a[0]} {a[1]} L{b[0]} {b[1]}", MID, 2.5, True) for a, b in ends)),
    cap("One keeper, one point of failure.", t_dep + 0.6, color=CORAL),
]
figs["SingleKeeper"] = "\n".join(keeper)

# ---------- 6 everyone gets a copy ----------
t_many, t_node, t_club, t_lost, t_rem = (T(6, "many computers", 1), T(6, "called a node", 4), T(6, "club", 6),
                                         T(6, "lost", 9), T(6, "others remain", 10))


def laptop(x, y, bal, edge=LW):
    """A computer holding the ledger, 92 wide."""
    out = [rect(x, y, 92, 70, P, 8, edge)]
    for i, n in enumerate(NAMES):
        out.append(txt(x + 8, y + 20 + 20 * i, n, 12, LW, "start") + bold(x + 84, y + 20 + 20 * i, str(bal[n]), 13, LW, "end"))
    out.append(rect(x - 8, y + 73, 108, 6, edge, 3))
    return "".join(out)


SPOTS = [(16, 14), (134, 14), (252, 14), (64, 140), (204, 140)]
copy = [during(0.3, t_many + 0.2, laptop(134, 78, sim.START, LIME) + bold(180, 178, "one keeper\u2019s list", 13, MUT))]
for i, (x, y) in enumerate(SPOTS):
    copy.append(move(t_many + 0.1 * i, t_many + 0.2 + 0.1 * i, 134 - x, 78 - y, laptop(x, y, sim.START)))
copy += [
    g("pop", t_node, bold(180, 240, "each computer: a node", 14, LIME)),
    g("fade", t_lost, g("shake", t_lost, rect(252, 14, 92, 70, CORAL, 8) + bold(298, 58, "\u2717 lost", 16, INK)
                        + rect(244, 87, 108, 6, CORAL, 3))),
]
copy += [g("pop", t_rem + 0.12 * i, circle(x + 90, y + 2, 11, LIME) + bold(x + 90, y + 7, "\u2713", 13, G))
         for i, (x, y) in enumerate(SPOTS) if i != 2]
copy.append(cap("Many copies, no single keeper.", t_rem + 0.8))
figs["CopyForAll"] = "\n".join(copy)

# ---------- 7 signatures ----------
t_prove, t_two, t_same, t_both = (T(7, "proves", 2.6), T(7, "two different", 6),
                                         T(7, "same coin", 7.5), T(7, "Both signatures", 9))


def signed(x, who, kind, t):
    body = g("up", 0.3, note(x, 30, 146, 80, "", kind) + bold(x + 73, 62, "pay " + who, 17, G if kind == "bob" else LW)
             + txt(x + 73, 82, "signed by Mallory", 13, G if kind == "bob" else MUT))
    seal = g("pop", t, circle(x + 73, 112, 17, LIME, G, 3) + bold(x + 73, 118, "\u2713", 18, G))
    return body + seal


figs["SignedTwice"] = "\n".join([
    signed(16, "Bob", "bob", t_prove),
    signed(198, "Carol", "carol", t_prove + 0.3),
    arrow(166, 204, 100, 140, t_two, MID, 3),
    arrow(194, 204, 260, 140, t_two + 0.2, MID, 3),
    g("pop", t_same, coin(180, 222, 22) + txt(214, 227, "the same coin", 13, LW, "start")),
    g("pop", t_both, rect(12, 26, 154, 108, "none", 10, CORAL, 3) + rect(194, 26, 154, 108, "none", 10, CORAL, 3)),
    cap("Two valid signatures, one coin.", t_both + 0.5, color=CORAL),
])

# ---------- 8 the copies disagree ----------
t_send, t_some, t_oth, t_keep, t_ref, t_dbl = (T(8, "both payments", 1), T(8, "Some nodes", 3), T(8, "others", 5),
                                               T(8, "keeps the first", 7), T(8, "refuses", 8.5), T(8, "double spending", 11))


def npos(x, row):
    return 40 + x * 2.8, 92 + row * 88


net = [g("fade", 0.2, "".join(line(f"M{npos(*sim.NODES[i])[0]:g} {npos(*sim.NODES[i])[1]:g} L{npos(*sim.NODES[i + 1])[0]:g} {npos(*sim.NODES[i + 1])[1]:g}", MID, 2.5)
                              for i in range(len(sim.NODES) - 1)))]
net.append(g("fade", t_send, note(8, 10, 92, 30, "pay Bob", "bob") + note(260, 10, 92, 30, "pay Carol", "carol")))
net.append(g("fade", 0.3, "".join(rect(x - 25, y - 22, 50, 44, P, 10, MUT) + txt(x, y + 5, f"node {i + 1}", 12, MUT)
                             for i, (x, y) in enumerate(npos(*n) for n in sim.NODES))))
for i, (n, who) in enumerate(zip(sim.NODES, sim.WINNER)):
    x, y = npos(*n)
    bob = who == "Bob"
    order = i if bob else len(sim.NODES) - 1 - i
    t_hit = (t_some if bob else t_oth) + 0.35 * order
    src = (54, 40) if bob else (306, 40)
    dot = circle(x, y, 9, LW if bob else P, LW, 2.5)
    net.append(during(t_hit - 0.55, t_hit + 0.2, g("move", t_hit - 0.45, dot, f";--dx:{src[0] - x:g}px;--dy:{src[1] - y:g}px")))
    fill, ink = (LW, G) if bob else (P, LW)
    net.append(g("pop", t_hit, rect(x - 25, y - 22, 50, 44, fill, 10, LW) + bold(x, y - 2, who, 14, ink)
                 + txt(x, y + 15, "got it", 12, ink)))
    net.append(g("pop", t_ref + 0.08 * i, circle(x + 14, y - 23, 9, CORAL) + bold(x + 14, y - 18, "\u2717", 13, INK)))
net += [
    g("fade", t_ref + 0.6, txt(180, 222, "\u2717 = the second payment, refused", 13, MUT)),
    g("fade", t_dbl, line("M180 58 V206", CORAL, 3, True)),
    cap("Double spend: the copies disagree.", t_dbl + 0.4, y=260, color=CORAL),
]
figs["CopiesDisagree"] = "\n".join(net)

# ---------- 9 two orders (the walk) ----------
t_start, t_bf, t_bg, t_cr, t_cf, t_cg, t_br, t_end = (T(9, "Start", 0.3), T(9, "Bob's payment first", 3), T(9, "Bob gets it", 4.5),
                                                      T(9, "Carol's is refused", 6), T(9, "Replay Carol's", 8), T(9, "Carol gets it", 9.5),
                                                      T(9, "Bob's is refused", 11), T(9, "Both replays", 13))


def column(x, title, order, result, t_head, t_first, t_bal, t_second):
    (a, b), (bal, verdicts) = order, result
    assert verdicts == [True, False]
    kind = {"Bob": "bob", "Carol": "carol"}
    return "".join([
        g("fade", t_head, rect(x, 8, 168, 248, P, 12, MID) + bold(x + 84, 30, title, 14, LIME)),
        g("up", t_first, g("fade", t_first, note(x + 10, 42, 118, 30, "1. pay " + a[1], kind[a[1]]) )),
        g("pop", t_bal, tick(x + 148, 64, 20)),
        g("up", t_second, g("fade", t_second, note(x + 10, 80, 118, 30, "2. pay " + b[1], kind[b[1]]))),
        g("pop", t_second + 0.3, cross(x + 148, 102, 20)),
        g("fade", t_head, line(f"M{x + 12} 126 H{x + 156}", MID, 2) + txt(x + 84, 148, "coins held", 13, MUT)),
        bal_rows(x + 8, 176, 152, [(t_head + 0.2, sim.START), (t_bal, bal)]),
    ])


figs["TwoOrders"] = "\n".join([
    column(6, "Bob first", [sim.TO_BOB, sim.TO_CAROL], sim.BOB_FIRST, t_start, t_bf, t_bg, t_cr),
    column(186, "Carol first", [sim.TO_CAROL, sim.TO_BOB], sim.CAROL_FIRST, t_start + 0.2, t_cf, t_cg, t_br),
    cap("Both obey the rules. Which is true?", t_end, color=CORAL, fs=14),
])

# ---------- 10 one agreed order ----------
t_rules, t_single, t_first, t_later, t_every = (T(10, "rules alone", 0.5), T(10, "single history", 3), T(10, "comes first counts", 6),
                                                T(10, "later one", 8), T(10, "every node", 9.5))
final, verdicts = sim.apply(sim.AGREED)
assert final == sim.AFTER[0] and verdicts == [True, False]
one = [
    g("fade", t_single, rect(30, 8, 300, 112, P, 12, LIME) + bold(180, 30, "the agreed order", 14, LIME)),
    g("up", t_single + 0.2, g("fade", t_single + 0.2, note(46, 40, 220, 30, "1.  Mallory pays Bob", "bob"))),
    g("up", t_single + 0.5, g("fade", t_single + 0.5, note(46, 78, 220, 30, "2.  Mallory pays Carol", "carol"))),
    g("pop", t_first, tick(296, 62, 22)),
    g("pop", t_later, cross(296, 100, 22)),
]
for i, bal in enumerate(sim.AFTER):
    x, y = 14 + (i % 3) * 114, 144 + (i // 3) * 58
    one.append(g("fade", 0.3 + 0.08 * i, rect(x, y, 104, 48, P, 10, MID) + txt(x + 52, y + 20, f"node {i + 1}", 12, MUT)))
    one.append(g("pop", t_every + 0.14 * i, rect(x, y, 104, 48, LW, 10) + txt(x + 52, y + 20, f"node {i + 1}", 12, G)
                 + bold(x + 52, y + 38, f"Bob has {bal['Bob']}", 14, G)))
    one.append(g("fade", t_single + 0.8, arrow(x + 52, 124, x + 52, 140, t_single + 0.8, MID) if i < 3 else ""))
one.append(cap("Same order, same balances.", t_every + 1.2))
figs["SingleOrder"] = "\n".join(one)

# ---------- 11 blocks ----------
t_groups, t_tx, t_back, t_chain, t_read, t_same = (T(11, "groups payments", 1), T(11, "called transactions", 2.5),
                                                    T(11, "points back", 4.5), T(11, "form a chain", 6.5),
                                                    T(11, "Read it", 8), T(11, "same order", 10))
BX = [8, 98, 188, 278]


def block(x, n):
    return rect(x, 66, 74, 126, P, 10, LW) + bold(x + 37, 88, f"block {n}", 13, LIME)


chain = [g("fade", 0.2, txt(180, 34, "older  \u2192  newer", 13, MUT))]
for i, x in enumerate(BX):
    chain.append(g("up", t_groups + 0.3 * i, g("fade", t_groups + 0.3 * i, block(x, i + 1))))
for i in range(8):
    x, y = BX[i // 2] + 8, 102 + 38 * (i % 2)
    who = "to Bob" if i == 2 else "pay"
    chain.append(g("pop", t_groups + 1.2 + 0.08 * i, rect(x, y, 58, 30, MID, 6) + txt(x + 29, y + 20, who, 12, LW)))
    chain.append(g("pop", t_read + 0.3 * i, rect(x, y, 58, 30, LW, 6) + bold(x + 29, y + 20, f"{i + 1}. {who}", 12, G)))
for i in range(1, 4):
    chain.append(arrow(BX[i] - 2, 129, BX[i - 1] + 76, 129, t_back + 0.3 * (i - 1), LIME, 3))
chain += [
    g("fade", t_tx, pill(100, 208, 160, 30, "each: a transaction", P, LW, LW, 13)),
    g("fade", t_chain, txt(180, 258, "linked blocks: a chain", 13, MUT)),
    cap("One chain, one order.", t_same, y=284),
]
figs["BlockOrder"] = "\n".join(chain)

# ---------- 12 everyone checks ----------
t_full, t_block, t_rej, t_who = (T(12, "Full nodes", 2), T(12, "A block that", 5), T(12, "rejected", 7), T(12, "whoever", 9))
bad_bal, bad = sim.apply([sim.TO_BOB, sim.TO_CAROL])
good_bal, good = sim.apply([sim.TO_BOB])
assert bad == [True, False] and good == [True]
NX = [8, 96, 184, 272]
chk = [g("fade", 0.3 + 0.1 * i, rect(x, 172, 80, 52, P, 10, LW) + bold(x + 40, 194, f"node {i + 1}", 13)
         + txt(x + 40, 213, "has rules", 12, MUT)) for i, x in enumerate(NX)]
# first an honest block passes, then the double spend arrives and stays rejected
chk.append(during(t_full, t_block - 0.3, rect(80, 30, 200, 80, P, 12, LIME) + bold(180, 52, "new block", 14, LIME)
                  + note(100, 64, 160, 30, "pay Bob: coin 1", "bob")))
chk += [during(t_full + 0.3, t_block - 0.3, arrow(180, 116, x + 40, 166, t_full + 0.4, MID)) for x in NX]
chk += [during(t_full + 1.2 + 0.14 * i, t_block - 0.3, circle(x + 40, 244, 13, LIME) + bold(x + 40, 250, "\u2713", 16, G))
        for i, x in enumerate(NX)]
chk.append(g("fade", t_block, rect(80, 14, 200, 112, P, 12, CORAL) + bold(180, 36, "another block", 14, CORAL)
             + note(100, 48, 160, 30, "pay Bob: coin 1", "bob") + note(100, 86, 160, 30, "pay Carol: coin 1", "carol")))
chk += [g("fade", t_block + 0.4, arrow(180, 130, x + 40, 166, t_block + 0.5, MID)) for x in NX]
chk += [g("pop", t_rej + 0.18 * i, circle(x + 40, 244, 13, CORAL) + bold(x + 40, 250, "\u2717", 16, INK)) for i, x in enumerate(NX)]
chk.append(cap("Rejected, whoever made it.", t_who, color=CORAL))
figs["AllCheck"] = "\n".join(chk)

# ---------- 13 the price ----------
t_every, t_time, t_elec, t_lock, t_soft = (T(13, "Every node", 0.5), T(13, "Agreeing takes", 3), T(13, "electricity", 7),
                                           T(13, "lock up", 9), T(13, "complex", 11))
price = [
    g("fade", 0.2, bold(58, 24, "database", 14) + rect(14, 36, 88, 72, P, 10, LW)),
    g("pop", t_every, tick(58, 82, 30)),
    g("fade", 0.3, bold(240, 24, "blockchain", 14) + rect(124, 36, 232 - 4, 72, "none", 10, MID)),
]
N = len(sim.NODES)
for i in range(N):
    x, y = 134 + (i % 3) * 71, 42 + (i // 3) * 32
    price.append(g("fade", 0.3, rect(x, y, 64, 28, P, 6, LW)))
    price.append(g("pop", t_every + 0.25 * (i + 1), tick(x + 32, y + 21, 18)))
price += [
    g("fade", t_every + 0.3, bold(58, 130, "1 check", 15, LIME)),
    g("fade", t_every + 0.25 * N, bold(240, 130, f"{N} checks, same work", 15, CORAL)),
    g("up", t_time, g("fade", t_time, pill(16, 150, 156, 36, "slower to confirm", P, CORAL, LW))),
    g("up", t_elec, g("fade", t_elec, pill(188, 150, 156, 36, "burns electricity", P, CORAL, LW))),
    g("up", t_lock, g("fade", t_lock, pill(16, 196, 156, 36, "locks up money", P, CORAL, LW))),
    g("up", t_soft, g("fade", t_soft, pill(188, 196, 156, 36, "complex software", P, CORAL, LW))),
    cap("You pay for having no keeper.", t_soft + 0.8, y=266),
]
figs["ThePrice"] = "\n".join(price)

# ---------- 14 not trustless ----------
t_drop, t_crypto, t_soft, t_group = (T(14, "drop the trusted", 0.6), T(14, "cryptography", 4), T(14, "software", 5),
                                     T(14, "no single group", 7))
figs["NotTrustless"] = "\n".join([
    g("fade", 0.2, txt(180, 20, "what you trust", 13, MUT)),
    g("gone", t_drop + 0.3, pill(86, 32, 188, 44, "one bank in the middle", LW, LW, G, 14)),
    g("pop", t_drop + 0.6, cross(302, 62, 30)),
    g("up", t_crypto, g("fade", t_crypto, pill(36, 98, 288, 44, "the cryptography holds", P, LIME, LW, 14))),
    g("up", t_soft, g("fade", t_soft, pill(36, 152, 288, 44, "the software has no fatal bug", P, LIME, LW, 14))),
    g("up", t_group, g("fade", t_group, pill(36, 206, 288, 44, "no group controls most block power", P, LIME, LW, 14))),
    cap("Less trust, never zero.", t_group + 1.6, y=280),
])

# ---------- 15 the real world ----------
t_show, t_cannot, t_farm, t_truck, t_name = (T(15, "quietly changed", 1.5), T(15, "cannot tell", 3.5), T(15, "farmer", 6),
                                             T(15, "truck holds two", 8), T(15, "oracle", 10))


def crate(x, y):
    return rect(x, y, 30, 28, LW, 3) + line(f"M{x + 3} {y + 3} L{x + 27} {y + 25} M{x + 27} {y + 3} L{x + 3} {y + 25}", G, 2)


truck = (rect(16, 118, 100, 8, MUT, 3) + rect(118, 82, 40, 44, P, 6, LW) + rect(128, 90, 20, 16, MID, 3)
         + circle(42, 134, 10, P, LW, 3) + circle(130, 134, 10, P, LW, 3))
figs["RealWorld"] = "\n".join([
    g("fade", 0.3, bold(86, 28, "the real truck", 14) + truck),
    g("fade", 0.3, crate(34, 88) + crate(70, 88)),
    g("pop", t_truck + 0.4, bold(86, 168, "2 crates", 16, LIME)),
    g("fade", 0.4, bold(272, 28, "the chain", 14) + rect(204, 56, 136, 92, P, 12, LW)),
    during(0.4, t_farm, rect(214, 70, 116, 32, "none", 6, MUT, 2, True) + txt(272, 91, "a record", 13, MUT)),
    g("up", t_farm, g("fade", t_farm, rect(214, 70, 116, 32, CORAL, 6) + bold(272, 91, "10 crates", 14, INK))),
    g("pop", t_show, rect(252, 120, 40, 20, LIME, 4) + line("M260 120 v-6 a12 12 0 0 1 24 0 v6", LIME, 4) ),
    arrow(160, 104, 198, 90, t_farm - 0.3, MID, 3),
    g("pop", t_cannot, txt(272, 168, "unchanged \u2713", 13, LIME) + txt(272, 188, "true? no one knows", 13, CORAL)),
    g("fade", t_name, pill(70, 210, 220, 34, "the oracle problem", P, CORAL, CORAL, 15)),
    cap("The chain keeps what you typed.", t_name + 0.6, y=276),
])

# ---------- 16 the database question ----------
t_q1, t_q2, t_q3, t_no = (T(16, "several parties", 2), T(16, "hard to agree", 4), T(16, "tamper", 6.5), T(16, "One no", 9))
Q = [("several parties write?", t_q1), ("hard to agree who runs it?", t_q2), ("need a tamper-proof log?", t_q3)]
tree = [g("fade", 0.3, "".join(rect(14, 8 + i * 70, 226, 44, "none", 8, MID, 2, True) + bold(127, 36 + i * 70, f"question {i + 1}", 13, MUT) for i in range(3)))]
for i, (q, t) in enumerate(Q):
    y = 8 + i * 70
    tree.append(g("up", t, g("fade", t, pill(14, y, 226, 44, q, G, LW, LW, 13))))
    tree.append(g("fade", t + 0.4, arrow(244, y + 22, 272, y + 22, t + 0.4, CORAL) + txt(257, y + 14, "no", 12, CORAL)))
    tree.append(arrow(127, y + 46, 127, y + 66, t + 0.6, LIME))
    tree.append(g("fade", t + 0.7, txt(142, y + 61, "yes", 12, LIME, "start")))
tree += [
    g("fade", t_q1 + 0.5, rect(276, 8, 76, 184, P, 12, MID) + txt(314, 104, "database", 13, LW)),
    g("pop", t_no, rect(276, 8, 76, 184, LW, 12) + bold(314, 104, "database", 13, G)),
    g("pop", t_q3 + 1.0, pill(14, 220, 226, 40, "a blockchain may help", LIME, LIME, G, 14)),
    cap("One \u201cno\u201d: a database is likely enough.", t_no + 0.5, y=284, fs=14),
]
figs["DatabaseQuestion"] = "\n".join(tree)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures;", "timed" if CARDS else "placeholder timings")
