"""Generate the sd-validator-fleet short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-validator-fleet/figures.py src/components/shorts/figures/sd-validator-fleet
Every count and amount comes from sims/*.out, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in
public/shorts/sd-validator-fleet/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-validator-fleet"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


EST, FAIL, CLI = read("estimates.out"), read("failover.out"), read("clients.out")
FLEET, STAKE = (int(x) for x in one(EST, r"our validators (\d+) stake (\d+) eth"))
NETWORK = int(one(EST, r"network staked (\d+) eth")[0])
VOTES = round(float(one(EST, r"votes a second ([\d.]+)")[0]))
BLOCKS = round(float(one(EST, r"blocks a day ([\d.]+)")[0]))
HOUR = one(EST, r"one hour offline: behind ([\d.]+) eth")[0]
LONE = float(one(EST, r"second [\d.]+, behind ([\d.]+) eth")[0])
HOURS = int(one(EST, r"= (\d+) hours offline")[0])
FAST_MISS, FAST_SLASH, FAST_ETH = one(FAIL, r"fast: missed (\d+) validator epochs, slashed (\d+), behind ([\d.]+) eth")
SLOW_MISS, SLOW_SLASH, _, SLOW_ETH = one(FAIL, r"slow: missed (\d+) validator epochs, slashed (\d+), refused requests (\d+), behind ([\d.]+) eth")
QUIET, DEAD = (int(x) for x in one(FAIL, r"quiet (\d+) times, (\d+) really dead"))
CUT = dict((int(a), float(b)) for a, b in re.findall(r"client runs (\d+)% of all stake: second cut ([\d.]+) of 32", CLI))
assert FLEET == 10_000 and STAKE == 320_000 and (QUIET, DEAD) == (12, 4) and SLOW_SLASH == "0"

SIG = read("signer.out")
SLOT = int(one(SIG, r"block slot (\d+)")[0])
SRC, TGT = (int(x) for x in one(SIG, r"vote (\d+) to (\d+) head \w+: signed"))
HEAD1 = one(SIG, r"head (\w+): signed; same again")[0]
HEAD2 = one(SIG, r"same again: signed; head (\w+): refused")[0]
WRAP_A, WRAP_B = (int(x) for x in one(SIG, r"vote (\d+) to (\d+): refused"))
OLD1, OLD2 = (int(x) for x in one(SIG, r"machine 1 signed epochs (\d+) and (\d+)"))
LISTENED = [int(x) for x in one(SIG, r"standby listens ([\d, ]+);")[0].split(", ")]
NEW_EPOCH, NEW_HEAD = one(SIG, r"standby signs epoch (\d+) head (\w+)")
NEW_EPOCH = int(NEW_EPOCH)
STALE_HEAD = one(SIG, r"machine 1 asks epoch \d+ head (\w+): refused")[0]
BOTH_EPOCH, VIEW1, VIEW2 = one(SIG, r"two records: epoch (\d+) heads (\w+) and (\w+)")
EPOCHS = [OLD2, *LISTENED, NEW_EPOCH]
assert EPOCHS == list(range(OLD2, NEW_EPOCH + 1))


def n(v):
    return f"{int(v):,}"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.6), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def key(x, y, color=LIME, s=1.0):
    """A key, its ring centred on (x, y), pointing right."""
    return (circle(x, y, 7 * s, "none", color, 3) +
            line(f"M{x + 7 * s:g} {y:g} H{x + 28 * s:g} M{x + 20 * s:g} {y:g} v{6 * s:g} M{x + 27 * s:g} {y:g} v{6 * s:g}", color, 3))


def person(x, y, color=LW):
    return circle(x, y - 9, 6, color) + f'<path d="M{x - 11:g} {y + 10:g} a11 12 0 0 1 22 0 z" fill="{color}"/>'


def join(*parts):
    return "\n".join(parts)


# ---------- the growing diagram ----------
AY, BY, BW, BH = 66, 168, 122, 84          # machine 1 and the spare, at the same place on cards 5, 6, 9


def machine(y, title, stroke=LW, ink=LW, fill=P):
    return rect(8, y, BW, BH, fill, 10, stroke) + bold(69, y + 20, title, 14, ink) + txt(69, y + 40, "3 clients", 12)


def monitor(stroke=LW):
    return rect(8, 10, BW, 32, P, 8, stroke) + bold(69, 31, "monitor", 14)


def right_box(title, stroke=LW, top=66, h=186):
    return rect(236, top, 116, h, P, 12, stroke, 3 if stroke == LIME else 2) + bold(294, top + 21, title, 14)


figs = {}

# ---------- 1 cover ----------
cover = []
for i, x in enumerate((12, 72, 132)):
    cover.append(g("up", 0.2 + i * 0.2, rect(x, 40, 52, 184, P, 10, MID) +
                   "".join(rect(x + 10, 54 + k * 42, 32, 28, G, 5, LW) + circle(x + 26, 68 + k * 42, 4, LIME) for k in range(4))))
    cover.append(txt(x + 26, 244, f"site {i + 1}", 12))
cover.append(g("up", 0.9, rect(222, 40, 130, 184, P, 16, LIME, 4) + bold(287, 66, "signer", 17) + key(268, 100, LIME, 1.3)
               + "".join(rect(236, 130 + k * 28, 102, 20, G, 4) + line(f"M244 {140 + k * 28} H300", MUT, 3) + tick(322, 140 + k * 28)
                         for k in range(3))))
cover.append(drawn("M184 132 H218 m-9 -7 l9 7 l-9 7", 1.4, LW, 3))
figs["Cover"] = join(*cover, cap("one signer, one record", 1.8, y=278, fs=19))

# ---------- 2 the problem ----------
t_who, t_dies, t_little, t_copy, t_both, t_slash = (T(2, "Alice and", 0.4), T(2, "machine dies", 2.5), T(2, "lose a", 4.0),
                                                    T(2, "Start a", 5.0), T(2, "both copies", 6.5), T(2, "are slashed", 8.0))
figs["TheProblem"] = join(
    g("pop", t_who, person(34, 40) + txt(34, 68, "Alice", 12) + person(82, 40) + txt(82, 68, "Bob", 12)),
    g("fade", t_who + 0.4, line("M104 40 H144 m-8 -6 l8 6 l-8 6", LW)),
    g("up", t_who + 0.6, rect(154, 14, 198, 52, P, 10, LW) + bold(253, 37, "staking company", 14) + txt(253, 56, "runs their validators", 12)),
    g("fade", t_dies, rect(8, 84, 164, 178, P, 12, MID) + bold(90, 106, "machine down", 14)),
    g("fade", t_dies, rect(62, 118, 56, 46, G, 8, LW) + cross(90, 141, 12)),
    g("fade", t_dies + 0.3, txt(90, 188, "misses its votes", 13, LW)),
    g("pop", t_little, pill(30, 210, 120, 34, "loses a little", G, MUT, LW, 13)),
    g("fade", t_copy, rect(188, 84, 164, 178, P, 12, CORAL) + bold(270, 106, "a hasty copy", 14)),
    g("pop", t_copy + 0.2, rect(204, 118, 56, 46, G, 8, LW) + key(216, 141, LIME, 0.9)),
    g("pop", t_copy + 0.6, rect(280, 118, 56, 46, G, 8, LW) + key(292, 141, LIME, 0.9)),
    g("fade", t_both, txt(270, 188, "both sign", 13, LW)),
    g("pop", t_slash, pill(212, 210, 116, 34, "slashed", CORAL, CORAL, INK, 15)),
    cap("down is cheap, double is not", t_slash + 0.8),
)

# ---------- 3 requirements ----------
rows = [("never sign two that clash", T(3, "Never sign two", 1.4)), ("keep voting", T(3, "Keep voting,", 3.0)),
        ("survive failures", T(3, "Survive a", 5.0)), ("guard the keys", T(3, "keep the keys", 7.5))]
req = []
for i, (label, t) in enumerate(rows):
    y = 16 + i * 52
    req.append(g("up", t, rect(30, y, 300, 40, P, 10, CORAL if i == 0 else LW) + circle(56, y + 20, 13, CORAL if i == 0 else LIME)
                 + bold(56, y + 25, str(i + 1), 14, INK if i == 0 else G) + bold(80, y + 25, label, 15, LW, "start")))
t_win = T(3, "safety wins", 11.0)
figs["FourNeeds"] = join(*req, g("pop", t_win, pill(62, 232, 236, 32, "safety beats uptime", LIME, LIME, G, 15)))

# ---------- 4 how big ----------
t_val, t_stake, t_each, t_votes, t_blocks, t_speed = (T(4, "Ten thousand", 1.6), T(4, "with thirty", 2.8), T(4, "each votes", 5.0),
                                                      T(4, "about twenty", 6.6), T(4, "we also", 9.5), T(4, "Speed", 11.5))
dots = "".join(rect(32 + (i % 25) * 12, 40 + (i // 25) * 12, 8, 8, LW, 2) for i in range(100))
figs["HowBig"] = join(
    g("fade", t_val, bold(180, 24, f"{n(FLEET)} validators", 17) + dots + txt(180, 104, "one square: 100 validators", 12)),
    g("up", t_stake, pill(68, 116, 224, 30, f"x 32 ETH = {n(STAKE)} ETH", P, LW, LW, 14)),
    g("up", t_votes, rect(20, 164, 152, 84, P, 12, LIME) + bold(96, 204, str(VOTES), 30, LIME) + txt(96, 232, "votes a second", 13, LW)),
    g("up", t_blocks, rect(188, 164, 152, 84, P, 12, LIME) + bold(264, 204, f"about {BLOCKS}", 24, LIME) + txt(264, 232, "blocks a day", 13, LW)),
    g("fade", t_each, txt(96, 262, "one vote per epoch", 12)),
    g("fade", t_blocks + 0.4, txt(264, 262, f"if {NETWORK // 10**6}M ETH staked", 12)),
    cap("made-up fleet, easy speed", t_speed, y=288, fs=14),
)

# ---------- 5 first design ----------
t_mach, t_keys, t_spare, t_hear, t_take = (T(5, "Each machine", 1.6), T(5, "with the keys", 5.0), T(5, "A standby waits", 6.6),
                                           T(5, "If a monitor", 8.4), T(5, "takes over", 10.2))
net = right_box("network", MUT)
figs["FirstDesign"] = join(
    g("up", t_mach, machine(AY, "machine 1")),
    g("pop", t_keys, key(50, AY + 64)),
    g("fade", t_mach + 0.5, net),
    g("fade", t_keys + 0.5, drawn("M132 108 H232 m-9 -6 l9 6 l-9 6", t_keys + 0.5) + txt(201, 98, "votes", 13)),
    g("up", t_spare, machine(BY, "standby", MID, MUT) + key(50, BY + 64, MUT)),
    g("fade", t_hear, monitor() + line("M46 42 V66", LIME, 3) + txt(56, 58, "heartbeat", 12, LIME, "start")),
    g("fade", t_take, line("M132 26 H168 V210 H136 m9 -6 l-9 6 l9 6", LIME, 2.5, True)),
    g("fade", t_take + 0.2, txt(174, 170, "silent?", 12, LIME, "start") + txt(174, 186, "take over", 12, LIME, "start")),
    cap("a standby that jumps in fast", t_take + 1.0),
)

# ---------- 6 what breaks ----------
t_break, t_fine, t_nothing, t_start, t_own, t_differ, t_slash = (
    T(6, "breaks.", 2.2), T(6, "is fine,", 3.6), T(6, "monitor hears", 5.4), T(6, "standby starts", 6.8),
    T(6, "Each keeps", 8.4), T(6, "votes differ,", 11.0), T(6, "are slashed", 13.6))


def vote(y, head, color, t, dy):
    return g("pop", t, move(t + 0.1, -110, dy, rect(242, y, 104, 40, G, 8, color) + bold(294, y + 17, f"epoch {BOTH_EPOCH}", 12) + bold(294, y + 33, f"head {head}", 13, color)))


figs["CutLine"] = join(
    monitor(),
    during(0.2, t_break, line("M46 42 V66", LIME, 3)),
    g("fade", t_break, line("M46 42 V50 M46 60 V66", CORAL, 3) + cross(46, 55, 8)),
    machine(AY, "machine 1"),
    key(50, AY + 64),
    g("pop", t_fine, tick(117, AY + 16)),
    machine(BY, "standby", MID, MUT),
    key(50, BY + 64, MUT),
    right_box("network", MUT),
    vote(100, VIEW1, LIME, t_fine + 0.3, 0),
    g("fade", t_nothing, txt(142, 30, "hears nothing", 13, CORAL, "start")),
    g("fade", t_start, machine(BY, "standby", LIME) + key(50, BY + 64)),
    vote(172, VIEW2, CORAL, t_start + 0.5, 30),
    g("pop", t_own, pill(140, 66, 84, 28, "own record", P, MUT, LW, 12)),
    g("pop", t_own + 0.4, pill(140, 224, 84, 28, "own record", P, MUT, LW, 12)),
    g("pop", t_differ, bold(294, 160, "not equal", 14, CORAL)),
    g("pop", t_slash, rect(8, AY, BW, BH, "none", 10, CORAL, 4) + rect(8, BY, BW, BH, "none", 10, CORAL, 4)),
    g("pop", t_slash + 0.2, pill(246, 216, 96, 30, "slashed", CORAL, CORAL, INK, 14)),
    cap("quiet is not dead", t_slash + 0.9, color=CORAL),
)

# ---------- 8 the sum ----------
t_price, t_hour, t_lone, t_out, t_crowd, t_never = (T(8, "Price one", 1.6), T(8, "An hour offline", 3.0), T(8, "One lone", 6.0),
                                                    T(8, "forced out.", 10.0), T(8, "in a crowd,", 11.4), T(8, "So never", 13.6))
figs["TheScale"] = join(
    g("fade", t_price, f'<path d="M180 92 L158 214 H202 Z" fill="{MID}"/>' + line("M54 64 L306 120", LW, 5) + circle(180, 92, 7, LIME)
      + txt(100, 258, "one validator, made-up network", 12)),
    g("fade", t_hour, line("M54 64 L26 122 M54 64 L82 122", MUT, 2) + rect(18, 122, 72, 8, LW, 3)),
    g("drop", t_hour, g("fade", t_hour, rect(46, 108, 16, 14, LIME, 3))),
    g("fade", t_hour + 0.3, bold(62, 156, "1 hour offline", 14) + bold(62, 178, f"{HOUR} ETH", 14, LIME)),
    g("fade", t_lone, line("M306 120 L278 178 M306 120 L334 178", MUT, 2) + rect(270, 178, 72, 8, LW, 3)),
    g("drop", t_lone, g("fade", t_lone, rect(280, 136, 52, 42, CORAL, 6)
                              + line("M288 152 q5 -8 10 0 t10 0 t10 0 t8 0", INK, 2) + line("M288 166 q5 -8 10 0 t10 0 t10 0 t8 0", INK, 2))),
    g("fade", t_lone + 0.4, bold(284, 208, "1 double signature", 13) + bold(284, 230, f"{LONE:.2f} ETH", 15, CORAL)),
    g("pop", t_lone + 1.8, bold(150, 30, f"= {HOURS} hours offline", 17, CORAL)),
    g("pop", t_out, pill(256, 14, 96, 28, "forced out", CORAL, CORAL, INK, 13)),
    g("fade", t_crowd, bold(278, 258, "in a crowd: far more", 12, CORAL)),
    cap("safety before uptime", t_never, y=286),
)

# ---------- 9 one signer ----------
t_take, t_put, t_ask, t_write, t_check, t_fence, t_old = (
    T(9, "Take the", 1.8), T(9, "put them", 2.8), T(9, "Machines can", 5.0), T(9, "It writes", 7.0),
    T(9, "checks every", 8.8), T(9, "a fence.", 11.2), T(9, "replaced machine", 12.4))


def record_row(y, s, color=LIME):
    return rect(244, y, 100, 24, G, 5) + txt(250, y + 16, s, 12, LW, "start") + tick(332, y + 12, color, 2.5)


figs["OneSigner"] = join(
    machine(AY, "machine 1"),
    machine(BY, "standby", MID, MUT),
    g("up", t_put, right_box("remote signer", LIME, 30, 222)),
    # the keys leave the machines for the vault
    during(0.1, t_take + 0.4, key(50, AY + 64)),
    during(0.1, t_take + 0.4, key(50, BY + 64, MUT)),
    g("fade", t_take + 0.4, move(t_put + 0.4, -228, 66, key(278, 64))),
    g("fade", t_take + 0.4, move(t_put + 0.6, -228, 134, key(278, 98, LIME))),
    g("fade", t_ask, drawn("M132 108 H232 m-9 -6 l9 6 l-9 6", t_ask) + txt(167, 98, "please sign", 13)),
    g("fade", t_write, txt(294, 134, "record", 13)),
    g("up", t_write + 0.2, record_row(142, f"slot {SLOT}")),
    g("up", t_write + 0.6, record_row(170, f"epoch {OLD1}")),
    g("up", t_check, record_row(198, f"epoch {OLD2}")),
    g("fade", t_put + 1.0, txt(294, 244, "e.g. Web3Signer", 12)),
    g("fade", t_fence, rect(204, 30, 8, 222, LIME, 3) + txt(198, 46, "fence", 13, LIME, "end")),
    g("fade", t_old, rect(8, AY, BW, BH, "none", 10, CORAL, 3) + txt(69, AY + 68, "replaced", 13, CORAL)),
    g("fade", t_old + 0.6, drawn("M132 134 H198", t_old + 0.6, CORAL, 3)),
    g("pop", t_old + 1.2, cross(204, 134, 9) + bold(168, 158, "no", 16, CORAL)),
    cap("the record decides, not the asker", t_old + 1.8),
)

# ---------- 10 three rules ----------
t_blk, t_slot, t_votes, t_sur, t_span, t_same = (T(10, "A second,", 1.6), T(10, "slot being", 3.4), T(10, "A second, different vote", 5.6),
                                                 T(10, "a surround", 9.0), T(10, "A new one", 11.4), T(10, "very same", 14.0))


def answer(x, y, label, ok, t):
    color = LIME if ok else CORAL
    mark = tick(x + 78, y + 14, color, 3) if ok else cross(x + 78, y + 14, 6, color, 3)
    return g("pop", t, rect(x, y, 96, 28, P, 7, color) + bold(x + 38, y + 19, label, 13) + mark)


XE = {e: 36 + (e - WRAP_A + 1) * 58 for e in range(WRAP_A - 1, WRAP_B + 2)}
axis = line(f"M{min(XE.values()) - 12} 222 H{max(XE.values()) + 12}", MUT, 2) + "".join(circle(XE[e], 222, 4, MUT) + txt(XE[e], 240, str(e), 12) for e in XE)
figs["ThreeRules"] = join(
    g("fade", t_blk, bold(12, 33, f"slot {SLOT}", 14, LW, "start")),
    answer(136, 14, "block A", True, t_blk + 0.3),
    answer(248, 14, "block B", False, t_slot),
    g("fade", t_votes, bold(12, 79, f"epoch {TGT}", 14, LW, "start")),
    answer(136, 60, f"head {HEAD1}", True, t_votes + 0.3),
    answer(248, 60, f"head {HEAD2}", False, t_votes + 1.6),
    g("fade", t_sur, axis + txt(12, 116, "epochs", 12, MUT, "start")),
    g("fade", t_sur + 0.3, drawn(f"M{XE[SRC]} 222 C{XE[SRC]} 188 {XE[TGT]} 188 {XE[TGT]} 222", t_sur + 0.3, LIME, 4)
      + bold((XE[SRC] + XE[TGT]) / 2, 188, "signed", 12, LIME)),
    g("fade", t_span, drawn(f"M{XE[WRAP_A]} 222 C{XE[WRAP_A]} 112 {XE[WRAP_B]} 112 {XE[WRAP_B]} 222", t_span, CORAL, 4)),
    g("pop", t_span + 0.9, bold((XE[WRAP_A] + XE[WRAP_B]) / 2, 128, "wraps around: refused", 14, CORAL)),
    g("pop", t_same, pill(62, 254, 236, 30, "same message again: fine", P, LIME, LW, 13)),
)

# ---------- 11 listen first ----------
t_stop, t_silent, t_min, t_hears, t_dop, t_miss = (T(11, "but the", 1.8), T(11, "stays silent", 3.6), T(11, "That is", 8.0),
                                                   T(11, "If it", 10.4), T(11, "doppelganger", 13.0), T(11, "It can", 14.6))
cells = []
for i in range(3):
    x = 34 + i * 100
    t = t_silent + 0.4 + i * 1.0
    cells.append(rect(x, 100, 92, 40, P, 8, MID))
    cells.append(g("grow", t, rect(x, 100, 92, 40, MID, 8)))
    cells.append(bold(x + 46, 125, f"epoch {i + 1}", 13))
figs["ListenFirst"] = join(
    g("up", t_stop, rect(104, 14, 152, 42, P, 10, LIME) + bold(180, 40, "standby", 15)),
    g("fade", t_silent, txt(180, 78, "silent, listening for its own keys", 13, LW)),
    g("fade", t_silent, "".join(cells)),
    g("fade", t_min, line("M34 150 V156 H326 V150", MUT, 2) + txt(180, 174, "about 12 to 20 minutes", 13)),
    g("up", t_hears, rect(14, 188, 156, 50, P, 10, CORAL) + bold(92, 209, "hears its keys", 14) + bold(92, 229, "stay off", 14, CORAL)),
    g("up", t_hears + 1.0, rect(190, 188, 156, 50, P, 10, LIME) + bold(268, 209, "hears nothing", 14) + bold(268, 229, "ask to start", 14, LIME)),
    g("fade", t_dop, txt(180, 260, "doppelganger protection", 13, MUT)),
    cap("a backstop, not the fence", t_miss, y=286),
)

# ---------- 12 mix clients ----------
t_bug, t_count, t_ten, t_three, t_six, t_split, t_big = (
    T(12, "Suppose a", 1.6), T(12, "second slashing cut", 4.6), T(12, "a tenth", 8.0), T(12, "three tenths,", 11.4),
    T(12, "six tenths,", 13.4), T(12, "Split the", 15.0), T(12, "biggest crowd.", 16.4))
mix = [g("fade", t_bug, txt(8, 18, "client's share of all stake", 12, MUT, "start") + txt(352, 18, "lost, of 32 ETH", 12, MUT, "end"))]
for i, (share, t) in enumerate(((10, t_ten), (30, t_three), (60, t_six))):
    y = 30 + i * 40
    w = 196 * CUT[share] / 32
    mix.append(g("fade", t_bug + 0.2, bold(8, y + 20, f"{share}%", 15, LW, "start") + rect(54, y, 196, 28, P, 6, MID)))
    mix.append(g("fade", t, g("grow", t, rect(54, y, w, 28, CORAL, 6))))
    mix.append(g("pop", t + 0.6, bold(352, y + 20, "all 32" if CUT[share] == 32 else f"{CUT[share]:.1f}", 15, CORAL, "end")))
mix.append(g("fade", t_split, txt(180, 180, "our fleet, split four ways", 13, LW)))
for i in range(4):
    bad = i == 1
    mix.append(g("up", t_split + i * 0.15, rect(14 + i * 84, 190, 80, 52, P, 8, LIME) + bold(54 + i * 84, 212, f"client {'ABCD'[i]}", 13)
                 + txt(54 + i * 84, 232, n(FLEET // 4), 12)))
    if bad:
        mix.append(g("fade", t_split + 1.2, rect(14 + i * 84, 190, 80, 52, "none", 8, CORAL, 4)))
mix.append(g("fade", t_split + 1.4, txt(138, 260, "bug hits one part", 12, CORAL)))
figs["MixClients"] = join(*mix, cap("avoid the biggest crowd", t_big, y=288))

# ---------- 13 spread and watch ----------
t_three, t_lose, t_missed, t_share, t_third, t_page, t_two = (
    T(13, "three data", 1.8), T(13, "losing one", 3.4), T(13, "Watch missed", 5.8), T(13, "Watch how", 7.0),
    T(13, "no client", 12.4), T(13, "page someone", 14.8), T(13, "two machines", 17.0))
spread = []
for i, x in enumerate((8, 126, 244)):
    spread.append(g("up", t_three + i * 0.2, rect(x, 10, 108, 96, P, 10, LW) + bold(x + 54, 30, f"site {i + 1}", 13)
                    + "".join(rect(x + 14 + (k % 2) * 44, 40 + (k // 2) * 30, 36, 24, G, 5, LIME) for k in range(4))))
spread.append(g("fade", t_lose, rect(126, 10, 108, 96, P, 10, CORAL, 3) + bold(180, 50, "dark", 16, CORAL) + txt(180, 76, "only offline", 13, LW)))


def watch(y, label, fill_w, color, t):
    return g("up", t, rect(8, y, 344, 28, P, 8, MID) + txt(18, y + 19, label, 13, LW, "start") + rect(214, y + 9, 126, 10, G, 5)
             + rect(214, y + 9, fill_w, 10, color, 5))


spread.append(watch(114, "missed votes", 14, LIME, t_missed))
spread.append(watch(146, "share on one client", 36, LIME, t_share))
spread.append(watch(178, "share in one site or cloud", 42, LIME, t_share + 1.2))
spread.append(g("fade", t_third, bold(180, 224, "network goal: no client past a third", 13, LW)))
spread.append(g("up", t_page, rect(8, 232, 344, 28, P, 8, CORAL) + txt(18, 251, "signer refusals", 13, LW, "start")
                + bold(252, 251, "page someone", 13, CORAL)))
spread.append(g("shake", t_page + 0.4, g("fade", t_page + 0.4, circle(330, 246, 7, CORAL))))
figs["SpreadWatch"] = join(*spread, cap("a refusal may mean two askers", t_two, y=284, color=CORAL, fs=14))

# ---------- 14 the walk ----------
t_vote, t_frz, t_listen, t_101, t_nothing, t_ask, t_keep, t_wake, t_same, t_ref, t_alarm = (
    T(14, "votes in", 2.0), T(14, "then freezes.", 4.0), T(14, "The standby", 5.4), T(14, "through epochs", 6.2),
    T(14, "hears nothing.", 9.6), T(14, "It asks", 11.0), T(14, "record keeps", 14.0), T(14, "wakes with", 15.4),
    T(14, "same epoch.", 17.4), T(14, "Refused,", 18.6), T(14, "alarm rings.", 19.6))
walk = []
for i, e in enumerate(EPOCHS):
    walk.append(rect(8 + i * 70, 8, 64, 28, P, 6, MID) + txt(40 + i * 70, 27, str(e), 13))


def lit(i, t, color=LIME):
    return g("fade", t, rect(8 + i * 70, 8, 64, 28, color, 6) + bold(40 + i * 70, 27, str(EPOCHS[i]), 13, G))


walk += [lit(0, t_vote)] + [lit(i, t_101 + (i - 1) * 0.8, LW) for i in (1, 2, 3)] + [lit(4, t_ask)]
walk.append(rect(8, 56, 118, 76, P, 10, LW) + bold(67, 82, "machine 1", 14))
walk.append(rect(8, 160, 118, 76, P, 10, MID) + bold(67, 186, "standby", 14, MUT))
walk.append(rect(216, 48, 136, 192, P, 12, LIME, 3) + bold(284, 70, "signer record", 14))


def entry(y, a, b, color):
    return rect(224, y, 120, 40, G, 6, color) + bold(284, y + 17, a, 13) + txt(284, y + 33, b, 12, color)


walk.append(g("fade", t_vote, during(t_vote, t_frz, drawn("M130 94 H212 m-8 -6 l8 6 l-8 6", t_vote))))
walk.append(g("up", t_vote + 0.4, entry(132, f"epoch {OLD2}", "head from 1", LIME)))
walk.append(during(t_frz, t_wake, rect(8, 56, 118, 76, MID, 10, MUT, 2, True) + bold(67, 82, "machine 1", 14, MUT) + bold(67, 112, "frozen", 14, LW)))
walk.append(g("fade", t_listen, rect(8, 160, 118, 76, "none", 10, LIME, 2) + bold(67, 186, "standby", 14)))
walk.append(during(t_listen, t_ask, txt(67, 214, "listening", 13, LIME)))
walk.append(g("fade", t_nothing, during(t_nothing, t_ask, txt(170, 196, "silence", 13, MUT))))
walk.append(g("fade", t_ask, drawn("M130 206 H212 m-8 -6 l8 6 l-8 6", t_ask) + txt(67, 214, f"{NEW_EPOCH}, head {NEW_HEAD}", 13, LIME)))
walk.append(g("up", t_keep, entry(184, f"epoch {NEW_EPOCH}", f"head {NEW_HEAD}, standby", LIME)))
walk.append(g("fade", t_wake, txt(67, 108, "awake, old view", 12, CORAL)))
walk.append(g("fade", t_same, drawn("M130 94 H212 m-8 -6 l8 6 l-8 6", t_same, CORAL, 3) + txt(171, 84, f"{NEW_EPOCH}, head {STALE_HEAD}", 12, CORAL)))
walk.append(g("pop", t_ref, pill(228, 78, 112, 32, "refused", CORAL, CORAL, INK, 15)))
walk.append(g("shake", t_alarm, g("fade", t_alarm, pill(142, 118, 62, 28, "alarm", P, CORAL, CORAL, 13))))
figs["FreezeWake"] = join(*walk, cap("one epoch, one vote", t_alarm + 0.6, y=278))

# ---------- 15 the trade-off ----------
t_month, t_dead, t_fast, t_fslash, t_feth, t_slow, t_snone, t_seth = (
    T(15, "Our toy", 1.6), T(15, "only four", 4.0), T(15, "The fast standby", 6.0), T(15, "seven hundred", 7.8),
    T(15, "about one hundred", 10.4), T(15, "The slow", 13.0), T(15, "none slashed,", 14.8), T(15, "about a quarter", 16.2))
trade = [g("fade", t_month, "".join(rect(70 + i * 19, 10, 14, 18, MID, 3, MUT, 1) for i in range(QUIET)))]
trade.append(g("fade", t_dead, "".join(rect(70 + i * 19, 10, 14, 18, CORAL, 3) for i in range(DEAD))
               + txt(180, 46, f"{QUIET} quiet machines, {DEAD} really dead", 13, LW)))
trade.append(g("fade", t_fast, bold(166, 70, "fast standby", 14, CORAL)) + g("fade", t_slow, bold(290, 70, "slow, fenced", 14, LIME)))
for i, label in enumerate(("votes missed", "slashed", "ETH behind")):
    y = 82 + i * 56
    trade.append(g("fade", t_month + 0.4, rect(8, y, 344, 48, P, 8, MID) + txt(18, y + 29, label, 13, LW, "start")))
trade.append(g("pop", t_fast + 0.4, bold(166, 112, n(FAST_MISS), 18, LW)))
trade.append(g("pop", t_fslash, bold(166, 168, n(FAST_SLASH), 20, CORAL)))
trade.append(g("pop", t_feth, bold(166, 224, f"{float(FAST_ETH):.0f}", 20, CORAL)))
trade.append(g("pop", t_slow + 0.6, bold(290, 112, n(SLOW_MISS), 18, LW)))
trade.append(g("pop", t_snone, bold(290, 168, SLOW_SLASH, 20, LIME)))
trade.append(g("pop", t_seth, bold(290, 224, f"{float(SLOW_ETH):.2f}", 20, LIME)))
figs["CarefulCosts"] = join(*trade, cap("our made-up month", t_seth + 0.6, y=276, color=MUT, fs=14))

# ---------- 16 two records ----------
t_two, t_twice, t_back, t_share, t_refuse, t_move, t_file, t_line, t_old, t_new = (
    T(16, "A second signer", 1.6), T(16, "a clashing", 3.8), T(16, "So can", 5.4), T(16, "Copies must", 7.6),
    T(16, "refuse when", 9.2), T(16, "Moving keys?", 11.2), T(16, "history too,", 12.4), T(16, "one line", 16.2),
    T(16, "old before", 17.6), T(16, "new from", 18.8))


def small_signer(x, title, color):
    return rect(x, 14, 110, 62, P, 10, color) + bold(x + 55, 35, title, 13) + rect(x + 10, 46, 90, 20, G, 4) + txt(x + 55, 60, "own record", 12)


bad = [g("up", t_two, small_signer(24, "signer 1", LW)), g("up", t_two + 0.3, small_signer(226, "signer 2", LW))]
bad.append(g("pop", t_twice, tick(150, 45) + tick(210, 45) + bold(180, 72, "both sign", 12, CORAL)))
bad.append(g("fade", t_back, rect(46, 90, 268, 30, P, 8, CORAL, 2, True) + txt(180, 110, "old backup: forgets what it signed", 13, CORAL)))
bad.append(g("up", t_share, rect(46, 128, 268, 30, P, 8, LIME) + bold(180, 148, "one shared record", 13)))
bad.append(g("pop", t_refuse, bold(180, 177, "can't reach it? refuse", 14, LIME)))
# the handover
bad.append(g("fade", t_move, line("M20 232 H340", MUT, 3) + txt(20, 270, "time", 12, MUT, "start")))
bad.append(g("fade", t_file, move(t_file + 0.6, -190, 0, rect(240, 188, 92, 26, LW, 6) + bold(286, 206, "EIP-3076", 13, G))))
bad.append(g("fade", t_line, line("M180 208 V256", LIME, 4) + txt(180, 272, "handover", 12, LIME)))
bad.append(g("fade", t_old, rect(20, 222, 156, 20, CORAL, 5) + bold(98, 237, "old signer", 12, INK)))
bad.append(g("fade", t_new, rect(184, 222, 156, 20, LIME, 5) + bold(262, 237, "new signer", 12, G)))
figs["TwoRecords"] = join(*bad)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures: {', '.join(figs)}")
