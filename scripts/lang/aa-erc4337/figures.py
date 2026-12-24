"""Generate the aa-erc4337 short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-erc4337/figures.py src/components/shorts/figures/aa-erc4337
Amounts and the address come from cmd/facts.out, the output of the checked Foundry run. Animation timings come from
the narration's word timings in public/shorts/aa-erc4337/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-erc4337"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checked facts ----------
FACTS = dict(l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())


def eth(key, places=4):
    return f"{int(FACTS[key]) / 1e18:.{places}f}".rstrip("0").rstrip(".")


ADDR = FACTS["account"][:6] + "…" + FACTS["account"][-4:]
START, PAY = eth("first.start_wei"), eth("first.pay_wei")
RESERVE, COST, DEPOSIT, LEFT = eth("first.prefund_wei"), eth("first.cost_wei"), eth("first.deposit_wei"), eth("first.balance_wei")
ASK, FAILCOST, TAKEN = eth("fail.ask_wei"), eth("fail.cost_wei"), eth("loose.taken_wei")
LANE = FACTS["nonce.lane"]
assert RESERVE == "0.0122" and COST == "0.0024" and DEPOSIT == "0.0098", (RESERVE, COST, DEPOSIT)
assert int(FACTS["first.prefund_wei"]) == int(FACTS["first.cost_wei"]) + int(FACTS["first.deposit_wei"])

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback, nth=0):
    """When the narration of card (1 is the cover) says phrase, past the card's title."""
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
    hits = [i for i in range(start, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    if len(hits) <= nth:
        raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")
    return c["words"][hits[nth]][0]


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def out(d, inner):
    return g("out", d, inner)


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx}px;--dy:{dy}px")


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.35, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, head=False):
    c = ' class="code"' if code else (' class="h"' if head else "")
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, stroke=LW, sw=3, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d}/>'


def arrow(x1, y1, x2, y2, stroke=LW, sw=3, dash=False):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = " ".join(f"{x2 - 9 * math.cos(a + s):.1f},{y2 - 9 * math.sin(a + s):.1f}" for s in (0.45, -0.45))
    return line(x1, y1, x2 - 5 * math.cos(a), y2 - 5 * math.sin(a), stroke, sw, dash) + f'<polygon points="{x2:g},{y2:g} {pts}" fill="{stroke}"/>'


def caption(d, s, fill=LIME, y=282):
    return fade(d, txt(180, y, s, 15, fill, weight=600))


def key_icon(x, y, col):
    return (f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{col}" stroke-width="3"/>'
            + line(x + 6, y, x + 22, y, col) + line(x + 17, y, x + 17, y + 6, col) + line(x + 22, y, x + 22, y + 5, col))


def key_card(x, y, label, fill=LIME, ink=G, w=108):
    return rect(x, y, w, 32, fill, 8) + key_icon(x + 14, y + 16, ink) + txt(x + 42, y + 21, label, 13, ink, "start", weight=600)


def chip(x, y, w, label, fill=P, ink=LW, stroke=None, h=28, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + 4.5, label, fs, ink, weight=600)


def tick(x, y, col=LIME, fs=18):
    return txt(x, y, "✓", fs, col, weight=700)


def cross(x, y, col=CORAL, fs=18):
    return txt(x, y, "✗", fs, col, weight=700)


def vault(x, y, w, h, title=None, lock=True, stroke=LW, lx=None, ly=None):
    s = rect(x, y, w, h, P, 14, stroke, 3)
    if title:
        s += txt(x + w / 2, y + 22, title, 13, MUT, weight=600)
    if lock:
        lx = lx if lx is not None else x + w / 2
        ly = ly if ly is not None else y + h / 2
        s += (f'<circle cx="{lx}" cy="{ly}" r="18" fill="{LW}"/><circle cx="{lx}" cy="{ly - 4}" r="5" fill="{G}"/>'
              + rect(lx - 2.5, ly - 2, 5, 12, G, 2))
    return s


def person(x, y, name, fill=LW):
    return (f'<circle cx="{x}" cy="{y}" r="10" fill="{fill}"/>'
            f'<path d="M{x - 17} {y + 32} q17 -34 34 0 z" fill="{fill}"/>' + txt(x, y + 47, name, 13, LW, weight=600))


def write(name, body):
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")


