"""Why undoing a finalized block costs a third: any two groups holding two thirds share a third."""
from itertools import combinations

VALIDATORS = range(1, 10)  # nine equal stakes
two_thirds = [set(c) for n in range(6, 10) for c in combinations(VALIDATORS, n)]
assert all(3 * len(g) >= 2 * 9 for g in two_thirds)
assert not any(3 * n >= 2 * 9 for n in range(6))
least = min(len(a & b) for a in two_thirds for b in two_thirds)
assert least == 3 and 3 * least == 9
a, b = set(range(1, 7)), set(range(4, 10))
assert sorted(a & b) == [4, 5, 6]
print(f"groups {sorted(a)} and {sorted(b)} share {sorted(a & b)}")
print(f"smallest possible overlap {least} of 9")
