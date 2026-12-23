"""Generate the bc-state-root short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-state-root/figures.py src/components/shorts/figures/bc-state-root
Every hash, balance and count comes from the sims next to this file (imported, or read from their
.out, which scripts/lang/check.py compares with real runs). The trie is simplified (sims/_trie.py).
Animation timings come from the narration's word timings in
public/shorts/bc-state-root/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.append(os.path.join(HERE, "sims"))
from _trie import (ADDR, EMPTY_CODE, H, PATH, VAULT_SLOTS, accounts, prove, record, read, short,  # noqa: E402
                   storage_trie, trie, hashes)

OUT = sys.argv[1]
SLUG = "bc-state-root"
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


def sim(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


# ---------- checked numbers ----------
OLD = accounts()
NEW = accounts(Alice=OLD["Alice"]._replace(balance=4, nonce=1), Bob=OLD["Bob"]._replace(balance=3))
HO, HN = hashes(trie(OLD)), hashes(trie(NEW))
HO = {k: v.hex()[:4] for k, v in HO.items()}
HN = {k: v.hex()[:4] for k, v in HN.items()}
assert f"root: {HO['root']} -> {HN['root']}" in sim("pay")
B6, B9 = "branch-" + PATH["Alice"][0], "branch-" + PATH["Carol"][:2]
D6, D9, DV = PATH["Alice"][0], PATH["Carol"][0], PATH["Vault"][0]
SKIP = PATH["Carol"][1]
DA, DB, DM, DC = PATH["Alice"][1], PATH["Bob"][1], PATH["Mallory"][2], PATH["Carol"][2]
CHANGED = sum(1 for k in HO if HO[k] != HN[k])
assert f"changed: {CHANGED} of {len(HO)}" in sim("pay")
PROOF = prove(trie(OLD), PATH["Alice"])
LEAF_REST = PROOF[2][1:].split(b":", 1)[0]
LIE_HASH = short(H(b"L" + LEAF_REST + b":" + record(OLD["Alice"]._replace(balance=9))))
assert f"edited leaf: {LIE_HASH}" in sim("proof")
FAKE = short(trie(accounts(Alice=OLD["Alice"]._replace(balance=900))).hash())
assert f"fake root: {FAKE}" in sim("proof")
STORE_OLD = short(storage_trie(VAULT_SLOTS).hash())
SLOTS2 = dict(VAULT_SLOTS)
SLOTS2[1] = 4
STORE_NEW = short(storage_trie(SLOTS2).hash())
AFTER_WRITE = hashes(trie(accounts(Vault=OLD["Vault"]._replace(storage_root=storage_trie(SLOTS2).hash()))))
V_NEW, R_NEW = short(AFTER_WRITE["Vault"]), short(AFTER_WRITE["root"])
assert f"storage root: {STORE_OLD} -> {STORE_NEW}" in sim("storage") and f"state root: {HO['root']} -> {R_NEW}" in sim("storage")
m = re.search(r"sixteen-way: (\d+) hashes, (\d+) bytes\ntwo-way: (\d+) hashes, (\d+) bytes", sim("size"))
WIDE, TWO = int(m[1]), int(m[3])
ACCOUNTS = int(re.search(r"accounts: (\d+)", sim("size"))[1])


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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2.5):
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


STYLE = dict(on=(LW, G, None), off=(MID, MUT, None), lit=(LIME, G, None), bad=(CORAL, INK, None), pan=(P, LW, LIME))


def node_rect(x, y, w, h, state):
    fill, ink, stroke = STYLE[state]
    return rect(x, y, w, h, fill, 7, stroke), ink


# ---------- the toy tree, drawn the same way on several cards ----------
VAULT_X, B6_X, B9_X = 40, 146, 286
LEAF_X = dict(Bob=108, Alice=180, Mallory=254, Carol=322)
ROOT_Y, L2_Y, L3_Y = 56, 114, 196


def slot_x(d):
    return 29 + 20 * int(d, 16)


def header(h, state="pan"):
    r, ink = node_rect(80, 6, 200, 32, state)
    return r + txt(94, 27, "state root", 13, MUT if state == "pan" else ink, "start") + txt(266, 28, h, 16, LIME if state == "pan" else ink, "end", True, 600)


def root_row(lit=(D6, D9, DV)):
    out = []
    for i in range(16):
        d = f"{i:x}"
        x = slot_x(d)
        out.append(rect(x - 9, ROOT_Y, 18, 24, LW if d in lit else MID, 3) + txt(x, ROOT_Y + 17, d, 12, G if d in lit else MUT, code=True, weight=600))
    return "".join(out)


def leaf(name, bal, h, state="on", x=None, y=None):
    x = x if x is not None else (VAULT_X if name == "Vault" else LEAF_X[name])
    y = y if y is not None else (L2_Y if name == "Vault" else L3_Y)
    r, ink = node_rect(x - 32, y, 64, 56, state)
    return (r + txt(x, y + 17, name, 13, ink, weight=600) + txt(x, y + 33, f"{bal} ether", 12, ink)
            + txt(x, y + 49, h, 12, ink, code=True, weight=600))


def branch(x, h, digits, state="pan"):
    r, ink = node_rect(x - 40, L2_Y, 80, 52, state)
    main = LIME if state == "pan" else ink
    out = r + txt(x, L2_Y + 18, h, 13, main, code=True, weight=600)
    for k, d in enumerate(digits):
        cx = x - 18 + 36 * k
        out += rect(cx - 12, L2_Y + 25, 24, 22, LW if state == "pan" else P, 4) + txt(cx, L2_Y + 41, d, 13, G if state == "pan" else LW, code=True, weight=600)
    return out


def child_x(bx, k):
    return bx - 18 + 36 * k


def edges(color=MID):
    out = [line(slot_x(DV), ROOT_Y + 24, VAULT_X, L2_Y, color), line(slot_x(D6), ROOT_Y + 24, B6_X, L2_Y, color),
           line(slot_x(D9), ROOT_Y + 24, B9_X, L2_Y, color)]
    for bx, pair in ((B6_X, ("Bob", "Alice")), (B9_X, ("Mallory", "Carol"))):
        for k, n in enumerate(pair):
            out.append(line(child_x(bx, k), L2_Y + 47, LEAF_X[n], L3_Y, color))
    return "".join(out) + line(180, 38, 180, ROOT_Y, color)


def skip_tag(d=None):
    t = rect(296, 86, 56, 20, P, 6, MID) + txt(324, 101, "skips " + SKIP, 12, LW, weight=600)
    return g("fade", d, t) if d is not None else t


assert [DB, DA] == sorted([DB, DA]) and [DM, DC] == sorted([DM, DC])  # cells run left to right
NAMES = ("Vault", "Bob", "Alice", "Mallory", "Carol")


def toy(x, y, lines=("simplified", "toy tree"), anchor="start"):
    """The label every card with this toy's hashes carries."""
    return "".join(txt(x, y + 14 * i, s, 12, MUT, anchor) for i, s in enumerate(lines))