# ---------- shared props ----------
def slip(x, y, w, h, title, lines=(), edge=None):
    """A UserOperation: a white slip with a lime header."""
    s = rect(x, y, w, h, "#fff", 8, edge, 3) + rect(x + 6, y + 6, w - 12, 20, LIME, 4) + txt(x + w / 2, y + 20.5, title, 12, G, weight=700)
    for i, ln in enumerate(lines):
        s += txt(x + w / 2, y + 45 + i * 17, ln, 12, G, weight=600)
    return s


def station(x, y, w, h, title, stroke=LW):
    return rect(x, y, w, h, P, 12, stroke, 3) + txt(x + w / 2, y + 21, title, 14, LW, weight=600)


def ghost(x, y, w, h, stroke=MUT):
    return rect(x, y, w, h, "none", 14, stroke, 2, True)


def coin(x, y, label, fill=LIME, ink=G, r=17):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>' + txt(x, y + 4.5, label, 13, ink, weight=700)


def qmark(x, y):
    return f'<circle cx="{x}" cy="{y}" r="20" fill="{CORAL}"/>' + txt(x, y + 10, "?", 28, INK, weight=700)


# ---------- cover ----------
write("Cover",
      pop(.2, slip(14, 62, 92, 112, "request", ["pay Bob", "signed"]))
      + fade(.5, arrow(110, 118, 130, 118, LIME))
      + up(.6, station(132, 62, 94, 112, "bundler") + rect(146, 100, 66, 16, "#fff", 3) + rect(150, 122, 66, 16, "#fff", 3) + rect(146, 144, 66, 16, "#fff", 3))
      + fade(.9, arrow(228, 118, 248, 118, LIME))
      + up(1.0, station(250, 40, 98, 156, "EntryPoint", LIME) + chip(260, 82, 78, "1 check", G, LW, LIME) + chip(260, 132, 78, "2 run", G, LW, LIME))
      + pop(1.4, ghost(90, 222, 180, 56, LIME) + txt(180, 246, "Alice's account", 13, LW, weight=600) + txt(180, 267, "not built yet", 13, MUT)))

# ---------- 1 hook: stuck money ----------
tnd, tsent, tpay, tstart, tno = T(2, "not deployed", 3.0), T(2, "already sent", 5.0), T(2, "wants to pay", 7.0), T(2, "cannot start", 9.0), T(2, "no plain account", 11.0)
write("StuckMoney",
      fade(.2, person(308, 92, "Bob"))
      + fade(T(2, "new wallet", 1.0), ghost(30, 62, 166, 150) + txt(113, 84, "Alice's account", 13, LW, weight=600) + txt(113, 102, ADDR, 13, MUT, code=True))
      + pop(tnd, txt(113, 124, "no code yet", 12, MUT))
      + fade(tsent, txt(113, 28, "from the exchange", 13, MUT) + arrow(113, 36, 113, 60, LIME))
      + pop(tsent + .5, coin(113, 166, START + " ETH", r=30))
      + fade(tpay, arrow(200, 130, 280, 118, LW, 3, True) + txt(240, 108, f"pay {PAY}", 13, LW, weight=600))
      + pop(tstart, cross(240, 148, fs=26))
      + pop(tno, chip(60, 232, 240, "nothing to start it with", CORAL, INK))
      + pop(tno + .5, qmark(322, 34))
      + caption(tno + .9, "who sends the transaction?", LW))

# ---------- 3 courier ----------
tsl, tco, tone, tchk, tcar, tfee = (T(4, "you sign", 2.0), T(4, "courier gathers", 4.0), T(4, "one trip", 6.0), T(4, "checked first", 7.5),
                                    T(4, "carried out", 9.0), T(4, "fare", 10.5))
write("CourierSlip",
      fade(.2, person(42, 26, "you"))
      + pop(tsl, slip(10, 92, 64, 76, "slip", ["signed"]))
      + fade(tco, arrow(78, 130, 108, 130, LIME))
      + up(tco, station(112, 70, 100, 130, "courier"))
      + pop(tco + .4, slip(122, 100, 80, 26, "")) + pop(tco + .7, slip(122, 132, 80, 26, "")) + pop(tco + 1.0, slip(122, 164, 80, 26, ""))
      + fade(tone, arrow(216, 130, 242, 130, LIME) + txt(162, 56, "one trip", 13, MUT))
      + up(tone + .3, station(246, 50, 102, 170, "counter", LIME))
      + pop(tchk, chip(254, 86, 86, "1 check", G, LW, LIME) + txt(297, 134, "✓ ✓ ✓", 16, LIME, weight=700))
      + pop(tcar, chip(254, 148, 86, "2 do it", G, LW, LIME) + txt(297, 196, "✓ ✓ ✓", 16, LIME, weight=700))
      + pop(tfee, coin(42, 232, "fare") + arrow(64, 232, 112, 214, LW, 3, True) + txt(176, 236, "paid from your money", 13, LW, weight=600))
      + caption(tfee + .6, "check all, then carry out", LIME, 282))

