"""Generate the bc-nodes short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-nodes/figures.py src/components/shorts/figures/bc-nodes
Balances, roots, gossip rounds, mempools, kept states and chain heights come from the sims next to
this file (imported; scripts/lang/check.py runs them and compares their output). Animation timings
come from the narration's word timings in public/shorts/bc-nodes/audio/manifest.json; without it,
placeholder times are used.

Sourced constants (not simulated):
  128 recent states, 512 sync committee, two thirds: ethereum.org nodes-and-clients and light-clients
  pages; SYNC_COMMITTEE_SIZE in consensus-specs presets/mainnet/altair.yaml
  2 to 12+ TB archive size (page dated October 2026): ethereum.org archive-nodes page
  Merge date 15 September 2022: ethereum.org/roadmap/merge
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.append(os.path.join(HERE, "sims"))
from _node import BLOCK, FORGED_GIFT, START, forged, root, run_block  # noqa: E402
import eclipse as ECL  # noqa: E402
import gossip as GOS  # noqa: E402
import history as HIS  # noqa: E402
import mempool as MEM  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-nodes"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checked values ----------
STEPS = run_block(START, BLOCK)
BAL = [{n: b for n, (b, _) in s.items()} for s in STEPS]
AFTER = STEPS[-1]
HONEST = root(AFTER)[:8]
CLAIMED = forged(AFTER)
FORGED = root(CLAIMED)[:8]
assert HONEST != FORGED
COMMITTEE, DOTS = 512, 30   # sync committee size (sourced), dots drawn for it
SIGNED = DOTS * 2 // 3


def to(tx):
    return f"{tx[1]} → {tx[2]} {tx[3]}"


def pays(i):
    tx = BLOCK[i]
    return f"{i + 1}. {tx[1]} pays {tx[2]} {tx[3]}"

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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 9 * math.cos(a + s), y2 - 9 * math.sin(a + s)) for s in (-0.55, 0.55)]
    head = (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def dot(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def mark(x, y, ok, size=20):
    return txt(x, y, "\u2713" if ok else "\u2717", size, LIME if ok else CORAL, weight=600)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    g("fade", 0.1, f'<path d="M44 82 L206 22 L338 82 Z" fill="{MID}" stroke="{LW}" stroke-width="2.5" stroke-linejoin="round"/>'
      + rect(74, 82, 264, 168, P, 6, LW, 2.5) + txt(206, 68, "node", 17, LW, weight=600)),
    g("up", 0.4, pill(90, 98, 112, 40, "mempool", MID, LW, LW, 14) + pill(212, 98, 112, 40, "RPC window", MID, LW, LW, 14)),
    g("up", 0.6, pill(90, 148, 112, 40, "execution", MID, LW, LW, 14) + pill(212, 148, 112, 40, "state", MID, LW, LW, 14)),
    g("up", 0.8, pill(90, 198, 234, 40, "checks every rule", LIME, LIME, G, 15)),
    move(1.1, 1.4, -10, 0, rect(8, 150, 56, 50, LW, 8) + txt(36, 171, "new", 13, G, weight=600) + txt(36, 189, "block", 13, G, weight=600)),
    g("fade", 1.7, line(64, 175, 74, 175, LIME, 3)),
    cap("Don't trust. Verify.", 2.0),
)

# ---------- 2 the hook ----------
t_prop, t_thou, t_sig, t_reach, t_acc = (T(2, "proposes a new", 0.4), T(2, "a thousand ether", 1.8), T(2, "valid signature", 4),
                                         T(2, "reaches your", 5.4), T(2, "Does your", 6.8))
figs["FreeMoney"] = both(
    g("fade", 0.2, pill(8, 26, 96, 34, "Mallory", CORAL, CORAL, INK, 15)),
    g("fade", 0.2, rect(240, 82, 112, 128, P, 10, LW, 2.5) + rect(250, 92, 92, 66, MID, 4) + txt(296, 184, "your", 14, LW, weight=600)
      + txt(296, 202, "computer", 14, LW, weight=600) + line(280, 210, 280, 224, LW, 4) + line(312, 210, 312, 224, LW, 4)),
    g("fade", t_prop, (
        rect(10, 76, 172, 144, LW, 10) + txt(96, 100, "new block", 14, G, weight=600)
        + rect(20, 110, 152, 26, G, 4) + txt(96, 128, to(BLOCK[0]), 13, LW, code=True)
        + g("fade", t_thou, rect(20, 142, 152, 26, CORAL, 4) + txt(96, 160, f"claims Mallory +{FORGED_GIFT}", 12, INK, code=True, weight=600))
        + g("pop", t_sig, pill(30, 178, 132, 30, "\u2713 signed", G, LIME, LIME, 14))
    )),
    arrow(188, 146, 232, 146, t_reach, LIME, 3),
    g("pop", t_acc, txt(212, 130, "?", 36, CORAL, weight=600)),
    g("fade", t_thou + 0.3, txt(96, 244, "from nowhere", 14, CORAL, weight=600)),
    cap("Must you accept it?", t_acc, color=LW),
)

# ---------- 4 the building ----------
t_soft, t_talk, t_door, t_wait, t_eng, t_rec, t_win = (
    T(4, "running software", 1), T(4, "talks to", 3), T(4, "door to", 5.4), T(4, "waiting room", 6.6),
    T(4, "engine room", 7.6), T(4, "records room", 8.6), T(4, "front window", 9.6))


def room(x, y, w, h, name, job, d):
    base = rect(x, y, w, h, MID, 8) + txt(x + w / 2, y + h / 2 - 4, name, 14, MUT, weight=600)
    lit = (rect(x, y, w, h, LIME, 8) + txt(x + w / 2, y + h / 2 - 4, name, 14, G, weight=600)
           + txt(x + w / 2, y + h / 2 + 18, job, 14, G, code=True))
    return g("fade", 0.3, base) + g("pop", d, lit)


figs["BuildingRooms"] = both(
    g("fade", 0.1, f'<path d="M10 46 L180 8 L350 46 Z" fill="{P}" stroke="{LW}" stroke-width="2.5" stroke-linejoin="round"/>'
      + rect(10, 46, 340, 210, P, 6, LW, 2.5) + txt(180, 36, "one node", 14, LW, weight=600)),
    room(18, 54, 86, 194, "door", "peers", t_door),
    room(112, 54, 112, 92, "waiting room", "mempool", t_wait),
    room(112, 154, 112, 94, "engine room", "execution", t_eng),
    room(232, 154, 110, 94, "records room", "state", t_rec),
    room(232, 54, 110, 92, "front window", "RPC", t_win),
    cap("Each room has a job.", t_win + 0.8),
)

# ---------- 5 gossip ----------
t_few, t_hear, t_pass, t_name, t_toy, t_three = (T(5, "only a few", 1), T(5, "hears a", 3.2), T(5, "passes it", 5),
                                                 T(5, "This is called", 6.2), T(5, "In our toy", 7.5), T(5, "three rounds", 10))
POS = [(180 + 116 * math.cos(-math.pi / 2 + i * 2 * math.pi / GOS.NODES),
        146 + 112 * math.sin(-math.pi / 2 + i * 2 * math.pi / GOS.NODES)) for i in range(GOS.NODES)]
wave_t = [t_hear, t_pass, t_name, t_toy]
assert GOS.ROUNDS == 3 and wave_t == sorted(wave_t)
parts = [g("fade", 0.2, "".join(line(*POS[a], *POS[b]) for a, b in GOS.EDGES)),
         g("fade", 0.3, "".join(dot(x, y, 13, P, MUT) for x, y in POS))]
lit, labels = [], []
for r, t in enumerate(wave_t):
    new = [n for n in range(GOS.NODES) if GOS.HEARD[n] == r]
    if r:
        for n in new:
            src = next(p for p in GOS.peers(GOS.EDGES, n) if GOS.HEARD[p] == r - 1)
            (x1, y1), (x2, y2) = POS[src], POS[n]
            parts.append(drawn(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", t - 0.4, LIME, 3.5))
    lit.append("".join(g("pop", t, dot(*POS[n], 13, LIME) + txt(POS[n][0], POS[n][1] + 4.5, str(r), 13, G, weight=600)) for n in new))
    s = txt(10, 30, "news!" if r == 0 else f"round {r}", 17, LW, "start", weight=600)
    labels.append(during(t, wave_t[r + 1] - 0.1, s) if r < 3 else g("fade", t, s))
parts += lit + labels
parts.append(cap(f"All {GOS.NODES} heard it in {GOS.ROUNDS} rounds (toy)", t_three, y=288))
figs["GossipWaves"] = both(*parts)

# ---------- 6 mempool ----------
t_chk, t_hold, t_blk, t_mal, t_no, t_own, t_diff = (
    T(6, "checks each", 0.5), T(6, "holds it", 2), T(6, "until a", 3.2), T(6, "payment spends", 5), T(6, "turned away", 7),
    T(6, "Each node keeps", 8.4), T(6, "different lists", 10.5))


def tx_card(x, y, s, fill=LW, ink=G):
    return rect(x, y, 148, 30, fill, 6) + txt(x + 74, y + 20, s, 13, ink, code=True, weight=600)


figs["WaitingLists"] = both(
    g("fade", 0.2, rect(8, 50, 168, 170, P, 12, MID) + txt(92, 72, "node A mempool", 14, LW, weight=600)),
    g("fade", 0.3, rect(184, 50, 168, 170, P, 12, MID) + txt(268, 72, "node B mempool", 14, LW, weight=600)),
    move(t_chk, t_hold, 0, -66, tx_card(18, 84, to(MEM.PAY["alice"])) + tx_card(194, 84, to(MEM.PAY["alice"]))),
    g("pop", t_hold + 0.4, txt(159, 104, "\u2713", 15, G, weight=600) + txt(335, 104, "\u2713", 15, G, weight=600)),
    g("fade", t_blk, txt(180, 244, "they wait for a block", 13, MUT)),
    during(t_mal, t_no + 1.1, g("move", t_mal + 0.1, g("shake", t_no, tx_card(18, 160, to(MEM.PAY["mallory"]), CORAL, INK)), ";--dx:0px;--dy:-130px")),
    g("pop", t_no, txt(92, 210, f"\u2717 {MEM.PAY['mallory'][1]}: not enough", 14, CORAL, weight=600)),
    move(t_own, t_own + 0.1, 0, -66, tx_card(18, 122, to(MEM.PAY["carol"]))),
    g("fade", t_diff, rect(194, 122, 148, 30, "none", 6, MUT, 2, True) + txt(268, 142, "not heard yet", 13, MUT)),
    cap("Every node has its own list", t_diff + 0.3),
)

# ---------- 7 redo the payments ----------
t_arr, t_run, t_ab, t_ca, t_sig2, t_bal, t_non = (
    T(7, "A block arrives", 0.3), T(7, "runs each", 3), T(7, "Alice pays", 5), T(7, "Carol pays", 7),
    T(7, "Each signature", 8.8), T(7, "balance and nonce", 9.4), T(7, "nonce must", 10.2))
NAMES = ["Alice", "Bob", "Carol", "Mallory"]
parts = [g("fade", t_arr, rect(8, 8, 344, 84, P, 10, LW, 2) + txt(20, 28, "block from a peer", 13, MUT, "start")),
         g("fade", t_arr + 0.2, rect(20, 36, 320, 22, MID, 4) + txt(30, 52, pays(0), 13, LW, "start", True)
           + rect(20, 62, 320, 22, MID, 4) + txt(30, 78, pays(1), 13, LW, "start", True))]
parts.append(during(t_ab, t_ca, rect(20, 36, 320, 22, LIME, 4) + txt(30, 52, pays(0), 13, G, "start", True, 600)))
parts.append(g("fade", t_ca, rect(20, 62, 320, 22, LIME, 4) + txt(30, 78, pays(1), 13, G, "start", True, 600)))
parts.append(g("fade", t_run, txt(180, 114, "your node's balances", 14, LW, weight=600)))
change = {"Alice": [(t_ab, 1), (t_ca, 2)], "Bob": [(t_ab, 1)], "Carol": [(t_ca, 2)], "Mallory": []}
for i, n in enumerate(NAMES):
    x = 12 + i * 86
    parts.append(g("fade", t_run, rect(x, 124, 78, 74, P, 8, MID) + txt(x + 39, 144, n, 13, MUT)))
    shown = [(t_run, BAL[0][n])] + [(t, BAL[k][n]) for t, k in change[n]]
    for j, (t, v) in enumerate(shown):
        s = txt(x + 39, 182, str(v), 26, LIME if j else LW, code=True, weight=600)
        if j + 1 < len(shown):
            parts.append(during(t, shown[j + 1][0], s))
        else:
            parts.append(g("pop" if j else "fade", t + (0.3 if j else 0), s))
for i, (s, t) in enumerate([("signature", t_sig2), ("balance", t_bal), ("nonce", t_non)]):
    parts.append(g("pop", t, pill(12 + i * 114, 214, 108, 34, "\u2713 " + s, P, LIME, LW, 14)))
parts.append(cap("It does the sums itself (toy, no fees)", t_run + 0.6, fs=14))
figs["RedoPayments"] = both(*parts)

# ---------- 8 compare roots ----------
t_ten, t_claim, t_own2, t_match, t_add, t_pass2 = (
    T(8, "one state root", 0.8), T(8, "header claims", 3.6), T(8, "computes its own", 5.2), T(8, "They match", 7.4),
    T(8, "adds the block", 8.4), T(8, "passes it", 9.6))


def root_box(y, who, value, color, d):
    return g("fade", d, rect(40, y, 280, 52, P, 10, color, 2) + txt(56, y + 31, who, 14, MUT, "start")
             + txt(308, y + 32, value, 17, color, "end", True, 600))


figs["CompareRoots"] = both(
    g("fade", t_ten, txt(180, 24, "one hash for all accounts", 14, MUT)),
    root_box(36, "header claims", HONEST, LW, t_claim),
    g("fade", t_own2 - 0.1, txt(180, 108, "  ".join(f"{n} {BAL[-1][n]}" for n in NAMES), 12, LW, code=True)),
    arrow(180, 116, 180, 130, t_own2, LIME),
    root_box(134, "your node got", HONEST, LIME, t_own2 + 0.4),
    g("pop", t_match, dot(330, 112, 17, LIME) + txt(330, 119, "=", 22, G, weight=600)),
    g("fade", t_add, rect(20, 222, 48, 36, MID, 6) + rect(82, 222, 48, 36, MID, 6) + line(68, 240, 82, 240, LW)),
    move(t_add, t_add + 0.3, 0, -26, line(130, 240, 144, 240, LIME) + rect(144, 222, 48, 36, LIME, 6) + txt(168, 246, "\u2713", 18, G, weight=600)),
    arrow(206, 240, 262, 218, t_pass2, LIME), arrow(206, 240, 262, 240, t_pass2 + 0.1, LIME),
    arrow(206, 240, 262, 262, t_pass2 + 0.2, LIME),
    g("fade", t_pass2 + 0.5, dot(278, 214, 9, LIME) + dot(278, 240, 9, LIME) + dot(278, 266, 9, LIME) + txt(316, 245, "peers", 13, MUT)),
    cap("Match: keep it and share it", t_pass2 + 0.6, y=292, fs=14),
)

# ---------- 9 Mallory's block ----------
t_mb, t_hdr, t_extra, t_diff2, t_throw, t_nobody, t_sigor = (
    T(9, "block arrives", 0.4), T(9, "header claims", 3.4), T(9, "a thousand extra", 5), T(9, "is different", 7),
    T(9, "thrown away", 8.4), T(9, "to nobody", 9.6), T(9, "signature or", 10.6))
figs["ForgedRoot"] = both(
    g("fade", t_mb, pill(8, 8, 172, 32, "Mallory's block", CORAL, CORAL, INK, 14) + pill(196, 8, 156, 32, f"same {len(BLOCK)} payments", P, MID, MUT, 13)),
    root_box(50, "header claims", FORGED, CORAL, t_hdr),
    g("pop", t_extra, pill(70, 110, 220, 30, f"claims: Mallory has {CLAIMED['Mallory'][0]}", P, CORAL, CORAL, 14, True)),
    root_box(148, "your node got", HONEST, LIME, t_diff2 - 0.5),
    g("pop", t_diff2, dot(332, 125, 17, CORAL) + txt(332, 132, "\u2260", 22, INK, weight=600)),
    g("fade", t_throw, g("shake", t_throw, pill(16, 216, 150, 38, "\u2717 rejected", CORAL, CORAL, INK, 16))),
    g("fade", t_nobody, line(180, 235, 262, 214, MID, 2, True) + line(180, 235, 262, 235, MID, 2, True)
      + line(180, 235, 262, 256, MID, 2, True) + dot(278, 212, 9, MID) + dot(278, 235, 9, MID) + dot(278, 258, 9, MID)
      + txt(318, 240, "peers", 13, MUT)),
    g("pop", t_nobody + 0.3, mark(221, 243, False, 24)),
    cap("A signature does not make it valid", t_sigor, y=288, color=CORAL, fs=14),
)

# ---------- 10 the front window ----------
t_json, t_ask, t_ans, t_send, t_peers, t_go = (
    T(10, "JSON-RPC", 2), T(10, "Ask for", 4), T(10, "answer comes", 5.2), T(10, "Send a signed", 7.4),
    T(10, "passes it", 9), T(10, "Go short", 10.6))
figs["FrontWindow"] = both(
    g("fade", 0.2, pill(8, 96, 76, 90, "wallet", P, LW, LW, 14)),
    g("fade", 0.3, rect(186, 46, 166, 194, P, 12, LW, 2.5) + txt(269, 70, "your node", 15, LW, weight=600)
      + pill(200, 82, 138, 42, "checked state", MID, LIME, LW, 14)),
    g("fade", t_json, txt(134, 36, "JSON-RPC", 15, LIME, code=True, weight=600) + rect(178, 88, 16, 118, LIME, 4)),
    move(t_ask, t_ask + 0.2, -54, 0, pill(92, 94, 82, 30, "balance?", LW, LW, G, 13)),
    arrow(174, 109, 194, 109, t_ask + 0.5, LW),
    move(t_ans, t_ans + 0.2, 70, 0, pill(92, 132, 82, 30, f"{BAL[-1]['Alice']} ether", LIME, LIME, G, 14)),
    move(t_send, t_send + 0.2, -54, 0, pill(92, 176, 82, 30, "signed tx", LW, LW, G, 13)),
    g("fade", t_send + 0.7, pill(200, 176, 138, 30, "to mempool", MID, LW, LW, 13)),
    arrow(230, 210, 212, 254, t_peers, LIME), arrow(269, 210, 269, 254, t_peers + 0.1, LIME), arrow(308, 210, 326, 254, t_peers + 0.2, LIME),
    g("fade", t_peers + 0.6, dot(208, 264, 8, LIME) + dot(269, 264, 8, LIME) + dot(330, 264, 8, LIME) + txt(172, 268, "peers", 13, MUT)),
    g("fade", t_ans + 1.0, txt(80, 232, "no middleman", 13, LIME, weight=600) + txt(80, 249, "sees your question", 13, LIME, weight=600)),
    g("fade", t_go, pill(8, 266, 138, 28, "see: Go short", P, MID, MUT, 13)),
)

# ---------- 11 two programs ----------
t_merge, t_two, t_exec, t_cons, t_stake, t_free = (
    T(11, "Since the Merge", 0.3), T(11, "two clients", 3.4), T(11, "execution client", 4.6), T(11, "consensus client", 8),
    T(11, "Staking needs", 11), T(11, "needs no ether", 13))


def peer_cluster(cx, label, d, color):
    pts = [(cx - 36, 40), (cx, 28), (cx + 36, 40)]
    return g("fade", d, "".join(line(x, y, cx, 84, MID) + dot(x, y, 8, color) for x, y in pts) + txt(cx, 68, label, 13, LW, weight=600))


figs["TwoPrograms"] = both(
    g("fade", t_merge, txt(180, 16, "since 15 September 2022", 13, MUT)),
    g("fade", t_two, rect(6, 84, 348, 134, "none", 12, MUT, 2, True)),
    g("up", t_two, rect(14, 94, 162, 114, P, 10, LW, 2) + txt(95, 116, "execution client", 14, LW, weight=600)),
    g("up", t_two + 0.25, rect(184, 94, 162, 114, P, 10, LIME, 2) + txt(265, 116, "consensus client", 14, LIME, weight=600)),
    peer_cluster(95, "transactions", t_exec, LW),
    g("fade", t_exec + 0.4, txt(95, 142, "runs them", 13, LW) + txt(95, 164, "holds state", 13, LW) + txt(95, 186, "answers apps", 13, LW)),
    peer_cluster(265, "blocks", t_cons, LIME),
    g("fade", t_cons + 0.4, txt(265, 142, "proof of stake", 13, LW) + txt(265, 164, "picks the head", 13, LW)),
    g("fade", t_stake, line(265, 208, 265, 230, MUT, 2, True) + rect(184, 230, 162, 32, "none", 8, MUT, 2, True)
      + txt(265, 251, "validator: optional", 13, MUT)),
    g("pop", t_free, pill(14, 230, 162, 32, "no ether needed", LIME, LIME, G, 14)),
    cap("One node, two programs", t_free + 0.5, y=288),
)

# ---------- 12 the engine handshake ----------
t_office, t_api, t_new, t_hand, t_runs, t_valid, t_head, t_say = (
    T(12, "Think of", 0.3), T(12, "Engine API", 3), T(12, "new block reaches", 4.2), T(12, "hands its", 6),
    T(12, "runs them", 8.4), T(12, "replies valid", 9.2), T(12, "picks the head", 11), T(12, "says so", 12.4))
figs["EngineHandshake"] = both(
    g("fade", 0.2, rect(8, 44, 118, 220, P, 10, LIME, 2) + txt(67, 66, "consensus", 14, LIME, weight=600)
      + txt(67, 84, "client", 14, LIME, weight=600)),
    g("fade", 0.3, rect(234, 44, 118, 220, P, 10, LW, 2) + txt(293, 66, "execution", 14, LW, weight=600)
      + txt(293, 84, "client", 14, LW, weight=600)),
    g("fade", t_office, txt(67, 254, "\"manager\"", 13, MUT) + txt(293, 254, "\"bookkeeper\"", 13, MUT)),
    g("fade", t_api, txt(180, 28, "Engine API", 16, LW, weight=600) + line(126, 96, 234, 96, MID, 2, True)),
    move(t_new, t_new + 0.2, 0, -90, pill(20, 100, 94, 30, "new block", LW, LW, G, 13)),
    arrow(128, 130, 232, 130, t_hand, LW),
    g("fade", t_hand + 0.3, txt(180, 122, "newPayload", 12, LW, code=True)),
    g("pop", t_runs, pill(244, 112, 98, 36, "runs txs", MID, LW, LW, 14)),
    arrow(232, 172, 128, 172, t_valid, LIME),
    g("pop", t_valid + 0.3, pill(146, 148, 68, 22, "VALID", LIME, LIME, G, 13, True)),
    g("pop", t_head, pill(20, 182, 94, 34, "head \u2713", MID, LIME, LIME, 14)),
    arrow(128, 216, 232, 216, t_say, LIME),
    g("fade", t_say + 0.3, txt(180, 208, "forkchoice", 12, LW, code=True) + txt(180, 234, "Updated", 12, LW, code=True)),
    cap("The consensus client drives", t_say + 0.8, y=288),
)

# ---------- 13 past states ----------
t_full, t_recent, t_old, t_replay, t_arch, t_look, t_disk = (
    T(13, "full node keeps", 0.3), T(13, "a few recent", 2), T(13, "older balance", 6), T(13, "replays blocks", 7.4),
    T(13, "archive node stores", 9.6), T(13, "looks it up", 12), T(13, "far more disk", 13.4))
BW = 24
bx = lambda h: 12 + h * 26.0


def cell(h, y, fill, ink, d, cls="fade"):
    return g(cls, d, rect(bx(h), y, BW, 30, fill, 4) + txt(bx(h) + BW / 2, y + 20, str(h), 12, ink, code=True, weight=600))


parts = [g("fade", t_full, txt(12, 44, "full node (toy)", 14, LW, "start", weight=600))]
for h in range(HIS.TIP + 1):
    parts.append(g("fade", t_full, rect(bx(h), 56, BW, 30, "none", 4, MID) + txt(bx(h) + BW / 2, 76, str(h), 12, MID, code=True)))
    if h in HIS.FULL:
        recent = h > HIS.TIP - HIS.KEEP
        parts.append(cell(h, 56, LW if recent else MUT, G, t_recent + (0.0 if recent else 0.4), "pop"))
parts.append(g("fade", t_recent + 0.4, txt(348, 44, "kept: recent + snapshots", 12, MUT, "end")))
parts.append(g("pop", t_old, pill(204, 98, 144, 28, f"Alice at block {HIS.ASK}?", P, CORAL, LW, 13)))
for i, h in enumerate(range(HIS.BASE + 1, HIS.ASK + 1)):
    d = t_replay + i * 0.5
    x1, x2 = bx(h - 1) + BW / 2, bx(h) + BW / 2
    parts.append(drawn(f"M{x1:g} 88 Q{(x1 + x2) / 2:g} 108 {x2:g} 88", d, LIME, 2.5))
    parts.append(g("pop", d + 0.3, rect(bx(h), 56, BW, 30, LIME, 4) + txt(bx(h) + BW / 2, 76, str(h), 12, G, code=True, weight=600)))
parts.append(g("fade", t_replay, txt(12, 126, f"replay {HIS.REPLAYED} blocks", 13, LIME, "start", weight=600)))
parts.append(g("fade", t_arch, txt(12, 166, "archive node", 14, LW, "start", weight=600)))
for h in range(HIS.TIP + 1):
    parts.append(cell(h, 178, LW, G, t_arch + h * 0.06))
parts.append(g("pop", t_look, rect(bx(HIS.ASK), 178, BW, 30, LIME, 4) + txt(bx(HIS.ASK) + BW / 2, 198, str(HIS.ASK), 12, G, code=True, weight=600)))
parts.append(arrow(bx(HIS.ASK) + BW / 2, 236, bx(HIS.ASK) + BW / 2, 212, t_look, LIME))
parts.append(g("fade", t_look + 0.3, txt(bx(HIS.ASK) + BW / 2, 252, f"Alice: {HIS.BAL} ether, ready", 13, LIME, weight=600)))
parts.append(g("fade", t_disk, txt(180, 282, "Archive: about 2 to 12+ TB (late 2026)", 13, LW)))
figs["PastStates"] = both(*parts)

# ---------- 14 light client ----------
t_three2, t_keeps, t_asks, t_never, t_trust, t_two3, t_comm, t_mat = (
    T(14, "Part three", 0.3), T(14, "keeps headers", 3), T(14, "asks full", 4), T(14, "never runs", 5.8),
    T(14, "it trusts", 8), T(14, "two thirds", 9.4), T(14, "committee of", 10.4), T(14, "still maturing", 14))
parts = [g("fade", 0.2, txt(70, 22, "light client", 14, LW, weight=600) + rect(10, 32, 120, 126, P, 10, LW, 2)),
         g("fade", 0.3, txt(290, 22, "full node", 14, LW, weight=600) + rect(230, 32, 120, 126, P, 10, MUT, 2)
           + "".join(rect(244, 44 + i * 36, 92, 28, MID, 4) + txt(290, 63 + i * 36, "whole block", 12, LW) for i in range(3)))]
for i in range(4):
    parts.append(g("up", t_keeps + i * 0.15, rect(22, 44 + i * 26, 96, 18, LIME, 4) + txt(70, 57 + i * 26, "header", 12, G, weight=600)))
parts += [arrow(132, 66, 228, 66, t_asks, LW),
          g("fade", t_asks + 0.3, txt(180, 56, "proof?", 13, LW)),
          move(t_asks + 0.8, t_asks + 1.0, 70, 0, pill(146, 84, 68, 28, "proof", LW, LW, G, 13)),
          g("pop", t_never, pill(10, 164, 162, 28, "\u2717 runs no payments", P, CORAL, CORAL, 13))]
for i in range(DOTS):
    x, y = 100 + (i % 10) * 18, 208 + (i // 10) * 18
    parts.append(g("fade", t_trust + i * 0.02, dot(x, y, 6, MID, MUT, 1)))
    if i < SIGNED:
        parts.append(g("pop", t_two3 + i * 0.04, dot(x, y, 6, LIME)))
parts += [g("fade", t_comm, txt(52, 222, "committee", 13, LW) + txt(52, 240, f"of {COMMITTEE}", 13, LW)),
          g("fade", t_two3 + 0.8, txt(316, 222, "2/3+", 17, LIME, weight=600) + txt(316, 240, "signed", 13, LIME)),
          g("fade", t_trust, txt(184, 190, "it trusts the signers", 13, MUT, "start")),
          g("fade", t_comm + 0.4, txt(180, 266, f"{COMMITTEE} drawn as {DOTS} dots", 12, MUT)),
          cap("Cheaper, but it trusts more", t_mat, y=288, color=LW, fs=14)]
figs["LightHeaders"] = both(*parts)

# ---------- 15 eclipse ----------
t_learn, t_all, t_hide, t_broken, t_name2, t_one = (
    T(15, "learns everything", 0.5), T(15, "controls all", 2.8), T(15, "hide new", 4.4), T(15, "Broken blocks", 6.2),
    T(15, "eclipse attack", 8.6), T(15, "single honest", 10.4))
CX, CY = 130, 134
PEERS = [(52, 62), (208, 62), (52, 206), (208, 206)]
parts = [g("fade", t_learn, "".join(line(CX, CY, x, y, MUT) for x, y in PEERS)),
         g("fade", t_learn, "".join(dot(x, y, 17, P, MUT) for x, y in PEERS))]
for i, (x, y) in enumerate(PEERS):
    parts.append(g("pop", t_all + i * 0.18, dot(x, y, 17, CORAL) + txt(x, y + 5, "M", 15, INK, weight=600)))
parts += [g("fade", 0.3, dot(CX, CY, 38, P, LW, 3) + txt(CX, CY - 6, "you", 15, LW, weight=600)),
          during(t_learn, t_one + 0.5, txt(CX, CY + 16, str(ECL.ECLIPSED), 17, LW, code=True, weight=600)),
          g("pop", t_one + 0.6, txt(CX, CY + 16, str(ECL.HONEST_HEIGHT), 17, LIME, code=True, weight=600)),
          g("fade", t_hide, rect(248, 40, 8, 190, CORAL, 3) + pill(268, 88, 84, 84, "", P, LIME, LW)
            + txt(310, 116, "honest", 13, LIME, weight=600) + txt(310, 134, "chain", 13, LIME, weight=600)
            + txt(310, 158, str(ECL.HONEST_HEIGHT), 17, LW, code=True, weight=600)),
          g("fade", t_hide, txt(8, 30, f"they show block {ECL.ECLIPSED}", 13, CORAL, "start", weight=600)),
          during(t_broken, t_name2, g("shake", t_broken + 0.3, pill(46, 232, 168, 30, "\u2717 broken block", CORAL, CORAL, INK, 14))),
          g("fade", t_name2, txt(130, 248, "eclipse attack", 16, CORAL, weight=600)),
          drawn(f"M{CX + 38} {CY} L268 {CY}", t_one, LIME, 4.5),
          g("pop", t_one + 0.3, dot(232, CY, 13, LIME) + txt(232, CY + 4.5, "\u2713", 13, G, weight=600)),
          cap("In Bitcoin, one honest peer is enough", t_one + 0.8, y=284, fs=14)]
figs["FakePeers"] = both(*parts)

# ---------- 16 checkpoint ----------
t_co, t_soft2, t_new2, t_cp, t_src, t_cmp = (
    T(16, "no company", 0.8), T(16, "trust the software", 3.4), T(16, "new node needs", 5.8), T(16, "recent checkpoint", 6.6),
    T(16, "trusted source", 8), T(16, "Compare a few", 9.6))
parts = [g("pop", t_co, pill(30, 14, 300, 34, "\u2713 no company invents your balance", P, LIME, LIME, 14)),
         g("fade", t_soft2, pill(30, 56, 300, 34, "still trusted: the client software", P, CORAL, LW, 14)),
         g("fade", t_new2, txt(18, 122, "start", 13, MUT, "start") + txt(342, 122, "now", 13, MUT, "end"))]
for i in range(9):
    x = 18 + i * 37
    parts.append(g("fade", t_new2 + i * 0.04, rect(x, 132, 28, 28, MID, 5) + (line(x + 28, 146, x + 37, 146, MUT) if i < 8 else "")))
for i in range(6, 9):
    x = 18 + i * 37
    parts.append(g("fade", t_cp + 0.5 + (i - 6) * 0.3, rect(x, 132, 28, 28, LIME, 5)))
FX = 18 + 6 * 37 + 14
parts += [g("drop", t_cp, g("fade", t_cp, line(FX, 132, FX, 104, LW, 2.5) + f'<path d="M{FX} 104 l26 7 l-26 8 Z" fill="{LW}"/>')),
          g("fade", t_cp + 0.2, txt(FX - 8, 114, "checkpoint", 13, LW, "end", weight=600)),
          g("fade", t_new2 + 0.4, txt(120, 180, "early blocks: skipped", 13, MUT))]
for i, name in enumerate(["source 1", "source 2", "source 3"]):
    x = 24 + i * 108
    parts.append(g("up", t_src + i * 0.25, rect(x, 196, 96, 50, P, 8, LW) + txt(x + 48, 217, name, 13, LW)))
    parts.append(g("pop", t_cmp + 0.3 + i * 0.3, txt(x + 48, 239, "\u2713 same", 13, LIME, weight=600)))
parts.append(cap("Trust less, not nothing", t_cmp + 1.4, y=280))
figs["TrustedCheckpoint"] = both(*parts)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]* class="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures", "(timed)" if CARDS else "(placeholder times)")