figs = {}

# ---------- 1 cover ----------
body = [g("fade", 0.2, edges())]
for i, n in enumerate(NAMES):
    body.append(g("pop", 0.3 + 0.12 * i, leaf(n, OLD[n].balance, HO[n])))
body.append(g("pop", 1.1, branch(B6_X, HO[B6], (DB, DA))) + g("pop", 1.2, branch(B9_X, HO[B9], (DM, DC))))
body.append(g("fade", 1.0, skip_tag()))
body.append(g("fade", 1.7, root_row()))
body.append(g("pop", 2.2, header(HO["root"], "lit")))
body.append(cap("Every account, one hash.", 2.4))
body.append(toy(8, 18))
figs["Cover"] = "\n".join(body)

# ---------- 2 the puzzle ----------
t_keep, t_ask, t_says, t_check = T(2, "keeps only", 0.8), T(2, "It asks", 3), T(2, "It says", 5.5), T(2, "Can the phone", 7)
body = [g("fade", 0.2, rect(10, 30, 130, 214, P, 20, LW, 3) + rect(56, 38, 38, 6, MID, 3) + txt(75, 20, "Alice's phone", 13, LW, weight=600)),
        g("fade", 0.3, txt(285, 20, "a stranger's node", 13, LW, weight=600) + rect(226, 30, 118, 214, P, 10, MID))]
for k in range(3):
    y = 58 + 34 * k
    body.append(g("up", t_keep + 0.2 * k, rect(22, y, 106, 28, MID, 5) + txt(75, y + 19, "block header", 12, LW)))
body.append(g("fade", t_keep + 0.8, txt(75, 178, "no accounts", 13, CORAL, weight=600)))
for k, n in enumerate(NAMES):
    y = 40 + 40 * k
    body.append(g("fade", 0.4 + 0.08 * k, rect(236, y, 98, 34, MID, 5) + txt(285, y + 22, n, 13, LW)))
body.append(move(t_ask, t_ask + 0.15, -110, 0, pill(140, 190, 84, 26, "balance?", LW, None, G)))
body.append(move(t_says, t_says + 0.15, 110, 0, pill(36, 194, 78, 30, "5 ether", LIME, None, G, 14)))
body.append(g("pop", t_check, txt(184, 110, "?", 56, CORAL, weight=600)))
body.append(cap("Trust it, or check it?", t_check + 0.5, y=280))
figs["AskStranger"] = "\n".join(body)

# ---------- 4 the account record ----------
t_addr, t_bal, t_non, t_code, t_stor, t_all = (T(4, "every account", 0.8), T(4, "the balance", 2.5), T(4, "the nonce", 3.2),
                                               T(4, "code hash", 4.8), T(4, "storage root", 5.8), T(4, "All these", 7.5))
