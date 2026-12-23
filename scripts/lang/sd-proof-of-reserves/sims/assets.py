"""The other half: signed wallets, then held against owed. Signatures are not modelled."""
from _toy import CUSTOMERS, SHORT_HELD, SNAPSHOT_BLOCK, WALLETS

held = sum(WALLETS)
owed = sum(b for _, b in CUSTOMERS)
assert len(WALLETS) == 3 and held == 210 and owed == 200 and held >= owed
assert SHORT_HELD == 160 and owed - SHORT_HELD == 40

print("wallets", " ".join(map(str, WALLETS)))
print(f"held {held}")
print(f"owed {owed}")
print(f"snapshot block {SNAPSHOT_BLOCK}")
print(f"short case held {SHORT_HELD} short by {owed - SHORT_HELD}")
