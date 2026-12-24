"""Generate the cr-envelope-encryption short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-envelope-encryption/figures.py src/components/shorts/figures/cr-envelope-encryption
Every byte and count comes from sims/_kms.py (the toy vault the sims assert on). Animation timings come
from the narration's word timings in public/shorts/cr-envelope-encryption/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-envelope-encryption"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _kms as K  # noqa: E402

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


# ---------- checked values (from the toy vault) ----------
kms = K.ToyKMS()
SHARES = K.make_shares()
DB = K.build(kms, SHARES)
BEFORE = K.copy_db(DB)
kms.rotate()
K.rewrap_all(kms, DB)
assert all(DB[w]["share"] == BEFORE[w]["share"] for w in DB)
WRAPPED = len(BEFORE[1]["key"][1])
_r = random.Random(3)
BIG = 1 << 20
DIRECT_SMALL = len(K.seal(bytes(32), bytes(K.SHARE_LEN), b"x", _r))
DIRECT_BIG = len(K.seal(bytes(32), bytes(BIG), b"x", _r))
assert WRAPPED == DIRECT_SMALL == 60


def hx(b, n=2):
    return b[K.NONCE_LEN:K.NONCE_LEN + n].hex(" ")


def share_hex(w):
    return hx(BEFORE[w]["share"]) + " …"


def key_hex(w, db=None):
    return hx((db or BEFORE)[w]["key"][1]) + " …"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    """old is visible until t, then new."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def between(a, b, inner):
    """Visible from a until b."""
    return g("out", b, g("fade", a, inner))


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(t, dx, dy, inner):
    """Appear at time t offset by (dx, dy), then travel to the drawn place."""
    return g("fade", t, move(t + 0.25, dx, dy, inner))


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


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def lock(x, y, color=LW):
    """A small padlock; (x, y) is its centre."""
    return line(f"M{x - 5:g} {y - 2:g} V{y - 6:g} a5 5 0 0 1 10 0 V{y - 2:g}", color, 2.2) + rect(x - 8, y - 3, 16, 12, color, 3)


def key(x, y, color=LW, s=1.0):
    """A key lying flat; (x, y) is its centre. About 34s wide."""
    return (circle(x - 9 * s, y, 7 * s, "none", color, 3.2 * s)
            + line(f"M{x - 2 * s:g} {y:g} H{x + 16 * s:g} M{x + 10 * s:g} {y:g} V{y + 7 * s:g} M{x + 16 * s:g} {y:g} V{y + 7 * s:g}", color, 3.2 * s))


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def mallory(x, y, r=16):
    return person(x, y, "Mallory", CORAL, INK, r)


def arrow(x1, y1, x2, y2, color=LW, w=2.5, dash=False):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = ""
    for da in (2.6, -2.6):
        h += f" M{x2:g} {y2:g} L{x2 + 8 * math.cos(a + da):.1f} {y2 + 8 * math.sin(a + da):.1f}"
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash) + line(h.strip(), color, w)


# The two locked things, drawn the same way on every card.
def locked_share(x, y, w=92, h=30, label="share", stroke=LW, fill=MID):
    """A share locked with its own data key: (x, y) is the top left."""
    return rect(x, y, w, h, fill, 7, stroke) + lock(x + 15, y + h / 2) + txt(x + w / 2 + 11, y + h / 2 + 5, label, 13, LW, weight=600, code="…" in label)


def locked_key(x, y, w=92, h=30, label="", stroke=LIME, fill=P):
    """A data key locked with the master key."""
    inner = key(x + 20, y + h / 2 - 1, LW, 0.6) if label else key(x + w / 2, y + h / 2 - 1, LW, 0.75)
    t = txt(x + w / 2 + 13, y + h / 2 + 5, label, 13, LW, code="…" in label, weight=600) if label else ""
    return rect(x, y, w, h, fill, 7, stroke) + inner + t


def open_key(x, y, color=LW, label=True):
    """A data key in the open: (x, y) is its centre."""
    return rect(x - 27, y - 14, 54, 28, G, 14, color, 1.5) + key(x - 1, y - 2, color, 0.8)