body = [g("fade", t_addr, pill(70, 8, 220, 32, "0x" + ADDR["Alice"].hex()[:8] + "...", LW, None, G, 14, True)),
        g("fade", t_addr + 0.2, line(180, 40, 180, 60, LW) + rect(12, 60, 336, 140, P, 12, MID))]


def drawer(x, y, name, val, d, code=False):
    return g("pop", d, rect(x, y, 156, 56, LW, 8) + txt(x + 78, y + 21, name, 13, G) + txt(x + 78, y + 45, val, 16, G, code=code, weight=600))


body.append(drawer(20, 70, "balance", f"{OLD['Alice'].balance} ether", t_bal))
body.append(drawer(184, 70, "nonce", str(OLD["Alice"].nonce), t_non))
body.append(drawer(20, 136, "code hash", short(EMPTY_CODE) + "...", t_code, True))
body.append(drawer(184, 136, "storage root", "empty", t_stor))
for k, n in enumerate(NAMES):
    x = 12 + 68 * k
    body.append(g("up", t_all + 0.12 * k, rect(x, 214, 64, 34, MID, 6, LW, 1.5) + txt(x + 32, 236, n, 13, LW, weight=600)))
body.append(cap("All the records: the state.", t_all + 0.7, y=280))
figs["AccountRecord"] = "\n".join(body)

# ---------- 5 only a fingerprint ----------
t_not, t_db, t_head, t_root, t_read = (T(5, "not written", 0.8), T(5, "their own", 2.8), T(5, "block header", 4.8),
                                        T(5, "state root", 7), T(5, "cannot read", 8.5))
body = [g("fade", 0.2, txt(84, 18, "a node's database", 13, LW, weight=600) + txt(272, 18, "a block", 13, LW, weight=600)),
        g("fade", 0.3, rect(12, 28, 144, 188, P, 14, MID))]
for k, n in enumerate(NAMES):
    y = 38 + 34 * k
    body.append(g("up", t_db + 0.1 * k - 0.6, rect(22, y, 124, 28, MID, 5) + txt(30, y + 19, n, 12, LW, "start") + txt(138, y + 19, f"{OLD[n].balance} ether", 12, LW, "end")))
body.append(g("fade", 0.4, rect(196, 28, 152, 188, P, 10, LW)))
body.append(g("fade", t_not, rect(206, 122, 132, 84, MID, 6) + txt(272, 150, "transactions", 13, LW) + txt(272, 178, "no account", 13, CORAL, weight=600)
              + txt(272, 196, "balances", 13, CORAL, weight=600)))
body.append(g("fade", t_head, rect(206, 36, 132, 78, MID, 6, LW, 1.5) + txt(272, 56, "header", 13, LW, weight=600) + txt(272, 74, "parent hash, ...", 12, MUT)))
body.append(move(t_root, t_root + 0.15, -130, 44, pill(214, 82, 116, 26, "root " + HO["root"], LIME, None, G, 14, True)))
body.append(g("fade", t_read, rect(12, 228, 336, 30, P, 8, CORAL) + txt(180, 248, HO["root"] + "  \u2192  Alice's balance?  \u2717", 13, CORAL, code=True, weight=600)))
body.append(cap("A fingerprint, not the data.", t_read + 0.8, y=284))
body.append(toy(180, 18, ("toy tree",), "middle"))
figs["OnlyFingerprint"] = "\n".join(body)

# ---------- 6 the address picks the path ----------
t_tree, t_hash, t_digit, t_door, t_spread, t_deep = (T(6, "Merkle Patricia", 1), T(6, "hashes the address", 3), T(6, "each hex digit", 4.8),
                                                    T(6, "sixteen doors", 6), T(6, "spreads accounts", 8.5), T(6, "very deep", 10))
pa = PATH["Alice"]
body = [g("fade", 0.2, pill(8, 8, 116, 30, "0x" + ADDR["Alice"].hex()[:6] + "...", LW, None, G, 13, True) + txt(66, 54, "Alice's address", 12, MUT)),
        g("fade", t_hash, drawn("M130 23 H184 m-8 -6 l8 6 l-8 6", t_hash, LW) + txt(157, 15, "Keccak", 12, MUT))]
for k in range(5):
    x = 194 + 29 * k
    body.append(g("pop", t_hash + 0.4 + 0.1 * k, rect(x, 8, 26, 30, P, 5, LIME) + txt(x + 13, 29, pa[k], 15, LW, code=True, weight=600)))
body.append(g("fade", t_hash + 0.9, txt(351, 54, "... 64 hex digits", 12, MUT, "end")))


def doors(y, on, d, lit_at):
    cells = "".join(rect(slot_x(f"{i:x}") - 9, y, 18, 26, MID, 3) + txt(slot_x(f"{i:x}"), y + 18, f"{i:x}", 12, MUT, code=True) for i in range(16))
    x = slot_x(on)
    return g("fade", d, cells) + g("pop", lit_at, rect(x - 10, y - 2, 20, 30, LIME, 4) + txt(x, y + 18, on, 13, G, code=True, weight=600))


