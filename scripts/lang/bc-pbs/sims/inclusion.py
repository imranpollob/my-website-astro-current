"""The inclusion list rule of EIP-7805, on a toy block with room for four transactions."""
ROOM = 4


def satisfies(block, listed, invalid=()):
    """A listed transaction may be missing only if the block is full or the transaction is invalid."""
    missing = [t for t in listed if t not in block]
    return all(t in invalid or len(block) >= ROOM for t in missing)


listed = ["carol"]
assert not satisfies(["a", "b"], listed), "room left and Carol skipped: validators do not accept it"
assert satisfies(["a", "b", "carol"], listed)
assert satisfies(["a", "b", "c", "d"], listed), "a full block may leave it out"
assert satisfies(["a", "b"], listed, invalid={"carol"}), "an invalid transaction may be left out"

print("skip with room: refused")
print("included: accepted")
print("block full: accepted")
print("invalid transaction: accepted")
