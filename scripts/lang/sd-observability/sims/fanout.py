"""One screen waits for many servers, each slow once in a hundred times (Dean and Barroso's example)."""
import random

from _facts import FANOUT, TAIL_SHARE

SIZES = (1, 10, FANOUT)
CHANCE = {n: 1 - (1 - TAIL_SHARE) ** n for n in SIZES}
PERCENT = {n: round(100 * p) for n, p in CHANCE.items()}


def measured(n, trials=100_000):
    rng = random.Random(7)
    return sum(any(rng.random() < TAIL_SHARE for _ in range(n)) for _ in range(trials)) / trials


assert PERCENT == {1: 1, 10: 10, 100: 63}

if __name__ == "__main__":
    for n in SIZES:
        m = measured(n)
        assert abs(m - CHANCE[n]) < 0.005
        print(f"{n} servers: {PERCENT[n]}% of screens hit a slow one (measured {m:.3f})")