body.append(g("fade", t_digit, txt(20, 140, "first digit", 12, MUT, "start")))
body.append(doors(96, pa[0], t_digit, t_door))
body.append(g("fade", t_door + 0.7, txt(20, 210, "second digit", 12, MUT, "start") + line(slot_x(pa[0]), 124, slot_x(pa[1]), 164, LIME)))
body.append(doors(166, pa[1], t_door + 0.7, t_door + 1.2))
body.append(g("fade", t_door + 1.6, line(slot_x(pa[1]), 194, 300, 206, LIME)))
body.append(g("up", t_door + 1.8, leaf("Alice", OLD["Alice"].balance, HO["Alice"], "lit", 300, 206)))
# the other accounts, each above the door of its own first digit
assert PATH["Bob"][0] == pa[0] and PATH["Carol"][0] == PATH["Mallory"][0]
body.append(g("drop", t_spread, g("fade", t_spread, txt(slot_x(DV), 86, "Vault", 12, LIME, weight=600))))
body.append(g("drop", t_spread + 0.2, g("fade", t_spread + 0.2, txt(slot_x(D6), 86, "Bob", 12, LIME, weight=600))))
body.append(g("drop", t_spread + 0.4, g("fade", t_spread + 0.4, txt(slot_x(D9) - 8, 86, "Carol, Mallory", 12, LIME, "start", weight=600))))
body.append(cap("The hash of the address is the path.", t_deep, y=286, fs=14))
body.append(toy(10, 248, ("simplified", "toy tree")))
figs["AddressPath"] = "\n".join(body)

# ---------- 7 skip shared stretches ----------
t_64, t_level, t_only, t_skip, t_here = (T(7, "sixty-four", 0.6), T(7, "One level", 2.5), T(7, "branches only", 4.5),
                                         T(7, "skips the shared", 6.5), T(7, "Here Carol", 8.5))
pc, pm = PATH["Carol"], PATH["Mallory"]


def digit_cells(y, name, p, d):
    out = txt(12, y + 17, name, 13, LW, "start", weight=600)
    for k in range(6):
        x = 82 + 30 * k
        same = k < 2
        out += rect(x, y, 27, 24, LIME if same else P, 4, None if same else LIME, 1.5) + txt(x + 13.5, y + 17, p[k], 14, G if same else LW, code=True, weight=600)
    return g("fade", d, out + txt(270, y + 17, "... 64", 12, MUT, "start"))


assert pc[:2] == pm[:2] and pc[2] != pm[2]
body = [digit_cells(10, "Carol", pc, t_64), digit_cells(40, "Mallory", pm, t_64 + 0.2)]


def mini(x, y, s, state="pan", w=54):
    r, ink = node_rect(x - w / 2, y, w, 30, state)
    return r + txt(x, y + 20, s, 14, LIME if state == "pan" else ink, code=True, weight=600)


# left: a node per digit
body.append(g("fade", t_level, txt(90, 92, "a node per digit", 13, MUT)))
chain = [(pc[0], 100), (pc[1], 148), (DM + " | " + DC, 196)]
for k, (s, y) in enumerate(chain):
    body.append(g("pop", t_level + 0.3 * k, mini(90, y, s)))
    if k:
        body.append(g("fade", t_level + 0.3 * k, line(90, y - 18, 90, y, MID)))
body.append(g("pop", t_only, rect(61, 146, 58, 34, "none", 8, CORAL, 3) + txt(36, 168, "1 way", 12, CORAL, weight=600)))
# right: the shared digit is skipped
body.append(g("fade", t_skip, txt(262, 92, "branch only on a split", 13, LIME, weight=600)))
body.append(g("pop", t_skip + 0.2, mini(262, 100, pc[0])))
body.append(g("fade", t_skip + 0.5, line(262, 130, 262, 196, MID)))
body.append(move(t_skip + 0.7, t_skip + 0.9, -172, 0, mini(262, 196, DM + " | " + DC)))
body.append(g("fade", t_skip + 1.4, rect(274, 150, 70, 24, P, 6, LIME) + txt(309, 167, "skips " + pc[1], 13, LIME, weight=600)))
body.append(g("up", t_here, pill(196, 236, 66, 26, "Mallory", LW, None, G) + pill(270, 236, 66, 26, "Carol", LW, None, G)
              + line(250, 226, 229, 236, LW) + line(274, 226, 303, 236, LW)))
body.append(cap("Only the splits get a node.", t_here + 0.8, y=290))
figs["SkipShared"] = "\n".join(body)

# ---------- 8 hashes climb ----------
t_name, t_parent, t_top, t_same = T(8, "named by", 0.8), T(8, "A parent", 3), T(8, "top hash", 6), T(8, "same accounts", 8)


