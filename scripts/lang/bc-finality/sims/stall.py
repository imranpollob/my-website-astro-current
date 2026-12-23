"""Finality stalls when under two thirds of the stake votes, and the inactivity leak brings it back.
A toy of 100 validators with 32 ETH each; 40 go offline."""
from _finality import Chain, EPOCH_SECONDS, GWEI

chain = Chain()
online, everyone = range(60), range(100)
for _ in range(10):
    chain.end_epoch(everyone)
start = chain.epoch            # the first epoch with 40 offline
stuck = chain.finalized
assert stuck == start - 2 and not chain.leaking()

leak_at = None
seen = [chain.effective[99] // GWEI]   # an offline validator's effective balance, each new value
while chain.finalized == stuck:
    chain.end_epoch(online)
    if chain.effective[99] // GWEI != seen[-1]:
        seen.append(chain.effective[99] // GWEI)
    if leak_at is None and chain.leaking():
        leak_at = chain.epoch
    assert chain.epoch - start < 10000
epochs = chain.epoch - start
days = epochs * EPOCH_SECONDS / 86400
assert leak_at is not None and leak_at - 1 - stuck == 5       # "more than four epochs"
assert all(chain.balance[i] == 32 * GWEI for i in online)     # voters lose nothing to the leak
assert chain.effective[99] == 24 * GWEI                       # offline ones count a quarter less
assert seen == list(range(32, 23, -1))                        # it steps down one ETH at a time
lost = 1 - chain.balance[99] / (32 * GWEI)
assert 0.22 < lost < 0.25                                     # "nearly a quarter" of the balance
assert chain.total(online) * 3 >= chain.total() * 2
assert 12 < days < 15.5                                       # "about two weeks"
share = 40 * chain.effective[99] / chain.total()
assert abs(share - 1 / 3) < 1e-9
print(f"online share at the stall {60}%, leak starts after finality delay {leak_at - 1 - stuck} epochs")
print(f"finality returns after {epochs} epochs = {days:.1f} days")
units = [40 * e // 32 for e in seen if e % 4 == 0]            # stake in validator-sized units
assert units == [40, 35, 30]
print(f"offline balance lost {lost * 100:.1f}%")
print(f"stake units voting {len(online)} offline " + " ".join(map(str, units)))
print(f"offline stake 32 to {chain.effective[99] / GWEI:.0f} ETH each, offline share 40% to {share * 100:.1f}%")
