"""The card walk: Alice 50, Bob 20, and block 101 moves 30 from Alice to Bob."""
from _mvcc import setup

START = dict(Alice=50, Bob=20)
MOVE = 30
TOTAL = sum(START.values())

# Overwrite in place with no protection: a query between the two writes.
plain = dict(START)
plain["Alice"] -= MOVE
torn = plain["Alice"] + plain["Bob"]
plain["Bob"] += MOVE
assert torn == 40 and TOTAL == 70 and sum(plain.values()) == TOTAL

# With versions.
s = setup(START)
assert s.committed == {7}
w = s.begin()
assert w == 8
s.update(w, "Alice", s.latest("Alice", w) - MOVE)
s.update(w, "Bob", s.latest("Bob", w) + MOVE)
a = s.snapshot()                        # query A starts while block 101 is being written
assert a == {7}
read_a = [s.read("Alice", a), s.read("Bob", a)]
assert read_a == [50, 20]
s.commit(w)
b = s.snapshot()                        # query B starts just after the commit
assert b == {7, 8}
read_b = [s.read("Alice", b), s.read("Bob", b)]
assert read_b == [20, 50]
assert [s.read("Alice", a), s.read("Bob", a)] == read_a     # A still sees the old block
assert sum(read_a) == sum(read_b) == TOTAL

# The stamps on Alice's two versions.
old, new = s.rows["Alice"]
assert (old.value, old.made, old.replaced) == (50, 7, 8)
assert (new.value, new.made, new.replaced) == (20, 8, None)

# The cleaner: while A is open, the old versions stay. After A ends, they go.
assert s.dead() == 2
assert s.clean([a, b]) == 0 and s.dead() == 2
size = s.slots
assert s.clean([b]) == 2 and s.dead() == 0
assert s.slots == size == 4 and len(s.free) == 2

# Two writers on one row take turns.
s3 = setup(START)
w1, w2 = s3.begin(), s3.begin()
s3.update(w1, "Alice", 20)
assert s3.writer_blocked(w2, "Alice") and not s3.writer_blocked(w2, "Bob")
s3.commit(w1)
assert not s3.writer_blocked(w2, "Alice")

# Alice's row after blocks 101, 102 and 103, with a report that began before all three.
s2 = setup(START)
report = s2.snapshot()
for move in (-MOVE, 15, -7):
    x = s2.begin()
    s2.update(x, "Alice", s2.latest("Alice", x) + move)
    s2.commit(x)
chain = [(v.value, v.made) for v in s2.rows["Alice"]]
assert chain == [(50, 7), (20, 8), (35, 9), (28, 10)]
assert s2.read("Alice", report) == 50 and s2.dead() == 3
assert s2.clean([report]) == 0 and s2.dead() == 3          # all three are kept
assert s2.clean() == 3 and s2.dead() == 0                  # the report has ended

print("start", START["Alice"], START["Bob"], "move", MOVE, "total", TOTAL)
print("in_place_total_mid_write", torn)
print("query_a", *read_a, "query_b", *read_b)
print("alice_values", *(v for v, _ in chain))
print("alice_made_by", *(m for _, m in chain))