# ---------- 4 UserOperation fields ----------
tnt, twho, tgas, tfee4, tsig, tnon, tfac = (T(5, "not a transaction", 1.5), T(5, "which account", 2.5), T(5, "how much gas", 4.5), T(5, "most it pays", 6.0),
                                            T(5, "carries a signature", 7.5), T(5, "number that stops", 9.0), T(5, "names a factory", 11.0))


def field(y, name, value, t, vfill=G):
    return (fade(.3, rect(20, y, 320, 26, "#fff", 4) + txt(30, y + 18, name, 12, G, "start", code=True))
            + up(t, rect(176, y + 2, 160, 22, LIME, 4) + txt(256, y + 18, value, 12, vfill, weight=700)))


write("OpFields",
      fade(.2, rect(10, 12, 340, 252, LW, 12) + txt(180, 34, "UserOperation", 16, G, weight=700, head=True))
      + field(46, "sender", ADDR, twho)
      + field(76, "callData", f"pay Bob {PAY} ETH", twho + .8)
      + field(106, "gas limits", "set", tgas)
      + field(136, "maxFeePerGas", "set", tfee4)
      + field(166, "signature", "Alice's", tsig)
      + field(196, "nonce", "0", tnon)
      + field(226, "factory", "new account", tfac)
      + caption(tnt, "not a transaction", CORAL, 288))

# ---------- 5 signed hash ----------
th5, tchain, tep, treuse, tamt, tnm = (T(6, "hashes every field", 1.5), T(6, "covers the chain", 4.0), T(6, "called the entrypoint", 6.0),
                                       T(6, "cannot be reused", 8.0), T(6, "change the amount", 9.5), T(6, "no longer matches", 11.0))
write("SignedHash",
      up(.4, slip(10, 20, 100, 92, "operation", ["fields", "not signature"]))
      + up(tchain, chip(130, 30, 96, "chain ID", P, LW, LW, h=34))
      + up(tep, chip(244, 30, 106, "EntryPoint", P, LW, LIME, h=34))
      + fade(th5, arrow(60, 116, 140, 148, LW) + txt(64, 140, "hash", 13, MUT))
      + fade(tchain + .4, arrow(178, 68, 178, 146, LW))
      + fade(tep + .4, arrow(297, 68, 224, 148, LW))
      + pop(th5 + .5, rect(100, 150, 160, 36, LIME, 8) + txt(180, 173, "fingerprint", 14, G, weight=700))
      + fade(tep + .9, key_card(18, 210, "Alice signs", LW, G, 132) + arrow(154, 226, 176, 192, LIME))
      + during(treuse, tamt, chip(184, 210, 164, "other chain", G, MUT, MID, dash=True) + cross(266, 258))
      + pop(tamt, chip(184, 210, 164, "amount changed", CORAL, INK))
      + pop(tnm, cross(276, 174, fs=26) + txt(266, 258, "no match", 14, CORAL, weight=600))
      + caption(tnm + .5, "signed for one place only", LW, 288))

# ---------- 6 bundler packs ----------
tpool, tbun, tpack, tcall, tgas6 = (T(7, "own pool", 1.0), T(7, "picks up several", 4.5), T(7, "one ordinary transaction", 6.5),
                                    T(7, "calls the entrypoint", 8.5), T(7, "pays that", 10.0))
pool_slips = ""
for i, (who, col) in enumerate((("Alice", LIME), ("other", "#fff"), ("other", "#fff"))):
    pool_slips += up(.6 + i * .35, rect(22, 66 + i * 44, 82, 34, col, 6) + txt(63, 88 + i * 44, who, 13, G, weight=700))
