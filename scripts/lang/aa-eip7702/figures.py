"""Generate the aa-eip7702 short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-eip7702/figures.py src/components/shorts/figures/aa-eip7702
Amounts, counts and the misread address come from cmd/facts.out, the output of the checked Foundry run. Animation
timings come from the narration's word timings in public/shorts/aa-eip7702/audio/manifest.json; without it,
placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-eip7702"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checked facts ----------
FACTS = dict(l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())


def eth(key):
    v = int(FACTS[key]) / 1e18
    return f"{v:g}"


NBYTES = FACTS["pointer.bytes"]
LIMIT, SHARED = eth("storage.hers_wei"), eth("storage.shared_wei")
TICKETS, APPROVED, TOO_MUCH = FACTS["batch.tickets"], FACTS["batch.approved"], FACTS["batch.too_much"]
ALICE = "Alice " + FACTS["addr.alice"][:6] + "…"
CODE = FACTS["addr.code"][:6] + "…"
SENT, DRAINED, TAKEN = eth("key.sent_wei"), eth("drain.taken_wei"), eth("open.taken_wei")
COUNT_A, COUNT_B, COUNT_C = FACTS["chain.a_applied_count"], FACTS["chain.b_applied_count"], FACTS["chain.c_refused_count"]
SEEN = FACTS["switch.seen_as"]
SEEN_SHORT = "0x00…" + SEEN[-8:]
assert COUNT_A == COUNT_B != COUNT_C
assert int(SEEN, 16) == int(FACTS["key.limit_wei"]) and int(FACTS["storage.hers_wei"]) == int(FACTS["key.limit_wei"])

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
    a = math.atan2(y2 - y1, x2 - x1)
    pts = " ".join(f"{x2 - 9 * math.cos(a + s):.1f},{y2 - 9 * math.sin(a + s):.1f}" for s in (0.45, -0.45))
    return line(x1, y1, x2 - 5 * math.cos(a), y2 - 5 * math.sin(a), stroke, sw, dash) + f'<polygon points="{x2:g},{y2:g} {pts}" fill="{stroke}"/>'


def caption(d, s, fill=LIME, y=284):
    return fade(d, txt(180, y, s, 15, fill, weight=600))


def key_icon(x, y, col):
    return (f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{col}" stroke-width="3"/>'
            + line(x + 6, y, x + 22, y, col) + line(x + 17, y, x + 17, y + 6, col) + line(x + 22, y, x + 22, y + 5, col))


def key_card(x, y, label, fill=LIME, ink=G, w=120):
    return rect(x, y, w, 30, fill, 8) + key_icon(x + 13, y + 15, ink) + txt(x + 41, y + 20, label, 13, ink, "start", weight=600)


def chip(x, y, w, label, fill=P, ink=LW, stroke=None, h=28, fs=13, dash=False, code=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + 4.5, label, fs, ink, code=code, weight=600)


def tick(x, y, col=LIME, fs=20):
    return txt(x, y, "✓", fs, col, weight=700)


def cross(x, y, col=CORAL, fs=20):
    return txt(x, y, "✗", fs, col, weight=700)


def coin(x, y, label, fill=LIME, ink=G, r=20):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>' + txt(x, y + 4.5, label, 12, ink, weight=700)


def lock(x, y, col=LW):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{col}"/><circle cx="{x}" cy="{y - 3}" r="3" fill="{G}"/>'
            + rect(x - 1.5, y - 2, 3, 8, G, 1))


# ---------- shared props ----------
def account(x, y, w, h, title=None, stroke=LW):
    """Alice's account, the vault: title bar on top."""
    title = title or ALICE
    return rect(x, y, w, h, P, 14, stroke, 3) + txt(x + w / 2, y + 21, title, 14, LW, weight=600)


def slot(x, y, w, label, value, fill=MID, ink=LW, h=40, stroke=None, code=True, fs=13):
    """A named field inside an account: small label above, value below."""
    return (rect(x, y, w, h, fill, 7, stroke) + txt(x + 8, y + 15, label, 12, MUT if fill in (MID, P, G) else ink, "start", weight=600)
            + txt(x + w / 2, y + h - 8, value, fs, ink, code=code, weight=600))


