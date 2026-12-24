"""Raising the price makes a different signed transaction, so both can land while the blockhash lives."""
from solders.transaction import VersionedTransaction

from _common import AMOUNT, HOT, MAX_PROCESSING_AGE, SOL, withdrawal

LOW, HIGH = 1_000, 100_000
low = VersionedTransaction(withdrawal(price=LOW, limit=797), [HOT])
high = VersionedTransaction(withdrawal(price=HIGH, limit=797), [HOT])
assert low.message.recent_blockhash == high.message.recent_blockhash
assert low.signatures[0] != high.signatures[0] and bytes(low.message) != bytes(high.message)
print("same blockhash yes, same signature no")
print("prices", LOW, HIGH)


def land(txs, block, born=0):
    """Toy chain: a signature lands once, and only while its blockhash is young enough."""
    seen, paid = set(), 0
    for t in txs:
        if block - born <= MAX_PROCESSING_AGE and t.signatures[0] not in seen:
            seen.add(t.signatures[0])
            paid += AMOUNT
    return paid


assert land([low, low], 10) == AMOUNT                 # the same bytes twice: paid once
assert land([low, high], 10) == 2 * AMOUNT            # a bumped copy sent at once: paid twice
assert land([low], MAX_PROCESSING_AGE + 1) == 0       # after expiry the old one can no longer land
print("same bytes twice pays", land([low, low], 10) // SOL, "SOL")
print("bumped copy at once pays", land([low, high], 10) // SOL, "SOL")
print("old one after", MAX_PROCESSING_AGE, "blocks pays", land([low], MAX_PROCESSING_AGE + 1) // SOL, "SOL")
