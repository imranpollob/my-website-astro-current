"""A thousand random transfers: every transaction sums to zero, and cached balances match a rebuild.
Then spoil one cached balance, and rebuilding from the entries finds it."""
import random

from _ledger import Ledger

rng = random.Random(7)
names = ["alice", "bob", "carol", "dan", "erin"]
led = Ledger()
for name in names:
    led.post([("bank", -1000), (name, 1000)])
done = 0
while done < 1000:
    a, b = rng.sample(names, 2)
    amount = rng.randint(1, 50)
    if led.available(a) < amount:
        continue
    txn = led.post([(a, -amount), (b, amount)])
    done += 1
    assert sum(x for t, _, x in led.entries if t == txn) == 0
    if done % 100 == 0:
        assert led.rebuild() == led.cached
assert led.rebuild() == led.cached and sum(led.cached.values()) == 0
print(f"transfers {done} accounts {len(names)}")
print(f"cached matches rebuilt {int(led.rebuild() == led.cached)}")
right = led.cached["alice"]
led.cached["alice"] += 10                        # a bug writes a wrong total
wrong = led.cached["alice"]
truth = led.rebuild()
differs = sorted(k for k in truth if truth[k] != led.cached[k])
assert differs == ["alice"]
led.cached = truth
assert led.cached["alice"] == right
print(f"alice cached {wrong} rebuilt {right}")
