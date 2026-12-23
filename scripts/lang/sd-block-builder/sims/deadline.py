"""When to send. The builder sends `margin` ms before the proposer asks. A block that arrives after that
moment scores zero. The travel delay is made up: 40 ms plus an exponential tail with mean 60 ms.
The value found by each moment comes from the anytime sim's curve (run here, same seed).
"""
import contextlib
import io
import math

with contextlib.redirect_stdout(io.StringIO()):
    from anytime import curve
    from walk import final

LINE_MS, BASE, TAIL = 12_000, 40, 60
# The clock card's two sends: (value, sent at ms, travel ms).
SENDS = ((final, 10_900, 250), (20, 11_970, 250))


def found(t_ms):
    s = min(int(t_ms // 1000), len(curve) - 2)
    return curve[s] + (curve[s + 1] - curve[s]) * (t_ms / 1000 - s)


def p_in_time(margin):
    return 0.0 if margin <= BASE else 1 - math.exp(-(margin - BASE) / TAIL)


def expected(margin):
    return found(LINE_MS - margin) * p_in_time(margin)


def score(value_, arrives_ms):
    return value_ if arrives_ms <= LINE_MS else 0


best = max(range(0, 3001), key=expected)
assert expected(0) == 0
(v_early, t_early, d_early), (v_late, t_late, d_late) = SENDS
assert v_late > v_early and score(v_late, t_late + d_late) == 0 < score(v_early, t_early + d_early), "a richer late block loses"
assert 0 < best < 1000
assert expected(best) > expected(2000) and expected(best) > expected(50)
assert 400 <= best <= 600, best
print(f"line_s {LINE_MS // 1000} delay_ms {BASE}+exp({TAIL})")
print(f"best_margin_ms {best}")
for v, t, d in SENDS:
    print(f"send {v} at_ms {t} arrives_ms {t + d} scores {score(v, t + d)}")
for m in (0, 100, 200, 300, best, 1000, 2000, 3000):
    print(f"margin {m} in_time {p_in_time(m):.3f} found {found(LINE_MS - m):.1f} expected {expected(m):.1f}")
