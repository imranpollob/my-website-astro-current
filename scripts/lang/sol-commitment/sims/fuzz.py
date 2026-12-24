"""Ten thousand deposits on a long toy chain. The skip rates are made up, not mainnet's."""
import random

from _chain import Exchange, Slot

OFFLINE, UNCERTIFIED, DEPOSITS = 0.02, 0.02, 10_000
rng = random.Random(7)

good, bad = Exchange("finalized"), Exchange("processed")
n, slot, in_dropped, finals = 0, 0, 0, []
while n < DEPOSITS:
    slot += 1
    made = rng.random() >= OFFLINE
    if not made:
        continue
    s = Slot(slot, certified=rng.random() >= UNCERTIFIED)
    if s.final:
        finals.append(slot)
    key, user, amount = (slot, n), "u%d" % rng.randrange(100), rng.randrange(1, 100)
    n += 1
    for ex in (good, bad):
        ex.processed(key, user, amount)
        (ex.finalized if s.final else ex.skipped)(key, user, amount)
    in_dropped += not s.final

assert good.reversals == []
assert len(bad.reversals) == in_dropped > 0
assert sum(bad.balance.values()) > sum(good.balance.values())    # money that never arrived
assert finals == sorted(set(finals)) and len(finals) < slot    # slot numbers have gaps
print("deposits", DEPOSITS)
print("reversed_processed", len(bad.reversals))
print("reversed_finalized", len(good.reversals))