def book(x, y, w, h, title, lines, stroke=LIME, title_fill=LIME, ink=G):
    """Shared contract code: the rulebook."""
    s = rect(x, y, w, h, P, 10, stroke, 3) + rect(x + 6, y + 6, w - 12, 22, title_fill, 5) + txt(x + w / 2, y + 22, title, 12, ink, weight=700)
    for i, ln in enumerate(lines):
        s += txt(x + w / 2, y + 48 + i * 19, ln, 13, LW, code=True)
    return s


def write(name, body):
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")


os.makedirs(OUT, exist_ok=True)

# ---------- 1 cover (static thumbnail) ----------
write("Cover",
      fade(.2, account(18, 40, 156, 172, "Alice's account") + slot(30, 74, 132, "code", "pointer →", LIME, G)
                + slot(30, 118, 132, "storage", "hers", MID, LW) + slot(30, 164, 132, "balance", DRAINED + " ETH", MID, LW, h=40))
      + fade(.5, book(214, 62, 132, 106, "shared code", ["batch()", "pay()"]))
      + fade(.9, arrow(164, 94, 212, 94, LIME, 4))
      + fade(1.3, key_card(36, 228, "Alice's key", LIME, G, 120))
      + fade(1.6, txt(254, 190, "one contract,", 13, MUT) + txt(254, 208, "many accounts", 13, MUT))
      + caption(1.8, "borrow the code, keep the address"))

# ---------- 2 two steps ----------
t_tok, t_two, t_app, t_swap, t_smart, t_new = (T(2, "tokens and history", 1.5), T(2, "two transactions", 4.5), T(2, "one approves", 5.8),
                                               T(2, "one swaps", 6.8), T(2, "smart account could", 8.0), T(2, "new address", 10.0))
write("TwoSteps",
      account(14, 14, 168, 132)
      + fade(.2, slot(26, 46, 144, "code", "none", MID, LW))
      + pop(t_tok, chip(26, 96, 68, "tokens", LW, G)) + pop(t_tok + .4, chip(102, 96, 68, "history", LW, G))
      + fade(t_two, txt(268, 34, "two transactions", 13, MUT, weight=600))
      + up(t_app, rect(196, 44, 150, 36, "#fff", 8) + txt(271, 67, "1  approve", 14, G, code=True, weight=600))
      + up(t_swap, rect(196, 90, 150, 36, "#fff", 8) + txt(271, 113, "2  swap", 14, G, code=True, weight=600))
      + fade(t_smart, rect(178, 172, 168, 82, "none", 14, MUT, 2, True) + txt(262, 194, "smart account", 14, LW, weight=600)
             + txt(262, 216, "does both at once", 12, MUT))
      + pop(t_new, chip(196, 224, 132, "new address", CORAL, INK))
      + fade(t_new + .3, arrow(98, 156, 172, 208, CORAL, 3, True) + txt(76, 190, "move it all?", 13, CORAL, weight=600))
      + caption(t_new + .9, "can the old address batch?", LW))

# ---------- 4 borrow the rulebook ----------
t_empty, t_none, t_card, t_shelf, t_money, t_many, t_key = (T(4, "empty rule panel", 1.2), T(4, "writes no rules", 3.0), T(4, "slots in a card", 4.6),
                                                           T(4, "rulebook on that shelf", 6.0), T(4, "money stays", 7.8),
                                                           T(4, "many vaults", 9.3), T(4, "master key", 11.0))
