"""One request, two queries: a fresh snapshot for each can straddle a block.

At the toy store's equivalent of the default level, each statement takes its own snapshot.
With one snapshot for the whole transaction, the two reads always agree.
"""
from _mvcc import setup

s = setup(dict(Alice=50, Bob=20))
w = s.begin()
s.update(w, "Alice", 20)
s.update(w, "Bob", 50)

# A snapshot per query: the commit lands between the two queries.
first = s.snapshot()
alice = s.read("Alice", first)
one_for_all = first
s.commit(w)
second = s.snapshot()
bob = s.read("Bob", second)
assert alice + bob == 100 and alice + bob != 70

# One snapshot for both.
assert s.read("Alice", one_for_all) + s.read("Bob", one_for_all) == 70

print("two_snapshots", alice, bob, alice + bob)
print("one_snapshot", s.read("Alice", one_for_all), s.read("Bob", one_for_all), 70)
