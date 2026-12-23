"""The toy price path (one new median per incoming update) and the publish rule."""
import random

from _facts import HEARTBEAT_S, PER_SECOND, VENUES

TICKS_PER_S = VENUES * PER_SECOND


def path(seconds, seed=7):
    rng, p, out = random.Random(seed), 10000, []
    for _ in range(TICKS_PER_S * seconds):
        p += rng.choice((-1, 0, 0, 0, 0, 0, 0, 1))
        out.append(p)
    return out


def run(prices, bp):
    """Returns (tick, price, reason) for every publish."""
    sent = []
    for i, p in enumerate(prices):
        if not sent or abs(p - sent[-1][1]) * 10_000 > bp * sent[-1][1]:
            sent.append((i, p, "move"))
        elif i - sent[-1][0] >= HEARTBEAT_S * TICKS_PER_S:
            sent.append((i, p, "heartbeat"))
        # the promise: what readers hold is within the threshold of the toy price
        assert abs(p - sent[-1][1]) * 10_000 <= bp * sent[-1][1]
    return sent
