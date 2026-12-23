"""Alice's five coins end to end through the final design."""
from _facts import BUCKET, EPOCH_SLOTS, FINALITY_EPOCHS, QUORUM
from _far import Far, attest, lock, msg_id

alice = lock(42)
pending = [alice]                                   # written down before anything else
block, final = 100, 100 + (FINALITY_EPOCHS + 1) * EPOCH_SLOTS
assert block < final
far = Far(bucket=BUCKET)
proof = attest(alice, range(QUORUM))
assert far.deliver(alice, proof) == "minted"
assert far.deliver(alice, proof) == "id already used"
assert far.balance["Alice"] == 5 and msg_id(alice) in far.used
pending.remove(alice)
assert not pending

print(f"id home, far, {alice['seq']}")
print(f"signatures {len(proof)}")
print(f"Alice has {far.balance['Alice']} on the far chain")
print("second copy: id already used")
