"""Average tries for a toy target, what halving the target does, and why misses do not add up."""
from _pow import dsha, mine, toy_target, work

PREV = dsha(b"the block before")


def samples(bits, count):
    return [mine(PREV, dsha(f"block {i}".encode()), toy_target(bits)) + 1 for i in range(count)]


def mean(xs):
    return sum(xs) / len(xs)


# 12 bits is the same toy target as miner.py; 13 bits is half of it.
easy = samples(12, 600)
hard = samples(13, 600)
assert abs(mean(easy) / work(toy_target(12)) - 1) < 0.1
assert abs(mean(hard) / work(toy_target(13)) - 1) < 0.1
assert 1.8 < mean(hard) / mean(easy) < 2.2  # half the target, about twice the tries
# Miners that already missed 4096 times still need about 4096 more on average.
late = [x - 4096 for x in easy if x > 4096]
assert len(late) > 180 and abs(mean(late) / 4096 - 1) < 0.15
print(f"blocks {len(easy)}")
print(f"expected {work(toy_target(12))} {work(toy_target(13))}")
print(f"mean {mean(easy):.0f} {mean(hard):.0f}")
print(f"missed {len(late)} then {mean(late):.0f} more")
