"""Noise slows a timing attack but does not stop it: average many tries. A toy model, with no real clock.

Each request takes (bytes looked at) time units plus Gaussian noise with a standard deviation of 20 units.
For the first byte, the right value is looked past (2 units), the other 255 values stop at 1 unit.
The mean of n such samples is itself Gaussian with standard deviation 20 / sqrt(n), so we draw the mean directly.
"""
import math
import random

SD = 20.0
TRIALS = 200


def wins(n, seed):
    rng = random.Random(seed)
    s = SD / math.sqrt(n)
    won = 0
    for _ in range(TRIALS):
        right = rng.gauss(2.0, s)
        best_wrong = max(rng.gauss(1.0, s) for _ in range(255))
        won += right > best_wrong
    return won


one, hundred, many = wins(1, 7), wins(100, 7), wins(10_000, 7)
print(f"noise {SD:.0f} times one byte's time; {TRIALS} trials of choosing byte 1 out of 256")
print(f"1 try per value: right byte wins {one} of {TRIALS}")
print(f"100 tries per value: right byte wins {hundred} of {TRIALS}")
print(f"10000 tries per value: right byte wins {many} of {TRIALS}")
assert (one, hundred, many) == (1, 2, 194)
