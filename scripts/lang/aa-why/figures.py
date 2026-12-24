"""Generate the aa-why short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-why/figures.py src/components/shorts/figures/aa-why
Amounts come from cmd/facts.out, the output of the checked Foundry run. Animation timings come from the narration's word
timings in public/shorts/aa-why/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-why"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checked facts ----------
FACTS = dict(l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())


def eth(key):
    return f"{int(FACTS[key]) / 1000:g}"


PLAIN = eth("plain.before_milli")
START, LIMIT, SMALL, AFTER_S = eth("walk.start_milli"), eth("walk.limit_milli"), eth("walk.small_milli"), eth("walk.after_small_milli")
BIG, AFTER_B = eth("walk.big_milli"), eth("walk.after_big_milli")
SPLITS = int(FACTS["split.payments"])
DAYS = FACTS["idle.days"]
assert eth("plain.after_milli") == "0" and eth("split.after_milli") == "0" and eth("idle.balance_milli") == START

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


# ---------- 1 cover ----------
write("Cover", pop(.2, vault(40, 40, 170, 190, "one account", lx=125, ly=130))
      + up(.6, key_card(71, 244, "one key"))
      + up(1.0, rect(226, 40, 110, 190, "none", 14, LIME, 2, True) + txt(281, 66, "rules?", 16, LIME, weight=600))
      + pop(1.3, chip(236, 84, 90, "a limit", fs=13))
      + pop(1.5, chip(236, 124, 90, "two people", fs=13))
      + pop(1.7, chip(236, 164, 90, "recovery", fs=13)))

# ---------- 2 phone in the river ----------
tf, ts, tq = T(2, "falls into a river", 3.5), T(2, "still on the chain", 6), T(2, "can anyone", 8.5)
phone = (rect(40, 40, 80, 130, "#fff", 12) + rect(48, 54, 64, 96, G, 6)
         + txt(80, 76, "Alice", 13, LW, weight=600) + key_icon(62, 110, LIME) + txt(80, 140, "only copy", 12, MUT))
waves = "".join(f'<path d="M{x} {y} q12 -10 24 0 t24 0" fill="none" stroke="{MUT}" stroke-width="3"/>'
                for y in (228, 244) for x in (20, 70, 120))
splash = "".join(line(x, 214, x + dx, 198, LW, 3) for x, dx in ((55, -12), (80, 0), (105, 12)))
write("PhoneRiver",
      fade(.2, txt(80, 28, "Alice's phone", 13, MUT) + waves)
      + out(tf + .9, move(tf, 0, -70, f'<g transform="translate(0,70)">{phone}</g>'))
      + pop(tf + .9, splash)
      + fade(tf + 1.0, f'<g opacity=".45">{rect(40, 205, 80, 40, "#fff", 8)}{key_icon(62, 225, G)}</g>')
      + fade(.4, vault(206, 60, 130, 150, "her address", lock=False) + txt(271, 120, "still there", 12, MUT))
      + fade(.4, txt(271, 158, f"{PLAIN} ETH", 26, LW, head=True))
      + pop(ts, rect(212, 130, 118, 40, "none", 10, LIME, 3))
      + pop(tq, f'<circle cx="171" cy="135" r="22" fill="{CORAL}"/>' + txt(171, 145, "?", 28, INK, weight=700))
      + caption(tq + .4, "who can move it?", LW))

# ---------- 4 one lock ----------
th, tt, tn, tl = T(4, "whoever holds", 1.8), T(4, "takes what they like", 3.0), T(4, "never asks", 4.5), T(4, "lose the key", 7.0)
shut = vault(100, 40, 160, 170, "the vault", lx=180, ly=130)
open_ = (rect(100, 40, 160, 170, P, 14, LW, 3) + txt(180, 62, "the vault", 13, MUT, weight=600)
         + rect(114, 74, 132, 122, G, 8)
         + "".join(f'<ellipse cx="{x}" cy="{y}" rx="20" ry="8" fill="{LIME}"/>' for x, y in ((150, 178), (196, 178), (173, 164), (219, 164), (150, 150)))
         + f'<polygon points="260,40 300,58 300,212 260,210" fill="{MID}" stroke="{LW}" stroke-width="3"/>')
t_shut2 = tl + .2
write("OneLock",
      out(th + .5, shut) + during(th + .85, tl, open_) + fade(t_shut2 + .35, shut)
      + up(.5, key_card(18, 232, "any holder", LIME, G, 120))
      + during(th, tl, arrow(80, 228, 150, 160, LIME))
      + during(tt + .1, tl, chip(268, 232, 80, "takes all", CORAL, INK, fs=13))
      + during(tn, tl, chip(12, 70, 78, "who?", P, MUT, MID, fs=13) + chip(12, 112, 78, "how much?", P, MUT, MID, fs=13) + cross(51, 164))
      + fade(tl, rect(16, 230, 124, 36, G, 8))
      + fade(tl + .2, key_card(18, 232, "key lost", MID, MUT, 120) + cross(150, 254))
      + caption(tl + 1.0, "no key, the door stays shut", CORAL, 288))

# ---------- 5 a vault with a rule panel ----------
tc, t2, tr, tb = T(5, "cap each payment", 2.5), T(5, "two people", 4.0), T(5, "replace a lost key", 5.5), T(5, "rules belong", 7.0)


def panel(rows, x=170, y=48, w=166, h=168):
    s = rect(x, y, w, h, G, 10, LIME, 2) + txt(x + w / 2, y + 22, "rule panel", 13, LIME, weight=600)
    for i, r in enumerate(rows):
        s += r(x + 8, y + 34 + i * 42, w - 16)
    return s


def row(label, t, fill=P):
    return lambda x, y, w: up(t, chip(x, y, w, label, fill, LW, h=34))


write("RulePanel",
      fade(.2, vault(16, 30, 328, 206, None, lock=False) + txt(90, 56, "the vault", 13, MUT, weight=600))
      + fade(.2, f'<circle cx="90" cy="134" r="30" fill="{LW}"/><circle cx="90" cy="127" r="8" fill="{G}"/>' + rect(86, 130, 8, 18, G, 2))
      + fade(.5, panel([row("cap each payment", tc), row("two for a big one", t2), row("replace lost key", tr)]))
      + pop(tb, rect(166, 44, 174, 176, "none", 12, LW, 3))
      + caption(tb + .3, "rules live in the vault, not the key"))

# ---------- 6 plain account ----------
tk, ts2, tpb, tc0, tn0 = T(6, "key pair", 2.0), T(6, "secret number", 3.0), T(6, "public one", 4.5), T(6, "no code", 6.0), T(6, "no rules", 7.0)
write("PlainAccount",
      fade(.2, rect(24, 24, 312, 76, P, 14, LW, 3) + txt(180, 50, "Alice's account", 15, LW, weight=600) + txt(180, 82, f"{PLAIN} ETH", 24, LIME, head=True))
      + up(tk, txt(180, 124, "a key pair", 13, MUT))
      + up(ts2, key_card(24, 136, "secret, signs", CORAL, INK, 148))
      + up(tpb, key_card(188, 136, "public", LW, G, 148))
      + pop(tc0, rect(24, 190, 148, 54, "none", 10, MUT, 2, True) + txt(98, 213, "code", 13, MUT) + txt(98, 234, "empty", 14, LW, weight=600))
      + pop(tn0, rect(188, 190, 148, 54, "none", 10, MUT, 2, True) + txt(262, 213, "rules", 13, MUT) + txt(262, 234, "none", 14, LW, weight=600))
      + caption(tn0 + .5, "externally owned account"))

# ---------- 7 the key can do anything ----------
ta, tx, tot, tnk = T(7, "without it", 3.0), T(7, "one transfer", 4.5), T(7, "all three", 6.5), T(7, "second opinion", 8.0)
tfull = 1.2
send_t = tot + .2
write("AnyThing",
      fade(.2, vault(18, 30, 150, 120, "Alice", lock=False))
      + out(send_t, fade(.2, txt(93, 105, f"{PLAIN} ETH", 28, LIME, head=True)))
      + fade(send_t + .35, txt(93, 105, "0 ETH", 28, CORAL, head=True))
      + fade(.2, vault(240, 30, 102, 120, "supplier", lock=False) + txt(291, 105, "?", 28, MID, head=True))
      + fade(send_t + .7, rect(248, 74, 86, 44, P, 6) + txt(291, 105, f"{PLAIN} ETH", 22, LIME, head=True))
      + fade(tx, arrow(172, 92, 234, 92, LIME) + txt(203, 80, "1 tx", 12, MUT) + txt(180, 20, "our test: fees set aside", 12, MUT))
      + pop(tfull, chip(24, 170, 150, "signature", P, LW, LIME) + tick(160, 190))
      + up(tnk - .4, chip(186, 170, 150, "a second person?", G, MUT, MID, dash=True))
      + up(tnk - .2, chip(24, 208, 150, "a limit?", G, MUT, MID, dash=True))
      + up(tnk, chip(186, 208, 150, "a delay?", G, MUT, MID, dash=True))
      + pop(tnk + .4, txt(261, 254, "never asked", 13, CORAL, weight=600))
      + caption(tnk + .7, "one signature is the only check", LW))

# ---------- 8 two signatures ----------
tw, tcs, tsh, tev, toc = T(8, "both of them", 3.0), T(8, "checks one signature", 5.5), T(8, "share that key", 8.0), T(8, "whole vault", 10.0), T(8, "off the chain", 12.0)
write("TwoSignatures",
      fade(.2, person(52, 30, "Bob") + person(308, 30, "Alice"))
      + up(tw, rect(96, 20, 168, 52, "none", 10, LIME, 2, True) + txt(180, 42, f"over {LIMIT} ETH:", 13, LIME, weight=600) + txt(180, 62, "Bob and Alice", 13, LIME, weight=600))
      + fade(.2, vault(116, 116, 128, 100, "plain account", lock=False))
      + pop(tcs, chip(128, 150, 104, "1 signature", CORAL, INK) + txt(180, 204, "of one key", 12, MUT))
      + up(tsh, key_card(6, 128, "the key", LW, G, 90)) + up(tsh + .25, key_card(264, 128, "a copy", LW, G, 88))
      + fade(tev, arrow(98, 146, 114, 156, CORAL) + arrow(262, 146, 246, 156, CORAL))
      + pop(tev + .2, chip(6, 174, 90, "takes all", CORAL, INK) + chip(264, 174, 90, "takes all", CORAL, INK))
      + fade(toc, chip(60, 232, 240, "splitting a key: off chain", P, MUT, MID, fs=13))
      + caption(tev + .5, "the chain cannot ask for two", LW))

# ---------- 9 steps and fees ----------
t1s, t2s, tfe, tno = T(9, "approving a token", 3.0), T(9, "then spending", 4.5), T(9, "fee must be paid", 6.5), T(9, "no ether", 8.5)


def envelope(x, y, title, sub):
    return (rect(x, y, 138, 62, "#fff", 8) + f'<path d="M{x + 8} {y + 8} L{x + 69} {y + 32} L{x + 130} {y + 8}" fill="none" stroke="{MID}" stroke-width="2"/>'
            + rect(x + 14, y + 34, 110, 22, "#fff", 4) + txt(x + 69, y + 50, title, 14, G, weight=700) + txt(x + 69, y + 82, sub, 12, MUT))


write("StepsFees",
      up(t1s, envelope(18, 22, "approve", "transaction 1"))
      + up(t2s, envelope(204, 22, "spend", "transaction 2"))
      + fade(t2s, arrow(160, 53, 200, 53, MUT))
      + up(.5, rect(18, 128, 150, 100, P, 12, LW, 2) + txt(93, 150, "Alice holds", 13, MUT) + txt(93, 186, "tokens", 22, LIME, head=True) + txt(93, 213, "plenty", 13, MUT))
      + fade(tfe, rect(192, 128, 150, 100, P, 12, CORAL, 2) + txt(267, 150, "for the fee", 13, MUT) + txt(267, 186, "ether", 22, LW, head=True))
      + pop(tno, txt(267, 214, "0 ETH", 16, CORAL, weight=700))
      + pop(tno + .6, chip(80, 238, 200, "cannot send them", CORAL, INK))
      + caption(tno + 1.0, "on its own, a plain account", MUT, 290))

# ---------- 10 a contract holds rules ----------
tnk2, tcd, tmv, t1o, t2o = T(10, "no private key", 3.0), T(10, "code decides", 4.5), T(10, "moves the money", 6.5), T(10, "one owner can pay", 8.5), T(10, "both must agree", 10.5)
write("ContractRules",
      fade(.2, vault(16, 24, 328, 226, None, lock=False) + txt(100, 50, "shop contract", 14, LW, weight=600))
      + txt(180, 16, "our test contract", 12, MUT)
      + pop(tnk2, chip(34, 64, 132, "no private key", G, MUT, MID, dash=True))
      + up(tcd, rect(34, 104, 132, 60, G, 8) + "".join(rect(44, 114 + i * 13, w, 6, MID, 3) for i, w in enumerate((88, 108, 70, 98))) + txt(100, 180, "code decides", 12, MUT))
      + fade(tmv, txt(100, 228, f"{START} ETH", 30, LIME, head=True))
      + fade(.5, rect(180, 40, 150, 194, G, 10, LIME, 2) + txt(255, 62, "rules", 14, LIME, weight=600))
      + up(t1o, rect(190, 76, 130, 62, P, 8) + txt(255, 99, f"up to {LIMIT} ETH", 13, LW, weight=600) + txt(255, 124, "one owner", 14, LIME, weight=700))
      + up(t2o, rect(190, 148, 130, 62, P, 8) + txt(255, 171, f"over {LIMIT} ETH", 13, LW, weight=600) + txt(255, 196, "both owners", 14, LIME, weight=700))
      + caption(t2o + .5, "the rule panel is code", LIME, 278))

# ---------- shared walk scene ----------
def scene(bal_nodes, sup_nodes):
    return (fade(.2, vault(12, 42, 122, 116, "shop vault", lock=False)) + bal_nodes
            + fade(.2, vault(226, 42, 122, 116, "supplier", lock=False)) + sup_nodes)


def amount(x, v, col=LIME, fs=26):
    return txt(x, 112, f"{v} ETH", fs, col, head=True)


# ---------- 11 the walk ----------
th, t1a, t1p, tn5, tov, tref, tapv, tag, tpay, trem = (T(11, "holds ten", 1.5), T(11, "asks to pay", 3.0), T(11, "it pays", 6.0), T(11, "next five", 7.0), T(11, "over the limit", 8.0),
                                                   T(11, "contract refuses", 9.0), T(11, "alice approves", 11.0), T(11, "asks again", 13.0), T(11, "now it pays", 14.0), T(11, "remain", 15.5))
TOTAL = eth("walk.supplier_milli")
TOY = "our test contract"
cover_sup = rect(232, 90, 110, 30, P, 4)
write("WalkPayments",
      scene(out(t1p + .2, fade(th, amount(73, START))) + during(t1p + .55, tpay + .2, amount(73, AFTER_S)) + fade(tpay + .55, amount(73, AFTER_B)),
            out(t1p + .7, fade(.4, amount(287, 0, MID))) + during(t1p + 1.0, tpay + .7, amount(287, SMALL)) + fade(tpay + 1.05, amount(287, TOTAL)))
      + txt(180, 176, TOY, 12, MUT)
      + during(t1a, tn5, chip(108, 8, 144, f"Bob: pay {SMALL}", LW, G))
      + during(tn5 + .3, tag, chip(108, 8, 144, f"Bob: pay {BIG}", LW, G))
      + fade(tag + .3, chip(108, 8, 144, f"Bob: pay {BIG} again", LW, G))
      + during(t1p, tn5, arrow(138, 100, 222, 100, LIME))
      + during(t1p - .9, tn5, chip(30, 184, 180, f"{SMALL} is under {LIMIT}", P, LW, LIME) + tick(226, 204))
      + during(t1p, tn5, chip(236, 184, 100, "paid", LIME, G))
      + pop(tov, chip(30, 184, 180, f"{BIG} is over {LIMIT}", P, LW, CORAL) + cross(226, 204))
      + during(tref, tapv, chip(236, 184, 100, "refused", CORAL, INK))
      + during(tref + .3, tapv, chip(30, 224, 180, "Alice: not yet", G, MUT, MID, dash=True))
      + pop(tapv + .2, chip(30, 224, 180, "Alice approves", P, LW, LIME) + tick(226, 244))
      + fade(tpay, arrow(138, 100, 222, 100, LIME))
      + pop(tpay + .3, chip(236, 224, 100, "paid", LIME, G))
      + caption(trem, f"{AFTER_S} − {BIG} = {AFTER_B} ETH left", LIME, 284))

# ---------- 14 split trap ----------
tsn, teach, tem, tadd = T(12, "one owner sends", 3.0), T(12, "within the limit", 5.5), T(12, "vault empties", 7.0), T(12, "must add up", 9.0)
step = max(0.25, (tem - tsn) / SPLITS)
coins = ""
for i in range(SPLITS):
    x, y = 36 + (i % 5) * 34, 92 + (i // 5) * 40
    t = tsn + .3 + i * step
    coins += out(t, f'<circle cx="{x}" cy="{y}" r="15" fill="{LIME}"/>' + txt(x, y + 5, LIMIT, 14, G, weight=700))
    gx, gy = 216 + (i % 5) * 29, 92 + (i // 5) * 40
    coins += pop(t + .15, f'<circle cx="{gx}" cy="{gy}" r="12" fill="{CORAL}"/>' + txt(gx, gy + 4.5, LIMIT, 13, INK, weight=700))
tlast = tsn + .3 + SPLITS * step
write("SplitTrap",
      fade(.2, rect(10, 36, 188, 122, P, 12, LW, 3) + txt(104, 58, "shop vault", 13, MUT, weight=600)
           + txt(274, 58, "sent out", 13, MUT, weight=600))
      + txt(104, 172, "our test contract", 12, MUT)
      + coins
      + pop(tsn, chip(94, 4, 172, f"{SPLITS} × pay {LIMIT} ETH", LW, G))
      + pop(teach, chip(24, 176, 152, f"each: {LIMIT} is ok", P, LW, LIME) + tick(188, 196))
      + pop(max(tem, tlast + .2), chip(206, 176, 138, "vault: 0 ETH", CORAL, INK))
      + up(tadd, rect(24, 220, 312, 42, G, 10, LIME, 2) + txt(180, 246, "count what already went out", 14, LIME, weight=600))
      + caption(tadd + .5, f"no second approval, {START} ETH gone", CORAL, 288))

# ---------- 15 waits for a caller ----------
tcl, tyr, tneed, tsig = T(13, "something calls it", 2.0), T(13, "for a year", 4.0), T(13, "need plain accounts", 7.5), T(13, "sign the call", 9.0)
write("WaitsCaller",
      fade(.2, vault(168, 30, 176, 160, "shop contract", lock=False))
      + fade(.2, txt(256, 110, f"{START} ETH", 30, LIME, head=True))
      + pop(tcl, chip(190, 132, 132, "no send button", G, MUT, MID, dash=True))
      + out(tyr + 1.0, fade(.2, rect(22, 40, 100, 80, "#fff", 8) + rect(22, 40, 100, 22, CORAL, 8) + txt(72, 100, "day 0", 18, G, weight=700)))
      + fade(tyr + 1.35, rect(22, 40, 100, 80, "#fff", 8) + rect(22, 40, 100, 22, CORAL, 8) + txt(72, 100, f"day {DAYS}", 18, G, weight=700))
      + pop(tyr + 1.8, txt(72, 140, "nothing moved", 13, LW, weight=600))
      + up(tneed, person(50, 176, "Alice") + chip(92, 194, 62, "ether", LIME, G))
      + fade(tsig, arrow(100, 184, 166, 150, LIME) + txt(122, 156, "call", 13, LIME, weight=600))
      + pop(tsig + .6, rect(164, 26, 184, 168, "none", 16, LIME, 3) + txt(256, 214, "now it runs", 14, LIME, weight=600))
      + caption(tsig + 1.0, "it only answers calls", LW, 282))

# ---------- 16 account abstraction ----------
tmk, tsg, tact, tad = T(14, "a contract", 2.0), T(14, "valid signature", 4.0), T(14, "actions are allowed", 6.0), T(14, "one address", 8.0)
write("LetItDecide",
      fade(.2, vault(16, 22, 328, 184, None, lock=False))
      + pop(tmk, txt(180, 48, "your account is a contract", 15, LIME, weight=600))
      + up(tsg, chip(34, 64, 292, "is this signature valid?", G, LW, LIME, h=40, fs=15))
      + up(tact, chip(34, 114, 292, "is this action allowed?", G, LW, LIME, h=40, fs=15))
      + fade(.3, txt(180, 190, "one address", 13, MUT, code=False))
      + pop(tad, chip(34, 222, 92, "limits", LIME, G)) + pop(tad + .5, chip(134, 222, 92, "approvals", LIME, G)) + pop(tad + 1.0, chip(234, 222, 92, "recovery", LIME, G))
      + caption(tad + 1.5, "account abstraction", LW, 282))

# ---------- 17 two paths ----------
tone, tbu, twr, toth, tbor, teit = T(15, "in one", 2.0), T(15, "bundler", 3.0), T(15, "normal transaction", 5.0), T(15, "in the other", 6.5), T(15, "borrows contract code", 8.0), T(15, "either way", 10.0)
write("TwoPaths",
      fade(.2, txt(16, 24, "path one: ERC-4337", 13, MUT, "start", weight=600) + txt(16, 156, "path two: EIP-7702", 13, MUT, "start", weight=600))
      + up(tone, chip(12, 40, 90, "request", "#fff", G, h=40))
      + fade(tbu, arrow(104, 60, 128, 60)) + up(tbu, chip(130, 40, 90, "bundler", LW, G, h=40))
      + fade(twr, arrow(222, 60, 248, 60) + txt(235, 100, "normal transaction", 12, LIME))
      + up(twr, chip(250, 40, 100, "your account", P, LW, LIME, h=40, fs=13))
      + up(toth, chip(12, 176, 120, "plain account", P, LW, LW, h=44))
      + fade(tbor, arrow(134, 198, 220, 198, LIME, 3, True) + txt(177, 188, "code pointer", 12, LIME))
      + up(tbor, chip(222, 176, 128, "contract code", P, LW, LIME, h=44))
      + pop(teit, key_card(130, 108, "a key", CORAL, INK, 90) + key_card(12, 232, "a key", CORAL, INK, 90))
      + caption(teit + .6, "a key holder still starts it", LW, 288))

# ---------- 18 old keys ----------
tany, tbw, tsnd, trm, tgd = T(16, "way in", 2.5), T(16, "borrows code", 4.5), T(16, "send transactions", 7.5), T(16, "change or remove", 9.0), T(16, "guard it", 10.5)
write("OldKeys",
      fade(.2, vault(150, 30, 194, 186, "account", lock=False))
      + fade(.2, rect(166, 66, 162, 58, G, 10, LIME, 2) + txt(247, 90, "rules: limit,", 13, LIME, weight=600) + txt(247, 110, "two approvals", 13, LIME, weight=600))
      + up(.5, key_card(12, 68, "old key", CORAL, INK, 100))
      + fade(tany, arrow(116, 90, 148, 90, CORAL) + txt(62, 54, "still a way in", 13, CORAL, weight=600))
      + up(tbw, chip(172, 146, 150, "borrowed code", P, LW, LW, h=34))
      + fade(tsnd, f'<path d="M62 102 L62 232 L206 232" fill="none" stroke="{CORAL}" stroke-width="3"/>' + arrow(206, 232, 206, 218, CORAL) + txt(130, 252, "send transactions", 13, CORAL, weight=600))
      + fade(trm, arrow(112, 100, 170, 160, CORAL))
      + out(trm + .9, fade(trm, txt(247, 201, "can swap or clear it", 12, MUT)))
      + fade(trm + 1.25, rect(168, 142, 158, 42, P, 6) + chip(172, 146, 150, "code removed", CORAL, INK, h=34))
      + fade(trm + 1.6, rect(164, 64, 166, 62, P, 10) + rect(166, 66, 162, 58, P, 10, MID, 2, True) + txt(247, 100, "no rules left", 14, CORAL, weight=600))
      + caption(tgd, "guard the old key as before", LW, 286))
