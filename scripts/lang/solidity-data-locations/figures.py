"""Generate the solidity-data-locations short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-data-locations/figures.py src/components/shorts/figures/solidity-data-locations
Code shown on the cards is read from the checked files next to this one (the lines between the
[name] and [end] comments, or lines of the fail/ files). Error texts come from the fail/*.err files
and cmd/*.out, which check.py compares with a real run. Animation timings come from the narration's
word timings in public/shorts/solidity-data-locations/audio/manifest.json; without it, placeholder
times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-data-locations"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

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


# ---------- checked snippets and real compiler messages ----------
def read(path):
    return open(os.path.join(HERE, path)).read()


def dedent(part):
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def snippet(path, tag):
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    return dedent(lines[a + 1:b])


def pick(path, *wanted):
    """Lines of a checked file, each found by its stripped text."""
    lines = read(path).split("\n")
    out = []
    for w in wanted:
        out.append(next(l for l in lines if l.strip() == w))
    return dedent(out)


ERR_NOLOC = read("fail/no_location.err").strip()
ERR_CALLDATA = read("fail/write_calldata.err").strip()
ERR_MAPPING = read("fail/mapping_memory.err").strip()
WARN = read("cmd/view-warning.out").split("\n")[0].strip()
assert ERR_NOLOC == 'Data location must be "storage", "memory" or "calldata" for variable, but none was given.'
assert WARN == "Warning: Function state mutability can be restricted to view"


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def path(d_, stroke, sw=2.5, fill="none"):
    return f'<path d="{d_}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def val(x, y, w, s, fill=LW, ink=G, h=32, fs=15, stroke=None):
    return rect(x, y, w, h, fill, 6, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=True)


def drawn(d_path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, way, d, color=LW):
    p = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
             d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    return g("fade", d + 0.45, path(p, color))


def tick(x, y, d, color=LIME):
    return g("pop", d, f'<circle cx="{x}" cy="{y}" r="13" fill="{color}"/>' + path(f"M{x - 6} {y} l4 5 l8 -10", G, 3))


def cross(x, y, d, r=13):
    return g("pop", d, f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CORAL}"/>' + path(f"M{x - 5} {y - 5} l10 10 M{x + 5} {y - 5} l-10 10", INK, 3))


KEYWORDS = ("function", "external", "pure", "returns", "for", "uint256", "public", "address", "calldata", "memory",
            "storage", "new", "mapping", "struct", "string")
TOKEN = re.compile(r'//.*$|"[^"]*"|\b(?:' + "|".join(KEYWORDS) + r')\b|\w+|\s+|.')


def colour_line(line_, bad=False):
    if bad:
        return f'<tspan fill="{CORAL}">{esc(line_)}</tspan>'
    parts = []
    for tok in TOKEN.findall(line_):
        col = MUT if tok.startswith("//") or tok.startswith('"') else LIME if tok in KEYWORDS else LW
        if parts and tok.isspace():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=(), bad=()):
    """A code window. marks: (line index, t_in, t_out or None) highlight bars. bad: coral line indexes."""
    out = [rect(8, y0, 344, len(lines) * lh + 14, P, 12, MID)]
    base = y0 + 20
    for i, t_in, t_out in marks:
        bar = rect(14, base + i * lh - 13, 332, lh, MID, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    for i, l in enumerate(lines):
        if l.strip():
            indent = len(l) - len(l.lstrip())
            x = 22 + 4 * indent
            assert x + 7.8 * len(l.strip()) <= 352, ("too wide", l)
            out.append(g("fade", d0 + 0.05 * i,
                         f'<text class="code" x="{x:g}" y="{base + i * lh:g}" font-size="{fs}" fill="{LW}">{colour_line(l.strip(), i in bad)}</text>'))
    return "\n".join(out)


# The three places, drawn the same way on every card.
def cabinet(x, y, w, h, label="storage"):
    out = txt(x + w / 2, y - 7, label, 13, LIME, weight=600)
    out += rect(x, y, w, h, P, 10, LW, 3)
    out += path(f"M{x} {y + h - 22} H{x + w}", LW, 2)
    out += rect(x + w / 2 - 16, y + h - 14, 32, 6, LW, 3)
    return out


def board(x, y, w, h, label="memory"):
    out = txt(x + w / 2, y - 7, label, 13, LW, weight=600)
    out += path(f"M{x + 20} {y + h} l-8 16 M{x + w - 20} {y + h} l8 16", MUT, 3)
    out += rect(x, y, w, h, WHITE, 6, MUT, 3)
    return out


def envelope(x, y, w, h):
    return rect(x, y, w, h, LW, 6) + path(f"M{x + 3} {y + 3} L{x + w / 2} {y + h * 0.36} L{x + w - 3} {y + 3}", MID, 2)


def glass(x, y, w, h):
    return (f'<rect x="{x - 8}" y="{y - 8}" width="{w + 16}" height="{h + 16}" rx="10" fill="{WHITE}" fill-opacity="0.10" stroke="{MUT}" stroke-width="2"/>'
            + path(f"M{x - 2} {y + 14} L{x + 12} {y}", WHITE, 3) + path(f"M{x - 2} {y + 28} L{x + 26} {y}", WHITE, 2))


def record(x, y, w, score, fill=LW, ink=G, score_fill=None):
    """A player record: name on the left, score in a box on the right."""
    out = rect(x, y, w, 36, fill, 6) + bold(x + 10, y + 23, "Alice", 14, ink, "start")
    out += rect(x + w - 46, y + 5, 40, 26, score_fill or G, 5) + bold(x + w - 26, y + 24, score, 15, LW, code=True)
    return out


figs = {}

# ---------- 1 cover: the three places ----------
cv = [bold(180, 30, "one record, three places", 15, LW)]
cv.append(cabinet(14, 92, 98, 118))
cv.append(rect(19, 116, 88, 36, LW, 6) + bold(27, 139, "Alice", 14, G, "start") + rect(72, 121, 30, 26, G, 5)
          + bold(87, 140, "50", 14, LW, code=True))
cv.append(board(130, 92, 100, 98))
cv.append(txt(180, 132, "a + b", 16, G, code=True) + txt(180, 158, "= 7", 16, G, code=True))
cv.append(envelope(256, 112, 82, 68) + bold(297, 162, "input", 13, G) + glass(256, 112, 82, 68)
          + txt(297, 85, "calldata", 13, MUT, weight=600))
for x, s, col in [(63, "stays", LIME), (180, "wiped", CORAL), (297, "read only", MUT)]:
    cv.append(bold(x, 232, s, 14, col))
cv.append(caption("Where does it live?", 1.2, 274, LIME, 17))
figs["Cover"] = "\n".join(cv)

# ---------- 2 hook ----------
hook_code = pick("src/Players.sol", "Player public player =", 'Player("Alice", 50);') + [""] + snippet("src/Players.sol", "copy")
t_fifty, t_load, t_add, t_ok, t_what = (T(2, "fifty points", 0.8), T(2, "loads the record", 2.4), T(2, "adds ten", 4.0),
                                        T(2, "succeeds", 5.4), T(2, "What score", 6.8))
hk = [code(hook_code, y0=6, lh=19, marks=[(1, t_fifty, t_load), (4, t_load, t_add), (5, t_add, t_ok)])]
hk.append(g("fade", 0.4, cabinet(16, 184, 168, 82)))
hk.append(g("fade", T(2, "record is saved", 1.6), record(28, 196, 144, "50")))
hk.append(g("fade", t_ok, rect(204, 164, 140, 34, P, 10, LIME) + bold(274, 186, "success ✓", 14, LIME)))
hk.append(g("pop", t_what, rect(204, 208, 140, 58, P, 10, CORAL) + bold(274, 231, "stored score", 13, MUT)
            + bold(274, 256, "?", 22, CORAL)))
figs["TenPoints"] = "\n".join(hk)

# ---------- 4 value types and reference types ----------
t_num, t_bool, t_addr, t_copied = T(4, "A number", 0.5), T(4, "true or false", 1.3), T(4, "an address", 2.2), T(4, "simply copied", 3.2)
t_lists, t_records, t_text, t_maps, t_ref, t_where = (T(4, "Lists", 4.4), T(4, "records", 5.0), T(4, "text", 5.4), T(4, "mappings", 6.0),
                                                      T(4, "reference types", 7.6), T(4, "where each one lives", 9.6))
tk = [g("fade", 0.2, txt(16, 24, "small: just copied", 13, LIME, "start", weight=600))]
for x, s, t in [(16, "uint256", t_num), (130, "bool", t_bool), (244, "address", t_addr)]:
    tk.append(g("pop", t, val(x, 36, 100, s, LW, G, 34, 14)))
    tk.append(move(t_copied, t_copied + 0.2, 0, -40, val(x + 14, 76, 72, "copy", P, LW, 24, 13, MID)))
tk.append(g("fade", t_lists - 0.2, txt(16, 130, "large: reference types", 13, LW, "start", weight=600)))
for x, y, w, s, t in [(16, 142, 104, "uint256[]", t_lists), (128, 142, 104, "struct", t_records), (240, 142, 104, "string", t_text),
                      (72, 184, 104, "bytes", t_text + 0.2), (184, 184, 104, "mapping", t_maps)]:
    tk.append(g("pop", t, val(x, y, w, s, P, LW, 34, 14, LW)))
tk.append(g("fade", t_ref, rect(8, 134, 344, 92, "none", 12, MUT, 2, True)))
tk.append(g("fade", t_where, bold(180, 250, "where does it live?", 14, LW)))
for i, (s, x) in enumerate([("storage", 22), ("memory", 133), ("calldata", 244)]):
    tk.append(g("up", t_where + 0.25 * i, val(x, 260, 94, s, LIME, G, 30, 14)))
figs["TwoKinds"] = "\n".join(tk)

# ---------- 5 storage is the filing cabinet ----------
t_saved, t_between, t_state, t_file, t_next, t_cost = (T(5, "saved on the chain", 0.6), T(5, "between calls", 1.8), T(5, "State variables", 3.0),
                                                       T(5, "File something", 5.6), T(5, "next call finds", 6.8), T(5, "costly", 8.4))
fc = [cabinet(92, 100, 176, 128)]
fc.append(g("fade", t_saved, txt(180, 262, "kept on the chain", 13, LIME, weight=600)))
fc.append(g("fade", t_state, txt(180, 120, "state variables", 13, MUT)))
fc.append(g("fade", 0.3, val(16, 22, 100, "call 1", P, LW, 32, 14, LW)) + g("fade", t_between, val(244, 22, 100, "call 2", P, LW, 32, 14, LW)))
for i, s in enumerate(["owner", "total"]):
    fc.append(g("pop", t_state + 0.4 + 0.3 * i, val(108 + 76 * i, 178, 68, s, MID, LW, 22, 13)))
fc.append(move(t_file - 0.2, t_file + 0.3, -114, -106, record(108, 138, 144, "50")))
fc.append(drawn("M66 62 C66 100 70 120 88 140", t_file, LIME) + head(89, 142, "r", t_file, LIME))
fc.append(drawn("M272 150 C292 130 294 100 294 66", t_next, LIME) + head(294, 63, "u", t_next, LIME))
fc.append(g("pop", t_next + 0.5, bold(316, 108, "50 ✓", 16, LIME, code=True)))
fc.append(caption("Writing here is costly.", t_cost, 290, CORAL))
figs["FilingCabinet"] = "\n".join(fc)

# ---------- 6 memory is the whiteboard ----------
t_clean, t_write, t_end, t_gone, t_next = (T(6, "clean whiteboard", 0.8), T(6, "write and erase", 2.6), T(6, "call ends", 4.6),
                                           T(6, "board is gone", 5.4), T(6, "next call", 6.6))
wb = [board(60, 64, 240, 160)]
wb.append(during(t_clean, t_next - 0.3, val(120, 8, 120, "call 1", P, LW, 30, 14, LW)))
wb.append(g("fade", t_next, val(120, 8, 120, "call 2", P, LIME, 30, 14, LIME)))
wb.append(during(t_write, t_gone, txt(180, 108, "total = 0", 20, G, code=True)))
wb.append(during(t_write + 0.7, t_gone, path("M118 102 L242 102", CORAL, 3) + txt(180, 146, "total = 7", 20, G, code=True)))
wb.append(during(t_write + 1.3, t_gone, txt(180, 186, "list: 1, 2", 20, G, code=True)))
wb.append(during(t_end, t_next, bold(180, 262, "call ends: wiped", 15, CORAL)))
wb.append(g("fade", t_next + 0.3, txt(180, 150, "(clean)", 16, MID, code=True)))
wb.append(g("fade", t_next + 0.3, bold(180, 262, "a clean board", 15, LIME)))
figs["Whiteboard"] = "\n".join(wb)

# ---------- 7 calldata is a letter under glass ----------
t_input, t_glass, t_read, t_write, t_after = (T(7, "input that arrived", 0.8), T(7, "behind glass", 3.0), T(7, "read every word", 4.2),
                                              T(7, "cannot write", 5.6), T(7, "not saved", 6.8))
letter = envelope(96, 66, 168, 128) + txt(180, 138, "pay Bob", 17, G, code=True) + txt(180, 166, "amount 5", 17, G, code=True)
sl = [g("fade", 0.2, txt(180, 30, "calldata: the call's input", 14, LW, weight=600))]
sl.append(move(t_input - 0.4, t_input, -250, 0, letter))
sl.append(g("fade", t_glass, glass(96, 66, 168, 128)))
sl.append(tick(40, 130, t_read) + g("fade", t_read, txt(40, 164, "read", 13, LIME, weight=600)))
pencil = rect(296, 120, 46, 14, CORAL, 3) + path("M296 120 L282 127 L296 134 Z", LW, 1.5, LW)
sl.append(g("fade", t_write - 0.2, g("shake", t_write + 0.2, pencil)) + cross(314, 162, t_write + 0.3))
sl.append(g("fade", t_after, bold(180, 226, "not kept after the call", 14, LW)))
sl.append(caption("Read it. Never edit it.", t_after + 0.6, 262, LIME))
figs["SealedLetter"] = "\n".join(sl)

# ---------- 8 walk: the copy ----------
copy_code = snippet("src/Players.sol", "copy")
t_first, t_goes, t_next, t_ten, t_ends, t_wiped, t_says = (T(8, "First the function", 0.8), T(8, "goes from the cabinet", 3.2), T(8, "Next", 5.0),
                                                           T(8, "adds ten", 5.6), T(8, "call ends", 7.0), T(8, "board is wiped", 7.8),
                                                           T(8, "cabinet still says", 9.2))
cw = [code(copy_code, y0=6, lh=20, marks=[(1, t_first, t_next), (2, t_next, t_ends), (3, t_ends, None)])]
cw.append(cabinet(12, 138, 150, 86))
cw.append(record(20, 152, 134, "50"))
cw.append(board(198, 138, 150, 86))
copy_at = move(t_goes, t_goes + 0.3, -186, 0, record(206, 152, 134, "50", "#dfeccd", G))
cw.append(g("out", t_ten + 0.3, copy_at))
cw.append(during(t_ten + 0.3, t_wiped, record(206, 152, 134, "60", "#dfeccd", G)))
cw.append(drawn("M166 181 H192", t_goes, LIME) + head(194, 181, "r", t_goes, LIME))
cw.append(during(t_goes + 0.6, t_wiped, txt(250, 212, "p, a copy", 13, G, weight=600)))
cw.append(during(t_ten, t_wiped, bold(322, 212, "+10", 15, G, code=True)))
cw.append(g("fade", t_wiped + 0.2, txt(273, 190, "wiped", 16, CORAL, weight=600)))
cw.append(g("fade", t_says, rect(16, 148, 142, 44, "none", 9, CORAL, 3)))
cw.append(caption("The ten points are gone.", t_says + 0.3, 270, CORAL))
figs["CopyWalk"] = "\n".join(cw)

# ---------- 9 walk: the storage reference ----------
ref_code = snippet("src/Players.sol", "ref")
t_swap, t_nothing, t_label, t_add, t_after, t_sixty = (T(9, "Swap memory", 0.6), T(9, "nothing is copied", 2.4), T(9, "label stuck", 4.4),
                                                       T(9, "Adding ten", 6.0), T(9, "After the call", 8.2), T(9, "sixty", 9.4))
rw = [code(ref_code, y0=6, lh=20, marks=[(1, t_swap, t_add), (2, t_add, t_after), (3, t_after, None)])]
rw.append(cabinet(88, 138, 184, 108))
rw.append(g("out", t_add + 0.5, record(108, 156, 144, "50")))
rw.append(g("fade", t_add + 0.5, record(108, 156, 144, "60", score_fill=MID)))
tag = val(14, 160, 46, "p", LIME, G, 28, 16) + path("M60 174 H102", LIME, 3) + path("M94 168 L104 174 L94 180", LIME, 3)
rw.append(g("out", t_after + 0.4, g("pop", t_label, tag)))
rw.append(g("fade", t_nothing, txt(316, 172, "no copy", 14, LIME, weight=600)))
rw.append(g("pop", t_add + 0.2, bold(316, 200, "+10", 16, LIME, code=True)))
rw.append(g("fade", t_sixty, rect(104, 152, 152, 44, "none", 9, LIME, 3)))
rw.append(caption("The score is saved: 60.", t_sixty + 0.2, 280))
figs["RefWalk"] = "\n".join(rw)

# ---------- 10 memory to memory shares ----------
alias = snippet("src/Places.sol", "alias")
t_one, t_second, t_nothing, t_both, t_change, t_sees = (T(10, "one memory list", 0.8), T(10, "second name", 2.0), T(10, "nothing is copied", 3.4),
                                                        T(10, "Both names", 4.6), T(10, "Change it", 6.6), T(10, "sees it too", 8.2))
sb = [code(alias, y0=6, lh=20, marks=[(0, t_one, t_second), (1, t_second, t_change), (2, t_change, t_sees), (3, t_sees, None)])]
sb.append(board(60, 130, 240, 84))
sb.append(g("fade", t_one, rect(104, 144, 152, 56, "none", 9, MID, 3)))
sb.append(g("out", t_change + 0.3, g("fade", t_one, val(112, 152, 64, "0", MID, LW, 40, 18))))
sb.append(g("fade", t_change + 0.3, val(112, 152, 64, "7", LIME, G, 40, 18)))
sb.append(g("fade", t_one, val(184, 152, 64, "0", MID, LW, 40, 18)))
sb.append(g("pop", t_one + 0.3, val(70, 244, 44, "a", LW, G, 28, 16) + path("M114 250 L164 206", LW, 3) + path("M151 208 L165 205 L162 219", LW, 3)))
sb.append(g("pop", t_second, val(246, 244, 44, "b", LIME, G, 28, 16) + path("M246 250 L196 206", LIME, 3) + path("M209 208 L195 205 L198 219", LIME, 3)))
sb.append(g("fade", t_nothing, txt(180, 263, "one list", 14, MUT, weight=600)))
sb.append(g("pop", t_change, bold(320, 263, "writes", 13, LIME)))
sb.append(g("pop", t_sees, bold(40, 263, "reads 7", 13, LW)))
sb.append(caption("No copy: they share.", t_sees + 0.4, 292))
figs["SharedBoard"] = "\n".join(sb)

# ---------- 11 saving into a state variable copies ----------
save = snippet("src/Places.sol", "save")
t_assign, t_whole, t_scribble, t_keeps = T(11, "Assign a memory", 0.8), T(11, "copied into the cabinet", 3.6), T(11, "Scribble", 5.8), T(11, "keeps the old value", 7.8)
sv = [code(save, y0=4, lh=18, marks=[(3, t_assign, t_scribble), (4, t_scribble, t_keeps), (5, t_keeps, None)])]
sv.append(board(14, 152, 134, 84, "memory: draft"))
sv.append(cabinet(212, 152, 134, 100, "storage: scores"))
sv.append(g("out", t_scribble + 0.5, g("fade", 0.6, val(49, 176, 64, "5", MID, LW, 36, 18))))
sv.append(g("fade", t_scribble + 0.5, val(49, 176, 64, "9", CORAL, INK, 36, 18)))
sv.append(move(t_whole - 0.2, t_whole + 0.2, -198, 0, val(247, 176, 64, "5", LIME, G, 36, 18)))
sv.append(drawn("M154 194 H204", t_whole, LIME) + head(206, 194, "r", t_whole, LIME))
sv.append(g("fade", t_whole + 0.4, txt(180, 186, "copy", 13, LIME, weight=600)))
sv.append(g("fade", t_keeps, rect(241, 170, 76, 48, "none", 9, LIME, 3)))
sv.append(caption("The cabinet keeps five.", t_keeps + 0.3, 284))
figs["SavedCopy"] = "\n".join(sv)

# ---------- 12 read inputs as calldata ----------
sig = snippet("src/Places.sol", "total")[:2]
t_mem, t_first, t_cd, t_where, t_only, t_skip = (T(12, "Marked memory", 0.6), T(12, "first copied", 2.2), T(12, "Marked calldata", 4.4),
                                                 T(12, "where it already is", 6.0), T(12, "only read", 7.6), T(12, "skips the copy", 9.0))
rp = [code(sig, y0=6, lh=19, marks=[(0, t_cd, None)])]


def small_letter(x, y):
    return envelope(x, y, 66, 46) + bold(x + 33, y + 36, "list", 13, G)


rp.append(g("fade", t_mem, txt(16, 80, "marked memory", 13, CORAL, "start", weight=600)))
rp.append(g("fade", t_mem, small_letter(16, 92)))
rp.append(drawn("M86 115 H122", t_first, CORAL) + head(124, 115, "r", t_first, CORAL))
rp.append(g("fade", t_first + 0.2, rect(130, 92, 84, 46, WHITE, 6, MUT) + bold(172, 120, "copy", 14, G)))
rp.append(drawn("M220 115 H256", t_first + 0.8, CORAL) + head(258, 115, "r", t_first + 0.8, CORAL))
rp.append(g("fade", t_first + 1.0, val(264, 96, 80, "read", P, LW, 38, 14, MID)))
rp.append(g("fade", t_cd, txt(16, 182, "marked calldata", 13, LIME, "start", weight=600)))
rp.append(g("fade", t_cd, small_letter(16, 194)))
rp.append(drawn("M86 217 H256", t_where, LIME) + head(258, 217, "r", t_where, LIME))
rp.append(g("fade", t_where + 0.3, val(264, 198, 80, "read", LIME, G, 38, 14)))
rp.append(g("fade", t_where + 0.3, txt(172, 208, "right where it is", 13, MUT)))
rp.append(g("fade", t_skip, rect(130, 232, 84, 30, "none", 6, LIME, 2, True) + bold(172, 252, "no copy", 14, LIME)))
rp.append(caption("Only reading? Use calldata.", t_only, 290))
figs["ReadInPlace"] = "\n".join(rp)

# ---------- 13 mappings live only in storage ----------
mapref = snippet("src/Places.sol", "mapref")
t_board, t_letter, t_only, t_point = T(13, "on the whiteboard", 1.0), T(13, "arrive in the letter", 2.6), T(13, "only in the cabinet", 4.2), T(13, "point a storage name", 6.4)
mh = [code(mapref, y0=6, lh=19, marks=[(0, t_point, None), (1, t_point, None)])]
mh.append(cabinet(14, 114, 150, 104))
for i in range(8):
    x, y = 24 + (i % 4) * 33, 124 + (i // 4) * 33
    mh.append(g("fade", 0.3 + 0.04 * i, rect(x, y, 30, 29, MID, 4) + bold(x + 15, y + 20, "0", 13, LW, code=True)))
mh.append(g("fade", 0.4, board(184, 138, 76, 58)))
mh.append(g("fade", 0.4, envelope(274, 138, 72, 58) + txt(310, 131, "calldata", 13, MUT, weight=600)))
mh.append(cross(222, 167, t_board))
mh.append(cross(310, 172, t_letter))
mh.append(tick(160, 116, t_only))
m_tag = val(196, 232, 40, "m", LIME, G, 30, 16) + path("M196 247 C150 254 116 240 98 224", LIME, 3) + path("M94 236 L96 222 L110 224", LIME, 3)
mh.append(g("pop", t_point, m_tag))
mh.append(g("fade", t_point + 0.4, txt(246, 252, "a storage name", 13, LIME, "start", weight=600)))
mh.append(caption("Mappings stay in storage.", t_point + 0.8, 286))
figs["MappingHome"] = "\n".join(mh)

# ---------- 14 watch out: no location ----------
bad = pick("fail/no_location.sol", "function addPoints() external {", "Player p = player;", "p.score += 10;", "}")
t_forget, t_stop, t_choose, t_guess = T(14, "Forget the location", 0.6), T(14, "compiler stops", 2.2), T(14, "choose storage", 4.0), T(14, "will not guess", 7.0)
nl = [code(bad, y0=6, lh=20, bad=(1,), marks=[(1, t_forget, None)])]
parts = ['Data location must be "storage",', '"memory" or "calldata" for variable,', 'but none was given.']
assert " ".join(parts) == ERR_NOLOC
err = rect(8, 108, 344, 84, P, 10, CORAL)
err += "".join(bold(180, 133 + 22 * i, s, 13, CORAL, code=True) for i, s in enumerate(parts))
nl.append(g("up", t_stop, err))
for i, s in enumerate(["storage", "memory", "calldata"]):
    nl.append(g("pop", t_choose + 0.5 * i, val(22 + 111 * i, 210, 94, s, LIME, G, 32, 14)))
nl.append(caption("You choose. It never guesses.", t_guess, 272, LW))
figs["NoLocation"] = "\n".join(nl)

# ---------- 15 watch out: calldata is read only ----------
wr = pick("fail/write_calldata.sol", "function bump(uint256[] calldata list)", "external", "pure", "{", "list[0] = 100;", "}")
fix = snippet("src/Places.sol", "editcopy")
t_try, t_not, t_copy = T(15, "Try to change", 0.6), T(15, "does not compile", 2.8), T(15, "Copy it into memory", 4.6)
ro = [code(wr, y0=6, lh=18, bad=(4,), marks=[(4, t_try, None)])]
ro.append(g("up", t_not, rect(8, 134, 344, 36, P, 10, CORAL) + bold(180, 157, ERR_CALLDATA, 13, CORAL, code=True)))
ro.append(g("fade", t_copy - 0.3, txt(16, 196, "need to edit? copy it first", 13, LIME, "start", weight=600)))
ro.append(g("fade", t_copy - 0.3, code(fix, y0=206, lh=20, d0=t_copy, marks=[(0, t_copy + 0.2, t_copy + 1.4), (1, t_copy + 1.4, None)])))
ro.append(tick(330, 191, t_copy + 1.6))
figs["ReadOnlyLetter"] = "\n".join(ro)

# ---------- 16 watch out: the compiler leaves a clue ----------
t_still, t_warn, t_view, t_nothing, t_check = (T(16, "still compiles", 1.2), T(16, "compiler warns", 2.6), T(16, "marked view", 4.0),
                                               T(16, "changes nothing", 5.4), T(16, "check your locations", 8.0))
vc = [code(copy_code, y0=6, lh=20, marks=[(1, t_check, None)])]
vc.append(g("fade", t_still, bold(344, 112, "compiles ✓", 14, LIME, "end")))
wparts = ["Warning: Function state mutability", "can be restricted to view"]
assert " ".join(wparts) == WARN
w = rect(8, 124, 344, 62, P, 10, CORAL) + "".join(bold(180, 149 + 22 * i, s, 13, CORAL, code=True) for i, s in enumerate(wparts))
vc.append(g("up", t_warn, w))
vc.append(g("fade", t_view, rect(8, 200, 344, 36, P, 10, MID) + txt(180, 223, "view: promises not to change state", 13, LW)))
vc.append(g("pop", t_nothing, rect(76, 246, 208, 34, CORAL, 10) + bold(180, 269, "so nothing gets saved", 14, INK)))
figs["ViewClue"] = "\n".join(vc)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
