"""Read from two nodes and keep the first copy of each update. A toy."""
import random

rng = random.Random(7)
# (slot, transaction signature, account): the same name whichever node sends it
updates = [(100 + i // 4, f"sig{i:02d}", "alice" if i % 2 else "bob") for i in range(20)]
A_STOPS = 12                                         # node A sends nothing from this update on

arrivals = []
for i, u in enumerate(updates):
    if i < A_STOPS:
        arrivals.append((i * 10 + rng.randrange(8), "A", u))
    arrivals.append((i * 10 + rng.randrange(8), "B", u))
arrivals.sort()

seen, kept, firsts = set(), [], {"A": 0, "B": 0}
for _, node, u in arrivals:
    if u not in seen:
        seen.add(u)
        kept.append(u)
        firsts[node] += 1

assert sorted(kept) == sorted(updates)               # nothing missing when A stops
assert len(kept) == len(set(kept))                   # and nothing twice
assert len(arrivals) == 32 and len(kept) == 20
assert firsts["A"] and firsts["B"]

print(f"updates {len(updates)}")
print(f"copies received {len(arrivals)}")
print(f"kept {len(kept)}")
print(f"node A stops after {A_STOPS}")
beats = sorted({slot for slot, _, _ in kept})[-3:]    # the latest slots a heartbeat would name
print("heartbeat slots " + " ".join(map(str, beats)))
