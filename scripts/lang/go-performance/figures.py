"""Generate the go-performance short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-performance/figures.py src/components/shorts/figures/go-performance [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs are read from their out.txt. Benchmark, profile, compiler and collector numbers are
read from the saved real runs in measured/ (Go 1.27.5, AMD Ryzen 5 3600). Animation timings come
from the narration's word timings (public/shorts/go-performance/audio/manifest.json). Before the
first narration, pass a draft YAML to get rough placeholder timings.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-performance"
OUT = sys.argv[1]
DRAFT = sys.argv[2] if len(sys.argv) > 2 else None
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YAML_PATH = DRAFT or os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
YAML_LINES = open(YAML_PATH).read().split("\n")
TITLES = [l.split("title:", 1)[1].strip() for l in YAML_LINES if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


if os.path.exists(MAN) and not DRAFT:
    CARDS = json.load(open(MAN))["cards"]
else:
    # placeholder timings, 0.36 s a word, only until the narration exists
    CARDS, in_cards = [], False
    cover = next(l.split("intro:", 1)[1].strip() for l in YAML_LINES if l.startswith("  intro:"))
    CARDS.append({"text": YAML_LINES[0].split("title:", 1)[1].strip() + " " + cover})
    for l in YAML_LINES:
        in_cards = in_cards or l == "cards:"
        if not in_cards:
            continue
        if l.startswith("  - "):
            CARDS.append({"text": ""})
        m = re.match(r"  (?:- |  )(title|text):\s*(.*)", l)
        if m:
            CARDS[-1]["text"] = (CARDS[-1]["text"] + " " + m.group(2)).strip()
    for c_ in CARDS:
        c_["words"] = [[0.3 + 0.36 * i, 0] for i in range(len(c_["text"].split()))]


def body_start(card):
    """Index of the first body word: the narration reads the title before the text."""
    words = [norm(w) for w in CARDS[card - 1]["text"].split()]
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            return len(tw)
    return 0


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration body (the cover is card 1)."""
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(body_start(card), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- the checked programs and the saved runs ----------
def read(*parts):
    return open(os.path.join(HERE, *parts)).read()


def snip(name, tag="", file="main.go"):
    """The lines of run/name/file between `// show [tag]` and the next `// end`, without comments, dedented."""
    lines = read("run", name, file).split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == ("// show " + tag).strip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "// end")
    body = [l for l in lines[start + 1:end] if l.strip() and not l.strip().startswith("//")]
    cut = min(len(l) - len(l.lstrip("\t")) for l in body)
    return [l[cut:] for l in body]


def output(name):
    return [l.rstrip() for l in read("run", name, "out.txt").rstrip("\n").split("\n")]


def bench(file):
    """name -> (ns per op, bytes per op, allocations per op), from a saved -benchmem run."""
    found = re.findall(r"^Benchmark(\w+)-\d+\s+\d+\s+([\d.]+) ns/op\s+(\d+) B/op\s+(\d+) allocs/op", read("measured", file), re.M)
    assert len(found) == 2, file
    return dict((n, (round(float(ns)), int(b), int(a))) for n, ns, b, a in found)


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight=600, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, code=True)


def caption(s, d, y=288, color=LIME, fs=14):
    return txt(180, y, s, fs, color, cls="fade", d=d)