def plain_leaf(n):
    x = VAULT_X if n == "Vault" else LEAF_X[n]
    y = L2_Y if n == "Vault" else L3_Y
    return rect(x - 32, y, 64, 56, LW, 7) + txt(x, y + 17, n, 13, G, weight=600) + txt(x, y + 33, f"{OLD[n].balance} ether", 12, G)


body = [g("fade", 0.2, edges()), g("fade", 0.3, root_row()), g("fade", 0.4, skip_tag())]
for n in NAMES:
    body.append(g("fade", 0.2, plain_leaf(n)))
for k, n in enumerate(NAMES):
    y = L2_Y if n == "Vault" else L3_Y
    x = VAULT_X if n == "Vault" else LEAF_X[n]
    body.append(g("pop", t_name + 0.15 * k, txt(x, y + 49, HO[n], 13, G, code=True, weight=600)))


def empty_branch(x, digits):
    out = rect(x - 40, L2_Y, 80, 52, P, 7, MID)
    for k, d in enumerate(digits):
        cx = child_x(x, k)
        out += rect(cx - 12, L2_Y + 25, 24, 22, MID, 4) + txt(cx, L2_Y + 41, d, 13, MUT, code=True)
    return out


body.append(g("fade", 0.3, empty_branch(B6_X, (DB, DA)) + empty_branch(B9_X, (DM, DC))))
body.append(g("pop", t_parent + 0.8, branch(B6_X, HO[B6], (DB, DA))))
body.append(g("pop", t_parent + 1.1, branch(B9_X, HO[B9], (DM, DC))))
body.append(g("fade", 0.3, rect(80, 6, 200, 32, P, 7, MID) + txt(94, 27, "state root", 13, MUT, "start")))
body.append(g("pop", t_top, header(HO["root"], "lit")))
body.append(cap("Same accounts, same root.", t_same, y=284))
body.append(toy(8, 18))
figs["HashesClimb"] = "\n".join(body)

# ---------- 9 and 10: Alice pays Bob ----------
t_drop, t_nonce, t_rise, t_new = T(9, "drops from", 0.8), T(9, "nonce ticks", 3), T(9, "rises from", 4.5), T(9, "new hashes", 7)
body = [edges(), root_row(), skip_tag(), header(HO["root"]), branch(B6_X, HO[B6], (DB, DA)), branch(B9_X, HO[B9], (DM, DC))]
for n in ("Vault", "Mallory", "Carol"):
    body.append(leaf(n, OLD[n].balance, HO[n]))
for n, t in (("Alice", t_drop), ("Bob", t_rise)):
    x = LEAF_X[n]
    body.append(rect(x - 32, L3_Y, 64, 56, LW, 7) + txt(x, L3_Y + 17, n, 13, G, weight=600))
    body.append(during(0.1, t, txt(x, L3_Y + 33, f"{OLD[n].balance} ether", 12, G)))
    body.append(g("fade", t + 0.4, txt(x, L3_Y + 33, f"{NEW[n].balance} ether", 13, G, weight=600)))
    body.append(during(0.1, t_new, txt(x, L3_Y + 49, HO[n], 12, G, code=True, weight=600)))
    body.append(g("fade", t_new + 0.4, rect(x - 32, L3_Y, 64, 56, "none", 7, LIME, 4) + txt(x, L3_Y + 49, HN[n], 13, G, code=True, weight=600)))
body.append(g("pop", t_nonce, pill(128, 258, 104, 24, "nonce 0 \u2192 1", P, LIME, LW, 13)))
body.append(move(t_drop, t_drop + 0.5, LEAF_X["Alice"] - LEAF_X["Bob"], 0, pill(LEAF_X["Bob"] - 16, 170, 32, 20, "1 \u039e", LIME, None, G, 12)))
body.append(toy(8, 18))
figs["AlicePays"] = "\n".join(body)

t_br, t_root, t_four, t_kept = T(10, "The branch", 0.8), T(10, "Then the root", 3), T(10, "Four of", 4.5), T(10, "kept theirs", 7)
body = [edges(), root_row(), skip_tag()]
for n in ("Vault", "Mallory", "Carol"):
    body.append(leaf(n, OLD[n].balance, HO[n]))
body.append(branch(B9_X, HO[B9], (DM, DC)))
for n in ("Alice", "Bob"):
    body.append(leaf(n, NEW[n].balance, HN[n], "lit"))
