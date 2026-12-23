"""Picking outgoing peers from an address book that Mallory has stuffed. Sizes are made up."""
import random

from _facts import BTC_OUTBOUND as SLOTS

HONEST = [("honest", g) for g in range(500) for _ in range(2)]         # 1,000 addresses in 500 groups
MALLORY = [("mallory", 1000 + g) for g in range(4) for _ in range(1000)]  # 4,000 addresses in 4 groups
BOOK = HONEST + MALLORY


def pick(rng, one_per_group):
    chosen, groups, used = [], set(), set()
    while len(chosen) < SLOTS:
        i = rng.randrange(len(BOOK))
        owner, group = BOOK[i]
        if i in used or (one_per_group and group in groups):
            continue
        used.add(i)
        groups.add(group)
        chosen.append(owner)
    return chosen.count("mallory")


assert len(MALLORY) * 5 == len(BOOK) * 4                              # four addresses in five
exact = 1.0
for k in range(SLOTS):
    exact *= (len(MALLORY) - k) / (len(BOOK) - k)
assert 0.165 < exact < 0.170 and round(1 / exact) == 6                 # about one time in six
rng = random.Random(7)
plain = [pick(rng, False) for _ in range(20000)]
spread = [pick(rng, True) for _ in range(20000)]
assert abs(sum(p == SLOTS for p in plain) / len(plain) - exact) < 0.01
assert max(spread) == 4 and min(SLOTS - m for m in spread) == 4         # at least four stay honest
print(f"book honest {len(HONEST)} mallory {len(MALLORY)} mallory_groups 4 slots {SLOTS}")
print(f"random all_mallory {exact:.3f} one_in {round(1 / exact)}")
print(f"one_per_group most_mallory {max(spread)}")
