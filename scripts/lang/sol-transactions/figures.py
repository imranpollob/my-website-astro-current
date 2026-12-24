"""Generate the sol-transactions short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sol-transactions/figures.py src/components/shorts/figures/sol-transactions
Every count and size is parsed from sims/*.out, which scripts/lang/check.py checks against the real
sims (solders). Animation timings come from the narration's word timings in
public/shorts/sol-transactions/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sol-transactions"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


MSG, SIZE, ATM = read("message"), read("size"), read("atomic")
NKEYS = len(one(MSG, r"keys (.*)")[0].split())
HSIG, HRS, HRU = one(MSG, r"header (\d+) (\d+) (\d+)")
TPROG, TACC, _ = one(MSG, r"instruction 0 program (\d+) accounts \[(.*)\] data (\d+) bytes")
MPROG = one(MSG, r"instruction 1 program (\d+) accounts \[\] data \d+ bytes")[0]
SENT = int(one(MSG, r"transfer data action \d+ amount (\d+)")[0]) // 10**9
WID = one(MSG, r"memo data (\S+)")[0]
TXID = one(MSG, r"txid prefix (\S+)")[0]
HOTK, ALK = one(MSG, r"short hot (\S+) alice (\S+)")
TOTAL = int(one(MSG, r"size total (\d+)")[0])
PACKET = int(one(SIZE, r"packet limit (\d+)")[0])
STEP, ADDR, IXB = map(int, one(SIZE, r"each extra payee legacy (\d+) address (\d+) instruction (\d+)"))
FITS, FITSZ = map(int, one(SIZE, r"legacy fits (\d+) size (\d+)"))
NEXT, NEXTSZ, OVER = map(int, one(SIZE, r"legacy next (\d+) size (\d+) over by (\d+)"))
TABN, TABSZ, _ = map(int, one(SIZE, r"table same payout (\d+) size (\d+) static keys (\d+)"))
V1MAX, V1N, V1SZ, V1ACC, CAP = map(int, one(SIZE, r"v1 limit (\d+) fits (\d+) size (\d+) accounts (\d+) cap (\d+)"))
assert TABN == NEXT
TWICE, MEMOS = one(ATM, r"same id twice: .* alice (\d+) memos (\d+)")
TWICE = int(TWICE) // 10**9
assert TWICE == 2 * SENT and int(MEMOS) == 2
BEFORE = 100  # toy starting balance used in sims/atomic.py
assert int(one(ATM, r"withdrawal ok hot (\d+) .*")[0]) // 10**9 == BEFORE - SENT - 1  # minus the fee


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def n(v):
    return f"{v:,}"


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=288, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def tick(x, y, r=7, color=LIME, w=3.5):
    return line(f"M{x - r:g} {y:g} L{x - r / 3:g} {y + r * .7:g} L{x + r:g} {y - r * .7:g}", color, w)


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def box(x, y, w, h, title, sub=None, fill=P, stroke=LW, ink=LW, fs=14):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * .36, title, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, title, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT if ink == LW else ink)


# The same four accounts, in message order, on every card that shows the list.
ACCTS = [("hot wallet", LIME), ("Alice", LW), ("System program", MUT), ("Memo program", MUT)]


def acct_row(i, x, y, w=150, h=34, fill=P, stroke=MID):
    name, col = ACCTS[i]
    return (rect(x, y, w, h, fill, 8, stroke) + circle(x + 17, y + h / 2, 10, MID) + txt(x + 17, y + h / 2 + 4.6, i, 13, LW, code=True, weight=600)
            + txt(x + 34, y + h / 2 + 4.6, name, 13, col if col != MUT else LW, "start", weight=600))


figs = {}

# ---------- cover: one packet, signature on top, message below ----------
figs["Cover"] = "".join([
    g("up", .2, rect(62, 30, 236, 240, P, 16, LW, 2.5)),
    g("pop", .5, rect(78, 46, 204, 46, LIME, 10) + txt(180, 66, "signature", 14, G, weight=600) + line("M118 80 q10 -12 18 0 t18 0 t18 0 t18 0 t18 0 t18 0", G, 2.5)),
    g("up", .8, pill(78, 108, 204, 32, "header", MID, MID)),
    g("up", 1.0, pill(78, 146, 204, 32, "accounts", MID, MID)),
    g("up", 1.2, pill(78, 184, 204, 32, "recent blockhash", MID, MID)),
    g("up", 1.4, pill(78, 222, 204, 32, "instructions", MID, LW)),
])

# ---------- card 2: two jobs sent apart ----------
t_pay, t_note, t_apart, t_tie = T(2, "must pay", .8), T(2, "write its withdrawal", 1.8), T(2, "Sent apart", 3.4), T(2, "How do you", 5.4)
figs["TwoJobs"] = "".join([
    g("up", .2, box(12, 96, 100, 70, "exchange", "sender")),
    g("up", .35, box(248, 96, 100, 70, "chain", "Solana", stroke=MID)),
    g("up", T(2, "Alice asks", .3), txt(180, 36, "Alice wants " + str(SENT) + " SOL", 16, LW, weight=600)),
    # job one arrives
    g("fade", t_pay, move(t_apart, -104, 0, pill(232, 62, 116, 30, f"pay {SENT} SOL", LIME, LIME, G))),
    during(t_note, t_apart + .2, pill(16, 180, 112, 30, f"note {WID}", LW, LW, G)),
    g("fade", t_apart + .2, move(t_apart + .3, -108, 0, pill(124, 180, 112, 30, f"note {WID}", CORAL, CORAL, INK) )),
    g("pop", t_apart + 1.1, cross(258, 195, 11, CORAL, 5) + txt(262, 232, "lost on the way", 13, CORAL, weight=600)),
    g("pop", t_apart + .9, tick(218, 76, 10, LIME, 4.5)),
    cap("One paid, no record of why.", t_tie, 278, LW),
])

# ---------- card 4: an order form, filled and signed ----------
t_who, t_steps, t_sign, t_tx = T(4, "who is involved", 1.0), T(4, "lists the steps", 2.0), T(4, "sign the finished", 3.6), T(4, "signatures plus", 6.0)
figs["OrderForm"] = "".join([
    g("up", .2, rect(34, 18, 196, 250, WHITE, 12) + txt(132, 44, "ORDER", 14, G, weight=600) + line("M50 54 H214", MID, 1.5)),
    g("fade", t_who, txt(52, 76, "who", 12, MID, "start", weight=600) + txt(52, 96, "exchange, Alice", 14, G, "start")),
    g("fade", t_steps, txt(52, 126, "steps", 12, MID, "start", weight=600) + txt(52, 146, f"1. pay {SENT} SOL", 14, G, "start") + txt(52, 168, f"2. note {WID}", 14, G, "start")),
    line("M52 232 H214", MID, 1.5) + txt(52, 250, "signature", 12, MID, "start"),
    drawn("M70 226 c10 -30 20 -30 22 -8 c3 18 14 -28 26 -10 c8 14 16 -16 24 0 c8 10 20 -6 36 -8", t_sign, G, 3),
    g("slide2", t_tx, pill(246, 210, 106, 34, "signatures", LIME, LIME, G) + line("M242 227 H232", LIME, 2.5)),
    g("slide2", t_tx + .8, pill(246, 106, 106, 34, "message", P, LIME) + line("M242 123 H232", LIME, 2.5)),
    cap("Signatures plus a message.", t_tx + 1.2),
])

# ---------- card 5: all steps or none ----------
t_one, t_unit, t_fail, t_undo, t_fee = T(5, "Each instruction", .8), T(5, "as one unit", 2.6), T(5, "If any step", 4.0), T(5, "every change is undone", 5.2), T(5, "fee is still", 7.0)
figs["AllOrNone"] = "".join([
    g("fade", t_unit, rect(10, 34, 340, 104, "none", 14, LW, 2, True) + txt(180, 24, "one transaction", 13, LW, weight=600)),
    g("up", t_one, box(24, 52, 150, 68, "step 1: pay", f"{SENT} SOL to Alice")),
    g("up", t_one + .4, box(186, 52, 150, 68, "step 2: note", WID)),
    during(t_unit + .5, t_undo, tick(160, 66, 8)),
    g("pop", t_undo, cross(160, 66, 8)),
    g("shake", t_fail + .1, g("fade", t_fail, rect(186, 52, 150, 68, "none", 10, CORAL, 3) + cross(322, 66, 8))),
    txt(100, 178, "Alice's balance", 13, MUT),
    rect(50, 188, 100, 44, P, 10, MID),
    during(0, t_unit + .5, txt(100, 217, "0 SOL", 18, LW, code=True, weight=600)),
    during(t_unit + .5, t_undo, txt(100, 217, f"{SENT} SOL", 18, LIME, code=True, weight=600)),
    g("fade", t_undo, txt(100, 217, "0 SOL", 18, CORAL, code=True, weight=600)),
    g("pop", t_fee, txt(260, 178, "fee payer", 13, MUT) + pill(206, 188, 108, 44, "fee taken", CORAL, CORAL, INK, 14)),
    cap("Undone together. The fee stays paid.", t_fee + .6, 276),
])

# ---------- card 6: signature over the message ----------
t_keys, t_byte, t_nomatch, t_each = T(6, "signs the whole", 2.0), T(6, "Change one byte", 4.6), T(6, "no longer matches", 6.4), T(6, "Each required", 8.2)
figs["SignedMessage"] = "".join([
    g("up", .2, rect(20, 118, 320, 108, P, 14, LW) + txt(40, 142, "message", 13, MUT, "start")),
    g("fade", .4, txt(40, 176, "pay Alice", 18, LW, "start", weight=600) + txt(40, 204, f"note {WID}", 15, MUT, "start")),
    during(0, t_byte + .5, pill(212, 156, 108, 34, f"{SENT} SOL", MID, MID, LW, 16, True)),
    g("fade", t_byte + .5, g("shake", t_byte + .5, pill(212, 156, 108, 34, f"{SENT + 1} SOL", CORAL, CORAL, INK, 16, True))),
    g("drop", t_keys, g("fade", t_keys, rect(20, 52, 320, 52, LIME, 12) + txt(40, 84, "signature", 15, G, "start", weight=600) + line("M136 82 q9 -14 17 0 t17 0 t17 0 t17 0 t17 0 t17 0", G, 2.5))),
    during(t_keys + .6, t_nomatch, circle(312, 78, 17, G) + tick(312, 78, 9)),
    g("pop", t_nomatch, circle(312, 78, 17, CORAL) + cross(312, 78, 7, INK)),
    g("fade", t_keys + .2, txt(20, 36, "signed by the hot wallet's private key", 13, LW, "start")),
    g("fade", t_nomatch + .1, txt(180, 250, "changed message, signature fails", 13, CORAL, weight=600)),
    cap("64 bytes per required signer.", t_each, 282),
])

# ---------- card 7: the four parts of the message ----------
t_head, t_acc, t_hash, t_ix, t_ours = T(7, "a header", .6), T(7, "every account", 2.2), T(7, "recent blockhash", 4.0), T(7, "the instructions", 6.2), T(7, "Our withdrawal", 7.6)


def part(y, name, detail, d):
    return g("slide", d, g("fade", d, rect(24, y, 312, 46, P, 10, LW) + txt(40, y + 29, name, 14, LW, "start", weight=600)
                           + txt(322, y + 29, detail, 13, MUT, "end")))


figs["FourParts"] = "".join([
    txt(180, 30, "message, classic format", 15, LW, weight=600),
    part(44, "1  header", "three counts", t_head),
    part(98, "2  account keys", "every address used", t_acc),
    part(152, "3  recent blockhash", "32 bytes", t_hash),
    part(206, "4  instructions", "the steps", t_ix),
    cap(f"Ours: {NKEYS} accounts, 2 instructions.", t_ours, 280),
])

# ---------- card 8: four ordered groups ----------
t_g = [T(8, "Signers who write", 1.6), T(8, "Signers who only", 2.8), T(8, "Others who are", 4.0), T(8, "Others only read", 5.2)]
t_marks, t_hot, t_al, t_prog = T(8, "header counts", 6.4), T(8, "hot wallet comes", 9.0), T(8, "then Alice", 10.4), T(8, "two programs", 11.2)
t_list = .4
labels = [("signs and writes", 30), ("signs, only reads", 76), ("writes", 122), ("only reads", 168)]
o = []
for (lab, y), d in zip(labels, t_g):
    h = 80 if lab == "only reads" else 40
    o.append(g("fade", d, rect(12, y, 336, h, P, 8, MID) + txt(24, y + h / 2 + 5, lab, 13, LW, "start", weight=600)))
for i, y in enumerate([33, 125, 171, 210]):
    o.append(g("up", t_list + .3 * i, acct_row(i, 180, y, 160)))
o.append(g("fade", t_g[1] + .5, txt(260, 101, "none here", 12, MUT)))
for d, y, h in [(t_hot, 33, 34), (t_al, 125, 34), (t_prog, 171, 73)]:
    o.append(g("fade", d, rect(180, y, 160, h, "none", 8, LIME, 3)))
o.append(g("fade", t_marks, txt(180, 272, "header", 13, MUT) + txt(180, 292, f"{HSIG} signer  ·  {HRS} of them read only  ·  {HRU} read only", 13, LIME, weight=600)))
figs["AccountOrder"] = "".join(o)

# ---------- card 9: instructions point by number ----------
t_prog, t_accs, t_tr, t_prog2, t_acc01, t_data, t_memo, t_note = (
    T(9, "position in the list", 1.8), T(9, "positions of its", 3.0), T(9, "The transfer points", 5.0), T(9, "program two", 5.8),
    T(9, "accounts zero and", 6.8), T(9, "Its data says", 8.2), T(9, "The memo", 10.0), T(9, "withdrawal number", 12.2))
ys = [36, 80, 124, 168]


def lit_row(i, d0, d1=None, color=LIME):
    inner = rect(10, ys[i], 140, 34, "none", 8, color, 3)
    return during(d0, d1, inner) if d1 else g("fade", d0, inner)


o = [txt(80, 24, "account keys", 13, MUT)]
o += [g("fade", .2 + .1 * i, acct_row(i, 10, ys[i], 140)) for i in range(4)]
t_an = T(9, "An instruction", .4)
o.append(during(t_an, t_tr, rect(196, 26, 154, 150, P, 10, MID) + txt(273, 46, "instruction", 14, LW, weight=600)))


def field(y, name, value, d):
    return during(d, t_tr, txt(208, y, name, 13, MUT, "start") + txt(208, y + 19, value, 13, LIME, "start", weight=600))


o.append(field(72, "program", "one position", t_prog))
o.append(field(112, "accounts", "some positions", t_accs))
o.append(field(152, "data", "bytes", T(9, "some data", 4.2)))
o.append(g("up", t_tr, rect(196, 26, 154, 118, P, 10, LW) + txt(273, 46, "transfer", 14, LW, weight=600)))
o.append(g("fade", t_prog2, txt(208, 70, "program", 13, MUT, "start") + pill(312, 55, 28, 22, TPROG, LIME, LIME, G, 13, True)))
o.append(g("fade", t_acc01, txt(208, 97, "accounts", 13, MUT, "start") + pill(280, 82, 28, 22, "0", MID, MID, LW, 13, True) + pill(312, 82, 28, 22, "1", MID, MID, LW, 13, True)))
o.append(g("fade", t_data, txt(208, 122, "data", 13, MUT, "start") + txt(340, 135, f"transfer, {SENT} SOL", 13, LIME, "end", weight=600)))
o.append(during(t_prog2, t_memo, line(f"M194 66 L156 {ys[int(TPROG)] + 17}", LIME, 2.5)))
o.append(lit_row(int(TPROG), t_prog2, t_memo))
o.append(during(t_acc01, t_memo, line(f"M194 93 L156 {ys[0] + 17}", LW, 2) + line(f"M194 93 L156 {ys[1] + 17}", LW, 2)))
o.append(lit_row(0, t_acc01, t_memo, LW))
o.append(lit_row(1, t_acc01, t_memo, LW))
o.append(g("up", t_memo, rect(196, 156, 154, 90, P, 10, LW) + txt(273, 176, "memo", 14, LW, weight=600)))
o.append(g("fade", t_memo + .5, txt(208, 200, "program", 13, MUT, "start") + pill(312, 185, 28, 22, MPROG, LIME, LIME, G, 13, True)))
o.append(drawn(f"M194 196 L156 {ys[int(MPROG)] + 17}", t_memo + .8, LIME))
o.append(lit_row(int(MPROG), t_memo + 1.1))
o.append(g("fade", t_note, txt(208, 228, "data", 13, MUT, "start") + txt(340, 228, WID, 14, LIME, "end", True, 600)))
o.append(cap("Numbers, not repeated addresses.", t_note + .8, 280))
figs["ByNumber"] = "".join(o)

# ---------- card 10: build, sign, save, send ----------
t_b, t_s, t_payer, t_id, t_save, t_send, t_land = (
    T(10, "builds the message", 1.6), T(10, "It signs", 3.0), T(10, "first signer pays", 3.8), T(10, "that first signature", 5.6),
    T(10, "Save the ID", 7.6), T(10, "then send", 8.4), T(10, "land together", 10.2))


def step(x, name, d):
    return rect(x, 16, 76, 34, P, 8, MID) + txt(x + 38, 38, name, 13, MUT, weight=600) + g("fade", d, pill(x, 16, 76, 34, name, LIME, LIME, G))


figs["SendWalk"] = "".join([
    step(12, "build", t_b), step(99, "sign", t_s), step(186, "save ID", t_save), step(273, "send", t_send),
    line("M136 102 H224 m-9 -7 l9 7 l-9 7", MID, 2.5, True), txt(78, 148, "exchange", 13, MUT), txt(288, 148, "chain", 13, MUT),
    # the transaction travelling from the exchange to the chain
    g("fade", t_b, move(t_send + .2, -210, 0, rect(234, 74, 108, 56, P, 10, LW) + txt(288, 96, f"pay {SENT} SOL", 13, LW, weight=600) + txt(288, 116, f"note {WID}", 13, MUT))),
    g("fade", t_s + .3, move(t_send + .2, -210, 0, pill(240, 62, 96, 20, "signed", LIME, LIME, G, 12))),
    g("fade", t_payer, txt(180, 170, "first signer, the hot wallet, pays the fee", 13, LW, weight=600)),
    g("fade", t_id, txt(180, 190, f"first signature = transaction ID  {TXID}...", 13, LIME, weight=600)),
    txt(92, 216, "hot wallet", 13, MUT), txt(268, 216, "Alice", 13, MUT),
    rect(36, 224, 112, 40, P, 10, MID), rect(212, 224, 112, 40, P, 10, MID),
    during(0, t_land, txt(92, 250, f"{BEFORE} SOL", 16, LW, code=True, weight=600)),
    g("fade", t_land, txt(92, 250, f"~{BEFORE - SENT} SOL", 16, LIME, code=True, weight=600)),
    during(0, t_land, txt(268, 250, "0 SOL", 16, LW, code=True, weight=600)),
    g("fade", t_land, txt(268, 250, f"{SENT} SOL", 16, LIME, code=True, weight=600)),
    g("fade", t_land + .3, txt(180, 286, "transfer and memo, together (toy balances)", 13, MUT)),
])

# ---------- card 11: the size bar ----------
t_lim, t_one, t_batch, t_twenty, t_next = (T(11, "classic formats allow", .8), T(11, "Our withdrawal takes", 4.4), T(11, "batch payout adds", 6.4),
                                           T(11, "Twenty people fit", 8.8), T(11, "twenty first does", 10.2))
X0, W = 16, 320.0


def px(b):
    return b * W / PACKET


base = FITSZ - FITS * STEP
o = [g("fade", t_lim, line(f"M{X0 + W:g} 30 V212", CORAL, 2.5, True) + txt(X0 + W + 2, 22, f"limit {n(PACKET)} bytes", 13, CORAL, "end", weight=600))]
o.append(txt(X0, 56, "one withdrawal", 13, MUT, "start") + rect(X0, 64, W, 30, P, 6, MID))
o.append(g("grow", t_one, rect(X0, 64, px(TOTAL), 30, LIME, 6)))
o.append(g("fade", t_one + .5, txt(X0 + px(TOTAL) + 10, 84, f"{TOTAL} bytes", 14, LIME, "start", weight=600)))
o.append(txt(X0, 132, "batch payout", 13, MUT, "start") + rect(X0, 140, W, 34, P, 6, MID))
o.append(g("grow", t_batch, rect(X0, 140, px(base), 34, LW, 3)))
span = max(t_twenty - t_batch, 1.0)
for i in range(FITS):
    o.append(g("fade", t_batch + .3 + span * i / FITS, rect(X0 + px(base + i * STEP) + .8, 140, px(STEP) - 1.6, 34, LIME, 1)))
o.append(g("pop", t_next, rect(X0 + px(FITSZ) + .8, 134, px(STEP) - .8, 46, CORAL, 2)))
o.append(g("fade", t_batch, txt(X0, 196, f"+{STEP} bytes each: {ADDR} address, {IXB} instruction", 13, LW, "start")))
o.append(g("fade", t_twenty, txt(180, 232, f"{FITS} people: {n(FITSZ)} bytes, fits", 15, LIME, weight=600)))
o.append(g("fade", t_next + .2, txt(180, 258, f"{NEXT} people: {n(NEXTSZ)} bytes, {OVER} over", 15, CORAL, weight=600)))
o.append(g("fade", t_next + .8, txt(180, 286, "too big to send", 13, MUT)))
figs["SizeBar"] = "".join(o)

# ---------- card 12: lookup table ----------
t_tab, t_filled, t_one, t_bytes, t_lim = (T(12, "A table is", 1.8), T(12, "filled earlier", 4.0), T(12, "one byte instead", 6.4),
                                          T(12, "payouts now take", 8.6), T(12, "limit stays", 11.0))
o = [g("up", t_tab, rect(12, 14, 150, 128, P, 10, LW) + txt(87, 34, "lookup table", 13, LW, weight=600) + txt(87, 134, "up to 256", 12, MUT))]
for i, name in enumerate(["payee A", "payee B", "payee C"]):
    o.append(g("fade", t_filled + .2 * i, rect(22, 42 + i * 26, 130, 22, MID, 5) + txt(34, 58 + i * 26, i, 13, LIME, "start", True, 600) + txt(56, 58 + i * 26, name, 13, LW, "start")))
o.append(g("fade", t_tab + .6, txt(186, 40, "in the message:", 13, MUT, "start")))
o.append(during(t_tab + .6, t_one, pill(186, 54, 160, 30, f"{ADDR} byte address", MID, LW)))
o.append(g("pop", t_one, pill(186, 54, 44, 30, "0", LIME, LIME, G, 15, True) + txt(240, 74, "1 byte", 14, LIME, "start", weight=600)))
o.append(drawn("M186 70 C172 70 170 53 156 53", t_one + .3, LIME))
o.append(txt(16, 172, f"{NEXT} payouts", 13, MUT, "start") + rect(16, 180, W, 30, P, 6, MID))
o.append(line(f"M{16 + W:g} 166 V222", CORAL, 2.5, True) + txt(16 + W + 2, 160, f"{n(PACKET)}", 13, CORAL, "end", weight=600))
o.append(during(0, t_bytes, rect(16, 180, px(NEXTSZ), 30, CORAL, 6) + txt(176, 200, f"{n(NEXTSZ)} bytes", 14, INK, weight=600)))
o.append(g("fade", t_bytes, rect(16, 180, px(TABSZ), 30, LIME, 6) + txt(16 + px(TABSZ) / 2, 200, f"{TABSZ} bytes", 14, G, weight=600)))
o.append(g("fade", t_lim, txt(180, 246, "signers stay outside the table", 14, LW, weight=600)))
o.append(cap("Smaller addresses, same limit.", t_lim + .7, 280))
figs["LookupTable"] = "".join(o)

# ---------- card 13: version one ----------
t_v1, t_full, t_live, t_capn, t_run = (T(13, "allows four thousand", 1.6), T(13, "every address in full", 3.6), T(13, "active on mainnet", 6.2),
                                       T(13, "with at most", 8.2), T(13, "run out before", 10.6))
S = 328.0 / V1MAX
o = [txt(16, 40, "legacy and version 0", 13, MUT, "start"), rect(16, 48, PACKET * S, 28, MID, 6),
     txt(16 + PACKET * S + 8, 67, f"{n(PACKET)}", 14, LW, "start", True, 600),
     g("fade", .3, txt(16, 108, "version 1", 13, LW, "start", weight=600)),
     g("grow", t_v1, rect(16, 116, V1MAX * S, 36, P, 6, LIME)),
     g("fade", t_v1 + .5, txt(344, 108, f"{n(V1MAX)} bytes", 14, LIME, "end", weight=600)),
     g("grow", t_full, rect(19, 119, V1SZ * S - 3, 30, LIME, 4)),
     g("fade", t_full + .6, txt(19 + V1SZ * S / 2, 139, f"{V1N} payees: {n(V1SZ)} bytes", 13, G, weight=600)),
     g("fade", t_live, txt(180, 180, "active on mainnet at the time of writing", 13, MUT)),
     g("fade", t_capn, txt(16, 214, "accounts in the list", 13, MUT, "start") + rect(16, 222, 328, 24, P, 6, MID)),
     g("grow", t_capn + .4, rect(16, 222, 328, 24, CORAL, 6)),
     g("fade", t_capn + 1.2, txt(180, 239, f"{V1ACC} of {CAP}: full", 14, INK, weight=600)),
     cap("Here accounts run out before bytes.", t_run, 280),
     ]
figs["VersionOne"] = "".join(o)

# ---------- card 14: a reader that does not accept version one ----------
t_read, t_single, t_fail, t_all, t_fix = (T(14, "reads blocks", .8), T(14, "a single such", 3.6), T(14, "whole block request fail", 4.6),
                                          T(14, "Every deposit", 6.6), T(14, "So tell every", 8.6))
txs = [("payment", 26), ("deposit", 71), ("version 1", 116), ("deposit", 161)]
o = [g("up", .2, box(12, 96, 108, 66, "watcher", "reads blocks")),
     g("fade", .3, rect(216, 14, 130, 190, P, 12, LW) + txt(281, 224, "one block", 13, MUT))]
for name, y in txs:
    o.append(g("fade", .4, pill(228, y, 106, 34, name, MID, MID)))
o.append(g("pop", t_single, pill(228, 116, 106, 34, "version 1", CORAL, CORAL, INK)))
o.append(drawn("M122 116 H206 m-9 -7 l9 7 l-9 7", t_read, LW))
o.append(during(t_fail, t_fix, g("shake", t_fail, rect(216, 14, 130, 190, "none", 12, CORAL, 4)) + line("M210 142 H128 m9 -7 l-9 7 l9 7", CORAL, 3) + txt(108, 190, "error, no block", 14, CORAL, weight=600)))
o.append(during(t_all, t_fix, txt(108, 56, "deposits unread", 14, CORAL, weight=600)))
o.append(g("fade", t_fix + .3, txt(108, 56, "I accept version 1", 14, LIME, weight=600) + line("M210 142 H128 m9 -7 l-9 7 l9 7", LIME, 3) + txt(108, 190, "whole block", 14, LIME, weight=600)))
o.append(cap("Opt in on every read call.", t_fix + .8, 276))
figs["OldReader"] = "".join(o)

# ---------- card 15: check the destination ----------
t_any, t_nocheck, t_mint, t_stuck, t_check = (T(15, "any account", 1.8), T(15, "Nothing checks", 3.0), T(15, "token's mint", 5.6),
                                             T(15, "stuck there", 7.4), T(15, "Check the address", 9.0))
o = [g("up", .2, box(12, 100, 100, 62, "hot wallet", "sends SOL", stroke=LIME)),
     g("up", .4, box(216, 16, 130, 62, "Alice", "Alice can send it")),
     g("up", t_any, box(216, 100, 130, 62, "token mint", "not a wallet", stroke=MUT)),
     g("up", t_any + .3, box(216, 184, 130, 62, "a program", "not a wallet", stroke=MUT)),
     drawn("M116 116 L208 52", t_any, LW), drawn("M116 131 H208", t_any + .3, LW), drawn("M116 146 L208 210", t_any + .6, LW),
     g("fade", t_nocheck, txt(70, 68, "all accepted", 14, LW, weight=600)),
     g("fade", t_mint, move(t_mint + .1, -170, 0, circle(322, 110, 12, LIME) + txt(322, 114, "S", 13, G, weight=600))),
     g("pop", t_stuck, rect(216, 100, 130, 62, "none", 10, CORAL, 3.5) + rect(196, 131, 30, 22, CORAL, 4) + line("M202 131 v-6 a9 9 0 0 1 18 0 v6", CORAL, 3.5)),
     g("fade", t_stuck + .3, txt(72, 200, "may be stuck", 14, CORAL, weight=600) + txt(72, 218, "for good", 14, CORAL, weight=600)),
     cap("Verify the address, then sign.", t_check, 282),
     ]
figs["CheckTarget"] = "".join(o)

# ---------- card 16: a memo is a label ----------
t_twice, t_both, t_norep, t_must, t_pub = (T(16, "same withdrawal number twice", 1.2), T(16, "both transactions can pay", 4.0),
                                          T(16, "never checks", 6.0), T(16, "Your service must", 7.6), T(16, "memo is public", 8.8))


def txcard(y, sig, d):
    return g("slide", d, g("fade", d, rect(12, y, 164, 58, P, 10, LW) + txt(26, y + 23, f"note {WID}", 14, LW, "start", weight=600)
                           + txt(26, y + 45, f"signature {sig}", 13, MUT, "start")))


figs["MemoLabel"] = "".join([
    txcard(28, "one", t_twice), txcard(100, "two", t_twice + .8),
    txt(280, 44, "Alice's balance", 13, MUT), rect(228, 54, 104, 48, P, 10, MID),
    during(0, t_both, txt(280, 85, "0 SOL", 18, LW, code=True, weight=600)),
    during(t_both, t_both + .9, txt(280, 85, f"{SENT} SOL", 18, LIME, code=True, weight=600)),
    g("fade", t_both + .9, txt(280, 85, f"{TWICE} SOL", 18, CORAL, code=True, weight=600)),
    drawn("M180 57 H222 m-8 -6 l8 6 l-8 6", t_both, LIME), drawn("M180 129 H200 V92 H222 m-8 -6 l8 6 l-8 6", t_both + .8, CORAL),
    g("fade", t_norep, txt(280, 128, "paid twice", 14, CORAL, weight=600)),
    g("up", t_must, pill(12, 178, 336, 38, "your service: one ID, one payment", LIME, LIME, G, 14)),
    g("up", t_pub, pill(12, 228, 336, 38, "public log: an ID, never a name", P, CORAL, LW, 14)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
