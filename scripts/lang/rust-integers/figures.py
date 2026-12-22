"""Generate the rust-integers short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-integers/figures.py src/components/shorts/figures/rust-integers
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). The release-build results, which check.py (dev profile only)
cannot see, are run and asserted here. Animation timings come from the narration's word timings in
public/shorts/rust-integers/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-integers"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]
fake = [1.0]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        fake[0] += 0.7
        return fake[0] % 9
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


# ---------- snippets ----------
def snippet(path, tag="card"):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = [l for l in lines[a + 1:b] if not l.endswith("// not shown")]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def output(name):
    return open(os.path.join(HERE, "examples", name + ".out")).read().rstrip("\n").split("\n")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def cell(x, y, w, h, v, fill=LW, ink=G, fs=14, stroke=None):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, v, fs, ink, code=True, weight=600)


def cap(text, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, text, fs, color, weight=600))


def arrow(d_path, head, d, color=LW, w=2.5, dash=False):
    """head: (x, y, direction) where direction is one of r l u d."""
    x, y, way = head
    pts = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
               d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    head_el = g("fade", d + 0.45, f'<path d="{pts}" {a}/>')
    if dash:
        return g("fade", d, f'<path d="{d_path}" {a} stroke-dasharray="6 5"/>') + head_el
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" {a}/>' + head_el


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//.*$|\w+|\s+|.')
KEYS = ("fn", "let", "mut", "for", "in", "match", "as", "true", "false")


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] == '"' or tok.startswith("//") or tok.startswith("#"):
            col = MUT
        elif tok in KEYS:
            col = LIME
        else:
            col = LW
        if parts and tok.isspace():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code(lines, y0=6, lh=19, fs=13, d0=0.15, marks=(), bad=(), dots=False, late=(), swap=()):
    """A code window. marks: (line index, t_in, t_out or None, colour) highlight bars.
    bad: (line index, time) turns a line coral from that time. late: (line index, time) shows a line late.
    swap: (line index, time, new line) replaces a line with another one, in coral, from that time."""
    top = 30 if dots else 10
    h = top + len(lines) * lh + 8
    out = [rect(8, y0, 344, h, P, 12, MID)]
    if dots:
        out.append(f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>')
    base = y0 + top + 13
    for i, t_in, t_out, col in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 14, 332, lh, col, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    badmap, latemap = dict(bad), dict(late)
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip())
        x, y = 22 + ind * 5, base + i * lh
        if not line.strip():
            continue
        assert x + len(line.lstrip()) * fs * 0.6 <= 348, line
        t = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{LW}">{colour_line(line.lstrip())}</text>'
        if i in badmap:
            red = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{CORAL}">{colour_line(line.lstrip(), True)}</text>'
            t = g("out", badmap[i], t) + g("fade", badmap[i], red)
        for j, at, new in swap:
            if j == i:
                red = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{CORAL}">{colour_line(new, True)}</text>'
                t = g("out", at, t) + g("fade", at + 0.35, red)
        out.append(g("fade", latemap.get(i, d0 + 0.08 * i), t))
    return "\n".join(out)


def error_box(y, lines, d, h=None, shake=True):
    h = h or 18 * len(lines) + 16
    body = rect(8, y, 344, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(20, y + 22 + 18 * i, s, 13, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body) if shake else body)


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, label, 12, MUT, "start")


def panel(x, y, w, h, stroke=MID, rx=10):
    return rect(x, y, w, h, P, rx, stroke)


def panic_line(name):
    return open(os.path.join(HERE, "examples", name + ".stderr")).read().strip()


def release(name, checks):
    """Run an example in release, with overflow checks on or off (off is Cargo's default)."""
    env = dict(os.environ, CARGO_TARGET_DIR=f"/tmp/claude-1000/lang-target/{SLUG}",
               CARGO_PROFILE_RELEASE_OVERFLOW_CHECKS="true" if checks else "false")
    p = subprocess.run(["cargo", "run", "-q", "--release", "--example", name], cwd=HERE, env=env,
                       capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr


# what the release builds really do (check.py only runs the dev profile)
rc, wrapped, _ = release("hook", False)
assert rc == 0 and wrapped == "4294967295", (rc, wrapped)
rc, _, err = release("hook", True)
assert rc != 0 and panic_line("hook") in err
rc, _, err = release("zero", False)
assert rc != 0 and panic_line("zero") in err

PANIC = panic_line("hook")


def pt(v, r, cx, cy):
    a = v / 256 * 2 * math.pi
    return cx + r * math.sin(a), cy - r * math.cos(a)


def dial(cx, cy, r):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{P}" stroke="{MID}" stroke-width="10"/>'
    for v in range(0, 256, 16):
        x1, y1 = pt(v, r - 5, cx, cy)
        x2, y2 = pt(v, r + 5, cx, cy)
        s += f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{MUT}" stroke-width="1.5"/>'
    for v, lab, dx, dy, anc in ((0, "0", 14, -8, "start"), (64, "64", 12, 4, "start"),
                                (128, "128", 0, 24, "middle"), (192, "192", -12, 4, "end"),
                                (255, "255", -14, -8, "end")):
        x, y = pt(v, r, cx, cy)
        s += txt(x + dx, y + dy, lab, 13, LW, anc, code=True)
    return s


def hand(v, cx, cy, r, color):
    x, y = pt(v, r - 12, cx, cy)
    return (f'<path d="M{cx} {cy} L{x:.1f} {y:.1f}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}"/><circle cx="{cx}" cy="{cy}" r="6" fill="{color}"/>')


def arc(v0, v1, cx, cy, r, color, d, w=7):
    x0, y0 = pt(v0, r, cx, cy)
    x1, y1 = pt(v1, r, cx, cy)
    large = 1 if (v1 - v0) > 128 else 0
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def chip(x, y, w, h, s, color=LIME, fs=14, fill=P, ink=None):
    return rect(x, y, w, h, fill, 8, color) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink or color, code=True, weight=600)


figs = {}

# ---------- cover: the byte goes round ----------
CX, CY = 180, 118
figs["Cover"] = "\n".join([
    g("fade", 0.1, dial(CX, CY, 86)),
    arc(200, 255.9, CX, CY, 86, CORAL, 0.6),
    arc(0, 44, CX, CY, 86, LIME, 1.15),
    g("fade", 1.6, hand(44, CX, CY, 86, LIME)),
    g("pop", 1.9, rect(116, 240, 128, 34, P, 10, LIME) + txt(180, 263, "200+100 → 44", 14, LIME, code=True, weight=600)),
    g("fade", 2.1, txt(180, 292, "a byte has no room for 300", 13, MUT)),
])

# ---------- card 2: the hook ----------
src = snippet("examples/hook.rs") + [""] + snippet("examples/hook.rs", "call")
t_zero, t_neg, t_fn, t_print, t_ask = T(2, "A balance is zero"), T(2, "no negative numbers"), T(2, "A function takes"), T(2, "Then the program"), T(2, "What do you")
figs["EmptyHook"] = "\n".join([
    code(src, lh=20, marks=[(0, t_neg, t_fn, MID), (1, t_fn, t_print, MID), (4, t_print, None, MID)]),
    g("up", t_zero, panel(14, 140, 108, 72) + txt(68, 161, "balance", 13, MUT, code=True) + txt(68, 196, "0", 28, LW, code=True, weight=600)),
    g("pop", t_neg, txt(68, 234, "u32: never below 0", 12, LIME)),
    arrow("M128 176 H228", (230, 176, "r"), t_fn, CORAL, 3),
    g("pop", t_fn + 0.3, txt(178, 166, "- 1", 17, CORAL, code=True, weight=600)),
    g("up", t_print, panel(236, 140, 108, 72) + txt(290, 161, "prints", 13, MUT)),
    g("pop", t_ask, txt(290, 199, "?", 32, CORAL, weight=600)),
    g("fade", t_ask + 0.4, txt(180, 278, "What do you think appears?", 16, LW, weight=600)),
])

# ---------- card 4: fixed sizes ----------
out = output("sizes")
t_part, t_num, t_byte, t_sign, t_meter = T(4, "Part two"), T(4, "The number in"), T(4, "A byte without"), T(4, "A byte with a"), T(4, "Think of a meter")
rows = [("u8", 8, out[0], t_byte), ("i8", 8, out[1], t_sign), ("u32", 32, out[2], t_meter), ("u64", 64, out[3], t_meter + 0.7)]
parts = [g("fade", 0.3, txt(14, 18, "type", 12, MUT, "start") + txt(346, 18, "smallest to largest", 12, MUT, "end"))]
for k, (name, bits, rng, at) in enumerate(rows):
    y = 30 + k * 66
    lo, hi = rng.split()
    w = bits * 4.4
    parts.append(g("up", 0.4 + 0.2 * k, chip(12, y, 52, 30, name, LW, 15)))
    parts.append(g("grow", t_num + 0.4 + 0.2 * k, rect(74, y + 4, w, 22, LIME if name == "u8" else MID, 4)))
    parts.append(g("fade", t_num + 0.7 + 0.2 * k, txt(74 + w + 8 if bits < 40 else 74 + w / 2, y + 20, f"{bits} bits", 12, MUT if bits < 40 else LW, "start" if bits < 40 else "middle")))
    parts.append(g("pop", at + 0.2, txt(74, y + 46, f"{lo} to {hi}", 14, LIME if k < 2 else LW, "start", code=True, weight=600)))
parts.append(during(t_byte, t_meter, rect(8, 26, 344, 58, "none", 10, LIME)))
parts.append(during(t_sign, t_meter, rect(8, 92, 344, 58, "none", 10, LIME)))
figs["FixedSizes"] = "\n".join(parts)

# ---------- card 5: two builds, two answers ----------
t_dbg, t_sub, t_msg, t_rel, t_skip, t_land, t_bill = T(5, "A normal cargo"), T(5, "At the subtraction"), T(5, "with the message"), T(5, "A release build"), T(5, "skips that check"), T(5, "Going below zero"), T(5, "over four billion")
ms1, ms2 = "attempt to subtract", "with overflow"
assert PANIC == ms1 + " " + ms2
figs["TwoBuilds"] = "\n".join([
    g("fade", 0.2, rect(92, 8, 176, 34, P, 8, MID) + txt(180, 30, "0 - 1  (u32)", 15, LW, code=True, weight=600)),
    g("up", t_dbg, panel(8, 56, 344, 92) + txt(20, 78, "$ cargo run", 14, MUT, "start", code=True) + txt(340, 78, "debug build", 12, MUT, "end")),
    g("pop", t_sub + 0.3, txt(20, 106, "panicked:", 14, CORAL, "start", code=True, weight=600)),
    g("fade", t_msg, g("shake", t_msg, txt(20, 126, ms1, 14, CORAL, "start", code=True) + txt(20, 143, ms2, 14, CORAL, "start", code=True))),
    g("up", t_rel, panel(8, 158, 344, 92) + txt(20, 180, "$ cargo run --release", 14, MUT, "start", code=True)),
    g("pop", t_skip, txt(20, 207, "no overflow check", 13, LW, "start")),
    g("pop", t_land, txt(20, 238, wrapped, 22, LIME, "start", code=True, weight=600)),
    g("fade", t_land + 0.5, txt(340, 237, "u32's largest", 12, MUT, "end")),
    g("pop", t_bill, txt(180, 282, "empty balance: 4 billion!", 16, CORAL, weight=600)),
])

# ---------- card 6: the range is a circle ----------
assert output("circle") == ["0", "44"]
t_dial, t_step, t_iszero, t_add, t_hand, t_keep, t_stop, t_wrap = T(6, "Picture the numbers"), T(6, "One step past"), T(6, "is zero"), T(6, "So add one"), T(6, "The hand passes"), T(6, "keeps going"), T(6, "stops at forty"), T(6, "That is called")
CX, CY, R = 180, 140, 96
top = t_hand + 0.35
steps = [(255, t_step + 0.6, t_iszero), (0, t_iszero, t_add + 0.3), (200, t_add + 0.3, t_hand), (228, t_hand, top),
         (255, top, max(t_keep, top + 0.4)), (14, max(t_keep, top + 0.4), t_stop), (44, t_stop, None)]
parts = [g("fade", t_dial, dial(CX, CY, R))]
parts.append(arc(200, 255.9, CX, CY, R, CORAL, t_hand))
parts.append(arc(0, 44, CX, CY, R, LIME, max(t_keep, top + 0.4)))
for v, a, b in steps:
    body = hand(v, CX, CY, R, LIME) + rect(CX - 34, CY + 24, 68, 32, G, 8, MID) + txt(CX, CY + 46, str(v), 18, LW, code=True, weight=600)
    parts.append(during(a, b, body) if b is not None else g("fade", a, body))
parts.append(during(t_add, t_wrap, txt(CX, CY + 80, "200 + 100", 15, LW, code=True, weight=600)))
parts.append(g("pop", t_wrap, txt(CX, CY + 80, "wrapping", 16, LIME, weight=600)))
parts.append(g("fade", t_stop + 0.3, txt(180, 288, "200 + 100 = 300, and 300 - 256 = 44", 13, MUT)))
figs["ByteCircle"] = "\n".join(parts)

# ---------- card 7: one setting decides ----------
lines = open(os.path.join(HERE, "Cargo.toml")).read().split("\n")
a = lines.index("# [card]")
b = lines.index("# [end]")
toml = lines[a + 1:b]
assert toml == ["[profile.release]", "overflow-checks = true"]
t_def, t_name, t_dev, t_off, t_switch, t_too = T(7, "These are only"), T(7, "a setting called"), T(7, "on for development"), T(7, "off for release"), T(7, "Switch it on"), T(7, "panics too")


def switch(y, label, on):
    s = panel(8, y, 344, 46) + txt(20, y + 29, label, 14, LW, "start", code=True)
    s += rect(246, y + 10, 52, 26, LIME if on else MID, 13)
    s += f'<circle cx="{285 if on else 259}" cy="{y + 23}" r="10" fill="{G if on else MUT}"/>'
    s += txt(340, y + 29, "on" if on else "off", 14, LIME if on else CORAL, "end", weight=600)
    return s


turned = rect(246, 160, 52, 26, LIME, 13) + g("knob", t_switch + 0.3, f'<circle cx="285" cy="173" r="10" fill="{G}"/>') + rect(312, 160, 34, 26, P, 0) + txt(340, 179, "on", 14, LIME, "end", weight=600)
figs["OverflowSetting"] = "\n".join([
    g("fade", t_name, panel(8, 6, 344, 72) + txt(20, 26, "Cargo.toml", 12, MUT, "start") + txt(20, 48, toml[0], 14, LW, "start", code=True) + txt(20, 68, toml[1], 14, LIME, "start", code=True, weight=600)),
    during(t_def, t_switch, txt(180, 98, "overflow checks, by default", 13, MUT)),
    g("fade", t_switch + 0.35, txt(180, 98, "with that setting in the file", 13, LIME)),
    g("up", t_dev, switch(104, "dev", True)),
    g("up", t_off, switch(150, "release", False)),
    g("fade", t_switch + 0.3, turned),
    g("fade", t_off + 0.3, txt(180, 222, "release run of the hook prints", 13, MUT)),
    g("out", t_too, g("pop", t_off + 0.6, chip(70, 234, 220, 36, wrapped, MUT, 17))),
    g("pop", t_too + 0.3, g("shake", t_too + 0.3, rect(8, 234, 344, 36, P, 8, CORAL) + txt(180, 257, "panic: " + PANIC, 12.5, CORAL, code=True, weight=600))),
])

# ---------- card 8: checked ----------
src = snippet("examples/checked.rs")
o = output("checked")
assert o == ["Some(255)", "None"]
t_dont, t_opt, t_fits, t_some, t_over, t_none = T(8, "Say what you"), T(8, "returns an Option"), T(8, "plus fifty five"), T(8, "you get Some"), T(8, "plus one hundred"), T(8, "you get None")
BX, K = 40, 0.82
wall = BX + 255 * K
figs["CheckedAdd"] = "\n".join([
    code(src, lh=19, marks=[(1, t_fits, t_over, MID), (3, t_some, t_over, MID), (2, t_over, t_none, MID), (4, t_none, None, MID)]),
    g("fade", t_opt, f'<path d="M{wall} 134 V232" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>' + txt(wall, 130, "max 255", 12, CORAL)),
    g("fade", t_fits - 0.2, rect(BX, 140, 200 * K, 24, MID, 4) + txt(BX + 100 * K, 157, "200", 13, LW, code=True)),
    g("grow", t_fits, rect(BX + 200 * K, 140, 55 * K, 24, LIME, 4) + txt(BX + 227 * K, 157, "+55", 12, G, code=True, weight=600)),
    g("fade", t_over - 0.2, rect(BX, 196, 200 * K, 24, MID, 4) + txt(BX + 100 * K, 213, "200", 13, LW, code=True)),
    g("grow", t_over, rect(BX + 200 * K, 196, 100 * K, 24, CORAL, 4) + txt(BX + 250 * K, 213, "+100", 12, INK, code=True, weight=600)),
    g("pop", t_some, txt(180, 186, "✓ " + o[0], 15, LIME, code=True, weight=600)),
    g("pop", t_none, txt(180, 243, "✗ " + o[1], 15, CORAL, code=True, weight=600)),
    g("fade", t_none + 0.5, out_panel(8, 250, 344, 46)),
    g("pop", t_none + 0.8, txt(200, 280, "Some(255)  then  None", 14, LIME, code=True, weight=600)),
])

# ---------- card 9: saturating, wrapping, overflowing ----------
src = snippet("examples/edges.rs")
a_, b_, c_ = "255", "44", "(44, true)"
assert output("edges")[0] == f"{a_} {b_} {c_}"
t_sat, t_stops, t_here, t_wrap, t_44, t_ovf, t_flag, t_past = T(9, "A saturating add"), T(9, "stops at the maximum"), T(9, "Here it gives"), T(9, "A wrapping add"), T(9, "gives forty four"), T(9, "An overflowing add"), T(9, "a true flag"), T(9, "went past")


def lane(y, label, color):
    return panel(8, y, 344, 44) + txt(18, y + 27, label, 13, color, "start", weight=600) + rect(112, y + 19, 130, 8, MID, 4)


figs["EdgeChoices"] = "\n".join([
    code(src, lh=19, marks=[(1, t_sat, t_wrap, MID), (2, t_wrap, t_ovf, MID), (3, t_ovf, None, MID)]),
    g("up", t_sat, lane(146, "saturating", LIME)),
    g("grow", t_stops, rect(112, 165, 130, 8, LIME, 4)),
    g("fade", t_stops + 0.8, rect(242, 156, 6, 26, CORAL, 2)),
    g("pop", t_here + 0.4, chip(256, 152, 90, 32, a_, LIME, 15)),
    g("up", t_wrap, lane(194, "wrapping", LW)),
    g("fade", t_wrap + 0.3, g("move", t_wrap + 0.4, rect(128, 208, 14, 26, LW, 3), ";--dx:100px;--dy:0px")),
    g("pop", t_44, chip(256, 200, 90, 32, b_, LW, 15)),
    g("up", t_ovf, lane(242, "overflowing", LIME) + rect(128, 256, 14, 26, LW, 3)),
    during(t_ovf + 0.9, t_flag, chip(256, 248, 90, 32, b_, LW, 15)),
    g("pop", t_flag, chip(256, 248, 90, 32, c_, CORAL, 12.5)),
    g("fade", t_past, txt(188, 256, "went past", 12, CORAL, weight=600)),
])

# ---------- card 10: the walk ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["not enough", "20"]
w0, w30, wsub, wbal, w80, wbelow, wnone, wprint, wstill = (T(10, "The balance starts"), T(10, "First take thirty"), T(10, "Checked subtraction"), T(10, "so the balance becomes"),
                                                           T(10, "Next take eighty"), T(10, "That would go"), T(10, "answer is None"), T(10, "We print"), T(10, "the balance is still"))
marks = [(0, w0, w30, MID), (1, w30, wsub, MID), (2, wsub, wsub + 0.9, MID), (3, wsub + 0.9, w80, MID),
         (1, w80, wbelow, MID), (2, wbelow, wnone, MID), (4, wnone, wstill, MID), (7, wstill, None, MID)]
parts = [code(src, lh=18, y0=4, marks=marks)]
parts.append(g("fade", w0, panel(8, 190, 108, 60) + txt(62, 209, "balance", 13, MUT, code=True)))
parts.append(during(w0 + 0.2, wbal + 0.2, txt(62, 238, "50", 26, LW, code=True, weight=600)))
parts.append(g("pop", wbal + 0.4, txt(62, 238, "20", 26, LIME, code=True, weight=600)))
parts.append(during(w30, w80, txt(180, 209, "amount", 13, MUT, code=True) + txt(180, 238, "30", 26, LW, code=True, weight=600)))
parts.append(g("pop", w80, txt(180, 209, "amount", 13, MUT, code=True) + txt(180, 238, "80", 26, CORAL, code=True, weight=600)))
parts.append(during(wsub + 0.5, w80, txt(293, 209, "result", 13, MUT) + chip(242, 216, 104, 32, "Some(20)", LIME)))
parts.append(g("pop", wnone, g("shake", wnone, txt(293, 209, "result", 13, MUT) + chip(242, 216, 104, 32, "None", CORAL))))
parts.append(g("fade", wprint - 0.3, out_panel(8, 254, 344, 44)))
parts.append(g("pop", wprint + 0.2, txt(92, 273, "not enough", 14, CORAL, "start", code=True, weight=600)))
parts.append(g("pop", wstill + 0.5, txt(92, 291, "20", 14, LIME, "start", code=True, weight=600)))
figs["WalkWithdraw"] = "\n".join(parts)

# ---------- card 11: as cuts bits ----------
src = snippet("examples/cast.rs")
assert output("cast") == ["44", "255"]
bits = format(300, "09b")
assert int(bits[1:], 2) == 44
t_word, t_never, t_nine, t_keeps, t_top, t_44, t_neg, t_255 = T(11, "The word as"), T(11, "never complains"), T(11, "needs nine bits"), T(11, "keeps only eight"), T(11, "top bit is"), T(11, "you get forty"), T(11, "And minus one"), T(11, "becomes two hundred")
bx = lambda i: 36 + i * 32
parts = [code(src, lh=19, marks=[(0, t_nine, t_neg, MID), (2, t_top, t_neg, MID), (1, t_neg, None, MID), (3, t_255, None, MID)])]
parts.append(g("fade", t_nine, txt(36, 116, "300 as bits", 13, MUT, "start")))
for i, v in enumerate(bits[1:], 1):
    parts.append(g("pop", t_nine + 0.07 * i, cell(bx(i), 124, 29, 34, v, LW)))
parts.append(g("out", t_top + 0.2, g("pop", t_nine, cell(bx(0), 124, 29, 34, bits[0], CORAL, INK))))
parts.append(g("fade", t_top + 0.2, g("move", t_top + 0.2, cell(bx(0), 170, 29, 34, bits[0], CORAL, INK), ";--dx:0px;--dy:-46px")))
parts.append(g("fade", t_top + 0.6, txt(bx(0) + 14, 220, "cut", 13, CORAL, weight=600)))
parts.append(g("fade", t_keeps, rect(bx(1) - 3, 121, 8 * 32 + 3, 40, "none", 7, LIME, 3) + txt(bx(5) - 2, 180, "a byte: 8 bits", 13, LIME)))
parts.append(g("pop", t_44, chip(150, 190, 118, 34, "u8: 44", LIME, 16)))
parts.append(g("fade", t_neg, txt(36, 242, "-1 as bits: all ones", 13, MUT, "start")))
for i in range(1, 9):
    parts.append(g("pop", t_neg + 0.3 + 0.05 * i, cell(bx(i), 250, 29, 32, "1", LW)))
parts.append(g("pop", t_255, chip(36 - 28, 250, 56, 32, "255", CORAL, 15)))
figs["CutBits"] = "\n".join(parts)

# ---------- card 12: try_from ----------
src = snippet("examples/convert.rs")
o = output("convert")
assert o == ["Ok(40)", "Err(TryFromIntError(PosOverflow))"]
t_try, t_res, t_40, t_ok, t_300, t_err, t_decide, t_into = T(12, "Try from is"), T(12, "returns a Result"), T(12, "Forty fits"), T(12, "you get Ok"), T(12, "Three hundred does"), T(12, "you get Err"), T(12, "you decide"), T(12, "The method try")
byte = lambda y: rect(196, y, 110, 36, "none", 8, MUT, 1.5, True) + txt(251, y + 23, "u8 slot", 13, MUT)
figs["TryFromSlot"] = "\n".join([
    code(src, lh=19, marks=[(0, t_40, t_300, MID), (2, t_ok, t_300, MID), (1, t_300, t_into, MID), (3, t_err, t_into, MID)]),
    g("fade", t_res, byte(108)),
    g("fade", t_40, g("move", t_40 + 0.3, chip(201, 111, 100, 30, "40", LIME, 16, LIME, G), ";--dx:-170px;--dy:0px")),
    g("pop", t_ok, chip(8, 150, 344, 32, o[0], LIME, 14)),
    g("fade", t_300 - 0.2, byte(192)),
    g("fade", t_300, g("shake", t_300 + 0.7, g("move", t_300 + 0.2, chip(72, 195, 100, 30, "300", CORAL, 16, CORAL, INK), ";--dx:-58px;--dy:0px"))),
    g("pop", t_300 + 0.8, txt(184, 215, "✗", 20, CORAL, weight=600)),
    g("pop", t_err, chip(8, 234, 344, 32, o[1], CORAL, 13)),
    during(t_decide, t_into, txt(180, 288, "your code must handle it", 14, LW)),
])
figs["TryFromSlot"] += "\n" + g("pop", t_into, rect(40, 272, 280, 24, G, 0) + txt(180, 289, "300_u32.try_into(): same Result", 13, LIME, code=True, weight=600))

# ---------- card 13: division drops the fraction ----------
src = snippet("examples/divide.rs")
assert output("divide") == ["3 -3", "0 2"]
t_zero, t_seven, t_fee, t_first, t_become, t_mult, t_two, t_check = T(13, "rounds toward zero"), T(13, "seven divided by"), T(13, "Order matters"), T(13, "Divide first"), T(13, "becomes zero"), T(13, "Multiply first"), T(13, "you get two"), T(13, "Just check")


def pipe(y, a_t, b_t, steps_, color):
    (s1, op1, s2, op2, s3) = steps_
    return "".join([
        g("fade", a_t, chip(14, y, 70, 32, s1, LW, 14) + txt(112, y + 14, op1, 12, MUT, code=True) + f'<path d="M90 {y + 20} H134 m-7 -5 l7 5 l-7 5" fill="none" stroke="{MUT}" stroke-width="2"/>'),
        g("pop", a_t + 0.6, chip(140, y, 70, 32, s2, color, 14)),
        g("fade", b_t, txt(238, y + 14, op2, 12, MUT, code=True) + f'<path d="M216 {y + 20} H260 m-7 -5 l7 5 l-7 5" fill="none" stroke="{MUT}" stroke-width="2"/>'),
        g("pop", b_t + 0.3, chip(268, y, 78, 32, s3, color, 16)),
    ])


figs["DropFraction"] = "\n".join([
    code(src, lh=19, marks=[(1, t_first, t_mult, MID), (2, t_mult, None, MID)]),
    g("fade", t_zero, panel(8, 106, 344, 46) + txt(24, 134, "7 / 2", 16, LW, "start", code=True, weight=600)),
    g("pop", t_seven, txt(150, 134, "3", 22, LIME, code=True, weight=600)),
    g("fade", t_seven + 0.4, g("gone", t_seven + 1.0, txt(167, 134, ".5", 22, CORAL, "start", code=True, weight=600))),
    g("fade", t_seven + 1.0, txt(340, 134, "fraction dropped", 13, CORAL, "end")),
    g("fade", t_fee, txt(180, 172, "fee: 3 per 1000, on 999", 13, LW)),
    g("fade", t_first, txt(14, 192, "divide first", 12, CORAL, "start", weight=600)),
    pipe(196, t_first, t_become + 0.4, ("999", "/ 1000", "0", "* 3", "0"), CORAL),
    g("fade", t_mult, txt(14, 244, "multiply first", 12, LIME, "start", weight=600)),
    pipe(248, t_mult, t_two - 0.3, ("999", "* 3", "2997", "/ 1000", "2"), LIME),
    g("pop", t_check, txt(180, 292, "can the product fit? check it", 12, MUT)),
])

# ---------- card 14: division by zero ----------
src = snippet("examples/zero.rs")
assert output("zero") == ["None"]
zp = panic_line("zero")
t_indep, t_panics, t_dbg, t_rel, t_out, t_use, t_none = T(14, "does not depend"), T(14, "by zero panics"), T(14, "in debug"), T(14, "in release"), T(14, "comes from outside"), T(14, "use checked division"), T(14, "gives None")
figs["ByZero"] = "\n".join([
    code(src, lh=20, marks=[(1, t_panics, t_out, MID), (0, t_out, t_use, MID)]),
    g("fade", t_indep, chip(14, 96, 160, 34, "share(100, 0)", LW, 15)),
    g("fade", t_panics, g("shake", t_panics, rect(8, 140, 344, 40, P, 8, CORAL) + txt(180, 165, zp, 14, CORAL, code=True, weight=600))),
    g("up", t_dbg, chip(30, 190, 140, 34, "debug: panic", CORAL, 14)),
    g("up", t_rel, chip(190, 190, 140, 34, "release: panic", CORAL, 14)),
    g("fade", t_use, rect(8, 240, 344, 52, P, 10, LIME) + txt(180, 262, "100u64.checked_div(0)", 14, LW, code=True)),
    g("pop", t_none, txt(180, 283, "None", 16, LIME, code=True, weight=600)),
])

# ---------- card 15: why 256 bits ----------
assert output("wei") == ["18"]
t_wei, t_u64, t_only, t_evm, t_tok, t_rust, t_alloy = T(15, "counted in wei"), T(15, "A sixty four"), T(15, "only about eighteen"), T(15, "The Ethereum virtual"), T(15, "token balances"), T(15, "Rust has nothing"), T(15, "so the alloy")
parts = [g("fade", t_wei, rect(70, 6, 220, 30, P, 8, MID) + txt(180, 26, "1 ether = 10^18 wei", 14, LW, code=True, weight=600))]
parts.append(g("up", t_u64, txt(14, 64, "u64", 15, LW, "start", code=True, weight=600) + rect(58, 50, 68, 20, LW, 4)))
parts.append(g("pop", t_only, txt(136, 65, "about 18 ether, at most", 13, CORAL, "start", weight=600)))
parts.append(g("up", t_evm, txt(180, 104, "one EVM word: 256 bits", 14, LIME, weight=600)))
for k in range(4):
    x = 24 + k * 79
    parts.append(g("pop", t_evm + 0.3 + 0.2 * k, rect(x, 114, 75, 34, P, 6, LIME) + txt(x + 37.5, 136, "64 bits", 13, LW, code=True)))
parts.append(g("up", t_tok, panel(8, 162, 344, 56) + txt(20, 184, "balanceOf(owner)", 14, LW, "start", code=True) + txt(20, 206, "returns (uint256)", 14, LIME, "start", code=True, weight=600) + txt(340, 184, "ERC-20", 12, MUT, "end")))
parts.append(g("fade", t_rust, txt(180, 244, "Rust's widest built-in: u128", 14, CORAL, weight=600)))
parts.append(g("up", t_alloy, chip(60, 258, 240, 36, "alloy: U256", LIME, 17)))
figs["WideNumbers"] = "\n".join(parts)

# ---------- card 16: U256 operators wrap (verified with alloy-primitives 1.8.1, outside check.py) ----------
t_care, t_signs, t_debug, t_add, t_zero, t_use, t_handle = T(16, "Careful with"), T(16, "plus and minus"), T(16, "even in a debug"), T(16, "Add one to"), T(16, "you get zero"), T(16, "use checked add"), T(16, "handle the None")
figs["SilentWrap"] = "\n".join([
    g("fade", t_care, panel(8, 8, 344, 58) + txt(20, 30, "U256::MAX", 14, LW, "start", code=True, weight=600) + txt(20, 52, "115792089237…584007913129639935", 13, MUT, "start", code=True)),
    g("pop", t_signs, chip(34, 80, 134, 34, "+  and  -", CORAL, 16)),
    g("fade", t_signs + 0.3, txt(184, 102, "wrap, no panic", 15, CORAL, "start", weight=600)),
    g("pop", t_debug, txt(180, 138, "debug build too", 14, LW)),
    g("up", t_add, chip(34, 150, 134, 40, "MAX + 1", LW, 17)),
    arrow("M176 170 H222", (224, 170, "r"), t_add + 0.3, CORAL, 3),
    g("pop", t_zero, chip(232, 150, 94, 40, "0", CORAL, 24)),
    g("up", t_use, rect(8, 210, 344, 82, P, 10, LIME) + txt(20, 234, "MAX.checked_add(one)", 14, LW, "start", code=True) + txt(20, 258, "bal.checked_sub(amount)", 14, LW, "start", code=True)),
    g("pop", t_handle, txt(340, 234, "None", 15, LIME, "end", code=True, weight=600) + txt(180, 283, "too big or below zero: None", 13, LIME)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
