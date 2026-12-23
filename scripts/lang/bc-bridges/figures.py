"""Generate the bc-bridges short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-bridges/figures.py src/components/shorts/figures/bc-bridges
Every amount and hash comes from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-bridges/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-bridges"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


def pairs(s):
    w = s.split()
    return {w[i]: int(w[i + 1]) for i in range(0, len(w), 2)}


LEDGER, COMM, REPLAY, REORG, LIGHT, SWAP = [read(n + ".out") for n in ("ledger", "committee", "replay", "reorg", "lightclient", "swap")]
STEP = {tag: (int(v), int(s), pairs(h)) for tag, v, s, h in find(LEDGER, r"(\w+) vault (\d+) supply (\d+) held (.+)")}
ALICE_LOCK = STEP["alice_locks"][0]
CAROL_LOCK = STEP["carol_locks"][0] - ALICE_LOCK
TOTAL = STEP["carol_locks"][0]
PAY = STEP["alice_pays_bob"][2]["Bob"]
LEFT = STEP["bob_burns"][0]
assert (ALICE_LOCK, CAROL_LOCK, TOTAL, PAY, LEFT) == (5, 3, 8, 2, 6)
assert STEP["bob_burns"][2] == dict(Alice=3, Carol=3)

SIGNERS, NEED = [int(x) for x in find(COMM, r"signers (\d+) need (\d+)")[0]]
FORGED = int(find(COMM, r"forged mint (\d+) vault \d+ supply \d+")[0][0])
AFTER_FORGE = int(find(COMM, r"forged mint \d+ vault \d+ supply (\d+)")[0][0])
STOLEN, VAULT_END, SUPPLY_END = [int(x) for x in find(COMM, r"mallory_burns (\d+) vault (\d+) supply (\d+)")[0]]
UNPAID = {w: int(n) for w, n in find(COMM, r"unpaid (\w+) (\d+)")}
assert (SIGNERS, NEED, FORGED, AFTER_FORGE, STOLEN, VAULT_END) == (5, 3, 100, 106, 6, 0) and UNPAID == dict(Alice=3, Carol=3)

CARELESS = [int(x) for x in find(REPLAY, r"careless first minted second minted vault (\d+) supply (\d+)")[0]]
CAREFUL = [int(x) for x in find(REPLAY, r"careful first minted second refused vault (\d+) supply (\d+)")[0]]
assert CARELESS == [5, 10] and CAREFUL == [5, 5]
E_LOCKED, E_KEPT, E_WRAP = [int(x) for x in find(REORG, r"early locked (\d+) mallory_keeps (\d+) wrapped (\d+)")[0]]
assert (E_LOCKED, E_KEPT, E_WRAP) == (0, 5, 5)
assert find(REORG, r"after_final locked 0 mallory_keeps 5 wrapped (\d+)")[0][0] == "0"

RECORD = find(LIGHT, r"record (.+)")[0][0]
LEAF, SIB1, NODE, SIB2, ROOTH = find(LIGHT, r"leaf (\w+) sibling1 (\w+) node (\w+) sibling2 (\w+) root (\w+)")[0]
assert find(LIGHT, r"header_root (\w+)")[0][0] == ROOTH and RECORD == "1 lock Alice 5"
SIGNED = int(find(LIGHT, r"signed (\d+)")[0][0])
TAMPERED = find(LIGHT, r"tampered_record (.+)")[0][0]
LOCK_LABEL, BAD_LABEL = RECORD.split(" ", 1)[1], TAMPERED.split(" ", 1)[1]
BLEAF, BNODE, BROOT = find(LIGHT, r"tampered leaf (\w+) node (\w+) root (\w+)")[0]
N_VAL = int(find(LIGHT, r"validators (\d+)")[0][0])
S_PAY, S_GET, S_FEE, S_LOCK = find(SWAP, r"alice_pays (\d+) alice_gets (\d+) fee (\d+) lock (\w+)")[0]
S_STOCK = int(find(SWAP, r"carol_far_stock (\d+)")[0][0])
S_ASK = int(find(SWAP, r"request (\d+) refused")[0][0])
assert (N_VAL, int(S_PAY), int(S_GET), S_STOCK, S_ASK) == (4, 5, 4, 6, 7)


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 3"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls=None):
    w = f' font-weight="{weight}"' if weight else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def code(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600, "code")


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def real(x, y, r=13, who=""):
    """A real ether coin, locked or free: solid lime."""
    return circle(x, y, r, LIME) + bold(x, y + 5, who or "Ξ", 14, G)


def wrap(x, y, r=13, who="w", color=LIME):
    """A wrapped copy: hollow with a dashed rim."""
    return circle(x, y, r, P, color, 2, True) + bold(x, y + 5, who, 13, color if color != LIME else LW)


def panel(x, y, w, h, title, color=MID):
    return rect(x, y, w, h, P, 12, color) + bold(x + w / 2, y + 20, title, 13, MUT)


def envelope(x, y, w, label, fill=LW, ink=G, h=30, fs=13):
    return (rect(x, y, w, h, fill, 6) + line(f"M{x + 3:g} {y + 3:g} L{x + 14:g} {y + 13:g} L{x + 25:g} {y + 3:g}", ink, 2)
            + bold(x + (w + 24) / 2, y + h / 2 + 5, label, fs, ink))


def lockicon(x, y, color=LIME):
    return (line(f"M{x - 6:g} {y:g} v-5 a6 6 0 0 1 12 0 v5", color, 3) + rect(x - 9, y, 18, 14, color, 3))


def person(x, y, name, color=LW):
    return circle(x, y, 10, color) + rect(x - 13, y + 12, 26, 14, color, 7) + bold(x, y + 44, name, 13, color)


def write(name, parts):
    fn = "".join(w.capitalize() for w in name.split("-")) + ".astro"
    body = "\n".join(parts) + "\n"
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, fn), "w").write(body)


os.makedirs(OUT, exist_ok=True)


def grid(i, x0, y0, step=32, cols=4):
    return x0 + (i % cols) * step, y0 + (i // cols) * step


# ---------- cover (static picture must read well) ----------
p = [panel(8, 56, 150, 170, "home chain"), panel(202, 56, 150, 170, "far chain")]
p.append(rect(30, 92, 106, 104, MID, 14, LW, 3) + lockicon(83, 100))
for i in range(ALICE_LOCK):
    x, y = [(54, 138), (83, 138), (112, 138), (68, 170), (98, 170)][i]
    p.append(g("pop", 0.3 + i * 0.1, real(x, y)))
for i in range(E_WRAP):
    x, y = [(248, 122), (277, 122), (306, 122), (262, 158), (292, 158)][i]
    p.append(g("pop", 1.2 + i * 0.1, wrap(x, y)))
p.append(drawn("M110 62 C140 14 220 14 250 62 m-13 -5 l13 5 l1 -14", 0.8, LIME, 3))
p.append(bold(83, 216, "locked", 13, LIME) + bold(277, 216, "minted copy", 13, LIME))
p.append(cap("A bridge between two ledgers", 1.9, 262))
write("cover", p)

# ---------- card 2: wrong chain ----------
t_bob = T(2, "Bob sells", 1.4)
t_books = T(2, "each chain keeps", 3.6)
t_move = T(2, "cannot move", 6.6)
p = [panel(8, 14, 156, 190, "Alice's chain"), panel(196, 14, 156, 190, "Bob's chain")]
p.append(line("M180 14 V240", CORAL, 3, True))
p.append(person(44, 56, "Alice"))
for i in range(ALICE_LOCK):
    p.append(g("pop", 0.3 + i * 0.1, real(78 + (i % 3) * 30, 56 + (i // 3) * 30, 12)))
p.append(g("fade", t_bob, person(232, 56, "Bob", LIME) + rect(276, 46, 52, 52, MID, 10, LW) + bold(302, 80, "item", 14, LW)))
for x, lines in ((20, (f"Alice {ALICE_LOCK}", "Bob 0")), (208, ("Alice 0", "Bob 0"))):
    p.append(g("up", t_books, rect(x, 118, 132, 70, G, 8, MUT, 1) + txt(x + 66, 136, "its own books", 12) +
               code(x + 66, 158, lines[0]) + code(x + 66, 178, lines[1])))
# a coin tries to cross, hits the wall, and falls back
p.append(during(t_move, t_move + 1.3, move(t_move, t_move + 0.2, -78, 0, real(164, 225, 13))))
p.append(g("pop", t_move + 0.7, cross(180, 225, 10, CORAL, 5)))
p.append(g("fade", t_move + 1.3, real(86, 225, 13)))
p.append(cap("No transaction crosses over.", t_move + 1.0, 276, CORAL))
write("wrong-chain", p)

# ---------- card 4: lock and mint ----------
t_pair = T(4, "pair of contracts", 1.2)
t_lock = T(4, "Alice locks", 3.0)
t_mint = T(4, "far chain mints", 5.4)
t_coat = T(4, "coat check", 8.0)
p = [panel(8, 12, 156, 176, "home chain"), panel(196, 12, 156, 176, "far chain")]
p.append(g("up", t_pair, rect(26, 92, 120, 86, MID, 12, LW, 3) + bold(86, 112, "vault", 14, LW)))
p.append(g("up", t_pair + 0.2, rect(214, 92, 120, 86, MID, 12, LW, 3) + bold(274, 112, "minter", 14, LW)))
spots_v = [(46, 134), (74, 134), (102, 134), (60, 160), (88, 160)]
spots_m = [(234, 134), (262, 134), (290, 134), (248, 160), (276, 160)]
p.append(g("out", t_lock + 0.3, "".join(real(40 + i * 24, 52, 11) for i in range(ALICE_LOCK))))
for i, (x, y) in enumerate(spots_v):
    p.append(move(t_lock + 0.3, t_lock + 0.45 + i * 0.12, 40 + i * 24 - x, 52 - y, real(x, y, 12)))
p.append(g("pop", t_lock + 1.3, lockicon(132, 138)))
for i, (x, y) in enumerate(spots_m):
    p.append(g("pop", t_mint + i * 0.15, wrap(x, y, 12)))
p.append(g("fade", t_mint, bold(274, 56, f"{ALICE_LOCK} wrapped ether", 13, LIME)))
# coat check
p.append(g("up", t_coat, rect(26, 204, 130, 48, P, 8, MUT, 1) + line("M50 214 l-18 10 l5 8 l6 -3 v16 h24 v-16 l6 3 l5 -8 l-18 -10 q-5 7 -10 0 z", LW, 2)
           + txt(118, 233, "coat stays", 13, LW)))
p.append(g("up", t_coat + 0.6, rect(204, 204, 130, 48, LW, 8) + bold(269, 233, "you carry a ticket", 13, G)))
p.append(cap("One coin locked, one copy minted.", t_coat + 1.2, 280))
write("lock-mint", p)

# ---------- cards 5 and 6: the books match ----------
VX, WX, Y0 = 36, 228, 82


def vault_frame():
    return [panel(8, 40, 164, 160, "home: vault"), panel(188, 40, 164, 160, "far: copies")]


def total(x, n, color=LW):
    return code(x, 26, str(n), 22, color)


t_carol = T(5, "Carol locks", 0.6)
t_pays = T(5, "Alice pays", 5.0)
t_same = T(5, "total stays", 9.0)
p = vault_frame()
for i in range(TOTAL):
    vx, vy = grid(i, VX, Y0, 34)
    wx, wy = grid(i, WX - 8, Y0, 30)
    if i < ALICE_LOCK:
        p.append(real(vx, vy))
        if i < ALICE_LOCK - PAY:
            p.append(wrap(wx, wy, 13, "A"))
        else:  # the two coins Alice pays to Bob
            p.append(swap(t_pays + 0.5 + (i - (ALICE_LOCK - PAY)) * 0.2, wrap(wx, wy, 13, "A"), g("pop", t_pays + 0.75 + (i - (ALICE_LOCK - PAY)) * 0.2, wrap(wx, wy, 13, "B", MUT))))
    else:
        k = i - ALICE_LOCK
        p.append(g("pop", t_carol + 0.2 + k * 0.15, real(vx, vy)))
        p.append(g("pop", t_carol + 0.5 + k * 0.15, wrap(wx, wy, 13, "C")))
p.append(swap(t_carol + 0.6, total(90, ALICE_LOCK, LIME), total(90, TOTAL, LIME)))
p.append(swap(t_carol + 0.9, total(270, ALICE_LOCK, LIME), total(270, TOTAL, LIME)))
p.append(g("fade", t_carol, txt(270, 166, "A = Alice, C = Carol", 13, LW)))
p.append(g("fade", t_pays + 1.0, txt(270, 188, f"B = Bob, paid {PAY}", 13, LW)))
p.append(g("pop", t_same, bold(180, 32, "=", 24, LIME)))
p.append(cap(f"locked {TOTAL}, copies {TOTAL}", t_same + 0.3, 232))
p.append(g("fade", t_same + 0.6, txt(180, 258, "a payment moves copies, not coins", 13)))
write("vault-matches", p)

t_burn = T(6, "He burns", 2.0)
t_rel = T(6, "vault then releases", 4.6)
t_six = T(6, "Six stay", 7.6)
t_never = T(6, "never locked", 10.0)
p = vault_frame()
for i in range(TOTAL):
    vx, vy = grid(i, VX, Y0, 34)
    wx, wy = grid(i, WX - 8, Y0, 30)
    if i < LEFT:
        p.append(real(vx, vy))
    else:
        p.append(g("out", t_rel + 0.3 + (i - LEFT) * 0.25, real(vx, vy)))
    who = "A" if i < ALICE_LOCK - PAY else "B" if i < ALICE_LOCK else "C"
    if who == "B":
        k = i - (ALICE_LOCK - PAY)
        p.append(g("out", t_burn + 0.4 + k * 0.25, wrap(wx, wy, 13, "B", MUT)))
        p.append(during(t_burn + 0.4 + k * 0.25, t_burn + 1.6 + k * 0.25, wrap(wx, wy, 13, "✗", CORAL)))
    else:
        p.append(wrap(wx, wy, 13, who))
p.append(swap(t_burn + 0.9, total(270, TOTAL, LIME), total(270, LEFT, LIME)))
p.append(swap(t_rel + 0.8, total(90, TOTAL, LIME), total(90, LEFT, LIME)))
p.append(person(42, 222, "Bob", LW))
for i in range(PAY):
    x = 80 + i * 32
    vx, vy = grid(LEFT + i, VX, Y0, 34)
    p.append(move(t_rel + 0.3 + i * 0.25, t_rel + 0.55 + i * 0.25, vx - x, vy - 232, real(x, 232)))
p.append(g("fade", t_burn, bold(270, 226, f"Bob burns {PAY} copies", 13, CORAL)))
p.append(g("fade", t_never, txt(270, 248, "he locked nothing", 13)))
p.append(cap(f"locked {LEFT}, copies {LEFT}", t_six, 290))
write("burn-release", p)

# ---------- card 7: the far chain cannot see ----------
t_read = T(7, "cannot read", 1.6)
t_msg = T(7, "bring it a message", 3.8)
t_mal = T(7, "even Mallory", 8.4)
t_why = T(7, "why should", 9.8)
p = [panel(8, 14, 126, 204, "home chain"), panel(226, 14, 126, 204, "far chain")]
p.append(rect(24, 48, 94, 66, MID, 10, LW) + lockicon(71, 62) + bold(71, 98, f"Alice: {ALICE_LOCK}", 14, LW))
p.append(rect(242, 48, 94, 66, MID, 10, LW) + bold(289, 78, "minter", 14, LW) + txt(289, 98, "waiting", 13))
p.append(g("fade", t_read, line("M180 14 V218", CORAL, 3, True) + rect(140, 24, 80, 26, G, 6, CORAL, 1) + bold(180, 42, "can't read", 13, CORAL)))
p.append(move(t_msg, t_msg + 0.4, -200, 0, envelope(206, 124, 140, f"Alice locked {ALICE_LOCK}")))
p.append(move(t_mal, t_mal + 0.3, -200, 0, envelope(206, 164, 140, f"Mallory {FORGED}", CORAL, INK)))
p.append(g("pop", t_why, circle(289, 252, 24, P, LIME, 3) + bold(289, 263, "?", 30, LIME)))
p.append(g("fade", t_why + 0.2, bold(130, 258, "Which to believe?", 16, LIME)))
write("cannot-see", p)

# ---------- card 8: a committee ----------
t_watch = T(8, "They watch", 2.0)
t_count = T(8, "counts signatures", 4.0)
t_five = T(8, "five signers", 5.6)
t_two = T(8, "Two signatures", 9.2)
t_third = T(8, "third one", 11.0)
p = [g("fade", t_watch, envelope(110, 14, 140, f"Alice locked {ALICE_LOCK}"))]
for i in range(SIGNERS):
    x = 40 + i * 70
    p.append(g("pop", t_five + i * 0.1, circle(x, 90, 22, P, MUT) + bold(x, 95, f"S{i + 1}", 14, LW)))
    p.append(drawn(f"M180 46 L{x} 66", t_watch + 0.3 + i * 0.05, MID, 2))
for i, t in enumerate((t_two, t_two + 0.5, t_third)):
    x = 40 + i * 70
    p.append(g("pop", t, circle(x, 90, 22, LIME) + bold(x, 95, f"S{i + 1}", 14, G) + circle(x + 17, 108, 9, LW) + tick(x + 17, 108, G, 2.5, 0.7)))
p.append(g("fade", t_count, rect(96, 130, 168, 70, MID, 12, LW) + bold(180, 150, "far chain counts", 13, MUT)))
p.append(during(t_count + 0.3, t_two, bold(180, 184, f"0 of {NEED}", 24, LW)))
p.append(during(t_two + 0.25, t_two + 0.7, bold(180, 184, f"1 of {NEED}", 24, LW)))
p.append(during(t_two + 0.95, t_third, bold(180, 184, f"2 of {NEED}: refused", 20, CORAL)))
p.append(g("fade", t_third + 0.3, bold(180, 184, f"{NEED} of {NEED}: mint", 22, LIME)))
for i in range(ALICE_LOCK):
    p.append(g("pop", t_third + 0.5 + i * 0.1, wrap(116 + i * 32, 232)))
p.append(cap(f"A toy: {NEED} of {SIGNERS} must sign.", t_third + 1.0, 280))
write("signer-group", p)

# ---------- card 9: a forged mint ----------
t_truth = T(9, "not the truth", 2.0)
t_keys = T(9, "three of the keys", 3.6)
t_forge = T(9, "never happened", 5.2)
t_mint = T(9, "mints Mallory", 6.6)
t_burn = T(9, "Mallory burns", 9.0)
t_hold = T(9, "Alice and Carol", 11.2)
t_nothing = T(9, "backed by nothing", 13.0)
p = []
for i in range(SIGNERS):
    x = 76 + i * 52
    p.append(circle(x, 28, 18, P, MUT) + bold(x, 33, f"S{i + 1}", 13, LW))
    if i < NEED:
        p.append(g("pop", t_keys + i * 0.2, circle(x, 28, 18, CORAL) + bold(x, 33, f"S{i + 1}", 13, INK)))
p.append(txt(28, 33, "keys", 13))
p.append(during(t_truth, t_forge, bold(180, 70, "signatures ≠ truth", 15, LW)))
p.append(g("fade", t_forge + 0.25, envelope(100, 54, 160, f"lock {FORGED}: fake", CORAL, INK, 28)))
p.append(panel(8, 90, 164, 110, "locked at home") + panel(188, 90, 164, 110, "copies on far chain"))
for i in range(LEFT):
    x, y = 58 + (i % 3) * 32, 132 + (i // 3) * 32
    p.append(g("out", t_burn + 0.5 + i * 0.1, real(x, y)))
    p.append(move(t_burn + 0.5 + i * 0.1, t_burn + 0.75 + i * 0.1, x - (60 + i * 24), y - 232, real(60 + i * 24, 232, 11)))
p.append(swap(t_burn + 1.0, code(90, 194, str(LEFT), 18, LIME), code(90, 194, str(VAULT_END), 18, CORAL)))
p.append(during(0.2, t_mint, code(270, 156, str(LEFT), 34, LIME)))
p.append(during(t_mint + 0.25, t_burn, code(270, 156, str(AFTER_FORGE), 34, CORAL)))
p.append(g("fade", t_burn + 0.25, code(270, 156, str(SUPPLY_END), 34, CORAL)))
p.append(g("fade", t_mint + 0.3, bold(270, 184, f"+{FORGED} from nothing", 13, CORAL)))
p.append(g("fade", t_burn + 0.3, bold(108, 262, f"Mallory takes {STOLEN}", 13, CORAL)))
p.append(g("up", t_hold, rect(214, 210, 138, 58, P, 8, CORAL) + bold(283, 232, f"Alice {UNPAID['Alice']} copies", 13, LW)
           + bold(283, 254, f"Carol {UNPAID['Carol']} copies", 13, LW)))
p.append(cap("Backed by nothing.", t_nothing, 290, CORAL))
write("forged-mint", p)

# ---------- card 10: a light client ----------
t_follow = T(10, "follows another", 0.8)
t_put = T(10, "Put one", 4.0)
t_vote = T(10, "On a chain that votes", 7.0)
t_two3 = T(10, "two thirds", 9.0)
t_carry = T(10, "The carrier", 12.0)
t_fake = T(10, "cannot fake", 14.0)
p = [panel(8, 12, 126, 208, "home chain"), panel(196, 12, 156, 208, "far chain")]
for i in range(N_VAL):
    y = 56 + i * 42
    p.append(circle(46, y, 17, P, MUT) + bold(46, y + 5, f"V{i + 1}", 13, LW))
    if i < SIGNED:
        p.append(g("pop", t_two3 + i * 0.2, circle(46, y, 17, LIME) + bold(46, y + 5, f"V{i + 1}", 13, G)))
p.append(g("fade", t_put, rect(208, 42, 132, 134, MID, 10, LIME) + bold(274, 62, "light client", 14, LIME) + txt(274, 80, "of home chain", 13)))
for k in range(3):
    p.append(g("up", t_follow + k * 0.5, rect(216 + k * 40, 94, 36, 30, LW, 5) + code(234 + k * 40, 114, f"h{k + 1}", 13, G)))
    if k < 2:
        p.append(g("fade", t_follow + 0.5 + k * 0.5, line(f"M{252 + k * 40} 109 h4", LW, 2)))
p.append(move(t_vote, t_vote + 0.3, -208, 0, envelope(214, 134, 120, "header h4", LW, G, 30)))
p.append(g("pop", t_two3 + 0.8, bold(274, 196, f"{SIGNED} of {N_VAL} signed ✓", 14, LIME)))
p.append(g("fade", t_carry, person(150, 232, "", MUT) + txt(150, 282, "relayer", 13)))
p.append(g("fade", t_fake, envelope(186, 232, 118, "fake header", CORAL, INK, 30)))
p.append(g("pop", t_fake + 0.6, cross(320, 247, 9, CORAL, 4)))
p.append(g("fade", t_fake + 0.8, bold(262, 282, "no signatures: refused", 13, CORAL)))
write("light-client", p)

# ---------- card 11: walk the proof ----------
t_root = T(11, "Merkle root", 0.8)
t_brings = T(11, "message brings", 3.0)
t_sib = T(11, "two sibling", 4.6)
t_up = T(11, "hashes its way", 6.4)
t_land = T(11, "lands on", 8.0)
t_change = T(11, "Change five", 10.4)
t_nomatch = T(11, "no longer matches", 12.6)


def node(cx, y, label, val, fill=P, ink=LW, stroke=MUT, w=92):
    return rect(cx - w / 2, y, w, 40, fill, 8, stroke) + txt(cx, y + 15, label, 12, ink) + code(cx, y + 33, val, 14, ink)


def hashnode(cx, y, label, good, bad, t_good, t_bad, w=92):
    """A computed node: appears on the walk, then turns coral with the tampered hash."""
    return g("out", t_bad, g("pop", t_good, node(cx, y, label, good, LIME, G, LIME, w))) + g("fade", t_bad + 0.25, node(cx, y, label, bad, CORAL, INK, CORAL, w))


p = [g("fade", t_root, rect(206, 12, 146, 46, LW, 8) + txt(279, 29, "signed header root", 12, G) + code(279, 50, ROOTH, 16, G))]
p.append(g("fade", t_up, line("M106 96 L68 122 M106 96 L188 122 M68 162 L54 188 M68 162 L160 188", MID, 2.5)))
p.append(hashnode(106, 56, "root", ROOTH, BROOT, t_up + 1.2, t_change + 1.3))
p.append(hashnode(68, 122, "hash of pair", NODE, BNODE, t_up + 0.3, t_change + 0.9))
p.append(g("pop", t_sib + 0.4, node(188, 122, "sibling 2", SIB2)))
p.append(g("out", t_change, g("up", t_brings, node(54, 188, LOCK_LABEL, LEAF, LW, G, LW))) + g("fade", t_change + 0.25, node(54, 188, BAD_LABEL, BLEAF, CORAL, INK, CORAL)))
p.append(g("pop", t_sib, node(160, 188, "sibling 1", SIB1)))
p.append(during(t_land, t_change, tick(184, 70, LIME, 5, 1.3) + bold(279, 90, f"match: mint {ALICE_LOCK}", 15, LIME)))
p.append(g("fade", t_nomatch, cross(184, 74, 9, CORAL, 5) + bold(279, 90, "no match", 15, CORAL)))
p.append(cap("The proof is checked, not trusted.", t_nomatch + 0.8, 268))
write("proof-walk", p)

# ---------- card 12: a rollup bridge ----------
t_hold = T(12, "holding the money", 2.0)
t_check = T(12, "checks the rollups", 5.0)
t_proofs = T(12, "fraud or validity", 6.6)
t_wait = T(12, "withdrawals wait", 10.0)
t_week = T(12, "about a week", 12.4)
p = [panel(8, 12, 344, 76, "layer two: the rollup"), panel(8, 140, 344, 118, "layer one")]
for i in range(ALICE_LOCK):
    p.append(wrap(120 + i * 30, 60, 12))
p.append(g("up", 0.3, rect(24, 170, 140, 74, MID, 10, LW) + bold(94, 190, "bridge contract", 13, LW)))
for i in range(ALICE_LOCK):
    p.append(g("pop", t_hold + i * 0.1, real(46 + i * 24, 220, 11)))
p.append(g("up", t_check, rect(204, 170, 132, 74, P, 10, LIME) + bold(270, 190, "checks itself", 14, LIME)))
p.append(drawn("M290 92 V162 m-7 -8 l7 8 l7 -8", t_check + 0.2, LIME, 3))
p.append(g("fade", t_proofs, rect(188, 100, 90, 30, LW, 6) + bold(233, 120, "proofs", 14, G)))
p.append(g("pop", t_proofs + 0.6, tick(270, 220, LIME, 5, 1.6)))
p.append(g("fade", t_wait, bold(92, 112, "optimistic exit", 14, CORAL)))
p.append(g("pop", t_week, rect(30, 118, 124, 20, P, 6) + bold(92, 133, "about 7 days", 13, LW)))
p.append(cap("Layer one is the judge.", t_week + 0.8, 284))
write("rollup-bridge", p)

# ---------- card 13: wait for finality ----------
t_one = T(13, "one new block", 1.8)
t_reorg = T(13, "reorganises", 3.8)
t_van = T(13, "never happened", 5.4)
t_back = T(13, "keeps the coins", 7.0)
t_copies = T(13, "and the copies", 8.4)
t_care = T(13, "careful bridge", 10.0)
t_final = T(13, "for finality", 11.4)


def block(x, y, label, sub, stroke=LW, fill=P, ink=LW):
    return rect(x, y, 72, 50, fill, 8, stroke) + bold(x + 36, y + 22, label, 14, ink) + txt(x + 36, y + 40, sub, 12, ink)


p = [txt(16, 24, "home chain", 13, MUT, "start")]
p.append(block(16, 36, "b1", ""))
p.append(line("M88 61 H104", LW))
p.append(g("out", t_van, g("up", 0.3, block(104, 36, "b2", f"lock {E_WRAP}", LIME))))
p.append(g("fade", t_van + 0.25, rect(104, 36, 72, 50, P, 8, CORAL, 2, True) + bold(140, 58, "b2", 14, CORAL) + txt(140, 76, "dropped", 12, CORAL)))
p.append(g("fade", t_reorg, line("M88 61 C96 61 96 135 104 135", LW)))
p.append(g("up", t_reorg + 0.2, block(104, 110, "b2x", "spent", CORAL)))
p.append(g("fade", t_reorg + 0.6, line("M176 135 H192", LW)))
p.append(g("up", t_reorg + 0.6, block(192, 110, "b3x", "longer")))
p.append(g("fade", t_one, txt(316, 30, "far chain", 13) + bold(316, 50, f"mints {E_WRAP}", 14, LIME)))
for i in range(E_WRAP):
    x, y = 296 + (i % 2) * 34, 74 + (i // 2) * 30
    p.append(g("pop", t_one + 0.3 + i * 0.08, wrap(x, y, 12)))
p.append(g("fade", t_back, bold(84, 196, f"Mallory keeps {E_KEPT} ether", 14, LIME)))
p.append(g("fade", t_copies, bold(266, 196, f"and {E_WRAP} copies", 14, CORAL)))
p.append(g("fade", t_care + 0.25, rect(16, 212, 328, 46, MID, 10, LIME) + lockicon(44, 230) + bold(196, 241, "wait until final, then mint", 14, LW)))
p.append(cap("No finality, no mint.", t_final + 0.6, 286))
write("wait-final", p)

# ---------- card 14: use each message once ----------
t_true = T(14, "stays true", 1.0)
t_twice = T(14, "Send it twice", 2.6)
t_careless = T(14, "careless contract", 3.6)
t_number = T(14, "numbers every", 6.4)
t_remember = T(14, "remembers", 8.0)
t_second = T(14, "second copy", 10.0)
p = []
p.append(txt(16, 24, "careless contract", 13, CORAL, "start", 600))
p.append(g("up", 0.3, envelope(16, 34, 132, f"lock Alice {CAREFUL[0]}")))
p.append(g("up", t_twice, envelope(16, 72, 132, f"lock Alice {CAREFUL[0]}")))
for i in range(CARELESS[1]):
    t = (t_careless + i * 0.08) if i < CARELESS[0] else (t_careless + 0.8 + (i - CARELESS[0]) * 0.08)
    x = 184 + (i % 5) * 32
    p.append(g("pop", t, wrap(x, 49 + (i // 5) * 38, 12)))
p.append(g("fade", t_careless + 1.4, bold(180, 126, f"{CARELESS[0]} locked, {CARELESS[1]} copies", 15, CORAL)))
p.append(line("M16 142 H344", MID, 2))
p.append(txt(16, 164, "careful contract", 13, LIME, "start", 600))
p.append(g("up", t_number, envelope(16, 174, 144, f"#1 lock Alice {CAREFUL[0]}")))
p.append(g("up", t_second, envelope(16, 214, 144, f"#1 lock Alice {CAREFUL[0]}")))
p.append(g("fade", t_remember, rect(176, 154, 176, 30, P, 6, LIME) + code(264, 174, "used: #1", 14, LIME)))
for i in range(CAREFUL[1]):
    p.append(g("pop", t_remember + 0.3 + i * 0.08, wrap(200 + i * 32, 204, 12)))
p.append(g("pop", t_second + 0.6, cross(182, 229, 9, CORAL, 4) + bold(276, 234, "refused", 14, CORAL)))
p.append(cap(f"{CAREFUL[0]} locked, {CAREFUL[1]} copies.", t_second + 1.2, 280))
write("use-once", p)

# ---------- card 15: swap instead ----------
t_nothing = T(15, "mints nothing", 0.8)
t_holds = T(15, "already holds", 2.6)
t_home = T(15, "Alice pays", 4.6)
t_over = T(15, "Carol pays Alice", 6.2)
t_fee = T(15, "for a fee", 8.0)
t_hash = T(15, "A hash lock", 9.0)
t_limit = T(15, "The limit", 12.0)
p = [panel(8, 12, 164, 180, "home chain"), panel(188, 12, 164, 180, "far chain")]
p.append(person(48, 52, "Alice"))
p.append(person(312, 52, "Alice"))
p.append(person(48, 130, "Carol", LIME))
p.append(person(312, 130, "Carol", LIME))
p.append(g("pop", t_holds, rect(204, 130, 68, 30, LIME, 6)))
p.append(during(t_holds, t_over + 0.8, code(238, 150, str(S_STOCK + int(S_GET)), 16, G)))
p.append(g("fade", t_over + 1.05, code(238, 150, str(S_STOCK), 16, G)))
p.append(move(t_home, t_home + 0.4, 0, -78, rect(84, 130, 68, 30, LW, 6) + bold(118, 150, f"{S_PAY} Ξ", 15, G)))
p.append(move(t_over, t_over + 0.4, 0, 78, rect(208, 52, 68, 30, LW, 6) + bold(242, 72, f"{S_GET} Ξ", 15, G)))
p.append(g("fade", t_fee, txt(180, 214, f"Carol keeps {S_FEE} (toy fee)", 13, LW)))
p.append(g("pop", t_hash, lockicon(160, 98) + lockicon(200, 98) + line("M170 105 H190", LIME, 3, True)))
p.append(g("fade", t_hash + 0.4, code(180, 132, S_LOCK, 13, LIME)))
p.append(g("up", t_limit, rect(60, 228, 240, 34, P, 8, CORAL) + bold(180, 250, f"ask {S_ASK}, Carol has {S_STOCK}: no", 14, CORAL)))
p.append(cap("Nothing minted. Stock runs out.", t_limit + 0.8, 286))
write("swap-instead", p)

# ---------- card 16: two bridges, two tokens ----------
t_one = T(16, "one bridge", 1.0)
t_two = T(16, "second bridge", 3.6)
t_sep = T(16, "separate token", 6.6)
t_good = T(16, "only as good", 8.6)
t_issuer = T(16, "skip wrapping", 10.0)
t_later = T(16, "later part", 13.0)
p = [txt(180, 22, "the same ether, locked two ways", 13)]
for k, (x, t, name, shape) in enumerate(((16, t_one, "bridge one", "circle"), (204, t_two, "bridge two", "square"))):
    p.append(g("up", t, rect(x, 36, 140, 72, MID, 12, LW) + bold(x + 70, 56, name, 14, LW) + lockicon(x + 34, 78) + real(x + 92, 84, 15)))
    cx = x + 70
    p.append(drawn(f"M{cx} 112 V144 m-6 -7 l6 7 l6 -7", t + 0.5, LIME))
    if shape == "circle":
        p.append(g("pop", t + 0.9, wrap(cx, 172, 22, "w1")))
    else:
        p.append(g("pop", t + 0.9, rect(cx - 21, 151, 42, 42, P, 8, MUT, 2, True) + bold(cx, 177, "w2", 14, LW)))
p.append(g("pop", t_sep, bold(180, 184, "≠", 40, CORAL)))
p.append(g("up", t_good, rect(24, 208, 312, 30, P, 8, LIME) + bold(180, 228, "each needs its own bridge's vault", 14, LW)))
p.append(g("up", t_issuer, rect(24, 244, 312, 30, P, 8, MUT) + bold(180, 264, "or the issuer burns here, mints there", 13, MUT)))
p.append(cap("A copy is only as good as its bridge.", t_later, 292, LIME, 14))
write("two-copies", p)
print("ok", "timed" if CARDS else "placeholder timings")
