"""Generate the sol-expiry short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sol-expiry/figures.py src/components/shorts/figures/sol-expiry
Block heights and counts come from sims/*.out, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in
public/shorts/sol-expiry/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sol-expiry"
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
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    out = re.findall(pattern, text)
    assert len(out) == 1, (pattern, out)
    return out[0]


EXP, RET, WLK = read("expiry"), read("retry"), read("walk")
AGE = one(EXP, r"max processing age (\d+) blocks")
SECS = one(EXP, r"window at \d+ ms a block: (\d+) s")
LAST = one(EXP, r"last valid block height (\d+)")
SIGNED_AT = one(WLK, r"signed A at block (\d+)")
FINAL_AT = one(WLK, r"block (\d+) is final")
RESENDS = one(WLK, r"resent the same bytes (\d+) times")
LAST_B, LANDED_B = one(WLK, r"signed B at block \d+, last valid (\d+), landed in block (\d+)")
TOY_BLOCKS = one(EXP, r"toy timer: after \d+ s only (\d+) of")
FOUND_AT = one(EXP, r"history search finds block (\d+)")
GAP = one(EXP, r"after (\d+) blocks: recent search finds nothing")
TOY_REBUILD = one(EXP, r"rebuilt after (\d+) blocks")
AMT = one(WLK, r"Alice got (\d+) SOL, once")
TWICE = one(EXP, r"both landed, Alice got (\d+) SOL")
HABITS = {name: int(n) for name, n in re.findall(r"^(.+): paid twice or more (\d+) of", RET, re.M)}
RUNS = one(RET, r"rebuild on timeout: paid twice or more \d+ of (\d+)")
assert HABITS["wait, then look"] == 0 and len(HABITS) == 4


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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def line(d, color=LW, sw=3, dash=False):
    s = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def draw(t, d, color=LW, sw=3):
    return f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'


def pill(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 10, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def env(x, y, name, sub, fill=LW, w=92, h=48, ink=G):
    """A signed transaction: an envelope with its name and the blockhash it carries."""
    flap = line(f"M{x + 6} {y + 4} L{x + w / 2} {y + 13} L{x + w - 6} {y + 4}", ink, 1.5)
    return rect(x, y, w, h, fill, 7) + flap + txt(x + w / 2, y + 29, name, 14, ink, weight=600) + txt(x + w / 2, y + 43, sub, 12, ink)


def cross(x, y, color=CORAL, r=9):
    return line(f"M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}", color, 4)


def tick(x, y, color=LIME):
    return line(f"M{x - 9} {y} l7 7 l12 -14", color, 4)


def block(x, y, label, fill=MID, ink=LW, w=44, h=36):
    return rect(x, y, w, h, fill, 6) + txt(x + w / 2, y + h / 2 + 5, label, 13, ink, weight=600)


def cap(s, t, y=282, color=LIME, fs=15):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- cover ----------
figs["Cover"] = join(
    f'<circle cx="180" cy="128" r="104" fill="none" stroke="{MID}" stroke-width="14"/>',
    draw(0.4, "M180 24 A104 104 0 1 1 90 180", LIME, 14),
    env(112, 92, "pay Alice", f"{AMT} SOL · signed", LW, 136, 68),
    txt(180, 188, "use by block " + LAST, 14, LW, weight=600),
    cap("after that, it is dead", 1.2, 272),
)

# ---------- card 2: the quiet withdrawal ----------
t_ask, t_sign, t_send, t_ans, t_nothing, t_lost, t_slow = (
    T(2, "Alice asks", 0.3), T(2, "signs", 1.8), T(2, "sends it", 3.0), T(2, "answers", 4.6),
    T(2, "nothing shows up", 6.4), T(2, "lost", 7.8), T(2, "only slow", 8.6))
figs["QuietWithdrawal"] = join(
    pill(8, 24, 104, 44, "sender", P, LW, LW, 14), txt(60, 16, "exchange", 12, MUT),
    pill(248, 24, 104, 44, "RPC node", P, LW, LW, 14),
    g("fade", t_ask, txt(60, 90, "Alice wants " + AMT, 13, LW, weight=600)),
    g("pop", t_sign, move(t_send, -238, 0, env(246, 96, "tx A", "signed", LW, 92))),
    g("fade", t_ans, draw(t_ans, "M236 46 H128", LIME, 3) + line("M134 40 L124 46 L134 52", LIME, 3)
      + txt(180, 36, "signature", 13, LIME, weight=600)),
    txt(16, 184, "chain", 13, MUT, "start"),
    "".join(block(16 + i * 56, 192, str(int(SIGNED_AT) + 1 + i), P) for i in range(4)),
    "".join(g("pop", t_nothing + 0.35 * i, block(16 + i * 56, 192, str(int(SIGNED_AT) + 1 + i), MID)
              + txt(38 + i * 56, 246, "no tx A", 12, MUT)) for i in range(4)),
    rect(248, 164, 104, 76, P, 10, LW), txt(300, 188, "Alice has", 13, MUT), txt(300, 224, "0", 28, LW, weight=600),
    g("pop", t_lost, pill(20, 254, 130, 34, "lost?", P, CORAL, CORAL, 16)),
    g("pop", t_slow, pill(210, 254, 130, 34, "only slow?", P, LIME, LIME, 16)),
)

# ---------- card 4: two guards, the cheque ----------
t_cheque, t_again, t_list, t_void, t_short, t_dead = (
    T(4, "signed cheque", 0.4), T(4, "hand it in", 2.2), T(4, "lists the cheques", 4.0), T(4, "void after", 6.4),
    T(4, "stay short", 8.4), T(4, "old cheque is dead", 9.8))


def cheque(x, y, fill="#fff"):
    return (rect(x, y, 150, 74, fill, 8) + txt(x + 12, y + 22, "Cheque no. 7", 13, G, "start", 600)
            + txt(x + 12, y + 44, "pay Bob 5", 13, G, "start") + line(f"M{x + 92} {y + 62} q10 -16 18 -4 t22 -6", G, 2))


figs["TwoGuards"] = join(
    g("up", t_cheque, cheque(12, 24)),
    rect(214, 14, 138, 132, P, 10, LW), txt(283, 36, "bank: paid list", 13, MUT),
    g("fade", t_list, g("out", t_short + 0.8, txt(283, 68, "no. 7 paid ✓", 14, LIME, weight=600))),
    g("fade", t_short + 1.1, txt(283, 68, "(dropped)", 13, MUT)),
    # the copy slides to the bank and bounces
    g("fade", t_again, move(t_again + 0.5, -40, 0, pill(62, 112, 130, 30, "copy of no. 7", "#fff", "#fff", G, 13))),
    g("out", t_short + 0.8, g("pop", t_list + 0.7, cross(200, 127) + txt(283, 108, "already paid", 13, CORAL, weight=600))),
    g("pop", t_void, rect(84, 70, 86, 24, CORAL, 5) + txt(127, 87, "till day 9", 13, INK, weight=600)),
    g("up", t_short, rect(12, 168, 340, 58, P, 10, LW) + txt(68, 202, "today:", 14, MUT)),
    g("fade", t_short, g("out", t_short + 0.7, txt(130, 204, "day 2", 18, LW, weight=600))),
    g("fade", t_short + 1.0, txt(134, 204, "day 10", 18, LW, weight=600)),
    g("pop", t_dead, pill(206, 180, 134, 34, "too old: dead", CORAL, CORAL, INK, 14)),
    cap("seen list + use-by date", t_dead + 0.8),
)

# ---------- card 5: the blockhash is the use-by date ----------
t_carry, t_nononce, t_recent, t_age, t_secs, t_never = (
    T(5, "carries a recent blockhash", 1.0), T(5, "no account nonce", 4.0), T(5, "stay recent", 5.8),
    T(5, "one hundred fifty", 7.4), T(5, "thirty seconds", 10.2), T(5, "never run", 12.6))
BAR_X, BAR_W = 20, 240
figs["UseByHash"] = join(
    rect(8, 10, 212, 126, P, 12, LW), txt(20, 32, "tx A message", 13, MUT, "start"),
    pill(20, 42, 188, 24, "accounts", MID, MID, LW, 13),
    pill(20, 72, 188, 24, "instructions", MID, MID, LW, 13),
    pill(20, 102, 188, 24, "blockhash", MID, MID, LW, 13),
    g("pop", t_carry, pill(20, 102, 188, 24, "blockhash of " + SIGNED_AT, LIME, LIME, G, 13)),
    g("pop", t_nononce, pill(236, 42, 116, 40, "nonce", P, CORAL, MUT, 14, True) + cross(338, 44, CORAL, 7)),
    g("fade", t_nononce, txt(294, 102, "no account", 13, CORAL, weight=600) + txt(294, 120, "nonce", 13, CORAL, weight=600)),
    g("fade", t_recent, txt(20, 166, "block height", 13, MUT, "start") + rect(BAR_X, 176, BAR_W, 30, MID, 6)),
    f'<rect class="grow" style="--d:{t_age:.2f}s" x="{BAR_X}" y="176" width="{BAR_W}" height="30" rx="6" fill="{LIME}"/>',
    g("fade", t_recent, txt(BAR_X + 4, 226, SIGNED_AT, 13, LW, "start", 600)),
    g("fade", t_age + 0.7, txt(BAR_X + BAR_W - 2, 226, LAST, 13, LW, "end", 600)),
    g("pop", t_age + 0.5, txt(140, 196, AGE + " blocks", 14, G, weight=600)),
    g("pop", t_secs, txt(140, 250, f"about {SECS} seconds", 15, LIME, weight=600)),
    g("pop", t_never, rect(268, 176, 84, 30, CORAL, 6) + txt(310, 196, "rejected", 13, INK, weight=600)),
    cap("at the time of writing", t_secs + 0.3, 282, MUT, 13),
)

# ---------- card 6: the same bytes land once ----------
t_rem, t_again6, t_already, t_late, t_old, t_once = (
    T(6, "remember", 0.6), T(6, "same signed bytes", 3.6), T(6, "already processed", 6.0), T(6, "too late", 7.8),
    T(6, "too old", 9.6), T(6, "one signature", 11.0))
figs["LandsOnce"] = join(
    rect(214, 10, 138, 112, P, 10, LW), txt(283, 32, "recently run", 13, MUT),
    g("pop", t_rem + 0.8, pill(226, 44, 114, 30, "tx A ✓", LIME, LIME, G, 14)),
    g("fade", t_rem, move(t_rem + 0.3, -130, 0, env(132, 24, "tx A", "first", LW, 70, 46))),
    g("out", t_late - 0.3, g("fade", t_again6, move(t_again6 + 0.4, -96, 0, env(108, 90, "tx A", "copy", LW, 84)))),
    g("out", t_late - 0.3, g("pop", t_already, cross(205, 114) + txt(283, 100, "already", 13, CORAL, weight=600)
                             + txt(283, 116, "processed", 13, CORAL, weight=600))),
    g("fade", t_late, line("M12 150 H348", MID, 2, True) + txt(180, 170, "much later: past block " + LAST, 13, LW, weight=600)),
    g("fade", t_late + 0.2, move(t_late + 0.5, -96, 0, env(108, 184, "tx A", "copy", LW, 84))),
    g("pop", t_old, cross(205, 208) + pill(228, 192, 112, 34, "too old", CORAL, CORAL, INK, 14)),
    g("up", t_once, rect(8, 248, 344, 40, P, 10, LIME) + txt(180, 273, f"one signature: Alice gets {AMT}, once", 14, LIME, weight=600)),
)

# ---------- card 7: resend the same bytes ----------
t_save, t_send7, t_quiet, t_very, t_twice, t_habit, t_end = (
    T(7, "save the signed bytes", 0.5), T(7, "Then send", 3.0), T(7, "Silence", 3.9), T(7, "very bytes again", 5.0),
    T(7, "Copies cannot", 7.4), T(7, "The Distributed Systems", 9.2), T(7, "an end", 12.6))


def try_row(y, t, result, label):
    mark = cross(268, y + 15, CORAL, 8) if result == "lost" else tick(268, y + 15)
    col = CORAL if result == "lost" else LIME
    return (g("fade", t, move(t + 0.15, -150, 0, pill(172, y, 70, 30, "tx A", LW, LW, G, 13)))
            + g("pop", t + 0.85, mark + txt(318, y + 20, label, 13, col, weight=600)))


figs["ResendSame"] = join(
    g("up", t_save, rect(8, 10, 344, 64, P, 10, LIME) + txt(20, 32, "saved before sending", 13, MUT, "start")
      + txt(20, 57, "bytes A · signature", 14, LW, "start", 600) + txt(340, 57, "last valid " + LAST, 14, LW, "end", 600)),
    g("fade", t_send7, txt(20, 110, "send", 13, MUT, "start") + txt(20, 144, "again", 13, MUT, "start")
      + txt(20, 178, "again", 13, MUT, "start") + txt(20, 212, "again", 13, MUT, "start")),
    try_row(90, t_send7, "lost", "lost"),
    try_row(124, t_very, "lost", "lost"),
    try_row(158, t_very + 0.9, "ok", "lands"),
    g("fade", t_twice, move(t_twice + 0.15, -150, 0, pill(172, 192, 70, 30, "tx A", LW, LW, G, 13))),
    g("pop", t_twice + 0.85, cross(268, 207, MUT, 8) + txt(318, 212, "no-op", 13, MUT, weight=600)),
    g("up", t_end, rect(8, 236, 344, 40, P, 10, CORAL)
      + txt(180, 261, f"stop copying once past block {LAST}", 14, LW, weight=600)),
)

# ---------- card 8: a new blockhash is a new payment ----------
t_rebuild, t_newhash, t_newsig, t_slow8, t_both, t_ten, t_eth, t_link = (
    T(8, "rebuild", 1.0), T(8, "New blockhash", 3.0), T(8, "new signature", 4.8), T(8, "only slow", 6.2),
    T(8, "Both land", 7.8), T(8, "ten SOL", 9.2), T(8, "On Ethereum", 11.6), T(8, "nothing links", 14.6))
NEW_AT = str(int(SIGNED_AT) + int(TOY_REBUILD))
figs["SecondPayment"] = join(
    txt(8, 18, "sender", 13, MUT, "start"), txt(232, 18, "chain", 13, MUT),
    rect(196, 26, 72, 124, P, 10, MID),
    # A leaves at once, creeps, and arrives last
    g("fade", 0.3, move(t_both + 0.7, -102, 0, move(t_rebuild - 0.3, -86, 0,
                                                     env(194, 30, "tx A", "hash " + SIGNED_AT, LW, 76)))),
    g("out", t_both, g("fade", t_slow8, txt(152, 95, "slow, not dead", 13, CORAL, weight=600))),
    g("pop", t_newhash, move(t_both - 0.2, -188, 0, env(194, 96, "tx B", "hash " + NEW_AT, LIME, 76)
                             + g("fade", t_newsig, txt(232, 162, "new signature", 12, LIME, weight=600)))),
    rect(280, 26, 72, 124, P, 10, LW), txt(316, 48, "Alice", 13, MUT),
    g("out", t_both + 0.5, txt(316, 102, "0", 30, LW, weight=600)),
    g("out", max(t_ten, t_both + 1.3), g("fade", t_both + 0.6, txt(316, 102, AMT, 30, LIME, weight=600))),
    g("fade", max(t_ten, t_both + 1.3) + 0.2, txt(316, 102, TWICE, 30, CORAL, weight=600)),
    g("up", t_eth, rect(8, 180, 344, 72, P, 10, LW) + txt(20, 202, "Ethereum: one nonce, one winner", 13, MUT, "start")
      + pill(20, 212, 96, 30, "nonce 7, A", MID, MID, LW, 13) + txt(132, 232, "or", 14, LW, weight=600)
      + pill(148, 212, 96, 30, "nonce 7, B", MID, MID, LW, 13)),
    g("fade", t_eth + 1.2, txt(298, 232, "one runs", 14, LIME, weight=600)),
    cap("Solana: two hashes, two payments", t_link, 280, CORAL),
)

# ---------- card 9: expiry turns maybe into no ----------
t_wait, t_pass, t_never9, t_look, t_hist, t_ok, t_worked, t_not = (
    T(9, "wait", 0.4), T(9, "passes the last valid", 2.2), T(9, "never land", 4.6), T(9, "look up", 6.2),
    T(9, "searching history", 7.8), T(9, "it succeeded", 9.2), T(9, "If it failed", 10.8), T(9, "not there", 12.6))
figs["FirmNo"] = join(
    txt(20, 20, "finalized block height", 13, MUT, "start"),
    rect(20, 30, 320, 16, MID, 5),
    f'<rect class="grow" style="--d:{t_wait:.2f}s" x="20" y="30" width="320" height="16" rx="5" fill="{LIME}"/>',
    line("M270 24 V54", CORAL, 3), txt(270, 68, "last valid " + LAST, 13, CORAL, weight=600),
    g("pop", t_pass, txt(326, 20, FINAL_AT, 13, LIME, weight=600)),
    g("fade", t_wait, env(24, 80, "tx A", "hash " + SIGNED_AT, LW, 92)),
    g("pop", t_never9, env(24, 80, "tx A", "dead", CORAL, 92, 48, INK)),
    g("up", t_look, rect(136, 80, 216, 48, P, 10, LW) + txt(244, 101, "look up signature A", 14, LW, weight=600)),
    g("fade", t_hist, txt(244, 120, "history search on", 13, LIME, weight=600)),
    g("up", t_ok, rect(8, 146, 344, 34, P, 10, LIME) + txt(20, 168, "found, succeeded", 14, LW, "start", 600)
      + txt(340, 168, "stop: paid", 14, LIME, "end", 600)),
    g("up", t_worked, rect(8, 188, 344, 34, P, 10, CORAL) + txt(20, 210, "found, failed", 14, LW, "start", 600)
      + txt(340, 210, "find out why", 14, CORAL, "end", 600)),
    g("up", t_not, rect(8, 230, 344, 34, P, 10, LIME) + txt(20, 252, "not there", 14, LW, "start", 600)
      + txt(340, 252, "sign a new one", 14, LIME, "end", 600)),
    cap("maybe becomes a real no", t_not + 1.0, 288),
)

# ---------- card 10: the walk ----------
t1, t2, t3, t4, t5, t6, t7 = (
    T(10, "signs at block", 0.5), T(10, "sends the same", 3.6), T(10, "Every copy is lost", 5.8), T(10, "is final", 8.0),
    T(10, "lookup finds nothing", 9.4), T(10, "signs a new one", 11.4), T(10, "That lands", 13.0))


def step(i, t, where, what, color=LW, border=MID):
    y = 8 + i * 40
    return g("up", t, rect(8, y, 344, 34, P, 9, border) + txt(20, y + 22, where, 14, MUT, "start", 600)
             + txt(92, y + 22, what, 14, color, "start", 600))


figs["WholeWalk"] = join(
    step(0, t1, SIGNED_AT, f"sign A, last valid {LAST}"),
    step(1, t2, "…" + LAST, f"send A, then {RESENDS} more copies"),
    g("pop", t3, cross(330, 65, CORAL, 7)),
    step(2, t4, FINAL_AT, "final, past the last valid"),
    step(3, t5, FINAL_AT, "look up A: nothing", CORAL, CORAL),
    step(4, t6, FINAL_AT, f"sign B, last valid {LAST_B}"),
    step(5, t7, LANDED_B, "B lands", LIME, LIME),
    g("pop", t7 + 0.3, tick(326, 225)),
    rect(8, 254, 344, 38, P, 10, LW), txt(20, 278, "Alice has", 14, MUT, "start"),
    g("out", t7 + 0.5, txt(150, 280, "0", 22, LW, weight=600)),
    g("fade", t7 + 0.8, txt(150, 280, AMT, 22, LIME, weight=600) + txt(260, 278, "paid once", 14, LIME, weight=600)),
)

# ---------- card 11: four habits ----------
t_model, t_reb, t_early, t_skip, t_good, t_none = (
    T(11, "toy model", 0.4), T(11, "Rebuild on a short", 3.2), T(11, "Look early", 6.4), T(11, "skip the look", 7.4),
    T(11, "Resend wait", 9.4), T(11, "Not one", 11.8))
SCALE = 240 / max(HABITS.values())


def habit(y, t, name, key, t_num=None):
    n = HABITS[key]
    out = g("fade", t, txt(16, y, name, 14, LW, "start", 600) + rect(16, y + 8, 320, 22, P, 6))
    if n:
        out += f'<rect class="grow" style="--d:{t + 0.3:.2f}s" x="16" y="{y + 8}" width="{n * SCALE:.0f}" height="22" rx="6" fill="{CORAL}"/>'
        out += g("fade", t_num or t + 0.9, txt(n * SCALE + 26, y + 25, n, 16, CORAL, "start", 600))
    else:
        out += g("pop", t_num, rect(16, y + 8, 8, 22, LIME, 3) + txt(34, y + 25, n, 18, LIME, "start", 600))
    return out


figs["FourHabits"] = join(
    g("fade", t_model, txt(180, 22, f"paid twice, of {int(RUNS):,} withdrawals", 14, MUT)),
    habit(52, t_reb, "rebuild on a short timeout", "rebuild on timeout"),
    habit(106, t_early, "look before expiry", "look before expiry"),
    habit(160, t_skip, "wait, but do not look", "wait, do not look"),
    habit(214, t_good, "resend, wait, then look", "wait, then look", t_none),
    cap("toy model, made-up loss rates", t_model + 0.5, 282, MUT, 13),
)

# ---------- card 12: a timer is not expiry ----------
t_blocks, t_skipped, t_long, t_thirty, t_alive, t_ask = (
    T(12, "counts blocks", 0.6), T(12, "slot can be skipped", 2.6), T(12, "run a little long", 5.4),
    T(12, "thirty seconds", 7.2), T(12, "still be alive", 9.2), T(12, "Ask a node", 10.6))
slots = []
for i, kind in enumerate(["block", "block", "skip", "block", "block"]):
    x = 16 + i * 68
    if kind == "block":
        slots.append(g("pop", t_blocks + 0.25 * i, block(x, 34, "block", MID, LW, 56, 34)))
    else:
        slots.append(g("fade", t_blocks + 0.25 * i, rect(x, 34, 56, 34, P, 6, MUT, 2, True)))
        slots.append(g("pop", t_skipped, rect(x, 34, 56, 34, P, 6, CORAL, 2, True) + txt(x + 28, 56, "skip", 13, CORAL, weight=600)))
TOY_W = 312 * int(TOY_BLOCKS) / int(AGE)
figs["TimerExpiry"] = join(
    g("fade", t_blocks, txt(16, 22, "slots", 13, MUT, "start")),
    *slots,
    g("fade", t_long, txt(180, 90, "slots also run a bit long", 13, MUT)),
    g("up", t_thirty, rect(8, 108, 164, 56, P, 10, CORAL) + txt(90, 130, "your timer", 13, MUT)
      + txt(90, 154, f"{SECS} s: dead?", 16, CORAL, weight=600)),
    g("fade", t_thirty + 0.8, txt(16, 192, "toy example, blocks so far", 13, MUT, "start") + rect(24, 200, 312, 24, MID, 6)),
    f'<rect class="grow" style="--d:{t_thirty + 1.0:.2f}s" x="24" y="200" width="{TOY_W:.0f}" height="24" rx="6" fill="{LIME}"/>',
    g("fade", t_thirty + 1.8, txt(24 + TOY_W / 2, 217, f"{TOY_BLOCKS} of {AGE}", 14, G, weight=600)),
    g("pop", t_alive, rect(188, 108, 164, 56, LIME, 10) + txt(270, 130, "the chain", 13, G)
      + txt(270, 154, "still alive", 16, G, weight=600)),
    g("up", t_ask, pill(70, 242, 220, 38, "ask: block height?", P, LIME, LIME, 15)),
)

# ---------- card 13: an empty lookup ----------
t_def, t_down, t_landed, t_nothing13, t_sign13, t_pay2, t_hist13 = (
    T(13, "searches only recent", 0.8), T(13, "down for an hour", 4.0), T(13, "payment landed", 5.8),
    T(13, "finds nothing", 7.2), T(13, "Sign again", 8.4), T(13, "pay twice", 9.4), T(13, "search the history", 11.0))
figs["EmptyLookup"] = join(
    rect(8, 14, 344, 66, P, 10, LW), txt(20, 34, "full history", 13, MUT, "start"),
    g("pop", t_landed, pill(20, 42, 150, 30, "A in block " + FOUND_AT, MID, LIME, LW, 13)),
    rect(188, 94, 164, 66, P, 10, LW), txt(270, 114, "recent blocks only", 13, MUT),
    g("fade", t_def, txt(270, 144, "(the default)", 13, LW)),
    g("up", t_down, rect(8, 94, 166, 66, P, 10, CORAL) + txt(91, 118, "down one hour", 14, LW, weight=600)
      + txt(91, 144, f"{int(GAP):,} blocks", 14, CORAL, weight=600)),
    g("pop", t_nothing13, pill(188, 172, 164, 34, "A? nothing", CORAL, CORAL, INK, 15)),
    g("up", t_sign13, pill(8, 172, 166, 34, "sign again?", P, CORAL, CORAL, 15)),
    g("pop", t_pay2, rect(8, 218, 166, 34, CORAL, 10) + txt(91, 240, "Alice gets " + TWICE, 14, INK, weight=600)),
    g("up", t_hist13, pill(188, 218, 164, 34, "history: found ✓", LIME, LIME, G, 14)),
    g("pop", t_hist13 + 0.4, rect(8, 14, 344, 66, "none", 10, LIME, 4)),
    cap("search history before signing", t_hist13 + 0.9),
)

# ---------- card 14: a cold wallet needs longer ----------
t_hours, t_hopeless, t_nonce, t_place, t_advance, t_change, t_nottwice = (
    T(14, "take hours", 1.6), T(14, "hopeless", 4.0), T(14, "durable nonce", 5.0), T(14, "in place of", 8.0),
    T(14, "advance step first", 9.8), T(14, "Once it lands", 11.6), T(14, "cannot land twice", 13.6))
figs["ColdSigner"] = join(
    rect(8, 10, 166, 92, P, 10, LW), txt(91, 32, "offline signer", 13, MUT),
    g("fade", t_hours, txt(91, 62, "approvals: hours", 14, LW, weight=600)),
    g("pop", t_hopeless, pill(20, 70, 142, 26, f"{SECS} s: too short", CORAL, CORAL, INK, 13)),
    g("up", t_nonce, rect(188, 10, 164, 92, P, 10, LIME) + txt(270, 32, "nonce account", 13, MUT)),
    g("fade", t_nonce, g("out", t_change + 0.4, txt(270, 72, "value N1", 20, LW, weight=600, code=True))),
    g("fade", t_change + 0.7, txt(270, 72, "value N2", 20, LIME, weight=600, code=True)),
    g("up", t_place - 0.3, rect(8, 116, 344, 112, P, 10, LW) + txt(20, 138, "tx message", 13, MUT, "start")),
    g("pop", t_place, pill(20, 148, 320, 26, "blockhash field: value N1", LIME, LIME, G, 13)),
    g("pop", t_advance, pill(20, 182, 156, 34, "1. advance nonce", MID, LIME, LW, 13)),
    g("fade", t_advance + 0.5, pill(184, 182, 156, 34, "2. pay Alice " + AMT, MID, MID, LW, 13)),
    g("pop", t_change, pill(8, 240, 166, 32, "lands once ✓", P, LIME, LIME, 14)),
    g("pop", t_nottwice, pill(186, 240, 166, 32, "replay: rejected", P, CORAL, CORAL, 14)),
)

# ---------- card 15: no expiry, no deadline ----------
t_good15, t_moves, t_call, t_adv, t_warn = (
    T(15, "stays good", 1.4), T(15, "until the nonce", 3.0), T(15, "To call one off", 4.8), T(15, "advance the nonce", 6.0),
    T(15, "At the time of writing", 8.4))
DEAD = t_adv + 0.9
figs["NonceDeadline"] = join(
    g("fade", 0.2, env(24, 24, "signed tx", "value N1", LW, 130, 60)),
    g("pop", DEAD, env(24, 24, "signed tx", "dead", CORAL, 130, 60, INK)),
    rect(196, 14, 156, 80, P, 10, LW), txt(274, 36, "nonce account", 13, MUT),
    g("out", t_adv + 0.3, txt(274, 74, "value N1", 18, LW, weight=600, code=True)),
    g("fade", t_adv + 0.6, txt(274, 74, "value N2", 18, LIME, weight=600, code=True)),
    "".join(g("pop", t_good15 + 0.45 * i, pill(8 + i * 116, 112, 112, 36, day, P, LW, LW, 14))
            + g("pop", t_good15 + 0.45 * i + 0.3, txt(64 + i * 116, 170, "still valid", 13, LIME, weight=600))
            for i, day in enumerate(["day 1", "day 30", "day 300"])),
    g("up", t_call, pill(70, 186, 220, 38, "advance the nonce", LIME, LIME, G, 15)),
    g("up", t_warn, rect(8, 236, 344, 54, P, 10, CORAL) + txt(180, 258, "docs: durable nonces", 14, LW, weight=600)
      + txt(180, 280, "may be deprecated", 14, CORAL, weight=600)),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures", "with timings" if CARDS else "with placeholder timings")
