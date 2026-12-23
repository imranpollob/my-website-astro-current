"""Twelve minutes of traffic. In minutes 7 to 9, two requests in a hundred take 2 s. Toy model."""
import random

from _stats import mean, percentile

PER_MINUTE, BAD = 10_000, (7, 8, 9)
SLOW_MS, SLOW_EVERY = 2000, 50                     # exactly 2% of a bad minute


def run():
    rng = random.Random(7)
    rows = []
    for minute in range(1, 13):
        times = [rng.randint(12, 28) for _ in range(PER_MINUTE)]
        if minute in BAD:
            for i in rng.sample(range(PER_MINUTE), PER_MINUTE // SLOW_EVERY):
                times[i] = SLOW_MS
        rows.append((minute, mean(times), percentile(times, 99)))
    return rows


ROWS = run()
CALM_AVG = round(mean([a for m, a, _ in ROWS if m not in BAD]))
BAD_AVG = round(mean([a for m, a, _ in ROWS if m in BAD]))
CALM_P99 = max(p for m, _, p in ROWS if m not in BAD)
BAD_P99 = min(p for m, _, p in ROWS if m in BAD)

assert CALM_AVG == 20 and 55 <= BAD_AVG <= 65 and CALM_P99 == 28 and BAD_P99 == SLOW_MS
assert BAD_AVG / CALM_AVG < 4 and BAD_P99 / CALM_P99 > 40

if __name__ == "__main__":
    for m, a, p in ROWS:
        print(f"minute {m}: average {a:.0f} ms, p99 {p} ms")
    print(f"calm: average {CALM_AVG} ms, p99 {CALM_P99} ms; bad: average {BAD_AVG} ms, p99 {BAD_P99} ms")
