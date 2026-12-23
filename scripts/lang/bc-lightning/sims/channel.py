"""A toy model of one payment channel: who gets what, whichever split reaches the chain.

No scripts or signatures: a "split" is (holder balance, other balance), and revoking a split means
handing the other side the secret for it. DELAY is an example value; real channels agree their own.
"""
import random

from _ln import commitment_secret, sha256

DELAY = 144  # example to_self_delay, in blocks
MINUTES_PER_BLOCK = 10  # Bitcoin whitepaper, section 7
RESERVE_PERCENT = 1  # quoted: BOLT 2 suggests a channel reserve of 1% of the channel total
CAPACITY = 10
rng = random.Random(7)


class Channel:
    def __init__(self, a, b, capacity):
        self.a, self.b, self.capacity = a, b, capacity
        self.states = [(capacity, 0)]
        self.seed = rng.randbytes(32)  # the funder's seed for its own splits
        self.revealed = {}  # state number -> secret handed to the other side

    def pay(self, amount):
        """Positive: the funder pays the other side. Negative: the other side pays back."""
        x, y = self.states[-1]
        assert 0 <= x - amount <= self.capacity and 0 <= y + amount <= self.capacity
        old = len(self.states) - 1
        self.states.append((x - amount, y + amount))
        self.revealed[old] = commitment_secret(self.seed, old)

    def funder_broadcasts(self, n, victim_wakes_after):
        """The funder puts split n on chain. Returns (funder gets, other gets)."""
        x, y = self.states[n]
        # The other side's share is spendable at once; the sender's own share waits DELAY blocks.
        if n in self.revealed and victim_wakes_after < DELAY:
            return 0, x + y  # penalty: the revocation secret takes the delayed share too
        return x, y


# Alice and Bob: three payments.
ab = Channel("Alice", "Bob", CAPACITY)
for amount in (3, 2, -1):
    ab.pay(amount)
assert all(x + y == CAPACITY for x, y in ab.states)
assert ab.states == [(10, 0), (7, 3), (5, 5), (6, 4)]
latest = len(ab.states) - 1
assert latest not in ab.revealed  # no secret for the newest split, so it cannot be punished
assert ab.funder_broadcasts(latest, 0) == ab.states[latest]

# Mallory and Bob: Mallory pays three, then three, then sends the very first split.
mb = Channel("Mallory", "Bob", CAPACITY)
for amount in (3, 3):
    mb.pay(amount)
assert mb.states == [(10, 0), (7, 3), (4, 6)]
caught = mb.funder_broadcasts(0, victim_wakes_after=DELAY // 2)
asleep = mb.funder_broadcasts(0, victim_wakes_after=DELAY + 1)
honest = mb.funder_broadcasts(2, victim_wakes_after=0)
assert caught == (0, 10) and asleep == (10, 0) and honest == (4, 6)
# The secret Bob holds really is the one for split 0, and it is not the one for split 1.
assert sha256(mb.revealed[0]) == sha256(commitment_secret(mb.seed, 0)) != sha256(mb.revealed[1])

on_chain = 2  # one funding transaction, one mutual close
assert DELAY * MINUTES_PER_BLOCK == 24 * 60

print("capacity", CAPACITY)
print("alice_bob", " ".join(f"{x}:{y}" for x, y in ab.states))
print("mallory_bob", " ".join(f"{x}:{y}" for x, y in mb.states))
print(f"delay {DELAY} hours {DELAY * MINUTES_PER_BLOCK // 60}")
print(f"caught mallory {caught[0]} bob {caught[1]}")
print(f"asleep mallory {asleep[0]} bob {asleep[1]}")
print(f"mallory_true_share {honest[0]} bob_true_share {honest[1]}")
print(f"payments {latest} on_chain {on_chain}")
print("reserve_percent", RESERVE_PERCENT)
print("revoked_secret", mb.revealed[0].hex()[:8])