def vault_box(x, y, w, h, title="vault", master=True, mstroke=LIME, kx=None, ky=None):
    """The key vault (KMS): a thick box with the master key inside."""
    out = rect(x, y, w, h, P, 14, LW, 3) + txt(x + w / 2, y + 20, title, 13, MUT, weight=600)
    if master:
        cx, cy = kx or x + w / 2, ky or y + 50
        out += key(cx, cy - 2, mstroke, 1.25) + txt(cx, cy + 24, "master key", 12, mstroke, weight=600)
    return out


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
_env = "".join(locked_share(x, 168, 100, 30) + locked_key(x, 204, 100, 30) for x in (20, 130, 240))
figs["Cover"] = join(
    g("up", 0.2, vault_box(112, 24, 136, 104, "vault") + rect(112, 24, 136, 104, "none", 14, LIME, 3)),
    g("fade", 0.8, line("M150 128 L70 160 M180 128 V160 M210 128 L290 160", MID, 3, True)),
    g("pop", 1.1, _env),
    cap("a small key for every secret", 1.8, y=272, fs=18),
)

# ---------- 2 hook: one key on everything ----------
t_say, t_plan, t_server, t_steal, t_every = (
    T(2, "say a million", 1.5), T(2, "one master key", 5.0), T(2, "each server", 7.5), T(2, "Steal it", 10.0),
    T(2, "every share opens", 11.0))
_slots = [(12 + 87 * i, 172 + 38 * j) for j in range(2) for i in range(4)]
_servers = [(66, "server 1"), (180, "server 2"), (294, "server 3")]
figs["OneKey"] = join(
    g("up", 0.2, "".join(locked_share(x, y, 78, 30, "share") for x, y in _slots)),
    g("fade", t_say, txt(180, 262, "a million shares", 13, MUT)),
    g("pop", t_plan, rect(122, 14, 116, 48, P, 12, LIME) + key(180, 33, LIME, 1.2) + txt(180, 56, "one master key", 12, LIME, weight=600)),
    "".join(g("up", t_server + 0.3 * i, rect(x - 48, 92, 96, 56, P, 10, MID) + txt(x, 110, s, 12, MUT)
              + key(x, 130, LIME, 0.9)) for i, (x, s) in enumerate(_servers)),
    g("fade", t_server, line("M150 62 L80 90 M180 62 V90 M210 62 L280 90", MID, 2.5, True)),
    g("fade", t_steal, mallory(30, 30) + arrow(52, 46, 70, 100, CORAL, 3)),
    g("pop", t_steal + 0.3, rect(34, 118, 64, 24, CORAL, 8) + key(64, 128, INK, 0.9)),
    "".join(g("pop", t_every + 0.12 * i, rect(x, y, 78, 30, CORAL, 7) + txt(x + 39, y + 20, "open", 13, INK, weight=600))
            for i, (x, y) in enumerate(_slots)),
    cap("one theft, every share", t_every + 1.1, y=288, color=CORAL),
)

# ---------- 3 the general idea: two envelopes ----------
t_fresh, t_letter, t_small, t_throw, t_beside, t_name, t_env = (
    T(4, "a fresh key", 2.0), T(4, "locks the letter", 3.0), T(4, "locks that small key", 5.0), T(4, "throws away", 8.0),
    T(4, "beside the letter", 9.5), T(4, "data key", 11.0), T(4, "envelope encryption", 12.5))
figs["TwoEnvelopes"] = join(
    g("up", 0.2, person(36, 50, "Alice")),
    # the letter, open until locked
    g("out", t_letter, g("up", 0.5, rect(30, 134, 96, 62, "#fff", 6) + line("M42 150 H114 M42 164 H104 M42 178 H110", MID, 3))),
    g("fade", t_letter + 0.2, rect(30, 128, 130, 74, MID, 10, LW) + lock(95, 156, LW) + txt(95, 188, "letter", 13, LW, weight=600)),
    # the fresh small key
    g("out", t_throw, g("pop", t_fresh, open_key(112, 60) + txt(112, 92, "fresh key", 12, MUT))),
    g("fade", t_letter, g("out", t_small, arrow(108, 100, 96, 122, LW))),
    # its locked copy, in the second envelope
    g("fade", t_small, g("out", t_beside, arrow(140, 66, 172, 92, LIME))),
    g("fade", t_small + 0.2, move(t_beside, 0, -58, rect(176, 128, 154, 74, P, 10, LIME, 3) + key(252, 152, LW, 1.0)
                                  + txt(253, 188, "locked small key", 13, LW, weight=600))),
    g("fade", t_small, txt(253, 26, "master key", 12, LIME, weight=600) + key(253, 44, LIME, 1.3)),
    g("pop", t_throw + 0.3, cross(112, 60, 9) + txt(112, 92, "thrown away", 12, CORAL, weight=600)),
    g("fade", t_name, txt(253, 222, "= data key, locked", 13, LIME, weight=600)),
    cap("envelope encryption", t_env, y=268, fs=19),
)

