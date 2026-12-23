"""The walk the cards show: two transfers between the exchange's accounts 3 and 8."""
from _locks import Sim, every_order, transfer

START = {3: 100, 8: 50}
T1 = (3, 8, 10)          # first transfer: 10 from account 3 to account 8
T2 = (8, 3, 5)           # second transfer: 5 from account 8 to account 3
TOTAL = sum(START.values())
END = {3: START[3] - T1[2] + T2[2], 8: START[8] + T1[2] - T2[2]}


def make(how):
    return Sim(START, {"T1": transfer(*T1, how), "T2": transfer(*T2, how)})


# Source first, the unlucky order: each takes its source before either takes its second row.
s = make("source")
for n in ("T1", "T1", "T2", "T2", "T1"):
    s.step(n)
assert s.log[-1] == ("T1", "waits", 8, ("T2",)) and not s.cycles
assert s.bal == {3: 90, 8: 45}                  # both have taken money out, neither has put it in
assert s.ready() == ["T2"]
s.step("T2")                                    # T2 asks for row 3 and closes the loop
assert s.cycles == [["T2", "T1"]]
assert ("T2", "aborted") == s.log[-1]
assert s.bal == {3: 90, 8: 50}                  # the cancelled transfer's debit is undone
s.step("T1"), s.step("T1"), s.step("T1")        # T1 locks 8, adds, commits
assert s.done == ["T1"] and s.bal == {3: 90, 8: 60}
while "T2" not in s.done:                       # T2 starts again from its first step
    s.step("T2")
assert s.bal == END and sum(s.bal.values()) == TOTAL
print("start", START[3], START[8])
print("after_both_debits", 90, 45)
print("after_abort", 90, 50)
print("after_first_commit", 90, 60)
print("end", END[3], END[8], "total", TOTAL)

# Lower id first: the second transfer waits for row 3 while holding nothing.
s = make("ordered")
s.step("T1"), s.step("T1"), s.step("T2")
assert s.wait == {"T2": ("lock", 3, "X")} and not any("T2" in h for h in s.locks.values())
for _ in range(3):
    s.step("T1")
assert s.done == ["T1"]
while "T2" not in s.done:
    s.step("T2")
assert s.bal == END and not s.cycles
print("ordered_end", s.bal[3], s.bal[8], "loops", len(s.cycles))

# Timing: with source first, some orders deadlock and some do not. Ordered never does.
src = list(every_order(lambda: make("source")))
assert any(x.cycles for x in src) and any(not x.cycles for x in src)
assert all(x.bal == END for x in src)
ordered = list(every_order(lambda: make("ordered")))
assert not any(x.cycles for x in ordered) and all(x.bal == END for x in ordered)
print("source_first some_orders_loop yes; ordered_orders_loop", sum(bool(x.cycles) for x in ordered))

# Three transfers can make a ring: 3 to 8, 8 to 12, 12 to 3.
ring = Sim({3: 100, 8: 100, 12: 100},
           {"T1": transfer(3, 8, 1), "T2": transfer(8, 12, 1), "T3": transfer(12, 3, 1)})
for n in ("T1", "T1", "T2", "T2", "T3", "T3", "T1", "T2"):
    ring.step(n)
assert not ring.cycles and ring.wait == {"T1": ("lock", 8, "X"), "T2": ("lock", 12, "X")}
holders = {n: row for row, h in sorted(ring.locks.items()) for n in h}
ring.step("T3")
assert len(ring.cycles) == 1 and sorted(ring.cycles[0]) == ["T1", "T2", "T3"]
print("ring members", len(ring.cycles[0]))
print("ring_holds", *(x for n in sorted(holders) for x in (n, holders[n])))

# The same ring with the lower id first: no loop in any order.
rings = every_order(lambda: Sim({3: 100, 8: 100, 12: 100},
                                {"T1": transfer(3, 8, 1, "ordered"), "T2": transfer(8, 12, 1, "ordered"),
                                 "T3": transfer(12, 3, 1, "ordered")}))
assert not any(x.cycles for x in rings)
print("ring_ordered_loops 0")
