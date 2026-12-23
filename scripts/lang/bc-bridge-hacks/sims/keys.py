"""Toy threshold signing: nine validator keys, five signatures approve a withdrawal (Ronin's 2022 setup)."""
from datetime import date

N, NEED = 9, 5
# Who could make each validator sign. Sky Mavis ran four; the Axie DAO's validator
# had allowlisted Sky Mavis to sign for it, and that access was not revoked.
SKY = {1, 2, 3, 4}
AXIE = 5


def reachable(owned, allowlist):
    keys = set(owned)
    if allowlist and SKY <= keys:
        keys.add(AXIE)
    return keys


def passes(signers, need=NEED):
    return len(set(signers)) >= need


for k in range(N + 1):
    assert passes(range(1, k + 1)) == (k >= NEED)
alone = reachable(SKY, allowlist=False)
both = reachable(SKY, allowlist=True)
assert len(alone) == 4 and not passes(alone)
assert len(both) == 5 and passes(both)
assert not passes(both, need=8)        # the threshold announced afterwards: eight of nine
print("keys", N, "need", NEED)
print("sky mavis alone", len(alone), "passes", passes(alone))
print("with old allowlist", len(both), "passes", passes(both))
print("same keys against need 8 passes", passes(both, need=8))


def hacks_needed(owners, need=NEED):
    """Fewest separate owners a thief must break into to gather `need` keys."""
    sizes = sorted((sum(1 for o in owners.values() if o == who) for who in set(owners.values())), reverse=True)
    got = 0
    for i, s in enumerate(sizes, 1):
        got += s
        if got >= need:
            return i


# One company runs four and can also sign for a fifth.
bunched = {i: ("A" if i <= 5 else f"o{i}") for i in range(1, N + 1)}
spread = {i: f"o{i}" for i in range(1, N + 1)}
assert hacks_needed(bunched) == 1 and hacks_needed(spread) == 5
print("break ins when one owner reaches five", hacks_needed(bunched))
print("break ins when nine owners hold one each", hacks_needed(spread))

theft, found = date(2022, 3, 23), date(2022, 3, 29)
assert (found - theft).days == 6
print("days unnoticed", (found - theft).days)
print("theft day", theft.day, "found day", found.day)

# Token counts from Ronin's post-mortem.
TAKEN_ETH, TAKEN_USDC_MILLIONS = 173_600, 25.5
print("taken eth", TAKEN_ETH, "usdc millions", TAKEN_USDC_MILLIONS)