# ---------- 4 the vault ----------
t_never, t_send, t_back, t_google = (
    T(5, "vault built", 1.0), T(5, "You send", 4.0), T(5, "get back", 5.5),
    T(5, "Google says", 7.5))
figs["TheVault"] = join(
    g("up", 0.2, vault_box(196, 30, 150, 190, "key vault (KMS)", master=False)),
    g("pop", t_never, key(271, 98, LIME, 1.9) + txt(271, 134, "master key", 13, LIME, weight=600)),
    g("up", 0.5, rect(14, 30, 118, 190, P, 14, MID) + txt(73, 50, "your server", 13, MUT, weight=600)),
    # a locked data key goes in, an open one comes back
    fly(t_send, -150, 0, locked_key(226, 148, 90, 28)),
    g("fade", t_send + 0.3, arrow(138, 162, 190, 162, LIME)),
    fly(t_back, 190, 0, open_key(73, 108)),
    g("fade", t_back + 0.3, arrow(190, 108, 138, 108, LW)),
    g("fade", t_back + 0.8, txt(73, 140, "open data key", 12, LW)),
    g("fade", t_send, txt(73, 190, "locked data key", 12, MUT)),
    g("pop", t_google, pill(204, 184, 134, 28, "never comes out", P, LIME, LIME)),
    cap("you borrow its work, not the key", t_google + 1.0, y=262),
)

# ---------- 5 a row in the database ----------
t_row, t_share, t_key, t_sixty, t_big = (
    T(6, "two things", 2.0), T(6, "The share", 3.0), T(6, "And that data key", 5.0), T(6, "sixty bytes", 8.0),
    T(6, "however big", 9.0))
_rows = [1, 2, 3]
figs["TheRow"] = join(
    g("up", 0.2, txt(52, 24, "wallet", 12, MUT) + txt(150, 24, "locked share", 12, MUT) + txt(278, 24, "locked data key", 12, MUT)),
    "".join(g("up", t_row + 0.2 * i, rect(12, 34 + 46 * i, 336, 38, P, 8, MID) + txt(52, 58 + 46 * i, str(w), 14, LW, weight=600))
            for i, w in enumerate(_rows)),
    "".join(g("pop", t_share + 0.2 * i, locked_share(92, 38 + 46 * i, 116, 30, share_hex(w))) for i, w in enumerate(_rows)),
    "".join(g("pop", t_key + 0.2 * i, locked_key(220, 38 + 46 * i, 116, 30, key_hex(w))) for i, w in enumerate(_rows)),
    g("fade", t_sixty, line("M220 180 V188 H336 V180", LIME, 2.5) + txt(278, 206, f"{WRAPPED} bytes", 15, LIME, weight=600)),
    g("up", t_big, rect(12, 224, 160, 34, MID, 8, LW) + txt(92, 246, f"{K.SHARE_LEN} byte share", 13, LW)
      + rect(188, 224, 160, 34, MID, 8, LW) + txt(268, 246, "1 MiB backup", 13, LW)),
    g("fade", t_big + 0.6, txt(92, 280, f"key: {WRAPPED} bytes", 13, LIME, weight=600) + txt(268, 280, f"key: {WRAPPED} bytes", 13, LIME, weight=600)),
)


# ---------- the walk layout, shared by cards 6, 7, 9 ----------
def signer_box(stroke=MID, title="signer", sw=2):
    return rect(12, 26, 140, 130, P, 12, stroke, sw) + txt(82, 46, title, 13, MUT, weight=600)


def vault_side():
    return vault_box(224, 26, 124, 130, "key vault", ky=78)


