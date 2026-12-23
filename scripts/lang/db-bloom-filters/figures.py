"""Generate the db-bloom-filters short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-bloom-filters/figures.py \
           src/components/shorts/figures/db-bloom-filters
Bit positions, rates and counts come from sims/ (the .out files and the helpers in sims/_bloom.py).
Animation timings come from the narration's word timings in
public/shorts/db-bloom-filters/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SIMS = os.path.join(HERE, "sims")
sys.path.insert(0, SIMS)
import _bloom as bl  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-bloom-filters"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def sim_out(name):
    return open(os.path.join(SIMS, name + ".out")).read()


def grab(name, pattern):
    m = re.search(pattern, sim_out(name))
    assert m, (name, pattern)
    return m.groups()


FILE_KEYS = ["Alice", "Dave", "Judy"]
POS = {n: bl.toy_positions(n) for n in FILE_KEYS + ["Bob", "Carol", "bal_40", "bal_41", "bal_42"]}
LIT = sorted({p for n in FILE_KEYS for p in POS[n]})
(DARK,) = [p for p in POS["Bob"] if p not in LIT]
assert all(p in LIT for p in POS["Carol"])

RATES = [(int(a), float(b)) for a, b in re.findall(r"bits_per_key\s+(\d+) probes\s+\d+ toy ([\d.]+)", sim_out("rates"))]
assert [a for a, _ in RATES] == [2, 4, 6, 8, 10, 16]
ANSWERS = grab("files", r"answers_file6_to_file1 (.*) files_read")[0].split()
assert ANSWERS == ["no", "no", "no", "maybe", "no", "maybe"]
NO_F, YES_F = (int(x) for x in grab("files", r"reads_without (\d+) reads_with (\d+)"))
BLK, NLOGS, NITEMS, NSET = (int(x) for x in grab("header", r"block (\d+) logs (\d+) distinct_items (\d+) bits_set (\d+)"))
ALICE_TOPIC = bl.padded(bl.who("Alice"))
ALICE_HASH = bl.kec(ALICE_TOPIC)
ALICE_POS = bl.eth_positions(ALICE_TOPIC)
assert str(ALICE_POS) in sim_out("header")
FIXED = [(int(a), float(b), float(c)) for a, b, c in re.findall(r"items\s+(\d+) lit ([\d.]+) false_maybe ([\d.]+)", sim_out("header"))]
MEAN_LIT = float(grab("mainnet", r"mean_lit ([\d.]+)")[0])
ALL_LIT = int(grab("mainnet", r"blocks_every_bit_lit (\d+)")[0])
MEAN_MAYBE = float(grab("mainnet", r"mean_maybe_blocks_of_100 ([\d.]+)")[0])
BLOCK_LIT = [bin(int(l.split("\t")[1], 16)).count("1") / 2048 for l in open(os.path.join(SIMS, "blooms.tsv")).read().splitlines()]
assert len(BLOCK_LIT) == 100 and abs(sum(BLOCK_LIT) / 100 - MEAN_LIT) < 0.001 and sum(x == 1 for x in BLOCK_LIT) == ALL_LIT
OPENED = [int(x) for x in grab("chain", r"opened \[([\d, ]+)\] found")[0].split(",")]
FOUND = [int(x) for x in grab("chain", r"found \[([\d, ]+)\]")[0].split(",")]
assert OPENED == [3, 6, 8] and FOUND == [3, 8]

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


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- the 16-bit row, the same on every toy card ----------
BX, BW, BP, BH = 8.5, 20, 21.5, 26


def bx(i):
    return BX + i * BP + BW / 2


def bit_row(y, nums=True):
    s = "".join(rect(BX + i * BP, y, BW, BH, MID, 3) + txt(bx(i), y + 18, "0", 13, MUT, code=True) for i in range(16))
    if nums:
        s += "".join(txt(bx(i), y + BH + 14, i, 12, MUT) for i in range(16))
    return s


def on_cell(i, y, color=LIME):
    return rect(BX + i * BP, y, BW, BH, color, 3) + txt(bx(i), y + 18, "1", 13, G if color != CORAL else INK, code=True, weight=700)


def ring(i, y, color=LW):
    return rect(BX + i * BP - 2, y - 2, BW + 4, BH + 4, "none", 4, color, 2.5)


def lit_cells(y, bits=LIT):
    return "".join(on_cell(i, y) for i in bits)


def probes(name, x, y0, y1, d, color=LW, step=0.0):
    """Three lines from a name chip at (x, y0) down to its three bits at y1."""
    return "".join(drawn(f"M{x:g} {y0:g} L{bx(p):g} {y1:g}", d + i * step, color, 2) for i, p in enumerate(POS[name]))


def file_box(x, y, w, h, n, stroke=MID, fill=P):
    """A sorted file on disk, as in the LSM part: a panel with its number."""
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + 18, f"file {n}", 13, MUT, weight=600)


figs = {}

# ---------- 1 cover: six files, a tiny filter on each, one says maybe ----------
cov = [txt(180, 40, "Is the key in there?", 18, LW, weight=600)]
for i in range(6):
    n = 6 - i
    x = 10 + i * 58
    hit = n == 1
    cov.append(rect(x, 62, 50, 36, P, 6, LIME if hit else MID))
    for b in range(8):
        on = (b * 3 + i * 5) % 7 < 3 or (hit and b in (1, 4, 6))
        cov.append(rect(x + 6 + (b % 4) * 10, 70 + (b // 4) * 12, 8, 9, LIME if on else MID, 2))
    cov.append(txt(x + 25, 124, "maybe" if hit else "no", 14, LIME if hit else CORAL, weight=700))
    cov.append(f'<path d="M{x + 25:g} 134 v22" stroke="{LIME if hit else MID}" stroke-width="3" stroke-linecap="round"/>')
    cov.append(rect(x, 164, 50, 70, LIME if hit else P, 6, LIME if hit else MID))
    cov.append(txt(x + 25, 204, n, 16, G if hit else MUT, code=True, weight=700))
cov.append(rect(6, 238, 348, 6, MID, 2))
cov.append(txt(180, 276, "skip the files that say no", 15, LIME, weight=600))
figs["Cover"] = "\n".join(cov)

# ---------- 2 the puzzle: six files, all to hear no ----------
a0, a1 = T(2, "a key that", 2.5), T(2, "checks all", 6.0)
a2, a3 = T(2, "only to learn", 8.0), T(2, "Could the", 11.0)
pz = [pop(a0, pill(116, 16, 128, 34, "read: Zed", stroke=LW))]
for i in range(6):
    n = 6 - i
    x = 8 + i * 58
    pz.append(file_box(x, 90, 52, 92, n))
for i in range(6):
    x = 8 + i * 58
    d = a1 + i * 0.3
    pz.append(fade(d, rect(x, 90, 52, 92, "none", 8, CORAL, 2.5) + txt(x + 26, 148, "✗", 22, CORAL, weight=700)))
pz.append(txt(30, 206, "newest", 12, MUT) + txt(330, 206, "oldest", 12, MUT))
pz.append(fade(a2, txt(180, 234, "six checks, no key", 17, CORAL, weight=700)))
pz.append(caption("know before reading?", a3, y=274, fs=15))
figs["ThePuzzle"] = "\n".join(pz)

# ---------- 4 a row of bits ----------
b0, b1 = T(4, "keep a short", 2.0), T(4, "To add Alice", 4.5)
b2, b3 = T(4, "pick three", 7.0), T(4, "Dave and Judy", 9.0)
b4 = T(4, "names are not", 14.0)
Y = 196
bits4 = [rect(8, 14, 344, 62, P, 10, MID) + txt(20, 32, "file on disk: accounts", 13, MUT, "start")]
NAMEX = {"Alice": 70, "Dave": 180, "Judy": 290}
for name, x in NAMEX.items():
    bits4.append(txt(x, 62, name, 16, LW, weight=600))
bits4.append(fade(b0, txt(20, 262, "in memory: 16 bits", 13, LW, "start", weight=600) + bit_row(Y)))
bits4.append(pop(b1, pill(38, 92, 64, 28, "Alice", stroke=LIME)))
bits4.append(probes("Alice", 70, 122, Y - 3, b2, LIME, 0.12))
bits4.append(fade(b2 + 0.5, lit_cells(Y, POS["Alice"])))
for name, d in (("Dave", b3), ("Judy", b3 + 0.9)):
    x = NAMEX[name]
    bits4.append(pop(d, pill(x - 32, 92, 64, 28, name, stroke=LW)))
    bits4.append(probes(name, x, 122, Y - 3, d + 0.3, LW, 0.1))
    bits4.append(fade(d + 0.7, lit_cells(Y, POS[name])))
bits4.append(caption("bits only, no names", b4))
figs["BitRow"] = "\n".join(bits4)

# ---------- the filled filter, used by the next cards ----------
def filled(y, nums=True):
    return bit_row(y, nums) + lit_cells(y)


# ---------- 5 one dark bit ----------
c0, c1 = T(5, "Is Bob", 2.0), T(5, "three bits", 5.0)
c2, c3 = T(5, "one is still", 7.0), T(5, "definitely not", 11.0)
c4 = T(5, "stays closed", 13.0)
Y = 116
no = [txt(180, 24, "file holds Alice, Dave, Judy", 13, MUT)]
no.append(pop(c0, pill(138, 40, 84, 30, "Bob?", stroke=LW, fs=15)))
no.append(filled(Y))
no.append(probes("Bob", 180, 72, Y - 4, c1, LW, 0.2))
for p in POS["Bob"]:
    if p != DARK:
        no.append(fade(c1 + 0.8, ring(p, Y, LW)))
no.append(pop(c2, on_cell(DARK, Y, CORAL).replace(">1<", ">0<") + ring(DARK, Y, CORAL)))
no.append(pop(c3, pill(92, 176, 176, 34, "definitely not here", stroke=CORAL, ink=LW, fs=14)))
no.append(fade(c4, rect(120, 224, 120, 40, P, 8, MID) + txt(180, 249, "file: not read", 14, MUT, weight=600)))
no.append(caption("one 0 is enough to say no", c4 + 0.6))
figs["DarkBit"] = "\n".join(no)

# ---------- 6 all lit only means maybe ----------
d0, d1 = T(6, "Now Carol", 1.5), T(6, "three bits are all", 3.0)
d2, d3 = T(6, "Judy lit", 6.0), T(6, "Dave lit", 7.0)
d4, d5 = T(6, "share the third", 8.5), T(6, "says maybe", 10.0)
d6, d7 = T(6, "finds nothing", 12.0), T(6, "A real key", 15.0)
Y = 96
mb = [pop(d0, pill(132, 14, 96, 30, "Carol?", stroke=LW, fs=15)), filled(Y)]
mb.append(probes("Carol", 180, 46, Y - 4, d1, LW, 0.25))
lit_by = {12: ("Judy", d2), 6: ("Dave", d3), 8: ("Alice + Dave", d4)}
assert set(lit_by) == set(POS["Carol"])
for p, (who_lit, d) in lit_by.items():
    ytxt = 176 if p != 8 else 158
    mb.append(fade(d, ring(p, Y, LW) + f'<path d="M{bx(p):g} {Y + 44} V{ytxt - 12}" stroke="{MUT}" stroke-width="1.5"/>'
                   + txt(bx(p), ytxt, who_lit, 13, LW, weight=600)))
mb.append(pop(d5, pill(14, 196, 104, 34, "maybe", stroke=LW, fs=16)))
mb.append(fade(d5 + 0.5, drawn("M124 213 H152", d5 + 0.5, LW) + rect(160, 196, 190, 34, P, 8, LW) + txt(255, 218, "read the file", 14, LW, weight=600)))
mb.append(pop(d6, pill(160, 238, 190, 30, "Carol is not there", stroke=CORAL, fs=13)))
mb.append(fade(d6 + 0.6, txt(66, 258, "false positive", 13, CORAL, weight=700)))
mb.append(caption("a real key is never told no", d7))
figs["AllLit"] = "\n".join(mb)

# ---------- 7 the walk: ask the filters first ----------
w0 = T(7, "Each of its", 1.0)
w1 = T(7, "oldest file one", 4.0)
w_ = [T(7, "File six says", 7.0), T(7, "so does five", 8.0), T(7, "so does four", 9.0),
      T(7, "File three says", 10.0), T(7, "File two says", 13.0), T(7, "File one says", 14.5)]
w7, w8 = T(7, "read it and", 11.5), T(7, "there is Alice", 15.5)
w9, w10 = T(7, "Two files read", 17.0), T(7, "Across ten", 19.0)
wk = [pop(0.2, pill(124, 6, 112, 28, "read: Alice", stroke=LW))]
wk.append(txt(8, 52, "filters in memory", 12, MUT, "start") + txt(8, 142, "files on disk", 12, MUT, "start"))
for i in range(6):
    n = 6 - i
    x = 8 + i * 58
    wk.append(fade(w0, rect(x, 60, 52, 34, P, 6, MID) + txt(x + 26, 82, "bits", 12, MUT)))
    wk.append(file_box(x, 150, 52, 62, n))
wk.append(fade(w1, rect(8 + 5 * 58, 150, 52, 62, "none", 8, LW, 2) + txt(8 + 5 * 58 + 26, 196, "Alice", 13, LW, weight=600)))
for i, (ans, d) in enumerate(zip(ANSWERS, w_)):
    x = 8 + i * 58
    n = 6 - i
    if ans == "no":
        wk.append(pop(d, rect(x, 100, 52, 26, G, 6, MID) + txt(x + 26, 118, "no", 14, MUT, weight=700)))
    else:
        wk.append(pop(d, rect(x, 100, 52, 26, LW, 6) + txt(x + 26, 118, "maybe", 13, G, weight=700)))
x3 = 8 + 3 * 58
wk.append(pop(w7, rect(x3, 150, 52, 62, "none", 8, CORAL, 3) + txt(x3 + 26, 198, "✗", 22, CORAL, weight=700)))
x1 = 8 + 5 * 58
wk.append(pop(w8, rect(x1, 150, 52, 62, LIME, 8) + txt(x1 + 26, 168, "file 1", 13, G, weight=700) + txt(x1 + 26, 196, "Alice ✓", 13, G, weight=700)))
wk.append(fade(w9, txt(180, 236, "2 files read, not 6", 17, LIME, weight=700)))
wk.append(fade(w10, rect(16, 248, 328, 46, P, 10, LIME) + txt(180, 266, f"{10_000:,} missing keys, file reads:", 13, MUT)
          + txt(180, 286, f"{NO_F:,} without filters, {YES_F} with", 14, LW, weight=700)))
figs["AskFirst"] = "\n".join(wk)

# ---------- 8 bits per key ----------
e0 = T(8, "two bits for", 4.0)
e1 = T(8, "Ten bits", 7.0)
e2 = T(8, "RocksDB", 10.0)
e3 = T(8, "live in memory", 14.0)
rt = [txt(180, 20, "absent keys that get a maybe", 14, LW, weight=600), txt(14, 44, "bits per key", 12, MUT, "start")]
times = {2: e0, 4: e0 + 0.5, 6: e0 + 1.0, 8: e0 + 1.5, 10: e1, 16: e1 + 0.6}
for i, (bpk, r) in enumerate(RATES):
    y = 54 + i * 28
    w = max(3, r / RATES[0][1] * 196)
    lab = f"{r * 100:.0f}%" if r >= 0.1 else (f"{r * 100:.1f}%" if r >= 0.001 else f"{r * 100:.2f}%")
    color = CORAL if r > 0.1 else LIME
    rt.append(txt(40, y + 16, bpk, 14, LW, code=True, weight=700))
    rt.append(fade(times[bpk], g("grow", times[bpk], rect(66, y + 2, w, 18, color, 4)) + txt(72 + w, y + 16, lab, 13, LW, "start", weight=600)))
rt.append(fade(e2, rect(30, 228, 300, 30, P, 8, LIME) + txt(180, 248, "RocksDB: about 10 bits, about 1%", 13, LW, weight=600)))
rt.append(caption("memory paid, disk reads saved", e3))
figs["BitsPerKey"] = "\n".join(rt)

# ---------- 9 every block header carries one ----------
f0, f1 = T(9, "logs bloom", 3.0), T(9, "two thousand and", 5.0)
f2, f3 = T(9, "the contract that", 9.0), T(9, "its topics", 11.0)
f4, f5 = T(9, "name the event", 13.0), T(9, "the receiver", 15.0)
hd = [rect(8, 10, 344, 118, P, 10, LW) + txt(22, 30, "block header", 13, MUT, "start")]
for i, name in enumerate(("parent hash", "state root", "receipts root")):
    hd.append(txt(22, 54 + i * 22, name, 13, MUT, "start"))
hd.append(pop(f0, rect(160, 40, 178, 74, G, 8, LIME) + txt(249, 62, "logs bloom", 15, LIME, weight=700)))
hd.append(fade(f1, txt(249, 84, "2,048 bits", 14, LW, weight=600) + txt(249, 102, "= 256 bytes", 13, MUT)))
hd.append(txt(180, 232, "one log in this block", 13, MUT))
hd.append(fade(f2, rect(12, 164, 100, 44, P, 8, LW) + txt(62, 183, "contract", 13, MUT) + txt(62, 200, "token", 13, LW, weight=600)))
topics = [("event", "Transfer", f4), ("sender", "Bob", f4 + 0.6), ("receiver", "Alice", f5)]
for i, (kind, val, d) in enumerate(topics):
    x = 118 + i * 78
    hd.append(fade(f3 + i * 0.15, rect(x, 164, 72, 44, P, 8, MID) + txt(x + 36, 183, "topic", 12, MUT)))
    hd.append(fade(d, rect(x, 164, 72, 44, P, 8, LIME) + txt(x + 36, 183, kind, 12, MUT) + txt(x + 36, 200, val, 13, LW, weight=600)))
for i, (x, d) in enumerate(((62, f5 + 0.6), (154, f5 + 0.7), (232, f5 + 0.8), (310, f5 + 0.9))):
    hd.append(drawn(f"M{x:g} 162 C{x:g} 140 {200 + i * 30:g} 140 {200 + i * 30:g} 118", d, LIME, 2))
hd.append(caption("contract and topics go in", f5 + 1.5))
figs["InHeader"] = "\n".join(hd)

# ---------- 10 one hash, three bits ----------
h0, h1 = T(10, "one Keccak hash", 3.0), T(10, "three small pieces", 5.0)
h2, h3 = T(10, "Alices address", 10.0), T(10, "nine hundred and seventy one", 13.0)
h4, h5 = T(10, "three hundred and twelve", 15.0), T(10, "nine hundred and thirty", 17.0)
h6 = T(10, "We rebuilt", 20.0)
addr = bl.who("Alice").hex()
pieces = [ALICE_HASH[i:i + 2].hex() for i in (0, 2, 4)]
hs = [fade(0.2, rect(8, 8, 344, 26, P, 8, MID) + txt(180, 26, f"item: 000…000{addr[:4]}…{addr[-4:]}", 13, LW, code=True))]
hs.append(fade(h0, txt(180, 50, "Keccak-256", 13, LIME, weight=600)))
for i, pc in enumerate(pieces):
    x = 34 + i * 76
    hs.append(pop(h1 + i * 0.25, rect(x, 58, 68, 24, G, 6, LIME) + txt(x + 34, 75, pc, 14, LW, code=True, weight=700)))
hs.append(fade(h1 + 0.8, txt(264, 75, "…", 16, MUT, "start")))
GX0, GY0, CW = 30, 94, 4.7
grid = "".join(f"M{GX0 + c * CW:g} {GY0 + r * CW:g}h3.4v3.4h-3.4z" for r in range(32) for c in range(64))
hs.append(f'<path d="{grid}" fill="{MID}"/>')
for i, (p, d) in enumerate(zip(ALICE_POS, (h3, h4, h5))):
    cx_, cy_ = GX0 + (p % 64) * CW + 1.7, GY0 + (p // 64) * CW + 1.7
    x = 34 + i * 76 + 34
    hs.append(drawn(f"M{x:g} 84 L{cx_:g} {cy_:g}", d - 0.3, LW, 1.5))
    hs.append(pop(d, f'<circle cx="{cx_:g}" cy="{cy_:g}" r="6" fill="{LIME}"/>'))
for i, (p, d) in enumerate(zip(ALICE_POS, (h3, h4, h5))):
    hs.append(fade(d, txt(62 + i * 118, 276, f"bit {p}", 14, LIME, weight=700)))
hs.append(txt(348, 90, "2,048 bits", 12, MUT, "end"))
hs.append(txt(180, 259, "bit positions, counted from the low end", 12, MUT))
hs.append(fade(h6, txt(180, 292, f"a real block rebuilt: all bits match", 13, LW, weight=600)))
figs["ThreeBits"] = "\n".join(hs)

# ---------- 11 the wallet skims headers ----------
i0, i1 = T(11, "For each block", 3.0), T(11, "Alices address", 7.0)
i2 = T(11, "toy blocks say no", 10.0)
i3 = T(11, "Three say maybe", 13.0)
i4, i5 = T(11, "opens them", 15.0), T(11, "Two hold", 16.0)
i6 = T(11, "One holds nothing", 18.0)
ws = [pop(i0, pill(14, 8, 156, 30, "Transfer event?", stroke=LW)), pop(i1, pill(190, 8, 156, 30, "Alice's address?", stroke=LW))]
TW, TH = 62, 56


def tile_xy(n):
    k = n - 1
    return 13 + (k % 5) * 69, 56 + (k // 5) * 66


for n in range(1, 11):
    x, y = tile_xy(n)
    ws.append(rect(x, y, TW, TH, P, 8, MID) + txt(x + TW / 2, y + 20, f"block {n}", 12, MUT))
skipped = [n for n in range(1, 11) if n not in OPENED]
for j, n in enumerate(skipped):
    x, y = tile_xy(n)
    ws.append(fade(i2 + j * 0.2, rect(x, y, TW, TH, G, 8, MID) + txt(x + TW / 2, y + 20, f"block {n}", 12, MID) + txt(x + TW / 2, y + 42, "no", 14, MUT, weight=700)))
for n in OPENED:
    x, y = tile_xy(n)
    ws.append(pop(i3, rect(x, y, TW, TH, P, 8, LW, 3) + txt(x + TW / 2, y + 20, f"block {n}", 12, LW) + txt(x + TW / 2, y + 42, "maybe", 13, LW, weight=700)))
ws.append(fade(i4, txt(180, 206, "open their logs", 14, LW, weight=600)))
for j, n in enumerate(OPENED):
    bx_ = 14 + j * 113
    good = n in FOUND
    d = i5 + (0.3 if j else 0) if good else i6
    x, y = tile_xy(n)
    res = rect(bx_, 216, 106, 46, LIME if good else CORAL, 8) + txt(bx_ + 53, 234, f"block {n}", 12, G if good else INK) + \
        txt(bx_ + 53, 253, "payment ✓" if good else "nothing ✗", 13, G if good else INK, weight=700)
    ws.append(fade(i4, rect(bx_, 216, 106, 46, P, 8, MID) + txt(bx_ + 53, 244, f"block {n} logs", 12, MUT)))
    ws.append(pop(d, res))
ws.append(caption("toy run: 7 of 10 blocks skipped", i6 + 0.8))
figs["WalletScan"] = "\n".join(ws)

# ---------- 12 it cannot tell what came together ----------
j0, j1 = T(12, "one log is", 2.0), T(12, "Another is", 5.0)
j2, j3 = T(12, "The bag now", 8.0), T(12, "says maybe", 11.0)
j4, j5 = T(12, "Yet no", 12.5), T(12, "read the log", 14.5)
j6 = T(12, "Never credit", 16.5)
ct = [fade(j0, rect(8, 10, 168, 92, P, 10, LW) + txt(92, 30, "log 1", 12, MUT) + txt(92, 54, "Transfer", 15, LIME, weight=700) + txt(92, 80, "Bob to Carol", 14, LW))]
ct.append(fade(j1, rect(184, 10, 168, 92, P, 10, LW) + txt(268, 30, "log 2", 12, MUT) + txt(268, 54, "Approval", 15, LW, weight=700) + txt(268, 80, "Alice lets Bob spend", 13, LW)))
ct.append(rect(60, 130, 240, 58, G, 12, MID) + txt(180, 126, "one filter for both", 12, MUT))
ct.append(pop(j2, pill(74, 144, 94, 30, "Transfer", stroke=LIME)) + pop(j2 + 0.4, pill(192, 144, 94, 30, "Alice", stroke=LIME)))
ct.append(drawn("M92 104 L121 142", j2, LIME) + drawn("M250 104 L239 142", j2 + 0.4, LIME))
ct.append(pop(j3, pill(90, 198, 180, 30, "to Alice? maybe", stroke=LW, fs=14)))
ct.append(fade(j4, txt(180, 250, "no transfer touches Alice", 15, CORAL, weight=700)))
ct.append(fade(j5, txt(180, 270, "only the log itself can tell", 13, LW, weight=600)))
ct.append(caption("never credit on a maybe", j6, color=CORAL, y=293))
figs["CameTogether"] = "\n".join(ct)

# ---------- 13 a fixed size fills up ----------
k0, k1 = T(13, "two thousand and", 5.0), T(13, "a hundred items", 8.0)
k2, k3 = T(13, "With a thousand", 11.0), T(13, "With two thousand", 14.0)
fx = [txt(180, 22, "always 2,048 bits", 15, LW, weight=700)]
fx.append(txt(180, 248, "by the standard formula", 12, MUT))
fx.append(fade(0.3, txt(14, 46, "items", 12, MUT, "start") + txt(150, 46, "bits lit", 12, MUT) + txt(346, 46, "false maybe", 12, MUT, "end")))
rows = {100: (k1, "1 in 400"), 1000: (k2, f"{FIXED[2][2] * 100:.0f}%"), 2000: (k3, f"{FIXED[3][2] * 100:.0f}%")}
assert FIXED[0][0] == 100 and FIXED[2][0] == 1000 and FIXED[3][0] == 2000 and round(1 / FIXED[0][2]) == 400
for j, (items, (d, maybe)) in enumerate(rows.items()):
    lit_frac = dict((a, b) for a, b, _ in FIXED)[items]
    y = 62 + j * 60
    bad = items > 100
    fx.append(txt(14, y + 24, f"{items:,}", 16, LW, "start", code=True, weight=700))
    fx.append(rect(72, y + 6, 156, 26, MID, 5))
    fx.append(fade(d, g("grow", d, rect(72, y + 6, 156 * lit_frac, 26, CORAL if bad else LIME, 5))))
    fx.append(fade(d + 0.5, txt(346, y + 25, maybe, 16, CORAL if bad else LIME, "end", weight=700)))
fx.append(caption("a busy block says maybe to almost anything", k3 + 1.5, color=CORAL, y=268, fs=13))
figs["FixedSize"] = "\n".join(fx)

# ---------- 14 real blocks ----------
m0, m1 = T(14, "one hundred recent", 1.5), T(14, "eighty one percent", 4.0)
m2, m3 = T(14, "nine blocks", 7.0), T(14, "sixty two of", 11.0)
m4 = T(14, "A proposal", 14.0)
rb = [txt(180, 18, "bits lit, 100 real Ethereum blocks", 14, LW, weight=600)]
BASE, HGT = 130, 96
rb.append(rect(14, BASE - HGT, 332, HGT, P, 6))
for n, frac in enumerate(BLOCK_LIT):
    x = 20 + n * 3.2
    color = CORAL if frac == 1 else LIME
    rb.append(fade(m0 + n * 0.012, f'<rect x="{x:g}" y="{BASE - HGT * frac:.1f}" width="2.4" height="{HGT * frac:.1f}" fill="{color}"/>'))
avg_y = BASE - HGT * MEAN_LIT
rb.append(fade(m1, f'<path d="M16 {avg_y:.1f} H344" stroke="{LW}" stroke-width="2" stroke-dasharray="6 4"/>'))
rb.append(txt(180, 145, "blocks 26,695,734 to 26,695,833", 12, MUT))
rb.append(fade(m1, txt(14, 166, f"average: {MEAN_LIT * 100:.0f}% lit", 15, LW, "start", weight=700)))
rb.append(fade(m2, txt(14, 188, f"{ALL_LIT} blocks: every bit lit", 14, CORAL, "start", weight=700)))
rb.append(fade(m3, rect(12, 198, 336, 54, P, 10, CORAL) + txt(180, 219, "a made-up address gets maybe from", 13, MUT)
          + txt(180, 241, f"about {MEAN_MAYBE:.0f} of 100 blocks", 16, CORAL, weight=700)))
rb.append(fade(m4, rect(40, 260, 280, 30, P, 8, LW) + txt(180, 280, "EIP-7668: empty it (stagnant)", 13, LW, weight=600)))
figs["RealBlocks"] = "\n".join(rb)

# ---------- 15 you cannot rub a key out ----------
n0, n1 = T(15, "Say Dave", 1.0), T(15, "bits back off", 4.0)
n2, n3 = T(15, "goes dark", 6.0), T(15, "tells Alices", 9.0)
n4, n5 = T(15, "plain Bloom filters never", 12.0), T(15, "builds a new filter", 17.0)
Y = 96
assert set(POS["Dave"]) & set(POS["Alice"]) == {8}
de = [pop(n0, pill(106, 8, 148, 30, "Dave closes", stroke=CORAL)), txt(180, 66, "erase Dave's bits?", 13, MUT)]
de.append(bit_row(Y))
de.append("".join(on_cell(i, Y) for i in LIT if i not in POS["Dave"]))
de.append(out(n1, "".join(on_cell(i, Y) for i in POS["Dave"])))
for i in POS["Dave"]:
    if i != 8:
        de.append(fade(n1, ring(i, Y, MUT)))
de.append(pop(n2, ring(8, Y, CORAL)))
de.append(fade(n2, f'<path d="M{bx(8):g} {Y + 44} V166" stroke="{CORAL}" stroke-width="1.5"/>' + txt(180, 180, "Alice's bit too", 13, CORAL, weight=700)))
de.append(pop(n3, pill(80, 192, 200, 30, "Alice? no. Wrong!", stroke=CORAL, fs=14)))
de.append(fade(n5, rect(16, 234, 92, 40, P, 8, MID) + txt(62, 259, "old files", 13, MUT) + drawn("M114 254 H140", n5 + 0.2, LIME)
          + rect(146, 234, 198, 40, P, 8, LIME) + txt(245, 251, "new file", 13, LW, weight=700) + txt(245, 268, "new filter, from scratch", 12, LIME)))
de.append(caption("never erase, rebuild", n5 + 0.8, y=295))
figs["NoErase"] = "\n".join(de)

# ---------- 16 one exact key ----------
q0, q1 = T(16, "account forty two", 2.0), T(16, "between forty and", 5.0)
q2, q3 = T(16, "Hashing scatters", 8.0), T(16, "A range scan", 14.0)
Y = 170
er = [pop(q0, pill(40, 12, 280, 30, "is account 42 here?  maybe or no", stroke=LIME, fs=13)),
      pop(q1, pill(40, 50, 280, 30, "anything from 40 to 50?  no idea", stroke=CORAL, fs=13))]
er.append(bit_row(Y, nums=False))
XS = {"bal_40": 90, "bal_41": 180, "bal_42": 270}
for j, (name, x) in enumerate(XS.items()):
    color = (LW, LIME, CORAL)[j]
    er.append(fade(q2 + j * 0.5, pill(x - 34, 96, 68, 28, name, stroke=color, code=True)))
    er.append(probes(name, x, 126, Y - 3, q2 + 0.2 + j * 0.5, color, 0.08))
    er.append("".join(fade(q2 + 0.8 + j * 0.5, on_cell(p, Y)) for p in POS[name]))
er.append(fade(q2 + 2.2, txt(180, 224, "neighbours, scattered bits", 14, LW, weight=600)))
er.append(caption("a range scan must look in the files", q3, y=262, fs=14))
figs["ExactKey"] = "\n".join(er)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written")
