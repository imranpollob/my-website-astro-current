"""A label arrives late. Follow the newly listed wallet's money forward and reopen every past
deposit it reached within the hop limit. A deposit made before the money arrived stays clean."""
from _facts import RONIN_FOUND, RONIN_LISTED, RONIN_THEFT
from _trace import Book

LIMIT = 3
PAYMENTS = [
    ("thief", "w1", 6), ("w4", "exchange", 2),   # w4 deposits before any dirty money reaches it
    ("w1", "w2", 4), ("w1", "exchange", 2),      # one hop from the thief
    ("w2", "exchange", 1), ("w2", "w3", 3),      # two hops
    ("w3", "w4", 3), ("w4", "exchange", 2),      # four hops
    ("w4", "w5", 1), ("w5", "exchange", 1),      # five hops
    ("Bob", "exchange", 5),
]


def screen(listed):
    """Replay every payment and return the deposits tainted within LIMIT hops."""
    b = Book(listed=listed)
    for who, coins in [("thief", 6), ("w4", 2), ("Bob", 5)]:
        b.fund(who, coins)
    hit = []
    for i, (a, c, v) in enumerate(PAYMENTS):
        if c == "exchange" and b.share(a, LIMIT) > 0:
            hit.append(i)
        b.pay(a, c, v)
    return hit


def follow(new):
    """The same deposits, found by following the new label's money forward in time order."""
    near, hit = {new: 0}, {}
    for i, (a, c, v) in enumerate(PAYMENTS):
        if a in near:
            hops = near[a]
            if c == "exchange":
                if hops <= LIMIT:
                    hit[i] = hops
            elif hops + 1 <= LIMIT:
                near[c] = min(hops + 1, near.get(c, 99))
    return hit


before, after, found = screen(set()), screen({"thief"}), follow("thief")
assert before == [] and after == list(found) == [3, 4]
assert list(found.values()) == [1, 2]
print(f"before the label {len(before)} after {len(after)}")
assert PAYMENTS[1][0] == "w4" and 1 not in found
print("row before clean")
for i in after:
    print(f"row hop {found[i]} reopen")
assert screen({"w3"}) == list(follow("w3"))
for limit in range(1, 6):
    LIMIT = limit
    assert screen({"thief"}) == list(follow("thief")), limit
    print(f"limit {limit} deposits reopened {len(follow('thief'))}")
gap = (RONIN_LISTED - RONIN_THEFT).days
assert gap == 22 and (RONIN_FOUND - RONIN_THEFT).days == 6
print(f"ronin theft {RONIN_THEFT} listed {RONIN_LISTED} days {gap}")
