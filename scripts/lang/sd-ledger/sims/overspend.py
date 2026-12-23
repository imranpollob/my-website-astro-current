"""Appending never collides: two withdrawals both check the sum, and both write. A lock on the account fixes it."""
from _ledger import Ledger


def fresh():
    led = Ledger()
    led.post([("bank", -100), ("alice", 100)])
    return led


led = fresh()
seen_a = led.rebuild()["alice"]
seen_b = led.rebuild()["alice"]                            # read before A has written
for want, seen in [(70, seen_a), (60, seen_b)]:
    assert seen >= want
    led.post([("alice", -want), ("bank", want)])
assert (seen_a, seen_b, led.rebuild()["alice"]) == (100, 100, -30)
print(f"both see {seen_a} take 70 and 60 balance {led.rebuild()['alice']}")

led = fresh()
results = []
for want in (70, 60):                                       # the account is locked, so they run one at a time
    have = led.rebuild()["alice"]
    if have >= want:
        led.post([("alice", -want), ("bank", want)])
        results.append((want, have, "done"))
    else:
        results.append((want, have, "refused"))
assert results == [(70, 100, "done"), (60, 30, "refused")] and led.rebuild()["alice"] == 30
for want, have, what in results:
    print(f"locked take {want} sees {have} {what}")
print(f"balance {led.rebuild()['alice']}")