body.append(during(0.1, t_br, branch(B6_X, HO[B6], (DB, DA))))
body.append(g("pop", t_br + 0.4, branch(B6_X, HN[B6], (DB, DA), "lit")))
body.append(g("fade", t_br, "".join(line(child_x(B6_X, k), L2_Y + 47, LEAF_X[n], L3_Y, LIME, 4) for k, n in enumerate(("Bob", "Alice")))))
body.append(rect(80, 6, 200, 32, P, 7, LIME) + txt(94, 27, "state root", 13, MUT, "start"))
body.append(during(0.1, t_root, txt(266, 28, HO["root"], 16, LIME, "end", True, 600)))
body.append(g("fade", t_root + 0.4, header(HN["root"], "lit")))
body.append(g("fade", t_root, line(slot_x(D6), ROOT_Y + 24, B6_X, L2_Y, LIME, 4) + line(180, 38, 180, ROOT_Y, LIME, 4)))
body.append(g("pop", t_four, pill(8, 258, 160, 28, f"{CHANGED} of {len(HO)} nodes new", P, LIME, LW, 14)))
kept = leaf("Vault", OLD["Vault"].balance, HO["Vault"], "off")
kept += "".join(leaf(n, OLD[n].balance, HO[n], "off") for n in ("Mallory", "Carol"))
kept += rect(B9_X - 40, L2_Y, 80, 52, MID, 7) + txt(B9_X, L2_Y + 31, HO[B9], 13, MUT, code=True, weight=600)
body.append(g("fade", t_kept, kept))
body.append(g("fade", t_kept + 0.3, txt(346, 277, "grey: untouched", 13, LW, "end", weight=600)))
body.append(toy(8, 18))
figs["OnlyPath"] = "\n".join(body)

# ---------- 11 the old root ----------
t_never, t_fresh, t_reuse, t_old, t_full, t_arch = (T(11, "never edited", 0.8), T(11, "fresh nodes", 3), T(11, "reuses", 5),
                                                   T(11, "old root", 6.5), T(11, "Full nodes", 9), T(11, "Archive nodes", 11))


def root_box(x, label, h, state):
    r, ink = node_rect(x - 58, 30, 116, 44, state)
    return txt(x, 20, label, 13, LW, weight=600) + r + txt(x, 58, "root " + h, 14, LIME if state == "pan" else ink, code=True, weight=600)


def small(x, y, l1, l2, state):
    r, ink = node_rect(x - 42, y, 84, 48, state)
    return r + txt(x, y + 20, l1, 12, ink, weight=600) + txt(x, y + 38, l2, 12, ink)


body = [g("fade", 0.2, root_box(64, "old block", HO["root"], "pan"))]
body.append(g("fade", 0.3, line(64, 74, 48, 130, LW) + line(64, 74, 138, 168, MID) + line(64, 74, 224, 168, MID)))
body.append(g("fade", 0.3, small(48, 130, f"Alice {OLD['Alice'].balance}", f"Bob {OLD['Bob'].balance}", "on")))
body.append(g("fade", 0.4, small(138, 168, "Vault", HO["Vault"], "off") + small(224, 168, "Carol and", "Mallory", "off")))
body.append(g("pop", t_fresh, root_box(296, "new block", HN["root"], "lit")))
body.append(g("pop", t_fresh + 0.5, small(312, 130, f"Alice {NEW['Alice'].balance}", f"Bob {NEW['Bob'].balance}", "lit")))
body.append(g("fade", t_fresh + 0.5, line(296, 74, 312, 130, LIME, 3)))
body.append(drawn("M296 74 L138 168", t_reuse, LIME, 3) + drawn("M296 74 L224 168", t_reuse + 0.3, LIME, 3))
body.append(g("pop", t_reuse + 0.8, rect(96, 164, 170, 56, "none", 9, LIME, 2.5) + txt(181, 238, "shared by both", 13, LIME, weight=600)))
body.append(g("pop", t_old, rect(2, 24, 124, 56, "none", 10, LW, 3) + rect(2, 126, 92, 56, "none", 9, LW, 3)))
body.append(g("fade", t_full, pill(8, 254, 164, 30, "full node: recent", P, MID, LW, 13)))
body.append(g("fade", t_arch, pill(188, 254, 164, 30, "archive node: all", P, LIME, LW, 13)))
body.append(toy(180, 18, anchor="middle"))
figs["OldRoot"] = "\n".join(body)

# ---------- 12 a contract's own tree ----------
t_slot, t_second, t_inacc, t_write, t_sroot, t_acct, t_state = (
    T(12, "numbered slots", 0.8), T(12, "second tree", 2.5), T(12, "storage root inside", 4), T(12, "Write one slot", 6),
    T(12, "storage root changes", 7.5), T(12, "account changes", 9), T(12, "state root", 10.5))
body = []
for k in range(3):
    x = 74 + 106 * k
    body.append(g("up", t_slot + 0.15 * k, rect(x - 46, 228, 92, 44, LW, 7) + txt(x, 246, f"slot {k}", 12, G)))
    if k == 1:
        body.append(during(t_slot + 0.3, t_write, txt(x, 265, str(VAULT_SLOTS[k]), 16, G, code=True, weight=600)))
        body.append(g("fade", t_write + 0.4, rect(x - 46, 228, 92, 44, "none", 7, LIME, 4) + txt(x, 265, str(SLOTS2[k]), 17, G, code=True, weight=600)))
    else:
        body.append(g("fade", t_slot + 0.3, txt(x, 265, str(VAULT_SLOTS[k]), 16, G, code=True, weight=600)))
    body.append(g("fade", t_second, line(x, 228, 180, 200, MID)))