panel = rect(30, 58, 136, 68, MID, 8, MUT, 2, True)
write("BorrowRulebook",
      account(14, 24, 168, 186, "Alice's vault")
      + fade(.2, panel + lock(98, 188))
      + out(t_card + .1, fade(t_empty, txt(98, 88, "rule panel", 13, LW, weight=600) + txt(98, 108, "empty", 13, MUT)))
      + move(t_card, 0, -46, fade(t_card, rect(36, 66, 124, 52, LIME, 7) + txt(98, 87, "follow the", 13, G, weight=700) + txt(98, 106, "book →", 13, G, weight=700)))
      + fade(t_shelf, book(224, 40, 122, 100, "rulebook", ["batch", "limits"]) + line(216, 146, 352, 146, LW, 5))
      + fade(t_shelf + .5, arrow(168, 90, 221, 80, LIME, 4))
      + pop(t_money, coin(56, 176, DRAINED + " ETH", LW, G, 24))
      + pop(t_many, rect(232, 188, 46, 40, P, 8, LW, 2) + txt(255, 213, "Bob", 12, LW) + arrow(255, 188, 262, 154, LIME, 2))
      + pop(t_many + .4, rect(292, 188, 46, 40, P, 8, LW, 2) + txt(315, 213, "…", 14, LW) + arrow(315, 188, 310, 154, LIME, 2))
      + up(t_key, key_card(38, 226, "master key", LIME, G, 120))
      + fade(t_key + .5, arrow(98, 224, 98, 203, LIME, 3))
      + caption(t_key + .9, "her vault, a shared rulebook", LW))

# ---------- 5 authorization ----------
t_pec, t_sign, t_chain, t_contract, t_nonce, t_alone = (T(5, "pectra upgrade", 1.0), T(5, "key signs", 2.5), T(5, "chain", 4.5),
                                                        T(5, "contract to borrow", 5.5), T(5, "current nonce", 7.5), T(5, "signature alone", 9.5))


def field(y, label, value):
    return rect(64, y, 232, 32, "#eef6dd", 6) + txt(76, y + 21, label, 13, G, "start", weight=600) + txt(284, y + 21, value, 13, G, "end", code=True, weight=600)


write("Authorization",
      pop(t_pec, chip(96, 6, 168, "Pectra · 7 May 2025", P, LW, LIME, h=28))
      + fade(.2, rect(50, 42, 260, 178, "#fff", 12) + txt(180, 64, "authorization", 15, G, weight=700))
      + up(t_chain, field(74, "chain", "this one"))
      + up(t_contract, field(112, "contract", CODE))
      + up(t_nonce, field(150, "nonce", "current"))
      + fade(t_sign, key_card(14, 236, "Alice's key", LIME, G, 118))
      + pop(t_alone, rect(152, 188, 140, 26, "none", 6, CORAL, 3) + txt(222, 206, "SIGNED  Alice", 13, CORAL, weight=700))
      + fade(t_alone + .3, arrow(132, 248, 164, 220, LIME, 3))
      + fade(t_alone + .8, txt(246, 247, "signs keccak(0x05 ‖", 12, MUT, code=True) + txt(246, 264, "rlp(chain, addr, nonce))", 12, MUT, code=True))
      + caption(t_alone + 1.2, "a signed permission slip", LW, 288))

# ---------- 6 pointer ----------
t_type, t_anyone, t_had, t_now, t_marker, t_addr, t_stays = (T(6, "transaction type", 1.0), T(6, "anyone may", 3.5), T(6, "had no code", 6.0),
                                                            T(6, "now it holds", 7.5), T(6, "marker", 9.0), T(6, "address", 10.0),
                                                            T(6, "pointer stays", 11.0))
write("Pointer",
      account(14, 80, 208, 120)
      + fade(.2, txt(28, 124, "code", 12, MUT, "start", weight=600) + rect(24, 132, 188, 40, MID, 7))
      + out(t_now, fade(t_had, txt(118, 157, "empty", 14, LW, code=True)))
      + fade(t_marker, rect(28, 136, 66, 32, CORAL, 5) + txt(61, 157, "0xef0100", 12, INK, code=True, weight=600))
      + fade(t_addr, rect(98, 136, 110, 32, LIME, 5) + txt(153, 157, CODE, 13, G, code=True, weight=600))
      + pop(t_now + .5, txt(118, 190, NBYTES + " bytes", 13, LW, weight=600))
      + up(t_type, rect(14, 10, 156, 46, "#fff", 8) + txt(92, 29, "type 4 transaction", 12, G, weight=700) + txt(92, 48, "authorization", 12, G, code=True))
      + fade(t_type + .4, arrow(92, 58, 92, 78, LW, 3))
      + up(t_anyone, chip(210, 18, 136, "anyone can pay", P, LW, LIME) + arrow(208, 32, 174, 32, LIME, 3))
      + fade(t_addr + .4, book(256, 106, 92, 68, "code", [CODE]) + arrow(212, 152, 253, 148, LIME, 4))
      + pop(t_stays, chip(48, 220, 264, "stays until her key changes it", G, LIME, LIME, h=34))
      + caption(t_stays + .6, "same address, now with code", LW))

