"""Generate the tk-transfer-rules short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-transfer-rules/figures.py src/components/shorts/figures/tk-transfer-rules
Every number comes from cmd/facts.out, the checked Foundry run. Animation timings come from the narration's
word timings in public/shorts/tk-transfer-rules/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-transfer-rules"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"')
              for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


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


# ---------- checked facts ----------
F = {k: int(v) for k, v in (l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())}
SEATS, OVER = F["cap.seats"], F["cap.refused_investor"]
A0, SENT, A1 = F["walk.alice_before"], F["walk.sent"], F["walk.alice_after"]
B0, B1 = F["walk.bob_before"], F["walk.bob_after"]
BAL, HELD, NO, YES = F["freeze.balance"], F["freeze.frozen"], F["freeze.refused"], F["freeze.allowed"]
RBAL, RHELD, ROLD = F["recover.balance"], F["recover.frozen"], F["recover.old_balance"]
FORCED, LEAK = F["forced.investors_after"], F["leak.mallory_got"]
MA, MM = F["refused.alice_after"], F["refused.mallory_after"]
assert (MA, MM) == (A1, 0)
assert SEATS == 100 and OVER == FORCED == 101 and (A0, SENT, A1, B0, B1) == (100, 10, 90, 50, 60)
assert (BAL, HELD, NO, YES) == (50, 20, 40, 30) and (RBAL, RHELD, ROLD) == (50, 20, 0) and LEAK == 10


# ---------- helpers ----------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("{", "&#123;").replace("}", "&#125;"))


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x1, y1, x2, y2, d=None, color=LW, w=2.5):
    """A straight arrow; with d it draws in."""
    a = math.atan2(y2 - y1, x2 - x1)
    ax, ay = x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)
    bx, by = x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5)
    head = f"M{ax:.1f} {ay:.1f} L{x2:g} {y2:g} L{bx:.1f} {by:.1f}"
    body = f"M{x1:g} {y1:g} L{x2:g} {y2:g}"
    if d is None:
        return line(body, color, w) + line(head, color, w)
    return drawn(body, d, color, w) + fade(d + 0.45, line(head, color, w))


def cap(s, d, y=288, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def wallet(x, y, name, sub="", w=104, h=52, stroke=LW, subcolor=MUT, dash=False):
    out = rect(x, y, w, h, P, 10, stroke, 2, dash)
    out += txt(x + w / 2, y + (22 if sub else h / 2 + 5), name, 15, LW, weight=600)
    if sub:
        out += txt(x + w / 2, y + 41, sub, 13, subcolor)
    return out


def shares(cx, cy, label, w=68, h=32, fill=WHITE, ink=G):
    """A certificate: fund shares."""
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 5) + rect(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, h - 8, "none", 3, MID, 1) + txt(cx, cy + 4.5, label, 13, ink, weight=600)


def person(cx, cy, fill=LW, s=1.0):
    return (f'<circle cx="{cx:g}" cy="{cy - 9 * s:g}" r="{8 * s:g}" fill="{fill}"/>'
            f'<path d="M{cx - 14 * s:g} {cy + 14 * s:g} a{14 * s:g} {14 * s:g} 0 0 1 {28 * s:g} 0 Z" fill="{fill}"/>')


def flake(cx, cy, color=LW, r=8):
    d = ""
    for a in (0, 60, 120):
        dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        d += f"M{cx - dx:.1f} {cy - dy:.1f} L{cx + dx:.1f} {cy + dy:.1f} "
    return line(d.strip(), color, 2.5)


def keyicon(cx, cy, color=LIME):
    return (f'<circle cx="{cx - 9:g}" cy="{cy:g}" r="8" fill="none" stroke="{color}" stroke-width="4"/>'
            + line(f"M{cx - 1:g} {cy:g} H{cx + 18:g} M{cx + 10:g} {cy:g} v7 M{cx + 17:g} {cy:g} v7", color, 4))


figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    g("up", 0.1, wallet(10, 112, "Alice", "holds shares", 100)),
    rect(160, 34, 40, 232, P, 12, LIME),
    txt(180, 22, "the token", 14, LW, weight=600),
    g("up", 0.1, wallet(250, 46, "Bob", "checked", 100, stroke=LIME, subcolor=LIME)),
    g("up", 0.1, wallet(250, 190, "Mallory", "not checked", 100, stroke=CORAL, subcolor=CORAL)),
    arrow(114, 124, 244, 80, 0.5, LIME, 3),
    arrow(114, 156, 152, 196, 0.9, CORAL, 3),
    g("pop", 1.4, cross(180, 214, CORAL, 13)),
    g("pop", 1.0, shares(180, 101, "OK", 50, 30, LIME)),
    cap("The token says no.", 1.6, y=292),
])

# ---------- card 2: the puzzle ----------
t_hold = T(2, "holds a hundred", 1.2)
t_only = T(2, "Only checked investors", 3.0)
t_type = T(2, "types the address", 5.0)
t_nobody = T(2, "nobody has checked", 6.4)
t_plain = T(2, "plain ERC-20 token", 8.0)
t_bal = T(2, "checks only the balance", 10.0)
figs["AnyoneSends"] = "\n".join([
    g("up", 0.1, wallet(10, 14, "Alice", "")),
    fade(t_hold, txt(62, 86, f"{A0} shares", 15, LIME, weight=600)),
    g("pop", t_only, pill(66, 108, 228, 30, "only checked investors", P, LIME, LW, 13)),
    fade(t_type, wallet(246, 14, "Mallory", "", stroke=CORAL)),
    fade(t_nobody, txt(298, 86, "never checked", 14, CORAL, weight=600)),
    fade(t_type, line("M118 40 H242", MUT, 2, True)),
    fade(t_type + 0.3, move(t_bal + 0.7, -78, 0, shares(216, 40, f"{SENT}", 40, 28))),
    g("up", t_plain, rect(40, 156, 280, 96, P, 12, LW) + txt(180, 180, "plain ERC-20 transfer", 14, LW, weight=600)),
    fade(t_bal, txt(180, 210, f"enough balance for {SENT}?", 14, MUT)),
    g("pop", t_bal + 0.5, tick(272, 206)),
    fade(t_bal + 0.9, txt(180, 238, "nothing else is asked", 14, CORAL, weight=600)),
    cap("So the shares land with anyone.", t_bal + 1.6, color=CORAL, fs=14),
])

# ---------- card 4: the register keeper ----------
t_reg = T(4, "official list of owners", 1.0)
t_write = T(4, "writing a new name", 3.0)
t_who = T(4, "checks who it is", 4.4)
t_rules = T(4, "rules", 6.0)
t_fail = T(4, "If either check fails", 8.0)
t_token = T(4, "A token can do", 10.0)


def row(y, name, amount, color=LW):
    return rect(24, y, 168, 30, color, 6) + txt(36, y + 20, name, 13, G, "start", weight=600) + txt(180, y + 20, amount, 13, G, "end")


figs["RegisterKeeper"] = "\n".join([
    fade(0.2, rect(12, 40, 192, 168, P, 12, MID) + txt(108, 64, "share register", 14, LW, weight=600)),
    g("up", t_reg + 0.2, row(76, "Alice", "owner")),
    g("up", t_reg + 0.4, row(112, "Bob", "owner")),
    fade(t_write, txt(284, 28, "new owner?", 13, MUT)),
    fade(t_write, txt(284, 52, "Carol", 16, LW, weight=600)),
    g("pop", t_who, pill(224, 66, 120, 30, "who is it?", P, LIME, LW, 13)),
    g("pop", t_who + 0.6, tick(214, 81)),
    g("pop", t_rules, pill(224, 104, 120, 30, "rules ok?", P, LIME, LW, 13)),
    g("pop", t_rules + 0.6, tick(214, 119)),
    g("up", t_rules + 1.0, row(148, "Carol", "owner", LIME)),
    fade(t_fail, txt(284, 168, "Mallory", 16, LW, weight=600)),
    shake(t_fail + 0.3, pill(224, 180, 120, 30, "who is it? no", CORAL, CORAL, INK, 13)),
    fade(t_fail + 0.9, rect(24, 180, 168, 24, "none", 6, CORAL, 2, True) + txt(108, 197, "not written", 13, CORAL)),
    g("up", t_token, pill(20, 232, 320, 32, "a token can run both checks itself", P, LIME, LW, 14)),
    cap("No check, no entry.", t_fail + 1.4),
])

# ---------- card 5: lock the token, not the chain ----------
t_chain = T(5, "whole chain", 1.0)
t_token = T(5, "around one token", 3.0)
t_public = T(5, "public chain", 5.0)
t_std = T(5, "T-REX standard", 7.0)
t_two = T(5, "two questions", 9.5)
t_who = T(5, "Who is receiving", 11.0)
t_break = T(5, "break a rule", 13.0)
figs["GateTheToken"] = "\n".join([
    rect(30, 22, 300, 104, P, 14, MID),
    txt(44, 44, "chain", 14, MUT, "start"),
    during(t_chain, t_token, rect(18, 12, 324, 124, "none", 18, CORAL, 3, True) + txt(180, 148, "part 3: gate around the chain", 13, CORAL)),
    g("pop", 0.2, shares(180, 78, "FUND", 80, 40)),
    g("pop", t_token, rect(124, 44, 112, 68, "none", 14, LIME, 3, True)),
    fade(t_token + 0.4, txt(180, 148, "gate around the token", 13, LIME, weight=600)),
    fade(t_public, txt(284, 74, "can be", 13, LIME, weight=600) + txt(284, 92, "public", 13, LIME, weight=600)),
    g("up", t_std, pill(14, 164, 100, 32, "ERC-3643", P, LW, LW, 14)),
    fade(t_std + 0.3, txt(64, 214, "also: T-REX", 12, MUT)),
    fade(t_two, arrow(118, 180, 144, 180, None, LW)),
    g("up", t_who, pill(148, 160, 200, 40, "who receives?", P, LIME, LW, 14)),
    fade(t_who + 0.3, txt(248, 218, "identity registry", 13, MUT)),
    g("up", t_break, pill(148, 228, 200, 40, "any rule broken?", P, LIME, LW, 14)),
    fade(t_break + 0.3, txt(248, 286, "compliance contract", 13, MUT)),
    fade(t_two + 0.4, txt(70, 252, "every", 14, LW) + txt(70, 270, "transfer", 14, LW)),
])

# ---------- card 6: a wallet is not a person ----------
t_id = T(6, "identity on chain", 1.0)
t_reg = T(6, "registry links", 4.0)
t_code = T(6, "country code", 6.0)
t_two = T(6, "two wallets", 7.6)
t_person = T(6, "follow the person", 10.0)
figs["WalletPerson"] = "\n".join([
    g("up", 0.1, wallet(12, 38, "wallet 1", "one key")),
    fade(t_two, wallet(12, 140, "wallet 2", "another key")),
    g("pop", t_id, rect(196, 40, 152, 150, WHITE, 12) + person(272, 84, G, 1.2)
      + txt(272, 124, "Alice", 18, G, weight=600) + txt(272, 144, "identity contract", 12, G)),
    fade(t_code, pill(214, 154, 116, 26, "country code", LW, LW, G, 12)),
    arrow(120, 66, 190, 96, t_reg, LIME, 3),
    fade(t_two + 0.3, arrow(120, 166, 190, 136, None, LIME, 3)),
    fade(t_reg + 0.3, txt(150, 28, "identity registry", 14, LIME, weight=600)),
    g("up", t_person, pill(40, 218, 280, 32, "rules count Alice, not addresses", P, LIME, LW, 14)),
    cap("One investor, many wallets.", t_person + 0.6),
])

# ---------- card 7: claims are stamps ----------
t_signed = T(7, "signed by a trusted issuer", 1.4)
t_kyc = T(7, "KYC passed", 4.4)
t_acc = T(7, "accredited", 6.4)
t_sig = T(7, "Only the signature", 8.0)
t_docs = T(7, "documents stay", 10.0)


def stamp(cx, cy, label):
    return (f'<circle cx="{cx}" cy="{cy}" r="33" fill="none" stroke="{G}" stroke-width="3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="27" fill="{LIME}"/>' + txt(cx, cy + 4.5, label, 12, G, weight=600))


figs["ClaimStamps"] = "\n".join([
    rect(14, 30, 214, 180, WHITE, 14),
    person(52, 70, G),
    txt(130, 66, "Alice's identity", 14, G, weight=600),
    txt(130, 84, "on chain", 12, G),
    fade(t_kyc, g("drop", t_kyc, stamp(72, 134, "KYC"))),
    fade(t_acc, g("drop", t_acc, stamp(166, 134, "accred."))),
    fade(t_sig, txt(72, 192, "signature", 12, G) + txt(166, 192, "signature", 12, G)),
    g("pop", t_signed, pill(12, 228, 218, 30, "signed by a trusted issuer", P, LIME, LW, 13)),
    fade(t_docs, rect(244, 60, 104, 120, P, 10, MID, 2, True) + txt(296, 84, "off chain", 13, MUT)
         + rect(262, 96, 56, 68, LW, 4) + line("M270 112 h40 M270 124 h40 M270 136 h28", MID, 3)),
    fade(t_docs + 0.3, txt(296, 198, "ID card", 13, LW) + txt(296, 215, "and photos", 13, LW)),
    cap("The chain holds signatures.", t_docs + 0.8),
])

# ---------- card 8: a stamp counts only if it fits ----------
t_who = T(8, "who may sign", 2.6)
t_own = T(8, "their own key", 4.6)
t_copy = T(8, "copy of Alice's", 7.0)
t_names = T(8, "signature names Alice's identity", 9.0)
t_both = T(8, "Both claims", 11.0)


def attempt(y, label, sub, ok, t):
    col = LIME if ok else CORAL
    body = rect(14, y, 332, 46, P, 10, col) + txt(28, y + 20, label, 14, LW, "start", weight=600) + txt(28, y + 37, sub, 12, MUT, "start")
    mark = tick(318, y + 24, LIME, 1.2) if ok else cross(318, y + 23, CORAL, 9)
    return g("up", t, body) + g("pop", t + 0.6, mark)


figs["StampFits"] = "\n".join([
    fade(0.2, pill(14, 10, 332, 30, "needs: KYC and accredited", P, LW, LW, 13)),
    fade(t_who, pill(14, 48, 332, 30, "signed by: the KYC provider only", P, LW, LW, 13)),
    attempt(92, "Mallory signs it", "not a trusted signer", False, t_own),
    attempt(148, "copy of Alice's stamp", "signature is for Alice's identity", False, t_copy),
    attempt(204, "both stamps, trusted signer", "made for this identity", True, t_both),
    cap("Trusted signer, right identity.", t_both + 1.0, y=278, fs=14),
])

# ---------- card 9: the offering rules (seats) ----------
t_who = T(9, "Identity says who", 0.4)
t_comp = T(9, "compliance", 2.0)
t_limit = T(9, "limit on holders", 6.0)
t_toy = T(9, "one hundred investors", 8.0)
t_over = T(9, "hundred and first", 9.6)
t_more = T(9, "already holds", 12.0)
CELL = 15


def seat(i, fill):
    return rect(18 + (i % 10) * CELL, 66 + (i // 10) * CELL, CELL - 3, CELL - 3, fill, 3)


grid = "".join(seat(i, MID) for i in range(SEATS))
rows = "".join(g("fade", t_toy + 0.08 * r, "".join(seat(10 * r + c, LIME) for c in range(10))) for r in range(10))
figs["HolderSeats"] = "\n".join([
    fade(0.2, pill(14, 10, 332, 30, "compliance contract: the offering's rules", P, LIME, LW, 13)),
    fade(0.4, txt(92, 58, "investor seats (toy)", 12, MUT)),
    fade(0.4, grid),
    rows,
    fade(t_toy + 1.0, txt(264, 92, f"{SEATS} of {SEATS}", 22, LIME, weight=600) + txt(264, 112, "seats taken", 13, MUT)),
    fade(t_over, move(t_over, 70, 0, person(214, 154, CORAL))),
    fade(t_over + 0.6, txt(264, 146, f"investor {OVER}:", 14, CORAL, "start", weight=600) + txt(264, 164, "refused", 14, CORAL, "start", weight=600)),
    g("pop", t_over + 0.6, cross(190, 150, CORAL, 9)),
    fade(t_more, rect(16, 64, 16, 16, "none", 4, WHITE, 3)),
    g("up", t_more, rect(180, 188, 172, 52, P, 8, LIME) + txt(266, 210, "already a holder:", 13, LW, weight=600)
      + txt(266, 228, "may receive more", 13, LIME, weight=600)),
    cap("A rule about the whole token.", t_more + 0.8),
])


# ---------- cards 10 and 11: the walk ----------
def check_row(i, label, t, ok=True, skipped=False):
    y = 76 + i * 34
    if skipped:
        return fade(t, rect(62, y, 236, 28, "none", 7, MID, 2, True) + txt(180, y + 19, label, 13, MUT))
    col = LIME if ok else CORAL
    mark = tick(280, y + 14, LIME) if ok else cross(280, y + 14, CORAL, 7)
    body = rect(62, y, 236, 28, P if ok else CORAL, 7, col) + txt(80, y + 19, label, 13, LW if ok else INK, "start", weight=600)
    return fade(t, body) + g("pop", t + 0.35, mark if ok else cross(280, y + 14, INK, 7))


t_p = T(10, "paused", 1.0)
t_f = T(10, "frozen", 2.4)
t_free = T(10, "free shares", 4.0)
t_ver = T(10, "Is Bob verified", 5.6)
t_rules = T(10, "pass the rules", 7.0)
t_mv = T(10, "shares move", 9.0)
t_count = T(10, "compliance updates", 10.4)
t_a = T(10, "ninety", 12.6)
t_b = T(10, "sixty", 14.4)


def bal(x, value):
    return txt(x, 52, f"{value} shares", 13, LIME, weight=600)


def ends(a_name, b_name, b_stroke=LW):
    return wallet(10, 8, a_name, "", 104, 52, LW) + wallet(246, 8, b_name, "", 104, 52, b_stroke)


def names(x, name, stroke=LW):
    return rect(x, 8, 104, 52, P, 10, stroke) + txt(x + 52, 30, name, 15, LW, weight=600)


figs["WalkToBob"] = "\n".join([
    g("up", 0.1, names(10, "Alice") + names(246, "Bob")),
    during(0.1, t_mv + 0.6, bal(62, A0)),
    fade(t_mv + 0.6, bal(62, A1)),
    during(0.1, t_mv + 0.9, bal(298, B0)),
    fade(t_mv + 0.9, bal(298, B1)),
    check_row(0, "token not paused", t_p),
    check_row(1, "neither wallet frozen", t_f),
    check_row(2, f"Alice has {SENT} free shares", t_free),
    check_row(3, "Bob is verified", t_ver),
    check_row(4, "the rules pass", t_rules),
    fade(t_mv, move(t_mv, -110, 0, shares(208, 34, f"{SENT}", 40, 28))),
    fade(t_count, txt(180, 268, "compliance records the move", 13, MUT)),
    cap(f"Alice {A1}, Bob {B1}.", t_b, y=290),
])

t_p = T(11, "Not paused", 2.0)
t_f = T(11, "not frozen", 3.0)
t_free = T(11, "enough shares", 4.0)
t_ver = T(11, "not verified", 5.6)
t_rev = T(11, "reverts", 7.4)
t_none = T(11, "Nothing moves", 8.4)
t_ask = T(11, "ask the same questions", 10.4)
t_change = T(11, "can change", 12.4)
figs["WalkToMallory"] = "\n".join([
    g("up", 0.1, names(10, "Alice") + names(246, "Mallory", CORAL)),
    bal(62, MA),
    bal(298, MM),
    check_row(0, "token not paused", t_p),
    check_row(1, "neither wallet frozen", t_f),
    check_row(2, f"Alice has {SENT} free shares", t_free),
    check_row(3, "Mallory is not verified", t_ver, False),
    check_row(4, "rules: never asked", t_ver + 0.6, skipped=True),
    during(t_p, t_rev, shares(196, 26, f"{SENT}", 40, 28)),
    fade(t_rev, move(t_rev, 46, 0, shares(150, 26, f"{SENT}", 40, 28, CORAL, INK))),
    fade(t_none, txt(180, 58, "reverted", 14, CORAL, weight=600)),
    g("up", t_ask, pill(16, 250, 328, 26, "an app may ask first, read only", P, LW, LW, 13)),
    fade(t_change, txt(180, 294, "the token decides when it lands", 14, CORAL, weight=600)),
])

# ---------- card 12: freeze ----------
t_ag = T(12, "names agents", 0.8)
t_some = T(12, "freeze some shares", 3.0)
t_hold = T(12, "holds fifty", 5.6)
t_held = T(12, "twenty frozen", 6.8)
t_no = T(12, "Sending forty", 8.2)
t_yes = T(12, "Sending thirty", 9.8)
t_all = T(12, "frozen wallet", 11.4)
PX = 6.0
X0 = 30
free = BAL - HELD
figs["FreezePart"] = "\n".join([
    fade(t_ag, keyicon(46, 28) + txt(76, 33, "agent", 14, LIME, "start", weight=600)),
    fade(t_some, txt(X0, 68, f"Bob: {BAL} shares", 15, LW, "start", weight=600)),
    fade(t_some, rect(X0, 80, BAL * PX, 40, LW, 6)),
    fade(t_held, rect(X0 + free * PX, 80, HELD * PX, 40, MID, 6, LW, 2, True)),
    fade(t_held, flake(X0 + free * PX + 20, 100) + txt(X0 + free * PX + 72, 105, f"{HELD} frozen", 13, LW, weight=600)),
    fade(t_held + 0.2, txt(X0 + free * PX / 2, 105, f"{free} free", 14, G, weight=600)),
    fade(t_no, line(f"M{X0} 140 v8 H{X0 + NO * PX:g} v-8", CORAL, 3)),
    g("pop", t_no + 0.5, txt(X0 + NO * PX / 2, 168, f"send {NO}: refused", 14, CORAL, weight=600)),
    fade(t_yes, line(f"M{X0} 182 v8 H{X0 + YES * PX:g} v-8", LIME, 3)),
    g("pop", t_yes + 0.5, txt(X0 + YES * PX / 2, 210, f"send {YES}: allowed", 14, LIME, weight=600)),
    g("up", t_all, rect(30, 226, 300, 34, P, 8, CORAL) + flake(52, 243, CORAL) + txt(188, 248, "frozen wallet: no send, no receive", 13, LW, weight=600)),
    cap("Part of a balance, or all of it.", t_all + 0.9, y=290, fs=14),
])

# ---------- card 13: recovery ----------
t_lose = T(13, "loses a key", 0.6)
t_chk = T(13, "identity lists the new wallet", 4.4)
t_move = T(13, "moves the whole balance", 7.0)
t_frz = T(13, "freeze travels", 9.6)
t_old = T(13, "old wallet leaves", 11.6)


def holding(x, y):
    """The balance with its frozen slice, as a small bar."""
    w = 104
    part = w * HELD / RBAL
    return (rect(x, y, w, 24, LW, 4) + rect(x + w - part, y, part, 24, MID, 4, LW, 2, True)
            + txt(x + (w - part) / 2, y + 16.5, f"{RBAL}", 13, G, weight=600) + flake(x + w - part / 2, y + 12, LW, 7))


figs["Recovery"] = "\n".join([
    g("up", 0.1, rect(14, 14, 130, 132, P, 12, LW) + txt(79, 38, "Bob's old wallet", 13, LW, weight=600)),
    shake(t_lose, keyicon(66, 62, CORAL) + cross(108, 62, CORAL, 7)),
    fade(t_lose + 0.4, txt(79, 92, "key lost", 13, CORAL, weight=600)),
    fade(t_chk, rect(216, 14, 130, 132, P, 12, LIME) + txt(281, 38, "Bob's new wallet", 13, LW, weight=600)),
    g("up", t_chk, rect(94, 178, 172, 76, WHITE, 10) + person(122, 216, G) + txt(194, 202, "Bob's identity", 13, G, weight=600)
      + txt(194, 226, "lists new wallet", 12, G)),
    g("pop", t_chk + 0.8, tick(248, 244, G)),
    fade(t_chk + 0.4, drawn("M266 196 C290 190 300 172 296 152", t_chk + 0.4, LIME, 2.5)),
    during(0.1, t_move, holding(27, 108)),
    fade(t_move, move(t_move, -202, 0, holding(229, 108))),
    fade(t_move + 0.7, txt(79, 125, f"{ROLD} shares", 14, MUT)),
    fade(t_frz + 0.2, txt(281, 92, f"{RHELD} still frozen", 13, LIME, weight=600)),
    fade(t_old, rect(14, 14, 130, 132, G, 12) + rect(14, 14, 130, 132, "none", 12, CORAL, 2, True)
         + txt(79, 76, "off the", 14, CORAL, weight=600) + txt(79, 96, "registry", 14, CORAL, weight=600)),
    cap("Same investor, new wallet.", t_old + 0.6, y=284),
])

# ---------- card 14: forced transfer ----------
t_need = T(14, "regulatory needs", 0.6)
t_move = T(14, "move shares without the owner", 2.6)
t_ver = T(14, "must still be verified", 5.0)
t_skip = T(14, "do not stop it", 7.4)
t_cnt = T(14, "one hundred and one", 10.0)
t_key = T(14, "Guard that key", 12.4)
figs["ForcedMove"] = "\n".join([
    g("pop", t_need, rect(106, 8, 148, 34, P, 8, LIME) + keyicon(132, 25) + txt(204, 31, "agent", 15, LW, weight=600)),
    g("up", 0.1, wallet(10, 90, "Alice", "frozen", 104, 52, CORAL, CORAL)),
    fade(0.2, flake(96, 102, CORAL, 7)),
    g("up", 0.1, wallet(246, 90, "Carol", "new holder", 104, 52)),
    fade(t_move, drawn("M180 46 V92", t_move, LIME, 2.5)),
    fade(t_move + 0.2, line("M120 116 H240", MUT, 2, True)),
    fade(t_move + 0.3, move(t_move + 0.6, -122, 0, shares(214, 116, f"{SENT}", 40, 28))),
    g("up", t_ver, pill(24, 164, 312, 28, "receiver verified: still checked", P, LIME, LW, 13)),
    g("pop", t_ver + 0.6, tick(314, 178)),
    g("up", t_skip, pill(24, 198, 312, 28, "holder limit and freeze: skipped", P, CORAL, LW, 13)),
    fade(t_cnt, txt(180, 250, f"investors: {FORCED}, limit {SEATS}", 17, CORAL, weight=600)),
    cap("Guard the agent's key.", t_key, y=284),
])

# ---------- card 15: revoked is not frozen ----------
t_rev = T(15, "claim is withdrawn", 1.0)
t_in = T(15, "nobody can send", 3.4)
t_out = T(15, "can still send", 6.0)
t_only = T(15, "only the receiver's", 8.4)
t_frz = T(15, "freeze the wallet", 11.0)
figs["RevokedNotFrozen"] = "\n".join([
    g("up", 0.1, rect(20, 62, 130, 116, WHITE, 12) + txt(85, 86, "Alice", 16, G, weight=600)),
    f'<circle cx="85" cy="132" r="30" fill="{LIME}"/>' + txt(85, 137, "KYC", 14, G, weight=600),
    fade(t_rev, f'<circle cx="85" cy="132" r="30" fill="{WHITE}"/>' + f'<circle cx="85" cy="132" r="28" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5"/>'
         + txt(85, 137, "KYC", 14, CORAL, weight=600) + line("M62 155 L108 109", CORAL, 4)),
    g("up", 0.1, wallet(246, 94, "Bob", "checked", 104, 52)),
    fade(t_in, arrow(240, 106, 156, 106, None, CORAL, 3) + cross(198, 106, CORAL, 9) + txt(198, 88, "into Alice: no", 13, CORAL, weight=600)),
    during(t_out, t_frz, arrow(156, 140, 240, 140, None, LIME, 3) + txt(198, 162, "out: still yes", 13, LIME, weight=600)),
    fade(t_frz, arrow(156, 140, 240, 140, None, CORAL, 3) + cross(198, 140, CORAL, 9) + txt(198, 164, "frozen: no", 13, CORAL, weight=600)),
    fade(t_frz, flake(136, 76, G, 9)),
    g("up", t_only, pill(20, 200, 320, 30, "identity is checked on the receiver only", P, LW, LW, 13)),
    cap("To stop sending, freeze.", t_frz + 0.6, y=266),
])

# ---------- card 16: guard every door ----------
t_first = T(16, "checks only the first", 4.0)
t_appr = T(16, "approves a spender", 6.0)
t_mal = T(16, "to Mallory", 8.4)
t_every = T(16, "every move passes", 10.4)
t_upd = T(16, "update function", 12.6)


def door(x, name, t):
    return fade(t, rect(x, 44, 130, 34, P, 8, LW) + txt(x + 65, 66, name, 13, LW, code=True, weight=600))


figs["EveryDoor"] = "\n".join([
    door(24, "transfer", 0.2),
    door(206, "transferFrom", 0.4),
    fade(t_first, pill(44, 92, 90, 28, "check", P, LIME, LIME, 13)),
    fade(t_first + 0.4, rect(216, 92, 110, 28, "none", 8, CORAL, 2, True) + txt(271, 111, "no check", 13, CORAL, weight=600)),
    fade(t_appr, txt(271, 32, "approved spender", 12, MUT)),
    fade(t_mal, arrow(271, 122, 271, 150, None, CORAL, 3) + txt(271, 170, f"Mallory gets {LEAK}", 14, CORAL, weight=600)),
    fade(t_mal + 0.3, txt(89, 140, "refused", 13, LIME, weight=600)),
    g("up", t_every, rect(14, 182, 332, 82, P, 12, LIME)),
    fade(t_every + 0.3, txt(28, 206, "function _update(from, to, amount)", 13, LW, "start", code=True)),
    fade(t_every + 0.8, txt(44, 228, "if (!isVerified(to)) revert;", 13, LIME, "start", code=True)),
    fade(t_every + 1.2, txt(44, 250, "super._update(from, to, amount);", 13, LW, "start", code=True)),
    cap("One check that every move meets.", t_upd + 0.8, y=290, fs=14),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