def db_frame():
    return rect(12, 196, 336, 66, P, 12, MID) + txt(180, 214, "custody database: wallet 2", 12, MUT)


_ROW_SHARE = locked_share(36, 222, 130, 30, share_hex(2))
_ROW_KEY = locked_key(194, 222, 130, 30, key_hex(2))

# ---------- 6 saving a share ----------
t_arr, t_ask, t_two, t_lock, t_store, t_erase = (
    T(7, "new share arrives", 1.0), T(7, "asks the vault", 2.5), T(7, "two copies", 4.0), T(7, "locks the share", 6.0),
    T(7, "stores", 8.0), T(7, "erases", 10.0))
figs["SaveWalk"] = join(
    g("up", 0.2, signer_box() + vault_side() + db_frame()),
    between(t_arr, t_lock, rect(30, 58, 104, 30, "#fff", 7) + txt(82, 78, "new share", 13, G, weight=600)),
    g("fade", t_ask, g("out", t_two, arrow(156, 62, 218, 62, LW) + txt(188, 52, "new key?", 12, MUT))),
    fly(t_two, 180, 0, g("out", t_erase, open_key(56, 126))),
    fly(t_two + 0.3, 120, 0, g("out", t_store, locked_key(92, 112, 52, 28))),
    g("fade", t_two + 0.6, g("out", t_erase, txt(56, 152, "open", 12, LW))),
    g("fade", t_two + 0.6, g("out", t_store, txt(118, 152, "locked", 12, LIME))),
    g("fade", t_lock + 0.2, g("out", t_store, locked_share(30, 58, 104, 30, "share"))),
    g("fade", t_lock, g("out", t_store, arrow(60, 110, 70, 94, LIME))),
    fly(t_store, 0, -164, _ROW_SHARE),
    fly(t_store + 0.2, -150, -110, _ROW_KEY),
    g("pop", t_erase + 0.3, cross(56, 126, 10) + txt(56, 152, "erased", 12, CORAL, weight=600)),
    cap("only locked things are kept", t_erase + 0.9, y=286),
)

# ---------- 7 opening a share ----------
t_alice, t_send7, t_check, t_log, t_back7, t_open7, t_erase7 = (
    T(8, "Alice withdraws", 0.8), T(8, "sends its locked", 3.0), T(8, "vault checks", 5.0), T(8, "records", 7.0),
    T(8, "sends back", 8.5), T(8, "opens the share", 10.0), T(8, "erases", 11.5))
figs["OpenWalk"] = join(
    g("up", 0.2, signer_box() + vault_side() + db_frame() + _ROW_SHARE + _ROW_KEY),
    g("fade", t_alice, rect(12, 196, 336, 66, "none", 12, LIME, 3)),
    g("fade", t_alice, g("out", t_send7, txt(82, 82, "Alice wants", 13, LW) + txt(82, 100, "to withdraw", 13, LW))),
    g("out", t_back7, fly(t_send7, -68, 92, locked_key(232, 118, 108, 28))),
    g("fade", t_send7, g("out", t_back7, arrow(158, 132, 220, 132, LIME))),
    g("pop", t_check, pill(160, 44, 60, 26, "signer?", P, LIME, LW, 12)),
    g("pop", t_check + 0.6, tick(188, 82)),
    g("up", t_log, rect(158, 164, 190, 26, G, 6, MUT, 1.5) + txt(253, 182, "log: signer, unwrap, 2", 12, LW, code=True)),
    fly(t_back7, 200, -20, g("out", t_erase7, open_key(48, 126))),
    g("fade", t_back7 + 0.3, g("out", t_open7, arrow(220, 100, 158, 100, LW))),
    g("fade", t_open7, rect(30, 58, 104, 34, "#fff", 7) + txt(82, 80, "share 2", 14, G, weight=600)),
    g("pop", t_erase7 + 0.3, cross(48, 126, 10) + txt(94, 131, "key erased", 12, CORAL, weight=600)),
    cap("every open goes through the vault", t_erase7 + 0.9, y=286),
)

# ---------- 8 a stolen copy ----------
t_copy, t_lockd, t_never8, t_ask8, t_ref, t_att = (
    T(9, "copies the whole", 0.8), T(9, "Every share is locked", 3.0), T(9, "never there", 5.0), T(9, "ask the vault", 6.5),
    T(9, "refuses", 8.0), T(9, "record", 9.5))
