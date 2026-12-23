"""One made-up day of 20,000 withdrawals, busier at midday. Amounts in hundredths of a coin."""
import math
import random

REQUESTS = 20_000
CUSTOMER_COINS = 100_000


def day(seed=7):
    rng = random.Random(seed)
    hours = list(range(24))
    weights = [1 + 0.6 * math.sin((h - 6) / 24 * 2 * math.pi) for h in hours]
    out = []
    for i in range(REQUESTS):
        h = rng.choices(hours, weights)[0]
        t = h * 3600 + rng.randrange(3600)
        amount = max(1, min(80 * 100, round(math.exp(rng.gauss(-6.12, 2.5)) * 100)))
        out.append((t, i, amount))
    out.sort()
    return out