moved = "".join(move(tbun + i * .3, -138, 0, rect(160, 66 + i * 44, 82, 34, LIME if i == 0 else "#fff", 6) + txt(201, 88 + i * 44, "op", 13, G, weight=700)) for i in range(3))
write("BundlerPacks",
      fade(.2, station(12, 30, 102, 176, "op pool", MID))
      + fade(.4, txt(63, 224, "its own pool", 13, MUT))
      + out(tbun, pool_slips)
      + fade(tbun - .2, station(148, 30, 106, 176, "bundler", LW))
      + fade(tbun, moved)
      + pop(tpack, rect(154, 58, 94, 142, "none", 8, LIME, 3) + txt(201, 224, "1 transaction", 13, LIME, weight=600))
      + fade(tcall, arrow(256, 130, 272, 130, LIME))
      + up(tcall, station(274, 70, 78, 120, "Entry", LIME) + txt(313, 112, "Point", 14, LW, weight=600) + txt(313, 160, "handleOps", 12, LIME, code=False))
      + pop(tgas6, coin(201, 254, "gas", CORAL, INK) + txt(284, 258, "paid up front", 13, CORAL, weight=600))
      )


# ---------- shared EntryPoint scene: two operations, two loops ----------
def lanes(run=False):
    s = station(10, 14, 340, 232, "EntryPoint", LW)
    s += txt(176, 52, "1 check", 13, LIME if not run else MUT, weight=600) + txt(284, 52, "2 run", 13, LIME if run else MUT, weight=600)
    s += line(230, 44, 230, 236, MID, 3, True)
    return s


def oprow(y, who, sub):
    return rect(22, y, 92, 58, "#fff", 8) + txt(68, y + 25, who, 13, G, weight=700) + txt(68, y + 44, sub, 12, G)


def cell(x, y, label, fill=G, ink=LW, stroke=None, w=100):
    return rect(x, y, w, 58, fill, 8, stroke, 2) + txt(x + w / 2, y + 34, label, 13, ink, weight=600)


ROWS = (64, 140)
OPS = (("Alice", "signed"), ("another", "signed"))
rows = "".join(oprow(y, *o) for y, o in zip(ROWS, OPS))

# ---------- 7 loop one ----------
ttw, tsg, tnc, tsa, tno7 = (T(8, "twice", 1.5), T(8, "checks its own signature", 4.0), T(8, "checks the nonce", 6.0), T(8, "sets aside", 7.5), T(8, "nothing is paid", 10.0))


def checks(y, t):
    return (pop(tsg + t, rect(126, y, 98, 18, G, 4) + txt(175, y + 13, "✓ signature", 12, LIME, weight=600))
            + pop(tnc + t, rect(126, y + 20, 98, 18, G, 4) + txt(175, y + 33, "✓ nonce", 12, LIME, weight=600))
            + pop(tsa + t, rect(126, y + 40, 98, 18, G, 4) + txt(175, y + 53, "✓ gas set aside", 12, LIME, weight=600)))


write("CheckLoop",
      fade(.2, lanes(False) + rows)
      + pop(ttw, chip(250, 19, 90, "two loops", LIME, G, h=23))
      + checks(ROWS[0], 0) + checks(ROWS[1], .35)
      + fade(tno7, "".join(cell(240, y, "waiting", P, MUT, MID) for y in ROWS))
      + caption(tno7 + .5, "nothing has been paid yet", LW, 278))

# ---------- 8 one bad check ----------
tfail, tundo, tgood, ttry = T(9, "one failed check", 2.0), T(9, "undoes the whole", 3.5), T(9, "good operations", 5.0), T(9, "tries each", 7.0)
write("BadCheck",
      fade(.2, lanes(False) + oprow(ROWS[0], "Alice", "good") + oprow(ROWS[1], "another", "bad key"))
      + out(tgood, pop(.9, cell(126, ROWS[0], "✓ passes", G, LIME, w=98)))
      + fade(tgood + .35, cell(126, ROWS[0], "✗ lost too", CORAL, INK, w=98))
      + pop(tfail, cell(126, ROWS[1], "✗ signature", CORAL, INK, w=98))
      + fade(tundo, rect(122, ROWS[0] - 4, 106, 66, "none", 10, CORAL, 3) + arrow(175, ROWS[1] - 4, 175, ROWS[0] + 66, CORAL))
      + fade(tgood + .5, "".join(cell(240, y, "never runs", P, MUT, MID) for y in ROWS))
      + pop(ttry + .4, chip(50, 206, 260, "bundler: try first, then send", LIME, G))
      + caption(tundo + .4, "the whole bundle reverts", CORAL, 278))

