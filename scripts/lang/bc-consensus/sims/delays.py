"""A toy picture of partial synchrony: message delays are wild until a moment nobody knows in advance,
then stay below a limit (Dwork, Lynch and Stockmeyer). The units are made up."""
import random

LIMIT = 3
CALM_FROM = 8          # the first message sent after things settle
rng = random.Random(7)
delays = [rng.randint(1, 10) for _ in range(CALM_FROM)] + [rng.randint(1, LIMIT) for _ in range(6)]
assert any(d > LIMIT for d in delays[:CALM_FROM])
assert all(d <= LIMIT for d in delays[CALM_FROM:])
print(f"limit {LIMIT} calm from {CALM_FROM}")
print("delays " + " ".join(map(str, delays)))