# ---------- 7 borrowed code, own drawers ----------
t_call, t_follow, t_reads, t_bal, t_set, t_stores, t_shared = (T(7, "call reaches", 1.0), T(7, "follows the pointer", 2.7), T(7, "reads and writes", 5.0),
                                                              T(7, "balance", 7.0), T(7, "sets a limit", 8.0), T(7, "account stores", 10.0),
                                                              T(7, "shared contract", 11.5))
write("OwnStorage",
      account(14, 50, 176, 184)
      + fade(.2, slot(24, 82, 156, "code → pointer", CODE, MID, LW) + rect(24, 130, 156, 44, MID, 7) + txt(32, 147, "her storage", 12, MUT, "start", weight=600))
      + fade(.2, slot(24, 182, 156, "balance", DRAINED + " ETH", MID, LW, h=42))
      + fade(.2, book(236, 56, 112, 100, "shared code", ["setLimit()", "pay()"]))
      + up(t_call, chip(10, 10, 160, f"setLimit({LIMIT} ETH)", "#fff", G, code=True) + arrow(90, 40, 90, 48, LW))
      + fade(t_follow, arrow(182, 102, 233, 90, LIME, 4))
      + pop(t_follow + .5, chip(210, 166, 138, "runs on Alice", P, LIME, LIME))
      + pop(t_reads, rect(22, 128, 160, 48, "none", 9, LIME, 3))
      + pop(t_bal, rect(22, 180, 160, 46, "none", 9, LIME, 3))
      + out(t_stores, fade(t_set, txt(102, 167, "limit 0", 13, LW, code=True)))
      + pop(t_stores + .3, txt(102, 167, f"limit {LIMIT} ETH", 14, LIME, code=True, weight=700))
      + up(t_shared, rect(222, 202, 126, 44, P, 8, MUT, 2, True) + txt(285, 220, "contract's own", 12, MUT) + txt(285, 238, f"limit {SHARED}", 13, LW, code=True, weight=600))
      + caption(t_shared + .8, "borrowed code, her storage"))

# ---------- 8 the walk: batch ----------
t_batch, t_self, t_approve, t_swap8, t_much, t_undone, t_ptr, t_fail = (T(8, "batch of calls", 1.5), T(8, "to herself", 4.0), T(8, "approves the shop", 5.0),
                                                                       T(8, "then swaps", 6.2), T(8, "too much", 7.8), T(8, "undone too", 9.3),
                                                                       T(8, "pointer stays", 10.5), T(8, "pointer stays", 11.0) + 1.0)


def step(y, label):
    return rect(64, y, 232, 38, P, 8, LW, 2) + txt(80, y + 24, label, 14, LW, "start", code=True, weight=600)


first_run = (fade(t_approve, step(78, f"approve({TICKETS})")) + pop(t_approve + .5, tick(274, 104))
             + fade(t_swap8, step(128, f"swap({TICKETS})")) + pop(t_swap8 + .5, tick(274, 154))
             + pop(t_swap8 + 1.0, chip(120, 178, 120, TICKETS + " tickets", LIME, G)))
second_run = (step(78, f"approve({APPROVED})") + step(128, f"swap({TOO_MUCH})")
              + pop(t_much + .5, cross(274, 154, fs=22))
              + pop(t_undone, rect(64, 78, 232, 38, "none", 8, CORAL, 3) + cross(274, 104, fs=22)
                    + txt(230, 103, "undone", 13, CORAL, weight=600)))
