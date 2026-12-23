"""Generate the bc-rollup-proofs short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-rollup-proofs/figures.py src/components/shorts/figures/bc-rollup-proofs
Every balance, fingerprint and count comes from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-rollup-proofs/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-rollup-proofs"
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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


BIS, SCALE, WIN = read("bisection.out"), read("scale.out"), read("window.out")
NAMES = ["Alice", "Bob", "Carol", "Mallory"]


def balances(which):
    row = find(WIN, which + r" Alice (\d+) Bob (\d+) Carol (\d+) Mallory (\d+) root (\w+)")[0]
    return [int(x) for x in row[:4]], row[4]


HONEST, ROOT_OK = balances("honest")
FALSE, ROOT_BAD = balances("false")
TOTAL = sum(HONEST)
BOND, REWARD, BURNED = [int(x) for x in find(WIN, r"toy bond (\d+) to_challenger (\d+) burned (\d+)")[0]]
WINDOW = int(find(WIN, r"toy window (\d+) .*")[0][0])
ARB_DAYS = float(find(WIN, r"arbitrum .* days ([\d.]+)")[0][0])
assert f"{ARB_DAYS:.1f}" == "6.4" and TOTAL == 10 and FALSE == [0, 0, 0, 10] and (ROOT_OK, ROOT_BAD) == ("2ffa", "aa88")


def game(n):
    rounds = []
    for r, a, b, mid, m, bob, verdict in find(BIS, rf"round n {n} (\d+) range (\d+) (\d+) mid (\d+) mallory (\w+) bob (\w+) (agree|differ)"):
        a, b, mid = int(a), int(b), int(mid)
        rounds.append(dict(a=a, b=b, mid=mid, m=m, bob=bob, agree=verdict == "agree",
                           lo=mid if verdict == "agree" else a, hi=b if verdict == "agree" else mid))
    one = find(BIS, rf"one_step n {n} from (\d+) to (\d+) agreed (\w+) layer_one (\w+) mallory (\w+) bob (\w+) steps_run_on_layer_one 1")[0]
    ends = find(BIS, rf"ends n {n} mallory (\w+) bob (\w+) start (\w+)")[0]
    return rounds, one, ends


R8, ONE8, END8 = game(8)
R1K, ONE1K, _ = game(1024)
assert [r["mid"] for r in R8] == [4, 6, 5] and [r["agree"] for r in R8] == [True, False, True] and ONE8[1] == "6"
assert [r["hi"] - r["lo"] for r in R1K] == [512, 256, 128, 64, 32, 16, 8, 4, 2, 1] and ONE1K[1] == "664"
GROW = [(int(n), int(r)) for n, r in find(SCALE, r"steps (\d+) rounds (\d+)")]
assert GROW == [(1024, 10), (2048, 11), (1048576, 20), (8388608, 23)]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="code"' if code else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def cap(s, t, y=280, color=LIME, fs=15):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


def arrow(x1, y1, x2, y2, color=LW, t=None, sw=3):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)
    hx2, hy2 = x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5)
    body = (f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g} M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
    return body if t is None else g("fade", t, body)


def person(x, y, color=LW, s=1.0):
    """A head and shoulders, centred on x, top at y; 24 wide by 26 tall at s=1."""
    return (f'<circle cx="{x:g}" cy="{y + 7 * s:g}" r="{7 * s:g}" fill="{color}"/>'
            f'<path d="M{x - 12 * s:g} {y + 26 * s:g} q0 {-11 * s:g} {12 * s:g} {-11 * s:g} q{12 * s:g} 0 {12 * s:g} {11 * s:g} z" fill="{color}"/>')


def tick(x, y, color=LIME, s=1.0):
    return f'<path d="M{x - 7 * s:g} {y:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}" fill="none" stroke="{color}" stroke-width="{3.5 * s:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, color=CORAL, s=1.0):
    return f'<path d="M{x - 6 * s:g} {y - 6 * s:g} l{12 * s:g} {12 * s:g} M{x + 6 * s:g} {y - 6 * s:g} l{-12 * s:g} {12 * s:g}" fill="none" stroke="{color}" stroke-width="{3.5 * s:g}" stroke-linecap="round"/>'


def days(x0, y, n, w, gap, t0, t1, fill=CORAL, label=True):
    """n day cells, filling one by one between t0 and t1."""
    out = []
    for i in range(n):
        x = x0 + i * (w + gap)
        out.append(rect(x, y, w, 22, MID, 5))
        t = t0 + (t1 - t0) * i / max(1, n - 1)
        out.append(g("fade", t, rect(x, y, w, 22, fill, 5)))
        if label:
            out.append(txt(x + w / 2, y + 36, str(i + 1), 12, MUT))
    return "".join(out)


figs = {}

# ---------- 1. cover ----------
figs["Cover"] = "\n".join([
    g("fade", 0.2, rect(70, 22, 220, 92, P, 14, LW) + txt(180, 46, "layer one records", 13, MUT)
      + txt(180, 76, "new state root", 19, LW, weight=600) + txt(180, 100, ROOT_BAD + "…", 16, CORAL, code=True)),
    g("pop", 0.7, f'<circle cx="290" cy="30" r="20" fill="{CORAL}"/>' + txt(290, 38, "?", 24, INK, weight=600)),
    arrow(140, 116, 100, 152, MUT, 1.0), arrow(220, 116, 260, 152, MUT, 1.0),
    g("up", 1.2, rect(16, 158, 156, 112, P, 14, LIME)
      + f'<circle cx="94" cy="200" r="26" fill="none" stroke="{LIME}" stroke-width="4"/>'
      + f'<path d="M94 185 V200 L106 208" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round"/>'
      + txt(94, 248, "wait and object", 14, LW, weight=600)),
    g("up", 1.6, rect(188, 158, 156, 112, P, 14, LIME)
      + f'<path d="M266 172 l26 10 v18 q0 22 -26 30 q-26 -8 -26 -30 v-18 z" fill="{LIME}"/>' + tick(266, 201, G, 1.4)
      + txt(266, 248, "prove it first", 14, LW, weight=600)),
])

# ---------- 2. false root ----------
t_posts, t_never, t_mal, t_all, t_stops = (T(2, "posts its data", 1.0), T(2, "never runs", 3.0), T(2, "Now suppose", 5.0),
                                           T(2, "all ten ether", 7.0), T(2, "What stops", 9.0))
rows = [txt(30, 34, "balances", 13, MUT, "start"), txt(188, 34, "true", 14, LIME, weight=600)]
for i, (n, v) in enumerate(zip(NAMES, HONEST)):
    y = 62 + i * 26
    rows.append(rect(20, y - 18, 320, 23, P, 6) + txt(32, y - 2, n, 14, LW, "start") + txt(188, y - 1, str(v), 16, LW, code=True, weight=600))
false_col = txt(292, 34, "Mallory says", 14, CORAL, weight=600) + "".join(
    g("pop", t_all + 0.12 * i, txt(292, 61 + i * 26, str(v), 16, CORAL, code=True, weight=600)) for i, v in enumerate(FALSE))
figs["FalseRoot"] = "\n".join([
    g("fade", 0.2, "".join(rows)),
    g("fade", t_mal, false_col),
    g("fade", t_posts, rect(20, 196, 320, 66, P, 12, MUT) + txt(32, 216, "layer one contract", 13, MUT, "start")),
    during(t_posts, t_all, rect(108, 222, 144, 30, LIME, 8) + txt(180, 242, "root " + ROOT_OK + "…", 14, G, code=True, weight=600)),
    move(t_all + 0.4, t_all + 0.5, 110, -70, rect(108, 222, 144, 30, CORAL, 8) + txt(180, 242, "root " + ROOT_BAD + "…", 14, INK, code=True, weight=600)),
    during(t_never, t_stops, txt(180, 284, "it stores the root, runs no payments", 14, MUT)),
    cap("So what stops the lie?", t_stops + 0.2, 284),
])

# ---------- 4. accept, then wait ----------
t_claim, t_bond, t_clock, t_name, t_any, t_end = (T(4, "only a claim", 1.5), T(4, "locks up a bond", 3.5), T(4, "clock starts", 6.0),
                                                  T(4, "challenge window", 7.0), T(4, "Anyone may", 8.5), T(4, "before it ends", 10.5))
lock = (f'<path d="M262 74 v-10 a14 14 0 0 1 28 0 v10" fill="none" stroke="{LW}" stroke-width="5"/>'
        + rect(254, 72, 44, 36, LW, 7) + txt(276, 97, str(BOND), 17, G, weight=600))
figs["AcceptWait"] = "\n".join([
    g("up", 0.3, rect(22, 40, 196, 74, P, 12, LW) + txt(120, 68, "new root " + ROOT_BAD + "…", 14, LW, code=True)),
    g("pop", t_claim, rect(62, 80, 116, 24, CORAL, 12) + txt(120, 97, "only a claim", 13, INK, weight=600)),
    g("pop", t_bond, lock + txt(276, 126, "toy bond", 13, MUT)),
    g("fade", t_clock, days(22, 156, WINDOW, 40, 6, t_clock + 0.3, t_end + 0.6, MUT)),
    g("fade", t_name, txt(180, 147, "challenge window, about a week", 14, LW, weight=600)),
    g("up", t_any, rect(62, 208, 236, 44, P, 10, LIME) + person(88, 217, LIME) + txt(190, 235, "anyone: fraud proof!", 15, LIME, weight=600)),
    cap("No objection in time: it stands.", t_end + 0.3, 282, MUT, 14),
])

# ---------- 5. redo the sums ----------
t_pub, t_replay, t_nomatch, t_chal = (T(5, "public on layer one", 1.0), T(5, "replays them", 3.0), T(5, "does not match", 5.5),
                                      T(5, "raises a challenge", 7.5))
pays = [(a, b, int(n)) for a, b, n in find(WIN, r"payment (\w+) (\w+) (\d+)")]  # the batch of Part 22
assert len(pays) == 3
plist = [txt(30, 30, "posted on layer one", 13, MUT, "start")]
for i, (a, b, n) in enumerate(pays):
    y = 42 + i * 34
    plist.append(rect(20, y, 190, 28, P, 6) + txt(32, y + 19, f"{a} → {b}  {n}", 14, LW, "start"))
figs["RedoSums"] = "\n".join([
    g("fade", 0.3, "".join(plist)),
    *[g("pop", t_replay + 0.45 * i, tick(194, 56 + i * 34, LIME, 0.9)) for i in range(3)],
    g("fade", t_replay, person(282, 54, LIME, 1.8) + txt(282, 122, "Bob redoes", 13, LW) + txt(282, 138, "the sums", 13, LW)),
    g("up", t_replay + 1.4, rect(20, 170, 148, 62, LIME, 10) + txt(94, 192, "Bob gets", 13, G) + txt(94, 219, ROOT_OK + "…", 19, G, code=True, weight=600)),
    g("up", t_nomatch, rect(192, 170, 148, 62, CORAL, 10) + txt(266, 192, "Mallory posted", 13, INK) + txt(266, 219, ROOT_BAD + "…", 19, INK, code=True, weight=600)),
    g("pop", t_nomatch + 0.5, txt(180, 210, "≠", 28, LW, weight=600)),
    g("pop", t_chal, rect(110, 250, 140, 34, P, 17, CORAL) + txt(180, 272, "Challenge!", 16, CORAL, weight=600)),
])


# ---------- shared step row ----------
def stepx(i):
    return 20 + (i - 1) * 40.5  # i from 1 to 8, width 36


def steps(y, fill=MID, ink=LW, h=40, first=1):
    return "".join(rect(stepx(i), y, 36, h, fill, 6) + txt(stepx(i) + 18, y + h / 2 + 5, str(i), 15, ink, weight=600) for i in range(first, 9))


# ---------- 6. where they part ----------
t_gas, t_row, t_start, t_end6, t_some = (T(6, "costs too much", 1.5), T(6, "long row", 4.0), T(6, "where it starts", 6.0),
                                         T(6, "where it ends", 8.0), T(6, "somewhere", 9.5))
figs["PartWays"] = "\n".join([
    during(0.3, t_row - 0.2, rect(60, 40, 240, 70, P, 12, CORAL) + txt(180, 70, "redo it all on layer one?", 14, LW)),
    g("out", t_row - 0.2, g("pop", t_gas, rect(108, 82, 144, 22, CORAL, 11) + txt(180, 98, "too much gas", 13, INK, weight=600))),
    g("fade", t_row, txt(180, 50, "one computation, tiny steps", 14, MUT) + steps(122)),
    g("up", t_start, rect(20, 190, 116, 58, LIME, 10) + txt(78, 211, "start: agree", 13, G, weight=600) + txt(78, 236, END8[2] + "…", 16, G, code=True)),
    g("fade", t_start, arrow(30, 188, 30, 168, LIME)),
    g("up", t_end6, rect(196, 190, 148, 58, CORAL, 10) + txt(270, 211, "end: differ", 13, INK, weight=600)
      + txt(270, 236, END8[0] + " / " + END8[1], 14, INK, code=True)),
    g("fade", t_end6, arrow(322, 188, 322, 168, CORAL)),
    move(t_some, t_some + 0.1, -190, 0, f'<circle cx="261" cy="96" r="17" fill="{LW}"/>' + txt(261, 104, "?", 22, G, weight=600)
         + f'<path d="M261 114 l-6 -2 h12 z" fill="{LW}"/>'),
    cap("Find the first step where they split.", t_some + 0.9, 280),
])

# ---------- 7. halve eight steps ----------
t_r1, t_later, t_r2, t_earlier, t_r3, t_only = (T(7, "After step four", 1.5), T(7, "split comes later", 4.0), T(7, "After step six", 5.5),
                                                T(7, "comes earlier", 7.0), T(7, "After step five", 8.5), T(7, "Only step six", 10.5))
h7 = [txt(180, 28, "Mallory and Bob compare fingerprints", 14, MUT), steps(72)]
marks = []
for r, t, td in zip(R8, (t_r1, t_r2, t_r3), (t_later, t_earlier, t_r3 + 0.9)):
    x = stepx(r["mid"]) + 18
    col = LIME if r["agree"] else CORAL
    marks.append(g("pop", t, arrow(x, 44, x, 68, col)))
    marks.append(g("pop", t + 0.6, tick(x, 128) if r["agree"] else cross(x, 128)))
    gone = range(r["a"] + 1, r["mid"] + 1) if r["agree"] else range(r["mid"] + 1, r["b"] + 1)
    marks.append(g("fade", td, "".join(rect(stepx(i), 72, 36, 40, G, 6, MID) + txt(stepx(i) + 18, 97, str(i), 15, MID) for i in gone)))
panels = []
for k, (r, t) in enumerate(zip(R8, (t_r1, t_r2, t_r3))):
    col, ink, word = (LIME, G, "same") if r["agree"] else (CORAL, INK, "differ")
    body = (rect(40, 148, 280, 92, P, 12, col) + txt(180, 170, f"after step {r['mid']}", 14, LW, weight=600)
            + txt(108, 194, "Mallory", 13, MUT) + txt(252, 194, "Bob", 13, MUT)
            + txt(108, 224, r["m"], 19, LW, code=True) + txt(252, 224, r["bob"], 19, LW, code=True)
            + rect(151, 205, 58, 24, col, 12) + txt(180, 222, word, 13, ink, weight=600))
    nxt = (t_r2, t_r3, None)[k]
    panels.append(during(t, nxt - 0.1, body) if nxt else g("fade", t, body))
figs["HalveEight"] = "\n".join([g("fade", 0.3, "".join(h7))] + marks + panels + [
    g("pop", t_only, rect(stepx(6), 72, 36, 40, CORAL, 6, LW) + txt(stepx(6) + 18, 97, "6", 16, INK, weight=600)),
    cap("Only step 6 is left.", t_only + 0.2, 278),
])

# ---------- 8. a thousand steps, ten rounds ----------
t_use, t_mid, t_512, t_256, t_128, t_ten, t_one, t_clk = (
    T(8, "one thousand", 0.8), T(8, "compare one point", 3.0), T(8, "Five hundred and twelve", 6.0), T(8, "Then two hundred", 7.5),
    T(8, "Then one hundred", 9.0), T(8, "After ten rounds", 11.0), T(8, "step six hundred", 13.0), T(8, "Miss your turn", 15.0))
X0, W = 62, 232
times = [t_512, t_256, t_128] + [t_ten + (t_one - t_ten - 0.2) * i / 6 for i in range(7)]
bars = [g("fade", t_use, txt(X0, 24, "step 0", 12, MUT, "start") + txt(X0 + W, 24, f"{GROW[0][0]:,}", 12, MUT, "end") + txt(30, 24, "round", 12, MUT)
          + txt(330, 24, "left", 12, MUT) + rect(X0, 32, W, 9, MUT, 4))]
for i, (r, t) in enumerate(zip(R1K, times)):
    y = 49 + i * 20.5
    before = rect(X0 + W * r["a"] / 1024, y, max(3, W * (r["b"] - r["a"]) / 1024), 11, MID, 3)
    keep = rect(X0 + W * r["lo"] / 1024, y, max(3, W * (r["hi"] - r["lo"]) / 1024), 11, LIME, 3)
    bars.append(g("fade", t, rect(X0, y, W, 11, P, 3) + before + keep + txt(30, y + 10, str(i + 1), 12, LW)
                  + txt(330, y + 10, str(r["hi"] - r["lo"]), 12, LW, code=True)))
r0 = R1K[0]
assert r0["agree"] and r0["mid"] == 512
bars.append(during(t_mid, t_512 - 0.1, arrow(X0 + W / 2, 72, X0 + W / 2, 46, LW)
                   + txt(X0 + W / 2, 90, f"step {r0['mid']}: compare fingerprints", 14, LW, weight=600)
                   + g("fade", t_mid + 1.6, txt(X0 + W / 2, 112, "same: the split is further right", 14, LIME, weight=600))))
mx = X0 + W * (int(ONE1K[1]) - 0.5) / 1024
figs["TenRounds"] = "\n".join(bars + [
    g("fade", t_one, f'<path d="M{mx:.1f} 34 V250" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
      + txt(mx, 266, f"step {ONE1K[1]}", 14, CORAL, weight=600)),
    g("pop", t_clk, rect(74, 272, 212, 24, P, 12, CORAL) + txt(180, 289, "too slow to answer: you lose", 13, CORAL, weight=600)),
])

# ---------- 9. layer one runs one step ----------
t_aff, t_from, t_run, t_match, t_out, t_bond = (T(9, "afford to judge", 1.0), T(9, "both sides accepted", 3.0), T(9, "that single step", 5.0),
                                                T(9, "matches Bob", 7.0), T(9, "thrown out", 8.5), T(9, "loses the bond", 10.0))
figs["OneStep"] = "\n".join([
    g("fade", 0.3, rect(12, 14, 336, 112, P, 12, LW) + txt(180, 36, "layer one judges", 14, LW, weight=600)),
    g("up", t_from, rect(28, 52, 86, 58, LIME, 10) + txt(71, 73, "agreed", 13, G) + txt(71, 98, ONE1K[2], 17, G, code=True, weight=600)),
    g("pop", t_run, arrow(118, 81, 142, 81) + rect(146, 58, 76, 46, LW, 10) + txt(184, 78, "run step", 13, G) + txt(184, 96, ONE1K[1], 15, G, weight=600) + arrow(226, 81, 250, 81)),
    g("up", t_run + 0.8, rect(254, 52, 80, 58, LW, 10) + txt(294, 73, "result", 13, G) + txt(294, 98, ONE1K[3], 17, G, code=True, weight=600)),
    g("up", t_match, rect(30, 138, 140, 46, P, 10, LIME) + txt(68, 166, "Bob", 14, LW) + txt(122, 167, ONE1K[5], 16, LIME, code=True) + tick(155, 161)),
    g("up", t_match + 0.3, rect(190, 138, 140, 46, P, 10, CORAL) + txt(231, 166, "Mallory", 14, LW) + txt(285, 167, ONE1K[4], 16, CORAL, code=True) + cross(315, 161)),
    g("pop", t_out, rect(92, 194, 176, 28, CORAL, 14) + txt(180, 213, "false root deleted", 14, INK, weight=600)),
    g("fade", t_bond, rect(30, 236, 92, 32, MID, 8) + txt(76, 257, f"bond {BOND}", 14, LW, weight=600)),
    g("fade", t_bond + 0.6, arrow(126, 246, 176, 236, LIME) + rect(182, 228, 148, 24, LIME, 8) + txt(256, 245, f"{REWARD} to Bob", 13, G, weight=600)
      + arrow(126, 258, 176, 268, MUT) + rect(182, 256, 148, 24, MID, 8) + txt(256, 273, f"{BURNED} burned", 13, MUT, weight=600)),
    g("fade", t_bond + 0.8, txt(76, 288, "one design", 12, MUT)),
])

# ---------- 10. slow growth ----------
t_dbl, t_one10, t_arb, t_eight, t_23 = (T(10, "Double the steps", 2.0), T(10, "just one round", 4.0), T(10, "one level of", 6.0),
                                        T(10, "eight million", 7.5), T(10, "twenty three rounds", 9.5))


def squares(y, n, t0, color=LIME, extra_from=None, dt=0.05):
    out = []
    for i in range(n):
        col = LW if extra_from is not None and i >= extra_from else color
        out.append(g("pop", t0 + dt * i, rect(16 + i * 14.2, y, 11.5, 18, col, 3)))
    return "".join(out)


lab = lambda y, s, n, color=LW: txt(16, y, s, 14, color, "start", 600) + txt(344, y, f"{n} rounds", 14, LIME, "end", 600)
figs["SlowGrowth"] = "\n".join([
    g("fade", 0.3, lab(38, f"{GROW[0][0]:,} steps", GROW[0][1])), squares(48, GROW[0][1], 0.5),
    g("fade", t_dbl, lab(100, f"{GROW[1][0]:,} steps", GROW[1][1])), squares(110, GROW[1][1], t_dbl + 0.2, extra_from=10),
    g("pop", t_one10, txt(216, 124, "+1", 16, LW, weight=600)),
    g("fade", t_eight, lab(174, f"{GROW[3][0]:,} instructions", GROW[3][1])), squares(184, GROW[3][1], t_eight + 0.3, dt=(t_23 - t_eight) / 24),
    g("fade", t_arb, txt(180, 232, "one level of Arbitrum's game, at the time of writing", 12, MUT)),
    cap("Twice the work, one more round.", t_23 + 0.6, 276),
])

# ---------- 11. withdrawals wait ----------
t_back, t_pass, t_drain, t_arb11, t_op, t_lp = (T(11, "wants to move", 0.8), T(11, "window has passed", 3.0), T(11, "could drain", 5.0),
                                                T(11, "Arbitrum One", 7.5), T(11, "and Optimism", 10.0), T(11, "liquidity provider", 12.0))
figs["WithdrawWait"] = "\n".join([
    g("fade", 0.3, rect(14, 18, 96, 70, P, 12, LW) + person(62, 26, LW) + txt(62, 72, "Alice, L2", 13, LW)
      + rect(250, 18, 96, 70, P, 12, LW) + txt(298, 49, "layer one", 13, LW) + txt(298, 69, "contract", 13, LW)),
    g("fade", t_back + 0.4, arrow(116, 53, 164, 53, LW) + rect(174, 28, 14, 50, CORAL, 4) + rect(192, 28, 14, 50, CORAL, 4) + txt(190, 96, "wait", 13, CORAL, weight=600)),
    g("fade", t_pass - 0.4, days(29, 108, WINDOW, 38, 6, t_pass, t_drain + 1.2, LIME, label=False)),
    g("up", t_arb11, rect(14, 144, 162, 58, P, 10, MUT) + txt(95, 166, "Arbitrum One", 14, LW) + txt(95, 191, f"about {ARB_DAYS:.1f} days", 15, LIME, weight=600)),
    g("up", t_op, rect(184, 144, 162, 58, P, 10, MUT) + txt(265, 166, "Optimism mainnet", 14, LW) + txt(265, 191, "about a week", 15, LIME, weight=600)),
    g("up", t_lp, rect(34, 214, 292, 50, LW, 12) + txt(180, 236, "liquidity provider pays Alice early", 13, G, weight=600) + txt(180, 254, "for a fee, after checking the chain", 13, G)),
    cap("At the time of writing.", t_lp + 0.9, 288, MUT, 13),
])

# ---------- 12. nobody watching ----------
t_send, t_noone, t_final, t_steal, t_data, t_one12 = (T(12, "somebody sends it", 1.0), T(12, "no one checks", 3.0), T(12, "becomes final", 5.5),
                                                      T(12, "can be stolen", 7.5), T(12, "posted data", 9.0), T(12, "at least one honest", 11.0))
figs["NobodyWatching"] = "\n".join([
    g("fade", 0.3, rect(22, 16, 180, 50, P, 12, CORAL) + txt(112, 46, "false root " + ROOT_BAD + "…", 14, LW, code=True)),
    g("fade", t_send, rect(222, 16, 118, 50, G, 12, MUT, dash=True) + txt(281, 46, "no watcher", 13, MUT)),
    g("fade", t_noone, days(22, 80, WINDOW, 40, 6, t_noone, t_final - 0.3, CORAL)),
    g("pop", t_final, rect(58, 132, 244, 36, CORAL, 18) + txt(180, 156, "false root is now FINAL", 15, INK, weight=600)),
    g("fade", t_steal, rect(30, 180, 86, 34, P, 8, LW) + rect(206, 180, 134, 34, P, 8, CORAL) + txt(248, 202, "Mallory", 14, CORAL, weight=600)),
    g("out", t_steal + 1.0, g("fade", t_steal, txt(73, 202, f"pool {TOTAL}", 14, LW))),
    g("fade", t_steal + 1.3, txt(73, 202, "pool 0", 14, CORAL)),
    move(t_steal + 0.2, t_steal + 0.6, -185, 0, f'<circle cx="312" cy="197" r="14" fill="{CORAL}"/>' + txt(312, 202, str(TOTAL), 13, INK, weight=600)),
    g("up", t_data, rect(20, 226, 154, 34, P, 10, LIME) + txt(97, 248, "needs the data", 14, LIME, weight=600)),
    g("up", t_one12, rect(186, 226, 154, 34, P, 10, LIME) + txt(263, 248, "1 honest checker", 14, LIME, weight=600)),
    cap("Optimistic needs a watcher.", t_one12 + 0.8, 285),
])

# ---------- 13. prove it first ----------
t_heavy, t_short, t_ver, t_noroot, t_mal13, t_jig = (T(13, "heavy work", 2.0), T(13, "short proof", 4.0), T(13, "verifier contract", 6.0),
                                                     T(13, "No good proof", 8.0), T(13, "Mallory cannot", 9.5), T(13, "finished jigsaw", 11.0))
crunch = "".join(g("fade", t_heavy + 0.04 * (i * 7 % 24), rect(24 + (i % 6) * 17, 62 + (i // 6) * 17, 13, 13, LW, 3)) for i in range(24))
badge = f'<path d="M186 66 l26 10 v18 q0 22 -26 30 q-26 -8 -26 -30 v-18 z" fill="{LIME}"/>' + tick(186, 95, G, 1.4)
figs["ProveFirst"] = "\n".join([
    g("fade", 0.3, rect(14, 26, 118, 118, P, 12, LW) + txt(73, 48, "prover", 14, LW, weight=600)),
    crunch,
    g("pop", t_short, arrow(137, 95, 155, 95) + badge + txt(186, 144, "short proof", 13, LW)),
    g("up", t_ver, arrow(217, 95, 235, 95) + rect(240, 56, 106, 80, P, 12, LIME) + txt(293, 82, "verifier", 14, LW) + txt(293, 100, "on layer one", 12, MUT) + tick(293, 118)),
    g("pop", t_noroot, rect(70, 156, 220, 30, LIME, 15) + txt(180, 176, "only then: root counts", 14, G, weight=600)),
    g("up", t_mal13, rect(40, 196, 280, 34, P, 10, CORAL) + txt(166, 218, "Mallory's false root: no proof", 14, CORAL, weight=600) + cross(302, 213)),
    g("up", t_jig, txt(180, 256, "jigsaw: hours to build,", 15, LW, weight=600) + txt(180, 276, "a glance to check", 15, LIME, weight=600)),
])

# ---------- 14. no window, but real work ----------
t_nowin, t_wait, t_own, t_price, t_power, t_gas14 = (T(14, "no challenge window", 1.0), T(14, "waits only", 3.0), T(14, "delay of their own", 5.0),
                                                     T(14, "price is", 7.0), T(14, "computing power", 8.5), T(14, "costs gas", 10.0))


def pair(y, label, a, b, t):
    return g("up", t, txt(180, y, label, 13, MUT) + rect(12, y + 8, 164, 34, P, 8, MUT) + txt(94, y + 30, a, 13, LW)
             + rect(184, y + 8, 164, 34, P, 8, LIME) + txt(266, y + 30, b, 13, LW))


figs["NoWindow"] = "\n".join([
    g("fade", 0.3, txt(94, 28, "Optimistic", 16, LW, weight=600) + txt(266, 28, "Validity", 16, LIME, weight=600)),
    pair(54, "wait to withdraw", "about a week", "until proof checked", t_nowin),
    g("fade", t_own, txt(266, 112, "some add a delay", 12, MUT)),
    pair(136, "proving work", "only in a dispute", "for every batch", t_power - 0.5),
    pair(204, "layer one checks", "one step, if disputed", "each proof, costs gas", t_gas14 - 0.5),
    cap("Waiting time traded for proving.", t_gas14 + 0.8, 284),
])

# ---------- 15. not private ----------
t_shows, t_hide, t_pub15, t_keep, t_self = (T(15, "proof shows", 2.0), T(15, "does not hide", 4.0), T(15, "still publish", 5.5),
                                            T(15, "keep secrets", 9.0), T(15, "does not do that", 11.0))
plist = [rect(24, 100, 210, 28 * 3 + 16, P, 12, LW)]
for i, (a, b, n) in enumerate(pays):
    plist.append(txt(46, 128 + i * 28, f"{a} → {b}  {n} ether", 14, LW, "start"))
eye = (f'<path d="M258 150 q33 -34 66 0 q-33 34 -66 0 z" fill="none" stroke="{LW}" stroke-width="3"/>'
       f'<circle cx="291" cy="150" r="9" fill="{LW}"/>')
figs["NotPrivate"] = "\n".join([
    during(0.3, t_shows - 0.2, rect(60, 110, 240, 60, P, 14, CORAL) + txt(180, 147, "zero knowledge = private?", 16, LW, weight=600)),
    g("pop", t_shows, rect(70, 24, 220, 40, LIME, 20) + txt(172, 50, "batch ran correctly", 15, G, weight=600) + tick(264, 44, G)),
    g("fade", t_hide, txt(180, 88, "the payments, on layer one", 13, MUT)),
    g("up", t_hide, "".join(plist)),
    g("pop", t_pub15, eye + txt(291, 190, "anyone", 13, LW) + txt(291, 207, "can read", 13, LW)),
    g("up", t_keep, rect(24, 224, 312, 34, P, 10, CORAL) + txt(166, 246, "correct is not the same as secret", 14, CORAL, weight=600) + cross(316, 241)),
    cap("Privacy needs its own design.", t_self + 0.5, 284),
])

# ---------- 16. proof code can have bugs ----------
t_soft, t_wrong, t_group, t_over, t_op16, t_ask = (T(16, "are software", 1.0), T(16, "can be wrong", 2.5), T(16, "emergency group", 4.5),
                                                   T(16, "override a bad", 6.0), T(16, "Optimism has", 8.0), T(16, "Ask who", 11.0))
code = rect(20, 20, 150, 108, P, 12, LW) + txt(95, 42, "proof code", 14, LW, weight=600) + "".join(
    rect(36, 56 + i * 17, w, 7, MID, 3) for i, w in enumerate((110, 84, 120, 64)))
crack = f'<path d="M152 52 l-14 20 l16 14 l-22 18 l10 24" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
crowd = "".join(person(216 + i * 36, 38 + (i % 2) * 6, LW, 1.1) for i in range(4))
figs["ProofBugs"] = "\n".join([
    g("fade", 0.3, code),
    g("pop", t_wrong, crack + txt(95, 150, "a bug?", 14, CORAL, weight=600)),
    g("up", t_group, crowd + txt(270, 98, "emergency group", 13, LW)),
    g("fade", t_over, arrow(268, 108, 262, 150, LW)),
    g("up", t_over + 0.3, rect(84, 172, 192, 40, P, 10, MUT) + txt(180, 197, "proof's answer", 14, LW)),
    g("pop", t_over + 1.0, rect(214, 160, 96, 26, CORAL, 13) + txt(262, 178, "override", 13, INK, weight=600)),
    g("up", t_op16, rect(20, 224, 320, 34, P, 10, LIME) + txt(180, 246, "Optimism: a guardian can reject a root", 13, LW)),
    cap("Who can override, and when?", t_ask, 284),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(len(figs), "figures;", "timed" if CARDS else "placeholder timings")
