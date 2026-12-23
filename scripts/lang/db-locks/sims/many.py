"""Ten thousand busy moments: a few transfers at once between a few accounts, steps in random order."""
import random

from _locks import Sim, transfer

ROUNDS, ACCOUNTS, AT_ONCE, START = 10_000, [3, 8, 12, 21, 34], 4, 1000


def batch(rng):
    return [(*rng.sample(ACCOUNTS, 2), rng.randint(1, 9)) for _ in range(AT_ONCE)]


def run(how, rogue=False):
    """Returns (batches with at least one loop, transfers cancelled, batches with a wait)."""
    work, order = random.Random(7), random.Random(11)
    looped = cancelled = waited = 0
    for _ in range(ROUNDS):
        jobs = batch(work)
        progs = {}
        for i, (a, b, amt) in enumerate(jobs):
            # rogue: one job in the batch takes the higher id first
            progs[f"T{i}"] = transfer(a, b, amt, "reverse" if rogue and i == 0 else how)
        s = Sim({a: START for a in ACCOUNTS}, progs).run(order)
        want = {a: START for a in ACCOUNTS}
        for a, b, amt in jobs:
            want[a] -= amt
            want[b] += amt
        assert s.bal == want and sum(s.bal.values()) == START * len(ACCOUNTS)
        looped += bool(s.cycles)
        cancelled += len(s.cycles)
        waited += bool(s.waits)
    return looped, cancelled, waited


results = {name: run(how, rogue) for name, how, rogue in
           (("source_first", "source", False), ("lower_first", "ordered", False),
            ("one_odd_job", "ordered", True), ("all_at_once", "all", False))}
assert results["source_first"][0] > 0 and results["one_odd_job"][0] > 0
assert results["lower_first"][0] == 0 and results["all_at_once"][0] == 0
assert results["lower_first"][2] > 0          # ordered locking still waits
print("rounds", ROUNDS, "accounts", len(ACCOUNTS), "at_once", AT_ONCE)
print("account_ids", *ACCOUNTS)
for name, (looped, cancelled, waited) in results.items():
    print(name, looped, cancelled, waited)
