"""Toy draw of block proposers, weighted by stake, using the rule of compute_proposer_index (Electra):
shuffle the validators with the slot's seed, take them one by one, and accept a candidate with chance
effective balance / 2048 ETH. The stakes and the seed are made up.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256

MAX_EB = 2048
SLOTS = 3200            # 100 epochs of 32 slots
ROUNDS = 90             # SHUFFLE_ROUND_COUNT
assert sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # FIPS 180-2


def u(x: int, n: int) -> bytes:
    return x.to_bytes(n, "little")


def shuffled_index(index: int, count: int, seed: bytes) -> int:
    for r in range(ROUNDS):
        pivot = int.from_bytes(sha256(seed + u(r, 1)).digest()[:8], "little") % count
        flip = (pivot + count - index) % count
        position = max(index, flip)
        source = sha256(seed + u(r, 1) + u(position // 256, 4)).digest()
        if (source[(position % 256) // 8] >> (position % 8)) & 1:
            index = flip
    return index


def proposer(stakes: list[int], seed: bytes) -> int:
    n, order, i = len(stakes), {}, 0
    while True:
        k = i % n
        if k not in order:
            order[k] = shuffled_index(k, n, seed)
        rb = sha256(seed + u(i // 16, 8)).digest()
        value = int.from_bytes(rb[i % 16 * 2:i % 16 * 2 + 2], "little")
        if stakes[order[k]] * 65535 >= MAX_EB * value:
            return order[k]
        i += 1


def draw(stakes: list[int], label: bytes) -> list[int]:
    base = sha256(label).digest()
    return [proposer(stakes, sha256(base + u(slot, 8)).digest()) for slot in range(SLOTS)]


def close(got: int, share: Fraction) -> bool:
    """Within four standard deviations of the expected count."""
    p = float(share)
    return abs(got - SLOTS * p) <= 4 * (SLOTS * p * (1 - p)) ** 0.5


NAMES = ["V1", "V2", "V3", "V4"]
STAKES = [128, 64, 32, 32]
shares = [Fraction(s, sum(STAKES)) for s in STAKES]
assert shares == [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)]
picks = draw(STAKES, b"toy")
counts = Counter(picks)
assert all(close(counts[i], shares[i]) for i in range(4))

print(f"slots {SLOTS}")
for i, name in enumerate(NAMES):
    print(f"{name} stake {STAKES[i]} share {shares[i]} expected {int(SLOTS * shares[i])} got {counts[i]}")
print("first " + " ".join(NAMES[i] for i in picks[:10]))

# Splitting one stake across many names adds nothing: V1's 128 ether as four validators of 32.
split = [32, 32, 32, 32, 64, 32, 32]
assert sum(split) == sum(STAKES) and Fraction(sum(split[:4]), sum(split)) == shares[0]
c = Counter(draw(split, b"toy-split"))
together = sum(c[i] for i in range(4))
assert close(together, shares[0])
print(f"split V1 into 4 names got {together} expected {int(SLOTS * shares[0])}")
