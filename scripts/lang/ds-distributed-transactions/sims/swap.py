"""A toy two-chain swap with one secret and two time locks (BIP-199; Herlihy, "Atomic Cross-Chain Swaps").

Alice locks on chain one for Bob until time A. Bob locks on chain two for Alice until time B. Alice claims
on chain two before B, which shows the secret. Bob then claims on chain one before A. A claim at or after
the deadline is too late, and the lock refunds its owner.
"""
import random

SEE_AND_ACT = 3        # an awake Bob needs at most this many time steps to use a secret


def swap(rng, a_deadline, b_deadline, bob_delay):
    if rng.random() < 0.2:
        return "both refunded"                       # Alice never claims
    alice_at = rng.randrange(1, b_deadline)          # any time before Bob's lock ends
    if alice_at + bob_delay(rng) < a_deadline:
        return "both swapped"
    return "Bob lost"                                # Alice has Bob's coins and gets her own back


def many(a, b, delay, n=10_000, seed=7):
    rng = random.Random(seed)
    out = {"both swapped": 0, "both refunded": 0, "Bob lost": 0}
    for _ in range(n):
        out[swap(rng, a, b, delay)] += 1
    return out


def awake(rng):
    return rng.randrange(1, SEE_AND_ACT + 1)


B = 12
stepped = many(B + SEE_AND_ACT, B, awake)
equal = many(B, B, awake)
asleep = many(B + SEE_AND_ACT, B, lambda rng: 20)
assert stepped["Bob lost"] == 0 and stepped["both swapped"] > 0 and stepped["both refunded"] > 0
assert equal["Bob lost"] > 0 and asleep["Bob lost"] > 0
for name, r in (("Bob's lock ends first", stepped), ("equal deadlines", equal), ("Bob asleep", asleep)):
    print(f"{name}: swapped {r['both swapped']} refunded {r['both refunded']} Bob lost {r['Bob lost']}")
