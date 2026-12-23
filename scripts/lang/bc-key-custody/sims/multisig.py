"""A 2-of-3 rule: which sets of keys can move the money."""
from itertools import combinations

KEYS = ("Alice", "Bob", "Carol")
NEEDED = 2


def can_spend(signers):
    return len(set(signers) & set(KEYS)) >= NEEDED


for n in (1, 2, 3):
    for who in combinations(KEYS, n):
        print(" + ".join(who), "->", "opens" if can_spend(who) else "stays shut")
        assert can_spend(who) == (n >= NEEDED)

for lost in KEYS:  # losing any one key still leaves enough
    assert can_spend([k for k in KEYS if k != lost])
for stolen in KEYS:  # stealing any one key is not enough
    assert not can_spend([stolen])
assert not can_spend(["Alice", "Alice"])  # the same key twice counts once
print("lose any one key: still opens. steal any one key: stays shut.")
