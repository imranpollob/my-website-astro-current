"""The phi accrual failure detector (Hayashibara and others, 2004).

phi = -log10(P_later(t)), where P_later(t) is the chance that a heartbeat arrives more than t after
the last one, from a normal distribution fitted to recent gaps. Toy links: heartbeats every second,
a calm link (standard deviation 0.1 s) and a shaky link (0.3 s).
"""
import math
import random

MEAN = 1.0
LINKS = {"calm": 0.1, "shaky": 0.3}


def p_later(t, mean, sd):
    return 0.5 * math.erfc((t - mean) / (sd * math.sqrt(2)))


def phi(t, mean, sd):
    return -math.log10(p_later(t, mean, sd))


def cross(level, sd):
    """Silence (seconds) at which phi reaches level, by bisection."""
    lo, hi = MEAN, MEAN + 20 * sd
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if phi(mid, MEAN, sd) < level else (lo, mid)
    return hi


rng = random.Random(7)
for name, sd in LINKS.items():
    for level in (1, 2, 3):
        t = cross(level, sd)
        n = 300000
        late = sum(rng.gauss(MEAN, sd) > t for _ in range(n)) / n
        print(f"{name}: phi {level} after {t:.2f} s of silence, later heartbeats {late * 100:.2f} in 100")
        # the paper: about 10 %, 1 %, 0.1 %
        assert abs(late - 10 ** -level) < 0.25 * 10 ** -level
for name, sd in LINKS.items():
    print(f"{name}: phi at 1.3 s {phi(1.3, MEAN, sd):.1f}")
assert 2.5 < phi(1.3, MEAN, 0.1) < 3.0
assert phi(1.3, MEAN, 0.3) < 1.0
for name, sd in LINKS.items():
    print(name + " curve " + " ".join(f"{t / 100:.2f}:{phi(t / 100, MEAN, sd):.3f}" for t in range(100, 201, 5)))