_dbrows = "".join(locked_share(20, 40 + 36 * i, 62, 28, "") + locked_key(88, 40 + 36 * i, 62, 28) for i in range(3))
_copy = "".join(locked_share(20, 190 + 34 * i, 62, 28, "") + locked_key(88, 190 + 34 * i, 62, 28) for i in range(2))
figs["StolenCopy"] = join(
    g("up", 0.2, rect(10, 18, 150, 138, P, 12, MID) + txt(85, 33, "database", 12, MUT) + _dbrows + vault_side()),
    g("fade", t_copy, mallory(186, 222) + txt(85, 180, "stolen copy", 12, CORAL, weight=600)),
    fly(t_copy + 0.2, 0, -150, _copy),
    g("pop", t_lockd, rect(15, 186, 140, 70, "none", 10, LW, 2.5)),
    g("pop", t_never8, pill(236, 164, 100, 28, "stayed here", P, LIME, LIME, 12)),
    g("fade", t_never8 + 0.4, txt(218, 262, "no master key", 13, CORAL, weight=600, anchor="start")),
    g("fade", t_ask8, arrow(192, 202, 224, 170, CORAL, 3)),
    g("pop", t_ref, cross(222, 120, 13, CORAL, 5) + txt(196, 92, "refused", 13, CORAL, weight=600)),
    g("up", t_att, rect(222, 206, 130, 28, G, 6, CORAL, 1.5) + txt(287, 225, "log: refused", 12, CORAL, code=True)),
)

# ---------- 9 a broken-in server ----------
t_take, t_allowed, t_right, t_answer, t_rules, t_same = (
    T(10, "takes over", 1.0), T(10, "allowed to open", 2.5), T(10, "look right", 4.0), T(10, "answers them", 5.5),
    T(10, "Its rules", 7.0), T(10, "met the same", 10.0))
figs["InsideServer"] = join(
    g("up", 0.2, signer_box() + vault_side()),
    g("fade", t_take, signer_box(CORAL, "signer", 3.5) + mallory(82, 92)),
    g("pop", t_allowed, pill(22, 164, 120, 28, "may open: yes", P, LIME, LIME, 12)),
    g("fade", t_right, arrow(156, 70, 218, 70, LIME) + locked_key(162, 36, 52, 26)),
    g("fade", t_answer, arrow(218, 126, 156, 126, CORAL) + open_key(188, 104, CORAL)),
    "".join(fly(t_answer + 0.35 * i, 60, -90, open_key(46 + 56 * i, 224, CORAL)) for i in range(3)),
    g("fade", t_answer + 1.0, txt(102, 258, "open data keys", 12, CORAL, weight=600)),
    g("up", t_rules, rect(196, 186, 156, 66, G, 8, LIME, 2) + txt(274, 208, "rules and log", 13, LIME, weight=600)
      + txt(274, 227, "who may open", 12, LW) + txt(274, 243, "each call recorded", 12, LW)),
    cap("an allowed caller gets answers", t_same, y=286, color=CORAL),
)

# ---------- 10 the bound wallet id ----------
t_bound, t_do, t_ctx, t_moveit, t_refuse, t_vis = (
    T(11, "bound a wallet id", 0.8), T(11, "Do the same", 2.5), T(11, "encryption context", 4.0), T(11, "Move wallet", 6.0),
    T(11, "refuses", 9.0), T(11, "not secret", 10.0))


def tagpill(x, y, s, fill=LIME, ink=G):
    return rect(x, y, 64, 20, fill, 10) + txt(x + 32, y + 14, s, 12, ink, weight=600)