# ---------- 9 loop two ----------
tafter, tact, tbob, tpaid = T(10, "after every check", 1.0), T(10, "calls each account", 4.0), T(10, "pays bob", 6.5), T(10, "pays the bundler", 8.5)
write("RunLoop",
      fade(.2, lanes(True) + rows + "".join(cell(126, y, "✓ checked", G, LIME, w=98) for y in ROWS))
      + pop(tafter, rect(122, ROWS[0] - 4, 106, 142, "none", 10, LIME, 3))
      + pop(tact, cell(240, ROWS[0], "call", LIME, G)) + pop(tact + .7, cell(240, ROWS[1], "call", LIME, G))
      + fade(tbob, rect(240, ROWS[0], 100, 58, LIME, 8) + txt(290, ROWS[0] + 25, "Bob gets", 13, G, weight=700) + txt(290, ROWS[0] + 44, f"{PAY} ETH", 13, G, weight=700))
      + pop(tpaid, chip(54, 206, 252, "fees go to the bundler", LW, G))
      + caption(tafter + .4, "all checks first", LIME, 278))

# ---------- 10 the address before the account ----------
tsent10, tfac, tkey, tsalt, tdep, tany = (T(11, "how did", 1.0), T(11, "factory contract", 2.5), T(11, "owners key", 4.5), T(11, "called a salt", 6.0),
                                          T(11, "work it out", 8.0), T(11, "nothing is there", 11.0))
write("EarlyAddress",
      up(tfac, station(100, 98, 160, 62, "factory", LW) + txt(180, 146, "computes", 13, MUT))
      + up(tkey, key_card(20, 20, "owner", LW, G, 108))
      + up(tsalt, chip(232, 22, 108, "salt 1", P, LW, LW, h=34))
      + fade(tkey + .3, arrow(80, 58, 136, 94, LW))
      + fade(tsalt + .3, arrow(284, 62, 224, 94, LW))
      + fade(tsalt + .7, arrow(180, 164, 180, 188, LIME))
      + pop(tsalt + 1.0, rect(100, 190, 160, 34, LIME, 8) + txt(180, 212, ADDR, 15, G, code=True))
      + pop(tany, ghost(74, 182, 212, 78) + txt(180, 248, "no code there yet", 13, MUT))
      + pop(tdep, chip(10, 112, 80, "anyone", P, LW, MID, fs=13) + chip(270, 112, 80, "anytime", P, LW, MID, fs=13))
      + caption(tsalt + 1.8, "known before it exists", LW, 286))

# ---------- 11 the first operation builds it ----------
tnames, tloop, tcreate, tchecks, tref = (T(12, "names the factory", 2.0), T(12, "first loop", 3.5), T(12, "create the account", 5.0),
                                         T(12, "checks the signature", 8.0), T(12, "refuses", 10.0))
write("FactoryBuilds",
      up(.4, slip(8, 30, 90, 96, "operation", ["factory", "owner, salt"]))
      + up(tloop, station(130, 30, 96, 66, "EntryPoint", LIME) + txt(178, 80, "loop one", 13, MUT))
      + fade(tnames + .3, arrow(100, 62, 126, 62, LW))
      + up(tloop + .5, station(256, 30, 96, 66, "factory", LW))
      + fade(tloop + .8, arrow(230, 52, 252, 52, LIME))
      + fade(.3, ghost(104, 150, 152, 100) + txt(180, 170, ADDR, 13, MUT, code=True))
      + fade(tcreate, arrow(300, 100, 252, 146, LIME) + txt(314, 132, "create", 13, LIME, weight=600))
      + pop(tcreate + .4, rect(104, 150, 152, 100, P, 14, LIME, 3) + txt(180, 170, ADDR, 13, LW, code=True) + txt(180, 196, "Alice's account", 14, LW, weight=600))
      + pop(tchecks, chip(122, 210, 116, "✓ signature", G, LIME, LIME))
      + up(tref, chip(8, 186, 80, "Mallory", CORAL, INK, fs=13) + arrow(90, 170, 252, 100, CORAL, 3, True))
      + pop(tref + .5, cross(206, 130, fs=26) + txt(48, 234, "refused", 13, CORAL, weight=600))
      + caption(tcreate + .9, "built at the promised address", LIME, 282))

