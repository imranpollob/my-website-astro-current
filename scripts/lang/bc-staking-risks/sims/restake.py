"""Toy of EigenLayer's Unique Stake (ELIP-002): an operator sets a share of its stake aside for each
service, and only that service can slash that share. Losses from different rules add up."""
STAKE = 32
allocated = {"service A": 8, "service B": 8}
assert sum(allocated.values()) <= STAKE


def slash(stake: int, shares: dict, service: str) -> int:
    taken = shares[service]
    shares[service] = 0
    return stake - taken


left, shares = STAKE, dict(allocated)
left = slash(left, shares, "service A")
assert left == 24 and shares["service B"] == 8       # one service cannot touch the other's share
print(f"start {STAKE}, after service A {left}")
left = slash(left, shares, "service B")
assert left == 16
print(f"after service B {left}")
print("Ethereum's own slashing rules still apply to the same ether")