figs["BoundKey"] = join(
    g("up", 0.2, rect(10, 26, 340, 66, P, 12, MID) + txt(42, 64, "2", 16, LW, weight=600) + locked_share(72, 44, 118, 30, share_hex(2))),
    g("up", 0.35, rect(10, 106, 340, 66, P, 12, MID) + txt(42, 144, "3", 16, LW, weight=600) + locked_share(72, 124, 118, 30, share_hex(3))),
    g("out", t_moveit + 0.3, g("up", 0.2, locked_key(214, 44, 122, 30, key_hex(2)))),
    g("out", t_moveit + 0.3, g("up", 0.35, locked_key(214, 124, 122, 30, key_hex(3)))),
    fly(t_moveit + 0.4, 0, 80, locked_key(214, 44, 122, 30, key_hex(3))),
    g("fade", t_moveit + 0.9, rect(214, 124, 122, 30, "none", 7, MUT, 1.5, True)),
    g("pop", t_bound, tagpill(243, 78, "wallet 2")),
    g("out", t_moveit + 0.3, g("pop", t_do, tagpill(243, 158, "wallet 3"))),
    g("fade", t_moveit + 0.9, tagpill(243, 78, "wallet 3", CORAL, INK)),
    g("fade", t_ctx, txt(180, 196, "encryption context: the wallet id", 13, LIME, weight=600)),
    g("pop", t_refuse, cross(202, 59, 10, CORAL, 4.5) + rect(60, 208, 240, 30, P, 8, CORAL) + txt(180, 228, "asked for 2, key says 3: no", 13, CORAL, weight=600)),
    g("up", t_vis, rect(60, 250, 240, 28, G, 6, MUT, 1.5) + txt(180, 269, "log: unwrap, wallet=2", 12, LW, code=True)),
)

# ---------- 11 rotation and rewrap ----------
t_req, t_add, t_job, t_old, t_new, t_not = (
    T(12, "require a new", 0.8), T(12, "adds a new version", 3.0), T(12, "passes each", 5.0), T(12, "old version", 7.0),
    T(12, "the new one", 8.0), T(12, "not changed", 10.0))
_ys = [138, 176, 214]
figs["Rewrap"] = join(
    g("up", 0.2, rect(10, 14, 340, 84, P, 14, LW, 3) + txt(180, 32, "key vault", 13, MUT, weight=600)),
    g("up", 0.3, key(96, 58, LIME, 1.4) + txt(96, 86, "version 1", 12, LIME, weight=600)),
    g("fade", t_add, rect(56, 40, 80, 52, P, 8) + key(96, 58, MUT, 1.4) + txt(96, 86, "version 1", 12, MUT, weight=600)),
    g("pop", t_add, key(262, 58, LIME, 1.4) + txt(262, 86, "version 2", 12, LIME, weight=600)),
    g("fade", t_add + 0.3, arrow(146, 58, 224, 58, LIME)),
    g("fade", t_req, txt(98, 122, "locked share", 12, MUT) + txt(262, 122, "locked data key", 12, MUT)),
    "".join(g("up", 0.4 + 0.15 * i, txt(20, y + 20, str(w), 14, LW, weight=600) + locked_share(38, y, 120, 30, share_hex(w)))
            for i, (w, y) in enumerate(zip([1, 2, 3], _ys))),
    "".join(swap(t_job + 0.9 * i + 0.5, g("up", 0.4 + 0.15 * i, locked_key(184, y, 122, 30, key_hex(w), MUT)), locked_key(184, y, 122, 30, key_hex(w, DB)))
            for i, (w, y) in enumerate(zip([1, 2, 3], _ys))),
    "".join(g("fade", t_job + 0.9 * i, g("out", t_job + 0.9 * i + 0.9, rect(180, y - 4, 130, 38, "none", 9, LW, 2.5))) for i, y in enumerate(_ys)),
    "".join(g("pop", t_job + 0.9 * i + 0.8, txt(330, y + 20, "v2", 13, LIME, weight=600)) for i, y in enumerate(_ys)),
    g("fade", t_not, line("M38 252 V260 H158 V252", LIME, 2.5) + txt(98, 280, "same bytes", 14, LIME, weight=600)),
)

# ---------- 12 what gets rewritten ----------
t_without, t_with, t_tiny, t_mb, t_mil = (
    T(13, "Without envelopes", 0.8), T(13, "With them", 3.5), T(13, "tiny share", 5.5), T(13, "megabyte", 7.5),
    T(13, "A million shares", 10.0))


def bar(x, y, w, color, t):
    return f'<g class="grow" style="--d:{t:.2f}s">{rect(x, y, w, 20, color, 4)}</g>'


