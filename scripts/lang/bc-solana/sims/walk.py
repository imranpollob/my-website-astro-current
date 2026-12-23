"""The six waiting transactions of the walk, on four cores."""
import random

from _sched import CORES, check, conflict, names, rounds, tx

WALK = [
    tx("alice-bob", writes=["alice", "bob"]),
    tx("carol-shop", writes=["carol", "shop"]),
    tx("bob-carol", writes=["bob", "carol"]),
    tx("loan-one", writes=["loan1"], reads=["price"]),
    tx("loan-two", writes=["loan2"], reads=["price"]),
    tx("new-price", writes=["price"]),
]
rs = rounds(WALK)
check(WALK, rs)
assert len(rs) == 2
assert names(rs) == [["alice-bob", "carol-shop", "loan-one", "loan-two"], ["bob-carol", "new-price"]]

by = {t[0]: t for t in WALK}
assert not conflict(by["alice-bob"], by["carol-shop"])
assert not conflict(by["loan-one"], by["loan-two"])                    # two readers share
assert conflict(by["loan-one"], by["new-price"])                       # reader and writer collide
assert conflict(by["bob-carol"], by["alice-bob"]) and conflict(by["bob-carol"], by["carol-shop"])


def run(order):
    """A toy execution: payments move one coin, loan checks copy the price, the oracle writes a new one."""
    state = dict(alice=5, bob=5, carol=5, shop=0, loan1=0, loan2=0, price=10)
    for name, _, _ in order:
        if name == "new-price":
            state["price"] = 11
        elif name.startswith("loan"):
            state["loan1" if name == "loan-one" else "loan2"] = state["price"]
        else:
            a, b = name.split("-")
            state[a] -= 1
            state[b] += 1
    return state


serial = run(WALK)
rng = random.Random(7)
for _ in range(2000):
    order = []
    for r in rs:
        r = list(r)
        rng.shuffle(r)                                                 # any order inside a round
        order += r
    assert run(order) == serial

print(f"cores {CORES} transactions {len(WALK)} serial_rounds {len(WALK)} parallel_rounds {len(rs)}")
for i, r in enumerate(names(rs), 1):
    print(f"round {i}: {' '.join(r)}")

# Disjoint writes need one round when they fit on the cores.
free = [tx(f"t{i}", writes=[f"a{i}"]) for i in range(CORES)]
assert len(rounds(free)) == 1
print(f"disjoint {CORES} rounds 1")
