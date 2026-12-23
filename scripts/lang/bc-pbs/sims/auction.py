"""A sealed-bid round: V2 takes the highest bid without seeing any block."""
from _pbs import BUILDERS, LOCAL_VALUE, auction

winner, value, bid = auction()
assert winner == "B3" and bid == 9
assert bid > LOCAL_VALUE, "the best bid beats the block V2 would build itself"
for name, (v, b) in sorted(BUILDERS.items()):
    assert 0 < b < v, "each builder bids less than its block is worth and keeps the rest"
    print(f"{name}: value {v} bid {b} keeps {v - b}")
print(f"winner {winner}: V2 gets {bid}, builder keeps {value - bid}, own block would earn {LOCAL_VALUE}")