# ---------- 12 walk ----------
twait, tsign, tdel, tbuild, tchk12, tpay12, tdid = (T(13, "one ether waits", 0.8), T(13, "alice signs", 3.0), T(13, "bundler delivers", 4.0),
                                                    T(13, "factory builds", 5.5), T(13, "checks her signature", 7.0), T(13, "then it pays", 9.0), T(13, "did it all", 10.5))
box = lambda stroke, extra: rect(100, 100, 160, 130, P, 14, stroke, 3) + extra
write("FirstWalk",
      out(tbuild, fade(.2, ghost(100, 100, 160, 130) + txt(180, 122, "empty address", 13, MUT)))
      + fade(tbuild + .2, box(LIME, txt(180, 122, "Alice's account", 13, LW, weight=600)))
      + out(tchk12 + 1.0, fade(twait, txt(180, 170, f"{START} ETH", 28, LIME, head=True)))
      + during(tchk12 + 1.3, tpay12 + .3, txt(180, 170, "gas set aside", 16, LW, weight=600))
      + fade(tpay12 + .6, txt(180, 170, f"{LEFT} ETH", 26, LIME, head=True))
      + up(tsign, slip(8, 14, 86, 60, "Alice", ["signed"]))
      + fade(tdel, arrow(98, 44, 134, 44, LW))
      + up(tdel, station(138, 14, 90, 60, "bundler", LW))
      + fade(tbuild - .4, arrow(182, 76, 182, 96, LIME) + txt(224, 92, "handleOps", 12, MUT))
      + pop(tchk12, chip(112, 192, 136, "✓ signature", G, LIME, LIME))
      + fade(.5, person(312, 128, "Bob"))
      + fade(tpay12, arrow(262, 150, 292, 146, LIME))
      + pop(tpay12 + .6, coin(312, 210, PAY, r=21))
      + caption(tdid, "one operation: build, check, pay", LIME, 270))

# ---------- 13 paid back ----------
taside, treal, tpd, trest = T(14, "set aside", 1.5), T(14, "real cost", 5.0), T(14, "paid that", 7.0), T(14, "the rest", 8.5)
W = 300
wc = W * int(FACTS["first.cost_wei"]) / int(FACTS["first.prefund_wei"])
write("PaidBack",
      fade(.2, txt(180, 30, "set aside in the EntryPoint", 14, LW, weight=600))
      + fade(taside, f'<g class="grow" style="--d:{taside:.2f}s">' + rect(30, 46, W, 40, LW, 6) + "</g>" + txt(180, 112, f"{RESERVE} ETH, worst case", 15, LW, weight=600))
      + pop(treal, rect(30, 46, wc, 40, CORAL, 6) + txt(30 + wc / 2, 71, "cost", 13, INK, weight=700) + txt(70, 140, f"{COST} ETH", 15, CORAL, weight=700))
      + fade(tpd, arrow(60, 148, 60, 178, CORAL))
      + up(tpd, station(16, 182, 108, 60, "bundler", CORAL) + txt(70, 228, f"+{COST}", 14, CORAL, weight=700))
      + pop(trest, rect(30 + wc, 46, W - wc, 40, LIME, 6) + txt(30 + wc + (W - wc) / 2, 71, "comes back", 13, G, weight=700))
      + fade(trest + .4, arrow(250, 122, 250, 178, LIME))
      + up(trest + .4, station(190, 182, 150, 60, "Alice's deposit", LIME) + txt(265, 228, f"{DEPOSIT} ETH", 14, LIME, weight=700))
      + caption(trest + 1.0, "used again next time", LW, 278))

# ---------- 14 nonce lanes ----------
tparts, tlane, town, tused = T(15, "two parts", 1.5), T(15, "each lane counts", 4.0), T(15, "does not wait", 6.5), T(15, "used number", 8.0)


def box14(x, y, label, fill=P, ink=LW, stroke=LW, w=58):
    return rect(x, y, w, 36, fill, 8, stroke, 2) + txt(x + w / 2, y + 23, label, 14, ink, weight=700)


