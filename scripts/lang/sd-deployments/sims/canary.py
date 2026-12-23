"""Toy canary: 5% of requests go to a build that fails three times as often as the old one.

The check runs after every 100 canary requests and compares the canary with the control over the same
window. It flags the build when that many errors would happen by luck less than once in 1,000 times.
"""
import math
import random

from _facts import CANARY_PERCENT

BASE, BAD = 0.01, 0.03                    # made-up error rates
STEP, MAX_CHECKS, LUCK = 100, 30, 0.001
SHARE = CANARY_PERCENT / 100
RATE, NIGHT = 100, 10                     # made-up requests a second, by day and by night
RUNS = 2000


def errors(rng, n, p):
    """Number of failures in n requests, each failing with probability p (skips between failures)."""
    count, i, q = 0, 0, math.log(1 - p)
    while True:
        i += int(math.log(1 - rng.random()) / q) + 1
        if i > n:
            return count
        count += 1


def tail(k, n, p):
    """Chance of k or more failures in n requests."""
    term = (1 - p) ** n
    below = 0.0
    for i in range(k):
        below += term
        term *= (n - i) / (i + 1) * p / (1 - p)
    return max(0.0, 1 - below)


def detect(rng, canary_p):
    """Canary requests served when the check fires, or None if it never does."""
    c_err = old_err = 0
    control_step = STEP * (100 - CANARY_PERCENT) // CANARY_PERCENT
    for k in range(1, MAX_CHECKS + 1):
        c_err += errors(rng, STEP, canary_p)
        old_err += errors(rng, control_step, BASE)
        if tail(c_err, k * STEP, old_err / (k * control_step)) < LUCK:
            return k * STEP
    return None


rng = random.Random(7)
bad = [detect(rng, BAD) for _ in range(RUNS)]
healthy = [detect(rng, BASE) for _ in range(RUNS)]
caught = sorted(x for x in bad if x is not None)
assert len(caught) == RUNS                # every bad build was flagged within the limit
median = caught[len(caught) // 2]
false_alarms = sum(x is not None for x in healthy)
assert false_alarms / RUNS < 0.03

total = median * 100 // CANARY_PERCENT    # all requests in the same stretch of time
seconds = total // RATE
night_seconds = total // NIGHT
extra_canary = median * (BAD - BASE)
extra_full = total * (BAD - BASE)
overall = (1 - SHARE) * BASE + SHARE * BAD
assert round(overall * 100, 2) == 1.1 and round(BAD / BASE) == 3
assert round(extra_full / extra_canary) == 20

print(f"share {CANARY_PERCENT} base {BASE * 100:g} bad {BAD * 100:g} overall {overall * 100:.1f}")
print(f"rate {RATE} night {NIGHT}")
print(f"check every {STEP} canary requests, alarm under 1 in {round(1 / LUCK)}")
print(f"runs {RUNS} flagged {len(caught)} false alarms on healthy builds {false_alarms}")
print(f"median canary requests {median} all requests {total} seconds {seconds} night seconds {night_seconds}")
print(f"extra failures canary {extra_canary:.0f} full {extra_full:.0f}")
