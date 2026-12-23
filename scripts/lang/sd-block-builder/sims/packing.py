"""Greedy by value against an exact search, on the card's example and on 1,000 random toy slots."""
import random

from _world import RULES, bundle, by_value, exact, greedy, portfolio, value

# The card example.
alice = bundle("alice", 10, 3, ["P1", "P2"])
bob = bundle("bob", 7, 3, ["P1"])
carol = bundle("carol", 6, 3, ["P2"])
three = [alice, bob, carol]
g = greedy(three, 10, by_value)
e = exact(three, 10)
assert [b.name for b in g] == ["alice"] and value(g) == 10
assert sorted(b.name for b in e) == ["bob", "carol"] and value(e) == 13
assert value(portfolio(three, 10)) == 13, "another rule finds the pair"
print("example greedy 10 best 13")

rng = random.Random(7)
SLOTS, N, POOLS, CAP = 1000, 12, 8, 16
greedy_missed = rules_missed = 0
lost = total = 0
for _ in range(SLOTS):
    bs = []
    for i in range(N):
        pools = rng.sample(range(POOLS), rng.randint(1, 2))
        bs.append(bundle(f"b{i:02d}", rng.randint(1, 20), rng.randint(1, 4), pools))
    best = value(exact(bs, CAP))
    one = value(greedy(bs, CAP, by_value))
    many = value(portfolio(bs, CAP))
    assert one <= many <= best, "greedy is never better than the exact search"
    greedy_missed += one < best
    rules_missed += many < best
    lost += best - one
    total += best
assert 0 < rules_missed < greedy_missed
print(f"slots {SLOTS} bundles {N} greedy_missed {greedy_missed} rules_missed {rules_missed} rules {len(RULES)}")
print(f"greedy_lost_percent {100 * lost / total:.1f}")
