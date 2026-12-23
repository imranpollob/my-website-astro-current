"""How many rounds until every node has a new block, if each node that has it tells three others.

Toy model: in each round every node that already has the block sends it to FANOUT other nodes
picked at random. No loss, rounds in step. Median over seeded runs.
"""
import random
import statistics

FANOUT = 3


def spread(n, rng):
    """Rounds as a list of the node ids that first got the block in that round. Node 0 starts."""
    have = [0]
    got = [False] * n
    got[0] = True
    rounds = []
    while len(have) < n:
        new = []
        for node in have:
            for t in rng.sample(range(n - 1), FANOUT):
                t += t >= node  # anyone but itself
                if not got[t]:
                    got[t] = True
                    new.append(t)
        have += new
        rounds.append(new)
    return rounds


medians = {}
for n, runs in ((100, 401), (1000, 201), (10000, 41)):
    rng = random.Random(7)
    counts = [len(spread(n, rng)) for _ in range(runs)]
    medians[n] = int(statistics.median(counts))
    print(f"nodes {n}: median {medians[n]} rounds, worst {max(counts)} over {runs} runs")

# one seeded run on 100 nodes, drawn on the card
trace = spread(100, random.Random(7))
print(f"trace rounds {len(trace)}")
total = 1
for i, new in enumerate(trace, 1):
    total += len(new)
    print(f"trace round {i}: {total} have it, new {','.join(str(x) for x in sorted(new))}")

assert total == 100
assert len(trace) == medians[100]  # the drawn run is a typical one
steps = [medians[1000] - medians[100], medians[10000] - medians[1000]]
print(f"ten times the nodes adds {steps[0]} and {steps[1]} rounds")
assert all(1 <= s <= 2 for s in steps)
print(f"sends per node per round: {FANOUT}")
