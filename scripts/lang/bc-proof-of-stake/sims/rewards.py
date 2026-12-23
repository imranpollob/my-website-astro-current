"""One validator's vote in one epoch, in 64ths of its base reward (Altair weights, still in force).

Assumes every other validator votes correctly and the chain is finalizing. A missed or late vote costs
the source and target weights; a missed head vote only forgoes the reward.
"""
PARTS = [("source", 14), ("target", 26), ("head", 14)]
PENALISED = {"source", "target"}

online = [w for _, w in PARTS]
offline = [-w if name in PENALISED else 0 for name, w in PARTS]
assert sum(online) == 54 and sum(offline) == -40 and -sum(offline) < sum(online)
for (name, _), a, b in zip(PARTS, online, offline):
    print(f"{name} online {a:+d} offline {b:+d}")
print(f"total online {sum(online):+d} offline {sum(offline):+d}")