write("BatchWalk",
      fade(t_self, chip(84, 6, 192, "Alice → Alice", "#fff", G, h=32, fs=14))
      + fade(.4, txt(180, 60, "batch, run by borrowed code", 13, MUT, weight=600))
      + fade(t_batch, rect(64, 78, 232, 38, "none", 8, MID, 2, True) + rect(64, 128, 232, 38, "none", 8, MID, 2, True))
      + out(t_much - .2, first_run)
      + fade(t_much, second_run)
      + fade(.2, chip(44, 214, 272, "pointer 0xef0100 + address", P, MUT, MID, h=34, code=True))
      + pop(t_ptr, chip(44, 214, 272, "pointer 0xef0100 + address", G, LIME, LIME, h=34, code=True))
      + up(T(8, "bundler", 13.0), chip(64, 178, 232, "or carried by a bundler", P, LW, MUT, h=28))
      + pop(t_fail, tick(336, 238))
      + caption(t_fail + .5, "all calls or none, pointer stays", LW))

# ---------- 9 old key ----------
t_limit, t_five, t_never, t_remove, t_two = (T(9, "limits payments", 1.5), T(9, "sends five", 4.5), T(9, "code never runs", 7.0),
                                             T(9, "remove the pointer", 9.5), T(9, "new rules", 11.0))
write("OldKey",
      fade(.2, book(116, 44, 128, 72, "borrowed code", [f"limit {LIMIT} ETH"]))
      + account(14, 138, 108, 70, "Alice")
      + rect(280, 138, 66, 70, P, 14, LW, 3) + txt(313, 178, "Bob", 14, LW, weight=600)
      + fade(.2, slot(24, 164, 88, "", "pointer", MID, LW, h=36))
      + fade(t_limit, arrow(70, 138, 118, 100, LIME, 3))
      + pop(t_limit + .5, txt(52, 112, "pay()", 13, LIME, code=True, weight=600) + txt(52, 130, f"≤ {LIMIT} ETH", 12, MUT))
      + up(t_five, key_card(14, 226, "Alice's key", LIME, G, 118))
      + fade(t_five + .4, arrow(124, 190, 276, 190, CORAL, 5))
      + pop(t_five + 1.0, coin(200, 190, SENT + " ETH", CORAL, INK, 24))
      + pop(t_never, txt(182, 135, "✗ code not run", 13, CORAL, weight=600))
      + up(t_remove, chip(150, 226, 196, "can set pointer to 0x0", P, LW, CORAL, h=30))
      + caption(t_two, "the key is above the rules", CORAL))

# ---------- 10 drain ----------
t_trick, t_code, t_sends, t_pays, t_sweep, t_all, t_none = (T(10, "tricks alice", .8), T(10, "mallorys code", 3.0), T(10, "mallory sends", 4.2),
                                                           T(10, "pays the gas", 5.5), T(10, "sweeps", 6.8), T(10, "ten ether", 8.0),
                                                           T(10, "no transaction", 10.0))
write("Drain",
      account(14, 66, 160, 142)
      + fade(.2, slot(26, 100, 136, "code", "empty", MID, LW))
      + fade(.2, slot(26, 152, 136, "balance", "", MID, LW, h=44))
      + out(t_all, fade(.2, coin(120, 182, DRAINED + " ETH", LW, G, 22)))
      + fade(t_all + .6, txt(118, 188, "0 ETH", 14, CORAL, weight=700))
      + rect(246, 14, 100, 46, CORAL, 10) + txt(296, 43, "Mallory", 15, INK, weight=700)
      + up(t_trick, rect(14, 8, 150, 46, "#fff", 8) + txt(89, 27, "authorization", 13, G, weight=700) + txt(89, 46, "signed by Alice", 12, G))
      + fade(t_code, book(246, 106, 100, 68, "drain code", ["sweep()"], CORAL, CORAL, INK))
      + fade(t_sends, arrow(248, 58, 170, 44, CORAL, 3))
      + pop(t_pays, txt(212, 84, "pays gas", 13, CORAL, weight=600))
      + fade(t_pays + .4, rect(26, 100, 136, 40, CORAL, 7) + txt(94, 125, "→ drain code", 13, INK, code=True, weight=600)
             + arrow(164, 120, 244, 126, CORAL, 4))
      + pop(t_sweep, chip(246, 180, 100, "sweep", CORAL, INK, code=True))
      + move(t_all, -198, 101, fade(t_all, coin(318, 81, DRAINED + " ETH", CORAL, INK, 22)))
      + up(t_none, chip(46, 228, 268, "Alice sent 0 transactions", P, LW, CORAL, h=32))
      + caption(t_none + .6, "the signature was enough", CORAL))

