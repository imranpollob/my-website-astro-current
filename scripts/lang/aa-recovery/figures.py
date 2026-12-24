"""Generate the aa-recovery short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/aa-recovery/figures.py src/components/shorts/figures/aa-recovery
Numbers come from cmd/facts.out and sims/w3c_vectors.out, the outputs of the checked runs. Animation timings come
from the narration's word timings in public/shorts/aa-recovery/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "aa-recovery"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"


# ---------- checked facts ----------
F = dict(l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())
V = {tuple(l.split()[:2]): l.split()[2] for l in open(os.path.join(HERE, "sims", "w3c_vectors.out")).read().split("\n") if l.strip()}
DELAY = int(F["walk.delay_hours"])
NEED, GUARD = int(F["walk.threshold"]), int(F["walk.guardians"])
ETH = int(F["walk.balance_milli"]) // 1000
CANCEL_AT = int(F["cancel.at_hours"])
for k in ("chain.other_origin_accepted", "change.cancelled", "second.no_wait", "silent.mallory_in", "stolen.cancelled",
          "stolen.paid_at_once", "vector.high_s_refused", "vector.low_s_accepted"):
    assert F[k] == "1", k
assert V[("uv_on", "s_in_upper_half")] == "1"
SRC = open(os.path.join(HERE, "src", "RecoverableAccount.sol")).read()
assert "function cancelRecovery() external onlyEntryPointOrSelf" in SRC and "require(readyAt != 0 && block.timestamp >= readyAt" in SRC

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


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="6 5"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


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


def caption(d, s, fill=LIME, y=284, fs=15):
    return fade(d, txt(180, y, s, fs, fill, weight=600))


def mark(x, y, ok, r=11):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    s = circle(x, y, r, fill)
    if ok:
        s += f'<path d="M{x - 5:g} {y:g} l4 4 l7 -8" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
    else:
        s += line(x - 4, y - 4, x + 4, y + 4, ink) + line(x + 4, y - 4, x - 4, y + 4, ink)
    return s


def key_icon(x, y, col):
    """A small key, 30 wide, centred on y."""
    return (f'<circle cx="{x + 7:g}" cy="{y:g}" r="6" fill="none" stroke="{col}" stroke-width="3"/>'
            + line(x + 13, y, x + 29, y, col) + line(x + 23, y, x + 23, y + 6, col) + line(x + 29, y, x + 29, y + 6, col))


def key_card(x, y, label, w=116, fill=LW, ink=G, h=30):
    return rect(x, y, w, h, fill, 7) + key_icon(x + 8, y + h / 2 - 1, ink) + txt(x + (w + 40) / 2, y + h / 2 + 5, label, 13, ink, weight=600)


def vault(x, y, w, h, title="Alice's account", stroke=LW):
    """The account: a box with a rule panel."""
    return rect(x, y, w, h, P, 14, stroke, 2) + txt(x + w / 2, y + 21, title, 14, LW, weight=600)


def person(x, y, name, col=LW, fs=13):
    """A guardian: head and shoulders, the name under it. (x, y) is the top of the head."""
    return (circle(x, y + 11, 11, col)
            + f'<path d="M{x - 19:g} {y + 45} q0 -20 19 -20 q19 0 19 20 z" fill="{col}"/>'
            + txt(x, y + 62, name, fs, LW))


def phone(x, y, w=72, h=124, col=WHITE):
    return rect(x, y, w, h, col, 12) + rect(x + 5, y + 14, w - 10, h - 28, G, 6) + rect(x + w / 2 - 10, y + 6, 20, 3, MID, 2)


def chip(cx, y, s, fill=LIME, ink=G, w=None, fs=13, h=26):
    w = w or len(s) * fs * 0.6 + 24
    return rect(cx - w / 2, y, w, h, fill, h / 2) + txt(cx, y + h / 2 + 4.5, s, fs, ink, weight=600)


def timer(x, y, w, d, label, col=LIME, frac=1.0, grow_s=None):
    """A wait bar. It fills from time d."""
    bar = rect(x, y, w * frac, 14, col, 7)
    return rect(x, y, w, 14, MID, 7) + fade(d, f'<g class="grow" style="--d:{d:.2f}s">{bar}</g>') + txt(x + w / 2, y + 30, label, 13, LW)


def bell(x, y, col):
    return (f'<path d="M{x - 13:g} {y + 12:g} q4 -4 4 -12 q0 -11 9 -11 q9 0 9 11 q0 8 4 12 z" fill="{col}"/>' + circle(x, y + 16, 4, col))


figs = {}

# ---------- cover: the vault stays, the key card changes ----------
figs["Cover"] = "\n".join([
    vault(96, 40, 168, 200),
    txt(180, 88, "same address", 13, MUT),
    rect(122, 102, 116, 30, MID, 7),
    out(1.4, key_card(122, 102, "old key", fill=CORAL, ink=INK)),
    move(1.7, 0, 92, fade(1.7, key_card(122, 102, "new key", fill=LIME))),
    person(44, 80, "friend"),
    person(316, 80, "device"),
    fade(0.5, arrow(66, 110, 92, 116, LIME)),
    fade(0.9, arrow(294, 110, 268, 116, LIME)),
    txt(180, 166, f"{ETH} ETH", 22, LW, head=True),
    pop(2.1, chip(180, 190, f"{DELAY} hour wait", LW)),
    txt(180, 272, "No word list", 15, LIME, weight=600),
])

# ---------- card 2: new phone, the account has never seen its key ----------
c = 2
t_acct, t_key = T(c, "smart account", 0.6), T(c, "key that ran it", 2.4)
t_gone, t_new = T(c, "phone is gone", 4.8), T(c, "new phone", 6.0)
t_never, t_how = T(c, "never seen", 7.6), T(c, "get back in", 9.0)
old_phone = phone(14, 70, 80) + key_card(18, 118, "key", 72, LIME)
body = [
    fade(t_acct, vault(224, 46, 126, 170)),
    fade(t_acct + 0.3, txt(287, 100, f"{ETH} ETH", 22, LW, head=True)),
    fade(t_key, rect(232, 120, 110, 28, MID, 6) + txt(287, 139, "trusts: old key", 12, LW)),
    out(t_gone, old_phone),
    fade(t_gone, f'<g class="gone" style="--d:{t_gone + 0.1:.2f}s">{old_phone}</g>'),
    pop(t_gone + 0.3, mark(94, 76, False, 13)),
    fade(t_new, phone(108, 100, 80) + key_card(112, 148, "new", 72, LW)),
    fade(t_never, arrow(192, 163, 219, 163, CORAL, 3, True)),
    shake(t_never + 0.3, mark(204, 190, False, 12)),
    fade(t_never + 0.3, txt(204, 246, "unknown key", 13, CORAL, weight=600)),
    caption(t_how, "How does Alice get back in?", LW),
]
figs["LostPhone"] = "\n".join(body)

# ---------- card 4: a written backup is a second key ----------
c = 4
t_write, t_saves = T(c, "write down", 0.8), T(c, "saves you", 2.8)
t_reads, t_take = T(c, "anyone who reads", 4.2), T(c, "take the account", 5.6)
t_adds = T(c, "new way to steal", 8.0)


def paper(x, y):
    s = rect(x, y, 92, 116, WHITE, 6) + txt(x + 46, y + 20, "word list", 13, G, weight=600)
    for i in range(6):
        s += txt(x + 14, y + 38 + i * 13, str(i + 1), 12, "#0f5a4d") + line(x + 26, y + 34 + i * 13, x + 74 - (i % 3) * 8, y + 34 + i * 13, "#0f5a4d", 4)
    return s


body = [
    vault(236, 60, 114, 150, "Account"),
    txt(293, 120, f"{ETH} ETH", 22, LW, head=True),
    fade(0.4, key_card(10, 30, "key", 92)),
    fade(t_write, arrow(56, 64, 56, 80, LW)),
    up(t_write + 0.2, paper(10, 84)),
    fade(t_saves, arrow(106, 118, 230, 118, LIME)),
    fade(t_saves, txt(168, 108, "lost? restore", 13, LIME, weight=600)),
    fade(t_reads - 0.3, person(146, 158, "Mallory", CORAL)),
    fade(t_reads, arrow(124, 190, 108, 182, CORAL, 3, True)),
    fade(t_take, arrow(172, 180, 232, 160, CORAL)),
    shake(t_take + 0.2, mark(214, 190, False, 12)),
    caption(t_adds, "A safety copy, and a second way in.", CORAL),
]
figs["PaperCopy"] = "\n".join(body)

# ---------- card 5: change the lock, keep the flat ----------
c = 5
t_lose, t_vouch = T(c, "losing your door key", 0.6), T(c, "two neighbors", 2.0)
t_note, t_tear = T(c, "a notice", 3.6), T(c, "tear it down", 5.0)
t_change, t_acct = T(c, "lock changes", 7.0), T(c, "contract account", 8.4)
house = (f'<path d="M108 92 L180 44 L252 92 z" fill="{MID}" stroke="{LW}" stroke-width="2"/>' + rect(120, 92, 120, 130, P, 4, LW, 2)
         + rect(152, 128, 56, 94, MID, 6, LW, 2) + txt(180, 84, "flat 4", 12, LW))
lock_old = circle(192, 176, 12, CORAL) + rect(189, 176, 6, 17, CORAL, 2)
lock_new = circle(192, 176, 12, LIME) + rect(189, 176, 6, 17, LIME, 2)
body = [
    house,
    out(t_change, lock_old) + pop(t_change + 0.3, lock_new),
    fade(t_lose, f'<g class="gone" style="--d:{t_lose + 0.3:.2f}s">{key_icon(20, 214, CORAL)}</g>'),
    fade(t_vouch, person(52, 104, "neighbor")),
    fade(t_vouch + 0.35, person(308, 104, "neighbor")),
    pop(t_vouch + 0.4, mark(78, 112, True)),
    pop(t_vouch + 0.75, mark(334, 112, True)),
    out(t_change - 0.1, fade(t_note, rect(157, 134, 46, 30, WHITE, 4) + txt(180, 154, "notice", 12, G, weight=600))),
    fade(t_tear, txt(180, 242, "wrong? tear it down", 13, CORAL, weight=600)),
    fade(t_change, txt(180, 262, "no objection: new lock", 13, LIME, weight=600)),
    caption(t_acct, "Same address. A new trusted key."),
]
figs["ChangeLock"] = "\n".join(body)

# ---------- card 6: three guardians, any two ----------
c = 6
t_three, t_bob = T(c, "three guardians", 1.2), T(c, "bob a friend", 2.6)
t_dev, t_svc = T(c, "spare device", 3.8), T(c, "recovery service", 5.6)
t_two, t_one = T(c, "any two", 7.0), T(c, "one alone", 9.0)
body = [
    vault(120, 190, 120, 62, "Alice's account"),
    txt(180, 238, f"guardians: {GUARD}", 13, MUT),
    fade(t_bob, person(60, 40, "Bob")),
    fade(t_dev, person(180, 40, "spare device")),
    fade(t_svc, person(300, 40, "service")),
    fade(t_two, line(60, 112, 60, 132, LIME) + line(180, 112, 180, 132, LIME) + line(60, 132, 180, 132, LIME) + arrow(120, 132, 150, 188, LIME)),
    pop(t_two + 0.3, chip(64, 150, f"{NEED} of {GUARD}: yes", LIME)),
    fade(t_one, arrow(300, 112, 244, 196, CORAL, 3, True)),
    shake(t_one + 0.3, mark(272, 184, False, 12)),
    caption(t_one + 0.3, "One alone cannot change anything.", LW),
]
figs["ThreeGuardians"] = "\n".join(body)

# ---------- card 7: the passkey ----------
c = 7
t_make, t_private = T(c, "makes a passkey", 1.0), T(c, "private half", 2.8)
t_face, t_public = T(c, "face or finger", 4.6), T(c, "public half", 6.4)
t_sync, t_lost = T(c, "some passkeys sync", 8.2), T(c, "others are lost", 10.0)
body = [
    phone(30, 18, 108, 176),
    txt(84, 50, "new phone", 12, LW),
    pop(t_private, key_card(40, 62, "private", 88, LIME)),
    fade(t_face, circle(84, 140, 20, "none", LW) + circle(84, 140, 12, "none", LW) + circle(84, 140, 4, LW)),
    fade(t_face + 0.2, txt(84, 176, "face or finger", 12, MUT)),
    fade(t_make, txt(248, 30, "a new pair of keys", 13, MUT)),
    vault(214, 46, 136, 110, "Account gets"),
    rect(222, 88, 120, 30, MID, 6),
    move(t_public, -182, -26, fade(t_public, key_card(222, 88, "public", 120, LW))),
    fade(t_sync, chip(96, 216, "synced: comes back", LIME, w=160)),
    fade(t_lost, chip(264, 216, "one device: gone", CORAL, INK, w=160)),
    caption(t_lost + 0.6, "Know which kind your users have.", LW, 278),
]
figs["NewPasskey"] = "\n".join(body)

# ---------- card 8: what the chain checks ----------
c = 8
t_req, t_unlock = T(c, "exact request", 1.2), T(c, "checked it was her", 2.8)
t_match, t_math = T(c, "matches her public key", 4.4), T(c, "built in check", 6.4)
t_site, t_dev = T(c, "which website", 8.6), T(c, "leaves that", 10.0)
rows = [(t_req, "signs this exact request"), (t_unlock, "phone says it checked her"), (t_match, "fits a trusted public key")]
body = [rect(20, 14, 320, 170, P, 14, LW, 2), txt(180, 38, "Checked on chain", 14, LW, weight=600)]
for i, (d, s) in enumerate(rows):
    y = 68 + i * 38
    body.append(fade(d, txt(78, y + 5, s, 14, LW, "start")) + pop(d + 0.2, mark(52, y, True)))
body.append(fade(t_math, txt(180, 174, "with a built in P-256 check", 12, MUT)))
body.append(fade(t_site, rect(20, 198, 320, 50, "none", 12, CORAL, 2, dash=True) + txt(78, 228, "which website asked?", 14, LW, "start")))
body.append(shake(t_site + 0.3, mark(52, 223, False)))
body.append(caption(t_dev, "The device guards that part, not the chain.", LW, 276, 14))
figs["ChainChecks"] = "\n".join(body)

# ---------- card 9: twin signatures ----------
c = 9
t_twin, t_low = T(c, "has a twin", 1.0), T(c, "only the lower", 3.0)
t_fed, t_ref = T(c, "fed it", 4.8), T(c, "it refused", 7.4)
t_swap, t_must = T(c, "swapped for its twin", 8.6), T(c, "your backend", 11.0)


def sig(x, y, s, col, ink):
    return rect(x, y, 118, 52, col, 8) + txt(x + 59, y + 22, "r, " + s, 15, ink, code=True, weight=600) + txt(x + 59, y + 41, "signature", 12, ink)


body = [
    fade(0.4, sig(14, 40, "high s", LW, G)),
    fade(t_twin, sig(14, 176, "n - s", LW, G)),
    fade(t_twin, line(73, 98, 73, 170, MUT, 2, True) + txt(82, 138, "twins", 13, MUT, "start")),
    rect(224, 30, 126, 214, P, 14, LW, 2),
    txt(287, 54, "library check", 13, LW, weight=600),
    fade(t_low, txt(287, 130, "only the", 13, MUT) + txt(287, 148, "lower s", 15, LIME, weight=600)),
    fade(t_fed, arrow(138, 66, 218, 66, LW)),
    shake(t_ref, mark(258, 68, False, 14)),
    fade(t_ref + 0.2, txt(314, 73, "refused", 13, CORAL, weight=600)),
    fade(t_swap, arrow(138, 202, 218, 202, LIME)),
    pop(t_swap + 0.5, mark(258, 204, True, 14)),
    fade(t_swap + 0.7, txt(309, 209, "passes", 13, LIME, weight=600)),
    caption(t_must, "Your backend flips a high s before sending.", LW, 276, 14),
]
figs["TwinSignature"] = "\n".join(body)

# ---------- cards 10 and 11: the walk, same picture ----------


def walk_top():
    return person(60, 8, "Bob") + person(180, 8, "device", MID) + person(300, 8, "service")


c = 10
t_send, t_bob = T(c, "sends the new public key", 0.6), T(c, "bob approves", 2.6)
t_one, t_check = T(c, "one of two", 3.6), T(c, "service checks", 5.2)
t_two, t_wait = T(c, "approves too", 6.8), T(c, "forty eight", 8.2)
t_old = T(c, "old key still counts", 10.4)
body = [
    walk_top(),
    vault(12, 122, 336, 140),
    fade(t_send, arrow(180, 118, 92, 62, LIME, 2, True) + arrow(180, 118, 268, 62, LIME, 2, True) + chip(180, 90, "new key?", LW)),
    pop(t_bob + 0.2, mark(88, 18, True)),
    fade(t_one, out(t_two, txt(290, 144, f"1 of {NEED}", 16, LW, weight=600))),
    fade(t_check, txt(330, 86, "is it her?", 12, MUT, "end")),
    pop(t_two, mark(328, 18, True)),
    fade(t_two + 0.3, txt(290, 144, f"{NEED} of {NEED}", 16, LIME, weight=600)),
    key_card(26, 158, "old key: still counts", 196, LW),
    fade(t_wait, key_card(26, 196, "new key: waiting", 196, MID, LW)),
    timer(26, 232, 308, t_wait + 0.3, "", frac=0.12),
    fade(t_wait, txt(280, 216, f"{DELAY} h wait", 15, LIME, weight=600)),
    pop(t_old, mark(240, 173, True)),
    caption(t_old + 0.3, "Nothing has changed yet.", LW),
]
figs["WalkApprove"] = "\n".join(body)

c = 11
t_over, t_press = T(c, "wait is over", 0.6), T(c, "press finish", 2.0)
t_drop, t_take = T(c, "drops every old", 3.2), T(c, "takes the new", 4.6)
t_addr, t_eth = T(c, "address is the same", 5.8), T(c, "still there", 7.4)
t_pay, t_ref = T(c, "new key pays", 8.8), T(c, "old one is refused", 10.2)
body = [
    fade(0.2, timer(26, 30, 308, max(0.3, t_over - 0.3), f"{DELAY} h passed")),
    fade(t_press, chip(180, 68, "finish (anyone)", LIME, w=150)),
    vault(12, 108, 336, 150),
    out(t_drop, key_card(26, 140, "old key", 150, LW)),
    fade(t_drop, f'<g class="gone" style="--d:{t_drop:.2f}s">{key_card(26, 140, "old key", 150, CORAL, INK)}</g>'),
    out(t_take, key_card(26, 184, "new key: waiting", 164, MID, LW)),
    move(t_take, 0, 44, fade(t_take, key_card(26, 140, "new key", 150, LIME))),
    fade(t_addr, txt(276, 158, "same address", 14, LW, weight=600)),
    txt(276, 196, f"{ETH} ETH", 22, LW, head=True),
    pop(t_eth, mark(328, 189, True)),
    pop(t_pay, chip(100, 222, "new key pays", LIME, w=150)),
    shake(t_ref, chip(264, 222, "old key refused", CORAL, INK, w=150)),
]
figs["WalkFinish"] = "\n".join(body)

# ---------- card 12: Mallory asks, Alice cancels ----------
c = 12
t_fool, t_both = T(c, "mallory fools", 0.4), T(c, "both approve", 3.0)
t_wait, t_20 = T(c, "now waiting", 4.6), T(c, "twenty hours", 5.8)
t_warn, t_sign = T(c, "sees the warning", 7.0), T(c, "passkey signs", 8.2)
t_stop, t_wipe = T(c, "clock stops", 9.8), T(c, "wiped", 11.4)
body = [
    fade(t_fool, person(46, 10, "Mallory", CORAL)),
    person(180, 10, "Bob"),
    person(304, 10, "service"),
    fade(t_fool + 0.4, arrow(68, 34, 156, 34, CORAL, 2, True)),
    fade(t_both, out(t_wipe, mark(208, 20, True))),
    fade(t_both + 0.2, out(t_wipe, mark(332, 20, True))),
    fade(t_wipe + 0.3, mark(208, 20, False) + mark(332, 20, False)),
    vault(12, 92, 336, 92),
    fade(t_wait, out(t_stop, txt(180, 136, "Mallory's key is waiting", 14, CORAL, weight=600))),
    fade(t_stop + 0.3, txt(180, 136, "Recovery cancelled", 14, LIME, weight=600)),
    out(t_stop, timer(26, 150, 308, t_wait, "", CORAL, CANCEL_AT / DELAY)),
    fade(t_stop + 0.2, rect(26, 150, 308, 14, MID, 7)),
    fade(t_20, out(t_stop, txt(26 + 308 * CANCEL_AT / DELAY, 180, f"{CANCEL_AT} h of {DELAY}", 12, LW))),
    phone(40, 192, 56, 96),
    pop(t_warn, bell(68, 232, CORAL)),
    fade(t_sign, key_icon(54, 264, LIME)),
    fade(t_sign, arrow(100, 240, 150, 196, LIME)),
    pop(t_sign + 0.3, chip(196, 208, "cancel", LIME, w=96, h=30, fs=15)),
    fade(t_wipe, txt(236, 262, "approvals wiped", 14, LIME, weight=600)),
]
figs["Cancel"] = "\n".join(body)

# ---------- card 13: the alert ----------
c = 13
t_hear, t_watch = T(c, "hears about it", 1.0), T(c, "must watch", 2.6)
t_alert, t_nobody = T(c, "alert her", 4.6), T(c, "nobody cancels", 6.6)
t_over, t_sd = T(c, "takes over", 8.0), T(c, "system design", 9.6)
body = [
    fade(0.3, rect(10, 30, 104, 74, P, 10, LW, 2) + txt(62, 58, "chain", 14, LW, weight=600) + txt(62, 80, "recovery", 12, CORAL) + txt(62, 96, "started", 12, CORAL)),
    fade(t_watch, rect(138, 30, 104, 74, P, 10, LIME, 2) + txt(190, 62, "wallet", 14, LW, weight=600) + txt(190, 82, "backend", 14, LW, weight=600)),
    fade(t_watch + 0.2, arrow(116, 66, 134, 66, LIME)),
    fade(t_hear - 0.4, phone(286, 24, 60, 100)),
    fade(t_alert, arrow(246, 66, 280, 66, LIME)),
    pop(t_alert + 0.2, bell(316, 66, LIME)),
    line(10, 138, 350, 138, MID, 2, True),
    fade(t_nobody, txt(180, 162, "no alert, nobody cancels", 14, CORAL, weight=600)),
    fade(t_nobody, timer(30, 180, 300, t_nobody + 0.2, f"{DELAY} h run out", CORAL)),
    fade(t_over, person(180, 216, "", CORAL)),
    fade(t_over + 0.3, txt(206, 248, "now holds the key", 13, CORAL, "start", weight=600)),
    fade(t_over + 0.3, txt(154, 248, "Mallory", 13, CORAL, "end", weight=600)),
]
figs["Alert"] = "\n".join(body)

# ---------- card 14: a stolen key ----------
c = 14
t_has, t_copy = T(c, "has alices phone", 0.5), T(c, "copied", 3.0)
t_start, t_spend = T(c, "start a recovery", 5.4), T(c, "spends at once", 6.8)
t_cancel, t_lost = T(c, "then cancels", 8.2), T(c, "lost key", 9.8)
t_wait = T(c, "make large payments wait", 11.6)
body = [
    person(46, 24, "Mallory", CORAL),
    fade(t_has, phone(94, 22, 62, 104) + rect(101, 60, 48, 30, CORAL, 7) + key_icon(110, 74, INK)),
    fade(t_copy, chip(125, 134, "cannot be copied", LW, w=124, fs=12, h=22)),
    vault(196, 20, 154, 170),
    txt(273, 66, f"{ETH} ETH", 20, LW, head=True),
    fade(t_start, out(t_cancel, rect(206, 80, 134, 34, MID, 6) + txt(273, 102, "recovery waiting", 13, LW))),
    fade(t_cancel + 0.3, rect(206, 80, 134, 34, CORAL, 6) + txt(273, 102, "cancelled", 13, INK, weight=600)),
    fade(t_spend, arrow(160, 60, 192, 60, CORAL)),
    pop(t_spend + 0.3, chip(273, 126, "paid Mallory", CORAL, INK, w=124)),
    fade(t_cancel, arrow(160, 100, 200, 97, CORAL)),
    fade(t_lost, txt(180, 216, "lost key: recovery helps", 14, LIME, weight=600)),
    fade(t_lost + 0.4, txt(180, 238, "stolen key: it can be vetoed", 14, CORAL, weight=600)),
    fade(t_wait, chip(180, 256, "large payments wait too", LIME, w=200, h=30)),
]
figs["StolenKey"] = "\n".join(body)

# ---------- card 15: guardian changes wait ----------
c = 15
t_swap, t_net = T(c, "replace your guardians", 0.8), T(c, "safety net", 3.6)
t_queue, t_cancel = T(c, "queues any change", 5.4), T(c, "cancels it", 8.0)
t_done = T(c, "finished recovery", 9.6)
body = [
    fade(0.2, person(60, 14, "Bob")),
    person(180, 14, "device"),
    person(300, 14, "service"),
    fade(t_swap, rect(40, 98, 280, 34, CORAL, 8) + txt(180, 120, "swap Bob for Mallory", 14, INK, weight=600)),
    fade(t_swap + 0.4, txt(180, 152, "one tricked signature", 13, CORAL)),
    fade(t_net, out(t_queue, txt(180, 172, "instant: the net is gone", 14, CORAL, weight=600))),
    fade(t_queue, timer(40, 176, 280, t_queue + 0.2, "", LW, 0.3)),
    fade(t_queue, out(t_cancel, txt(180, 212, f"queued for {DELAY} h", 14, LW, weight=600))),
    fade(t_cancel + 0.3, txt(180, 212, "Alice cancels it", 14, LIME, weight=600)),
    pop(t_cancel + 0.5, mark(88, 22, True)),
    fade(t_done, rect(20, 232, 320, 42, P, 10, LIME, 2) + txt(180, 258, "a finished recovery voids old queues", 13, LIME, weight=600)),
]
figs["GuardianChange"] = "\n".join(body)

# ---------- card 16: fates ----------
c = 16
t_co, t_alone = T(c, "wallet company", 0.4), T(c, "on its own", 2.6)
t_break, t_drawer = T(c, "breaks into it", 4.2), T(c, "one drawer", 6.0)
t_sep = T(c, "fail separately", 8.4)
body = [
    fade(t_co, rect(12, 16, 164, 128, P, 12, LW, 2) + txt(94, 38, "company server", 13, LW, weight=600) + person(56, 52, "key 1") + person(132, 52, "key 2")),
    pop(t_alone, chip(94, 150, f"{NEED} of {GUARD} in one place", CORAL, INK, w=160)),
    fade(t_break, person(38, 180, "Mallory", CORAL) + arrow(56, 190, 80, 176, CORAL)),
    fade(t_drawer, rect(196, 16, 152, 128, P, 12, LW, 2) + txt(272, 38, "one drawer", 13, LW, weight=600) + phone(216, 50, 42, 76) + phone(284, 50, 42, 76)),
    shake(t_drawer + 0.8, mark(272, 92, False, 13)),
    fade(t_drawer + 0.8, chip(272, 150, "lost together", CORAL, INK, w=128)),
    fade(t_sep, person(130, 196, "friend", LIME) + person(214, 196, "device", LIME) + person(298, 196, "service", LIME)),
    caption(t_sep + 0.3, "Apart, they fail one at a time.", LIME, 284),
]
figs["SharedFate"] = "\n".join(body)

# ---------- card 17: a second passkey ----------
c = 17
t_add, t_well = T(c, "another passkey", 0.8), T(c, "on a laptop", 3.4)
t_lose, t_sign = T(c, "lose the phone", 4.8), T(c, "laptop signs", 6.0)
t_remove, t_six = T(c, "remove the phones", 7.2), T(c, "limited key", 9.0)
t_first = T(c, "first key", 14.0)
t_plain = T(c, "plain account", 11.0)
laptop = rect(238, 24, 92, 62, WHITE, 8) + rect(244, 30, 80, 46, G, 4) + rect(226, 88, 116, 8, WHITE, 4) + txt(284, 58, "laptop", 12, LW)
body = [
    fade(t_well - 0.6, laptop),
    fade(0.3, phone(24, 20, 50, 82)),
    fade(t_lose, f'<g class="gone" style="--d:{t_lose:.2f}s">{mark(49, 60, False, 12)}</g>'),
    pop(t_lose, mark(49, 60, False, 12)),
    vault(102, 106, 156, 112, "Account keys"),
    out(t_remove, key_card(116, 138, "phone", 128, LW)),
    fade(t_remove + 0.3, rect(116, 138, 128, 30, CORAL, 7) + txt(180, 158, "removed", 13, INK, weight=600)),
    fade(t_add, key_card(116, 178, "laptop", 128, LIME)),
    fade(t_sign, arrow(282, 102, 252, 186, LIME)),
    fade(t_sign + 0.2, txt(314, 140, "no wait", 13, LIME, weight=600)),
    fade(t_six, txt(180, 238, "full power: one more way in", 14, CORAL, weight=600)),
    fade(t_plain, chip(180, 252, "borrowed code: first key stays", CORAL, INK, w=236, fs=13, h=30)),
]
figs["SecondKey"] = "\n".join(body)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    open(os.path.join(OUT, name + ".astro"), "w").write(svg + "\n")
print("wrote", len(figs))
