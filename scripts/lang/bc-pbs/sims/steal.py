"""Who gets the money, with the block shown first and with a blind signature."""
from _pbs import auction

_, value, bid = auction()

# Shown first: V2 copies the trades into its own block. One signature, nothing to punish.
open_v2, open_builder, open_signatures = value, 0, 1
# Blind: V2 signs the header before it sees the trades, and is paid the bid.
blind_v2, blind_builder, blind_signatures = bid, value - bid, 1
# To steal after a blind signature V2 must sign a second, different block for the same slot.
steal_signatures = blind_signatures + 1
slashable = lambda signatures_for_one_slot: signatures_for_one_slot > 1

assert open_v2 > blind_v2 and open_builder == 0, "copying pays V2 more and leaves the builder nothing"
assert not slashable(open_signatures)
assert not slashable(blind_signatures)
assert slashable(steal_signatures), "blind signing does not make theft impossible, it makes it need a second signature"

print(f"block shown first: V2 {open_v2}, builder {open_builder}")
print(f"blind signature: V2 {blind_v2}, builder {blind_builder}")
print(f"stealing afterwards takes {steal_signatures} signatures for one slot: slashable")