# ---------- 11 the wallet picks ----------
t_full, t_rev, t_not, t_ask, t_want, t_decides, t_keys = (T(11, "full access", 1.2), T(11, "reviewed", 3.8), T(11, "should not ask", 5.6),
                                                          T(11, "asks for an action", 7.5), T(11, "action", 8.0), T(11, "picks the code", 9.8),
                                                          T(11, "limited keys", 12.0))
write("WalletPicks",
      rect(14, 30, 92, 60, "#fff", 10) + txt(60, 57, "app", 14, G, weight=700) + txt(60, 75, "swap shop", 12, G)
      + rect(134, 14, 212, 232, P, 14, LW, 3) + txt(240, 36, "Alice's wallet", 14, LW, weight=600)
      + pop(t_full, chip(146, 46, 188, "borrowed code = full access", P, CORAL, CORAL, h=28, fs=12))
      + fade(t_rev, txt(240, 98, "reviewed contracts", 13, MUT, weight=600) + chip(154, 106, 172, "✓ batch code", LIME, G) + chip(154, 140, 172, "✓ smart account", LIME, G))
      + up(t_not, chip(8, 112, 108, "sign this code?", CORAL, INK, fs=12))
      + pop(t_not + .7, cross(125, 133, fs=22))
      + up(t_ask, chip(14, 170, 106, "please swap", "#fff", G))
      + fade(t_want, arrow(122, 184, 150, 204, LIME, 3))
      + pop(t_decides, chip(154, 196, 172, "wallet picks code", G, LIME, LIME, h=34))
      + up(t_keys, chip(8, 212, 114, "limited keys", P, LW, LIME, h=28, fs=12) + txt(65, 258, "part six", 12, MUT))
      + caption(t_decides + .8, "apps ask for actions, not code", LW, 276))

# ---------- 12 chain zero ----------
t_zero, t_match, t_a, t_b, t_c, t_not12, t_diff = (T(12, "chain zero", 1.0), T(12, "nonce matches", 3.5), T(12, "chains a", 4.8),
                                                   T(12, "both apply", 6.4), T(12, "chain c", 7.6), T(12, "does not", 9.2),
                                                   T(12, "differ between", 11.0))


def chain_box(x, name, count, stroke):
    return (rect(x, 108, 104, 96, P, 12, stroke, 3) + txt(x + 52, 130, "Chain " + name, 14, LW, weight=600)
            + txt(x + 52, 154, "her nonce", 12, MUT) + txt(x + 52, 182, count, 22, LW, head=True))


write("ChainZero",
      up(t_zero, rect(72, 12, 216, 52, "#fff", 10) + txt(180, 33, "authorization", 13, G, weight=700)
         + txt(180, 54, f"chain 0 · nonce {COUNT_A}", 14, G, code=True, weight=700))
      + fade(.3, chain_box(12, "A", COUNT_A, MUT) + chain_box(128, "B", COUNT_B, MUT) + chain_box(244, "C", COUNT_C, MUT))
      + pop(t_match, txt(180, 90, "needs her nonce to match", 13, MUT, weight=600))
      + fade(t_a, arrow(100, 66, 64, 104, LIME, 3)) + fade(t_a + .4, arrow(180, 66, 180, 80, LIME, 3))
      + pop(t_b, rect(12, 108, 104, 96, "none", 12, LIME, 4) + tick(64, 227, fs=26))
      + pop(t_b + .3, rect(128, 108, 104, 96, "none", 12, LIME, 4) + tick(180, 227, fs=26))
      + fade(t_c, arrow(260, 66, 296, 104, CORAL, 3, True))
      + pop(t_not12, rect(244, 108, 104, 96, "none", 12, CORAL, 4, True) + cross(296, 227, fs=26))
      + up(t_diff, chip(24, 240, 312, "same address, different code?", P, LW, CORAL, h=28))
      + caption(t_diff + .6, "zero drops the chain limit", CORAL, 290))

