"""Lost replies, two relayers and Mallory sending old messages again, with and without a used-id list."""
import random

from _facts import QUORUM
from _far import Far, attest, lock


class Forgetful(Far):
    def deliver(self, msg, proof, hour=0.0):
        out = super().deliver(msg, proof, hour)
        self.used.clear()
        return out


def run(far, seed=7):
    rng = random.Random(seed)
    msgs = [lock(n) for n in range(1, 1001)]
    for m in msgs:
        proof = attest(m, range(QUORUM))
        far.deliver(m, proof)
        if rng.random() < 0.05:          # the reply was lost, so the relayer sends it again
            far.deliver(m, proof)
        if rng.random() < 0.05:          # a second relayer had the same job
            far.deliver(m, proof)
    return msgs, far


msgs, careless = run(Forgetful())
_, careful = run(Far())
owed = sum(m["amount"] for m in msgs)
assert careless.minted > owed and careful.minted == owed

# the first design: one lost reply, five more coins
first = Forgetful()
alice = lock(1)
first.deliver(alice, attest(alice, range(QUORUM)))
first.deliver(alice, attest(alice, range(QUORUM)))
assert first.balance["Alice"] == 10

# a relayer that was down: the messages stayed on the home chain, another relayer delivers them later
home_log, late = [lock(n) for n in range(1, 101)], Far()
for m in home_log:
    assert late.deliver(m, attest(m, range(QUORUM))) == "minted"
assert late.minted == sum(m["amount"] for m in home_log)

print(f"owed {owed}")
print(f"minted with no used list {careless.minted}")
print(f"minted with a used list {careful.minted}")
print(f"first design, one lost reply: Alice has {first.balance['Alice']}")
print(f"after downtime, delivered {len(late.used)} of {len(home_log)}")
