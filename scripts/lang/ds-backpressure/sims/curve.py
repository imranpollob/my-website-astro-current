"""How long a request takes (waiting plus work) as one server gets busier.

One server, random arrivals and random service times (the textbook M/M/1 queue).
Service takes 1 unit on average, so arrivals a unit = how busy the server is.
"""
import random

LEVELS = (0.50, 0.80, 0.95, 0.99)
JOBS = 3_000_000


def simulate(rho, seed):
    rng = random.Random(seed)
    exp = rng.expovariate
    wait, total = 0.0, 0.0
    for _ in range(JOBS):
        # Lindley: the next job waits for what is left of the one before
        s = exp(1.0)
        total += wait + s
        wait = max(0.0, wait + s - exp(rho))
    return total / JOBS


for rho in LEVELS:
    formula = 1 / (1 - rho)          # time in system, in service times
    in_line = rho / (1 - rho)        # of which waiting
    measured = simulate(rho, 7)
    print(f"{rho:.0%} busy: formula {formula:.0f} (of which waiting {in_line:.0f}), measured {measured:.1f}")
    assert abs(measured - formula) / formula < (0.10 if rho > 0.97 else 0.04), (rho, measured)

assert [round(1 / (1 - r)) for r in LEVELS] == [2, 5, 20, 100]
assert round((0.95 / 0.05) / (0.8 / 0.2), 2) == 4.75     # waiting alone grows nearly five times
assert round((1 / 0.05) / (1 / 0.2)) == 4                # time from arriving to done grows four times