# ---------- 13 setup race ----------
t_name, t_runs, t_app, t_if, t_copies, t_first, t_signer = (
    T(13, "naming a second", 1.5), T(13, "runs nothing", 3.8), T(13, "app sends", 5.0), T(13, "if anyone", 8.0), T(13, "copies", 10.0),
    T(13, "goes first", 11.0), T(13, "becomes the signer", 12.0))
alice_tx = (rect(14, 34, 158, 86, "#fff", 10) + txt(93, 54, "app's pending tx", 12, G, weight=700) + rect(24, 62, 138, 22, LIME, 4)
            + txt(93, 78, "authorization", 12, G, code=True, weight=600) + rect(24, 90, 138, 22, "#eef6dd", 4)
            + txt(93, 106, "setup: app key", 12, G, code=True, weight=600))
mal_tx = (rect(188, 34, 158, 86, "#fff", 10, CORAL, 3) + txt(267, 54, "Mallory's tx", 12, INK, weight=700) + rect(198, 62, 138, 22, LIME, 4)
          + txt(267, 78, "authorization", 12, G, code=True, weight=600) + rect(198, 90, 138, 22, CORAL, 4)
          + txt(267, 106, "setup: Mallory", 12, INK, code=True, weight=600))
write("SetupRace",
      fade(t_app, alice_tx)
      + fade(t_runs, txt(93, 24, "delegating runs no setup", 12, MUT))
      + fade(t_copies, mal_tx) + move(t_copies, -174, 0, fade(t_copies, rect(198, 62, 138, 22, LIME, 4) + txt(267, 78, "authorization", 12, G, code=True, weight=600)))
      + fade(t_name, account(74, 146, 212, 76))
      + out(t_signer, fade(t_if, txt(180, 200, "signer: none", 14, LW, code=True, weight=600)))
      + fade(t_first, arrow(268, 124, 236, 144, CORAL, 4) + txt(322, 140, "goes first", 13, CORAL, weight=600))
      + pop(t_signer + .3, txt(180, 200, "signer: Mallory", 15, CORAL, code=True, weight=700))
      + fade(t_signer + .4, arrow(84, 124, 112, 144, LW, 3, True))
      + pop(t_signer + .7, chip(70, 232, 220, "app's setup: already set", CORAL, INK, h=28))
      + caption(t_signer + 1.0, f"her {TAKEN} ETH are at risk", CORAL, 286))

# ---------- 14 signed setup ----------
t_who, t_signs, t_checks, t_deliver, t_cannot, t_none14 = (T(14, "prove who", 1.0), T(14, "key signs", 2.6), T(14, "code checks", 4.8),
                                                           T(14, "can deliver", 7.4), T(14, "cannot change", 8.6), T(14, "needs no setup", 11.0))
write("SignedSetup",
      fade(.2, rect(196, 14, 150, 208, P, 14, LW, 3) + txt(271, 36, "setup code", 14, LW, weight=600))
      + pop(t_who, chip(206, 48, 130, "who signed?", MID, LW))
      + up(t_signs, rect(14, 30, 150, 72, "#fff", 10) + txt(89, 52, "signer = app key", 13, G, code=True, weight=700)
           + txt(89, 76, "signed by", 12, G) + txt(89, 92, "Alice's account", 12, G, weight=700))
      + fade(t_checks, arrow(166, 66, 203, 66, LIME, 3))
      + pop(t_checks + .5, chip(206, 86, 130, "✓ her key", LIME, G))
      + up(t_deliver, chip(14, 116, 150, "Mallory delivers it", P, LW, MUT, h=30))
      + pop(t_deliver + .8, chip(206, 122, 130, "signer: app key", G, LIME, LIME, fs=12))
      + up(t_cannot, chip(14, 158, 150, "signer = Mallory", CORAL, INK, h=30, code=True))
      + fade(t_cannot + .4, arrow(166, 173, 203, 173, CORAL, 3))
      + pop(t_cannot + .8, chip(206, 158, 130, "✗ not Alice", P, CORAL, CORAL))
      + up(t_none14, chip(24, 236, 312, "or code where her address signs", G, LIME, LIME, h=30))
      + caption(t_none14 + .5, "no setup, nothing to take", LW, 290))