figs["Sizes"] = join(
    g("up", 0.2, txt(180, 24, "toy: bytes rewritten for a new key", 14, LW, weight=600)),
    g("fade", t_tiny, txt(14, 58, f"a {K.SHARE_LEN} byte share", 13, MUT, "start", weight=600)),
    g("fade", t_without, txt(14, 82, "direct", 12, CORAL, "start")) + bar(74, 70, 60, CORAL, t_without),
    g("fade", t_tiny + 0.3, txt(142, 85, f"{DIRECT_SMALL} B", 13, CORAL, "start", weight=600)),
    g("fade", t_with, txt(14, 108, "envelope", 12, LIME, "start")) + bar(74, 96, 60, LIME, t_with),
    g("fade", t_tiny + 0.3, txt(142, 111, f"{WRAPPED} B, no saving", 13, LIME, "start", weight=600)),
    g("fade", t_mb, line("M14 130 H346", MID, 2) + txt(14, 156, "a 1 MiB backup", 13, MUT, "start", weight=600)
      + txt(14, 180, "direct", 12, CORAL, "start") + txt(14, 206, "envelope", 12, LIME, "start")),
    bar(74, 168, 272, CORAL, t_mb + 0.3),
    g("fade", t_mb + 0.9, txt(340, 183, f"{DIRECT_BIG:,} B", 13, INK, "end", weight=600)),
    g("pop", t_mb + 1.4, rect(74, 194, 4, 20, LIME, 1) + txt(86, 209, f"{WRAPPED} B", 13, LIME, "start", weight=600)),
    g("up", t_mil, rect(40, 236, 280, 46, P, 10, LW) + txt(180, 256, "a million shares:", 13, MUT) + txt(180, 274, "a million small vault calls", 14, LW, weight=600)),
)

# ---------- 13 rotate alone rewraps nothing ----------
t_switch, t_both, t_stay, t_warn, t_first, t_check13, t_destroy = (
    T(14, "Switching on", 0.8), T(14, "Amazon and Google", 3.0), T(14, "old version stays", 4.5), T(14, "Google warns", 6.0),
    T(14, "Rewrap first", 9.0), T(14, "check every row", 10.0), T(14, "only then destroy", 11.0))
_ys13 = [104, 140, 176]
figs["OldVersion"] = join(
    g("up", 0.2, key(76, 38, LIME, 1.3) + txt(76, 68, "version 1", 12, LIME, weight=600)),
    g("pop", t_switch, key(284, 38, LIME, 1.3) + txt(284, 68, "version 2, new", 12, LIME, weight=600)),
    g("fade", t_switch + 0.3, arrow(122, 38, 236, 38, LIME) + txt(180, 28, "rotate", 13, LIME, weight=600)),
    "".join(g("up", 0.4 + 0.15 * i, locked_key(30, y, 122, 30, key_hex(w), MUT) + txt(172, y + 20, "v1", 13, LW, weight=600))
            for i, (w, y) in enumerate(zip([1, 2, 3], _ys13))),
    between(t_both, t_warn, txt(188, 123, "not rewritten", 13, MUT, "start")),
    between(t_stay, t_warn, txt(188, 159, "still opens", 13, LIME, "start", weight=600) + txt(188, 177, "with v1", 13, LIME, "start", weight=600)),
    g("fade", t_first, txt(188, 141, "keep version 1", 13, MUT, "start") + txt(188, 159, "until no row", 13, MUT, "start") + txt(188, 177, "needs it", 13, MUT, "start")),
    between(t_warn, t_first, cross(76, 38, 17, CORAL, 5)
            + "".join(rect(30, y, 122, 30, CORAL, 7) + txt(91, y + 20, "lost", 13, INK, weight=600) for y in _ys13)),
    between(t_warn + 0.3, t_first, txt(276, 102, "destroyed too soon", 13, CORAL, weight=600)),
    g("up", t_first, pill(14, 232, 100, 30, "1 rewrap", P, LIME, LW)),
    g("up", t_check13, pill(130, 232, 100, 30, "2 check", P, LIME, LW)),
    g("up", t_destroy, pill(246, 232, 100, 30, "3 destroy", P, LIME, LW)),
    g("fade", t_destroy, arrow(116, 247, 128, 247, LW) + arrow(232, 247, 244, 247, LW)),
)

