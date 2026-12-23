"""The leader of five dies. How often does the first election end with no winner?

A toy model, in milliseconds: the last heartbeat reaches each of the four followers after 0 to 10 ms, a follower
runs for leader when its wait ends, and a message takes 5 to 15 ms. A follower gives its one vote to the first
request it hears, unless its own wait has already ended.
"""
import random

TRIALS = 100_000


def first_round_fails(rng, random_wait):
    fires = {i: rng.uniform(0, 10) + (rng.uniform(150, 300) if random_wait else 150) for i in range(4)}
    arrive = {(c, v): fires[c] + rng.uniform(5, 15) for c in fires for v in fires if c != v}
    candidates = set()
    for i in sorted(fires, key=fires.get):
        heard = [arrive[c, i] for c in candidates]
        if not heard or fires[i] < min(heard):
            candidates.add(i)
    votes = {c: 1 for c in candidates}
    for v in fires:
        if v not in candidates:
            votes[min(candidates, key=lambda c: arrive[c, v])] += 1
    return max(votes.values()) < 3


results = {}
for name, random_wait in (("same wait, 150 ms", False), ("random wait, 150 to 300 ms", True)):
    rng = random.Random(7)
    failed = sum(first_round_fails(rng, random_wait) for _ in range(TRIALS))
    results[name] = round(100 * failed / TRIALS)
    print(f"{name}: {results[name]} in 100 first elections have no winner")
same, spread = results.values()
assert same > 4 * spread and spread > 0