# ---------- 15 old drawers ----------
t_clear, t_first15, t_new15, t_reads15, t_addr15, t_short = (T(15, "does not clear", 1.0), T(15, "first code", 3.0), T(15, "new code", 5.5),
                                                             T(15, "reads the old", 8.0), T(15, "as an address", 9.0), T(15, "named storage", 11.0))
write("OldDrawers",
      account(36, 104, 288, 108, "Alice's storage, slot 0")
      + fade(.2, rect(52, 136, 256, 62, MID, 8))
      + fade(.2, txt(180, 186, f"{int(FACTS['key.limit_wei'])}", 14, LW, code=True, weight=700))
      + swap(t_reads15, txt(180, 159, "her limit, in wei", 12, MUT), txt(180, 159, "new code reads it", 12, MUT))
      + pop(t_clear, chip(96, 218, 168, "value stays", P, LW, MUT, h=26))
      + fade(t_first15, book(14, 10, 128, 66, "first code", ["limit"]) + arrow(70, 80, 84, 134, LIME, 3))
      + fade(t_new15, book(218, 10, 128, 66, "new code", ["trusted"], CORAL, CORAL, INK))
      + fade(t_reads15, arrow(290, 80, 276, 134, CORAL, 4))
      + pop(t_addr15 + .4, rect(52, 136, 256, 62, CORAL, 8) + txt(180, 160, "trusted signer =", 13, INK, weight=600)
            + txt(180, 184, SEEN_SHORT, 15, INK, code=True, weight=700))
      + up(t_short, chip(32, 250, 296, "give each code its own named slots", G, LIME, LIME, h=26, fs=12))
      + caption(t_short + .6, "one drawer, two meanings", CORAL, 293))

# ---------- 16 ask the code ----------
t_part, t_has, t_asks, t_cannot16, t_fails, t_same, t_pick = (T(16, "check for code", 1.0), T(16, "has some", 3.0), T(16, "asks that code", 4.5),
                                                              T(16, "cannot answer", 6.8), T(16, "sign in fails", 7.8),
                                                              T(16, "same key", 9.0), T(16, "borrow code", 10.5))
write("AskTheCode",
      fade(.2, rect(14, 40, 104, 74, "#fff", 10) + txt(66, 68, "app", 14, G, weight=700) + txt(66, 88, "checks", 12, G) + txt(66, 104, "Alice", 12, G))
      + account(236, 40, 110, 74, "Alice")
      + out(t_has, fade(t_part, txt(291, 92, "no code", 13, MUT, code=True)))
      + pop(t_has + .3, chip(246, 74, 90, "has code", LIME, G, h=28))
      + fade(t_asks, arrow(122, 76, 232, 76, LW, 3) + txt(178, 66, "valid?", 13, LW, weight=600))
      + pop(t_cannot16, book(212, 132, 134, 62, "borrowed code", ["no answer"], CORAL, CORAL, INK) + arrow(290, 116, 290, 130, CORAL, 3))
      + pop(t_fails, chip(14, 138, 150, "✗ sign-in fails", CORAL, INK, h=34, fs=14))
      + up(t_same, chip(14, 184, 150, "same key signed", P, LW, MUT, h=28))
      + up(t_pick, rect(212, 204, 134, 52, P, 10, LIME, 3) + txt(279, 225, "code with", 12, LW) + txt(279, 245, "isValidSignature", 12, LIME, code=True, weight=700))
      + pop(t_pick + .8, chip(14, 222, 150, "✓ sign-in works", LIME, G, h=34, fs=14) + arrow(208, 232, 168, 236, LIME, 3))
      + caption(t_pick + 1.2, "code first, then ask it", LW, 286))