# ---------- 14 a leaked data key ----------
t_copy14, t_new14, t_still, t_again, t_one, t_also, t_stolen = (
    T(15, "copies one open", 1.0), T(15, "new master key", 4.0), T(15, "still locked", 5.0), T(15, "Lock the share again", 6.5),
    T(15, "Only one share", 8.5), T(15, "copied the locked share", 10.0), T(15, "as stolen", 12.0))
figs["LeakedKey"] = join(
    g("up", 0.2, rect(12, 18, 126, 76, P, 12, MID) + txt(75, 36, "server memory", 12, MUT) + open_key(75, 66)),
    g("fade", t_copy14, mallory(314, 46)),
    fly(t_copy14 + 0.2, -188, 8, open_key(263, 58, CORAL)),
    g("up", 0.3, txt(30, 128, "1", 15, LW, weight=600) + locked_share(46, 108, 126, 30, share_hex(1))),
    g("up", 0.4, txt(30, 168, "2", 15, LW, weight=600) + locked_share(46, 148, 126, 30, share_hex(2))),
    g("up", 0.5, txt(30, 208, "3", 15, LW, weight=600) + locked_share(46, 188, 126, 30, share_hex(3))),
    g("pop", t_new14, key(266, 196, LIME, 1.2) + txt(266, 220, "new master key", 12, LIME, weight=600)),
    between(t_still, t_again, arrow(248, 78, 178, 156, CORAL, 3) + txt(274, 120, "still opens", 13, CORAL, weight=600)),
    g("fade", t_again, rect(46, 148, 126, 30, G, 7, LIME, 3) + lock(61, 163, LIME) + txt(120, 168, "new data key", 13, LIME, weight=600)),
    g("pop", t_one, tick(188, 123) + tick(188, 203)),
    g("up", t_also, rect(206, 104, 146, 62, P, 10, CORAL) + txt(279, 122, "copy taken before", 12, MUT)
      + locked_share(221, 130, 116, 28, share_hex(2), CORAL)),
    g("pop", t_stolen, pill(70, 244, 220, 32, "treat that share as stolen", CORAL, CORAL, INK, 14)),
)

# ---------- 15 lose the master key ----------
t_one15, t_del, t_locked, t_seven, t_disable = (
    T(16, "must not lose", 1.0), T(16, "Delete it", 3.0), T(16, "stays locked", 4.5), T(16, "seven days", 7.0),
    T(16, "disable it", 9.5))
_lk = [(24 + 110 * i, 150) for i in range(3)]
figs["LostMaster"] = join(
    g("up", 0.2, rect(112, 14, 136, 100, P, 14, LW, 3) + txt(180, 34, "key vault", 13, MUT, weight=600)),
    g("out", t_del + 0.3, g("up", 0.4, key(180, 62, LIME, 1.6) + txt(180, 96, "master key", 12, LIME, weight=600))),
    g("fade", t_one15, line("M150 114 L76 146 M180 114 V146 M210 114 L284 146", MID, 3, True)),
    "".join(g("up", 0.5 + 0.1 * i, locked_key(x, y, 92, 30)) for i, (x, y) in enumerate(_lk)),
    g("fade", t_del + 0.5, cross(180, 68, 20, CORAL, 6)),
    "".join(g("pop", t_locked + 0.2 * i, rect(x, y, 92, 30, CORAL, 7) + lock(x + 16, y + 15, INK) + txt(x + 56, y + 20, "forever", 13, INK, weight=600))
            for i, (x, y) in enumerate(_lk)),
    g("up", t_seven, rect(40, 200, 130, 58, P, 10, LW) + txt(105, 226, "7+ days", 18, LW, weight=600) + txt(105, 246, "before deletion", 12, MUT)),
    g("up", t_disable, rect(190, 200, 130, 58, P, 10, LIME, 2.5) + txt(255, 226, "disable", 18, LIME, weight=600) + txt(255, 246, "can be undone", 12, MUT)),
)


# ---------- write ----------
def pascal(n):
    return "".join(p[:1].upper() + p[1:] for p in n.split("-"))


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, f"{name}.astro"), "w").write(body + "\n")
print(len(figs), "figures;", "timed from audio" if CARDS else "placeholder timings")
