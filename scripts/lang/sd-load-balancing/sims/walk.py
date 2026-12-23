"""One request through the final design: layer seven picks the pool, health removes a copy, two choices picks the copy."""
import random

POOLS = {"pay": ["pay-1", "pay-2", "pay-3", "pay-4"], "pics": ["pics-1", "pics-2", "pics-3"]}
HEALTHY = {"pay-1": True, "pay-2": True, "pay-3": False, "pay-4": True}      # copy three failed its checks
ACTIVE = {"pay-1": 3, "pay-2": 5, "pay-3": 0, "pay-4": 2}                    # requests in progress


def pool_for(path):
    return "pay" if path.startswith("/pay") else "pics"


pool = pool_for("/pay/alice")
cands = [c for c in POOLS[pool] if HEALTHY[c]]
assert pool == "pay" and cands == ["pay-1", "pay-2", "pay-4"]
for seed in range(100):
    pair = random.Random(seed).sample(cands, 2)
    if sorted(pair) == ["pay-2", "pay-4"]:
        break
else:
    raise SystemExit("no seed")
pick = min(pair, key=lambda c: ACTIVE[c])
print("pool", pool)
print("healthy", " ".join(cands))
print("rolled", " ".join(sorted(pair)), "with", " ".join(str(ACTIVE[c]) for c in sorted(pair)))
print("pick", pick)
assert pick == "pay-4" and ACTIVE["pay-2"] == 5 and ACTIVE["pay-4"] == 2
assert "pay-3" not in cands
print("ok")