def level(y, label, old, new, t_on, t_change, w=240):
    box_ = g("fade", t_on, rect(180 - w / 2, y, w, 40, P, 8, LIME) + txt(180 - w / 2 + 12, y + 26, label, 13, LW, "start", weight=600))
    xr = 180 + w / 2 - 12
    return (box_ + during(t_on, t_change, txt(xr, y + 26, old, 15, LIME, "end", True, 600))
            + g("fade", t_change + 0.4, rect(180 - w / 2, y, w, 40, "none", 8, LIME, 4) + txt(xr, y + 26, new, 15, LIME, "end", True, 600)))


body.append(level(160, "storage root", STORE_OLD, STORE_NEW, t_second, t_sroot, 200))
body.append(g("fade", t_inacc, line(180, 130, 180, 160, LW)))
body.append(level(90, "Vault account", HO["Vault"], V_NEW, t_inacc, t_acct, 230))
body.append(g("fade", t_inacc, line(180, 50, 180, 90, LW)))
body.append(level(10, "state root", HO["root"], R_NEW, 0.2, t_state, 260))
body.append(g("fade", t_inacc + 0.3, txt(192, 74, "through the state tree", 12, MUT, "start")))
body.append(toy(8, 68))
figs["ContractTree"] = "\n".join(body)

# ---------- 13 and 14: the proof ----------
NY = (66, 144, 222)


def proof_header():
    return rect(30, 6, 300, 30, LIME, 8) + txt(44, 26, "header state root", 13, G, "start", weight=600) + txt(316, 27, HO["root"], 16, G, "end", True, 600)


def pnode(y, title):
    return rect(30, y, 300, 48, P, 8, LW) + txt(42, y + 17, title, 12, MUT, "start")


def entry(x, y, d, h, on=False, color=LIME):
    fill, ink = (color, G if color == LIME else INK) if on else (MID, LW)
    return rect(x, y, 80, 22, fill, 5) + txt(x + 40, y + 16, f"{d}: {h}", 13, ink, code=True, weight=600)


def node1(on):
    return (pnode(NY[0], "node 1, the top") + "".join(entry(42 + 94 * k, NY[0] + 22, d, h, on and d == D6)
            for k, (d, h) in enumerate(((DV, HO["Vault"]), (D6, HO[B6]), (D9, HO[B9])))))


def node2(on, color=LIME):
    return pnode(NY[1], "node 2, a branch") + entry(42, NY[1] + 22, DB, HO["Bob"]) + entry(136, NY[1] + 22, DA, HO["Alice"], on, color)


def node3(bal, color=LW):
    return (pnode(NY[2], "node 3, Alice's leaf") + txt(42, NY[2] + 39, f"nonce {OLD['Alice'].nonce}", 13, LW, "start")
            + txt(150, NY[2] + 39, f"balance {bal} ether", 15, color, "start", weight=600))


def check(y, s, d, color=LIME, mark="\u2713"):
    return g("pop", d, rect(120, y, 210, 22, G, 11, color, 2.5) + txt(225, y + 16, f"hash of it = {s} {mark}", 13, color, weight=600))


t_three, t_merkle, t_top, t_names, t_leaf, t_five = (T(13, "three nodes", 0.8), T(13, "Merkle proof", 3), T(13, "hashes the top", 5),
                                                     T(13, "names the next", 7.5), T(13, "names Alice's leaf", 9), T(13, "says five", 11))
body = [g("fade", 0.2, proof_header())]
for k, n in enumerate((node1(False), node2(False), node3("?", MUT))):
    body.append(g("slide2", t_three + 0.3 * k, g("fade", t_three + 0.3 * k, n)))
body.append(g("fade", t_merkle, txt(330, 288, "a Merkle proof, part 3", 13, MUT, "end")))
body.append(check(40, HO["root"], t_top))
body.append(g("pop", t_names, node1(True)) + check(NY[1] - 26, HO[B6], t_names + 0.5))
body.append(g("pop", t_leaf, node2(True)) + check(NY[2] - 26, HO["Alice"], t_leaf + 0.5))
body.append(g("fade", t_five, node3(OLD["Alice"].balance, LIME)))
body.append(toy(34, 55, ("simplified toy",)))
figs["ProofWalk"] = "\n".join(body)

t_edit, t_hash, t_above, t_fail = T(14, "nine ether", 0.8), T(14, "hash changes", 3), T(14, "still names", 4.5), T(14, "check fails", 6.5)
body = [proof_header(), node1(True), check(40, HO["root"], 0.1), check(NY[1] - 26, HO[B6], 0.1)]
body.append(during(0.1, t_above, node2(True)))
body.append(g("fade", t_above + 0.3, node2(True, CORAL)))
body.append(node3(OLD["Alice"].balance, LIME).replace(f"balance {OLD['Alice'].balance} ether", ""))
body.append(during(0.1, t_edit, txt(150, NY[2] + 39, f"balance {OLD['Alice'].balance} ether", 15, LIME, "start", weight=600)))
body.append(g("fade", t_edit + 0.35, g("shake", t_edit + 0.35, rect(30, NY[2], 300, 48, "none", 8, CORAL, 3)
              + txt(150, NY[2] + 39, "balance 9 ether", 15, CORAL, "start", weight=600))))
