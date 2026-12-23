"""A toy route Alice -> Bob -> Carol with one hash lock and stepped time locks.

Each hop is a locked payment that only the preimage of its hash can claim, and only up to its block
height. Bob learns the preimage from Carol's claim, and from nowhere else.

Block heights are examples. BOLT 2 calls a cltv_expiry_delta of at least 34 blocks reasonable, and
BOLT 11 gives 18 as the default min_final_cltv_expiry_delta.
"""
import random

from _ln import sha256

NOW, FINAL_DELTA, HOP_DELTA, AMOUNT = 100, 18, 34, 3
rng = random.Random(7)
SECRET = rng.randbytes(32)  # Carol's preimage
LOCK = sha256(SECRET)


class Htlc:
    def __init__(self, channel, lock, expiry):
        self.channel, self.lock, self.expiry = channel, lock, expiry  # channel: [payer, payee]
        self.paid = False

    def claim(self, preimage, block):
        if self.paid or preimage is None or block > self.expiry or sha256(preimage) != self.lock:
            return False  # not claimed: after expiry the payer keeps the coins
        self.channel[0] -= AMOUNT
        self.channel[1] += AMOUNT
        self.paid = True
        return True


def settle(ab_expiry, bc_expiry, reveal_at, bob_needs):
    """Carol claims at block reveal_at (None: never). Bob needs bob_needs blocks to use what he sees.
    Returns (channel A-B, channel B-C, order of the claims that succeeded)."""
    ab, bc = [6, 4], [5, 5]
    from_alice, from_bob = Htlc(ab, LOCK, ab_expiry), Htlc(bc, LOCK, bc_expiry)
    order, bob_knows = [], None
    assert not from_alice.claim(bob_knows, NOW)  # Bob cannot claim before Carol reveals
    if reveal_at is not None and from_bob.claim(SECRET, reveal_at):
        order.append("Bob->Carol")
        bob_knows = SECRET
        if from_alice.claim(bob_knows, reveal_at + bob_needs):
            order.append("Alice->Bob")
    return ab, bc, order


# A wrong secret opens nothing; the right one opens the lock once, and only in time.
probe = Htlc([6, 4], LOCK, NOW + 1)
assert not probe.claim(rng.randbytes(32), NOW)
assert not probe.claim(SECRET, NOW + 2)
assert probe.claim(SECRET, NOW) and not probe.claim(SECRET, NOW)

bc_expiry = NOW + FINAL_DELTA
ab_expiry = bc_expiry + HOP_DELTA
assert ab_expiry > bc_expiry  # the deadline is earlier toward the receiver

ab, bc, unlock_order = settle(ab_expiry, bc_expiry, reveal_at=NOW + 1, bob_needs=1)
assert (ab, bc) == ([3, 7], [2, 8]) and unlock_order == ["Bob->Carol", "Alice->Bob"]
assert ab[1] + bc[0] == 4 + 5  # Bob ends with the same total

# Carol waits until the last block: Bob still has HOP_DELTA blocks to use the secret.
assert settle(ab_expiry, bc_expiry, reveal_at=bc_expiry, bob_needs=10)[:2] == ([3, 7], [2, 8])
# Carol never reveals: nothing is claimed and everybody keeps what they had.
assert settle(ab_expiry, bc_expiry, reveal_at=None, bob_needs=1) == ([6, 4], [5, 5], [])
# Broken route with equal deadlines: Carol reveals at the last block, Bob pays and cannot collect.
bad_ab, bad_bc, bad_order = settle(bc_expiry, bc_expiry, reveal_at=bc_expiry, bob_needs=1)
assert (bad_ab, bad_bc, bad_order) == ([6, 4], [2, 8], ["Bob->Carol"])
bob_loss = (4 + 5) - (bad_ab[1] + bad_bc[0])
assert bob_loss == AMOUNT

# Liquidity: after the payment Bob's side of B-C holds 2, so another 3 cannot pass.
assert sum(bc) == 10 and bc[0] < AMOUNT <= ab[0] and bc[1] > AMOUNT

print(f"amount {AMOUNT}")
print(f"secret {SECRET.hex()[:8]} hash {LOCK.hex()[:8]}")
print("before ab 6:4 bc 5:5")
print(f"after ab {ab[0]}:{ab[1]} bc {bc[0]}:{bc[1]}")
print(f"now {NOW} bc_expiry {bc_expiry} ab_expiry {ab_expiry} gap {HOP_DELTA}")
print("unlock_order", " ".join(unlock_order))
print(f"equal_deadlines bob_loses {bob_loss}")
print(f"next_payment {AMOUNT} bob_side {bc[0]} fails yes")
