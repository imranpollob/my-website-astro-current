"""Generate the aa-paymasters short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-paymasters/figures.py src/components/shorts/figures/aa-paymasters
Gas costs and token amounts come from cmd/facts.out (the checked Foundry run) and the flood counts from
sims/drain.out. Animation timings come from the narration's word timings in
public/shorts/aa-paymasters/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-paymasters"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- checked facts ----------
def table(path):
    return dict(l.split() for l in open(os.path.join(HERE, path)).read().split("\n") if l.strip())


F, S = table("cmd/facts.out"), table("sims/drain.out")


def eth(v, places=4):
    return f"{int(v) / 1e18:.{places}f}".rstrip("0").rstrip(".")


START = eth(F["swap.deposit_start_wei"])
WORST, COST, END = eth(F["swap.worst_wei"]), eth(F["swap.cost_wei"]), eth(F["swap.deposit_end_wei"])
REVERT, POSTPAY = eth(F["revert.cost_wei"]), eth(F["postpay.cost_wei"])
TAKEN, BACK, KEPT = eth(F["token.taken"], 1), eth(F["token.back"], 1), eth(F["token.charged"], 1)
RATE = F["token.rate_per_ether"]
TOKENS = F["swap.tokens"]
assert (WORST, COST, END, REVERT, POSTPAY) == ("0.017", "0.0034", "0.9966", "0.0027", "0.0018"), (WORST, COST, END, REVERT, POSTPAY)
assert (TAKEN, BACK, KEPT) == ("18.9", "15.9", "3"), (TAKEN, BACK, KEPT)
assert int(F["token.taken"]) - int(F["token.back"]) == int(F["token.charged"])
assert int(S["none.empty_after_fakes"]) == 363 and S["account.fake"] == S["none.fake"]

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


# ---------- the recurring props ----------
def tank(x, y, w, h, t_drop=(), segments=10, level=1.0, fill=LIME):
    """A deposit drawn as stacked slabs. t_drop lists when each slab (top first) disappears."""
    s = rect(x, y, w, h, P, 8, LW, 2)
    sh = (h - 8) / segments
    full = round(segments * level)
    for i in range(full):
        yy = y + h - 4 - (i + 1) * sh
        slab = rect(x + 5, yy + 1, w - 10, sh - 2, fill, 2)
        from_top = full - 1 - i
        s += out(t_drop[from_top], slab) if from_top < len(t_drop) else slab
    return s


def pm_box(x, y, w, h, title="paymaster", stroke=LIME):
    return station(x, y, w, h, title, stroke)


# ---------- cover ----------
write("Cover",
      up(.2, vault(10, 62, 108, 150, "Alice", False) + chip(20, 98, 88, f"{TOKENS} tokens", LIME, G) + chip(20, 138, 88, "0 ether", CORAL, INK)
         + chip(20, 178, 88, "swap?", "#fff", G))
      + pop(.6, slip(134, 96, 90, 76, "gas bill", ["who pays?"]))
      + fade(.9, arrow(228, 134, 246, 134, LIME))
      + up(.9, pm_box(248, 40, 102, 188) + tank(266, 76, 66, 110) + txt(299, 208, "deposit", 13, LW, weight=600))
      + pop(1.3, chip(90, 250, 180, "the paymaster pays", LIME, G))
      )

# ---------- 2 hook: no gas ----------
tsign, ttok, tnone, tswap, tpart, tnothing = (T(2, "signed up", 1.0), T(2, "fifty tokens", 2.5), T(2, "no ether", 3.5), T(2, "swap them", 5.0),
                                               T(2, "part three", 6.0), T(2, "none to set", 9.5))
write("NoGas",
      fade(.2, person(32, 22, "Alice"))
      + up(tsign, vault(14, 90, 154, 164, "her account", False))
      + pop(ttok, chip(30, 128, 122, f"{TOKENS} tokens", LIME, G, h=34, fs=15))
      + pop(tnone, chip(30, 172, 122, "0 ether", CORAL, INK, h=34, fs=15))
      + pop(tswap, chip(30, 216, 122, "swap", "#fff", G, h=30, fs=14))
      + up(tpart, station(200, 90, 146, 100, "EntryPoint", LW) + txt(273, 140, "set aside ether", 13, LW, weight=600) + txt(273, 164, "for the bundler", 13, MUT))
      + fade(tpart + .5, arrow(170, 180, 198, 160, LW, 3, True))
      + pop(tnothing, cross(184, 214, fs=30) + txt(273, 224, "nothing to set aside", 13, CORAL, weight=600))
      + caption(tnothing + .6, "tokens, but no gas", LW, 284))

# ---------- 4 a shop pays the courier ----------
tshop, tlead, tsig4, tfare, tyou = (T(4, "picture a shop", 0.8), T(4, "money with the courier", 2.5), T(4, "you still sign", 5.0),
                                     T(4, "takes the fare", 7.0), T(4, "not yours", 9.0))
write("ShopPays",
      fade(.2, person(34, 74, "you"))
      + out(tyou, fade(.3, chip(6, 134, 98, "coins: 3", P, LW, LW, fs=12)))
      + up(.4, station(122, 40, 116, 168, "courier") + rect(134, 116, 92, 82, G, 8, LW, 2) + txt(180, 134, "shop's money", 12, MUT))
      + up(tshop, station(266, 62, 86, 100, "shop", LIME) + txt(309, 112, "pays", 13, MUT) + txt(309, 130, "ahead", 13, MUT))
      + pop(tlead, move(tlead + .15, 130, -40, coin(158, 166, "", r=12)))
      + pop(tlead + .35, move(tlead + .5, 130, -40, coin(202, 166, "", r=12)))
      + pop(tsig4, slip(8, 180, 76, 62, "slip", ["signed"]))
      + fade(tsig4 + .4, arrow(86, 204, 118, 180, LW))
      + out(tfare + .3, pop(tlead + .4, coin(180, 180, "", r=10)))
      + pop(tfare + .3, coin(180, 241, "fare", LW, G, r=19))
      + fade(tfare + .1, arrow(180, 207, 180, 222, LW))
      + pop(tyou + .35, chip(6, 134, 98, "still 3", LIME, G, fs=12))
      + caption(tyou + .5, "the sponsor paid the fare", LIME, 280))

# ---------- 5 paymaster deposit ----------
tag, tput, tdepo, tnames, tfield = (T(5, "agrees to pay", 2.0), T(5, "puts ether", 4.5), T(5, "as a deposit", 6.5),
                                    T(5, "names the paymaster", 8.0), T(5, "fields", 10.0))
write("PaymasterDeposit",
      up(.4, pm_box(246, 12, 106, 96) + txt(299, 56, "a contract", 13, MUT))
      + pop(tag, chip(256, 68, 86, "I pay", LIME, G))
      + fade(.6, station(128, 130, 224, 120, "EntryPoint", LW) + txt(240, 176, "deposits", 12, MUT))
      + fade(tput, arrow(299, 110, 299, 192, LIME))
      + during(tput + .2, tput + 1.1, move(tput + .35, 0, -100, coin(299, 180, "", r=13)))
      + fade(tdepo, rect(182, 196, 160, 42, G, 8, LIME, 3) + txt(262, 214, "paymaster", 12, LW, weight=600) + txt(262, 231, START + " ETH", 13, LIME, weight=700))
      + up(tnames, slip(8, 16, 112, 138, "operation", ["sender: Alice", "call: swap", "signature"]))
      + pop(tfield, rect(14, 116, 100, 30, LIME, 6) + txt(64, 136, "paymaster", 13, G, weight=700))
      + fade(tfield + .5, arrow(118, 118, 244, 56, LIME, 3, True))
      + caption(tfield + .8, "the deposit comes first", LW, 282))

# ---------- 6 the bill moves ----------
tworst, task, tchk, tnomoney, trefuse = (T(6, "holds the worst case", 6.0), T(6, "asks the paymaster", 8.0), T(6, "checks her signature", 2.0),
                                          T(6, "no money", 4.0), T(6, "refuses that question", 10.0))
bw = 300
hold = bw * int(F["swap.worst_wei"]) / int(F["swap.deposit_start_wei"])
write("BillMoves",
      fade(.2, station(10, 14, 340, 100, "EntryPoint", LW) + txt(30, 56, "paymaster deposit", 13, MUT, "start") + rect(30, 66, bw, 30, LIME, 5)
           + txt(180, 86, START + " ETH", 14, G, weight=700))
      + pop(tworst, rect(30 + bw - 26, 66, 26, 30, CORAL, 5) + txt(318, 56, "held " + WORST, 13, CORAL, "end", weight=700))
      + up(task, pm_box(238, 150, 112, 96))
      + fade(task + .3, arrow(276, 116, 290, 148, LIME))
      + pop(task + .7, chip(250, 182, 88, "will pay?", P, LW, LW))
      + pop(task + 1.3, chip(250, 214, 88, "✓ yes", LIME, G))
      + up(max(tchk - .8, .4), vault(10, 150, 130, 96, "Alice's account", False))
      + pop(tchk, chip(22, 182, 106, "✓ signature", G, LIME, LIME))
      + pop(tnomoney, chip(22, 214, 106, "owes: 0", "#fff", G))
      + fade(trefuse, txt(150, 136, "Mallory", 13, CORAL, weight=700) + arrow(172, 142, 234, 190, CORAL, 3, True))
      + pop(trefuse + .5, cross(206, 176, fs=30))
      + caption(trefuse + .8, "only the EntryPoint may ask", LW, 282))

# ---------- 7 the backend stamps ----------
thow, tback, tstamp, tver, tfirst, tlast = (T(7, "how does", 0.8), T(7, "backend signs", 3.0), T(7, "signs each", 5.0),
                                            T(7, "verifies it", 7.0), T(7, "backend stamps first", 9.5), T(7, "alice signs last", 11.0))


def seal(cx, cy, label, fill=LIME, ink=G, r=26):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{ink}" stroke-width="2"/>'
            + txt(cx, cy + 4.5, label, 12, ink, weight=700))


write("BackendStamp",
      up(.4, slip(112, 92, 112, 120, "operation", ["swap", "for Alice"]))
      + during(thow, tstamp, qmark(322, 40))
      + up(tback, station(8, 30, 100, 84, "backend", LW) + txt(58, 78, "the app's", 12, MUT) + txt(58, 96, "server", 12, MUT))
      + fade(tback + .5, arrow(100, 116, 118, 136, LW))
      + pop(tstamp, seal(150, 184, "stamp"))
      + up(tver, pm_box(244, 88, 108, 130))
      + fade(tver + .3, arrow(226, 150, 242, 150, LIME))
      + pop(tver + .6, chip(252, 130, 92, "✓ stamp", LIME, G))
      + pop(tfirst, seal(150, 232, "1", LW, G, 16) + txt(176, 237, "backend stamps", 13, LW, "start", weight=600))
      + pop(tlast, seal(150, 270, "2", LIME, G, 16) + txt(176, 275, "Alice signs", 13, LW, "start", weight=600)))

# ---------- 8 what the stamp covers ----------
tsnd, tdo, tgas, tnon, tdead, tchain, tpm, tcopy, tamt, tlate = (
    T(8, "who is sending", 1.0), T(8, "what they will do", 2.0), T(8, "gas limits", 3.0), T(8, "a nonce", 4.0), T(8, "a deadline", 4.6),
    T(8, "the chain", 5.6), T(8, "this paymaster", 6.3), T(8, "copy it", 7.5), T(8, "change the swap", 9.0), T(8, "past the deadline", 10.8))
fields = [("sender", tsnd), ("call", tdo), ("gas and price", tgas), ("nonce", tnon), ("deadline", tdead), ("chain", tchain), ("paymaster", tpm)]
chips = ""
for i, (name, t) in enumerate(fields):
    cx, cy = 22 + (i % 2) * 162, 40 + (i // 2) * 32
    chips += pop(t, chip(cx, cy, 154, "✓ " + name, G, LIME, LIME, h=26))


def refused(y, t, label):
    return up(t, chip(22, y, 276, label, P, LW, CORAL, h=28)) + pop(t + .4, cross(326, y + 21, fs=24))


write("StampScope",
      fade(.2, rect(12, 8, 336, 164, P, 12, LW, 2) + txt(180, 30, "the stamp signs", 14, LW, weight=600))
      + chips
      + refused(184, tcopy, "copied onto Mallory's operation")
      + refused(218, tamt, "swap amount changed")
      + refused(252, tlate, "sent after the deadline"))

# ---------- 9 the walk ----------
tnew, tsta, tsg9, tdel, tbuild, thold, tchk9, trun = (
    T(9, "does not exist", 0.8), T(9, "backend stamps", 2.5), T(9, "alice signs", 4.0), T(9, "bundler delivers", 5.0),
    T(9, "builds her account", 6.5), T(9, "holds the worst case", 8.0), T(9, "checks the stamp", 10.0), T(9, "swap runs", 11.5))
write("FirstSwap",
      up(tsta, chip(8, 12, 106, "backend", P, LW, LW, h=34)) + up(tdel, chip(127, 12, 106, "bundler", P, LW, LW, h=34))
      + up(tbuild, chip(246, 12, 106, "EntryPoint", P, LW, LIME, h=34))
      + fade(.3, slip(18, 56, 86, 72, "operation", []))
      + pop(tsta, chip(24, 86, 74, "stamp ✓", LIME, G, h=20, fs=12))
      + pop(tsg9, chip(24, 108, 74, "Alice ✓", "#fff", G, G, h=18, fs=12))
      + fade(tdel, arrow(108, 92, 140, 62, LW) + slip(137, 70, 86, 40, "operation"))
      + fade(tbuild - .3, arrow(226, 66, 272, 52, LW))
      + out(tbuild + .2, fade(.3, ghost(10, 150, 176, 116) + txt(98, 176, "no account yet", 13, MUT)))
      + fade(tbuild + .55, rect(10, 150, 176, 116, P, 14, LIME, 3) + txt(98, 172, "Alice's account", 13, LW, weight=600) + chip(22, 226, 152, "0 ether", CORAL, INK))
      + out(trun + .2, fade(tbuild + .55, chip(22, 186, 152, f"{TOKENS} tokens", LIME, G)))
      + fade(trun + .55, chip(22, 186, 152, f"swapped: {TOKENS} ✓", "#fff", G))
      + fade(.4, pm_box(200, 150, 152, 116))
      + out(thold + .3, fade(.6, txt(276, 204, START + " ETH", 16, LIME, weight=700)))
      + fade(thold + .65, txt(276, 204, "held " + WORST, 16, CORAL, weight=700))
      + pop(tchk9, chip(214, 222, 124, "✓ stamp ok", LIME, G))
      + caption(trun + .6, "no ether needed", LIME, 290))

# ---------- 10 the real cost ----------
tstart, tworst10, treal, trest, tzero = (T(10, "started at one", 1.0), T(10, "worst case was", 3.0), T(10, "really cost", 5.0),
                                         T(10, "rest went back", 7.5), T(10, "stayed at zero", 9.0))
W = 300
wc = W * int(F["swap.cost_wei"]) / int(F["swap.worst_wei"])
write("RealCost",
      up(.4, chip(60, 12, 240, f"deposit: {START} ETH", P, LW, LIME, h=34, fs=14))
      + fade(tworst10, txt(30, 74, f"held: {WORST} ETH, worst case", 14, LW, "start", weight=600))
      + f'<g class="grow" style="--d:{tworst10:.2f}s">' + rect(30, 84, W, 42, LW, 6) + "</g>"
      + pop(treal, rect(30, 84, wc, 42, CORAL, 6) + txt(30 + wc / 2, 110, "cost", 13, INK, weight=700) + txt(30, 150, f"{COST} ETH", 15, CORAL, "start", weight=700))
      + pop(trest, rect(30 + wc, 84, W - wc, 42, LIME, 6) + txt(30 + wc + (W - wc) / 2, 110, "goes back", 13, G, weight=700))
      + up(trest + .3, chip(60, 170, 240, f"deposit: {END} ETH", LIME, G, h=34, fs=14))
      + pop(tzero, chip(60, 222, 240, "Alice's ether: 0", "#fff", G, h=34, fs=14))
      + caption(tzero + .5, "she never needed any", LW, 284))

# ---------- 11 a failed swap still costs ----------
task11, trev11, tbun11, tpaid11, tcount = (T(11, "asks for more", 1.0), T(11, "it reverts", 3.0), T(11, "bundle still", 4.0),
                                            T(11, "paymaster paid", 5.5), T(11, "count every", 8.0))
write("RevertedStillPaid",
      up(task11, chip(48, 12, 264, f"swap {F['revert.asked_tokens']}, she holds {F['revert.holds_tokens']}", "#fff", G, h=34, fs=14))
      + fade(.3, rect(10, 58, 340, 100, P, 14, LW, 3) + txt(180, 80, "bundle transaction", 14, LW, weight=600))
      + pop(trev11, chip(24, 94, 140, "✗ swap reverts", CORAL, INK))
      + pop(tbun11, chip(196, 94, 140, "status: success", LIME, G))
      + up(tpaid11, pm_box(10, 168, 140, 72) + txt(80, 224, f"-{REVERT} ETH", 17, CORAL, weight=700))
      + fade(tpaid11 + .5, arrow(152, 204, 204, 204, CORAL))
      + up(tpaid11 + .6, station(208, 168, 142, 72, "bundler", LW) + txt(279, 224, "paid", 14, LIME, weight=700))
      + pop(tcount, chip(30, 250, 300, "budget: count every stamp", LW, G, h=30)))

# ---------- 12 paying in tokens ----------
teth, tfrom, tallow, tprice, tbefore, tafter, tstake = (
    T(12, "still pays ether", 1.0), T(12, "takes tokens", 2.0), T(12, "allow it", 3.5), T(12, "needs a price", 5.0),
    T(12, "takes the worst case", 7.0), T(12, "returns the extra", 8.5), T(12, "needs a stake", 10.0))
write("TokenPaymaster",
      fade(.2, vault(8, 40, 104, 112, "Alice", False) + txt(60, 98, "tokens", 13, MUT))
      + up(teth, pm_box(248, 40, 104, 112) + txt(300, 98, "pays ether", 13, LIME, weight=600))
      + fade(tfrom, arrow(116, 66, 244, 66, LW))
      + pop(tallow, chip(12, 112, 96, "✓ approve", LIME, G, h=28))
      + up(tprice, chip(60, 8, 240, f"toy rate: 1 ETH = {RATE} tokens", P, LW, LW, h=28, fs=12))
      + fade(tbefore, txt(180, 88, "before: " + TAKEN, 14, LIME, weight=700))
      + during(tbefore, tbefore + 1.1, move(tbefore + .35, -118, 0, coin(230, 66, "", r=11)))
      + fade(tafter, arrow(244, 134, 116, 134, LIME) + txt(180, 158, "after: " + BACK + " back", 14, LIME, weight=700))
      + during(tafter, tafter + 1.1, move(tafter + .35, 118, 0, coin(130, 134, "", r=11)))
      + pop(tafter + .9, chip(92, 176, 176, "kept: " + KEPT + " tokens", "#fff", G, h=32, fs=14))
      + up(tstake, chip(40, 222, 280, "public mempool: needs a stake", P, LW, LW, h=30))
      + caption(tstake + .5, "second step: postOp", MUT, 280))

# ---------- 13 charge only afterwards ----------
tchk13, trunb, tmove13, tfail13, tundo, tnothing13, tfirst13 = (
    T(13, "check a users balance", 1.0), T(13, "call runs in between", 3.5), T(13, "moves all the tokens", 5.0), T(13, "charge fails", 6.5),
    T(13, "undid the call", 7.5), T(13, "for nothing", 9.0), T(13, "take the worst case first", 10.5))


def step(x, label, stroke):
    return rect(x, 14, 104, 52, P, 10, stroke, 3) + "".join(txt(x + 52, 36 + i * 19, l, 13, LW, weight=600) for i, l in enumerate(label))


write("ChargeAfter",
      up(tchk13, step(8, ["check", "balance ✓"], LIME)) + up(trunb, step(128, ["the call", "runs"], LW))
      + up(tfail13 - .4, step(248, ["charge", "after"], CORAL))
      + fade(.3, chip(20, 90, 130, "Mallory's account", P, LW, LW, h=30) + chip(210, 90, 130, "elsewhere", P, LW, MID, h=30))
      + out(tmove13, fade(.5, coin(85, 150, F["postpay.holds_tokens"], r=24)))
      + during(tmove13, tundo, move(tmove13, -190, 0, coin(275, 150, F["postpay.holds_tokens"], CORAL, INK, r=24)))
      + fade(tundo + .35, move(tundo + .35, 190, 0, coin(85, 150, F["postpay.holds_tokens"], r=24)))
      + pop(tfail13, cross(300, 92, fs=28))
      + pop(tundo, chip(104, 182, 152, "call undone", "#fff", G))
      + up(tnothing13, chip(20, 220, 180, f"paymaster: -{POSTPAY} ETH", CORAL, INK, h=30) + txt(270, 240, "no tokens", 14, CORAL, weight=600))
      + up(tfirst13, chip(60, 260, 240, "take the worst case first", LIME, G, h=30)))

# ---------- 14 the flood ----------
tfree, task14, tcost14, tran, tref14 = (T(14, "free to make", 0.8), T(14, "thousands of them", 2.5), T(14, "costs mallory nothing", 4.5),
                                         T(14, "could not cover", 8.0), T(14, "refused", 10.0))
drops = [task14 + 1.0 + i * max((tran - task14 - 1.0) / 10, .25) for i in range(10)]
grid = ""
for i in range(24):
    col, row = i % 4, i // 4
    grid += pop(task14 + i * .14, rect(92 + col * 30, 44 + row * 30, 24, 24, CORAL, 6) + txt(104 + col * 30, 61 + row * 30, "new", 9 + 3, INK, weight=700))
write("FakeFlood",
      fade(.2, person(42, 90, "Mallory", CORAL))
      + grid
      + pop(tcost14, chip(14, 232, 196, "Mallory pays: 0", CORAL, INK, h=30))
      + fade(.3, txt(300, 34, "deposit", 13, LW, weight=600)) + fade(.4, tank(258, 42, 86, 180, drops))
      + fade(task14 + 1.0, arrow(214, 130, 252, 130, CORAL, 3, True))
      + pop(tran, txt(300, 244, "stops at", 13, CORAL, weight=600) + txt(300, 264, S["none.empty_after_fakes"] + " fakes", 14, CORAL, weight=700))
      + pop(tref14, chip(14, 268, 196, "new users refused", "#fff", G, h=28)))

# ---------- 15 a cap per account ----------
tacc, tsame, tbud, tspend, tone = (T(15, "per account", 1.0), T(15, "nothing changes", 3.0), T(15, "daily budget", 6.0), T(15, "uses most", 8.0),
                                   T(15, "only one of twenty", 9.5))


def case(y, title, left_frac, real, t, t_res, col):
    s = up(t, rect(10, y, 340, 62, P, 10, col, 2) + txt(22, y + 22, title, 13, LW, "start", weight=700)
           + txt(22, y + 48, "deposit left", 12, MUT, "start") + rect(108, y + 38, 130, 14, MID, 4))
    s += fade(t_res, rect(108, y + 38, max(130 * left_frac, 3), 14, LIME, 4) + txt(296, y + 22, "real served", 12, MUT)
              + txt(296, y + 49, f"{real} of {S['flood.real']}", 16, CORAL if int(real) < int(S['flood.real']) else LIME, weight=700))
    return s


dep = int(S["flood.deposit_wei"])
write("AccountCap",
      fade(.2, txt(180, 24, f"toy: {S['flood.fakes']} fake, {S['flood.real']} real", 13, MUT, weight=600))
      + case(36, "no limit", int(S["none.left"]) / dep, S["none.real"], .5, .9, MID)
      + case(108, "one per account", int(S["account.left"]) / dep, S["account.real"], tacc, tsame, CORAL)
      + case(180, "daily budget only", int(S["budget.left"]) / dep, S["budget.real"], tbud, tone, CORAL)
      + caption(tone + .6, "a fake account is a new account", LW, 278))

# ---------- 16 the customer and the day ----------
tsig16, tbud16, tmal, treal16, trl = (T(16, "signed in customers", 1.0), T(16, "days budget", 4.0), T(16, "mallory gets one", 6.5),
                                      T(16, "all twenty", 8.0), T(16, "rate limiting", 10.0))
bfrac = int(S["customer.spent"]) / int(S["flood.budget_wei"])
write("CustomerCap",
      up(tsig16, station(128, 36, 104, 158, "backend", LIME) + txt(180, 90, "signed in?", 13, LW, weight=600) + txt(180, 116, "one each", 13, LIME, weight=700))
      + fade(.3, person(46, 34, "Mallory", CORAL) + person(46, 130, "users"))
      + fade(tsig16 + .3, arrow(74, 60, 124, 76, CORAL) + arrow(74, 156, 124, 140, LIME))
      + up(.5, pm_box(252, 36, 100, 158) + txt(302, 100, "stamps", 13, MUT))
      + fade(tsig16 + .8, arrow(234, 114, 250, 114, LIME))
      + pop(tmal, chip(262, 108, 80, "Mallory: " + S["customer.fake"], CORAL, INK, h=30, fs=12))
      + pop(treal16, chip(262, 146, 80, "real: " + S["customer.real"], LIME, G, h=30, fs=13))
      + up(tbud16, txt(20, 224, f"day's budget {eth(S['flood.budget_wei'])} ETH", 13, LW, "start", weight=600) + rect(20, 232, 320, 18, MID, 6))
      + fade(treal16 + .4, rect(20, 232, 320 * bfrac, 18, LIME, 6) + txt(340, 224, f"used {eth(S['customer.spent'], 3)}", 13, LIME, "end", weight=700))
      + pop(trl, chip(60, 260, 240, "see: rate limiting", P, LW, LW, h=28)))
