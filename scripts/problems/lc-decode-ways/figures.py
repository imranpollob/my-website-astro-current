"""Generate the lc-decode-ways short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-decode-ways/figures.py src/components/shorts/figures/lc-decode-ways
Walk timings come from public/shorts/lc-decode-ways/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (all_decodings, decode_bad_pair, letters, num_decodings, plain_calls,  # noqa: E402
                      plain_calls_ones, table_trace, two_trace)

OUT = sys.argv[1]
SLUG = "lc-decode-ways"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

S = "1720217"
N = len(S)
WAYS, GATES = table_trace(S)
assert WAYS == [1, 1, 2, 2, 2, 2, 4, 6] and num_decodings(S) == 6
PAIRS = two_trace(S)
assert PAIRS == [(1, 1), (1, 2), (2, 2), (2, 2), (2, 2), (2, 4), (4, 6)]
CALLS = plain_calls(S)
assert CALLS == [6, 3, 3, 0, 3, 2, 1, 1] and sum(CALLS) == 19
CALLS_45 = plain_calls_ones(45)
assert CALLS_45 == 4_807_526_975 and num_decodings("1" * 45) == 1_836_311_903
assert decode_bad_pair("306") == 1 and num_decodings("306") == 0
assert [letters(c) for c in ["17", "20", "21", "7"]] == ["Q", "T", "U", "G"]
assert [letters(c) for c in ["1", "7", "20", "2", "1", "7"]] == ["A", "G", "T", "B", "A", "G"]
assert [letters(c) for c in ["1", "1", "6"]] == ["A", "A", "F"] and [letters(c) for c in ["1", "16"]] == ["A", "P"]
assert [letters(c) for c in ["11", "6"]] == ["K", "F"]


# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):
    YAML_PATH = "/tmp/claude-1000/problems-lc-decode-ways/draft.yaml"
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`, with an optional badge on it."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    out = (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
           f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')
    if badge is not None:
        mx = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * cx + u * u * x2
        my = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cy + u * u * y2
        out += (f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="9" fill="{color}"/>'
                f'<text x="{mx:.1f}" y="{my + 4.3:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">{badge}</text>')
    return out


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]




def hop_color(size):
    return LW if size == 1 else LIME


# ---------- extra helpers ----------
def swap_rows(x, y, items, fs=14, anchor="start", weight="600", code=True):
    """items: (text, colour, time). Each shows from its time until the next item's time. Empty text shows nothing."""
    parts = []
    for k, (v, col, t) in enumerate(items):
        last = k == len(items) - 1
        if not v:
            continue
        cls = "fade code" if code else "fade"
        el = (f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="{weight}" fill="{col}">{esc(v)}</text>')
        if not last:
            el = g("out", items[k + 1][2] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def hop_below(x1, x2, y, lift, color, badge, w=2.4):
    return hop(x1, y, x2, y, -lift, color, w=w, head=6, badge=badge, u=0.5)


# ---------- the string and the table of counts: one geometry for several figures ----------
X0, PITCH, CWID = 12, 42, 36
DY, WY = 34, 92          # digit row top, count row top


def cx(k):
    return X0 + k * PITCH + CWID / 2


def dcx(i):              # centre of digit i (1-based): between count cells i - 1 and i
    return (cx(i - 1) + cx(i)) / 2


def dcell(i, state="on", cls="", d=None, y=DY):
    return cell(dcx(i) - 15, y, 30, 30, S[i - 1], state, 17, cls, d)


def wcell(k, v, state="on", cls="", d=None):
    return cell(X0 + k * PITCH, WY, CWID, 34, v, state, 17, cls, d)


def digit_row(d=0.1, state="on"):
    return g("fade", d, "".join(dcell(i, state) for i in range(1, N + 1)))


def index_labels(d=0.2):
    return g("fade", d, "".join(txt(cx(k), 84, str(k), 12, MUT, extra=' font-weight="600"') for k in range(N + 1)))


def digit_ring(i, color):
    return ring(dcx(i) - 15, DY, 30, 30, color)


def pair_ring(i, color):
    return ring(dcx(i - 1) - 15, DY, dcx(i) - dcx(i - 1) + 30, 30, color)


def count_arc(src, dst, size):
    """The arc under the count row from cell src to cell dst; a one step arc ends left of centre, a two step one right."""
    x1 = cx(src)
    x2 = cx(dst) + (-9 if size == 1 else 9)
    return hop_below(x1, x2, WY + 36, 26 if size == 1 else 46, LW if size == 1 else LIME, size)


def readout(d=0.3, y=186, h=102):
    return readout_box(d, y, h)


def chip(x, y, w, h, label, state="on", fs=16, cls="", d=None):
    return cell(x, y, w, h, label, state, fs, cls, d)


def chip_row(x0, y, codes, unit, h, gap=4, fs=16, last="hit", cls="", d=None):
    """Chips for codes; a code of two digits is two units wide. The last chip gets the state `last`."""
    out, x = [], x0
    for k, c in enumerate(codes):
        w = len(c) * unit + (len(c) - 1) * gap
        out.append(chip(x, y, w, h, c, last if (last and k == len(codes) - 1) else "on", fs))
        x += w + gap
    body = "".join(out)
    return g(cls, d, body) if cls else body


figs = {}

# ---------- Cover ----------
CPITCH, CCW = 46, 40
CX0 = (360 - (6 * CPITCH + CCW)) / 2


def cover_cells(codes, y, h, state="on", fs=17):
    out, pos = [], 0
    for c in codes:
        w = len(c) * CPITCH - (CPITCH - CCW)
        out.append(cell(CX0 + pos * CPITCH, y, w, h, c, state, fs))
        pos += len(c)
    return "".join(out)


def cover_letters(codes, y):
    out, pos = [], 0
    for c in codes:
        w = len(c) * CPITCH - (CPITCH - CCW)
        out.append(bold(CX0 + pos * CPITCH + w / 2, y, letters(c), 22, LIME, code=True))
        pos += len(c)
    return "".join(out)


DEC_A, DEC_B = ["17", "20", "21", "7"], ["1", "7", "20", "2", "1", "7"]
assert "".join(DEC_A) == S and "".join(DEC_B) == S
cv = [txt(180, 24, "a message of digits", 13, MUT),
      g("up", 0.1, "".join(cell(CX0 + k * CPITCH, 34, CCW, 38, ch, "hit", 20) for k, ch in enumerate(S))),
      g("fade", 0.6, cover_cells(DEC_A, 94, 34) + txt(180, 88, "one way to cut it", 12, MUT)),
      g("pop", 1.0, cover_letters(DEC_A, 160)),
      g("fade", 1.4, cover_cells(DEC_B, 184, 34) + txt(180, 178, "another way", 12, MUT)),
      g("pop", 1.8, cover_letters(DEC_B, 250)),
      bold(180, 284, "6 ways in all", 20, LIME, cls="fade", d=2.3)]
figs["Cover"] = "\n".join(cv)

# ---------- The problem: three ways to read 116 ----------
C = card("Count the ways to read")
q_map, q_str, q_ways, q_end = at(C, "each letter has a number"), at(C, "the string one one six"), at(C, "three ways"), end_of(C)
THREE = all_decodings("116")
assert THREE == [["1", "1", "6"], ["1", "16"], ["11", "6"]]
qs = [g("fade", q_map, "".join(txt(x_, 26, s_, 14, MUT, extra=' font-weight="600" class="code"') for x_, s_ in
                              [(52, "1 = A"), (118, "2 = B"), (184, "3 = C"), (236, "..."), (298, "26 = Z")])),
      g("up", q_str, "".join(cell(40 + 46 * k, 52, 40, 38, ch, "hit", 20) for k, ch in enumerate("116")))]
for r, codes in enumerate(THREE):
    y = 112 + r * 52
    t = q_ways + 0.45 * r
    body = chip_row(40, y, codes, 46, 36, gap=6, fs=20, last=None)
    body += txt(206, y + 25, "→", 18, MUT, extra=' class="code"')
    body += bold(236, y + 26, "".join(letters(c) for c in codes), 24, LIME, anchor="start", code=True)
    qs.append(g("up", t, body))
qs.append(caption("3 ways to read 116", q_ways + 1.7, y=282))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The rules ----------
C = card("Up to a hundred")
rule_t = [at(C, "there are one to a hundred"), at(C, "a code is one to twenty six"), at(C, "zero alone is not a code"), at(C, "if nothing works")]
rules = [("1 to 100 digits", "45 ones: 1,836,311,903 ways"),
         ("a code is 1 to 26", "27 is not a code"),
         ("0 alone is not a code", "10 and 20 work, 30 does not"),
         ("no way to cut it: answer 0", "for example 06, or 30")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    col = CORAL if k in (2, 3) else LW
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, col, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: cut off the last code ----------
C = card("How does every decoding")
lc_dec, lc_cut, lc_left = at(C, "each of its three"), at(C, "cut that last code"), at(C, "what is left")
lc_one, lc_two = at(C, "a code of one digit"), at(C, "or two")
groups = [("last code: one digit", 50, [["1", "1", "6"], ["11", "6"]], "2 ways", "to decode 11", lc_one),
          ("last code: two digits", 170, [["1", "16"]], "1 way", "to decode 1", lc_two)]
assert sorted(w for _, _, rows, *_ in groups for w in rows) == sorted(THREE)
lc = []
for label, y0, rows, big, small, t_head in groups:
    lc.append(txt(24, y0, label, 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_head - 0.2))
    for r, codes in enumerate(rows):
        y = y0 + 12 + r * 44
        t = lc_dec + 0.35 * (r + (0 if y0 < 100 else 2))
        head, lastc = codes[:-1], codes[-1]
        body = chip_row(24, y, head, 30, 32, gap=4, fs=17, last=None) if head else ""
        xh = 24 + sum(len(c) * 30 + (len(c) - 1) * 4 + 4 for c in head)
        wl = len(lastc) * 30 + (len(lastc) - 1) * 4
        last_chip = chip(xh, y, wl, 32, lastc, "hit", 17)
        lc.append(g("up", t, body + g("out", lc_cut, last_chip)))
    mid = y0 + 12 + (len(rows) - 1) * 22 + 16
    lc.append(g("fade", lc_left, bold(190, mid, big, 20, LIME, anchor="start", code=False)
                + txt(190, mid + 20, small, 13, MUT, anchor="start")))
lc.append(caption("The rest is a shorter string.", lc_left + 0.9, y=272))
figs["LastCode"] = "\n".join(lc)

# ---------- Think first: two gates ----------
C = card("When can that last code")
tg_one, tg_zero = at(C, "a last digit can stand alone"), at(C, "unless it is zero")
tg_two, tg_27 = at(C, "a last pair must be"), at(C, "twenty seven shuts")
tg_gate = at(C, "so each cut has a gate")
tg = []
for px, title, ok, bad, t_ok, t_bad in [(10, "the last digit alone", "6", "0", tg_one, tg_zero + 0.6),
                                         (186, "the last two digits", "16", "27", tg_two, tg_27)]:
    tg.append(g("fade", t_ok - 0.1, f'<rect x="{px}" y="14" width="164" height="226" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + bold(px + 82, 42, title, 14, LW, code=False)))
    tg.append(g("up", t_ok, cell(px + 14, 76, 56, 44, ok, "hit", 22) + bold(px + 82, 105, "open", 15, LIME, anchor="start", code=False)))
    tg.append(g("up", t_bad, cell(px + 14, 150, 56, 44, bad, "bad", 22) + bold(px + 82, 179, "shut", 15, CORAL, anchor="start", code=False)))
tg.append(g("fade", tg_gate, txt(92, 222, "not zero", 13, MUT) + txt(268, 222, "10 to 26", 13, MUT)))
tg.append(caption("Two gates, one for each cut.", tg_gate + 0.4, y=272))
figs["TwoGates"] = "\n".join(tg)

# ---------- The obvious way: cut off the last code and ask again ----------
C = card("Cut off the last code")
pr_def, pr_one, pr_two, pr_base = at(C, "let ways of n"), at(C, "if the last digit"), at(C, "if the last two digits"), at(C, "with no digits left")
SW = 36


def sx(i):
    return 54 + (i - 1) * SW


pr = [g("fade", 0.2, "".join(cell(sx(i), 10, 32, 30, S[i - 1], "on", 16) for i in range(1, N + 1)))]
pr.append(g("fade", pr_one, ring(sx(7), 10, 32, 30, LIME)))
pr.append(g("fade", pr_two, ring(sx(6), 10, sx(7) + 32 - sx(6), 30, LW)))
pr.append(g("pop", pr_def, f'<circle cx="180" cy="80" r="20" fill="{LW}"/>' + bold(180, 87, "7", 20, G, code=True)))
for (x, a, size, t) in [(92, 6, 1, pr_one), (268, 5, 2, pr_two)]:
    pr.append(g("fade", t, arrow(180 + (x - 180) * 0.22, 100, x + (180 - x) * 0.12, 120, LW, 2.4, 7)))
    mx, my = (180 + x) / 2 + (x - 180) * 0.12, 108
    pr.append(g("pop", t, f'<circle cx="{mx:.1f}" cy="{my}" r="11" fill="{LW if size == 1 else LIME}"/>'
                + bold(mx, my + 4.5, f"-{size}", 13, G, code=True)))
    pr.append(g("pop", t + 0.15, f'<circle cx="{x}" cy="140" r="19" fill="{LW}"/>' + bold(x, 146, str(a), 18, G, code=True)))
    fan = "".join(f'<line x1="{x}" y1="162" x2="{x + dx}" y2="182" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>' for dx in (-22, 0, 22))
    pr.append(g("fade", t + 0.3, fan))
pr.append(txt(180, 196, "the same question, smaller", 13, MUT, cls="fade", d=pr_two + 0.3))
pr.append(readout_box(0.3, y=204, h=34))
pr.append(swap_text(180, 227, ["", "ways(7) = ways(6)", "ways(7) = ways(6) + ways(5)"], [0.3, pr_one + 0.2, pr_two + 0.2], fs=15))
pr.append(g("up", pr_base, f'<rect x="14" y="244" width="332" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 262, "no digits left: 1 way, the empty message", 13, LW, code=False)
            + bold(180, 280, "ways(0) = 1", 14, LIME, code=True)))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same prefixes are asked again ----------
C = card("The same prefixes")
rp_on, rp_empty, rp_12, rp_three, rp_45 = (at(C, "on our seven digits"), at(C, "the empty prefix"), at(C, "prefixes one and two"),
                                           at(C, "prefix three is never"), at(C, "on forty five ones"))
t_bar = {7: rp_on, 6: rp_on + 0.25, 5: rp_on + 0.5, 4: rp_on + 0.75, 0: rp_empty, 1: rp_12, 2: rp_12 + 0.2, 3: rp_three}
BB, BS = 236, 24
rp = [txt(180, 24, "times each prefix is asked, for 7 digits", 13, MUT, cls="fade", d=0.2)]
for i in range(N + 1):
    t = t_bar[i]
    rp.append(txt(cx(i), BB + 16, str(i), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
    if CALLS[i] == 0:
        rp.append(g("pop", t, bold(cx(i), BB - 10, "✗", 20, CORAL, code=False)))
        rp.append(g("fade", t + 0.2, txt(cx(i), BB - 34, "never", 13, CORAL)))
        continue
    h = CALLS[i] * BS
    col = CORAL if CALLS[i] >= 2 else MUT
    rp.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{X0 + i * PITCH}" y="{BB - h}" width="{CWID}" height="{h}" rx="3" fill="{col}"/>')
    rp.append(bold(cx(i), BB - h - 6, str(CALLS[i]), 14, CORAL if CALLS[i] >= 2 else LW, cls="fade", d=t + 0.3, code=True))
rp.append(swap_text(180, 284, ["19 calls for 6 ways", "45 ones: 4,807,526,975 calls"], [rp_on + 1.0, rp_45], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: fill in each prefix once ----------
C = card("Fill in each prefix")
fo_two, fo_start, fo_fill, fo_shut, fo_pat = (at(C, "reads only two"), at(C, "start with no digits"), at(C, "fill each count once"),
                                              at(C, "a shut gate"), at(C, "this is the dynamic"))
fo = [txt(180, 22, "ways to decode the first k digits", 13, MUT), digit_row(0.1), index_labels(0.2)]
fo += [wcell(k, "", "panel", "fade", 0.3) for k in range(N + 1)]
fo.append(flash(count_arc(6, 7, 1) + count_arc(5, 7, 2), fo_two, fo_start - 0.1))
fo.append(g("pop", fo_start, ring(X0, WY, CWID, 34, LIME)))
fo.append(g("pop", fo_start + 0.1, wcell(0, 1, "on")))
for k in range(N):
    fo.append(g("fade", fo_fill + 0.2 * k, arrow(cx(k) + 12, WY + 17 + 0, cx(k + 1) - 12, WY + 17, LW, 2.2, 5)))
fo.append(g("fade", fo_shut, f'<rect x="14" y="160" width="332" height="34" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(180, 182, "shut gate: add nothing, skip the cell", 14, CORAL, code=False)))
fo.append(g("up", fo_pat, f'<rect x="8" y="226" width="344" height="60" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 250, "Coding Patterns, Part 24", 15, LIME, code=False)
            + bold(180, 272, "dynamic programming: stairs with gates", 13, LW, code=False)))
figs["FillOnce"] = "\n".join(fo)

# ---------- Why it works: every decoding ends one way or the other ----------
C = card("Every decoding ends")
ew_take, ew_g1, ew_g2 = at(C, "take the first six"), at(C, "ends with the code one"), at(C, "the code twenty one")
ew_c1, ew_c2, ew_sum, ew_shut = at(C, "two end with one"), at(C, "two end with twenty one"), at(C, "two plus two"), at(C, "a shut gate adds nothing")
DEC6 = all_decodings("172021")
g1 = [w for w in DEC6 if len(w[-1]) == 1]
g2 = [w for w in DEC6 if len(w[-1]) == 2]
assert len(g1) == len(g2) == 2 and len(DEC6) == 4
assert [w[:-1] for w in g1] == all_decodings("17202") and [w[:-1] for w in g2] == all_decodings("1720")
ew = [g("fade", ew_take, txt(180, 24, "decodings of 172021", 14, MUT, extra=' font-weight="600"'))]
for gy, label, rows, big, small, t_head, t_cnt in [(54, "ends with the code 1", g1, "2 ways", "to decode 17202", ew_g1, ew_c1),
                                                    (146, "ends with the code 21", g2, "2 ways", "to decode 1720", ew_g2, ew_c2)]:
    ew.append(txt(20, gy, label, 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_head))
    for r, codes in enumerate(rows):
        y = gy + 10 + r * 36
        ew.append(g("up", t_head + 0.2 * r, chip_row(20, y, codes, 26, 28, gap=4, fs=15, last="hit")))
    ew.append(g("fade", t_cnt, bold(212, gy + 40, big, 18, LIME, anchor="start", code=False) + txt(212, gy + 58, small, 12, MUT, anchor="start")))
ew.append(g("up", ew_sum, f'<rect x="60" y="232" width="240" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 259, "2 + 2 = 4 ways", 20, LIME, code=True)))
ew.append(g("fade", ew_shut, caption("A shut gate adds nothing.", 0, y=288, color=CORAL, fs=13)))
figs["EndsOneWay"] = "\n".join(ew)


# ---------- The walk ----------
def gate_lines(i):
    """The three readout lines for digit i: (single gate, pair gate, result) as (text, colour)."""
    one_ok, two_ok = GATES[i]
    d, pair = S[i - 1], S[i - 2:i]
    a = (f"{d} alone ✓  add ways({i - 1}) = {WAYS[i - 1]}", LIME) if one_ok else (f"{d} alone ✗  add nothing", CORAL)
    if i == 1:
        b = ("no pair yet", MUT)
    elif two_ok:
        b = (f"{pair} is a code ✓  add ways({i - 2}) = {WAYS[i - 2]}", LIME)
    else:
        b = (f"{pair} is not a code ✗  add nothing", CORAL)
    x = WAYS[i - 1] if one_ok else 0
    y = WAYS[i - 2] if (i > 1 and two_ok) else 0
    assert x + y == WAYS[i]
    c = (f"ways({i}) = {x} + {y} = {WAYS[i]}", LW)
    return a, b, c


def walk_figure(c, first, last, sched):
    """sched[i] = (t_digit, t_one, t_two, t_val)."""
    fg = [txt(180, 22, "ways to decode the first k digits", 13, MUT), digit_row(0.1), index_labels(0.2)]
    for k in range(N + 1):
        if k < first:
            fg.append(wcell(k, WAYS[k], "on", "fade", 0.3))
        else:
            fg.append(wcell(k, "", "panel", "fade", 0.3))
    fg.append(readout(0.3))
    A, B, Cc = [("", LW, 0.3)], [("", LW, 0.3)], [("", LW, 0.3)]
    for i in range(first, last + 1):
        t_d, t_one, t_two, t_val = sched[i]
        nxt = sched[i + 1][0] if i < last else None
        one_ok, two_ok = GATES[i]
        a, b, cc = gate_lines(i)
        A += [("", LW, t_d), (a[0], a[1], t_one)]
        B += [("", LW, t_d), (b[0], b[1], t_two)]
        Cc += [("", LW, t_d), (cc[0], cc[1], t_val)]
        out = None if nxt is None else nxt - 0.05
        fg.append(flash(digit_ring(i, LIME), t_d, out))
        if not one_ok:
            fg.append(flash(digit_ring(i, CORAL), t_one, out))
        else:
            fg.append(flash(count_arc(i - 1, i, 1), t_one, out))
        if i > 1:
            fg.append(flash(pair_ring(i, LW if two_ok else CORAL), t_two, out))
            if two_ok:
                fg.append(flash(count_arc(i - 2, i, 2), t_two, out))
        fg.append(g("pop", t_val, wcell(i, WAYS[i], "hit" if i == N else "on")))
    fg.append(swap_rows(26, 212, A, 14))
    fg.append(swap_rows(26, 238, B, 14))
    fg.append(swap_rows(26, 272, Cc, 17))
    return "\n".join(fg)


C = card("The counts fill in")
s = {}
s[1] = (at(C, "the first digit"), at(C, "it stands alone"), at(C, "it stands alone"), at(C, "alone so one", 2))
s[2] = (at(C, "the second digit"), at(C, "seven alone adds one"), at(C, "seventeen is a code"), at(C, "one more two", 2))
s[3] = (at(C, "the third digit"), at(C, "two alone adds two"), at(C, "seventy two is shut"), at(C, "still two", 1, 1))
s[4] = (at(C, "the fourth digit"), at(C, "zero alone is shut"), at(C, "twenty is a code"), at(C, "still two", 1, 2))
for i in (1, 2, 3):
    assert s[i + 1][0] > s[i][3], (i, s)
for i in range(1, 5):
    assert s[i][0] < s[i][1] <= s[i][2] < s[i][3], (i, s[i])
figs["WalkStart"] = walk_figure(C, 1, 4, s)

C = card("The walk ends at six")
f = {}
f[5] = (at(C, "the fifth digit"), at(C, "two alone adds two"), at(C, "zero two is shut"), at(C, "still two", 1, 1))
f[6] = (at(C, "the sixth digit"), at(C, "one alone adds two"), at(C, "twenty one is a code"), at(C, "that makes four", 2))
f[7] = (at(C, "the seventh digit"), at(C, "seven alone adds four"), at(C, "seventeen adds two"), at(C, "six ways in all"))
for i in (5, 6):
    assert f[i + 1][0] > f[i][3], (i, f)
for i in range(5, 8):
    assert f[i][0] < f[i][1] <= f[i][2] < f[i][3], (i, f[i])
figs["WalkFinish"] = walk_figure(C, 5, 7, f)
WALK_END = f[7][3]

# ---------- Save space: only the last two counts ----------
C = card("Only the last two counts")
tn_read, tn_never = at(C, "each digit reads only"), at(C, "older ones are never")
tn_keep = at(C, "so keep two numbers")
VAL = [at(C, "one and one"), at(C, "one and two"), at(C, "two and two", 0, 1), at(C, "two and two", 0, 2), at(C, "two and two", 0, 3),
       at(C, "two and four"), at(C, "four and six")]
assert all(VAL[k + 1] - VAL[k] > 0.5 for k in range(6)), VAL
TT = [tn_keep + 0.2] + VAL[1:]
tn = [digit_row(0.1), index_labels(0.2)]
a_out = tn_keep - 0.15
for k in range(N + 1):
    cellsvg = wcell(k, WAYS[k], "hit" if k == N else "on")
    if k <= 4:
        cellsvg = g("gone", tn_never, cellsvg)
    tn.append(g("out", a_out, g("fade", 0.2, cellsvg)))
tn.append(g("out", a_out, g("fade", tn_read, count_arc(6, 7, 1) + count_arc(5, 7, 2) + digit_ring(7, LIME))))
for j in range(N + 1):
    first = TT[max(j - 1, 0)]
    last = TT[j + 1] - 0.05 if j + 1 < len(TT) else None
    el = g("fade", first, wcell(j, WAYS[j], "hit" if j == N else "on"))
    tn.append(g("out", last, el) if last is not None else el)
win = f'<rect x="{X0 + 6 * PITCH - 3}" y="{WY - 3}" width="{PITCH + CWID + 6}" height="40" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
tn.append(g("fade", TT[0], walk2(win, [(TT[k], -PITCH, 0) for k in range(1, 7)])))
dr = digit_ring(7, LIME)
tn.append(g("fade", TT[0], walk2(dr, [(TT[k], -PITCH, 0) for k in range(1, 7)])))
BX1, BX2 = 36, 196
for bx, label, vals in [(BX1, "before", [p for p, _ in PAIRS]), (BX2, "latest", [c_ for _, c_ in PAIRS])]:
    tn.append(g("fade", TT[0], f'<rect x="{bx}" y="196" width="128" height="62" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                + txt(bx + 64, 214, label, 13, MUT)))
    tn.append(swap_text(bx + 64, 246, [str(v) for v in vals], VAL, fs=22, fill=LW, final_fill=LIME))
figs["TwoNumbers"] = "\n".join(tn)

# ---------- The code ----------
code_lines = source_lines("num_decodings")
figs["Code"] = code_window(code_lines, y0=8, fs=13, lh=20, hl=(6, 8))

# ---------- The cost ----------
C = card("From billions of calls")
cs_plain, cs_loop, cs_two, cs_100, cs_line = (at(C, "over four billion"), at(C, "forty four steps"), at(C, "just two numbers"),
                                              at(C, "even at a hundred"), at(C, "straight line"))
loop_steps = 44


def bar_w(v):
    return max(3, round(328 * v / CALLS_45))


cs = [txt(180, 26, "work for 45 ones, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{CALLS_45:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the loop", 13, MUT, anchor="start", cls="fade", d=cs_loop - 0.3),
      f'<rect class="grow" style="--d:{cs_loop:.2f}s" x="16" y="154" width="{bar_w(loop_steps)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{loop_steps} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_loop + 0.3),
      txt(28, 196, "and 99 steps for 100 digits", 13, MUT, anchor="start", cls="fade", d=cs_100),
      txt(16, 226, "memory kept", 13, MUT, anchor="start", cls="fade", d=cs_two - 0.3),
      g("pop", cs_two, cell(16, 234, 56, 30, "before", "on", 13) + cell(80, 234, 56, 30, "latest", "hit", 13)),
      txt(150, 254, "just two numbers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_two + 0.3),
      caption("The work grows in a straight line.", cs_line, y=284)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: a pair must be at least ten ----------
C = card("A pair must be")
bp_slip, bp_zero6, bp_306, bp_right, bp_shut = (at(C, "checking only that"), at(C, "zero six passes"), at(C, "on three zero six"),
                                                at(C, "the right answer is zero"), at(C, "thirty is shut"))
PW, PH = 160, 262


def digits306(cx_, y, d, pair_col):
    body = "".join(cell(cx_ - 51 + 36 * k, y, 30, 30, ch, "on", 17) for k, ch in enumerate("306"))
    body += ring(cx_ - 51 + 36, y, 66, 30, pair_col)
    return g("fade", d, body)


bp = []
for px, label, col in [(12, "pair <= 26", CORAL), (188, "10 <= pair <= 26", LIME)]:
    bp.append(f'<rect x="{px}" y="14" width="{PW}" height="{PH}" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>')
    bp.append(bold(px + PW / 2, 42, label, 14, col, code=True, cls="fade", d=0.3))
    bp.append(txt(px + PW / 2, 64, "the string 306", 13, MUT, cls="fade", d=0.3))
lx, rx = 12 + PW / 2, 188 + PW / 2
bp.append(digits306(lx, 80, bp_slip, CORAL))
bp.append(digits306(rx, 80, bp_slip, LIME))
bp.append(g("fade", bp_zero6, bold(lx, 148, "06 passes ✗", 15, CORAL, code=False) + txt(lx, 168, "so 6 is added", 13, MUT)))
bp.append(g("fade", bp_shut, bold(rx, 148, "06 is shut ✓", 15, LIME, code=False) + txt(rx, 168, "and 30 is shut", 13, MUT)))
bp.append(g("pop", bp_306 + 0.3, g("shake", bp_306 + 0.6, bold(lx, 232, "returns 1 ✗", 17, CORAL, code=True))))
bp.append(g("pop", bp_right + 0.2, bold(rx, 232, "returns 0 ✓", 17, LIME, code=True)))
bp.append(g("fade", bp_right + 0.4, txt(rx, 254, "the true answer", 13, MUT)))
figs["BadPair"] = "\n".join(bp)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; walk ends", round(WALK_END, 2))
