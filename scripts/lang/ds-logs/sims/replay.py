"""Replaying a log from offset zero rebuilds the state; each reader keeps its own offset."""
from _log import MAIN, replay, apply, show

# State after each offset.
live, steps = {}, []
for offset, pay in enumerate(MAIN):
    apply(live, pay)
    steps.append(dict(live))
    print("offset", offset, show(live))

# A brand new service, with an empty table, reaches the same state from the log alone.
assert replay(MAIN) == live == steps[-1]
assert (live["Alice"], live["Bob"], live["cafe"], live["taxi"]) == (2, 5, 2, 1), live
assert sum(live.values()) == 10

# Replaying stops at any offset and gives the state of that moment.
for offset in range(len(MAIN)):
    assert replay(MAIN[: offset + 1]) == steps[offset]

# Order matters: the same entries backwards is not a valid history.
try:
    replay(MAIN[::-1])
    raise SystemExit("reverse order should overdraw")
except AssertionError:
    print("reverse order: rejected")

# Readers move at their own speed, and reading removes nothing.
log = list(MAIN)
offsets = {"wallet": 0, "alerts": 0, "audit": 0}
for reader, n in (("wallet", 6), ("alerts", 4), ("audit", 1)):
    offsets[reader] += n
assert log == MAIN and offsets == {"wallet": 6, "alerts": 4, "audit": 1}
offsets["alerts"] = 2  # rewind and read again
assert log[offsets["alerts"] :] == MAIN[2:]
print("readers", "wallet=6 alerts=4 audit=1, alerts rewinds to 2")

# A new node replaying from block zero ends where an old node is.
assert replay(MAIN) == live
print("final", show(live))
