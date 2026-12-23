"""Generate the sd-signing-service short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-signing-service/figures.py src/components/shorts/figures/sd-signing-service
Every count and amount comes from sims/*.out and the sims' own constants, which scripts/lang/check.py
checks against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-signing-service/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-signing-service"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _policy  # noqa: E402
import _wallets  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback):
    """Start time of phrase in a card's narration (card 1 is the cover). The title is read first,
    so phrases are chosen to be words that only the body text has."""
    if len(CARDS) < card or not CARDS[card - 1]:
        return fallback
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read()


def one(text, pattern):
    m = re.search(pattern, text)
    assert m, pattern
    return m.groups()


EST, ATT, CHK, WALK = read("estimates.out"), read("attacks.out"), read("checks.out"), read("walk.out").split("\n")
CUSTOMER = int(one(EST, r"customer coins (\d+)")[0])
REQS = int(one(EST, r"requests a day (\d+)")[0])
RATE = one(EST, r"requests a second ([\d.]+)")[0]
OUTDAY = int(one(EST, r"coins out a day (\d+)")[0])
HOT = int(one(ATT, r"raw signer: (\d+) coins")[0])
PAYS, EACH = one(ATT, r"limit only: \d+ coins in (\d+) payments of (\d+)")
LIMIT_ONLY = int(one(ATT, r"limit only: (\d+) coins")[0])
ADDR_COINS = int(one(ATT, r"cap per address, 100 accounts: (\d+) coins")[0])
CAPPED, HELD = one(ATT, r"cap on the total: (\d+) coins signed, (\d+) held")
DAYCAPPED = int(one(ATT, r"slow drain over a day: (\d+) coins")[0])
TRADE = [(int(a), int(b)) for a, b in re.findall(r"limit (\d+): (\d+) held", CHK)]
LIMIT = _policy.LIMIT // _policy.COIN
HOUR_CAP = _policy.HOUR_CAP // _policy.COIN
DAY_CAP = _policy.DAY_CAP // _policy.COIN
assert HOT == _wallets.HOT_TARGET == LIMIT_ONLY == ADDR_COINS and int(CAPPED) == HOUR_CAP and DAYCAPPED == DAY_CAP
LOG = [w.replace("over the limit", "over limit").replace("approver", "") for w in WALK if w]
assert len(LOG) == 7 and LOG[3] == "held: over limit" and LOG[-1] == "signed"
SMALL = int(one(CHK, r"rules: (\d+) saved signed")[0])
assert int(one(CHK, r"(\d+) saved held")[0]) == 40
NEEDED, APPROVERS = _policy.NEEDED, len(_policy.APPROVERS)
WAIT_H = _policy.NEW_ADDRESS_WAIT // 3600
assert [t[0] for t in TRADE] == [1, 10, 100]
ASK = 40  # Alice's request in sims/walk.py and checks.py
assert 'request("w1", "alice", 40 * COIN' in read("walk.py")


def n(v):
    return f"{v:,}"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def key(x, y, color=LIME, s=1.0):
    """A key, its ring centred on (x, y), pointing right."""
    return (circle(x, y, 8 * s, "none", color, 3.5) +
            line(f"M{x + 8 * s:g} {y:g} H{x + 30 * s:g} M{x + 22 * s:g} {y:g} v{7 * s:g} M{x + 29 * s:g} {y:g} v{7 * s:g}", color, 3.5))


def person(x, y, color=LW):
    return circle(x, y - 9, 6, color) + f'<path d="M{x - 11:g} {y + 10:g} a11 12 0 0 1 22 0 z" fill="{color}"/>'


def box(x, y, w, h, title, stroke=LW, fill=P, fs=13, ink=LW):
    """A named service: title lines at the top."""
    out = rect(x, y, w, h, fill, 10, stroke)
    for i, s in enumerate(title.split("|")):
        out += txt(x + w / 2, y + 19 + i * 16, s, fs, ink, weight=600)
    return out


# The growing diagram: the same two services in the same places on cards 5, 6 and 9.
def service(stroke=LW, ink=LW):
    return box(8, 62, 120, 112, "withdrawal|service", stroke, ink=ink)


def signer(stroke=LIME):
    return box(232, 62, 120, 112, "signer", stroke)


def checks(y=120, color=LIME):
    return tick(30, y, color) + txt(46, y + 5, "balance", 13, LW, "start") + tick(30, y + 30, color) + txt(46, y + 35, "risk checks", 13, LW, "start")


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(150, 30, 190, 210, P, 18, LIME, 4) + txt(245, 60, "signer", 17, LW, weight=600)
      + circle(245, 140, 52, G, LW, 4) + line("M245 88 V100 M245 180 V192 M193 140 H205 M285 140 H297", LW, 4)
      + key(230, 140, LIME, 1.25)
      + txt(245, 222, "the key", 14, MUT)),
    g("up", 0.6, pill(16, 62, 104, 34, "saved list", fs=14) + tick(132, 79)),
    g("up", 0.9, pill(16, 118, 104, 34, "limit", fs=14) + tick(132, 135)),
    g("up", 1.2, pill(16, 174, 104, 34, "people", fs=14) + tick(132, 191)),
    cap("Who can make it sign?", 1.7, y=274, fs=18),
)

# ---------- 2 the problem ----------
t_tap, t_led, t_hold, t_sign, t_mal, t_take = (T(2, "Alice taps", 0.4), T(2, "checks her", 1.8), T(2, "holds the", 2.6),
                                               T(2, "one service", 3.6), T(2, "If Mallory", 8.0), T(2, "take the money", 9.6))
figs["TheProblem"] = join(
    g("pop", t_tap, person(46, 46) + txt(46, 76, "Alice", 13, LW, weight=600)),
    g("fade", t_tap + 0.3, drawn("M72 48 H118 m-8 -6 l8 6 l-8 6", t_tap + 0.3)),
    g("up", t_tap + 0.5, box(126, 20, 150, 74, "exchange", LW)),
    g("fade", t_led, tick(146, 58) + txt(162, 63, "ledger", 13, LW, "start")),
    g("fade", t_hold, tick(146, 80) + txt(162, 85, "coins held", 13, LW, "start")),
    drawn("M201 94 V122 m-6 -8 l6 8 l6 -8", t_sign, LIME),
    g("up", t_sign, rect(126, 130, 150, 96, P, 14, LIME, 3) + txt(201, 154, "signer", 15, LW, weight=600) + key(182, 184)
      + txt(201, 214, "exchange's key", 13, MUT)),
    g("fade", t_sign + 0.8, drawn("M276 178 H316 m-8 -6 l8 6 l-8 6", t_sign + 0.8, LIME) + txt(316, 160, "chain", 13, MUT)
      + txt(316, 204, "payment", 13, MUT)),
    g("pop", t_mal, person(44, 158, CORAL) + txt(44, 188, "Mallory", 13, CORAL, weight=600)),
    drawn("M70 166 H118 m-8 -6 l8 6 l-8 6", t_mal + 0.5, CORAL, 4),
    g("fade", t_take, move(t_take + 0.1, 130, -40, circle(70, 246, 14, CORAL) + circle(94, 250, 14, CORAL) + circle(46, 250, 14, CORAL))),
    cap("Make it sign = move the money", t_take + 0.6, color=CORAL),
)

# ---------- 3 requirements ----------
rows = [("never sign what it should not", T(3, "Never sign", 1.6), LIME),
        ("one break-in cannot drain it", T(3, "Never let", 3.4), LIME),
        ("log every yes and every no", T(3, "Write down", 5.6), LIME),
        ("small: seconds, large: may wait", T(3, "Small payments", 7.6), LIME),
        ("in doubt: do not sign", T(3, "And when in doubt", 11.0), CORAL)]
figs["SafetyNeeds"] = join(
    g("fade", T(3, "What must", 0.8), txt(180, 26, "the signer must", 15, MUT)),
    *[g("up", d, rect(24, 40 + i * 47, 312, 39, P, 10, c) +
        (tick(46, 59 + i * 47, c) if c == LIME else cross(46, 59 + i * 47, 6, c)) +
        txt(66, 64 + i * 47, s, 14, LW, "start", weight=600)) for i, (s, d, c) in enumerate(rows)],
)

# ---------- 4 sizes ----------
t_made, t_keep, t_reqs, t_coins, t_easy, t_hard = (T(4, "made up", 0.4), T(4, "Customers keep", 2.2), T(4, "Twenty thousand", 4.6),
                                                   T(4, "Together they", 7.6), T(4, "signing fast", 9.6), T(4, "only the right", 11.0))
full = 312
figs["TheSizes"] = join(
    g("fade", t_made, txt(180, 22, "made-up numbers", 13, MUT)),
    g("up", t_keep, txt(24, 52, "customers' coins", 13, MUT, "start") + txt(336, 52, n(CUSTOMER), 18, LW, "end", weight=600)
      + rect(24, 62, full, 18, LW, 5)),
    g("up", t_reqs, txt(24, 114, "withdrawals a day", 13, MUT, "start") + txt(336, 114, n(REQS), 18, LW, "end", weight=600)),
    g("fade", t_reqs + 1.2, rect(24, 124, full, 34, P, 8, LIME) + txt(180, 146, f"about {RATE} a second", 15, LIME, weight=600)),
    g("up", t_coins, txt(24, 196, "coins out a day", 13, MUT, "start") + txt(336, 196, n(OUTDAY), 18, LW, "end", weight=600)
      + rect(24, 206, full, 18, P, 5, MID) + rect(24, 206, round(full * OUTDAY / CUSTOMER, 1), 18, LIME, 1)),
    g("fade", t_easy, txt(180, 254, "speed: easy", 15, MUT, weight=600)),
    cap("trust: the hard part", t_hard, color=CORAL, fs=17),
)

# ---------- 5 first design ----------
t_holds, t_seed, t_checks, t_build, t_send, t_signs, t_few = (
    T(5, "small signer", 0.8), T(5, "one seed", 2.8), T(5, "runs the checks", 6.6), T(5, "builds a", 7.8),
    T(5, "sends it over", 9.0), T(5, "signer signs", 10.2), T(5, "Few parts", 11.4))


def envelope(x, y, label, stroke=LW, ink=LW):
    return rect(x, y, 84, 30, G, 6, stroke) + txt(x + 42, y + 20, label, 13, ink, weight=600)


figs["FirstDesign"] = join(
    g("up", 0.2, service()),
    g("up", t_holds, signer() + key(276, 108) + txt(292, 140, "keys", 13, LW, weight=600)),
    g("fade", t_seed, txt(292, 162, "from one seed", 12, MUT)),
    g("fade", t_checks, checks()),
    g("pop", t_build, envelope(138, 80, "transaction")),
    drawn("M132 122 H226 m-8 -6 l8 6 l-8 6", t_send),
    during(t_send, t_send + 1.3, move(t_send + 0.2, -82, 0, circle(214, 122, 6, LW))),
    g("fade", t_signs, drawn("M228 152 H134 m8 -6 l-8 6 l8 6", t_signs + 0.1, LIME)
      + txt(180, 170, "signature", 13, LIME, weight=600)),
    g("up", t_few, pill(50, 206, 260, 34, "few parts, quick, easy to test", fs=13)),
)

# ---------- 6 what breaks ----------
t_gets, t_skip, t_pay, t_ask, t_it, t_take = (T(6, "Mallory gets", 0.4), T(6, "The checks", 2.4), T(6, "They write", 4.2),
                                              T(6, "ask the signer", 5.8), T(6, "It signs", 6.8), T(6, "one signature takes", 8.6))
figs["BreakIn"] = join(
    service(),
    signer() + key(276, 108) + txt(292, 140, "keys", 13, LW, weight=600),
    g("out", t_gets, checks()),
    g("fade", t_gets + 0.3, service(CORAL, CORAL)),
    g("pop", t_gets + 0.3, person(68, 34, CORAL) + txt(106, 34, "Mallory", 14, CORAL, weight=600)),
    g("fade", t_skip, txt(68, 122, "checks", 13, MUT) + txt(68, 140, "skipped", 13, CORAL, weight=600) + cross(68, 156, 7)),
    g("pop", t_pay, envelope(138, 80, "pay Mallory", CORAL, CORAL)),
    g("fade", t_ask, line("M132 122 H226 m-8 -6 l8 6 l-8 6", CORAL, 3)),
    during(t_ask, t_ask + 1.1, move(t_ask + 0.1, -82, 0, circle(214, 122, 6, CORAL))),
    g("fade", t_it + 0.2, line("M228 152 H134 m8 -6 l-8 6 l8 6", CORAL, 3) + txt(180, 170, "signed", 13, CORAL, weight=600)),
    g("up", 0.2, rect(60, 196, 240, 68, P, 12, LW) + txt(180, 218, "hot wallet (online)", 13, MUT)),
    g("out", t_take, txt(180, 250, n(HOT), 26, LW, weight=600)),
    g("fade", t_take + 0.35, txt(180, 250, "0", 26, CORAL, weight=600)),
    cap("1 signature, everything", t_take + 0.8, color=CORAL),
)

# ---------- 8 keys stay inside ----------
t_off, t_hsm, t_inside, t_aws, t_split, t_two, t_never, t_both = (
    T(8, "take the key", 0.6), T(8, "hardware security", 2.6), T(8, "signs inside", 4.0), T(8, "Amazon says", 5.4),
    T(8, "split the", 9.0), T(8, "any two", 10.4), T(8, "without joining", 11.6), T(8, "showed both", 14.0))


def server(x, y):
    return rect(x, y, 78, 62, P, 8, MUT) + line(f"M{x + 10} {y + 14} H{x + 68}", MUT, 3) + txt(x + 39, y + 56, "server", 12, MUT)


figs["LockedKey"] = join(
    server(8, 38),
    g("fade", t_off, rect(8, 38, 78, 62, "none", 8, CORAL, 3)),
    g("up", t_off + 0.6, rect(118, 22, 126, 98, P, 12, LIME, 4) + txt(181, 44, "module (HSM)", 13, LW, weight=600)
      + txt(181, 110, "key stays in", 12, MUT)),
    g("out", t_hsm, key(34, 66)),
    g("fade", t_hsm, move(t_hsm + 0.1, -134, 0, key(168, 72))),
    g("pop", t_hsm + 1.2, cross(47, 68, 8)),
    g("fade", t_inside, drawn("M246 72 H286 m-8 -6 l8 6 l-8 6", t_inside + 0.2, LIME) + txt(314, 68, "signed", 13, LIME, weight=600)
      + txt(314, 84, "result", 13, LIME)),
    g("fade", t_aws, txt(181, 140, "AWS KMS: never leaves unencrypted", 12, MUT)),
    g("fade", t_split, txt(30, 190, "or", 15, LW, weight=600)),
    *[g("pop", t_split + 0.2 * i, rect(58 + i * 94, 162, 80, 52, P, 8, LW) + txt(98 + i * 94, 180, f"share {i + 1}", 13, LW, weight=600)
        + key(86 + i * 94, 198, MUT, 0.6)) for i in range(3)],
    g("fade", t_two, rect(58, 162, 80, 52, "none", 8, LIME, 4) + rect(246, 162, 80, 52, "none", 8, LIME, 4)
      + drawn("M98 216 V232 H176 M286 216 V232 H208", t_two + 0.2, LIME) + pill(132, 240, 120, 28, "one signature", fs=13)),
    g("fade", t_never, cap("the whole key is never put together", 0, y=290, fs=14)),
)

# ---------- 9 narrow door ----------
t_only, t_priv, t_raw, t_req, t_builds, t_once = (
    T(9, "only the withdrawal", 0.6), T(9, "least privilege", 4.0), T(9, "No raw", 5.4), T(9, "Only a signed", 7.0),
    T(9, "builds the transaction", 10.6), T(9, "only once", 12.6))
figs["NarrowDoor"] = join(
    service(),
    rect(222, 28, 132, 246, "none", 16, LIME, 2.5, True),
    signer() + key(276, 108),
    g("fade", t_only, txt(288, 46, "closed network", 12, LIME, weight=600)),
    g("fade", t_only + 0.3, rect(217, 100, 10, 40, G, 0) + line("M222 96 V100 M222 140 V144", LIME, 5)),
    g("fade", t_priv, txt(68, 196, "the only caller", 13, LIME, weight=600)),
    g("fade", t_raw, move(t_raw + 0.1, -70, 0, pill(132, 216, 82, 30, "raw tx", stroke=CORAL, ink=CORAL))
      + g("pop", t_raw + 0.9, cross(208, 208, 8))),
    g("fade", t_req, move(t_req + 1.6, -112, -104, rect(248, 180, 92, 88, G, 8, LIME)
                          + "".join(txt(294, 199 + i * 20, s, 13, LW, weight=600) for i, s in enumerate(["id", "customer", "amount", "address"])))),
    g("fade", t_builds, pill(238, 130, 108, 30, "builds the tx", fill=G, fs=12)),
    g("up", t_once, pill(74, 254, 138, 30, "each id: once", fs=13)),
)

# ---------- 10 own rules ----------
t_own, t_list, t_refuse, t_over, t_hold, t_beats = (
    T(10, "own policy", 4.0), T(10, "Is the address", 6.0), T(10, "refuse", 8.0), T(10, "Is it over", 9.0),
    T(10, "Hold it", 10.4), T(10, "A refusal", 11.8))


def verdict(y, who, amt, listed, result, d_in, d_list, d_amt, d_res, color):
    out = g("up", d_in, rect(8, y, 344, 46, P, 10, MID) + txt(20, y + 20, who, 13, LW, "start", weight=600)
            + txt(20, y + 37, f"{amt} coins", 13, MUT, "start"))
    out += g("pop", d_list, tick(150, y + 23) if listed else cross(150, y + 23, 7))
    out += g("pop", d_amt, tick(214, y + 23) if amt <= LIMIT else cross(214, y + 23, 7))
    out += g("fade", d_res, rect(8, y, 344, 46, "none", 10, color, 3) + txt(340, y + 29, result, 15, color, "end", weight=600))
    return out


t_mal = T(10, "Mallory inside", 2.0)
figs["OwnRules"] = join(
    g("fade", 0.3, rect(8, 14, 344, 34, G, 10, MID) + txt(20, 36, "incoming requests", 13, MUT, "start", weight=600)),
    g("fade", t_own, rect(8, 14, 344, 34, G, 10, LIME) + txt(20, 36, "policy engine", 13, LIME, "start", weight=600)),
    g("fade", t_list, txt(150, 36, "saved?", 13, LW)),
    g("fade", t_over, txt(214, 36, f"≤ {LIMIT}?", 13, LW)),
    verdict(62, "to a new box", ASK, False, "refused", t_mal, t_list + 0.5, t_over + 0.4, t_refuse, CORAL),
    verdict(116, "to Alice", ASK, True, "held", t_mal + 0.8, t_list + 0.8, t_over + 0.7, t_hold, LW),
    verdict(170, "to Alice", SMALL, True, "signed", t_mal + 1.6, t_list + 1.1, t_over + 1.0, t_hold + 1.0, LIME),
    g("up", t_beats, pill(46, 238, 268, 34, "refuse beats hold beats yes", fs=14)),
)

# ---------- 11 small requests ----------
t_saved, t_two, t_empty, t_addr, t_total, t_toy, t_day = (
    T(11, "saved their own", 0.6), T(11, "Two hundred", 3.6), T(11, "empty the", 6.2), T(11, "A cap per", 7.4),
    T(11, "cap everyone's", 10.2), T(11, "one hundred fifty coins", 11.6), T(11, "fifteen hundred", 13.4))
BAR = 220


def bar(y, label, val, d, color, note):
    w = max(6, round(BAR * val / HOT, 1))
    return (g("fade", d, txt(16, y, label, 13, LW, "start", weight=600) + rect(16, y + 8, BAR, 22, P, 5, MID)) +
            g("grow", d + 0.2, rect(16, y + 8, w, 22, color, 5)) +
            g("fade", d + 0.9, txt(344, y + 24, note, 14, color, "end", weight=600)))


figs["SmallSums"] = join(
    g("pop", t_saved, person(30, 34, CORAL)) + g("fade", t_saved, txt(50, 38, "address saved weeks ago", 13, CORAL, "start")),
    *[g("pop", t_two + i * 0.09, circle(28 + i * 34, 68, 13, CORAL) + txt(28 + i * 34, 72.5, EACH, 12, INK, weight=600)) for i in range(8)],
    g("fade", t_two + 0.9, txt(344, 73, f"x{PAYS}", 14, CORAL, "end", weight=600)),
    bar(108, f"limit {LIMIT} each", LIMIT_ONLY, t_empty - 0.4, CORAL, f"{n(LIMIT_ONLY)} gone"),
    bar(160, "cap per address, 100 accounts", ADDR_COINS, t_addr, CORAL, f"{n(ADDR_COINS)} gone"),
    bar(212, f"cap on the total: {HOUR_CAP} an hour", int(CAPPED), t_total, LIME, f"{CAPPED} gone"),
    cap(f"and {n(DAY_CAP)} a day", t_day, y=278),
)

# ---------- 12 two approvers ----------
t_ask, t_three, t_any, t_exact, t_change, t_nolong, t_one, t_fire = (
    T(12, "Alice asks", 0.6), T(12, "three approvers", 3.4), T(12, "any two", 4.8), T(12, "Each signs", 6.0),
    T(12, "Change the", 7.6), T(12, "no longer", 9.0), T(12, "The one who asked", 10.4), T(12, "Fireblocks", 12.6))


def approver(i, x, d_in):
    return g("up", d_in + 0.15 * i, rect(x, 108, 86, 62, P, 10, LW) + person(x + 26, 137) + txt(x + 43, 164, f"approver {i + 1}", 12, MUT))


figs["TwoApprovers"] = join(
    g("up", t_ask, rect(40, 16, 280, 56, P, 12, LW) + txt(180, 39, f"pay {ASK} coins to Alice's address", 14, LW, weight=600)
      + txt(180, 60, "held", 14, MUT)),
    approver(0, 36, t_three), approver(1, 137, t_three), approver(2, 238, t_three),
    g("fade", t_any, drawn("M79 108 L130 76", t_any, LIME) + drawn("M281 108 L230 76", t_any + 0.5, LIME)),
    g("pop", t_any + 0.3, tick(100, 130)), g("pop", t_any + 0.8, tick(302, 130)),
    g("fade", t_exact, rect(40, 16, 280, 56, "none", 12, LIME, 4) + pill(130, 76, 100, 24, f"{NEEDED} of {APPROVERS}", fill=G, fs=13)),
    g("fade", t_change, rect(40, 186, 280, 40, P, 10, CORAL) + txt(180, 211, f"changed: pay {ASK * 10} coins", 14, CORAL, weight=600)),
    g("pop", t_nolong, cross(56, 206, 7) + cross(304, 206, 7)),
    g("fade", t_nolong, txt(180, 244, "the old yes does not count", 13, CORAL)),
    g("up", t_one, pill(40, 254, 280, 32, "the asker cannot approve", stroke=CORAL, fs=13)),
)

# ---------- 13 three tiers ----------
t_hot, t_ours, t_warm, t_cold, t_low, t_refill, t_rare = (
    T(13, "The hot wallet", 0.6), T(13, "Ours holds", 3.4), T(13, "A warm wallet", 6.6), T(13, "A cold one", 9.0),
    T(13, "When hot runs", 10.8), T(13, "person approves a refill", 12.2), T(13, "Cold refills", 14.2))
W0 = _wallets.WARM_TARGET
C0 = CUSTOMER - HOT - W0


def tank(x, name, sub, stroke):
    return (rect(x, 58, 92, 130, P, 10, stroke) + txt(x + 46, 34, name, 15, LW, weight=600) + txt(x + 46, 210, sub, 12, MUT))


def level(x, frac, fill):
    h = round(122 * frac)
    return rect(x + 5, 183 - h, 82, h, fill, 5)


figs["ThreeTiers"] = join(
    g("up", t_hot, tank(260, "hot", "signs by itself", LIME)),
    g("fade", t_ours, txt(306, 230, f"{n(HOT)} coins", 14, LIME, weight=600)),
    g("out", t_low, g("fade", t_ours, level(260, 0.72, LIME))),
    during(t_low + 0.3, t_refill + 1.0, level(260, 0.28, CORAL)),
    g("fade", t_refill + 1.3, level(260, 0.72, LIME)),
    g("up", t_warm, tank(134, "warm", "a person approves", LW) + txt(180, 230, f"{n(W0)} coins", 14, LW, weight=600)),
    g("out", t_refill + 0.6, g("fade", t_warm + 0.3, level(134, 0.85, LW))),
    during(t_refill + 0.9, t_rare + 1.0, level(134, 0.6, LW)),
    g("fade", t_rare + 1.3, level(134, 0.85, LW)),
    g("up", t_cold, tank(8, "cold", "offline", MUT) + txt(54, 230, f"{n(C0)} coins", 14, MUT, weight=600) + level(8, 0.93, MID)
      + key(40, 110, LW)),
    g("pop", t_refill, person(243, 98) + tick(243, 128)),
    g("fade", t_refill + 0.3, drawn("M228 160 H256 m-8 -6 l8 6 l-8 6", t_refill + 0.4, LIME, 3.5)),
    g("fade", t_rare, drawn("M102 160 H130 m-8 -6 l8 6 l-8 6", t_rare + 0.2, LIME, 3.5)),
    cap("a little online, the rest far away", t_rare + 1.6, y=270),
)

# ---------- 14 the walk ----------
t_req, t_who, t_list, t_wait, t_two, t_key, t_out, t_every = (
    T(14, "signs a request", 0.8), T(14, "checks who", 3.0), T(14, "saved list", 4.2), T(14, "so it waits", 5.6),
    T(14, "Two approvers", 7.0), T(14, "key signs", 8.8), T(14, "payment goes", 10.4), T(14, "Every step", 11.6))
steps = [("signed request", t_req, LW), ("sender is real", t_who, LIME), ("on saved list", t_list, LIME),
         (f"{ASK} > {LIMIT}: held", t_wait, LW), ("2 approvers", t_two, LIME), ("signs in module", t_key, LIME), ("sent", t_out, LIME)]
log = list(zip(LOG, [t_req, t_who, t_list, t_wait, t_two + 0.2, t_two + 0.8, t_key]))
parts = [g("fade", 0.1, line("M28 32 V254", MID, 3))]
for i, (s, d, c) in enumerate(steps):
    y = 32 + i * 37
    parts.append(g("pop", d, circle(28, y, 12, G, c, 3) + tick(28, y, c, 3)))
    parts.append(g("fade", d, txt(48, y + 5, s, 14, LW, "start", weight=600)))
parts.append(rect(196, 14, 156, 248, P, 12, LW) + txt(274, 37, "log: only grows", 13, LIME, weight=600))
for i, (s, d) in enumerate(log):
    parts.append(g("up", d + 0.15, txt(208, 64 + i * 26, s, 13, MUT, "start", code=False)))
parts.append(g("fade", t_every, rect(196, 14, 156, 248, "none", 12, LIME, 4)))
parts.append(cap("yes or no, it is written", t_every + 0.5))
figs["WalkThrough"] = join(*parts)

# ---------- 15 trade-off ----------
t_low, t_wait, t_one, t_ten, t_hund, t_but = (T(15, "stolen request takes", 1.2), T(15, "honest payments", 3.6),
                                              T(15, "limit of one", 5.8), T(15, "Ten coins", 8.6), T(15, "A hundred holds", 10.2),
                                              T(15, "one request could", 11.8))
parts = [g("fade", t_low, txt(160, 24, "one stolen request", 13, CORAL)), g("fade", t_wait, txt(284, 24, "payments waiting", 13, LW))]
most = max(h for _, h in TRADE)
for i, ((lim, held), d) in enumerate(zip(TRADE, [t_one, t_ten, t_hund])):
    y = 40 + i * 70
    parts.append(g("up", 0.3 + 0.25 * i, rect(8, y, 344, 58, P, 10, MID) + txt(20, y + 24, "limit", 13, MUT, "start") +
                   txt(20, y + 46, str(lim), 20, LW, "start", weight=600)))
    rw = max(5, round(104 * lim / 100))
    parts.append(g("grow", d + 0.2, rect(92, y + 12, rw, 14, CORAL, 4)))
    parts.append(g("fade", d + 0.4, txt(92, y + 46, f"{lim} coin" + ("" if lim == 1 else "s"), 13, CORAL, "start", weight=600)))
    if held:
        parts.append(g("grow", d + 0.2, rect(228, y + 12, max(5, round(110 * held / most)), 14, LW, 4)))
    parts.append(g("fade", d + 0.4, txt(228, y + 46, f"{held} a day", 13, LW, "start", weight=600)))
parts.append(g("fade", t_but, rect(8, 180, 344, 58, "none", 10, CORAL, 4)))
parts.append(cap("safer, or faster? pick a limit", t_but + 0.8, y=272))
figs["TighterLimits"] = join(*parts)

# ---------- 16 guard the rules ----------
t_add, t_adds, t_raise, t_cannot, t_appr, t_day, t_fire = (
    T(16, "can add addresses", 0.8), T(16, "Mallory just", 2.2), T(16, "raise the limit", 3.8), T(16, "cannot write", 6.0),
    T(16, "Changes need", 7.4), T(16, "waits a day", 8.8), T(16, "Fireblocks asks", 10.4))
figs["GuardRules"] = join(
    service(),
    rect(232, 40, 120, 156, P, 12, LIME, 3) + txt(292, 62, "signer's rules", 13, LW, weight=600)
    + txt(292, 92, "saved list", 13, MUT) + txt(292, 122, f"limit {LIMIT}", 13, MUT) + txt(292, 152, "totals", 13, MUT),
    g("fade", t_add, drawn("M132 88 H226 m-8 -6 l8 6 l-8 6", t_add + 0.1, CORAL, 3) + txt(171, 74, "add address", 12, CORAL, weight=600)),
    g("pop", t_adds, person(68, 34, CORAL) + txt(106, 34, "Mallory", 14, CORAL, weight=600)),
    g("fade", t_raise, drawn("M132 118 H226 m-8 -6 l8 6 l-8 6", t_raise + 0.1, CORAL, 3) + txt(171, 108, "raise limit", 12, CORAL, weight=600)),
    g("pop", t_cannot, rect(216, 70, 8, 72, CORAL, 4) + cross(204, 88, 6) + cross(204, 118, 6)),
    g("fade", t_appr, rect(232, 40, 120, 156, "none", 12, LIME, 5) + person(258, 222, LIME) + person(292, 222, LIME) + person(326, 222, LIME)),
    g("fade", t_appr + 0.3, txt(292, 252, "approve changes", 13, LIME, weight=600)),
    g("up", t_day, pill(8, 204, 190, 30, f"new address: wait {WAIT_H} h", fs=13)),
    cap("the rules move the money too", t_fire),
)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    open(os.path.join(OUT, name + ".astro"), "w").write(svg + "\n")
print(f"wrote {len(figs)} figures; timings from {'manifest' if CARDS else 'placeholders'}")
