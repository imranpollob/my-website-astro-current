"""Toy: delivery versus payment across two ledgers with one hash lock and two deadlines.

Not a chain. Time is whole minutes. A lock pays the other side if it sees the secret before the
lock's deadline, and otherwise pays its owner back. The order of steps follows Project Stella phase 2:
the seller makes the secret and locks the bonds for longer, then the buyer locks the cash for less.
"""
import hashlib

CASH = 10_000_000
BONDS = 10
BOND_LOCK = 120  # minutes the bond stays locked (seller's lock)
CASH_LOCK = 60  # minutes the cash stays locked (buyer's lock)
# The late example: the seller reveals at minute 20; the buyer is away from minute 15 to minute 135.
REVEAL, AWAY, BACK = 20, 15, 135

# A published SHA-256 test vector (FIPS 180), so the hash used for the lock is the real one.
assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


class Lock:
    def __init__(self, what, owner, other, digest, until):
        self.what, self.owner, self.other, self.digest, self.until = what, owner, other, digest, until
        self.paid_to = None

    def claim(self, secret, now):
        if self.paid_to or now >= self.until or hashlib.sha256(secret).digest() != self.digest:
            return False
        self.paid_to = self.other
        return True

    def close(self):
        if not self.paid_to:
            self.paid_to = self.owner  # refund after the deadline
        return self.paid_to


def run(seller_claims_at, buyer_claims_at):
    """Both lock at minute 0. None means that side never acts. Returns who ends with what."""
    secret = b"bank B's secret"
    digest = hashlib.sha256(secret).digest()
    bond = Lock("bond", "bank B", "asset manager", digest, BOND_LOCK)
    cash = Lock("cash", "asset manager", "bank B", digest, CASH_LOCK)
    revealed = None
    if seller_claims_at is not None and cash.claim(secret, seller_claims_at):
        revealed = seller_claims_at
    if buyer_claims_at is not None and revealed is not None and buyer_claims_at >= revealed:
        bond.claim(secret, buyer_claims_at)
    return bond.close(), cash.close()


def kind(result):
    return {
        ("asset manager", "bank B"): "both legs moved",
        ("bank B", "asset manager"): "both refunded",
        ("bank B", "bank B"): "buyer lost the cash",
        ("asset manager", "asset manager"): "seller lost the bonds",
    }[result]


def main():
    assert CASH_LOCK < BOND_LOCK
    cases = {
        "both claim in time": run(20, 30),
        "seller never claims": run(None, None),
        "buyer offline until late": run(REVEAL, BACK),
    }
    print(f"lock minutes bond {BOND_LOCK} cash {CASH_LOCK}")
    print(f"amounts cash {CASH} bonds {BONDS}")
    print(f"both bond to {cases['both claim in time'][0]} cash to {cases['both claim in time'][1]}")
    assert kind(cases["both claim in time"]) == "both legs moved"
    assert kind(cases["seller never claims"]) == "both refunded"
    assert kind(cases["buyer offline until late"]) == "buyer lost the cash"
    assert AWAY < REVEAL < CASH_LOCK and BACK >= BOND_LOCK
    print(f"late case reveal {REVEAL} away {AWAY} back {BACK}")
    for name, result in cases.items():
        print(f"case {name}: {kind(result)}")

    # Every choice of claim minute for both sides, including never.
    seller = [None, *range(0, BOND_LOCK + 30)]
    buyer = [None, *range(0, BOND_LOCK + 30)]
    seen = {}
    for s in seller:
        for b in buyer:
            seen.setdefault(kind(run(s, b)), []).append((s, b))
    assert "seller lost the bonds" not in seen  # the secret holder cannot be cheated in this order
    for s, b in seen["buyer lost the cash"]:
        assert s < CASH_LOCK and (b is None or b < s or b >= BOND_LOCK)
    # However late the seller reveals, the buyer still has this many minutes to claim.
    window = min(BOND_LOCK - s for s in range(CASH_LOCK))
    assert window == BOND_LOCK - CASH_LOCK + 1
    print(f"shortest window after the reveal {window}")
    print("outcomes " + " ".join(sorted(k.replace(" ", "_") for k in seen)))


main()
