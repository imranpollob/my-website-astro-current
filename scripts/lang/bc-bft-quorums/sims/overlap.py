"""How much two quorums share: four validators, then three, with one liar."""
from _quorum import quorums, min_overlap, min_honest_overlap, names

F = 1
# Four validators, wait for n - f = 3.
q4 = quorums(4, 3)
assert min_overlap(4, 3) == 2 and min_honest_overlap(4, 3, F) == 1
assert all(len(a & b) == 2 for a in q4 for b in q4 if a != b)
pairs = [(a, b) for i, a in enumerate(q4) for b in q4[i + 1:]]
print(f"n 4 q 3 quorums {len(q4)} pairs {len(pairs)} every pair shares 2")
for a in q4:
    print(f"quorum {names(a)}")

# Three validators: with one silent liar only n - f = 2 votes can be waited for.
assert min_overlap(3, 2) == 1 and min_honest_overlap(3, 2, F) == 0
a, b = frozenset({1, 3}), frozenset({2, 3})
assert a & b == {3}
print(f"n 3 q 2 groups {names(a)} and {names(b)} share {names(a & b)}")
print("n 3 q 2 smallest honest overlap 0")
# Asking for two f plus one = 3 of 3 instead: one silent validator stops everything.
assert len(quorums(3, 3)) == 1 and 3 - F < 3
print("n 3 q 3 one silent leaves 2 votes: stalls")