def rect(x, y, w, h, fill=P, stroke=None, rx=10, dash=False, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="6 5"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def arrow(x1, y1, x2, y2, t, color=LW, w=3):
    """A straight line that draws itself, then gets its head."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 10 * math.cos(a), y2 - 10 * math.sin(a)
    px, py = 6 * math.sin(a), -6 * math.cos(a)
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            + f'<path class="fade" style="--d:{t + 0.45:.2f}s" d="M{x2:g} {y2:g} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


KWS = {"func", "return", "for", "range", "var", "type", "struct", "defer", "if", "map", "int", "string"} - {"int", "string"}


def colour_line(s):
    parts = []
    for tok in re.findall(r'"[^"]*"|//.*|[A-Za-z_]\w*|\s+|.', s):
        col = MUT if tok.startswith(('"', "//")) else LIME if tok in KWS else LW
        if parts and (tok.isspace() or col == parts[-1][1]):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code_window(lines, y0=6, lh=19, fs=13, hls=(), d0=0.2, bad=()):
    """lines: source lines with tab indents. hls: (line indexes, time in, time out or None)."""
    assert len(lines) <= 9, lines
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, MID, 12, sw=2),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    top = y0 + 42
    for idxs, t_in, t_out in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, top + a * lh - 13, 332, (b - a + 1) * lh - 1, MID, rx=4)
        out.append(gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip("\t"))
        s = line.strip()
        assert 22 + 16 * ind + 0.6 * fs * len(s) <= 346, line
        spans = f'<tspan fill="{CORAL}">{esc(s)}</tspan>' if i in bad else colour_line(s)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)


def chain(items):
    """items: (line indexes, time). Each highlight leaves when the next arrives."""
    for a, b in zip(items, items[1:]):
        assert b[1] > a[1] + 0.1, (a, b)
    return [(idx, t, items[k + 1][1] - 0.05 if k + 1 < len(items) else None) for k, (idx, t) in enumerate(items)]


def cmd_box(y, lines, t, fs=13):
    """A terminal box with one or two commands."""
    h = 14 + 19 * len(lines)
    body = rect(8, y, 344, h, P, MID, 8, sw=2)
    for i, s in enumerate(lines):
        assert 20 + 0.6 * fs * len(s) <= 348, s
        body += code_txt(18, y + 21 + 19 * i, s, fs, LW, "start")
    return g("fade", t, body)


figs = {}
PUZ, POOL = bench("bench-puzzle.txt"), bench("bench-pool.txt")
GROW, SIZED = PUZ["Grow"], PUZ["Sized"]
assert output("puzzle") == [f"1000 items, {GROW[2]} allocations"] and GROW[2] == 9 and SIZED[2] == 1

# ---------- 1. Cover: measure, find, fix, repeat ----------
el = []
for i, (name, sub, x, y, fill) in enumerate([("measure", "benchmark", 116, 22, LIME), ("find", "profile", 224, 158, LW), ("fix", "allocate less", 8, 158, LW)]):
    el.append(g("pop", 0.3 + 0.6 * i, rect(x, y, 128, 66, fill, rx=16) + txt(x + 64, y + 31, name, 20, G, cls="", weight=700) + txt(x + 64, y + 53, sub, 13, G)))
el.append(arrow(244, 70, 286, 152, 0.8, LIME, 4))
el.append(arrow(220, 192, 140, 192, 1.4, LIME, 4))
el.append(arrow(74, 152, 116, 70, 2.0, LIME, 4))
el.append(g("fade", 2.4, code_txt(180, 140, str(GROW[2]) + " → " + str(SIZED[2]), 28, LIME) + txt(180, 160, "allocations", 13, MUT)))
el.append(caption("Then measure again.", 2.8, y=264, color=MUT))
figs["Cover"] = "\n".join(el)

# ---------- 2. The puzzle ----------
c = 2
sq = snip("puzzle")
t_fn, t_empty, t_one, t_room, t_how = (T(c, "This function"), T(c, "an empty slice"), T(c, "appends one"), T(c, "has no room"), T(c, "How many times"))
el = [code_window(sq, hls=chain([((0,), t_fn), ((1,), t_empty), ((2, 3, 4), t_one)]))]
el.append(g("fade", t_empty, code_txt(14, 210, "out", 14, MUT, anchor="start")))
el.append(gone(t_empty + 0.2, t_one + 0.3, rect(52, 188, 44, 34, "none", MUT, 7, dash=True)))
el.append(g("fade", t_room, code_txt(348, 242, "starts: len 0, cap 0", 13, MUT, anchor="end")))
x = 52
for i, (v, w) in enumerate([("0", 34), ("1", 34), ("4", 34), ("9", 34), ("16", 34), ("…", 24), ("998001", 62)]):
    t = t_one + 0.3 + 0.28 * i
    el.append(g("fade", t, g("move", t, rect(x, 188, w, 34, LW, rx=7) + code_txt(x + w / 2, 210, v, 13, G), ";--dy:-26px")))
    x += w + 4
el.append(g("pop", t_how, rect(44, 252, 272, 38, P, CORAL, 10) + txt(180, 277, "asks for new memory ? times", 16, CORAL)))
figs["ThousandSquares"] = "\n".join(el)

# ---------- 4. Walk: append grows in steps ----------
c = 4
gw = snip("growth")
caps = [int(v) for v in output("growth")[0].split()]
assert caps == [1, 2, 4, 4, 8, 8, 8, 8, 16] and len(gw) == 8 and gw[3].strip() == "rows = append(rows, i)"
t_easy = T(c, "three easy")
ts = [T(c, "The first makes"), T(c, "the next append"), T(c, "Then four"), T(c, "The fourth append"), T(c, "Then eight"),
      t_easy, t_easy + 0.35, t_easy + 0.7, T(c, "and sixteen")]
assert all(b - a >= 0.3 for a, b in zip(ts, ts[1:])), ts
hl = []
for i, t in enumerate(ts):
    if i in (6, 7):
        continue
    nxt = ts[8] if i == 5 else (ts[i + 1] if i < 8 else t + 2)
    hl += [((3,), t), ((4,), t + min(0.55 if i != 5 else 0.8, (nxt - t) * 0.5))]
el = [code_window(gw, lh=16, hls=chain(hl))]
CW, CG, X0 = 19, 2.5, 9.25


def cell_x(i):
    return X0 + i * (CW + CG)


starts = [0] + [i for i in range(1, 9) if caps[i] != caps[i - 1]]
for k, s in enumerate(starts):
    cap = caps[s]
    end = starts[k + 1] if k + 1 < len(starts) else None
    row = "".join(rect(cell_x(i), 206, CW, 28, MID, LW, 4, sw=1) for i in range(cap))
    for v in range(s):  # copied across from the old array
        row += g("fade", ts[s], g("move", ts[s], rect(cell_x(v), 206, CW, 28, LW, rx=4) + code_txt(cell_x(v) + CW / 2, 225, str(v), 13, G), ";--dy:-30px"))
    for v in range(s, end if end is not None else 9):
        t = ts[v] + (0.45 if v == s else 0.1)
        row += g("pop", t, rect(cell_x(v), 206, CW, 28, LIME, rx=4) + code_txt(cell_x(v) + CW / 2, 225, str(v), 13, G))
    row += txt(9, 251, "len and room: cap " + str(cap), 12, MUT, anchor="start")
    el.append(gone(ts[s], ts[end], row) if end is not None else g("fade", ts[s], row))
    if s:  # the old array, thrown away
        old = "".join(rect(cell_x(i), 176, CW, 24, "none", CORAL, 4, sw=1.5) + code_txt(cell_x(i) + CW / 2, 193, str(i), 12, CORAL) for i in range(s))
        old += txt(cell_x(s) + 6, 193, "old array", 12, CORAL, anchor="start")
        nxt = ts[end] - 0.1 if end is not None else ts[s] + 2.0
        el.append(gone(ts[s], min(ts[s] + 1.6, nxt), old))
el.append(rect(8, 260, 344, 36, P, MID, 8, sw=2) + txt(18, 283, "output", 12, MUT, anchor="start"))
for i, t in enumerate(ts):
    changed = i == 0 or caps[i] != caps[i - 1]
    el.append(code_txt(86 + 30 * i, 284, str(caps[i]), 15, CORAL if changed else MUT, "middle", "fade", t + 0.6))
figs["GrowthWalk"] = "\n".join(el).replace("len and room: cap ", "room (cap): ")

# ---------- 5. Measure first ----------
c = 5
bn = snip("puzzle", "bench", "bench_test.go")[:5]
assert bn[0].startswith("func BenchmarkGrow") and bn[-1] == "}"
t_part, t_flag, t_three, t_time, t_bytes, t_times = (T(c, "Part twenty two"), T(c, "Add the memory"), T(c, "three numbers"), T(c, "The time"),
                                                     T(c, "the bytes"), T(c, "how many times"))
el = [code_window(bn, lh=18, hls=chain([((1, 2, 3), t_part)]))]
el.append(cmd_box(138, ["go test -bench . -benchmem"], t_flag))
el.append(g("fade", t_flag + 0.3, txt(342, 159, "inlining off here", 12, MUT, anchor="end")))
for i, (val, unit, meaning, t) in enumerate([(GROW[0], "ns/op", "time", t_time), (GROW[1], "B/op", "bytes", t_bytes), (GROW[2], "allocs/op", "times asked", t_times)]):
    x = 8 + 118 * i
    el.append(g("fade", t_three + 0.2 * i, rect(x, 182, 108, 80, P, MID, 10, sw=2) + code_txt(x + 54, 228, unit, 13, MUT)))
    el.append(g("pop", t, rect(x, 182, 108, 80, LW, rx=10) + code_txt(x + 54, 208, str(val), 20, G) + code_txt(x + 54, 228, unit, 13, G) + txt(x + 54, 250, meaning, 13, G)))
el.append(caption("BenchmarkGrow, one run, Go 1.27.5.", t_times + 0.4, color=MUT, fs=13))
figs["MeasureFirst"] = "\n".join(el)

# ---------- 6. CPU profile ----------
c = 6
flat = {}
for line in read("measured", "cpu-top.txt").split("\n"):
    f = line.split()
    if len(f) >= 6 and f[1].endswith("%"):
        flat[f[5]] = float(f[1].rstrip("%"))
t_why, t_samples, t_ours, t_clear, t_copy, t_gc = (T(c, "not why"), T(c, "samples the running"), T(c, "our own function"), T(c, "Clearing memory"),
                                                  T(c, "copying it"), T(c, "collecting garbage"))
el = [cmd_box(6, ["go test -bench Grow -cpuprofile cpu.out", "go tool pprof -top cpu.out"], t_samples)]
el.append(g("fade", t_samples + 0.4, txt(12, 78, "share of samples inside each function", 12, MUT, anchor="start")))
rows = [("runtime.memclrNoHeapPointers", "memclrNoHeapPointers", "clearing memory", t_clear, CORAL),
        ("runtime.memmove", "memmove", "copying memory", t_copy, CORAL),
        ("example.com/go-performance/run/puzzle.squares", "squares", "our function", t_ours, LIME),
        ("runtime.scanObject", "scanObject", "garbage collector", t_gc, CORAL),
        ("runtime.(*sweepLocked).sweep", "sweep", "garbage collector", t_gc + 0.5, CORAL)]
assert [flat[r[0]] for r in rows] == sorted([flat[r[0]] for r in rows], reverse=True)
for i, (key, name, meaning, t, col) in enumerate(rows):
    y = 88 + 37 * i
    w = flat[key] * 10
    el.append(g("fade", t_samples + 0.5 + 0.1 * i, code_txt(12, y + 14, name, 12, MUT, "start")))
    el.append(g("fade", t, code_txt(12, y + 14, name, 12, LW, "start") + txt(12, y + 29, meaning, 12, col, anchor="start")))
    el.append(g("grow", t, rect(182, y + 4, w, 22, col, rx=4)))
    el.append(code_txt(188 + w, y + 20, "%.0f%%" % flat[key], 13, col, "start", "fade", t + 0.3))
el.append(caption("Picked rows from one run's top list.", t_gc + 0.9, y=291, color=MUT, fs=12))
figs["CpuProfile"] = "\n".join(el)

# ---------- 7. Memory profile ----------
c = 7
listing = []
for line in read("measured", "mem-list.txt").split("\n"):
    m = re.match(r"^\s*(\S+)\s+(\S+)\s+(\d+):(.*)$", line)
    if m and not m.group(4).strip().startswith("//"):
        listing.append((m.group(1), int(m.group(3)), m.group(4)[1:] if m.group(4).startswith(" ") else m.group(4)))
listing = [l for l in listing if l[2].strip()]
hot = next(i for i, l in enumerate(listing) if l[0] != ".")
assert "append" in listing[hot][2] and len(listing) == 7, listing
t_rec, t_ask, t_bytes, t_line, t_know = (T(c, "records where"), T(c, "Ask the profile"), T(c, "prints the bytes"), T(c, "one line"), T(c, "Now you know"))
el = [cmd_box(6, ["go test -bench Grow -memprofile mem.out"], t_rec),
      cmd_box(46, ["go tool pprof -sample_index=alloc_space", "   -list squares mem.out"], t_ask)]
el.append(g("fade", t_ask + 0.4, rect(8, 106, 344, 160, P, MID, 10, sw=2)))
el.append(g("fade", t_line, rect(12, 115 + 21 * hot, 336, 21, MID, CORAL, 4, sw=1.5)))
for i, (b, _, src) in enumerate(listing):
    y = 130 + 21 * i
    ind = len(src) - len(src.lstrip("\t"))
    if b == ".":
        el.append(code_txt(58, y, ".", 13, MUT, "end", "fade", t_bytes))
    else:
        el.append(code_txt(64, y, b, 13, CORAL, "end", "fade", t_bytes + 0.3))
    el.append(f'<text class="fade code" style="--d:{t_ask + 0.5 + 0.07 * i:.2f}s" x="{78 + 16 * ind}" y="{y}" font-size="13" fill="{LW}">{colour_line(src.strip())}</text>')
el.append(caption("Bytes added up over the whole benchmark.", t_know + 0.2, color=MUT, fs=13))
figs["MemoryProfile"] = "\n".join(el)

# ---------- 8. Give the slice its room ----------
c = 8
sz = snip("puzzle", "sized", "bench_test.go")
assert sz[1].strip() == "out := make([]int, 0, n)"
t_tell, t_ask, t_one, t_third, t_fill, t_again = (T(c, "tell make"), T(c, "Ask for length"), T(c, "one allocation"), T(c, "a third"),
                                                  T(c, "just fills"), T(c, "measure again"))
el = [code_window(sz, lh=17, hls=chain([((1,), t_tell), ((2, 3, 4), t_fill)]))]
el.append(g("fade", t_ask, rect(8, 162, 344, 26, P, LW, 6, sw=1.5)))
el.append(g("grow", t_fill, rect(10, 164, 340, 22, LIME, rx=5)))
el.append(g("fade", t_ask + 0.2, txt(180, 180, "one array, room for 1000", 13, LW)))
el.append(g("fade", t_fill + 0.9, rect(96, 165, 168, 20, LIME, rx=4) + txt(180, 180, "one array, filled", 13, G)))
heads = [("allocs", 148, t_one), ("bytes", 232, t_third), ("ns/op", 312, t_again)]
el.append(g("fade", t_one - 0.1, txt(12, 212, "one run", 12, MUT, anchor="start")))
el.append(g("fade", t_one + 0.5, txt(180, 299, "inlining off here", 12, MUT)))
for name, x, t in heads:
    el.append(g("fade", t - 0.1, code_txt(x, 212, name, 12, MUT)))
for r, (label, vals, col, y) in enumerate([("no size", GROW, CORAL, 220), ("size given", SIZED, LIME, 254)]):
    el.append(g("fade", t_one - 0.2, rect(8, y, 344, 30, P, col, 8, sw=1.5) + txt(18, y + 20, label, 13, col, anchor="start")))
    for (name, x, t), v in zip(heads, (vals[2], vals[1], vals[0])):
        el.append(g("pop", t + 0.35 * r, code_txt(x, y + 21, str(v), 15, LW)))
figs["GiveRoom"] = "\n".join(el)

# ---------- 9. Length is not room ----------
c = 9
bad, good = snip("zeros", "bad"), snip("zeros", "good")
o = output("zeros")
assert o == ["[0 0 0 1 2 3]", "[1 2 3]"]
t_single, t_three, t_adds, t_empty, t_zero = (T(c, "a single number"), T(c, "three zeros"), T(c, "Append then"), T(c, "For empty room"), T(c, "length zero"))
el = [code_window(bad + good, lh=18, hls=chain([((0,), t_single), ((1,), t_adds), ((3,), t_empty), ((4,), t_zero + 1.2)]), bad=(0,))]


def six(x, y, i):
    return x + 33 * i


for i in range(3):
    el.append(g("pop", t_three + 0.15 * i, rect(12 + 33 * i, 162, 30, 32, CORAL, rx=6) + code_txt(27 + 33 * i, 184, "0", 16, INK)))
for i in range(3):
    t = t_adds + 0.2 + 0.25 * i
    el.append(g("fade", t, g("move", t, rect(111 + 33 * i, 162, 30, 32, LW, rx=6) + code_txt(126 + 33 * i, 184, str(i + 1), 16, G), ";--dy:-26px")))
el.append(code_txt(348, 183, o[0], 13, CORAL, "end", "fade", t_adds + 1.2))
for i in range(3):
    t = t_zero + 1.4 + 0.25 * i
    el.append(gone(t_zero + 0.2 + 0.15 * i, t + 0.3, rect(12 + 33 * i, 212, 30, 32, "none", LIME, 6, dash=True)))
    el.append(g("fade", t, g("move", t, rect(12 + 33 * i, 212, 30, 32, LIME, rx=6) + code_txt(27 + 33 * i, 234, str(i + 1), 16, G), ";--dy:-18px")))
el.append(code_txt(348, 233, o[1], 13, LIME, "end", "fade", t_zero + 2.2))
el.append(caption("make([]int, 0, 3): empty, with room for 3.", t_zero + 2.6, y=276, fs=13))
figs["ThreeZeros"] = "\n".join(el)

# ---------- 10. Size hints for maps and builders ----------
c = 10
maps = snip("hint", "plain") + snip("hint", "hinted")
bld = snip("hint", "grow")[:2]
assert bld == ["var b strings.Builder", "b.Grow(hint)"]
m0, m1 = [int(v) for v in re.match(r"map: (\d+) then (\d+)", output("hint")[0]).groups()]
b0, b1 = [int(v) for v in re.match(r"builder: (\d+) then (\d+)", output("hint")[1]).groups()]
assert (m0, m1, b0, b1) == (22, 6, 12, 1)
t_grows, t_pass, t_fell, t_six, t_part, t_grow, t_became = (T(c, "also grows"), T(c, "Pass make"), T(c, "allocations fell"), T(c, "to six"),
                                                           T(c, "Part six"), T(c, "Call its"), T(c, "became one"))
el = [code_window(maps, y0=4, lh=18, hls=chain([((0,), t_grows), ((1,), t_pass)]))]


def bar(y, label, n, t, col):
    w = n * 9
    return (g("fade", t, txt(12, y + 13, label, 13, MUT, anchor="start")) + g("grow", t, rect(86, y, w, 17, col, rx=4))
            + code_txt(94 + w, y + 14, str(n), 14, col, "start", "fade", t + 0.4))


el.append(bar(82, "no hint", m0, t_fell, CORAL))
el.append(bar(104, "hint", m1, t_six, LIME))
el.append(g("fade", t_part - 0.2, code_window(bld, y0=130, lh=18, hls=[((1,), t_grow, None)], d0=0)))
el.append(bar(208, "no Grow", b0, t_part + 0.6, CORAL))
el.append(bar(230, "Grow", b1, t_became, LIME))
el.append(g("fade", t_grow + 0.4, txt(348, 222, "hint = 4000", 12, MUT, anchor="end")))
el.append(caption("Allocations to fill 1000 entries or words.", t_became + 0.5, y=276, color=MUT, fs=13))
figs["SizeHints"] = "\n".join(el)

# ---------- 11. Stack and heap ----------
c = 11
t_desk, t_stack, t_ret, t_store, t_gc, t_goes, t_cannot = (T(c, "your desk"), T(c, "The desk is"), T(c, "a function returns"), T(c, "The storeroom is"),
                                                          T(c, "a garbage collector"), T(c, "A value goes"), T(c, "cannot prove"))
el = [g("fade", t_desk, rect(8, 8, 164, 232, P, LIME, 12, sw=2) + txt(90, 32, "stack: your desk", 14, LIME)),
      g("fade", t_desk + 0.5, rect(188, 8, 164, 232, P, LW, 12, sw=2) + txt(270, 32, "heap: storeroom", 14, LW))]
el.append(gone(t_stack + 0.3, t_ret + 0.3, rect(18, 150, 144, 78, MID, rx=8) + code_txt(90, 170, "one call", 12, MUT)
               + rect(36, 180, 48, 38, LW, rx=6) + code_txt(60, 204, "a", 16, G) + rect(96, 180, 48, 38, LW, rx=6) + code_txt(120, 204, "b", 16, G)))
el.append(g("fade", t_ret + 0.8, txt(90, 110, "returned:", 13, LIME) + txt(90, 128, "desk is clear", 13, LIME)))
for i, (x, y) in enumerate([(202, 50), (282, 50), (202, 102)]):
    body = rect(x, y, 56, 40, LW, rx=6)
    if i == 1:
        el.append(gone(t_store + 0.2 * i, t_gc + 1.2, body + txt(x + 28, y + 25, "old", 13, G)))
    else:
        el.append(g("fade", t_store + 0.2 * i, body + txt(x + 28, y + 25, "used", 13, G)))
el.append(g("fade", t_gc, g("move", t_gc, rect(268, 50, 76, 40, CORAL, rx=8) + txt(306, 75, "collector", 13, INK), ";--dy:52px")))
el.append(g("fade", t_goes, g("move", t_goes, rect(236, 162, 68, 42, LIME, rx=8) + code_txt(270, 189, "value", 14, G), ";--dx:-180px")))
el.append(g("fade", t_cannot, txt(270, 219, "may outlive", 12, LW) + txt(270, 233, "its function", 12, LW)))
el.append(caption("Stack memory needs no collector.", t_cannot + 0.8, y=270))
figs["DeskStoreroom"] = "\n".join(el)

# ---------- 12. Escape analysis ----------
c = 12
es = snip("escape")
assert len(es) == 9 and es[1].startswith("func byValue") and es[5].startswith("func byPointer"), es
msg = next(l for l in read("measured", "escape-m.txt").split("\n") if "moved to heap" in l)
msg = re.sub(r"^run/escape/", "", msg)
assert msg.endswith("moved to heap: q") and "moved to heap: p" not in read("measured", "escape-m.txt")
t_build, t_first, t_stays, t_second, t_must, t_moves, t_called = (T(c, "Build with"), T(c, "The first function"), T(c, "stays on the"), T(c, "The second returns"),
                                                                 T(c, "must outlive"), T(c, "moves to the"), T(c, "This is called"))
el = [code_window(es, y0=4, lh=16, hls=chain([((1, 2, 3, 4), t_first), ((5, 6, 7, 8), t_second)]))]
el.append(g("fade", t_build, rect(8, 188, 344, 50, P, MID, 8, sw=2) + code_txt(18, 208, "go build -gcflags=-m", 13, LW, "start")
            + txt(342, 208, "inlining off here", 12, MUT, anchor="end")))
el.append(code_txt(18, 229, msg, 13, CORAL, "start", "fade", t_moves))
el.append(g("pop", t_stays, rect(8, 246, 164, 32, P, LIME, 8) + txt(90, 267, "p stays on the stack", 13, LIME)))
el.append(g("pop", t_moves + 0.3, rect(188, 246, 164, 32, P, CORAL, 8) + txt(270, 267, "q moves to the heap", 13, CORAL)))
el.append(caption("Escape analysis", t_called, y=295))
figs["EscapeReport"] = "\n".join(el)

# ---------- 13. A pool of buffers ----------
c = 13
use = snip("pool", "use")
assert len(use) == 5 and use[0].startswith("b := pool.Get()") and use[-1] == "pool.Put(b)"
new_, pooled = POOL["NewBuffer"], POOL["Pool"]
assert new_[2] == 2 and pooled[2] == 0 and output("pool") == ["pool asks less: true"]
t_keeps, t_door, t_get, t_put, t_fell, t_drop = (T(c, "keeps used ones"), T(c, "like umbrellas"), T(c, "Get borrows"), T(c, "put gives"),
                                                T(c, "allocations per call"), T(c, "may drop items"))
el = [code_window(use, lh=17, hls=chain([((0,), t_get), ((1, 2, 3), t_get + 1.0), ((4,), t_put)]))]
el.append(g("fade", t_keeps, rect(8, 128, 216, 52, P, LIME, 10, sw=2) + txt(18, 159, "sync.Pool", 14, LIME, anchor="start")))
el.append(g("fade", t_keeps, rect(236, 128, 116, 112, P, MID, 10, sw=2) + txt(294, 148, "render call", 13, MUT)))


def buf(x, y):
    return rect(x, y, 96, 34, LW, rx=8) + txt(x + 48, y + 22, "buffer", 13, G)


el.append(gone(t_keeps + 0.3, t_get, buf(112, 137)))
el.append(gone(t_get, t_put, g("move", t_get, buf(246, 176), ";--dx:-134px;--dy:-39px")))
el.append(g("fade", t_put, g("move", t_put, buf(112, 137), ";--dx:134px;--dy:39px")))
el.append(g("fade", t_door + 0.2, txt(14, 198, "empty pool? New makes one", 12, MUT, anchor="start")))
for k, (label, r, col, y) in enumerate([("new each time", new_, CORAL, 210 + 36), ("pooled", pooled, LIME, 210 + 66)]):
    el.append(g("up", t_fell + 0.5 * k, rect(8, y, 344, 26, P, col, 7, sw=1.5) + txt(18, y + 18, label, 13, col, anchor="start")
                + code_txt(342, y + 18, "%d allocs/op  %d B/op" % (r[2], r[1]), 13, LW, "end")))
el.append(g("fade", t_drop, txt(14, 224, "items can vanish anytime", 12, CORAL, anchor="start")))
figs["BufferPool"] = "\n".join(el)

# ---------- 14. Reset what you borrow ----------
c = 14
gr = snip("dirty")
fix = snip("dirty", "fix")
assert output("dirty") == ["hi ann;", "hi ann;hi bob;", "hi bob;"] and fix == ["b.Reset()"] and len(gr) == 6
t_holds, t_forgets, t_first, t_second, t_again, t_call = (T(c, "still hold"), T(c, "forgets to empty"), T(c, "The first call"), T(c, "The second should"),
                                                         T(c, "Ann comes out"), T(c, "Call reset"))
el = [code_window(gr, y0=4, lh=17, hls=chain([((1,), t_forgets), ((3,), t_first), ((1,), t_second), ((3,), t_again)]))]
el.append(g("fade", t_holds, rect(8, 148, 344, 44, P, MID, 10, sw=2) + txt(18, 175, "the buffer", 13, MUT, anchor="start")))
el.append(g("fade", t_first + 0.3, rect(106, 156, 82, 28, LW, rx=6) + code_txt(147, 175, "hi ann;", 14, G)))
el.append(g("pop", t_again, rect(190, 156, 82, 28, CORAL, rx=6) + code_txt(231, 175, "hi bob;", 14, INK)))
el.append(g("fade", t_first, rect(8, 200, 344, 54, P, MID, 10, sw=2) + txt(18, 219, "output", 12, MUT, anchor="start")))
o = output("dirty")
el.append(code_txt(80, 223, o[0], 14, LIME, "start", "fade", t_first + 0.9))
el.append(code_txt(80, 245, o[1], 14, CORAL, "start", "fade", t_again + 0.5))
el.append(g("pop", t_call, rect(8, 262, 344, 32, P, LIME, 8) + txt(20, 283, "fix, right after Get:", 13, LIME, anchor="start") + code_txt(340, 283, fix[0], 15, LW, "end")))
figs["DirtyBuffer"] = "\n".join(el)

# ---------- 15. GOGC ----------
c = 15
cyc = [(int(p), int(n)) for p, n in re.findall(r"GOGC=(\d+)\s*:\s*(\d+)", read("measured", "gc.txt"))]
assert [p for p, _ in cyc] == [50, 100, 200] and cyc[0][1] > cyc[1][1] > cyc[2][1]
t_runs, t_pct, t_def, t_match, t_dbl, t_half, t_cost = (T(c, "runs again"), T(c, "A target percentage"), T(c, "At the default"), T(c, "new memory can"),
                                                       T(c, "Double it"), T(c, "roughly halves"), T(c, "memory costs more"))
el = [g("fade", t_runs, rect(12, 26, 80, 26, LIME, rx=6) + txt(52, 44, "live heap", 13, G)),
      g("fade", t_pct, txt(12, 17, "next collection when the heap reaches:", 12, MUT, anchor="start"))]
el.append(g("fade", t_def, txt(348, 44, "GOGC=100", 13, LW, anchor="end", code=True)))
el.append(g("grow", t_match, rect(94, 26, 80, 26, MID, LIME, 6, sw=2)))
el.append(g("fade", t_match + 0.4, txt(134, 44, "new", 13, LW)))
el.append(g("fade", t_dbl, rect(12, 62, 80, 26, LIME, rx=6) + txt(52, 80, "live heap", 13, G) + txt(348, 80, "GOGC=200", 13, LW, anchor="end", code=True)))
el.append(g("grow", t_dbl + 0.2, rect(94, 62, 160, 26, MID, LIME, 6, sw=2)))
el.append(g("fade", t_dbl + 0.7, txt(174, 80, "twice as much new", 13, LW)))
el.append(g("fade", t_dbl + 0.9, txt(12, 104, "stacks and globals count toward it too", 12, MUT, anchor="start")))
el.append(g("fade", t_half - 0.3, txt(12, 128, "collections for the same work:", 12, MUT, anchor="start")))
for i, (p, n) in enumerate(cyc):
    y = 140 + 36 * i
    t = t_half + 0.4 * i
    w = n * 2.8
    el.append(g("fade", t, code_txt(12, y + 17, "GOGC=%d" % p, 13, LW, "start")) + g("grow", t, rect(100, y + 2, w, 22, CORAL if p == 50 else LIME, rx=4))
              + code_txt(108 + w, y + 19, str(n), 15, LW, "start", "fade", t + 0.4))
el.append(g("fade", t_cost, txt(180, 262, "fewer collections, bigger heap", 14, LIME)))
el.append(caption("One run, 16 MiB kept alive.", t_cost + 0.4, y=288, color=MUT, fs=13))
figs["TargetDial"] = "\n".join(el)

# ---------- 16. GOMEMLIMIT ----------
c = 16
t_limit, t_near, t_often, t_soft, t_pass, t_cont, t_spare = (T(c, "a total memory"), T(c, "As memory nears"), T(c, "more often"), T(c, "The limit is soft"),
                                                            T(c, "can still pass"), T(c, "In a container"), T(c, "five to ten"))


def path(d, t, col):
    return f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'


el = [f'<path d="M20 30 V232 H344" fill="none" stroke="{MUT}" stroke-width="2"/>', txt(28, 24, "memory", 12, MUT, anchor="start"), txt(344, 248, "time", 12, MUT, anchor="end")]
el.append(g("fade", t_limit, f'<path d="M20 92 H344" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="7 5" fill="none"/>' + code_txt(344, 84, "GOMEMLIMIT", 13, CORAL, "end")))
el.append(path("M20 196 L76 134 L78 196 L134 134 L136 196", 0.4, LIME))
el.append(path("M136 196 L160 100 L162 176 L182 96 L184 164 L200 96 L202 152 L214 96 L216 146 L228 96", t_near, LW))
el.append(path("M228 96 L230 140 L262 62 L292 70", t_pass, CORAL))
el.append(g("fade", t_often, txt(182, 214, "collects more often", 13, LW)))
el.append(g("pop", t_pass + 0.7, txt(262, 50, "past it: allowed", 13, CORAL)))
el.append(g("up", t_cont, rect(8, 256, 344, 36, P, LIME, 10) + txt(180, 279, "container: keep 5 to 10% spare", 14, LIME)))
el.append(g("fade", t_soft, txt(28, 214, "sketch", 12, MUT, anchor="start")))
figs["SoftCeiling"] = "\n".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