body.append(during(0.1, t_hash, check(NY[2] - 26, HO["Alice"], 0.1)))
body.append(check(NY[2] - 26, LIE_HASH, t_hash + 0.35, CORAL, "\u2717"))
body.append(cap(f"{HO['Alice']} expected, {LIE_HASH} received.", t_fail, y=290, color=CORAL))
body.append(toy(34, 55, ("simplified toy",)))
figs["BrokenProof"] = "\n".join(body)

# ---------- 15 a fake state ----------
t_fake, t_fits, t_takes, t_never = T(15, "fake state", 0.8), T(15, "fits its own", 3), T(15, "takes the root", 5.5), T(15, "never from", 8)


def column(x, title, color):
    return rect(x, 26, 160, 196, P, 12, color) + txt(x + 80, 16, title, 13, color, weight=600)


body = [g("fade", t_fake, column(10, "Mallory's version", CORAL)),
        g("up", t_fake + 0.3, leaf("Alice", 900, "", "bad", 90, 38)),
        g("fade", t_fits, line(90, 94, 90, 112, CORAL) + pill(30, 112, 120, 30, "proof \u2713", MID, None, LW, 14)
          + line(90, 142, 90, 160, CORAL) + pill(30, 160, 120, 34, "root " + FAKE, CORAL, None, INK, 15, True)
          + txt(90, 213, "fits perfectly", 13, LW)),
        g("fade", t_takes, column(190, "the chain's header", LIME)),
        g("pop", t_takes + 0.3, pill(210, 160, 120, 34, "root " + HO["root"], LIME, None, G, 15, True)),
        g("fade", t_takes + 0.3, txt(270, 90, "a block the", 13, LW) + txt(270, 108, "network", 13, LW) + txt(270, 126, "agreed on", 13, LW)),
        g("pop", t_never, rect(160, 165, 40, 24, G, 8, CORAL, 2.5) + txt(180, 183, "\u2260", 18, CORAL, weight=600)),
        g("fade", t_never + 0.4, rect(10, 236, 340, 30, P, 8, CORAL) + txt(180, 256, "\u2717 rejected: roots differ", 14, CORAL, weight=600)),
        cap("Root from the chain, proof from anyone.", t_never + 1.2, y=290, fs=14)]
body.append(toy(270, 214, ("simplified toy",), "middle"))
figs["FakeState"] = "\n".join(body)

# ---------- 16 smaller proofs ----------
t_wide, t_toy, t_w, t_two, t_prop, t_verkle = (T(16, "sixteen way", 0.8), T(16, "toy run", 3), T(16, "fifty-six", 5),
                                               T(16, "against sixteen", 6.5), T(16, "proposed", 9), T(16, "Verkle", 12))
body = [g("fade", t_wide, txt(10, 22, "sixteen-way node", 13, LW, "start", weight=600)
          + "".join(rect(10 + 21.5 * i, 30, 19, 22, LIME if i == 6 else LW, 3) for i in range(16))
          + txt(346, 22, "up to 15 neighbours", 12, MUT, "end")),
        g("fade", t_toy, txt(180, 74, f"one proof, {ACCOUNTS:,} toy accounts", 13, MUT))]
for i in range(WIDE):
    x, y = 17 + 16.2 * (i % 14), 92 + 16 * (i // 14)
    body.append(g("pop", t_toy + 0.02 * i + 0.3, f'<circle cx="{x:g}" cy="{y}" r="6" fill="{CORAL}"/>'))
body.append(g("fade", t_w, txt(346, 120, f"{WIDE}", 30, CORAL, "end", weight=600) + txt(346, 140, "hashes", 13, CORAL, "end")))
for i in range(TWO):
    x = 17 + 16.2 * i
    body.append(g("pop", t_two + 0.04 * i, f'<circle cx="{x:g}" cy="176" r="6" fill="{LIME}"/>'))
body.append(g("fade", t_two + 0.5, txt(346, 182, f"{TWO}", 30, LIME, "end", weight=600) + txt(290, 200, "two-way nodes", 12, LIME, "end")))
body.append(g("up", t_prop, rect(10, 214, 340, 34, P, 8, LIME) + txt(180, 236, "binary tree: draft, not scheduled", 14, LW, weight=600)))
body.append(g("fade", t_verkle, rect(10, 256, 340, 30, P, 8, MID) + txt(180, 276, "Verkle plan: set aside", 14, MUT, weight=600)))
figs["SlimProofs"] = "\n".join(body)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