write("NonceLanes",
      up(tparts, rect(48, 14, 160, 36, LW, 8) + txt(128, 37, "lane key", 14, G, weight=700) + rect(212, 14, 100, 36, LIME, 8) + txt(262, 37, "count", 14, G, weight=700))
      + fade(tlane, txt(20, 100, "lane 0", 13, MUT, "start", weight=600) + txt(20, 170, f"lane {LANE}", 13, MUT, "start", weight=600)
             + line(78, 96, 344, 96, MID, 3, True) + line(78, 166, 344, 166, MID, 3, True))
      + pop(tlane + .3, box14(86, 78, "0", LIME, G, LIME)) + pop(tlane + .9, box14(156, 78, "1"))
      + pop(town, box14(86, 148, "0", LIME, G, LIME))
      + pop(town + .5, txt(236, 174, "no waiting", 14, LIME, weight=600))
      + up(tused, chip(40, 212, 130, f"lane {LANE}, 0 again", P, LW, CORAL))
      + pop(tused + .8, cross(188, 232, fs=24) + txt(262, 232, "refused", 14, CORAL, weight=600))
      + caption(tused + 1.3, "each number works once", LW, 278))

# ---------- 15 hidden failure ----------
task, tok, trev, tpaygas, tread = (T(16, "asks to pay", 1.0), T(16, "check passes", 4.5), T(16, "payment reverts", 5.5), T(16, "pays the gas", 8.0), T(16, "read the result", 10.0))
write("HiddenFailure",
      up(task, chip(60, 12, 240, f"Alice: pay Bob {ASK} ETH", "#fff", G, h=34, fs=14))
      + fade(.3, rect(10, 58, 340, 196, P, 14, LW, 3) + txt(180, 80, "bundle transaction", 14, LW, weight=600))
      + pop(tok, chip(24, 92, 150, "✓ signature check", G, LIME, LIME))
      + pop(trev, chip(186, 92, 150, "✗ call reverts", CORAL, INK))
      + pop(trev + 1.0, chip(100, 134, 160, "status: success", LIME, G))
      + up(tpaygas, chip(24, 176, 150, f"gas: {FAILCOST} ETH", P, LW, CORAL) + chip(186, 176, 150, "nonce: used", P, LW, CORAL))
      + pop(tread, rect(24, 214, 312, 32, "#fff", 8) + txt(180, 235, "this operation: success = false", 13, G, code=False, weight=700))
      + caption(tread + .5, "check the operation, not the bundle", CORAL, 282))

# ---------- 16 owner address ----------
tsalt16, tlater, tmoney, tfirst, tapp, tmine, tleft, tmust = (T(17, "salt alone", 2.0), T(17, "owner afterwards", 4.0), T(17, "money waits", 5.0),
                                                              T(17, "operation first", 6.5), T(17, "account appears", 9.0), T(17, "mallory owns", 10.0),
                                                              T(17, "money leaves", 11.0), T(17, "address must depend", 13.0))
write("OwnerAddress",
      up(tsalt16, chip(10, 20, 110, "salt only", P, LW, CORAL, h=34) + arrow(124, 38, 148, 38, CORAL))
      + up(tsalt16 + .4, rect(152, 20, 120, 34, LW, 8) + txt(212, 42, "address", 14, G, weight=700))
      + pop(tlater, txt(212, 72, "no owner in it", 12, CORAL, weight=600))
      + fade(tmoney, ghost(130, 90, 164, 112)) + out(tapp, fade(tmoney, txt(212, 112, "address", 13, MUT)))
      + out(tleft, pop(tmoney + .3, coin(212, 142, START, r=18)))
      + up(tfirst, chip(8, 128, 92, "Mallory", CORAL, INK) + arrow(104, 142, 126, 142, CORAL))
      + fade(tapp + .35, rect(130, 90, 164, 112, "none", 14, CORAL, 3) + txt(212, 112, "account built", 13, CORAL, weight=600))
      + pop(tmine, key_card(152, 164 - 2, "Mallory", CORAL, INK, 120))
      + pop(tleft + .3, coin(54, 184, TAKEN + " ETH", CORAL, INK, r=25))
      + fade(tleft + .2, arrow(128, 164, 80, 182, CORAL))
      + up(tmust, rect(12, 214, 336, 44, G, 10, LIME, 2) + txt(180, 242, "address = factory + salt + owner", 14, LIME, weight=600))
      + caption(tmust + .5, "nobody else can claim it", LIME, 288))
