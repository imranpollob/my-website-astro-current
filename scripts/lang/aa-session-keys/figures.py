"""Generate the aa-session-keys short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-session-keys/figures.py src/components/shorts/figures/aa-session-keys
Amounts come from cmd/facts.out, the output of the checked Foundry run. Animation timings come from the
narration's word timings in public/shorts/aa-session-keys/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-session-keys"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checked facts ----------
FACTS = dict(l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())
N = {k: int(v) for k, v in FACTS.items()}
CAP, FIRST, SECOND = N["cap.day"], N["cap.first"], N["cap.second"]
DAYS, WEEK = N["expiry.days"], N["week.total"]
ASK, GOT, LEFT = N["breach.ask"], N["breach.got_through"], N["breach.left"]
BOTH, SEAM, APART = N["loose.total"], N["seam.total"], N["seam.seconds_apart"] // 60
START_ETH = N["fee.start_wei"] / 1e18
LOST_ETH = N["fee.lost_wei"] / 1e18
BUDGET_ETH = N["fee.budget_wei"] / 1e18
assert FIRST + SECOND == CAP and WEEK == DAYS * CAP and BOTH == SEAM == 2 * CAP
assert LEFT == ASK - GOT and GOT == CAP and LOST_ETH > 0.5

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


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx}px;--dy:{dy}px")


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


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
    a = math.atan2(y2 - y1, x2 - x1)
    pts = " ".join(f"{x2 - 9 * math.cos(a + s):.1f},{y2 - 9 * math.sin(a + s):.1f}" for s in (0.45, -0.45))
    return line(x1, y1, x2 - 5 * math.cos(a), y2 - 5 * math.sin(a), stroke, sw, dash) + f'<polygon points="{x2:g},{y2:g} {pts}" fill="{stroke}"/>'


def chip(x, y, w, label, fill=P, ink=LW, stroke=None, h=28, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + 4.5, label, fs, ink, weight=600)


def tick(x, y, col=LIME, fs=18):
    return txt(x, y, "✓", fs, col, weight=700)


def cross(x, y, col=CORAL, fs=18):
    return txt(x, y, "✗", fs, col, weight=700)


def caption(d, s, fill=LIME, y=284):
    return fade(d, txt(180, y, s, 15, fill, weight=600))


def person(x, y, name, fill=LW, ink=LW):
    return (f'<circle cx="{x}" cy="{y}" r="10" fill="{fill}"/>'
            f'<path d="M{x - 17} {y + 32} q17 -34 34 0 z" fill="{fill}"/>' + txt(x, y + 47, name, 13, ink, weight=600))


def write(name, body):
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")


# ---------- shared props: the same keys, card and account on every card ----------
def key_shape(x, y, col, big=True):
    """A key with its bow centred at x, y. Alice's key is big, the bot's is small."""
    r, L, sw = (11, 42, 5) if big else (7, 26, 3.5)
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
            + line(x + r, y, x + L, y, col, sw) + line(x + L - 9, y, x + L - 9, y + r, col, sw) + line(x + L, y, x + L, y + r - 2, col, sw))


def big_key(x, y, label="Alice's key", col=LW, ink=LW):
    return key_shape(x, y, col, True) + txt(x + 16, y + 30, label, 13, ink, weight=600)


def small_key(x, y, label="bot's key", col=LIME, ink=LIME):
    return key_shape(x, y, col, False) + txt(x + 10, y + 24, label, 13, ink, weight=600)


def rule_rows(x, y, w, rows, ds=None, gap=30, fs=13):
    s = ""
    for i, (label, value) in enumerate(rows):
        yy = y + i * gap
        inner = (rect(x, yy, w, gap - 5, "#fff", 4) + txt(x + 8, yy + gap - 11.5, label, fs, G, "start")
                 + txt(x + w - 8, yy + gap - 11.5, value, fs, G, "end", weight=700))
        s += inner if ds is None else up(ds[i], inner)
    return s


RULES = (("to", "exchange"), ("call", "trade"), ("a day", f"{CAP} USDC"), ("ends", f"day {DAYS}"))


def panel(x, y, w, h, title, stroke=LW, ink=LW, fill=P):
    return rect(x, y, w, h, fill, 14, stroke, 3) + txt(x + w / 2, y + 22, title, 14, ink, weight=600)


def server(x, y, w=110, h=96, stroke=LW, title="bot server"):
    s = rect(x, y, w, h, P, 10, stroke, 3)
    cx = x + w / 2
    s += rect(cx - 24, y + 16, 48, 34, LW, 10) + f'<circle cx="{cx - 10}" cy="{y + 31}" r="5" fill="{G}"/><circle cx="{cx + 10}" cy="{y + 31}" r="5" fill="{G}"/>'
    s += line(cx - 9, y + 43, cx + 9, y + 43, G, 3) + txt(cx, y + h - 14, title, 13, LW, weight=600)
    return s


def mallory_head(x, y):
    return person(x, y, "Mallory", CORAL, CORAL)


# ---------- cover ----------
write("Cover",
      pop(.2, big_key(28, 70, "Alice's key"))
      + up(.5, server(18, 156, 104, 92, MID, "bot"))
      + pop(1.0, key_shape(74, 137, LIME, False))
      + up(.7, panel(140, 28, 208, 220, "Alice's account"))
      + rule_rows(152, 66, 184, (("only", "exchange"), ("only", "trade"), ("up to", f"{CAP} a day"), ("for", f"{DAYS} days")), [1.0, 1.2, 1.4, 1.6], 40, 14)
      + fade(1.8, arrow(108, 137, 138, 137, LIME))
      + caption(2.0, "a small key with rules", LIME, 280))

# ---------- 2 the bot has to sign ----------
trun, tsleep, tsig, town, tall, tonly = (T(2, "runs a trading bot", .8), T(2, "while she sleeps", 3.0), T(2, "needs a signature", 4.5),
                                         T(2, "own key would work", 6.0), T(2, "send away everything", 7.5), T(2, "only ever trades", 10.0))
write("BotNeedsKey",
      up(trun, server(16, 88, 120, 104))
      + fade(.2, person(308, 34, "Alice"))
      + pop(tsleep, txt(270, 40, "z z z", 17, MUT, weight=700))
      + pop(tsig, chip(26, 40, 100, "sign here?", "#fff", G))
      + fade(tsig + .2, arrow(76, 72, 76, 86, LW))
      + fade(town, arrow(268, 94, 144, 122, LW, 3, True))
      + move(town + .1, 170, -34, fade(town, big_key(160, 140, "Alice's key")))
      + up(tall, panel(150, 190, 196, 78, "all she owns", CORAL, CORAL) + txt(248, 240, "USDC and ether", 13, LW))
      + fade(tall + .4, arrow(178, 170, 178, 188, CORAL))
      + pop(tonly, chip(14, 204, 124, "code: trade only", LW, G))
      + caption(tonly + .8, "the key does not know the code", CORAL, 290))

# ---------- 4 the company card ----------
tcard, tshops, tsum, tdate, tbank, tprom, tlost = (T(4, "gives a new worker", .8), T(4, "some shops", 3.0), T(4, "a sum each day", 4.0),
                                                   T(4, "until a date", 5.0), T(4, "bank checks", 6.0), T(4, "promise", 9.0), T(4, "lost card", 10.0))
write("CompanyCard",
      up(tcard, rect(10, 24, 190, 158, "#fff", 12) + rect(22, 36, 40, 28, LIME, 5) + txt(130, 56, "company card", 14, G, weight=700, head=True))
      + rule_rows(20, 76, 170, (("shops", "some"), ("each day", "a limit"), ("until", "a date")), [tshops, tsum, tdate], 33)
      + up(tbank, panel(236, 24, 114, 158, "bank"))
      + pop(tbank + .5, chip(244, 62, 98, "✓ lunch", LIME, G))
      + pop(tbank + 1.3, chip(244, 100, 98, "✗ jewels", CORAL, INK))
      + fade(tbank, arrow(204, 102, 232, 102, LW))
      + pop(tprom, txt(293, 160, "every time", 13, LW, weight=600))
      + pop(tlost, rect(10, 24, 190, 158, "none", 12, CORAL, 4) + chip(44, 196, 122, "cancelled", CORAL, INK, fs=15, h=32))
      + caption(tlost + .6, "rules checked by someone else", LIME, 270))

# ---------- 5 a second key ----------
tsk, tmake, tstore, tacct, tlim, tstd = (T(5, "that is a session key", .5), T(5, "makes a new key", 2.0), T(5, "locked keystore", 4.0),
                                         T(5, "account is a contract", 7.0), T(5, "limits this key", 9.0), T(5, "no single standard", 11.0))
write("SecondKey",
      fade(.2, big_key(286, 34, "Alice's key"))
      + up(.3, server(16, 96, 116, 104))
      + pop(tmake, small_key(52, 40, "new key"))
      + fade(tmake + .3, arrow(72, 74, 72, 92, LIME))
      + pop(tstore, chip(16, 210, 116, "locked keystore", P, LW, LIME))
      + up(tacct, panel(176, 96, 174, 150, "Alice's account"))
      + fade(tlim, rect(190, 130, 146, 102, "#fff", 8) + txt(263, 154, "rule panel", 14, G, weight=700)
             + line(202, 168, 324, 168, MID, 5) + line(202, 188, 324, 188, MID, 5) + line(202, 208, 300, 208, MID, 5))
      + fade(tlim + .3, arrow(136, 148, 186, 160, LIME))
      + pop(tsk, chip(104, 12, 130, "session key", LIME, G, h=30, fs=14))
      + caption(tlim + .9, "the account enforces the limits", LIME, 272)
      + fade(tstd, txt(180, 292, "wallets build this in different ways", 12, MUT)))

# ---------- 6 modules ----------
tadd, tnames, tval, texe, thook, tours = (T(6, "add-on contracts", 1.5), T(6, "names their jobs", 4.0), T(6, "a validator decides", 5.0),
                                          T(6, "an executor acts", 8.0), T(6, "a hook checks", 9.5), T(6, "ours is a validator", 11.0))


def module(y, name, job, t):
    return (fade(.3, rect(26, y, 308, 52, "none", 10, MID, 2, True))
            + g("drop", t, fade(t, rect(26, y, 308, 52, "#fff", 10) + txt(40, y + 32, name, 15, G, "start", weight=700)
                                + txt(322, y + 32, job, 13, G, "end"))))


write("ModulesPlug",
      fade(.2, panel(10, 10, 340, 238, "modular account"))
      + pop(tadd, txt(62, 31, "+ modules", 13, LIME, weight=600))
      + module(46, "validator", "may this go ahead?", tval)
      + module(112, "executor", "acts for the account", texe)
      + module(178, "hook", "before and after", thook)
      + pop(tours, rect(22, 42, 316, 60, "none", 12, LIME, 5))
      + move(tours, 0, 196, fade(tours, key_shape(140, 72, G, False)))
      + caption(tours + .5, "our session key: a validator", LIME, 272)
      + fade(tnames, txt(180, 294, "a draft standard: ERC-7579", 13, MUT)))

# ---------- 7 the rule card ----------
town7, treg, texc, tfn, tcap, tend = (T(7, "with her own key", .5), T(7, "registers", 1.8), T(7, "exchange contract", 3.5),
                                      T(7, "trade function", 5.5), T(7, "one hundred", 7.0), T(7, "ends seven", 9.0))
write("RuleCard",
      pop(town7, big_key(24, 30, "Alice signs"))
      + fade(treg, arrow(74, 30, 250, 30, LW) + txt(164, 22, "register", 13, MUT))
      + pop(treg + .3, small_key(270, 30, "bot's key"))
      + up(treg + .6, panel(40, 72, 280, 192, "rule card for the bot's key", LIME))
      + rule_rows(54, 106, 252, RULES, [texc, tfn, tcap, tend], 37, 15)
      + caption(tend + .7, "nothing else is allowed", LIME, 288))

# ---------- 8 match check ----------
tsigns, twrite, tcmp, tother, tno = (T(8, "trade sixty", 1.0), T(8, "writes the allowed call", 5.0), T(8, "compares", 7.5),
                                     T(8, "send money elsewhere", 9.5), T(8, "does not match", 11.0))


def call_box(y, head, body, fill, ink, stroke=None):
    return (rect(16, y, 250, 70, fill, 10, stroke, 3) + txt(30, y + 23, head, 13, ink, "start", weight=600)
            + txt(30, y + 52, body, 15, ink, "start", code=True, weight=700))


write("MatchCheck",
      fade(.2, txt(306, 24, "validator", 14, LW, weight=600))
      + out(tother, up(tsigns, call_box(30, "the bot's request", f"exchange.trade({FIRST})", "#fff", G)))
      + up(twrite, call_box(128, "the only call the card allows", f"exchange.trade({FIRST})", P, LIME, LIME))
      + fade(tother + .3, call_box(30, "another request", "usdc.transfer(…)", CORAL, INK))
      + out(tother, fade(tcmp, line(266, 66, 308, 66, LIME, 4) + line(266, 164, 308, 164, LIME, 4) + line(308, 66, 308, 164, LIME, 4)))
      + out(tother, pop(tcmp + .6, f'<circle cx="308" cy="115" r="22" fill="{LIME}"/>' + txt(308, 125, "✓", 28, G, weight=700)))
      + pop(tno, f'<circle cx="308" cy="115" r="22" fill="{CORAL}"/>' + txt(308, 124, "✗", 28, INK, weight=700))
      + during(tcmp + 1.0, tother, chip(70, 220, 220, "same bytes: passes", LIME, G, fs=14))
      + pop(tno + .3, chip(70, 220, 220, "different: refused", CORAL, INK, fs=14))
      + caption(tcmp + .4, "compared byte for byte", LW, 280))

# ---------- 9 the day meter ----------
tcount, tsixty, tforty, tone, tfail, tsafe = (T(9, "counts what is traded", 1.0), T(9, "sixty fits", 4.0), T(9, "forty more", 6.0),
                                              T(9, "one more is refused", 8.0), T(9, "trade that fails", 9.5), T(9, "safe not generous", 11.5))
X0, W = 30, 260
w1, w2 = W * FIRST / CAP, W * SECOND / CAP


def bar(x, y, w, fill, label, t):
    return (f'<g class="fade" style="--d:{t:.2f}s"><g class="grow" style="--d:{t:.2f}s">' + rect(x, y, w, 46, fill, 4) + "</g>"
            + txt(x + w / 2, y + 29, label, 15, G, weight=700) + "</g>")


write("DayMeter",
      up(tcount, txt(X0, 34, "day 1", 15, LW, "start", weight=600) + rect(X0, 46, W, 46, P, 4, LW, 3)
         + txt(X0 + W, 34, f"cap {CAP} USDC", 13, MUT, "end"))
      + bar(X0, 46, w1, LIME, str(FIRST), tsixty)
      + bar(X0 + w1 + 2, 46, w2 - 2, LW, str(SECOND), tforty)
      + pop(tforty + .7, txt(318, 78, "full", 14, LIME, weight=700))
      + shake(tone, chip(264, 110, 66, "+ 1", CORAL, INK, fs=15))
      + pop(tone + .5, cross(248, 130, fs=24))
      + up(tone + 1.0, txt(X0, 146, "day 2", 15, LW, "start", weight=600) + rect(X0, 156, W, 34, P, 4, MID, 3, True)
           + txt(X0 + W / 2, 178, "its own count, from zero", 13, MUT))
      + up(tfail, chip(30, 208, 150, "trade fails later", P, LW, CORAL) + arrow(184, 222, 206, 222, LW)
           + chip(210, 208, 122, "still counted", CORAL, INK))
      + caption(tsafe, "safe, not generous", LIME, 274))

# ---------- 10 the clock ----------
tfour, tday, tans, tcmp10, twrong, texp = (T(10, "may not read the time", 1.0), T(10, "names its day", 4.0), T(10, "answers with", 5.5),
                                           T(10, "entrypoint compares", 7.5), T(10, "wrong day", 9.5), T(10, "expired key", 11.0))
CW = 46


def dx(i):
    return 16 + i * CW


days = "".join(rect(dx(i), 168, CW - 3, 34, P, 4, MID, 2) + txt(dx(i) + (CW - 3) / 2, 190, str(i + 1), 14, LW, weight=600) for i in range(DAYS))
write("ClockWindow",
      pop(tfour, chip(10, 10, 176, "validator: no clock", P, LW, CORAL))
      + fade(.3, days + txt(16, 224, "days since the grant", 12, MUT, "start"))
      + out(twrong, up(tday, chip(10, 52, 130, "operation: day 1", "#fff", G, h=32)))
      + pop(tans, rect(dx(0) - 3, 165, CW + 3, 40, "none", 6, LIME, 4))
      + fade(tans + .2, arrow(40, 90, 40, 160, LIME) + txt(48, 130, "start and end", 13, LIME, "start", weight=600))
      + up(tcmp10, panel(206, 30, 144, 100, "EntryPoint") + txt(278, 76, "real time:", 13, MUT))
      + out(texp, fade(tcmp10 + .3, txt(278, 98, "day 1", 17, LIME, weight=700)))
      + fade(texp + .35, txt(278, 98, f"day {DAYS + 1}", 17, CORAL, weight=700))
      + during(tcmp10 + .5, twrong, chip(224, 140, 108, "✓ in window", LIME, G, h=24))
      + pop(twrong + .35, chip(10, 52, 130, "claims: day 3", CORAL, INK, h=32))
      + pop(twrong + .5, cross(dx(2) + 22, 162, fs=24))
      + pop(texp, rect(dx(DAYS) - 2, 165, 7, 40, CORAL, 2))
      + pop(texp + .2, txt(344, 224, f"after day {DAYS}", 13, CORAL, "end", weight=700))
      + pop(texp + .7, chip(72, 238, 216, "outside the window: refused", CORAL, INK))
      + caption(texp + 1.2, "the EntryPoint enforces it", LIME, 290))

# ---------- 11 the breach ----------
tin, tsend, tno1, tk, tno2, th, tmore, tcant = (T(11, "copies", .8), T(11, "send alices money", 3.0), T(11, "refused", 4.5), T(11, "one thousand", 6.0),
                                                T(11, "refused", 7.0, 1), T(11, "one hundred goes through", 8.0), T(11, "one more", 10.0),
                                                T(11, "can make her trade", 11.5))


def attempt(y, label, t, ok, tmark):
    mark = chip(150, y, 30, "✓" if ok else "✗", LIME if ok else CORAL, G if ok else INK, fs=16, h=32)
    return up(t, rect(10, y, 134, 32, "#fff", 6) + txt(77, y + 21, label, 13, G, weight=700)) + pop(tmark, mark)


write("BreachWalk",
      fade(.2, mallory_head(40, 26)) + pop(tin, small_key(90, 42, "bot's key", CORAL, CORAL))
      + attempt(96, f"send all {ASK}", tsend, False, tno1)
      + attempt(134, f"trade {ASK}", tk, False, tno2)
      + attempt(172, f"trade {CAP}", th, True, th + .9)
      + attempt(210, "trade 1 more", tmore, False, tmore + .9)
      + fade(.3, panel(196, 20, 154, 214, "Alice's account"))
      + out(th + .9, fade(.3, txt(273, 92, f"{ASK:,}", 34, LW, head=True)))
      + fade(th + 1.3, txt(273, 92, str(LEFT), 34, LIME, head=True))
      + fade(.3, txt(273, 116, "USDC", 14, MUT))
      + fade(.3, txt(273, 156, "traded today", 13, MUT) + rect(214, 166, 118, 22, G, 4, MID))
      + f'<g class="fade" style="--d:{th + .9:.2f}s"><g class="grow" style="--d:{th + .9:.2f}s">' + rect(214, 166, 118, 22, CORAL, 4) + "</g>"
      + txt(273, 182, f"{GOT} of {CAP}", 13, INK, weight=700) + "</g>"
      + pop(tcant, chip(206, 196, 134, "no USDC sent out", LIME, G))
      + caption(tcant + .6, "trading stops at the cap", LIME, 276))

# ---------- 12 revoke ----------
tsee, town12, tdel, tref, tsame = (T(12, "sees the odd trade", .5), T(12, "with her own key", 2.0), T(12, "deletes", 4.0),
                                   T(12, "is refused", 7.0), T(12, "stay the same", 9.0))
write("RevokeKey",
      fade(.2, person(42, 20, "Alice"))
      + pop(town12, big_key(30, 100, "signs revoke"))
      + fade(town12 + .5, arrow(84, 100, 128, 100, LW))
      + up(.3, panel(132, 20, 218, 164, "Alice's account", LW))
      + rule_rows(146, 54, 190, RULES[:4], None, 30)
      + fade(tdel, rect(142, 50, 198, 126, P, 8, CORAL, 3, True) + txt(241, 118, "card deleted", 15, CORAL, weight=700))
      + out(tdel + .3, fade(.3, small_key(30, 214, "bot's key")))
      + fade(tdel + .6, small_key(30, 214, "bot's key", MID, MUT))
      + up(tref - 1.0, chip(100, 200, 118, "trade request", "#fff", G) + arrow(222, 214, 252, 214, LW))
      + pop(tref, chip(258, 200, 92, "✗ refused", CORAL, INK))
      + pop(tsame, chip(48, 244, 264, "Alice's key and address: unchanged", G, LIME, LIME))
      + caption(tsame + .6, "one operation turns it off", LIME, 290))

# ---------- 13 a week ----------
tnot, th100, tsev, ttwo, tmin, tseam = (T(13, "had not noticed", .5), T(13, "one hundred a day", 2.0), T(13, "is seven hundred", 4.0),
                                        T(13, "two full caps", 5.5), T(13, "two minutes apart", 7.0), T(13, "the seam", 11.0))
bars = ""
for i in range(DAYS):
    x = 22 + i * 46
    t = th100 + i * .25
    bars += (up(t, rect(x, 46, 38, 62, CORAL, 5) + txt(x + 19, 83, str(CAP), 13, INK, weight=700))
             + fade(.3, txt(x + 19, 126, f"d{i + 1}", 12, MUT)))
write("WeekTotal",
      fade(.2, txt(180, 28, "if nobody notices", 14, LW, weight=600)) + bars
      + pop(tsev, chip(100, 136, 160, f"total: {WEEK} USDC", CORAL, INK, h=32, fs=15))
      + up(ttwo - .3, rect(14, 180, 332, 80, P, 10, MID, 2) + line(180, 184, 180, 240, LW, 3, True)
           + txt(62, 201, "day 1 ends", 13, MUT) + txt(298, 201, "day 2 starts", 13, MUT))
      + pop(ttwo, rect(120, 208, 52, 30, CORAL, 5) + txt(146, 228, str(CAP), 13, INK, weight=700))
      + pop(ttwo + .7, rect(188, 208, 52, 30, CORAL, 5) + txt(214, 228, str(CAP), 13, INK, weight=700))
      + pop(tmin, txt(180, 254, f"{APART} minutes apart: {SEAM}", 13, CORAL, weight=700))
      + caption(tseam, "the seam between two windows", LW, 284))

# ---------- 14 count where you check ----------
tloops, tread, tmoves, tzero, tpass, tfix = (T(14, "checked before any", 1.5), T(14, "reads a total", 4.0), T(14, "only when a trade runs", 5.5),
                                             T(14, "both read zero", 8.0), T(14, "both pass", 9.5), T(14, "check and count", 11.0) + .9)


def lanes():
    s = panel(10, 8, 340, 224, "EntryPoint")
    s += txt(176, 50, "1 check", 13, LIME, weight=600) + txt(286, 50, "2 run", 13, LIME, weight=600)
    s += line(232, 42, 232, 222, MID, 3, True)
    for y, who in ((62, "trade A"), (126, "trade B")):
        s += rect(20, y, 82, 52, "#fff", 8) + txt(61, y + 23, who, 13, G, weight=700) + txt(61, y + 42, str(CAP), 13, G, weight=700)
    return s


def cell(x, y, a, b, fill=G, ink=LW, stroke=None, w=114):
    return rect(x, y, w, 52, fill, 8, stroke, 2) + txt(x + w / 2, y + 23, a, 13, ink, weight=700) + txt(x + w / 2, y + 42, b, 13, ink)


tfix_end = tfix - .1
loose = (pop(tzero, cell(112, 62, "✓ passes", "reads 0", G, LIME, LIME)) + pop(tzero + .5, cell(112, 126, "✓ passes", "reads 0", G, LIME, LIME))
         + pop(tpass + .2, cell(242, 62, "runs", f"+{CAP}", LW, G, None, 98)) + pop(tpass + .5, cell(242, 126, "runs", f"+{CAP}", LW, G, None, 98)))
write("CountCheck",
      fade(.2, lanes())
      + fade(tloops, arrow(120, 46, 142, 46, MUT, 2))
      + out(tpass + .7, pop(tread, chip(56, 188, 248, "traded total: 0", P, LW, LW, h=34, fs=15)))
      + out(tfix_end, fade(tpass + .9, chip(56, 188, 248, f"traded total: {BOTH}", CORAL, INK, h=34, fs=15)))
      + out(tfix_end, during(tmoves, tpass, txt(291, 120, "moves here", 13, MUT)))
      + out(tfix_end, loose)
      + fade(tfix + .2, cell(112, 62, "✓ counts", f"0 to {CAP}", G, LIME, LIME))
      + pop(tfix + .5, cell(112, 126, "✗ refused", "and dropped", CORAL, INK))
      + pop(tfix + .9, cell(242, 62, "runs", f"+{CAP}", LW, G, None, 98))
      + fade(tfix + .3, chip(56, 188, 248, f"total: {CAP}, at the check", G, LIME, LIME, h=34, fs=15))
      + during(tpass + 1.0, tfix_end, txt(180, 262, f"{BOTH} moved, cap {CAP}", 15, CORAL, weight=700))
      + caption(tfix + .9, "check and count in one step", LIME, 262))

# ---------- 15 the fees ----------
tnone, tsign, tfee, town15, tpays, ttook, tadd = (T(15, "says nothing about fees", .5), T(15, "tiny trade", 2.5), T(15, "huge fee", 3.5),
                                                  T(15, "their own bundler", 5.5), T(15, "account pays them", 7.0), T(15, "took over half", 8.5),
                                                  T(15, "add a fee budget", 11.0))
BW = 140
left = BW * (START_ETH - LOST_ETH) / START_ETH
write("FeeDrain",
      pop(tnone, chip(10, 8, 160, "card: no fee line", P, LW, CORAL))
      + up(tsign, rect(10, 48, 122, 96, "#fff", 8) + txt(71, 72, "bot's key", 13, G, weight=700) + txt(71, 98, "trade 1 USDC", 13, G, weight=700))
      + pop(tfee, chip(20, 110, 102, "huge fee", CORAL, INK, h=24))
      + fade(town15, arrow(136, 96, 222, 96, CORAL) + txt(178, 86, "sends it", 13, MUT))
      + up(town15, rect(228, 40, 120, 112, P, 12, CORAL, 3) + mallory_head(288, 60) + txt(288, 140, "own bundler", 13, LW))
      + fade(.3, txt(20, 176, "account's ether", 13, LW, "start", weight=600) + rect(20, 184, BW, 30, P, 5, LW, 2))
      + out(tpays + .5, fade(.3, rect(20, 184, BW, 30, LIME, 5) + txt(90, 204, f"{START_ETH:.2f} ETH", 14, G, weight=700)))
      + fade(tpays + .85, rect(20, 184, left, 30, LIME, 5) + txt(20 + left / 2, 204, f"{START_ETH - LOST_ETH:.2f}", 14, G, weight=700)
             + rect(20 + left, 184, BW - left, 30, "none", 5, CORAL, 2, True))
      + fade(tpays, arrow(168, 199, 262, 164, CORAL))
      + pop(ttook, txt(288, 182, f"+{LOST_ETH:.2f} ETH", 17, CORAL, weight=700) + txt(288, 202, "one operation", 12, MUT))
      + up(tadd, rect(10, 222, 340, 34, "#fff", 8) + txt(24, 244, "fees, in all", 14, G, "start") + txt(336, 244, f"{BUDGET_ETH:g} ETH", 14, G, "end", weight=700))
      + pop(tadd + .8, chip(116, 262, 128, "✗ now refused", CORAL, INK, h=26)))

# ---------- 16 side doors ----------
tcap16, tappr, tmods, tmsg, ttwo16 = (T(16, "step around it", 1.0), T(16, "approve another spender", 3.5), T(16, "change the accounts modules", 5.5),
                                      T(16, "sign messages", 7.5), T(16, "part two", 9.0))


def door(x, label1, label2, t=None):
    """One way in. With a time t it shuts then; without one it stays open."""
    open_col = LIME if t is None else LW
    s = fade(.3, rect(x, 96, 74, 116, G, 8, open_col, 3) + txt(x + 37, 160, "open", 14, open_col, weight=600))
    if t is not None:
        s += fade(t, rect(x, 96, 74, 116, CORAL, 8) + txt(x + 37, 146, "✗", 30, INK, weight=700) + txt(x + 37, 182, "shut", 14, INK, weight=700))
    return s + fade(.3, txt(x + 37, 232, label1, 13, LW, weight=600) + txt(x + 37, 249, label2, 13, LW, weight=600))


write("SideDoors",
      fade(.2, panel(6, 62, 348, 198, "Alice's account"))
      + pop(.5, small_key(20, 20, "") + txt(64, 25, "bot's key", 13, LIME, "start", weight=600))
      + pop(tcap16, chip(160, 8, 190, f"cap: {CAP} a day", "#fff", G, h=30, fs=14))
      + door(16, "trade,", "within cap")
      + door(100, "approve a", "spender", tappr)
      + door(184, "change", "modules", tmods)
      + door(268, "sign", "messages", tmsg)
      + caption(ttwo16 + .8, "only the trade door stays", LIME, 284))
