"""Instant finality in the CometBFT pattern: a block commits with more than two thirds of the power."""
from itertools import combinations

N = 4  # equal voting power


def commits(yes):
    return 3 * yes > 2 * N


assert [commits(k) for k in range(5)] == [False, False, False, True, True]  # 3 of 4
assert not commits(N - 2)  # two offline: nothing can commit, the chain halts
groups = [set(c) for k in (3, 4) for c in combinations(range(N), k)]
least = min(len(x & y) for x in groups for y in groups)
assert least == 2 and 3 * least >= N  # two committed blocks at one height need a third or more to sign both
print(f"need {min(k for k in range(N + 1) if commits(k))} of {N}; with 2 offline commits {commits(2)}")
print(f"two commits at one height share at least {least} of {N} signers")
