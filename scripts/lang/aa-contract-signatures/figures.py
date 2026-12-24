"""Generate the aa-contract-signatures short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-contract-signatures/figures.py src/components/shorts/figures/aa-contract-signatures
Addresses, hashes, the magic value and every yes or no are read from cmd/facts.out, the output of
the checked test run. Animation timings come from the narration's word timings in
public/shorts/aa-contract-signatures/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-contract-signatures"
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


def T(card, phrase, fallback, nth=0):
    """Start time of the nth occurrence of phrase in a card's body (card 1 is the cover)."""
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


# ---------- checked facts ----------
FACTS = open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n")


def fact(prefix):
    line = next(l for l in FACTS if l.startswith(prefix + " "))
    return line.split()[-1]


def short(h):
    return h[:6] + "\u2026" + h[-4:]


WALLET = short(fact("wallet"))
KEY = short(fact("ownerkey"))
MAGIC = fact("magic")
REFUSAL = fact("refusal")
SIGNIN = short(fact("signin"))
SIG = fact("sigstart")[:10] + "\u2026"
ORDER = short(fact("order"))
H_SHOP = short(fact("boundshop"))
H_SAVE = short(fact("boundsavings"))
SHOP = short(fact("shop"))
SAVE = short(fact("savings"))
BOUND_SHOP = short(fact("boundshopaddr"))
BOUND_SAVE = short(fact("boundsavingsaddr"))
BOUND_NAME, APP_NAME = fact("boundname"), fact("appname")
SITE, NONCE, CHAIN, ORDER_ID = fact("site"), fact("nonce"), fact("chain"), fact("orderid")
assert MAGIC == "0x1626ba7e" and REFUSAL == "0xffffffff" and WALLET != KEY and H_SHOP != H_SAVE and SHOP != SAVE
assert "replay plain: shop yes, savings yes" in FACTS
assert "replay bound: shop yes, savings no" in FACTS
assert "rotation yes-then-no" in FACTS


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False, head=False):
    cl = " ".join(c for c, on in (("code", code), ("h", head)) if on)
    a = f' class="{cl}"' if cl else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def box(x, y, w, h, fill=P, stroke=MID, rx=10, sw=2, dash=False):
    d = ' stroke-dasharray="5 5"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def arrow(x1, y1, x2, y2, color=LW, d=0.0, sw=2.5):
    """A drawn line with a head that pops in at the end."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)), (x2, y2), (x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5))]
    head = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}"/>'
            + g("fade", d + 0.45, f'<path d="{head}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'))


def mark(x, y, ok, r=13):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            + txt(x, y + r * 0.42, "\u2713" if ok else "\u2717", r * 1.25, ink, weight=700))


def caption(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def key_icon(x, y, color=G):
    """A small key, its bow centred at (x, y)."""
    return (f'<circle cx="{x:g}" cy="{y:g}" r="6" fill="none" stroke="{color}" stroke-width="3"/>'
            f'<path d="M{x + 6:g} {y:g} h16 m-5 0 v6 m5 -6 v5" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')


def keycard(x, y, label, sub=None, w=112, h=46):
    out = box(x, y, w, h, LW, LW, 8) + key_icon(x + 16, y + h / 2)
    if sub:
        out += txt(x + 44, y + h / 2 - 3, label, 12, G, "start", 600) + txt(x + 44, y + h / 2 + 14, sub, 12, G, "start", code=True)
    else:
        out += txt(x + 44, y + h / 2 + 4.5, label, 12, G, "start", 600)
    return out


def wallet(x, y, w, h, title, addr=None, rules=(), stroke=LW):
    """A smart wallet: a vault with a rule panel."""
    out = box(x, y, w, h, P, stroke, 12, 2.5)
    out += txt(x + w / 2, y + 20, title, 13, LW, weight=600)
    if addr:
        out += txt(x + w / 2, y + 37, addr, 12, MUT, code=True)
    top = y + (48 if addr else 32)
    for i, r in enumerate(rules):
        out += box(x + 10, top + i * 26, w - 20, 22, MID, MID, 6) + txt(x + w / 2, top + i * 26 + 15.5, r, 12, LW)
    return out


def phone(x, y, w, h, title):
    return box(x, y, w, h, "#fff", "#fff", 12) + txt(x + w / 2, y + 22, title, 13, G, weight=700)


def server(x, y, w, h, title, sub=None):
    out = box(x, y, w, h, MID, LW, 10)
    out += txt(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), title, 13, LW, weight=600)
    if sub:
        out += txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT)
    return out


figs = {}

# ---------- cover: a vault with no key, asked and answering ----------
figs["Cover"] = "\n".join([
    g("up", 0.1, wallet(92, 112, 176, 150, "smart wallet", rules=["owner key", "rules in code", "no private key"])),
    g("pop", 0.6, box(22, 28, 150, 46, LW, LW, 14) + txt(97, 57, "Is this yours?", 15, G, weight=700)
      + f'<path d="M110 74 l14 22 l6 -22 z" fill="{LW}"/>'),
    g("pop", 1.3, box(190, 28, 148, 46, LIME, LIME, 14) + txt(264, 50, "Yes:", 13, G, weight=700)
      + txt(264, 68, MAGIC, 14, G, weight=700, code=True) + f'<path d="M232 74 l-2 36 l22 -36 z" fill="{LIME}"/>'),
])

# ---------- card 2: one wallet cannot sign in ----------
C = 2
t_ord, t_in = T(C, "Alice signs with her plain", 1.0), T(C, "she is in", 2.4)
t_sw, t_key, t_no = T(C, "she tries her smart wallet", 3.6), T(C, "Her owner key signs", 5.0), T(C, "says no", 7.0)
figs["SigninFails"] = "\n".join([
    server(236, 70, 108, 150, "the app", "sign in"),
    g("up", t_ord, box(16, 40, 156, 62, "#fff", "#fff", 12) + txt(94, 66, "Alice", 14, G, weight=700) + txt(94, 86, "plain account", 12, G)),
    arrow(176, 71, 230, 95, LW, t_ord + 0.6),
    g("pop", t_in, mark(212, 56, True)),
    g("up", t_sw, box(16, 150, 156, 62, P, LW, 12) + txt(94, 176, "Alice", 14, LW, weight=700) + txt(94, 196, "smart wallet", 12, MUT)),
    g("pop", t_key, keycard(38, 226, "owner key", w=112, h=40)),
    arrow(176, 181, 230, 168, LW, t_key + 0.6),
    g("pop", t_no, mark(212, 205, False)),
    caption("Same app. Same Alice.", t_no + 0.6, 288, CORAL),
])

# ---------- card 4: handwriting for a person, a question for a company ----------
C = 4
t_person, t_cmp, t_co = T(C, "For a person", 1.2), T(C, "handwriting with a sample", 2.6), T(C, "A company has no hand", 4.6)
t_ask, t_rules = T(C, "you ask the company", 7.0), T(C, "It checks its own rules", 9.0)


def scribble(x, y, color=G):
    return f'<path d="M{x} {y} c8 -18 14 14 22 -4 c6 -12 8 14 18 0 c6 -8 12 6 20 -2" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'


figs["PaperSignature"] = "\n".join([
    g("up", t_person, txt(90, 24, "a person", 15, LW, weight=700)
      + box(20, 40, 140, 56, "#fff", "#fff", 8) + txt(30, 56, "signature", 12, G, "start") + scribble(50, 80)),
    g("up", t_cmp, box(20, 130, 140, 56, "#fff", "#fff", 8) + txt(30, 146, "sample", 12, G, "start") + scribble(50, 170)),
    g("pop", t_cmp + 0.5, mark(90, 113, True, 12) + txt(90, 208, "compare them", 13, MUT)),
    g("up", t_co, txt(266, 24, "a company", 15, LW, weight=700)
      + box(196, 120, 140, 116, P, LW, 10)
      + "".join(box(210 + 40 * i, 132, 28, 22, MID, MID, 3) for i in range(3))
      + txt(266, 225, "no hand", 13, MUT)),
    g("pop", t_ask, box(206, 40, 120, 40, LW, LW, 14) + txt(266, 65, "Is this ours?", 14, G, weight=700)),
    arrow(266, 82, 266, 114, LW, t_ask + 0.3),
    g("up", t_rules, box(206, 164, 120, 44, MID, LIME, 6) + txt(266, 182, "its rules:", 12, LW, weight=600) + txt(266, 199, "who may sign", 12, LW)),
    caption("Check a person. Ask a company.", t_rules + 0.8, 276),
])

# ---------- card 5: no private key in a contract ----------
C = 5
t_w, t_code, t_nokey = T(C, "Alices smart wallet", 0.8), T(C, "code and stored data", 2.4), T(C, "no private key", 4.6)
t_cannot, t_trust = T(C, "cannot produce a signature", 6.0), T(C, "A key that it trusts", 7.6)
figs["NoKey"] = "\n".join([
    txt(92, 24, "plain account", 13, MUT, weight=600),
    keycard(34, 36, "private key"),
    arrow(90, 86, 90, 108, LW, 0.3),
    box(24, 112, 132, 42, P, MID) + txt(90, 138, "address", 13, LW),
    g("up", t_w, txt(262, 24, "Alice\u2019s smart wallet", 13, LW, weight=600) + box(188, 36, 148, 196, P, LW, 12, 2.5)
      + txt(262, 58, WALLET, 12, MUT, code=True)),
    g("up", t_code, box(200, 70, 124, 40, MID, MID, 8) + txt(262, 95, "code", 14, LW, weight=600)
      + box(200, 118, 124, 46, MID, MID, 8) + txt(262, 137, "stored: owner", 13, LW, weight=600) + txt(262, 155, KEY, 12, LIME, code=True)),
    g("pop", t_nokey, box(200, 174, 124, 44, P, CORAL, 8, 2, True) + txt(262, 201, "no private key", 13, CORAL, weight=600)),
    g("pop", t_cannot, mark(320, 232, False, 12)),
    g("up", t_trust, keycard(20, 190, "owner key", KEY, w=134)),
    arrow(158, 204, 196, 150, LIME, t_trust + 0.5),
    g("fade", t_trust + 0.9, txt(87, 254, "the wallet trusts it", 13, LIME, weight=600)),
])

# ---------- card 6: recovery finds the key, not the wallet ----------
C = 6
t_step, t_which = T(C, "runs one step", 1.6), T(C, "which address signed", 3.0)
t_found, t_exp, t_diff, t_ref = T(C, "owner keys address", 5.0), T(C, "expected", 6.8), T(C, "two differ", 8.2), T(C, "refuses", 9.4)
figs["RecoverMismatch"] = "\n".join([
    g("up", 0.2, box(24, 20, 130, 52, "#fff", "#fff", 10) + txt(89, 40, "sign-in hash", 12, G) + txt(89, 60, SIGNIN, 12, G, code=True)),
    g("up", 0.4, box(206, 20, 130, 52, "#fff", "#fff", 10) + txt(271, 40, "signature", 12, G) + txt(271, 60, SIG, 12, G, code=True)),
    arrow(89, 76, 150, 100, LW, t_step),
    arrow(271, 76, 210, 100, LW, t_step),
    g("pop", t_step + 0.2, server(110, 104, 140, 40, "recover")),
    arrow(180, 148, 98, 176, LW, t_which),
    g("pop", t_found, box(16, 180, 156, 58, LW, LW, 10) + txt(94, 201, "found: owner key", 12, G, weight=600) + txt(94, 224, KEY, 14, G, code=True, weight=600)),
    g("pop", t_exp, box(188, 180, 156, 58, P, LW, 10) + txt(266, 201, "expected: wallet", 12, LW, weight=600) + txt(266, 224, WALLET, 14, LW, code=True, weight=600)),
    g("pop", t_diff, f'<circle cx="180" cy="209" r="14" fill="{CORAL}"/>' + txt(180, 215, "\u2260", 18, INK, weight=700)),
    g("pop", t_ref, box(110, 254, 140, 34, CORAL, CORAL, 17) + txt(180, 276, "\u2717 refused", 15, INK, weight=700)),
])

# ---------- card 7: ask the contract ----------
C = 7
t_std, t_pass, t_fn = T(C, "standard", 0.8), T(C, "passes the messages hash", 3.0), T(C, "one function", 4.6)
t_yes, t_magic, t_else = T(C, "A yes is", 6.0), T(C, "magic value", 8.4), T(C, "Anything else", 9.4)
figs["AskContract"] = "\n".join([
    server(14, 60, 98, 120, "the app", "checks"),
    wallet(236, 40, 112, 170, "wallet", WALLET, ["its code"]),
    g("pop", t_std, box(120, 16, 108, 28, LIME, LIME, 14) + txt(174, 35, "ERC-1271", 14, G, weight=700)),
    g("fade", t_pass, box(118, 66, 108, 46, "#fff", "#fff", 8) + txt(172, 86, "hash", 13, G, weight=600) + txt(172, 104, "signature", 13, G, weight=600)),
    arrow(116, 124, 232, 124, LW, t_pass + 0.4),
    g("fade", t_fn, txt(174, 142, "isValidSignature", 12, LW, code=True)),
    arrow(232, 168, 116, 168, LIME, t_yes),
    g("pop", t_magic, box(108, 178, 132, 34, LIME, LIME, 8) + txt(174, 200, MAGIC, 15, G, code=True, weight=700)),
    g("fade", t_magic, txt(174, 232, "yes: the magic value", 13, LIME, weight=600)),
    g("up", t_else, box(60, 248, 240, 36, P, CORAL, 8) + txt(180, 271, "anything else, such as " + REFUSAL + ": no", 12, CORAL, weight=600)),
])

# ---------- card 8: the wallet's own rules ----------
C = 8
t_one, t_if, t_ret = T(C, "one rule", 1.0), T(C, "If its owner key signed", 2.4), T(C, "returns the magic value", 4.2)
t_other, t_read, t_never = T(C, "Another wallet", 5.8), T(C, "only reads", 9.0), T(C, "never changes", 10.4)
figs["WalletRules"] = "\n".join([
    box(14, 16, 192, 216, P, LW, 12, 2.5) + txt(110, 40, "this wallet\u2019s rule", 14, LW, weight=700),
    g("up", t_one, box(28, 54, 164, 30, MID, MID, 6) + txt(110, 74, "hash + signature", 13, LW)),
    arrow(110, 87, 110, 104, LW, t_if),
    g("up", t_if, box(28, 108, 164, 46, "#fff", "#fff", 8) + txt(110, 128, "did the owner key", 13, G, weight=600) + txt(110, 146, "sign this hash?", 13, G, weight=600)),
    arrow(110, 157, 110, 182, LIME, t_ret),
    g("pop", t_ret + 0.3, box(28, 186, 164, 34, LIME, LIME, 8) + txt(110, 208, "yes: " + MAGIC, 14, G, code=True, weight=700)),
    g("up", t_other, box(220, 16, 126, 216, P, MID, 12) + txt(283, 40, "another wallet", 13, MUT, weight=700)
      + "".join(box(232, 56 + 44 * i, 102, 36, LW, LW, 8) + key_icon(246, 74 + 44 * i) + txt(280, 79 + 44 * i, f"key {i + 1}", 13, G, "start", 600) for i in range(3))),
    g("pop", t_other + 1.2, mark(324, 74, True, 10)),
    g("pop", t_other + 1.5, mark(324, 118, True, 10)),
    g("fade", t_other + 1.9, txt(283, 212, "2 of 3 sign", 14, LIME, weight=600)),
    g("pop", t_read, box(40, 248, 130, 34, P, LIME, 8) + txt(105, 270, "read: \u2713", 14, LIME, weight=600)),
    g("pop", t_never, box(190, 248, 130, 34, P, CORAL, 8) + txt(255, 270, "write: \u2717", 14, CORAL, weight=600)),
])

# ---------- card 9: check for code first ----------
C = 9
t_look, t_no, t_rec = T(C, "looks at the address first", 1.4), T(C, "no code there", 3.0), T(C, "recovers the key", 4.0)
t_code, t_ask, t_oz = T(C, "If there is code", 6.0), T(C, "asks the contract", 7.2), T(C, "OpenZeppelins", 8.8)
figs["CodeFirst"] = "\n".join([
    box(100, 12, 160, 40, "#fff", "#fff", 10) + txt(180, 37, "claimed signer", 14, G, weight=700),
    arrow(180, 54, 180, 70, LW, t_look),
    g("pop", t_look, f'<path d="M180 72 L262 112 L180 152 L98 112 Z" fill="{MID}" stroke="{LW}" stroke-width="2"/>'
      + txt(180, 108, "code at the", 13, LW, weight=600) + txt(180, 126, "address?", 13, LW, weight=600)),
    arrow(98, 112, 66, 178, LW, t_no),
    g("fade", t_no, txt(62, 128, "no", 14, LW, weight=700)),
    g("up", t_rec, box(14, 184, 140, 60, P, LW, 10) + txt(84, 209, "recover the key,", 13, LW) + txt(84, 228, "compare", 13, LW)),
    arrow(262, 112, 294, 178, LIME, t_code),
    g("fade", t_code, txt(300, 128, "yes", 14, LIME, weight=700)),
    g("up", t_ask, box(206, 184, 140, 60, P, LIME, 10) + txt(276, 209, "ask it:", 13, LW) + txt(276, 228, "isValidSignature", 12, LIME, code=True)),
    g("up", t_oz, box(40, 256, 280, 32, LIME, LIME, 16) + txt(180, 277, "OpenZeppelin SignatureChecker", 14, G, weight=700)),
])

# ---------- card 10: walk one sign-in ----------
C = 10
t_names = [T(C, "names a site", 1.6), T(C, "her wallets address", 2.6), T(C, "a chain", 3.8), T(C, "onetime nonce", 4.6)]
t_hash, t_find, t_asks, t_magic, t_in = (T(C, "hashes it", 6.2), T(C, "finds code", 7.2), T(C, "asks the wallet", 8.8),
                                         T(C, "returns the magic value", 10.2), T(C, "Alice is in", 11.6))
rows = [("site", SITE), ("address", WALLET), ("chain", CHAIN), ("nonce", NONCE)]
msg = box(14, 12, 214, 128, "#fff", "#fff", 10) + txt(26, 32, "Alice\u2019s sign-in message", 12, G, "start", 700)
for i, (k, v) in enumerate(rows):
    msg += g("fade", t_names[i], txt(26, 56 + 23 * i, k, 12, MID, "start") + txt(94, 56 + 23 * i, v, 13, G, "start", 600, code=True))
figs["SigninWalk"] = "\n".join([
    g("up", 0.2, msg),
    server(14, 186, 118, 56, "app backend"),
    wallet(232, 168, 114, 92, "wallet", WALLET),
    arrow(72, 142, 72, 180, LW, t_hash),
    g("fade", t_hash, txt(82, 166, "hash " + SIGNIN, 12, MUT, "start", code=True)),
    g("pop", t_find, box(246, 222, 86, 26, LIME, LIME, 13) + txt(289, 240, "has code", 12, G, weight=700)),
    arrow(134, 200, 228, 200, LW, t_asks),
    g("fade", t_asks, txt(181, 192, "yours?", 13, LW, weight=600)),
    arrow(228, 228, 134, 228, LIME, t_magic),
    g("fade", t_magic, txt(181, 247, MAGIC, 12, LIME, code=True, weight=600)),
    g("pop", t_in, box(82, 262, 196, 32, LIME, LIME, 16) + txt(180, 283, "\u2713 session: Alice is in", 14, G, weight=700)),
])

# ---------- card 11: ask on the right chain ----------
C = 11
t_live, t_other, t_names, t_ask = (T(C, "live on a chain", 1.0), T(C, "may be empty", 3.4), T(C, "names a chain", 5.6), T(C, "ask the wallet there", 7.4))
figs["RightChain"] = "\n".join([
    g("up", t_live, box(14, 104, 158, 140, P, MID, 12) + txt(93, 126, "chain " + CHAIN, 14, LW, weight=700)
      + wallet(28, 138, 130, 92, "wallet", WALLET, ["its code"])),
    g("up", t_other, box(188, 104, 158, 140, P, MID, 12) + txt(267, 126, "another chain", 14, LW, weight=700)
      + box(202, 138, 130, 92, P, MUT, 12, 2, True) + txt(267, 178, WALLET, 12, MUT, code=True) + txt(267, 200, "no code", 13, CORAL, weight=600)),
    g("up", t_names, box(96, 14, 168, 44, "#fff", "#fff", 10) + txt(180, 42, "Chain ID: " + CHAIN, 15, G, weight=700, code=True)),
    arrow(150, 60, 100, 100, LIME, t_ask),
    g("pop", t_ask + 0.5, mark(52, 80, True)),
    caption("Ask where the message says.", t_ask + 0.8, 276),
])

# ---------- card 12: today's yes can become no ----------
C = 12
t_same, t_dep, t_chg = T(C, "gives the same result", 1.4), T(C, "what it stores", 4.2), T(C, "changes her wallets owner key", 5.6)
t_no, t_sess = T(C, "gets a no", 7.6), T(C, "login session", 9.0)
NEWKEY = "new key"
figs["YesChanges"] = "\n".join([
    g("up", 0.2, box(92, 10, 176, 36, "#fff", "#fff", 8) + txt(180, 33, "signature " + SIG, 12, G, code=True, weight=600)),
    g("fade", t_same, txt(180, 66, "recover: same result every time", 13, MUT)),
    g("up", t_dep, box(104, 78, 152, 92, P, LW, 12, 2.5) + txt(180, 100, "wallet", 14, LW, weight=700) + box(116, 112, 128, 46, MID, MID, 8) + txt(180, 130, "owner", 12, MUT)),
    g("fade", t_dep, g("out", t_chg, txt(180, 149, KEY, 13, LIME, code=True, weight=600))),
    g("fade", t_chg + 0.3, txt(180, 149, NEWKEY, 14, CORAL, weight=700)),
    g("fade", t_dep + 0.6, txt(52, 100, "before", 13, MUT)),
    g("pop", t_dep + 0.6, box(16, 110, 72, 40, LIME, LIME, 8) + txt(52, 136, "\u2713 yes", 15, G, weight=700)),
    g("fade", t_no, txt(308, 100, "after", 13, MUT)),
    g("pop", t_no, box(272, 110, 72, 40, CORAL, CORAL, 8) + txt(308, 136, "\u2717 no", 15, INK, weight=700)),
    g("up", t_sess, box(70, 196, 220, 46, P, LW, 10) + txt(180, 216, "Alice\u2019s login session", 13, LW, weight=600) + txt(180, 234, "check again, or end it", 13, CORAL)),
    caption("The same bytes, a new answer.", t_sess + 0.8, 276),
])

# ---------- card 13: one signature, two accounts ----------
C = 13
t_two, t_one, t_msg = T(C, "shop wallet", 0.8), T(C, "owned by one key", 2.6), T(C, "names neither", 4.6)
t_sign, t_mal, t_also = T(C, "Bob signs it", 5.8), T(C, "Mallory hands", 7.4), T(C, "also says yes", 10.0)


def envelope(x, y):
    return (box(x, y, 92, 40, LW, LW, 6) + f'<path d="M{x + 2} {y + 2} L{x + 46} {y + 18} L{x + 90} {y + 2}" fill="none" stroke="{G}" stroke-width="1.5"/>'
            + txt(x + 46, y + 33, "signed", 12, G, weight=700))


def two_wallets(stroke_right=LW):
    return "\n".join([
        wallet(20, 130, 136, 98, "shop wallet", SHOP, ["owner: Bob"]),
        wallet(204, 130, 136, 98, "savings wallet", SAVE, ["owner: Bob"], stroke_right),
    ])


figs["TwoAccounts"] = "\n".join([
    g("up", t_two, two_wallets()),
    g("pop", t_one, keycard(124, 252, "Bob\u2019s key", w=112, h=36)),
    arrow(122, 264, 96, 232, MUT, t_one + 0.3),
    arrow(238, 264, 264, 232, MUT, t_one + 0.3),
    g("up", t_msg, box(108, 10, 144, 46, "#fff", "#fff", 8) + txt(180, 30, "\u201corder " + ORDER_ID + "\u201d", 14, G, weight=700) + txt(180, 48, "no wallet named", 12, CORAL, weight=600)),
    g("fade", t_sign, g("move", t_mal, envelope(226, 72), ";--dx:-184px;--dy:0px")),
    g("pop", t_sign + 0.6, box(20, 236, 72, 26, LIME, LIME, 13) + txt(56, 254, "\u2713 yes", 13, G, weight=700)),
    g("fade", t_mal, txt(180, 96, "Mallory", 14, CORAL, weight=700)),
    g("pop", t_also, box(268, 236, 72, 26, CORAL, CORAL, 13) + txt(304, 254, "\u2713 yes", 13, INK, weight=700)),
])

# ---------- card 14: bind the account into what is signed ----------
C = 14
t_mix, t_sign = T(C, "mix its own address", 1.6), T(C, "Bobs key signs", 4.4)
t_at, t_diff, t_fit = T(C, "At the savings wallet", 6.4), T(C, "the hash differs", 8.2), T(C, "no longer fits", 9.8)


def column(x, name, addr, h_, d_mix, d_hash):
    out = g("up", d_mix, box(x, 40, 150, 64, P, LW, 8) + txt(x + 75, 59, name, 13, LW, weight=600)
            + txt(x + 75, 78, addr, 12, MUT, code=True) + txt(x + 75, 95, "+ chain " + CHAIN, 12, MUT, code=True))
    out += arrow(x + 75, 107, x + 75, 128, LW, d_mix + 0.4)
    out += g("pop", d_hash, box(x + 8, 132, 134, 34, LW, LW, 8) + txt(x + 75, 154, h_, 13, G, code=True, weight=700))
    return out


figs["BindAccount"] = "\n".join([
    g("up", 0.2, box(108, 4, 144, 28, "#fff", "#fff", 8) + txt(180, 23, "order " + ORDER, 12, G, code=True, weight=600)),
    column(18, "shop wallet", BOUND_SHOP, H_SHOP, t_mix, t_mix + 0.9),
    column(192, "savings wallet", BOUND_SAVE, H_SAVE, t_at, t_diff),
    g("up", t_sign, box(26, 196, 134, 34, LIME, LIME, 8) + txt(93, 218, "Bob signs this", 13, G, weight=700)),
    arrow(93, 194, 93, 170, LIME, t_sign + 0.3),
    g("pop", t_sign + 0.8, box(36, 240, 114, 26, LIME, LIME, 13) + txt(93, 258, "\u2713 shop: yes", 13, G, weight=700)),
    arrow(162, 213, 236, 170, CORAL, t_fit - 0.3),
    g("pop", t_fit + 0.2, box(205, 240, 124, 26, CORAL, CORAL, 13) + txt(267, 258, "\u2717 savings: no", 13, INK, weight=700)),
    g("fade", t_fit + 0.4, txt(267, 212, "wrong hash", 13, CORAL, weight=600)),
    g("fade", t_fit + 0.8, txt(180, 288, "One signature, one account.", 14, LIME, weight=600)),
])

# ---------- card 15: readable nesting ----------
C = 15
t_bare, t_std, t_wrap, t_screen, t_oz = (T(C, "bare hash", 2.0), T(C, "draft standard", 3.6), T(C, "wraps the apps typed data", 5.2),
                                         T(C, "show the real fields", 8.0), T(C, "OpenZeppelin ships it", 9.6))
figs["ReadableNest"] = "\n".join([
    g("out", t_std, box(78, 80, 204, 60, "#fff", "#fff", 10) + txt(180, 104, "sign this:", 13, G) + txt(180, 126, H_SHOP, 15, G, code=True, weight=700)
      + txt(180, 164, "what is it?", 14, CORAL, weight=600)),
    g("fade", t_std + 0.3, g("pop", t_std + 0.3, box(30, 34, 300, 28, LIME, LIME, 14) + txt(180, 53, "ERC-7739 (draft)", 14, G, weight=700))),
    g("fade", t_wrap, box(30, 74, 300, 160, P, LW, 14, 2.5) + txt(46, 98, "the wallet", 13, LW, "start", 700)
      + txt(46, 118, BOUND_NAME + ", chain " + CHAIN + ", " + BOUND_SHOP, 12, MUT, "start", code=True)),
    g("up", t_wrap + 0.5, box(50, 132, 260, 86, "#fff", "#fff", 10) + txt(64, 154, "the app\u2019s data", 12, MID, "start", 700)
      + txt(64, 178, "app: " + APP_NAME, 14, G, "start", code=True) + txt(64, 202, "Order id: " + ORDER_ID, 14, G, "start", code=True)),
    g("pop", t_screen, mark(292, 178, True)),
    g("fade", t_screen, txt(180, 258, "Bob can still read it", 14, LIME, weight=600)),
    g("fade", t_oz, txt(180, 284, "OpenZeppelin: ERC7739", 13, MUT, code=True)),
])

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(len(figs), "figures")
